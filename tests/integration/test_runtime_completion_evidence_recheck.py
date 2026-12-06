"""A recovery proof must remain exact at the final native write boundary.

All completions below belong to an injected offline subprocess, never a real
provider. The original unknown usage and monetary reservation stay untouched.
"""
from contextlib import contextmanager

import pytest

from saqr.controls.access import AccessService
from saqr.controls.operations import AdmissionDenied, RuntimeControl
from saqr.model_service.receipts import UsageReceipts
from saqr.storage.database import json_text
from test_model_lifecycle import child, stop


def interrupted_call(repository):
    case, process, _ = child(repository, 'before')
    try:
        stop(process)
        UsageReceipts(repository).recover(pending_only=True)
        runtime = RuntimeControl(repository.database)
        runtime.recover()
        actor = AccessService(repository.database).ensure_development_principal().id
        call = repository.database.fetch_one('SELECT * FROM model_calls')
        evidence = repository.add_evidence(case, {
            'claim_key': 'offline_completion', 'claim_type': 'billing',
            'value': {'model_call_id': call['id'], 'provider_completed': True},
            'evidence_status': 'supported', 'source_label': 'Offline test completion',
            'passage': 'The injected offline subprocess exited; no remote request exists.',
            'scope': 'fixture', 'version': 1, 'confidentiality': 'case',
        })
        operation = repository.database.fetch_one(
            'SELECT * FROM runtime_operations WHERE attempt_id=?', (call['id'],))
        return runtime, case, actor, call, evidence, operation
    finally:
        stop(process)


@pytest.mark.parametrize('change', ['withdrawn', 'different_call', 'deleted', 'call_changed'])
def test_changed_completion_proof_cannot_release_unknown_execution(repository, monkeypatch, change):
    runtime, _, actor, call, evidence, operation = interrupted_call(repository)
    reservation = repository.database.fetch_one('SELECT * FROM budget_reservations')
    original_transaction = repository.database.transaction

    @contextmanager
    def change_before_write(**kwargs):
        # The second writer changes the admitted record after the initial read,
        # before recovery obtains its final write lock. No recursive interception.
        monkeypatch.setattr(repository.database, 'transaction', original_transaction)
        if change == 'withdrawn':
            repository.database.execute(
                "UPDATE evidence SET evidence_status='unresolved' WHERE id=?", (evidence,))
        elif change == 'different_call':
            repository.database.execute('UPDATE evidence SET value_json=? WHERE id=?',
                (json_text({'model_call_id': 'different', 'provider_completed': True}), evidence))
        elif change == 'deleted':
            repository.database.execute('DELETE FROM evidence WHERE id=?', (evidence,))
        else:
            repository.database.execute(
                "UPDATE model_calls SET error='changed_during_review' WHERE id=?", (call['id'],))
        with original_transaction(**kwargs) as connection:
            yield connection

    monkeypatch.setattr(repository.database, 'transaction', change_before_write)
    with pytest.raises(AdmissionDenied, match='provider-completion proof changed'):
        runtime.reconcile(operation['id'], actor=actor,
            reason='Review exact offline completion before releasing execution capacity',
            completion_evidence_id=evidence)
    assert repository.database.fetch_one(
        'SELECT * FROM runtime_operations WHERE id=?', (operation['id'],)) == operation
    assert repository.database.fetch_one('SELECT * FROM budget_reservations') == reservation
    assert repository.database.fetch_one(
        "SELECT count(*) n FROM audit_log WHERE event_type='runtime_capacity_reconciled'")['n'] == 0


def test_unchanged_completion_releases_only_execution_and_preserves_unknown_cost(repository):
    runtime, _, actor, call, evidence, operation = interrupted_call(repository)
    reservation = repository.database.fetch_one('SELECT * FROM budget_reservations')
    runtime.reconcile(operation['id'], actor=actor,
        reason='Review exact offline completion before releasing execution capacity',
        completion_evidence_id=evidence)
    after = repository.database.fetch_one(
        'SELECT * FROM runtime_operations WHERE id=?', (operation['id'],))
    assert after['state'] == 'failed'
    assert after['actual_units'] is None
    assert after['reserved_units'] == operation['reserved_units']
    assert repository.database.fetch_one('SELECT * FROM model_calls') == call
    assert repository.database.fetch_one('SELECT * FROM budget_reservations') == reservation
    assert repository.database.fetch_one(
        "SELECT count(*) n FROM audit_log WHERE event_type='runtime_capacity_reconciled'")['n'] == 1

"""Fresh independent work retains real exited-child holds; no remote transport."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
import os
import subprocess
import sys

import pytest

from conftest import create_case
from saqr.controls.access import AccessService
from saqr.controls.operations import AdmissionDenied, RuntimeControl
from saqr.model_service.lifecycle import execution_owner, owner_has_exited, owner_path
from saqr.model_service.readiness import assistance_status
from saqr.model_service.receipts import UsageReceipts
from saqr.model_service.service import AccountedModelService, ModelUnavailable, ReplayModelService
from saqr.storage.database import json_text
from test_model_lifecycle import CHILD, stop
from test_shared_budget import PaidFixture, mandate, request


@pytest.fixture
def held(repository):
    case = create_case(repository)
    actor = AccessService(repository.database).ensure_development_principal().id
    mandate(repository, case, '10')
    # Use the existing network-disabled child, with its native requesting actor.
    program = CHILD.replace("agent='brief'),operation_key='original'",
        "agent='brief',requested_by=sys.argv[4]),operation_key='original'")
    assert program != CHILD
    child = subprocess.Popen([sys.executable, '-u', '-c', program,
        str(repository.database.path), case, 'before', actor], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        line = child.stdout.readline()
        assert line, child.communicate(timeout=5)
        info = json.loads(line)
        assert not owner_has_exited(repository.database.path, info['owner'])
        stop(child)
        assert owner_has_exited(repository.database.path, info['owner'])
        UsageReceipts(repository).recover(pending_only=True)
        runtime = RuntimeControl(repository.database)
        runtime.recover()
        state = runtime.snapshot()
        runtime.set_draining(actor=actor, expected_version=state['version'], reason='Offline interrupted-child review')
        operation = repository.database.fetch_one('SELECT * FROM runtime_operations')
        assert operation['state'] == 'uncertain' and operation['actor_id'] == actor
        assert float(repository.database.fetch_one('SELECT * FROM budget_reservations')['charged_aed']) > 0
        yield runtime, case, actor, operation
    finally:
        stop(child)


def policy(runtime, actor, **changes):
    state = runtime.snapshot()
    runtime.configure({**state['policy'], **changes}, actor=actor,
        expected_version=state['version'], reason='Reviewed finite offline capacity fixture')


def resume(runtime, actor, operation, **changes):
    return runtime.resume_independent(actor=actor, reason='Independent fixture work with every old hold retained',
        expected_version=changes.pop('expected_version', runtime.snapshot()['version']),
        uncertain_operation_ids=changes.pop('uncertain_operation_ids', [operation['id']]), **changes)


def old_rows(repository, case):
    return {table: repository.database.fetch_all('SELECT * FROM '+table+' WHERE case_id=?', (case,))
            for table in ['runtime_operations', 'model_calls', 'budget_reservations', 'evidence']} | {
                'case': repository.database.fetch_one('SELECT * FROM cases WHERE id=?', (case,))}


def test_explicit_resume_keeps_every_old_row_and_positive_hold_then_allows_independent_paid_fixture(repository, held, monkeypatch):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2, shared_active=2)
    before = old_rows(repository, case)
    state = resume(runtime, actor, operation)
    assert state['state'] == 'accepting' and state['active_operations'] == 1
    other = create_case(repository)
    AccessService(repository.database).ensure_development_principal()
    mandate(repository, other, '1')
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key, '1')
    provider = PaidFixture()
    AccountedModelService(repository, provider).complete(replace(request(other), requested_by=actor), operation_key='fresh')
    assert provider.calls == 1 and old_rows(repository, case) == before
    assert runtime.snapshot()['active_operations'] == 1
    assert not repository.database.fetch_all("SELECT * FROM audit_log WHERE event_type='runtime_capacity_reconciled'")


def test_ordinary_resume_stays_strict_and_default_same_account_has_no_headroom(repository, held):
    runtime, _, actor, operation = held
    with pytest.raises(AdmissionDenied):
        runtime.resume(actor=actor, reason='Ordinary resume cannot release unknown work', expected_version=runtime.snapshot()['version'])
    with pytest.raises(AdmissionDenied, match='capacity'):
        resume(runtime, actor, operation)


def test_other_real_account_uses_its_own_headroom_and_shared_hold_still_counts(repository, held):
    runtime, case, _, operation = held
    access = AccessService(repository.database)
    principal = access.upsert_oidc_principal(issuer='urn:test', subject='independent-owner', display_name='Independent fixture', email=None)
    for role in ['buyer', 'operator', 'release_owner']:
        access.assign_role(principal.id, role, assigned_by='fixture')
    access.grant_case(principal.id, case, 'view', granted_by='fixture')
    state = resume(runtime, principal.id, operation)
    assert state['state'] == 'accepting' and state['active_operations'] == 1


@pytest.mark.parametrize('ids', [None, [], ['wrong'], ['same', 'same'], ['x'] * 101, [3]])
def test_exact_nonempty_unique_current_hold_set_is_required(repository, held, ids):
    runtime, _, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    with pytest.raises((AdmissionDenied, ValueError)):
        resume(runtime, actor, operation, uncertain_operation_ids=ids)
    assert runtime.snapshot()['state'] == 'draining'


def test_a_new_uncertainty_or_policy_change_invalidates_the_reviewed_set_or_version(repository, held):
    runtime, _, actor, operation = held
    before = runtime.snapshot()['version']
    policy(runtime, actor, buyer_active=2)
    with pytest.raises(ValueError):
        resume(runtime, actor, operation, expected_version=before)
    other = create_case(repository)
    repository.database.execute('INSERT INTO runtime_operations(id,case_id,actor_id,kind,operation_key,state,owner_id,policy_version,reserved_units,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)',
        ('operation_extra', other, actor, 'model', 'extra', 'uncertain', operation['owner_id'], 1, 100, operation['created_at']))
    with pytest.raises(AdmissionDenied):
        resume(runtime, actor, operation)


@pytest.mark.parametrize('change', ['live_owner', 'missing_owner', 'invalid_owner', 'call_owner', 'call_case', 'call_running', 'call_returned', 'missing_call', 'unbound', 'source_kind'])
def test_every_held_operation_needs_exact_case_call_and_genuine_owner_exit(repository, held, change):
    runtime, _, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    db = repository.database
    if change == 'missing_owner':
        owner_path(db.path, operation['owner_id']).unlink()
    elif change in {'live_owner', 'invalid_owner'}:
        owner = execution_owner(db.path) if change == 'live_owner' else 'invalid-owner'
        db.execute('UPDATE runtime_operations SET owner_id=?,created_at=? WHERE id=?', (owner, '2000-01-01', operation['id']))
        db.execute('UPDATE model_calls SET execution_owner_id=? WHERE id=?', (owner, operation['attempt_id']))
    elif change == 'call_owner':
        db.execute("UPDATE model_calls SET execution_owner_id='different' WHERE id=?", (operation['attempt_id'],))
    elif change == 'call_case':
        db.execute('UPDATE model_calls SET case_id=? WHERE id=?', (create_case(repository), operation['attempt_id']))
    elif change in {'call_running', 'call_returned'}:
        db.execute('UPDATE model_calls SET status=?,interrupted_at=NULL WHERE id=?', (change.removeprefix('call_'), operation['attempt_id']))
    elif change == 'missing_call':
        db.execute('UPDATE runtime_operations SET attempt_id=NULL WHERE id=?', (operation['id'],))
    elif change == 'unbound':
        db.execute('UPDATE runtime_operations SET case_id=NULL WHERE id=?', (operation['id'],))
    else:
        db.execute("UPDATE runtime_operations SET kind='source' WHERE id=?", (operation['id'],))
    with pytest.raises(AdmissionDenied):
        resume(runtime, actor, operation)
    assert runtime.snapshot()['state'] == 'draining'


@pytest.mark.parametrize('change', ['release_role', 'recovery_role', 'hidden_case', 'inactive_actor'])
def test_current_release_recovery_and_case_view_authority_are_all_required(repository, held, change):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    access = AccessService(repository.database)
    if change.endswith('_role'):
        access.remove_role(actor, 'release_owner' if change == 'release_role' else 'operator')
    elif change == 'hidden_case':
        repository.database.execute('DELETE FROM case_access WHERE principal_id=? AND case_id=?', (actor, case))
    else:
        repository.database.execute("UPDATE principals SET status='disabled' WHERE id=?", (actor,))
    with pytest.raises((PermissionError, KeyError)):
        resume(runtime, actor, operation)


@pytest.mark.parametrize('bound', ['shared_active', 'buyer_calls_24h', 'shared_calls_24h', 'buyer_units_24h', 'shared_units_24h'])
def test_current_native_shared_account_and_rolling_limits_are_not_bypassed(repository, held, bound):
    runtime, _, actor, operation = held
    changes = {'buyer_active': 2, 'shared_active': 2}
    if bound == 'shared_active':
        changes.update(buyer_active=1, shared_active=1)
    elif bound.endswith('units_24h'):
        changes[bound] = operation['reserved_units']
    else:
        changes[bound] = 1
    policy(runtime, actor, **changes)
    with pytest.raises(AdmissionDenied):
        resume(runtime, actor, operation)


@pytest.mark.parametrize('change', ['running', 'writer', 'accepting'])
def test_resume_requires_drain_and_no_active_operation_or_writer(repository, held, change):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    db = repository.database
    if change == 'running':
        db.execute('INSERT INTO runtime_operations(id,case_id,actor_id,kind,operation_key,state,policy_version,reserved_units,created_at) VALUES (?,?,?,?,?,?,?,?,?)',
            ('operation_running', case, actor, 'model', 'running', 'running', 1, 100, operation['created_at']))
    elif change == 'writer':
        db.execute("INSERT INTO case_runs(case_id,status,stage,reason,created_at,updated_at,lease_token) VALUES (?,'idle','fixture','fixture',?,?,'active-writer')",
                   (case, operation['created_at'], operation['created_at']))
    else:
        db.execute("UPDATE runtime_control SET state='accepting',version=version+1 WHERE id=1")
    with pytest.raises((AdmissionDenied, ValueError)):
        resume(runtime, actor, operation)


@pytest.mark.parametrize('kind,queued', [('model', False), ('source', False), ('retrieval', False), ('case_queue', True)])
def test_held_case_cannot_start_new_automated_work_or_queued_keys(repository, held, kind, queued):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    resume(runtime, actor, operation)
    before = old_rows(repository, case)
    with pytest.raises(AdmissionDenied, match='case'):
        runtime.acquire(repository, kind=kind, queued=queued, key='new-key', case_id=case, actor=actor)
    assert old_rows(repository, case) == before
    assert repository.require_case(case)['id'] == case


def test_existing_accepting_state_still_blocks_a_new_key_in_the_held_case(repository, held):
    runtime, case, actor, _ = held
    policy(runtime, actor, buyer_active=2)
    # A timeout need not itself drain the app; this is an existing accepting state.
    repository.database.execute("UPDATE runtime_control SET state='accepting',version=version+1 WHERE id=1")
    with pytest.raises(AdmissionDenied, match='case'):
        runtime.acquire(repository, kind='model', key='different-key', case_id=case, actor=actor)


def test_fresh_case_admission_is_atomic_and_second_unknown_fills_capacity(repository, held):
    runtime, _, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    resume(runtime, actor, operation)
    fresh = create_case(repository)
    AccessService(repository.database).ensure_development_principal()
    def acquire(key):
        try:
            return runtime.acquire(repository, kind='model', key=key, case_id=fresh, actor=actor, units=100)
        except AdmissionDenied:
            return None
    with ThreadPoolExecutor(2) as pool:
        attempts = list(pool.map(acquire, ['fresh-a', 'fresh-b']))
    assert sum(x is not None for x in attempts) == 1
    runtime.finish(next(x for x in attempts if x), state='uncertain')
    assert runtime.snapshot()['active_operations'] == 2
    another = create_case(repository)
    AccessService(repository.database).ensure_development_principal()
    with pytest.raises(AdmissionDenied, match='capacity'):
        runtime.acquire(repository, kind='model', key='third', case_id=another, actor=actor)


@pytest.mark.parametrize('kind', ['live', 'replay'])
def test_readiness_exposes_the_same_case_hold_without_blocking_inspection(repository, held, kind):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    resume(runtime, actor, operation)
    provider = PaidFixture() if kind == 'live' else ReplayModelService([])
    status = assistance_status(repository, AccountedModelService(repository, provider), case, actor=actor)
    assert not status['can_send'] and 'case_uncertain' in {x['code'] for x in status['blockers']}
    assert operation['id'] not in str(status) and repository.require_case(case)['id'] == case


def test_independent_resume_does_not_grant_fresh_case_provider_permission(repository, held, monkeypatch):
    runtime, old_case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    resume(runtime, actor, operation)
    before = old_rows(repository, old_case)
    fresh = create_case(repository)
    AccessService(repository.database).ensure_development_principal()
    repository.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?", (fresh,))
    mandate(repository, fresh, '1')
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key, '1')
    provider = PaidFixture()
    with pytest.raises(ModelUnavailable, match='permission'):
        AccountedModelService(repository, provider).complete(replace(request(fresh), requested_by=actor), operation_key='not-approved')
    assert provider.calls == 0 and old_rows(repository, old_case) == before
    assert not repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (fresh,))


def test_manual_evidence_and_existing_capacity_reconciliation_remain_separate_from_money(repository, held):
    runtime, case, actor, operation = held
    policy(runtime, actor, buyer_active=2)
    resume(runtime, actor, operation)
    call = repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (operation['attempt_id'],))
    budget = repository.database.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?', (case,))
    evidence = repository.add_evidence(case, {
        'claim_key': 'offline-completed', 'claim_type': 'billing', 'evidence_status': 'supported',
        'value': {'model_call_id': call['id'], 'provider_completed': True},
        'source_label': 'Constructed offline subprocess completion only',
        'passage': 'The injected process exited with no actual remote provider; no invoice or token claim.',
    })
    runtime.reconcile(operation['id'], actor=actor, reason='Review constructed offline completion separately from money',
                      completion_evidence_id=evidence)
    assert repository.database.fetch_one('SELECT state FROM runtime_operations WHERE id=?', (operation['id'],))['state'] == 'failed'
    assert repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (call['id'],)) == call
    assert repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (budget['id'],)) == budget


def test_native_api_action_is_explicit_and_returns_retained_capacity(client, held):
    runtime, _, actor, operation = held
    # The independent method is exercised through the real app over this same fixture DB.
    assert client.app.state.database.path == runtime.database.path
    policy(runtime, actor, buyer_active=2)
    body = dict(expected_version=runtime.snapshot()['version'], reason='Explicit offline independent-work reopening',
                uncertain_operation_ids=[operation['id']])
    ordinary = client.post('/api/settings/runtime-control/resume', json=body)
    assert ordinary.status_code == 503
    response = client.post('/api/settings/runtime-control/resume-independent', json=body)
    assert response.status_code == 200, response.text
    assert response.json()['state'] == 'accepting' and response.json()['active_operations'] == 1

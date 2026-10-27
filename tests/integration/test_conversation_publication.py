"""Final advisory publication fences, with no network or native-instance effects."""
from hashlib import sha256

import pytest

from saqr.controls.access import AccessService
from saqr.controls.operations import acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.workflows import agent_conversation
from test_ai_assistance_readiness import approve, setup


@pytest.mark.parametrize('change', ['stop', 'actor_revoked', 'approval_revoked', 'source_changed'])
@pytest.mark.parametrize('units', [(100, 50), (None, None)], ids=['reported-usage', 'unknown-usage'])
def test_legacy_late_reply_is_withheld_without_rewriting_completed_usage(repository, setup, monkeypatch, change, units):
    case, actor, model, provider = setup
    provider.units = units
    approval = approve(repository, case, actor, model)
    original = agent_conversation._record_model_call
    completed = {}

    def record_then_change(*args, **kwargs):
        result = original(*args, **kwargs)
        if args[3] == 'succeeded':
            completed['models'] = repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')
            completed['budget'] = repository.database.fetch_all('SELECT * FROM budget_reservations ORDER BY id')
            completed['receipts'] = {p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('*.json')}
            if change == 'stop':
                repository.stop_case(case, 'Synthetic buyer stop after the accounted response')
            elif change == 'actor_revoked':
                AccessService(repository.database).revoke_case(actor, case)
            elif change == 'approval_revoked':
                ProviderDataPermissions(repository).revoke(approval['id'], actor)
            else:
                repository.database.execute("UPDATE cases SET description='Changed permitted source after the response' WHERE id=?", (case,))
        return result

    monkeypatch.setattr(agent_conversation, '_record_model_call', record_then_change)
    with acting_as(actor):
        turn = agent_conversation.converse(repository, model, case, 'brief', {
            'message': 'Explain the current brief', 'request_key': 'late-publication-'+change})
    assert turn['status'] == 'failed' and not turn['reply']
    assert 'AI request completed' in turn['error'] and 'reply was withheld' in turn['error']
    assert 'no retry was started' in turn['error']
    assert provider.calls == 1
    assert len(completed['models']) == 1 and completed['models'][0]['status'] == 'succeeded'
    assert (completed['models'][0]['input_units'], completed['models'][0]['output_units']) == units
    if units == (None, None):
        assert completed['models'][0]['usage_state'] == 'unknown'
        assert completed['budget'][0]['charged_aed'] == completed['budget'][0]['reserved_aed']
    assert completed['models'] == repository.database.fetch_all('SELECT * FROM model_calls ORDER BY id')
    assert completed['budget'] == repository.database.fetch_all('SELECT * FROM budget_reservations ORDER BY id')
    assert completed['receipts'] and completed['receipts'] == {
        p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('*.json')}

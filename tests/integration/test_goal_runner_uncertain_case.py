"""A held case returns a native block before background queue/lease work."""
from dataclasses import replace

import pytest

from saqr.controls.access import AccessService
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.storage.goal_first import SourcingEntry
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.goal_runner import GoalRunner, queue_check
from test_shared_budget import PaidFixture, mandate, request


@pytest.mark.parametrize('status', ['queued', 'waiting'])
def test_held_goal_returns_blocked_without_new_queue_lease_work_or_financial_changes(repository, monkeypatch, status):
    actor = AccessService(repository.database).ensure_development_principal().id
    from saqr.controls.operations import RuntimeControl
    RuntimeControl(repository.database).control()
    case = SourcingEntry(repository).create({
        'goal': 'Review the complete authored equipment offer', 'request_key': 'goal-held-case',
        'has_initial_attachments': False, 'initial_attachment_count': 0,
    }, actor, local_fixture_intake=True)
    mandate(repository, case, '1')
    with repository.database.transaction() as con:
        queue_check(repository, con, case, actor)
    repository.database.execute('UPDATE case_runs SET status=? WHERE case_id=?', (status, case))
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key, '1')
    provider = PaidFixture(fails=True)
    model = AccountedModelService(repository, provider)
    ProviderDataPermissions(repository).approve(case_id=case, provider_binding=model.binding_id,
        tasks=['agent_conversation'], approved_by=actor, terms_confirmed=True,
        reason='Finite authored offline provider fixture only; no external source or transport.', hours=1)
    with pytest.raises(ModelUnavailable, match='Connection lost'):
        model.complete(replace(request(case), requested_by=actor), operation_key='old-failed-request')
    db = repository.database
    before = {table: db.fetch_all('SELECT * FROM '+table+' WHERE case_id=?', (case,))
              for table in ['runtime_operations', 'model_calls', 'budget_reservations', 'evidence', 'operation_spans']}
    original_case = db.fetch_one('SELECT * FROM cases WHERE id=?', (case,))
    run = db.fetch_one('SELECT * FROM case_runs WHERE case_id=?', (case,))
    assert run['queue_operation_id'] is None and run['lease_token'] is None
    assert before['runtime_operations'][0]['state'] == 'uncertain'
    assert float(before['budget_reservations'][0]['charged_aed']) > 0
    runner = GoalRunner(CaseFlow(repository, model=model))
    monkeypatch.setattr(runner, '_execute_work', lambda *a, **k: pytest.fail('Held case must not execute work'))
    result = runner.advance(case)
    assert result['status'] == 'blocked' and 'uncertain work' in result['reason']
    saved = db.fetch_one('SELECT * FROM case_runs WHERE case_id=?', (case,))
    assert saved['status'] == 'blocked' and saved['reason'] == result['reason']
    assert {k:v for k,v in saved.items() if k not in {'status','reason','updated_at'}} == {
        k:v for k,v in run.items() if k not in {'status','reason','updated_at'}}
    assert runner.advance(case)['status'] == 'blocked'
    assert db.fetch_one('SELECT * FROM cases WHERE id=?', (case,)) == original_case
    assert {table: db.fetch_all('SELECT * FROM '+table+' WHERE case_id=?', (case,)) for table in before} == before
    assert provider.calls == 1

"""Native same-case transitions preserve requirements, receipts and finite ownership."""
from datetime import UTC, datetime, timedelta

import pytest

from saqr.storage.database import json_text, read_json
from saqr.storage.working_brief import WorkingBrief
from saqr.workflows.coordination import close, delegate, lifecycle
from saqr.workflows.goal_runner import GoalRunner
from test_delegation_accounting import setup, parent
from test_goal_first_intake import enable
from test_goal_first_workflow import scope_payload


def close_payload(repo, case, key='close-one'):
    brief = WorkingBrief(repo).projection(case)
    return dict(request_key=key, expected_draft_version=brief['draft_version'],
                expected_control_version=brief['control_version'], run_id=parent(repo, case)['run_id'],
                reason='Finish this scope and continue with independent work.')


def test_direct_case_adopts_native_requirements_without_copying_case_or_authority(client):
    enable(client)
    rule = dict(key='quantity', label='Units', value=2, mandatory=True, operator='gte')
    result = client.post('/api/cases', json={'title':'Independent review', 'description':'Review two equipment units.',
        'category':'Equipment', 'jurisdiction':'UAE', 'requirements':[rule],
        'mandate':{'allowed_actions':[], 'purchase_authority':False}, 'completion':{'minimum_comparable_quotes':1},
        'entry_agent':'commercial_intelligence', 'entry_capability':'comparison'})
    assert result.status_code == 201, result.text
    before = result.json(); case = before['id']; repo = client.app.state.repository
    document = client.post(f'/api/cases/{case}/documents', params={'agent':'commercial_intelligence','capability':'comparison'},
        files={'file':('specialist-notes.txt', b'SPECIALIST-ATTACHMENT-SENTINEL', 'text/plain')})
    assert document.status_code == 201, document.text
    before = client.get(f'/api/cases/{case}').json()
    old_requirements = repo.requirement_versions(case); old_authority = repo.authority_versions(case)
    payload = dict(request_key='adopt-one', expected_context_fingerprint=before['context_fingerprint'],
        expected_native_requirement_version=before['active_requirement_version'],
        expected_authority_version=before['active_authority_version'])
    adopted = client.post(f'/api/cases/{case}/working-brief/adopt', json=payload)
    assert adopted.status_code == 200, adopted.text
    assert client.post(f'/api/cases/{case}/working-brief/adopt', json=payload).json() == adopted.json()
    assert len(repo.list_cases()) == 1
    assert repo.requirement_versions(case) == old_requirements
    assert repo.authority_versions(case) == old_authority
    assert repo.agent_entries(case)['brief']['first']['kind'] == 'user_direct_existing'
    brief = client.get(f'/api/cases/{case}').json()['goal_first']
    assert brief['facts'][0]['requirement'] == old_requirements[-1]['requirements'][0]
    assert brief['facts'][0]['sources'][0]['kind'] == 'requirement'
    from saqr.workflows.goal_first import GoalPreparation
    state = repo.database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case,))
    assert read_json(state['input_manifest_json'])['documents'][0]['included'] is False
    with repo.database.read_snapshot() as con:
        context = GoalPreparation(repo, client.app.state.flow.model).context(con, state)
    assert 'SPECIALIST-ATTACHMENT-SENTINEL' not in json_text(context)
    assert repo.database.fetch_one('SELECT id FROM documents WHERE id=?', (document.json()['id'],))
    delegated = client.post(f'/api/cases/{case}/working-brief/delegate', json=dict(
        request_key='delegate-adopted', expected_draft_version=brief['draft_version'],
        expected_input_version=brief['input_version'], expected_control_version=brief['control_version'],
        expected_native_requirement_version=before['active_requirement_version'], expected_authority_version=before['active_authority_version'],
        scope='Review permitted suppliers for this same equipment case.', actions=['qualify_supplier'],
        deadline=(datetime.now(UTC)+timedelta(minutes=5)).isoformat(), max_decisions=2, max_work_items=2))
    assert delegated.status_code == 200, delegated.text
    assert parent(repo, case)['run_id'] == delegated.json()['run_id']


def test_expired_scope_replacement_is_explicit_and_archives_original_limits(client):
    repo, view, actor, payload, _ = setup(client)
    case = view['id']
    saved = read_json(repo.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?',(case,))['state_json'])
    saved['coordination']['deadline'] = '2000-01-01T00:00:00+00:00'
    repo.database.execute('UPDATE case_runs SET state_json=? WHERE case_id=?',(json_text(saved),case))
    GoalRunner(client.app.state.flow).advance(case)
    old = parent(repo, case)
    assert lifecycle(old) == 'expired'
    with pytest.raises(ValueError, match='explicitly review'):
        delegate(repo, case, {**payload, 'request_key':'replacement'}, actor)
    result = delegate(repo, case, {**payload, 'request_key':'replacement', 'replaces_run_id':old['run_id']}, actor)
    after = read_json(repo.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?',(case,))['state_json'])
    previous = after['coordination_history'][0]
    assert previous['status'] == 'closed'
    for field in ['run_id','deadline','decisions_used','work_items_used','max_decisions','max_work_items']:
        assert previous[field] == old[field]
    assert result['run_id'] != old['run_id']


def test_stopped_delegated_research_can_start_independently_after_explicit_close(client):
    repo, view, actor, _, _ = setup(client)
    case = view['id']; runner = GoalRunner(client.app.state.flow)
    runner.scope(case, {**scope_payload(view), 'execution':'delegated'}, actor)
    with pytest.raises(ValueError):
        close(repo, case, close_payload(repo, case), actor)
    client.app.state.flow.research.control(case, {'action':'stop'})
    runner.advance(case)  # Settle the queued check; no model or supplier operation.
    before = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    result = close(repo, case, close_payload(repo, case), actor)
    assert result['status'] == 'closed'
    assert close(repo, case, close_payload(repo, case), actor) == result
    runner.scope(case, {**scope_payload(view, 'new-independent'), 'execution':'independent'}, actor)
    after = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    assert after['execution_scope']['kind'] == 'independent'
    assert after['limits'] == before['limits'] and after['deadline'] <= before['deadline']
    assert parent(repo, case)['work_items_used'] == 1
    assert repo.database.fetch_one("SELECT COUNT(*) n FROM actions WHERE action_type='research'")['n'] == 1


def test_live_lease_prevents_close_even_after_deadline(client):
    repo, view, actor, _, _ = setup(client); case = view['id']
    GoalRunner(client.app.state.flow).advance(case)
    repo.database.execute("UPDATE case_runs SET lease_token='unreconciled',lease_until='2000-01-01' WHERE case_id=?",(case,))
    with pytest.raises(ValueError, match='executor'):
        close(repo, case, close_payload(repo, case), actor)
    assert parent(repo, case)['status'] == 'active'


def test_new_lead_intent_never_grants_a_delegation(client):
    enable(client)
    response = client.post('/api/sourcing-tasks', json={'goal':'Find two workstation units.', 'request_key':'lead-intent', 'entry_intent':'lead_requested'})
    assert response.status_code == 201, response.text
    case = response.json()['id']; repo = client.app.state.repository
    assert repo.database.fetch_one('SELECT * FROM case_runs WHERE case_id=?', (case,)) is None
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert not repo.database.fetch_all('SELECT * FROM actions WHERE case_id=?', (case,))


def test_delegation_replay_accepts_original_receipt_without_new_optional_field(client):
    from saqr.contracts.goal_first import DelegateCase
    from saqr.storage.database import json_digest
    repo, view, actor, payload, result = setup(client)
    case = view['id']; body = DelegateCase.model_validate(payload).model_dump(mode='json'); body.pop('replaces_run_id')
    old_digest = json_digest({'kind':'delegate_case', 'payload':body})
    repo.database.execute("UPDATE working_brief_commands SET payload_digest=? WHERE case_id=? AND kind='delegate_case'", (old_digest,case))
    assert delegate(repo, case, payload, actor) == result
    assert parent(repo, case)['decisions_used'] == 0


def test_close_rejects_stale_control_and_wrong_run_without_changing_scope(client):
    repo, view, actor, _, _ = setup(client); case=view['id']
    GoalRunner(client.app.state.flow).advance(case)
    payload=close_payload(repo,case); before=parent(repo,case)
    for change in [{'expected_control_version':99}, {'run_id':'another-run'}]:
        with pytest.raises(ValueError,match='controls changed'):
            close(repo,case,{**payload,**change},actor)
    assert parent(repo,case)==before


def test_pending_lead_is_retired_only_after_owner_exit_with_its_slot_retained(client,monkeypatch):
    repo, view, actor, _, _ = setup(client); case=view['id']
    GoalRunner(client.app.state.flow).advance(case)
    saved=read_json(repo.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?',(case,))['state_json'])
    saved['coordination']['decisions_used']=1
    saved['coordination']['decisions']['interrupted']={'key':'interrupted','status':'pending','execution_owner_id':'owner-before','action_id':'missing-output','slot':1}
    repo.database.execute('UPDATE case_runs SET state_json=? WHERE case_id=?',(json_text(saved),case))
    repo.database.execute("INSERT INTO actions(id,case_id,action_type,actor_role,status,input_json,output_json,authority_check,requirement_version,idempotency_key,created_at) VALUES ('missing-output',?,'lead_decision','lead','model_pending',?,'{}','test',1,'interrupted','2026-10-30')",(case,json_text({'run_id':saved['coordination']['run_id']})))
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:False)
    with pytest.raises(ValueError,match='prior-owner exit'):
        close(repo,case,close_payload(repo,case),actor)
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    close(repo,case,close_payload(repo,case),actor)
    result=parent(repo,case)
    assert result['decisions_used']==1 and result['decisions']['interrupted']['status']=='withheld'
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))

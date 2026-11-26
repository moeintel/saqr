"""Native durable tools behind action-specific goal admission; offline only."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from test_goal_first_intake import enable, create
from saqr.controls.operations import acting_as
from saqr.storage.database import json_text, read_json
from saqr.storage.working_brief import WorkingBrief, full_context_fingerprint
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.goal_runner import GoalRunner, snapshot
from saqr.workflows.action_readiness import evaluate_action
from saqr.workflows.research_order import receipt


def scope_payload(view, key='scope-one'):
    return dict(request_key=key, expected_draft_version=view['goal_first']['draft_version'],
                expected_native_requirement_version=view['active_requirement_version'],
                goal=view['description'], location='Abu Dhabi', source_mode='case', max_requests=12, minutes=5)


def unknown(repository, ident, actor, *, blocks='check_affordability'):
    service = WorkingBrief(repository); state = service.projection(ident)
    return service.patch(ident, {'request_key': 'unknown-one', 'expected_draft_version': state['draft_version'],
        'facts': [{'key': 'purchase_budget', 'label': 'Purchase budget', 'role': 'buyer_unknown',
                   'value': None, 'state': 'unknown', 'origin': 'buyer_statement',
                   'sources': [{'kind': 'goal', 'id': ident, 'passage': state['original_goal']}]}],
        'questions': [{'fact_key': 'purchase_budget', 'text': 'What budget should this use?',
                       'reason': 'Needed only for the declared action.', 'blocks': [blocks], 'deferrable': blocks in {'check_availability','check_affordability'}}]}, actor)


def test_unknown_purchase_budget_allows_native_checkpoint_without_brief_confirmation(client):
    actor = enable(client); view = create(client); ident = view['id']; repo = client.app.state.repository
    unknown(repo, ident, actor)
    view = client.get(f'/api/cases/{ident}').json()
    response = client.post(f'/api/cases/{ident}/working-brief/research-scope', json=scope_payload(view))
    assert response.status_code == 200, response.text
    row = repo.database.fetch_one('SELECT * FROM market_research WHERE case_id=?', (ident,))
    state = read_json(row['state_json'])
    current = receipt(repo.database, ident, state)
    assert current is not None
    assert current['pools']['internal_directory']['status'] == 'disabled'
    assert current['pools']['public_index']['status'] == 'disabled'
    assert state['unified']['authorization']['automatic_public'] is False
    assert state['target_supplier_count'] is None
    report = client.get(f'/api/cases/{ident}').json()['research']['report']
    assert report['request']['target'] is None
    assert 'no requested supplier count' in report['recommendation']['reason']
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,)) == []
    assert WorkingBrief(repo).projection(ident)['confirmed_requirement_version'] is None
    admitted = evaluate_action(snapshot(repo, ident, actor), actor, 'lookup_records')
    assert admitted['eligible']
    assert not evaluate_action(snapshot(repo, ident, actor), actor, 'qualify_supplier')['eligible']


def test_dependent_answer_commits_wake_and_resumes_lookup_without_reset(client):
    actor = enable(client); view = create(client); ident = view['id']; repo = client.app.state.repository
    unknown(repo, ident, actor, blocks='lookup_records')
    view = client.get(f'/api/cases/{ident}').json()
    result = client.post(f'/api/cases/{ident}/working-brief/research-scope', json=scope_payload(view))
    assert result.status_code == 200, result.text
    assert repo.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?', (ident,)) == []
    before = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (ident,))['state_json'])
    question = WorkingBrief(repo).projection(ident)['questions'][0]
    state = WorkingBrief(repo).projection(ident)
    answer = client.post(f'/api/cases/{ident}/working-brief/questions/{question["id"]}/answer', json={
        'request_key': 'answer-one', 'expected_draft_version': state['draft_version'], 'expected_question_version': question['version'],
        'answer': '200 AED', 'value': '200', 'value_type':'money', 'currency':'AED'})
    assert answer.status_code == 200, answer.text
    after = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (ident,))['state_json'])
    assert receipt(repo.database, ident, after) is not None
    assert after['deadline'] == before['deadline'] and after['limits'] == before['limits']
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,)) == []


def test_queued_check_survives_lost_process_wake_and_duplicate_worker_is_safe(client):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository
    # Direct command commits intent without any API BackgroundTask.
    WorkingBrief(repo).statement(ident, {'request_key': 'saved-context', 'expected_draft_version': 1, 'message': 'Keep contact disabled.'}, actor)
    run = repo.database.fetch_one('SELECT * FROM case_runs WHERE case_id=?', (ident,))
    assert run['status'] == 'queued' and run['requested_by'] == actor
    replacement = CaseFlow(repo, model=client.app.state.flow.model, search=client.app.state.flow.search, mailbox=client.app.state.mailbox)
    assert replacement.advance(ident)['status'] == 'needs_buyer'
    assert replacement.advance(ident)['status'] == 'needs_buyer'
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,)) == []


def test_real_pause_resume_is_monotonic_and_never_increases_original_allowances(client):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository
    runner = GoalRunner(client.app.state.flow)
    view = client.get(f'/api/cases/{ident}').json()
    runner.scope(ident, scope_payload(view), actor)  # Remains queued; no wake yet.
    before_row = repo.database.fetch_one('SELECT * FROM market_research WHERE case_id=?', (ident,))
    before = read_json(before_row['state_json']); basis = full_context_fingerprint(repo, ident)
    payload = {'request_key': 'pause-one', 'expected_draft_version': 1, 'action': 'pause', 'reason': 'Buyer paused for review'}
    assert runner.control(ident, payload, actor)['control_state'] == 'paused'
    assert client.app.state.flow.research.step(ident) is None
    assert repo.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?', (ident,)) == []
    assert runner.control(ident, {**payload, 'request_key': 'resume-one', 'action': 'resume'}, actor)['control_state'] == 'active'
    after = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (ident,))['state_json'])
    assert after['deadline'] == before['deadline'] and after['limits'] == before['limits']
    assert after['remaining_seconds'] <= before['remaining_seconds']
    assert WorkingBrief(repo).projection(ident)['control_version'] == 3
    assert full_context_fingerprint(repo, ident) != basis


def test_expired_research_cannot_be_reopened_by_case_resume(client):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository; runner = GoalRunner(client.app.state.flow)
    runner.scope(ident, scope_payload(client.get(f'/api/cases/{ident}').json()), actor)
    row = repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (ident,))
    state = read_json(row['state_json']); deadline = (datetime.now(UTC) - timedelta(seconds=1)).isoformat(); state['deadline'] = deadline
    repo.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?', (json_text(state), ident))
    runner.control(ident, {'request_key': 'pause-one', 'expected_draft_version': 1, 'action': 'pause', 'reason': 'Pause expired work'}, actor)
    runner.control(ident, {'request_key': 'resume-one', 'expected_draft_version': 1, 'action': 'resume', 'reason': 'Review expired work'}, actor)
    row = repo.database.fetch_one('SELECT * FROM market_research WHERE case_id=?', (ident,))
    assert row['status'] == 'needs_review'
    assert read_json(row['state_json'])['deadline'] == deadline
    state = snapshot(repo, ident, actor)
    assert not evaluate_action(state, actor, 'lookup_records')['eligible']
    assert any(b['code']=='original_research_limits' for b in evaluate_action(state, actor, 'lookup_records')['blockers'])
    with pytest.raises(ValueError): client.app.state.flow.research.control(ident, {'action': 'resume', 'reason': 'No added allowance'})


def test_stop_is_terminal_and_supplier_dispatch_stays_disabled(client):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository
    with acting_as(actor):
        supplier = repo.add_supplier(ident, name='Synthetic GPU supplier', website=None)
        with pytest.raises(PermissionError):
            client.app.state.flow.queue_message(ident, supplier, action_type='sandbox_send', subject='No send', body='Never dispatch')
    client.post(f'/api/cases/{ident}/stop', json={'reason': 'Buyer ended this case'})
    response = client.post(f'/api/cases/{ident}/working-brief/control', json={'request_key': 'resume-stopped', 'expected_draft_version': 1, 'action': 'resume', 'reason': 'Cannot resume terminal stop'})
    assert response.status_code == 409
    assert repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?', (ident,)) == []


def test_revoked_actor_is_checked_before_working_content_is_read(client, monkeypatch):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository
    repo_access = client.app.state.access
    repo_access.revoke_case(actor, ident)
    def private_read(*args, **kwargs): raise AssertionError('Private working state must not be read')
    monkeypatch.setattr(WorkingBrief, 'projection', private_read)
    result = snapshot(repo, ident, actor)
    assert not result['can_operate']


def test_owner_exit_is_required_to_retire_an_interrupted_preparation(client):
    enable(client); ident = create(client)['id']
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    prepared = client.post(f'/api/cases/{ident}/working-brief/prepare', json={'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1}).json()
    client.app.state.database.execute("UPDATE sourcing_preparations SET status='pending' WHERE id=?", (prepared['id'],))
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    response = client.post(f'/api/cases/{ident}/working-brief/recover-preparation', json={'request_key': 'recover-one',
        'expected_draft_version': state['draft_version'], 'preparation_id': prepared['id'], 'reason': 'Review interrupted preparation without replay'})
    assert response.status_code == 409
    assert client.app.state.database.fetch_one('SELECT status FROM sourcing_preparations WHERE id=?', (prepared['id'],))['status'] == 'pending'


def test_unrelated_budget_answer_changes_model_context_without_invalidating_commercial_basis(client):
    actor = enable(client); ident = create(client)['id']; repo = client.app.state.repository
    unknown(repo, ident, actor)
    from saqr.controls.provider_data import source_digest
    commercial = repo.context_fingerprint(ident)
    model_basis = full_context_fingerprint(repo, ident); permission_basis = source_digest(repo, ident)
    service = WorkingBrief(repo); state = service.projection(ident); question = state['questions'][0]
    service.answer(ident, question['id'], {'request_key': 'budget-answer', 'expected_draft_version': state['draft_version'],
        'expected_question_version': question['version'], 'answer': '200 AED', 'value': '200', 'value_type':'money', 'currency':'AED'}, actor)
    assert repo.context_fingerprint(ident) == commercial
    assert full_context_fingerprint(repo, ident) != model_basis
    assert source_digest(repo, ident) != permission_basis


def test_interrupted_preparation_recovers_only_after_real_owner_exit_without_replay(client):
    import subprocess, sys
    enable(client); ident = create(client)['id']; repo = client.app.state.repository
    prepared = client.post(f'/api/cases/{ident}/working-brief/prepare', json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1}).json()
    owner = subprocess.check_output([sys.executable, '-c',
        'from saqr.model_service.lifecycle import execution_owner; import sys; print(execution_owner(sys.argv[1]))',
        str(repo.database.path)], text=True).strip()
    repo.database.execute("UPDATE sourcing_preparations SET status='pending',owner_id=? WHERE id=?", (owner, prepared['id']))
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['pending_preparation']['can_recover']
    payload = {'request_key': 'recover-exited', 'expected_draft_version': state['draft_version'],
        'preparation_id': prepared['id'], 'reason': 'Retire lost output after actual process exit'}
    response = client.post(f'/api/cases/{ident}/working-brief/recover-preparation', json=payload)
    assert response.status_code == 200, response.text
    assert response.json()['replayed'] is False
    assert client.post(f'/api/cases/{ident}/working-brief/recover-preparation', json=payload).json() == response.json()
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,)) == []


def test_missing_owner_proof_is_visible_and_recovery_fails_closed(client):
    enable(client); ident = create(client)['id']; repo = client.app.state.repository
    prepared = client.post(f'/api/cases/{ident}/working-brief/prepare', json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1}).json()
    repo.database.execute("UPDATE sourcing_preparations SET status='pending',owner_id=? WHERE id=?", ('exec_'+'0'*32, prepared['id']))
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['pending_preparation']['owner_exited'] is False
    response = client.post(f'/api/cases/{ident}/working-brief/recover-preparation', json={
        'request_key': 'recover-missing', 'expected_draft_version': state['draft_version'],
        'preparation_id': prepared['id'], 'reason': 'Do not infer exit from a missing file'})
    assert response.status_code == 409, response.text
    assert repo.database.fetch_one('SELECT status FROM sourcing_preparations WHERE id=?',(prepared['id'],))['status']=='pending'


def test_counts_or_old_model_binding_never_establish_candidate_handoff(client):
    enable(client); create(client); runner = GoalRunner(client.app.state.flow)
    research = dict(status='ready_for_qualification', is_stale=False,
        state={'candidates': [{'name': 'Synthetic lead'}], 'model_binding': runner.flow.research._model_binding()})
    assert not runner.candidate_review_current({'research': research})
    research['state'].update(review_fingerprint='exact-native-review', model_binding='earlier-model')
    assert not runner.candidate_review_current({'research': research})


def test_context_projection_and_readiness_share_budget_alias_without_promoting_authority(client):
    actor = enable(client)
    response = client.post('/api/sourcing-tasks', json=dict(goal='Breakfast in Abu Dhabi with an event budget of 1500 AED. Brief only.', request_key='context-create'))
    assert response.status_code == 201, response.text
    view = response.json()
    ident = view['id']; repo = client.app.state.repository
    facts = [dict(key=key, label=key, role='buyer_fact', value=value, state='proposed', origin='buyer_statement',
                  sources=[dict(kind='goal', id=ident, passage=view['description'])], **({'value_type':'money','currency':'AED'} if key=='budget' else {}))
             for key, value in [('city', 'Abu Dhabi'), ('budget', '1500')]]
    WorkingBrief(repo).patch(ident, dict(request_key='context-aliases', expected_draft_version=1, facts=facts, questions=[]), actor)
    current = client.get(f'/api/cases/{ident}').json()
    assert current['goal_first']['context_fields']['research_area']['value'] == 'Abu Dhabi'
    assert current['goal_first']['context_fields']['purchase_budget']['value'] == '1500'
    state = snapshot(repo, ident, actor)
    assert state['purchase_budget_known'] is True
    assert state['affordability_evidence'] is False
    assert current['purchase_budget_aed'] == '1500'
    assert state['confirmed_requirements_current'] is False
    assert current['goal_first']['confirmed_requirement_version'] is None
    assert current['goal_first']['authority_state'] == 'research_only'
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,)) == []


def test_supplier_replies_commit_fresh_goal_checks_without_reopening_used_operations(client):
    enable(client)
    case = create(client)['id']
    base = '/api/cases/' + case
    db = client.app.state.database
    supplier = client.post(base+'/suppliers', json={'name':'Simulated revision supplier'}).json()['id']
    for serial in (1, 2):
        payload = {'event_id':f'fresh-revision-{serial}', 'event_type':'supplier_reply',
                   'payload':{'supplier_id':supplier, 'subject':f'Revision {serial}', 'body':'Revised offer for review.'}}
        received = client.post(base+'/events', json=payload)
        assert received.status_code == 200, received.text
        duplicate = client.post(base+'/events', json=payload)
        assert duplicate.json()['status'] == 'duplicate_ignored'

    assert len(client.get(base).json()['messages']) == 2
    operations = db.fetch_all("SELECT operation_key,state FROM runtime_operations WHERE case_id=? AND kind='case_queue'", (case,))
    assert len(operations) == 2 and len({row['operation_key'] for row in operations}) == 2
    assert all(row['state']=='completed' for row in operations)
    assert db.fetch_all('SELECT id FROM model_calls WHERE case_id=?', (case,)) == []
    assert db.fetch_all('SELECT id FROM outbox WHERE case_id=?', (case,)) == []

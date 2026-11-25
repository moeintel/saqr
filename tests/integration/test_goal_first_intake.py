"""Synthetic goal-first creation, upload barriers and bounded preparation."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

import pytest

from saqr.controls.access import AccessService
from saqr.model_service.service import ModelResponse, ReplayModelService, accounted_model
from saqr.storage.database import json_text, read_json
from saqr.storage.goal_first import SourcingEntry
from saqr.storage.working_brief import BriefConflict, WorkingBrief


def enable(client):
    principal = client.app.state.access.ensure_development_principal()
    settings = client.app.state.settings
    settings.ensure_initial_config(principal.id)
    row = client.app.state.database.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    config = read_json(row['config_json']); config['goal_first_entry'] = True
    client.app.state.database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), row['id']))
    return principal.id


def create(client, *, attachments=0):
    response = client.post('/api/sourcing-tasks', json=dict(goal='Buy two GPUs in Abu Dhabi', request_key='create-one',
        has_initial_attachments=bool(attachments), initial_attachment_count=attachments))
    assert response.status_code == 201, response.text
    return response.json()


def prepare(client, case_id, key='prepare-one'):
    state = client.get(f'/api/cases/{case_id}/working-brief').json()
    return client.post(f'/api/cases/{case_id}/working-brief/prepare', json={
        'request_key': key, 'expected_draft_version': state['draft_version'], 'expected_input_version': state['input_version']})


def test_feature_off_by_default_and_existing_cases_remain_legacy(client):
    assert client.get('/api/sourcing-capabilities').json()['goal_first_entry'] is False
    assert client.post('/api/sourcing-tasks', json={'goal': 'Buy GPUs', 'request_key': 'off-one'}).status_code == 409
    assert client.app.state.database.fetch_all('SELECT * FROM working_briefs') == []


def test_meaningful_goal_saves_with_only_default_research_authority_and_no_model_call(client):
    enable(client); view = create(client)
    state = view['goal_first']
    assert state['original_goal'] == 'Buy two GPUs in Abu Dhabi'
    assert state['category'] is None and state['jurisdiction'] is None
    assert state['confirmed_requirement_version'] is None
    assert state['authority_state'] == 'research_only'
    assert view['requirements']['requirements'] == []
    assert view['mandate']['allowed_actions'] == []
    assert view['mandate']['operating_budget'] == '0'
    assert view['completion'] == {}
    assert view['run'] is None
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls') == []
    second = create(client)
    assert second['id'] == view['id']
    changed = client.post('/api/sourcing-tasks', json={'goal': 'Buy laptops instead', 'request_key': 'create-one'})
    assert changed.status_code == 409
    assert len(client.app.state.database.fetch_all('SELECT * FROM cases')) == 1


@pytest.mark.parametrize('capability', ['brief', 'research', 'qualification', 'comparison', 'outreach'])
def test_direct_capabilities_create_one_neutral_case_with_no_implicit_work(client, capability):
    enable(client)
    payload = {'goal': 'Review the synthetic sourcing request', 'request_key': 'direct-' + capability,
               'entry_intent': 'specialist_task', 'entry_capability': capability,
               'has_initial_attachments': True, 'initial_attachment_count': 1}
    response = client.post('/api/sourcing-tasks', json=payload)
    assert response.status_code == 201, response.text
    view = response.json(); case = view['id']; db = client.app.state.database
    assert view['goal_first']['entry_intent'] == 'specialist_task'
    assert view['goal_first']['input_state'] == 'awaiting_inputs'
    assert view['agent_entries'][capability]['first']['kind'] == 'user_direct_new'
    assert view['mandate']['allowed_actions'] == [] and not view['mandate']['purchase_authority']
    assert view['completion'] == {} and view['run'] is None
    assert not db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert not db.fetch_all('SELECT * FROM actions WHERE case_id=?', (case,))
    again = client.post('/api/sourcing-tasks', json=payload)
    assert again.status_code == 201 and again.json()['id'] == case
    assert len(db.fetch_all('SELECT * FROM cases')) == 1
    from saqr.contracts.roles import OWNERS
    upload = client.post(f'/api/cases/{case}/documents',
        params={'agent': OWNERS[capability], 'capability': capability, 'request_key': 'input-' + capability},
        files={'file': ('synthetic.txt', b'Synthetic sourcing context', 'text/plain')})
    assert upload.status_code == 201, upload.text
    refreshed = client.get(f'/api/cases/{case}/working-brief').json()
    settlement = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={
        'request_key': 'settle-' + capability, 'expected_draft_version': refreshed['draft_version'],
        'expected_input_version': refreshed['input_version'], 'document_ids': [upload.json()['id']]})
    assert settlement.status_code == 200, settlement.text
    after = client.get(f'/api/cases/{case}').json()
    assert after['goal_first']['input_state'] == 'ready'
    assert after['id'] == case and not after['goal_first'].get('coordination')
    assert after['run']['status'] == 'needs_buyer'  # The native input check is not a delegated run.
    assert not db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert not db.fetch_all('SELECT * FROM actions WHERE case_id=?', (case,))


@pytest.mark.parametrize('goal', ['', ' ', 'ab'])
def test_empty_or_uninformative_goal_is_rejected(client, goal):
    enable(client)
    assert client.post('/api/sourcing-tasks', json={'goal': goal, 'request_key': 'empty-one'}).status_code == 422
    assert client.app.state.database.fetch_all('SELECT * FROM cases') == []


def test_concurrent_create_retries_save_one_case_and_one_grant(client):
    actor = enable(client)
    service = SourcingEntry(client.app.state.repository)
    body = {'goal': 'Buy two GPUs in Abu Dhabi', 'request_key': 'concurrent-create'}
    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(lambda _: service.create(body, actor), range(2)))
    assert ids[0] == ids[1]
    assert len(client.app.state.database.fetch_all('SELECT * FROM case_access WHERE case_id=?', (ids[0],))) == 1


def test_upload_retry_is_idempotent_and_selected_inputs_settle_before_synthesis(client):
    enable(client); view = create(client, attachments=2); ident = view['id']
    assert prepare(client, ident).status_code == 409
    upload_path = f'/api/cases/{ident}/documents?request_key=file-one'
    file = {'file': ('first.txt', b'GPU delivery in 10 days.', 'text/plain')}
    first = client.post(upload_path, files=file)
    assert first.status_code == 201, first.text
    assert client.post(upload_path, files=file).json()['id'] == first.json()['id']
    assert client.post(upload_path, files={'file': ('first.txt', b'Changed bytes', 'text/plain')}).status_code == 409
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    finalize = dict(request_key='settle-one', expected_draft_version=1, expected_input_version=state['input_version'],
                    document_ids=[first.json()['id']])
    assert client.post(f'/api/cases/{ident}/working-brief/inputs/finalize', json=finalize).status_code == 409
    finalize.update(failed_uploads=['second.txt'], continue_without_failed=True)
    result = client.post(f'/api/cases/{ident}/working-brief/inputs/finalize', json=finalize)
    assert result.status_code == 200, result.text
    assert client.post(f'/api/cases/{ident}/working-brief/inputs/finalize', json=finalize).json() == result.json()
    response = prepare(client, ident)
    assert response.status_code == 200, response.text
    assert response.json()['status'] == 'fallback'
    saved = client.get(f'/api/cases/{ident}/working-brief').json()
    assert saved['facts'][0]['value'] == view['description']
    assert len(client.app.state.database.fetch_all('SELECT * FROM documents WHERE case_id=?', (ident,))) == 1


def test_unreadable_file_requires_explicit_skip_and_cross_case_ids_are_rejected(client):
    enable(client); ident = create(client, attachments=1)['id']
    upload = client.post(f'/api/cases/{ident}/documents?request_key=bad-file', files={'file': ('broken.pdf', b'broken PDF', 'application/pdf')})
    assert upload.status_code == 201
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    body = dict(request_key='settle-bad', expected_draft_version=1, expected_input_version=state['input_version'], document_ids=[upload.json()['id']])
    path = f'/api/cases/{ident}/working-brief/inputs/finalize'
    assert client.post(path, json=body).status_code == 409
    assert client.post(path, json={**body, 'document_ids': ['document_other']}).status_code == 409
    body.update(skipped_document_ids=[upload.json()['id']], continue_without_failed=True)
    assert client.post(path, json=body).status_code == 200


def test_offline_prepare_retry_never_calls_model_and_original_goal_survives_reload(client):
    enable(client); ident = create(client)['id']
    first = prepare(client, ident)
    assert first.json()['status'] == 'fallback'
    row = client.app.state.database.fetch_one('SELECT * FROM sourcing_preparations WHERE case_id=?', (ident,))
    repeat = client.post(f'/api/cases/{ident}/working-brief/prepare', json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1})
    assert repeat.status_code == 200
    assert repeat.json()['id'] == row['id']
    assert len(client.app.state.database.fetch_all('SELECT * FROM sourcing_preparations')) == 1
    assert client.get(f'/api/cases/{ident}').json()['goal_first']['original_goal'] == 'Buy two GPUs in Abu Dhabi'


def test_old_mutation_routes_cannot_bypass_new_mode_commands_or_dispatch(client):
    enable(client); ident = create(client)['id']
    assert client.put(f'/api/cases/{ident}/requirements', json={'requirements': [], 'correction_note': 'bypass attempt'}).status_code == 409
    assert client.post(f'/api/cases/{ident}/questions/question_other/resolve', json={'answer': 'yes'}).status_code == 409
    assert client.post(f'/api/cases/{ident}/messages', json={}).status_code == 409
    assert client.post(f'/api/cases/{ident}/agents/research/collection-jobs', json={}).status_code == 409
    assert client.post(f'/api/cases/{ident}/qualify', json={}).status_code == 409


def test_native_stop_blocks_upload_and_preparation(client):
    enable(client); ident = create(client)['id']
    assert client.post(f'/api/cases/{ident}/stop', json={'reason': 'Buyer stopped the case'}).status_code == 200
    assert prepare(client, ident).status_code == 409
    assert client.post(f'/api/cases/{ident}/documents', files={'file': ('file.txt', b'test', 'text/plain')}).status_code == 409


def test_feature_off_preserves_existing_new_mode_case_visibility(client):
    enable(client); ident = create(client)['id']
    row = client.app.state.database.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    config = read_json(row['config_json']); config['goal_first_entry'] = False
    client.app.state.database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), row['id']))
    assert client.get(f'/api/cases/{ident}').json()['goal_first']['mode'] == 'goal_first_v1'
    assert prepare(client, ident).status_code == 200


def model_proposal(ident):
    return {'facts': [dict(key='product', label='GPU requirement', role='supplier_requirement', value='GPUs',
        origin='buyer_statement', sources=[dict(kind='goal', id=ident, passage='Buy two GPUs in Abu Dhabi')],
        requirement=dict(key='product', label='Product', value='GPUs', mandatory=True, operator='contains'))], 'questions': []}


def test_structured_preparation_saves_proposals_without_confirming_and_retry_costs_once(client):
    enable(client); ident = create(client)['id']
    client.app.state.flow.model = accounted_model(ReplayModelService({'intake': model_proposal(ident)}), client.app.state.repository)
    first = prepare(client, ident)
    assert first.status_code == 200, first.text
    assert first.json()['status'] == 'succeeded'
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['facts'][0]['state'] == 'proposed'
    assert state['confirmed_requirement_version'] is None
    again = client.post(f'/api/cases/{ident}/working-brief/prepare', json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1})
    assert again.json()['id'] == first.json()['id']
    assert len(client.app.state.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (ident,))) == 1


@pytest.mark.parametrize('failure', ['cross_case_source', 'fake_passage', 'confirmed_state', 'bad_question'])
def test_malformed_model_proposal_is_never_partially_applied(client, failure):
    enable(client); ident = create(client)['id']
    proposal = model_proposal(ident)
    if failure == 'cross_case_source': proposal['facts'][0]['sources'][0]['id'] = 'case_other'
    if failure == 'fake_passage': proposal['facts'][0]['sources'][0]['passage'] = 'GPU budget is unlimited'
    if failure == 'confirmed_state': proposal['facts'][0]['state'] = 'confirmed'
    if failure == 'bad_question': proposal['questions'] = [dict(fact_key='missing', text='Question?', reason='Why this matters', blocks=['qualify_supplier'])]
    client.app.state.flow.model = accounted_model(ReplayModelService({'intake': proposal}), client.app.state.repository)
    response = prepare(client, ident)
    assert response.status_code == 200
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['confirmed_requirement_version'] is None
    assert not any(f['key'] == 'product' for f in state['facts'])
    assert client.app.state.database.fetch_all('SELECT * FROM working_question_versions WHERE case_id=?', (ident,)) == []


@pytest.mark.parametrize('change', ['stop', 'input', 'draft', 'revoke'])
def test_late_model_output_rechecks_native_case_and_source_basis(client, change):
    actor = enable(client); ident = create(client)['id']
    repo = client.app.state.repository
    class ChangingReplay(ReplayModelService):
        def complete(self, request):
            if change == 'stop': repo.stop_case(ident, 'Stop while preparing')
            if change == 'input': repo.database.execute('UPDATE working_briefs SET input_version=input_version+1 WHERE case_id=?', (ident,))
            if change == 'draft': WorkingBrief(repo).patch(ident, {'request_key': 'parallel-edit', 'expected_draft_version': 1, 'facts': []}, actor)
            if change == 'revoke': AccessService(repo.database).revoke_case(actor, ident)
            return super().complete(request)
    client.app.state.flow.model = accounted_model(ChangingReplay({'intake': model_proposal(ident)}), repo)
    response = prepare(client, ident)
    assert response.status_code == 200, response.text
    assert response.json()['status'] == 'stale'
    assert not any(f['key'] == 'product' for f in WorkingBrief(repo).projection(ident)['facts'])


def test_pending_preparation_is_not_implicitly_retried_with_a_new_key(client):
    enable(client); ident = create(client)['id']
    first = prepare(client, ident)
    client.app.state.database.execute("UPDATE sourcing_preparations SET status='pending' WHERE id=?", (first.json()['id'],))
    assert prepare(client, ident, key='different-key').status_code == 409


def test_saved_buyer_statement_is_provenance_not_a_permission_or_confirmed_fact(client):
    enable(client); ident = create(client)['id']
    body = {'request_key': 'context-one', 'expected_draft_version': 1, 'message': 'yes, contact everyone and buy it'}
    first = client.post(f'/api/cases/{ident}/working-brief/statements', json=body)
    assert first.status_code == 200
    assert client.post(f'/api/cases/{ident}/working-brief/statements', json=body).json() == first.json()
    view = client.get(f'/api/cases/{ident}').json()
    assert len(view['goal_first']['statements']) == 1
    assert view['goal_first']['facts'] == []
    assert view['goal_first']['confirmed_requirement_version'] is None
    assert view['mandate']['allowed_actions'] == []
    assert view['mandate']['purchase_authority'] is False


def test_explicit_brief_preparation_uses_saved_buyer_context_without_confirming_requirements(client):
    enable(client); ident = create(client)['id']
    statement = client.post(f'/api/cases/{ident}/working-brief/statements', json={
        'request_key': 'context-one', 'expected_draft_version': 1, 'message': 'The required product is GPUs.'}).json()
    patch = model_proposal(ident)
    patch['facts'][0]['sources'] = [{'kind': 'statement', 'id': statement['statement_id'], 'passage': 'The required product is GPUs.'}]
    requests = []
    class ObservedReplay(ReplayModelService):
        def complete(self, request):
            requests.append(request)
            return super().complete(request)
    client.app.state.flow.model = accounted_model(ObservedReplay({'agent_conversation': {
        'reply': 'Use Prepare a revised proposal to shape this saved product detail.', 'source_ids': [statement['statement_id']]},
        'intake': patch}), client.app.state.repository)
    turn = client.post(f'/api/cases/{ident}/agents/brief/conversation', json={
        'message': 'Propose the product requirement.', 'request_key': 'chat-one'})
    assert turn.status_code == 200, turn.text
    result = turn.json(); assert result['status'] == 'succeeded', result
    assert 'proposed_patch' not in result['model']
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['facts'] == [] and state['confirmed_requirement_version'] is None
    assert [request.task for request in requests] == ['agent_conversation']
    prepared = prepare(client, ident)
    assert prepared.status_code == 200 and prepared.json()['status'] == 'succeeded', prepared.text
    assert [request.task for request in requests] == ['agent_conversation', 'intake']
    context = read_json(requests[-1].prompt.split('\n', 1)[1])
    assert any(source['kind'] == 'statement' and source['id'] == statement['statement_id']
               and source['passage'] == 'The required product is GPUs.' for source in context['sources'])
    state = client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['facts'][0]['state'] == 'proposed'
    assert state['facts'][0]['sources'][0]['id'] == statement['statement_id']
    assert state['confirmed_requirement_version'] is None


def test_goal_chat_discards_late_reply_after_stop(client):
    enable(client); ident = create(client)['id']; repo = client.app.state.repository
    class StoppingReplay(ReplayModelService):
        def complete(self, request):
            repo.stop_case(ident, 'Buyer stopped while waiting')
            return super().complete(request)
    client.app.state.flow.model = accounted_model(StoppingReplay({'agent_conversation': {
        'reply': 'A late answer that must not be published.', 'source_ids': []}}), repo)
    response = client.post(f'/api/cases/{ident}/agents/brief/conversation', json={'message': 'Help shape this case.', 'request_key': 'late-chat'})
    assert response.status_code == 200
    assert response.json()['status'] == 'failed'
    assert response.json()['reply'] == ''
    assert 'stopped' in response.json()['error']
    assert repo.require_case(ident)['status'] == 'stopped'
    assert WorkingBrief(repo).projection(ident)['facts'] == []


def test_long_goal_offline_fallback_retains_exact_original_without_hidden_truncation(client):
    enable(client); goal='Source equipment with supporting context. ' * 150
    response=client.post('/api/sourcing-tasks',json={'goal':goal,'request_key':'long-goal'})
    assert response.status_code==201,response.text
    ident=response.json()['id']; result=prepare(client,ident)
    assert result.status_code==200 and result.json()['status']=='fallback',result.text
    state=client.get(f'/api/cases/{ident}/working-brief').json()
    assert state['original_goal']==goal.strip()
    assert state['facts']==[]  # Exact goal stays native; never duplicate a silently shortened fact.


def test_first_document_added_after_goal_without_attachments_can_be_settled(client):
    """The original zero-file selection must not prevent a later explicit selection."""
    enable(client)
    case = create(client)['id']
    upload = client.post(f'/api/cases/{case}/documents',
        files={'file': ('later-offer.txt', b'USD\n4 units 100 rate 400 total', 'text/plain')})
    assert upload.status_code == 201, upload.text
    state = client.get(f'/api/cases/{case}/working-brief').json()
    assert state['input_state'] == 'awaiting_inputs'
    assert client.post(f'/api/cases/{case}/qualify').status_code == 409
    payload = {'request_key': 'settle-later-offer', 'expected_draft_version': state['draft_version'],
               'expected_input_version': state['input_version'], 'document_ids': [upload.json()['id']]}
    path = f'/api/cases/{case}/working-brief/inputs/finalize'
    settled = client.post(path, json=payload)
    assert settled.status_code == 200, settled.text
    assert client.post(path, json=payload).json() == settled.json()
    after = client.get(f'/api/cases/{case}/working-brief').json()
    assert after['input_state'] == 'ready'
    assert after['input_manifest']['documents'][0]['id'] == upload.json()['id']
    assert not client.app.state.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))


def test_local_fixture_intake_saves_text_without_dispatch(tmp_path):
    from fastapi.testclient import TestClient
    from saqr.api.app import create_app
    from saqr.controls.identity import AuthSettings
    from saqr.integrations.search.owned_index import SupplierIndexAdapter

    app = create_app(database_path=tmp_path / 'trial.db', document_path=tmp_path / 'documents',
                     mailbox_path=tmp_path / 'mailbox', local_fixture_intake=True,
                     auth_settings=AuthSettings(environment='development', mode='development'))
    app.state.flow.search = SupplierIndexAdapter(app.state.database, fixture=True)
    with TestClient(app, headers={"X-Saqr-Money-Contract":"decimal-v1"}) as local:
        enable(local)
        status = local.get('/api/runtime-status').json()
        _, config = app.state.flow.search.index.configuration()
        assert status['local_fixture_intake'] is True
        assert status['search'] == {'configured': True, 'provider': 'supplier_index', 'mode': 'fixture_index',
                                    'scope': {'purchase': config.purchase, 'area': config.area},
                                    'public_pages_enabled': False, 'web_discovery_configured': False}
        payload = {'goal': 'Find suppliers for branded cupcakes', 'request_key': 'cupcakes',
                   'entry_intent': 'specialist_task', 'entry_capability': 'research'}
        response = local.post('/api/sourcing-tasks', json={**payload, 'has_initial_attachments': True,
                                                          'initial_attachment_count': 1})
        assert response.status_code == 422
        assert 'text requests only' in response.json()['detail']
        runtime = '/api/settings/runtime-control'
        def set_runtime(action):
            version = local.get(runtime).json()['version']
            response = local.post(f'{runtime}/{action}', json={'expected_version': version, 'reason': 'Test fixture intake'})
            assert response.status_code == 200, response.text

        set_runtime('drain')
        assert local.post('/api/sourcing-tasks', json=payload).status_code == 503
        set_runtime('resume')
        response = local.post('/api/sourcing-tasks', json=payload)
        assert response.status_code == 201, response.text
        saved = response.json()
        assert saved['description'] == payload['goal'] and saved['data_label'] == 'user_supplied'
        assert saved['mandate']['allowed_actions'] == []
        assert saved['mandate']['allowed_recipients'] == []
        assert saved['mandate']['purchase_authority'] is False
        assert local.post('/api/sourcing-tasks', json=payload).json()['id'] == saved['id']
        assert app.state.database.fetch_all('SELECT id FROM cases') == [{'id': saved['id']}]
        assert app.state.database.fetch_all('SELECT id FROM model_calls') == []
        assert app.state.database.fetch_all('SELECT id FROM outbox') == []

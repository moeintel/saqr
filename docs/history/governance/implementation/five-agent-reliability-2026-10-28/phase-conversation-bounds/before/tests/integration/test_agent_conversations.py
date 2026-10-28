from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Event

from conftest import create_case
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.workflows.agent_conversation import converse


def test_each_specialist_saves_bounded_conversation_without_changing_case(client):
    client.app.state.flow.model = ReplayModelService({'agent_conversation': {'reply': 'The date is still unknown. Confirm it before checking availability.', 'source_ids': []}})
    case = client.post('/api/demo').json()
    base = f"/api/cases/{case['id']}"
    before = client.get(base).json()
    for agent in ['brief', 'qualification', 'outreach', 'comparison']:
        payload = {'message': 'What should I check next?', 'request_key': f'message-{agent}'}
        result = client.post(f'{base}/agents/{agent}/conversation', json=payload)
        assert result.status_code == 200, result.text
        assert result.json()['status'] == 'succeeded'
        duplicate = client.post(f'{base}/agents/{agent}/conversation', json=payload)
        assert duplicate.json()['id'] == result.json()['id']
        assert client.post(f'{base}/agents/{agent}/conversation', json={**payload, 'message':'Different request'}).status_code == 409
    after = client.get(base).json()
    assert len(after['agent_conversations']) == 4
    for key in ['requirements','suppliers','quotations','messages','mandate','context_fingerprint']:
        assert after[key] == before[key]
    assert client.post(f'{base}/agents/research/conversation',json=payload).status_code == 409
    client.post(base+'/stop',json={'reason':'Stop synthetic case'})
    assert client.post(f'{base}/agents/brief/conversation',json={'message':'Another question','request_key':'stopped-request'}).status_code == 409


def test_invalid_citations_and_model_failure_are_saved_and_charged(repository):
    case = create_case(repository)
    model = ReplayModelService({'agent_conversation': {'reply':'Unsupported fact','source_ids':['not-in-case']}})
    for index in range(20):
        turn = converse(repository, model, case, 'qualification', {'message':'Check this claim','request_key':f'request-{index}'})
        assert turn['status'] == 'failed'
        assert not turn['reply']
    import pytest
    with pytest.raises(ValueError,match='20-message'):
        converse(repository,model,case,'qualification',{'message':'One more','request_key':'over-limit'})
    calls=repository.database.fetch_all('SELECT status FROM model_calls WHERE case_id=?',(case,))
    assert len(calls)==20 and all(c['status']=='failed' for c in calls)


def test_concurrent_messages_reserve_before_model_call_and_context_change_is_visible(repository):
    case=create_case(repository)
    started, release=Event(),Event()
    class SlowModel(ReplayModelService):
        def __init__(self):
            super().__init__({})
        def complete(self,request):
            started.set();assert release.wait(5)
            assert request.max_output_tokens==1024 and request.timeout_seconds==35
            return ModelResponse({'reply':'Earlier brief explained.','source_ids':[]},'development_replay','test','1',1)
    with ThreadPoolExecutor() as pool:
        future=pool.submit(converse,repository,SlowModel(),case,'brief',{'message':'Explain the brief','request_key':'first-turn'})
        assert started.wait(3)
        import pytest
        with pytest.raises(ValueError,match='already being prepared'):
            converse(repository,SlowModel(),case,'brief',{'message':'A second question','request_key':'second-turn'})
        repository.database.execute("UPDATE cases SET jurisdiction='Dubai' WHERE id=?",(case,))
        release.set();turn=future.result()
    assert turn['is_stale'] is True


def test_personas_validate_and_persist(client):
    response=client.put('/api/settings/preferences',json={'agent_personas':{'brief':'gen-2','research':'gen-20','outreach':'role'}})
    assert response.status_code==200,response.text
    assert client.get('/api/settings/preferences').json()['values']['agent_personas']['research']=='gen-20'
    for value in [{'brief':'https://other.test/avatar.png'},{'unknown':'gen-1'},{'comparison':'gen-21'}]:
        assert client.put('/api/settings/preferences',json={'agent_personas':value}).status_code==422


def test_conversation_supplier_is_scoped_to_this_case(repository):
    import pytest
    one, other=create_case(repository),create_case(repository,title='Other case')
    supplier=repository.add_supplier(other,name='Other supplier',website=None)
    model=ReplayModelService({'agent_conversation':{'reply':'A suggestion','source_ids':[]}})
    with pytest.raises(PermissionError):
        converse(repository,model,one,'outreach',{'message':'Ask this supplier','supplier_id':supplier,'request_key':'wrong-supplier'})
    assert not repository.database.fetch_all('SELECT * FROM agent_conversations WHERE case_id=?',(one,))


def test_personas_and_conversations_respect_existing_access_controls(tmp_path):
    from security.test_settings_center import client_for, sign_in
    client=client_for(tmp_path)
    case=create_case(client.app.state.repository)
    _,csrf=sign_in(client,'owner','buyer',case_id=case,access_level='owner')
    result=client.put('/api/settings/preferences',headers={'X-CSRF-Token':csrf},json={'agent_personas':{'brief':'gen-1'}})
    assert result.status_code==200
    _,other_csrf=sign_in(client,'viewer','reviewer',case_id=case)
    assert client.get('/api/settings/preferences').json()['values']['agent_personas']=={}
    response=client.post(f'/api/cases/{case}/agents/brief/conversation',headers={'X-CSRF-Token':other_csrf},json={'message':'Try a request','request_key':'read-only-attempt'})
    assert response.status_code==403
    assert not client.app.state.repository.database.fetch_all('SELECT * FROM agent_conversations')


def test_backend_import_does_not_initialize_runtime_data(tmp_path):
    import os
    import subprocess
    import sys
    database=tmp_path/'must-not-exist.sqlite'
    result=subprocess.run([sys.executable,'-c','import saqr.api.app'],env={**os.environ,'SAQR_DATABASE_PATH':str(database)},capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    assert not database.exists()


def test_existing_conversation_schema_upgrades_without_replacing_cases(tmp_path):
    import shutil
    from pathlib import Path
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    migrations=Path(__file__).parents[2]/'backend/migrations'
    previous=tmp_path/'previous';previous.mkdir()
    for path in sorted(migrations.glob('*.sql')):
        if path.name<'013':shutil.copy2(path,previous/path.name)
    database=Database(tmp_path/'old.sqlite',migrations_path=previous);database.migrate()
    repo=CaseRepository(database);case=create_case(repo)
    assert 'supplier_id' not in [row['name'] for row in database.fetch_all('PRAGMA table_info(agent_conversations)')]
    upgraded=Database(database.path);upgraded.migrate()
    assert 'supplier_id' in [row['name'] for row in upgraded.fetch_all('PRAGMA table_info(agent_conversations)')]
    assert CaseRepository(upgraded).require_case(case)['title']=='Test sourcing case'


def test_role_guidance_uses_the_next_two_material_questions_and_keeps_authority(repository):
    import json
    from saqr.workflows.agent_conversation import ROLE_GUIDANCE
    case = create_case(repository)
    class CaptureModel(ReplayModelService):
        def __init__(self): self.requests = []
        def complete(self, request):
            self.requests.append(request)
            return ModelResponse({'reply': 'Which event service and city do you need?', 'source_ids': []}, 'development_replay', 'guidance', '1', 1)
    model = CaptureModel()
    for role in ['brief', 'qualification', 'outreach', 'comparison']:
        before = repository.get_case_view(case)
        turn = converse(repository, model, case, role, {'message': 'Events companies', 'request_key': role+'-guidance'})
        request = model.requests[-1]
        assert request.prompt_version == 'agent-conversation-v5'
        assert ROLE_GUIDANCE[role] in request.prompt
        assert 'at most two short questions' in request.prompt
        assert 'repeat details already supplied' in request.prompt
        assert 'cannot search, upload, qualify, change requirements' in request.prompt
        assert json.loads(request.prompt.split('\n', 1)[1])['buyer_message'] == 'Events companies'
        assert turn['status'] == 'succeeded'
        after = repository.get_case_view(case)
        for key in ['requirements', 'suppliers', 'quotations', 'messages', 'mandate']:
            assert after[key] == before[key]
    assert len(model.requests) == 4


def test_case_list_exposes_chat_metadata_without_message_content_or_new_model_calls(client):
    class CountingReplay(ReplayModelService):
        calls = 0

        def complete(self, request):
            self.calls += 1
            return super().complete(request)

    model = CountingReplay({'agent_conversation': {'reply': 'Private reply marker', 'source_ids': []}})
    client.app.state.flow.model = model
    case = client.post('/api/demo').json()
    case_id = case['id']
    assert next(c for c in client.get('/api/cases').json() if c['id'] == case_id)['conversation_activity'] == {}
    for number in range(2):
        response = client.post(f'/api/cases/{case_id}/agents/brief/conversation', json={
            'message': 'Unique conversation message marker', 'request_key': f'index-turn-{number}'})
        assert response.status_code == 200
    calls = model.calls
    summaries = client.get('/api/cases').json()
    record = next(c for c in summaries if c['id'] == case_id)
    chat = record['conversation_activity']['brief']
    assert chat['turn_count'] == 2
    assert chat['status'] == 'succeeded'
    assert chat['updated_at']
    assert set(chat) == {'status', 'updated_at', 'turn_count', 'is_current'}
    assert chat['is_current'] is True
    assert 'Private reply marker' not in str(summaries)
    assert 'Unique conversation message marker' not in str(summaries)
    assert model.calls == calls


def test_conversation_prompt_names_exact_citation_allowlist_without_widening_it(repository):
    import json
    from saqr.workflows.agent_conversation import conversation_request
    case = create_case(repository)
    request, allowed = conversation_request(repository, case, 'qualification', 'What evidence is missing?', None)
    payload = json.loads(request.prompt.split('\n', 1)[1])
    assert payload['case']['allowed_citation_ids'] == sorted(allowed) == []
    assert 'empty source_ids array' in request.prompt
    assert 'working fact ID' in request.prompt
    assert 'do not establish supplier capability' in request.prompt
    assert request.max_output_tokens == 1024
    assert request.timeout_seconds == 35
    assert request.prompt_version == 'agent-conversation-v5'
    # Invalid citations are still rejected, never repaired or removed.
    model = ReplayModelService({'agent_conversation': {'reply': 'Unsupported', 'source_ids': [case]}})
    turn = converse(repository, model, case, 'qualification', {'message': 'Explain the missing evidence', 'request_key': 'invalid-citation'})
    assert turn['status'] == 'failed'
    assert 'unavailable source' in turn['error']
    assert not turn['reply']

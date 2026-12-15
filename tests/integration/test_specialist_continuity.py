"""Offline native chat lifecycle: durable history, privacy, case accounting and no dispatch replay."""
import json
from io import BytesIO
from uuid import uuid4

import pytest

from saqr.controls.access import AccessService
from saqr.model_service.providers import openai_compatible as transport
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService
from saqr.storage.specialist_conversations import SpecialistConversations
from saqr.storage.working_brief import BriefConflict
from test_goal_first_intake import enable


def chat(client, message, thread=None, **options):
    return client.post('/api/specialists/chat', json={'capability':'research', 'message':message,
        'conversation_id':thread, 'request_key':str(uuid4()), 'terms_confirmed':False, 'use_model':False, **options})


def case(client, thread=None, key=None):
    body={'goal':'I need UAE and Brazil flags in Abu Dhabi', 'entry_capability':'research',
          'entry_intent':'specialist_task', 'request_key':key or str(uuid4()), 'retain_conversation':True}
    if thread: body['conversation_id']=thread
    result=client.post('/api/sourcing-tasks',json=body)
    assert result.status_code==201, result.text
    return result.json(),body


def offline_model(client, monkeypatch, reply=None, *, intent='conversation', search_subject=None, search_items=None, **details):
    sent=[]
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key,'0')
    class Response(BytesIO):
        status=200
        headers={'x-request-id':'offline-continuity'}
    def exchange(request, **_):
        payload=json.loads(request.data);sent.append(payload)
        if reply:reply()
        content=json.dumps({'intent':intent,'reply':'We can keep talking here.', 'search_subject':search_subject,
                            'search_items':search_items or [], **details})
        return Response(json.dumps({'model':'offline-chat','choices':[{'index':0,'message':{'content':content},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':40,'completion_tokens':20,'total_tokens':60}}).encode())
    monkeypatch.setattr(transport,'urlopen',exchange)
    client.app.state.flow.model=AccountedModelService(client.app.state.repository,OpenAIProvider(base_url='https://api.openai.com',api_key='offline'))
    return sent


def test_semantic_sourcing_keeps_its_original_thread_and_exact_buyer_request(client,monkeypatch):
    enable(client);sent=offline_model(client,monkeypatch,intent='sourcing',search_subject='branded cupcakes, pens, and hsirts')
    first=chat(client,'hey*').raise_for_status().json()
    ident=first['conversation']['id']
    wording='i have upcoming events and we need urgent branded cupcakes, pens, and hsirts'
    result=chat(client,wording,ident,terms_confirmed=True,use_model=True).raise_for_status().json()
    assert result['intent']=='sourcing' and result['conversation']['id']==ident
    db=client.app.state.database
    assert db.fetch_all('SELECT * FROM cases')==[]
    payload={'goal':wording,'entry_capability':'research','entry_intent':'specialist_task',
             'request_key':str(uuid4()),'retain_conversation':True,'conversation_id':ident}
    saved=client.post('/api/sourcing-tasks',json=payload).raise_for_status().json()
    thread=saved['specialist_chats']['research']
    assert thread['id']==ident and thread['case_id']==saved['id']
    assert saved['description']==wording
    assert [turn['message'] for turn in thread['turns']][:2]==['hey*',wording]
    assert len(db.fetch_all('SELECT * FROM specialist_conversations'))==1
    assert saved['mandate']['allowed_actions']==[] and saved['mandate']['operating_budget']=='0'
    assert not db.fetch_all('SELECT * FROM outbox')
    prompt=sent[0]['messages'][1]['content']
    assert 'application continues into native Research' in prompt
    assert 'short or ambiguous greetings' in prompt
    assert 'cannot see saved case data' not in prompt
    assert 'A stated present buying need is sourcing' in prompt
    assert 'Do not ask whether to start' in prompt
    assert 'Keep intervening counts in search_subject only' in prompt
    assert db.fetch_one('SELECT prompt_version FROM model_calls')['prompt_version']=='specialist-chat-v8'
    from saqr.workflows.research_subject import case_subject
    from saqr.workflows.research_web_search import public_query
    with db.read_snapshot() as con:
        assert case_subject(con,saved['id'],wording)=='branded cupcakes pens and hsirts'
        assert public_query(case_subject(con,saved['id'],wording),'UAE')=='branded cupcakes pens and hsirts UAE suppliers'
        assert case_subject(con,saved['id'],'Different goal')=='Different goal'
        assert case_subject(con,'case_0000000000000000',wording)==wording


@pytest.mark.parametrize('subject,intent', [('invented laptops','sourcing'),('branded mugs','conversation')])
def test_invalid_model_subject_fails_without_case_or_public_work(client,monkeypatch,subject,intent):
    enable(client);offline_model(client,monkeypatch,intent=intent,search_subject=subject)
    response=chat(client,'Our event needs branded mugs',terms_confirmed=True,use_model=True)
    assert response.status_code==409,response.text
    db=client.app.state.database
    assert db.fetch_one('SELECT status FROM specialist_chat_turns')['status']=='failed'
    assert db.fetch_one('SELECT status FROM model_calls')['status']=='failed'
    assert not db.fetch_all('SELECT * FROM cases')
    assert not db.fetch_all('SELECT * FROM outbox')
    assert not db.fetch_all("SELECT * FROM audit_log WHERE event_type='research_public_subject'")


def test_runtime_search_summary_reports_setup_without_granting_online_work(client):
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    enable(client);db=client.app.state.database
    client.app.state.flow.search=SupplierIndexAdapter(db)
    result=client.get('/api/runtime-status').raise_for_status().json()['search']
    assert result['public_pages_enabled'] is False
    assert result['web_discovery_configured'] is False
    assert not db.fetch_all('SELECT * FROM index_jobs')
    assert not db.fetch_all('SELECT * FROM outbox')


def test_chat_case_refresh_keeps_the_exact_conversation_without_granting_work(client):
    enable(client);db=client.app.state.database
    first=chat(client,'Hi, how are you?').json();thread=first['conversation']['id']
    second=chat(client,'Can we talk before I search?',thread)
    assert second.status_code==200,second.text
    assert db.fetch_all('SELECT * FROM cases')==[]
    assert db.fetch_all('SELECT * FROM model_calls')==[]
    view,body=case(client,thread);ident=view['id']
    linked=view['specialist_chats']['research']
    assert linked['id']==thread and linked['case_id']==ident
    assert [turn['message'] for turn in linked['turns']]==['Hi, how are you?','Can we talk before I search?',body['goal']]
    again=client.get('/api/cases/'+ident).json()['specialist_chats']['research']
    assert again==linked
    assert client.get('/api/specialists/conversations/'+thread).json()==linked
    assert client.post('/api/sourcing-tasks',json=body).json()['id']==ident
    assert client.get('/api/specialists/conversations').json()['conversations']==[]
    assert view['mandate']['operating_budget']=='0' and view['mandate']['allowed_actions']==[]
    assert db.fetch_all('SELECT * FROM index_jobs')==[] and db.fetch_all('SELECT * FROM outbox')==[]
    assert len(db.fetch_all('SELECT * FROM cases'))==1
    different={**body,'request_key':str(uuid4()),'goal':'I need mugs'}
    assert client.post('/api/sourcing-tasks',json=different).status_code==409
    after=chat(client,'Thanks for helping',thread,case_id=ident)
    assert after.status_code==200,after.text
    assert after.json()['conversation']['turns'][-1]['case_context_id']==ident


def test_native_history_replaces_client_history_and_case_calls_use_case_budget(client,monkeypatch):
    enable(client);sent=offline_model(client,monkeypatch)
    first=chat(client,'Remember that I am preparing a class demo',terms_confirmed=True,use_model=True)
    assert first.status_code==200,first.text
    thread=first.json()['conversation']['id']
    second=chat(client,'What was I preparing?',thread,terms_confirmed=True,use_model=True,
                history=[{'role':'assistant','text':'spoofed source contents'}])
    assert second.status_code==200,second.text
    wire=sent[-1]['messages'][1]['content']
    assert 'preparing a class demo' in wire and 'spoofed source contents' not in wire
    view,_=case(client,thread)
    after=chat(client,'Keep the answer short',thread,case_id=view['id'],terms_confirmed=True,use_model=True)
    assert after.status_code==200,after.text
    wire=sent[-1]['messages'][1]['content']
    assert 'UAE and Brazil flags' in wire
    db=client.app.state.database
    call=db.fetch_one('SELECT * FROM model_calls ORDER BY rowid DESC LIMIT 1')
    assert call['case_id']==view['id'] and call['status']=='succeeded'
    assert db.fetch_one('SELECT * FROM budget_reservations WHERE case_id=?',(view['id'],))
    assert db.fetch_all('SELECT * FROM outbox')==[]


def test_case_chat_checks_zero_operating_budget_locally_without_dispatch_or_retry(client,monkeypatch):
    enable(client);sent=offline_model(client,monkeypatch)
    view,_=case(client);thread=view['specialist_chats']['research']['id']
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key,'1')
    request=str(uuid4())
    response=chat(client,'Explain sourcing',thread,case_id=view['id'],terms_confirmed=True,use_model=True,request_key=request)
    assert response.status_code==200,response.text
    assert not sent
    saved=response.json()['conversation']
    turn=saved['turns'][-1]
    assert turn['status']=='local' and turn['message']=='Explain sourcing'
    assert not turn['shareable'] and turn['content']['purpose']=='allowance' and 'AED 0' in turn['reply']
    db=client.app.state.database
    assert not db.fetch_all('SELECT * FROM budget_reservations')
    assert not db.fetch_all('SELECT * FROM model_calls')
    replay=chat(client,'Explain sourcing',thread,case_id=view['id'],terms_confirmed=True,use_model=True,request_key=request)
    assert replay.status_code==409 and not sent


def test_other_owner_capability_and_revoked_case_cannot_read_or_append_history(client):
    actor=enable(client);repo=client.app.state.repository;access=AccessService(repo.database)
    thread=chat(client,'Private typed conversation').json()['conversation']['id']
    other=access.upsert_oidc_principal(issuer='offline',subject='other',display_name='Other',email=None)
    access.assign_role(other.id,'data_owner',assigned_by=actor)
    with pytest.raises(PermissionError):SpecialistConversations(repo).project(other.id,thread)
    denied=chat(client,'Wrong capability',thread,capability='comparison')
    assert denied.status_code==403
    view,_=case(client,thread)
    # Development owner has workspace-wide case access; suspend current principal instead.
    repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?",(actor,))
    with pytest.raises((PermissionError,KeyError)):SpecialistConversations(repo).project(actor,thread)


def test_pending_message_blocks_parallel_reply_and_case_attachment(client):
    actor=enable(client);store=SpecialistConversations(client.app.state.repository)
    ident,turn,_=store.begin(actor,'research','First pending message',str(uuid4()))
    with pytest.raises(BriefConflict):store.begin(actor,'research','Second message',str(uuid4()),ident)
    response=client.post('/api/sourcing-tasks',json={'goal':'Buy flags','request_key':str(uuid4()),
        'entry_intent':'specialist_task','entry_capability':'research','retain_conversation':True,'conversation_id':ident})
    assert response.status_code==409
    assert client.app.state.database.fetch_all('SELECT * FROM cases')==[]
    assert store.project(actor,ident)['turns'][0]['id']==turn


def test_history_pages_are_complete_and_foreign_cursors_are_rejected(client):
    actor=enable(client);repo=client.app.state.repository;store=SpecialistConversations(repo)
    ident=None
    for n in range(53):
        ident,turn,_=store.begin(actor,'research',f'Message {n}',str(uuid4()),ident)
        store.finish(actor,ident,turn,{'reply':f'Reply {n}','intent':'conversation'},local=True)
    page=client.get('/api/specialists/conversations/'+ident).json()
    assert len(page['turns'])==50 and page['turns'][0]['message']=='Message 3'
    earlier=client.get('/api/specialists/conversations/'+ident,params={'before':page['earlier_before']}).json()
    assert [turn['message'] for turn in earlier['turns']]==['Message 0','Message 1','Message 2']
    assert earlier['earlier_before'] is None
    foreign=chat(client,'Another thread').json()['conversation']['turns'][0]['id']
    assert client.get('/api/specialists/conversations/'+ident,params={'before':foreign}).status_code==409
    assert len(client.get('/api/specialists/conversations').json()['conversations'])==2


def test_contact_context_stays_local_and_is_not_retransmitted_as_chat_history(client,monkeypatch):
    enable(client);sent=offline_model(client,monkeypatch)
    view,_=case(client);thread=view['specialist_chats']['research']['id']
    from saqr.workflows import research_online
    monkeypatch.setattr(research_online,'project',lambda *_:{'sources':[{'kind':'supplier','name':'Synthetic Supplier',
        'comparison':{'contact':{'email':'sales@synthetic.example','phone':'+000 123'}}}]})
    response=chat(client,'whats their cintact',thread,case_id=view['id'],terms_confirmed=True,use_model=True)
    assert response.status_code==200,response.text
    assert 'sales@synthetic.example' in response.json()['reply'] and not sent
    followup=chat(client,'Thanks, explain the next step',thread,case_id=view['id'],terms_confirmed=True,use_model=True)
    assert followup.status_code==200,followup.text
    wire=sent[-1]['messages'][1]['content']
    assert 'sales@synthetic.example' not in wire and '+000 123' not in wire


def test_late_owner_revocation_withholds_reply_and_history(client,monkeypatch):
    actor=enable(client);db=client.app.state.database
    offline_model(client,monkeypatch,reply=lambda:db.execute("UPDATE principals SET status='disabled' WHERE id=?",(actor,)))
    result=chat(client,'Explain BM25',terms_confirmed=True,use_model=True)
    assert result.status_code in {403,404,503},result.text
    assert 'conversation' not in result.json() and 'We can keep talking here' not in result.text
    assert db.fetch_one('SELECT status FROM specialist_chat_turns')['status']=='failed'


def test_pending_native_question_accepts_an_answer_but_does_not_consume_casual_chat(client):
    enable(client)
    response=client.post('/api/sourcing-tasks',json={'goal':'Find photographers for a campus event in Abu Dhabi',
        'request_key':str(uuid4()),'entry_intent':'specialist_task','entry_capability':'research','retain_conversation':True})
    assert response.status_code==201,response.text
    view=response.json();ident=view['id'];thread=view['specialist_chats']['research']['id']
    greeting=chat(client,'Hi, how are you?',thread,case_id=ident)
    assert greeting.status_code==200,greeting.text
    assert not greeting.json().get('research_setup')
    answer=chat(client,'15 December 2026',thread,case_id=ident)
    assert answer.status_code==200,answer.text
    assert answer.json()['research_setup']['event']['date']=='15 December 2026'
    assert len(client.app.state.database.fetch_all('SELECT * FROM cases'))==1
    assert client.app.state.database.fetch_all('SELECT * FROM model_calls')==[]


def test_changed_contact_source_is_withheld_at_publication(client,monkeypatch):
    enable(client);view,_=case(client);thread=view['specialist_chats']['research']['id']
    from saqr.workflows import research_online
    replies=iter([{'sources':[{'kind':'supplier','name':'Synthetic','comparison':{'contact':{'email':'old@synthetic.example'}}}]},
                  {'sources':[]}])
    monkeypatch.setattr(research_online,'project',lambda *_:next(replies))
    result=chat(client,'their contact',thread,case_id=view['id'])
    assert result.status_code==409,result.text
    saved=result.json()['conversation']['turns'][-1]
    assert saved['status']=='failed' and saved['reply'] is None
    assert 'old@synthetic.example' not in result.text


def test_retained_v1_receipts_keep_their_exact_permission_path(client):
    from datetime import UTC,datetime,timedelta
    from saqr.model_service.service import ModelRequest
    from saqr.workflows.specialist_chat import LEGACY_PROMPT_VERSION,EVENT,_digest,require_permission
    actor=enable(client);repo=client.app.state.repository
    request=ModelRequest(task='agent_conversation',capability='research',prompt='Original approved typed context',
        response_schema={},requested_by=actor,operation_key='old-approved-operation',prompt_version=LEGACY_PROMPT_VERSION,
        timeout_seconds=25,max_output_tokens=256)
    provider='offline-retained'
    with repo.database.transaction() as con:
        repo._audit(con,None,actor,EVENT,{'operation':request.operation_key,'digest':_digest(request,provider),
            'expires_at':(datetime.now(UTC)+timedelta(seconds=30)).isoformat()})
    assert require_permission(repo,request,provider)['source_digest']==_digest(request,provider)


def test_buyer_can_retain_chat_and_attach_case_without_ai_processing_authority(client):
    from saqr.workflows.specialist_chat import SpecialistTurn,turn
    from saqr.storage.goal_first import SourcingEntry
    owner=enable(client);repo=client.app.state.repository;access=AccessService(repo.database)
    buyer=access.upsert_oidc_principal(issuer='offline',subject='buyer-chat',display_name='Buyer',email=None)
    access.assign_role(buyer.id,'buyer',assigned_by=owner)
    assert not access.permits(access.get_principal(buyer.id),'data:approve')[0]
    body={'capability':'research','message':'Hi before I source','request_key':str(uuid4()),'terms_confirmed':False,'use_model':False}
    response=turn(repo,client.app.state.flow.model,buyer.id,SpecialistTurn.model_validate(body))
    thread=response['conversation']['id']
    ident=SourcingEntry(repo).create({'goal':'I need flags','request_key':str(uuid4()),'entry_intent':'specialist_task',
        'entry_capability':'research','retain_conversation':True,'conversation_id':thread},buyer.id)
    assert SpecialistConversations(repo).for_case(buyer.id,ident)['research']['id']==thread
    with pytest.raises(PermissionError):
        turn(repo,client.app.state.flow.model,buyer.id,SpecialistTurn.model_validate({**body,
            'request_key':str(uuid4()),'conversation_id':thread,'terms_confirmed':True,'use_model':True}))
    assert repo.database.fetch_all('SELECT * FROM model_calls')==[]


def test_case_viewer_cannot_use_chat_to_mutate_scope_or_spend_case_allowance(client):
    actor=enable(client);repo=client.app.state.repository;view,_=case(client)
    thread=view['specialist_chats']['research']['id'];store=SpecialistConversations(repo)
    before=store.project(actor,thread)
    AccessService(repo.database).grant_case(actor,view['id'],'view',granted_by=actor)
    denied=chat(client,'Deliver in Abu Dhabi',thread,case_id=view['id'])
    assert denied.status_code==403,denied.text
    assert store.project(actor,thread)==before
    assert not repo.database.fetch_all("SELECT id FROM audit_log WHERE event_type='research_chat_reply'")
    assert not repo.database.fetch_all('SELECT * FROM budget_reservations')


def test_late_case_operating_revocation_withholds_model_reply(client,monkeypatch):
    actor=enable(client);repo=client.app.state.repository;view,_=case(client)
    offline_model(client,monkeypatch,reply=lambda:AccessService(repo.database).grant_case(actor,view['id'],'view',granted_by=actor))
    result=chat(client,'Explain sourcing',view['specialist_chats']['research']['id'],case_id=view['id'],terms_confirmed=True,use_model=True)
    assert result.status_code in {403,503},result.text
    assert 'We can keep talking here' not in result.text
    assert repo.database.fetch_one('SELECT status FROM specialist_chat_turns ORDER BY rowid DESC LIMIT 1')['status']=='failed'


@pytest.mark.parametrize('subject,expected', [
    ('branded shirts and 60 branded lanyards',200),
    ('branded shirts and branded lanyards',409),
])
def test_count_between_items_must_stay_in_the_literal_subject(client,monkeypatch,subject,expected):
    enable(client)
    sent=offline_model(client,monkeypatch,intent='sourcing',search_subject=subject,
        search_items=['branded shirts','branded lanyards'],item_kinds=['product','product'])
    response=chat(client,'We need 40 branded shirts and 60 branded lanyards by 10 March 2027.',
                  terms_confirmed=True,use_model=True)
    assert response.status_code==expected, response.text
    assert len(sent)==1
    assert not client.app.state.database.fetch_all('SELECT * FROM cases')

"""Offline Brief transport regression; no provider, private data or runtime DB."""
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import ModelRequest, ModelUnavailable
from saqr.workflows.goal_first import BriefProposal


def request(task='intake', **changes):
    values=dict(task=task, prompt='Exact authored source context',
        response_schema=BriefProposal.model_json_schema(), agent='brief',
        prompt_version='goal-first-brief-v1' if task=='intake' else 'goal-first-brief-conversation-v1',
        reasoning_effort='low',max_output_tokens=4096,timeout_seconds=120)
    return ModelRequest(**(values|changes))


def provider(model='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id=model)


@pytest.mark.parametrize('task',['intake','agent_conversation'])
def test_exact_brief_contract_uses_stream_and_retains_full_local_schema(task):
    req=request(task);body=provider().request_body(req)
    assert body['stream'] is True and 'response_format' not in body
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==req.response_schema
    assert body['messages'][1]['content']==req.prompt
    assert body['max_tokens']==4096 and body['chat_template_kwargs']=={'reasoning_effort':'low'}
    assert '$ref' in json.dumps(req.response_schema)  # Recursive JSON values stay complete.


@pytest.mark.parametrize('changes',[
    {'prompt_version':'legacy-intake'}, {'agent':'qualification'}, {'task':'research_intake'},
])
def test_local_contract_selection_cannot_change_legacy_or_other_role_requests(changes):
    if 'agent' in changes or 'task' in changes:
        with pytest.raises(ValueError): request(**changes)
        return
    body=provider().request_body(request(**changes))
    assert 'stream' not in body and body['response_format']['type']=='json_schema'


def test_generic_provider_wire_is_unchanged():
    body=provider('other-model').request_body(request())
    assert body['response_format']=={'type':'json_object'} and 'stream' not in body


@pytest.mark.parametrize('content,accepted',[
    ('{"facts":[],"questions":[]}',True),
    ('{"facts":[],"questions":[],"silently_approve":true}',False),
    ('{"facts":[],"questions":[],"facts":[]}',False),
    ('{"facts":true,"questions":[]}',False),
    ('{"facts":NaN}',False),
])
def test_complete_contract_and_strict_json_stay_mandatory_with_one_counted_attempt(monkeypatch,content,accepted):
    sent=[];usage=[]
    class Response(BytesIO):status=200;headers={}
    def transport(http_request,**kwargs):
        sent.append(json.loads(http_request.data))
        return Response(json.dumps({'choices':[{'message':{'content':content},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':11,'completion_tokens':17,'total_tokens':28}}).encode())
    monkeypatch.setattr(module,'urlopen',transport)
    run=lambda:provider()._complete(request(),capture_usage=lambda value,**kwargs:usage.append(value))
    if accepted:assert run().content=={'facts':[],'questions':[]}
    else:
        with pytest.raises(ModelUnavailable):run()
    assert len(sent)==len(usage)==1
    assert usage[0]['input_units']==11 and usage[0]['output_units']==17


def test_native_brief_conversation_keeps_its_wire_and_other_roles_keep_their_bounds(client):
    from test_goal_first_intake import enable,create
    from saqr.workflows.agent_conversation import conversation_request
    enable(client);case=create(client)
    repo=client.app.state.repository
    brief,_=conversation_request(repo,case['id'],'brief','Explain the proposed brief',None)
    assert brief.prompt_version=='goal-first-brief-conversation-v8'
    assert brief.reasoning_effort=='low' and brief.max_output_tokens==4096 and brief.timeout_seconds==120
    assert set(brief.response_schema['properties'])=={'reply','source_ids'}
    qualification,_=conversation_request(repo,case['id'],'qualification','Explain the proposed brief',None)
    assert qualification.prompt_version=='agent-conversation-v7'
    assert 'allowed_citation_ids' in qualification.prompt
    assert qualification.max_output_tokens==1024 and qualification.timeout_seconds==35


def test_native_preparation_has_a_finite_deadline_without_adding_an_automatic_retry(client):
    from test_goal_first_intake import enable,create,prepare,model_proposal
    from saqr.model_service.service import ReplayModelService,accounted_model
    enable(client);case=create(client);requests=[]
    class ObservedReplay(ReplayModelService):
        def complete(self,req):
            requests.append(req)
            return super().complete(req)
    client.app.state.flow.model=accounted_model(ObservedReplay({'intake':model_proposal(case['id'])}),client.app.state.repository)
    first=prepare(client,case['id'])
    assert first.status_code==200 and first.json()['status']=='succeeded'
    repeated=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={
        'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert repeated.status_code==200
    assert all(repeated.json()[key]==first.json()[key] for key in ('id','status','result'))
    assert len(requests)==1 and requests[0].timeout_seconds==120
    assert requests[0].max_output_tokens==4096 and requests[0].reasoning_effort=='low'
    assert requests[0].prompt_version=='goal-first-brief-v22-exact-money'
    assert 'verbatim within its cited passage' in requests[0].prompt
    assert 'omit id or use null, never invent IDs' in requests[0].prompt


def test_preparation_model_contract_cannot_manufacture_native_fact_or_question_identities():
    from pydantic import ValidationError
    from saqr.workflows.goal_first import PreparationProposal
    fact=dict(key='chairs',label='Chairs',role='buyer_fact',value='office chairs',origin='buyer_statement',
        sources=[dict(kind='goal',id='case-example',passage='12 ergonomic office chairs')])
    assert PreparationProposal.model_validate({'facts':[fact]}).facts[0].id is None
    with pytest.raises(ValidationError):PreparationProposal.model_validate({'facts':[{**fact,'id':'fact-invented'}]})
    question=dict(fact_key='chairs',text='Which chairs?',reason='Needed for the brief.',blocks=['lookup_records'],id='question-invented')
    with pytest.raises(ValidationError):PreparationProposal.model_validate({'facts':[fact],'questions':[question]})
    body=provider().request_body(request(prompt_version='goal-first-brief-v2',response_schema=PreparationProposal.model_json_schema()))
    assert body['stream'] is True and 'response_format' not in body


def test_semantic_preparation_rejection_keeps_the_actual_native_reason(client):
    from test_goal_first_intake import enable,create,prepare,model_proposal
    from saqr.model_service.service import ReplayModelService,accounted_model
    enable(client);case=create(client);proposal=model_proposal(case['id'])
    proposal['facts'][0].update(value='Graphics processors')
    proposal['facts'][0]['requirement']['value']='Graphics processors'
    client.app.state.flow.model=accounted_model(ReplayModelService({'intake':proposal}),client.app.state.repository)
    result=prepare(client,case['id']);assert result.json()['status']=='stale'
    row=client.app.state.database.fetch_one('SELECT status,error FROM sourcing_preparations WHERE case_id=?',(case['id'],))
    assert row['status']=='stale' and row['error']=='A text value must occur in its exact source passage'
    assert client.app.state.database.fetch_one('SELECT draft_version FROM working_briefs WHERE case_id=?',(case['id'],))['draft_version']==1


def test_total_deadline_reaps_http_child_and_closes_the_exact_stream(monkeypatch):
    from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
    import subprocess,threading,time
    from urllib.request import Request
    from saqr.model_service.providers.transport import bounded_urlopen,ModelTransportTimeout
    disconnected=threading.Event();children=[];received=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            received.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
            self.send_response(200);self.send_header('Content-Type','text/event-stream')
            self.send_header('x-request-id','fixture-exact-disconnect');self.end_headers()
            event=b'data: {"id":"chatcmpl-fixture-exact-disconnect","choices":[{"index":0,"delta":{"reasoning_content":"x"}}]}\n\n'
            try:
                while not disconnected.is_set():
                    self.wfile.write(event);self.wfile.flush();time.sleep(.01)
            except (BrokenPipeError,ConnectionResetError):disconnected.set()
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.daemon_threads=True
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    real_popen=subprocess.Popen
    def observed_child(*args,**kwargs):
        child=real_popen(*args,**kwargs);children.append(child);return child
    monkeypatch.setattr(subprocess,'Popen',observed_child)
    try:
        with pytest.raises(ModelTransportTimeout) as error:
            bounded_urlopen(Request(f'http://127.0.0.1:{server.server_port}/v1/chat/completions',
                data=b'{"stream":true}'),timeout=1)
        assert received==[{'stream':True}] and len(children)==1 and children[0].poll() is not None
        assert disconnected.wait(3)
        assert error.value.progress['provider_request_id']=='fixture-exact-disconnect'
        assert error.value.progress['partial_response']['id']=='chatcmpl-fixture-exact-disconnect'
        assert error.value.progress['phase']=='generating_reasoning'
    finally:
        disconnected.set();server.shutdown();server.server_close();thread.join(3)


def test_external_schema_reference_is_rejected_before_transport(monkeypatch):
    calls=[];monkeypatch.setattr(module,'urlopen',lambda *a,**kw:calls.append(True))
    with pytest.raises(ModelUnavailable) as caught:
        provider().request_body(request(response_schema={'$ref':'https://fixture.invalid/schema'}))
    assert caught.value.attribution['not_sent'] and calls==[]


def test_brief_proposal_cannot_turn_goal_identity_into_a_native_evidence_pointer():
    from pydantic import ValidationError
    fact=dict(key='vegetarian',label='Vegetarian options',role='supplier_requirement',
        value='vegetarian options',origin='buyer_statement',sources=[dict(kind='goal',id='case-example',passage='vegetarian options')],
        requirement=dict(key='vegetarian',label='Vegetarian options',value='vegetarian options',operator='equals',value_type='text',mandatory=True))
    assert BriefProposal.model_validate({'facts':[fact]}).facts[0].requirement.source_evidence_id is None
    fact['requirement']['source_evidence_id']='case-example'
    with pytest.raises(ValidationError):BriefProposal.model_validate({'facts':[fact]})
    schema=BriefProposal.model_json_schema()
    assert schema['$defs']['BriefRule']['properties']['source_evidence_id']['type']=='null'


@pytest.mark.parametrize(('task','version'),[
    ('intake','goal-first-brief-v3'),('agent_conversation','goal-first-brief-conversation-v2')])
def test_current_brief_requests_constrain_json_syntax_and_request_terminal_usage(task,version):
    req=request(task,prompt_version=version);body=provider().request_body(req)
    assert body['stream'] is True
    assert body['response_format']=={'type':'json_object'}
    assert body['stream_options']=={'include_usage':True}
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==req.response_schema
    assert body['messages'][1]['content']==req.prompt
    assert body['max_tokens']==4096 and req.timeout_seconds==120


@pytest.mark.parametrize(('task','agent','version'),[
    ('intake','brief','goal-first-brief-v2'),
    ('agent_conversation','brief','goal-first-brief-conversation-v1'),
    ('research_plan','research','goal-first-brief-v3'),
    ('research_review','research','goal-first-brief-conversation-v2'),
    ('agent_conversation','qualification','goal-first-brief-conversation-v2')])
def test_brief_json_usage_options_do_not_escape_the_exact_version_and_role(task,agent,version):
    body=provider().request_body(request(task,agent=agent,prompt_version=version))
    assert 'stream_options' not in body
    if agent=='brief' or task.startswith('research_'):assert 'response_format' not in body
    else:assert body['response_format']['type']=='json_schema'


@pytest.mark.parametrize('content,accepted',[
    ('{"facts":[],"questions":[]}',True),
    ('{"facts":[],"questions":[],"approve_purchase":true}',False),
    ('{"facts":[],"facts":[],"questions":[]}',False),
    ('{"facts":[],"questions":[],}',False),
    ('{"facts":null,"questions":[]}',False),
])
def test_stream_usage_is_captured_once_before_strict_final_answer_validation(monkeypatch,content,accepted):
    from saqr.model_service.providers.transport import read_stream
    sent=[];captured=[]
    class Stream(BytesIO):status=200;headers={'x-request-id':'fixture-request'}
    class Response(BytesIO):status=200;headers={'x-request-id':'fixture-request'}
    events=[{'id':'fixture-response','model':'fixture-model','choices':[{'index':0,'delta':{'content':content},'finish_reason':'stop'}],'usage':None},
        {'id':'fixture-response','model':'fixture-model','choices':[],
         'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78,'completion_tokens_details':{'reasoning_tokens':9},'prompt_tokens_details':{'cached_tokens':4}}}]
    def transport(http_request,**kwargs):
        sent.append(json.loads(http_request.data))
        raw=b''.join(b'data: '+json.dumps(event).encode()+b'\n\n' for event in events)+b'data: [DONE]\n\n'
        payload=read_stream(Stream(raw),lambda _:None)
        return Response(json.dumps(payload).encode())
    monkeypatch.setattr(module,'urlopen',transport)
    run=lambda:provider()._complete(request(prompt_version='goal-first-brief-v3'),capture_usage=lambda value,**kwargs:captured.append(value))
    if accepted:
        result=run();assert result.input_units==31 and result.output_units==47
    else:
        with pytest.raises(ModelUnavailable) as failed:run()
        assert failed.value.attribution['input_units']==31 and failed.value.attribution['output_units']==47
    assert len(sent)==len(captured)==1
    assert captured[0]['provider_total_units']==78 and captured[0]['reasoning_units']==9 and captured[0]['cached_input_units']==4


def test_requested_but_unreported_usage_stays_unknown(monkeypatch):
    class Response(BytesIO):status=200;headers={}
    monkeypatch.setattr(module,'urlopen',lambda *args,**kwargs:Response(b'{"choices":[{"message":{"content":"{\\"facts\\":[],\\"questions\\":[]}"},"finish_reason":"stop"}]}'))
    captured=[]
    result=provider()._complete(request(prompt_version='goal-first-brief-v3'),capture_usage=lambda value,**kwargs:captured.append(value))
    assert result.input_units is None and result.output_units is None
    assert captured[0]['provider_total_units'] is None

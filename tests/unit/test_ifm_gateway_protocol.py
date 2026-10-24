"""Offline protocol challenges. No network, runtime database or private suppliers."""
from io import BytesIO
from datetime import UTC, datetime, timedelta
from contextlib import contextmanager
from copy import deepcopy
import json, subprocess
import pytest
from saqr.model_service.providers import transport as module
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable


def chunk(delta=None,finish=None,**extra):
    return {'id':'public-response','model':'public-model','choices':[{'index':0,'delta':delta or {},'finish_reason':finish}],**extra}


class Stream(BytesIO):
    status=200
    headers={'x-request-id':'public-request'}


def stream(events,done=True):
    wire=b': public heartbeat\n\n'
    for e in events:wire+=b'data: '+(e.encode() if isinstance(e,str) else json.dumps(e).encode())+b'\n\n'
    if done:wire+=b'data: [DONE]\n\n'
    return Stream(wire)


def test_complete_stream_retains_exact_answer_and_usage_but_progress_contains_no_text():
    events=[chunk({'reasoning_content':'private scratch','reasoning':'private scratch'}),
        chunk({'content':'{"name":"'}),chunk({'content':'دبي"}'},'stop'),
        {'choices':[],'usage':{'prompt_tokens':7,'completion_tokens':9,'total_tokens':16}}]
    progress=[];r=module.read_stream(stream(events),lambda p:progress.append(deepcopy(p)))
    assert r['choices'][0]['message']=={'content':'{"name":"دبي"}','reasoning_content':'private scratch'}
    assert r['usage']['total_tokens']==16
    assert [p['phase'] for p in progress][:3]==['waiting_tokens','generating_reasoning','generating_answer']
    assert 'scratch' not in json.dumps(progress) and 'دبي' not in json.dumps(progress,ensure_ascii=False)


@pytest.mark.parametrize(('events','done'),[
    ([chunk({'content':'{"ok":true}'},'stop')],False),
    ([chunk({'content':'{"ok":true}'})],True),
    (['{"id":"a","id":"b","choices":[]}'],True),
    (['{"choices":[],"usage":{"completion_tokens":NaN}}'],True),
    ([{'choices':[{'index':1,'delta':{'content':'{}'},'finish_reason':'stop'}]}],True),
    ([chunk({'tool_calls':[{'index':0}]})],True),
    ([chunk({'reasoning_content':'one','reasoning':'different'})],True),
    ([{'choices':[{},{}]}],True),
    ([chunk({'content':'{}'}),{**chunk(finish='stop'),'id':'other-response'}],True),
    ([chunk({'content':'{}'},'stop'),chunk({'content':'late'})],True),
])
def test_incomplete_or_ambiguous_stream_never_becomes_an_answer(events,done):
    with pytest.raises(module.ModelTransportError):module.read_stream(stream(events,done),lambda p:None)


def test_length_outcome_is_retained_for_existing_native_output_limit_handling():
    r=module.read_stream(stream([chunk({'content':'{"partial":'},'length')]),lambda p:None)
    assert r['choices'][0]['finish_reason']=='length'


def test_usage_already_received_survives_an_incomplete_stream():
    events=[chunk({'content':'{}'},'stop'),{'choices':[],'usage':{'prompt_tokens':10,'completion_tokens':11}}]
    with pytest.raises(module.ModelTransportError) as caught:module.read_stream(stream(events,False),lambda p:None)
    assert caught.value.progress['partial_response']['usage']=={'prompt_tokens':10,'completion_tokens':11}
    assert caught.value.progress['partial_response']['choices'][0]['message']=={}


@pytest.mark.parametrize('cap',['wire','assembled'])
def test_stream_byte_bounds_are_enforced(cap,monkeypatch):
    monkeypatch.setattr(module,'MAX_STREAM_BYTES' if cap=='wire' else 'MAX_SUCCESS_BYTES',32 if cap=='wire' else 4)
    with pytest.raises(module.ModelTransportError):module.read_stream(stream([chunk({'content':'12345'},'stop')]),lambda p:None)


def test_timeout_kills_child_and_retains_only_metadata_received_before_kill(monkeypatch):
    class Process:
        killed=False
        def communicate(self,*a,**kw):
            if not self.killed:raise subprocess.TimeoutExpired('fixture',.1)
            return (json.dumps({'type':'progress','value':{'phase':'generating_reasoning','partial_response':{'usage':{'completion_tokens':23}}}})+'\n').encode(),b''
        def kill(self):self.killed=True
    process=Process();monkeypatch.setattr(module.subprocess,'Popen',lambda *a,**k:process)
    from urllib.request import Request
    with pytest.raises(module.ModelTransportTimeout) as caught:module.bounded_urlopen(Request('https://fixture.invalid',data=b'{}'),timeout=.1)
    assert process.killed and caught.value.progress['phase']=='generating_reasoning'
    assert caught.value.progress['partial_response']['usage']['completion_tokens']==23


@pytest.mark.parametrize('task',['research_plan','research_review'])
def test_gateway_requests_use_supported_streaming_without_the_rejected_flags(task):
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    body=p.request_body(ModelRequest(task,'Public text',{'type':'object'},session_id='a'*64))
    assert body['stream'] is True
    assert 'add_generation_prompt' not in body and 'continue_final_message' not in body
    assert [m['role'] for m in body['messages']]==['system','user']
    assert p.research_protocol['draft_reasoning_effort']=='low'


def test_other_tasks_and_providers_keep_their_original_wire_shape():
    ifm=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    generic=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='other')
    assert 'stream' not in ifm.request_body(ModelRequest('research_intake','Public text',{}))
    assert 'stream' not in generic.request_body(ModelRequest('research_plan','Public text',{}))


def test_routing_id_cannot_contain_an_account_case_name_or_arbitrary_text():
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    with pytest.raises(ModelUnavailable) as caught:p.request_body(ModelRequest('research_plan','Public text',{},session_id='case_private_account'))
    assert caught.value.attribution['not_sent']


@pytest.mark.parametrize('error',[{'code':'wrong_api_format'},'unstructured provider error'])
def test_http_error_shape_cannot_prevent_usage_capture(error,monkeypatch):
    from urllib.error import HTTPError
    from saqr.model_service.providers import openai_compatible as provider
    def rejected(request,*,timeout):
        raise HTTPError(request.full_url,400,'rejected',{},BytesIO(json.dumps({'error':error,'usage':{'prompt_tokens':2,'completion_tokens':0}}).encode()))
    monkeypatch.setattr(provider,'urlopen',rejected)
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B');observed=[]
    with pytest.raises(ModelUnavailable):p._complete(ModelRequest('research_plan','Public text',{}),capture_usage=lambda data,**kw:observed.append((data,kw)))
    assert len(observed)==1 and observed[0][0]['http_status']==400
    assert observed[0][0]['input_units']==2 and observed[0][1]['failed']
    assert observed[0][0]['provider_outcome']==('request_format_rejected' if isinstance(error,dict) else 'http_error')


def test_stream_timeout_reports_phase_and_known_usage_without_accepting_partial_text(monkeypatch):
    from saqr.model_service.providers import openai_compatible as provider
    def timedout(request,*,timeout):
        assert request.get_header('X-session-id')=='a'*64
        raise module.ModelTransportTimeout({'phase':'generating_answer','http_status':200,'provider_request_id':'public-request',
            'partial_response':{'usage':{'prompt_tokens':5,'completion_tokens':6},'choices':[{'message':{},'finish_reason':None}]}})
    monkeypatch.setattr(provider,'urlopen',timedout)
    p=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B');observed=[]
    with pytest.raises(ModelUnavailable):p._complete(ModelRequest('research_plan','Public text',{},session_id='a'*64),capture_usage=lambda data,**kw:observed.append(data))
    assert len(observed)==1 and observed[0]['provider_outcome']=='timeout_generating_answer'
    assert (observed[0]['input_units'],observed[0]['output_units'])==(5,6)


@pytest.mark.parametrize('remaining',[600,185])
def test_coordinator_covers_the_long_request_without_extending_its_deadline(remaining):
    from saqr.workflows import unified_research as u
    deadline=(datetime.now(UTC)+timedelta(seconds=remaining)).isoformat()
    class Connection:
        state={'deadline':deadline};last=None;runtime=False
        def execute(self,sql,args=()):
            self.runtime='runtime_control' in sql
            if sql.startswith('SELECT'):return self
            self.last=args;return self
        def fetchone(self):return {'state':'accepting'} if self.runtime else {'status':'running','state_json':json.dumps(self.state)}
    class Database:
        conn=Connection()
        @contextmanager
        def transaction(self):yield self.conn
    class Flow:
        database=Database();model_draft_timeout_seconds=180
    token=u._coordinate(Flow(),'case_fixture')
    state=json.loads(Flow.database.conn.last[0]);until=datetime.fromisoformat(state['_unified_coordinator']['until'])
    assert token and until<=datetime.fromisoformat(deadline)
    if remaining==600:assert 208<(until-datetime.now(UTC)).total_seconds()<=210
    else:assert state['_unified_coordinator']['until']==deadline

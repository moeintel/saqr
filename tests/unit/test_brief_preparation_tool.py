from conftest import legacy_model_request
"""One data-only preparation function response; authored offline streams only."""
from copy import deepcopy
from dataclasses import replace
from io import BytesIO
import json
from pathlib import Path
import runpy

import pytest

from saqr.model_service.providers import openai_compatible as provider_module
from saqr.model_service.providers import transport
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.storage.database import json_digest, json_text
from saqr.workflows.goal_first import preparation_schema
from test_brief_preparation_json import provider, request, canonical

TOOL=transport.BRIEF_PREPARATION_TOOL


@pytest.fixture(autouse=True)
def historical_tool_constructor(request,monkeypatch):
    if 'client' not in request.fixturenames:return
    from saqr.api import goal_first as api
    saved=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-canonical-example/before/backend/src/saqr/workflows/goal_first.py'
    monkeypatch.setattr(api,'GoalPreparation',runpy.run_path(str(saved))['GoalPreparation'])


def req(**changes):
    return replace(request(),**({'prompt_version':'goal-first-brief-v13','reasoning_effort':'high','response_schema':preparation_schema()}|changes))


class Stream(BytesIO):
    status=200
    headers={'x-request-id':'authored-tool-request'}


def chunk(delta=None,finish=None):
    return {'id':'authored-tool-response','model':'authored-model','choices':[{'index':0,'delta':delta or {},'finish_reason':finish}]}


def call(arguments,*,name=TOOL,ident='authored-call',index=0):
    return {'index':index,'id':ident,'type':'function','function':{'name':name,'arguments':arguments}}


def events(arguments=None,*,reported=True,finish='tool_calls'):
    arguments=json.dumps(canonical()) if arguments is None else arguments
    result=[chunk({'reasoning_content':'Authored private scratch'}),
        chunk({'tool_calls':[call(arguments[:7],name='propose_')]}),
        chunk({'tool_calls':[{'index':0,'function':{'name':'sourcing_brief','arguments':arguments[7:]}}]},finish)]
    if reported:result.append({'choices':[],'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78,
        'completion_tokens_details':{'reasoning_tokens':9}}})
    return result


def stream(rows,*,done=True):
    return Stream((''.join('data: '+json.dumps(row)+'\n\n' for row in rows)+('data: [DONE]\n\n' if done else '')).encode())


def install(monkeypatch,rows,*,done=True):
    sent=[]
    def exchange(http_request,*,timeout):
        sent.append((json.loads(http_request.data),timeout))
        payload=transport.read_stream(stream(rows,done=done),lambda _:None,expected_tool=TOOL)
        return Stream(json.dumps(payload).encode())
    monkeypatch.setattr(provider_module,'urlopen',exchange)
    return sent


def test_v13_declares_only_one_data_function_with_the_complete_canonical_schema_and_reserved_envelope(repository):
    selected=provider();model=AccountedModelService(repository,selected);request=req();body=selected.request_body(request)
    assert model.brief_preparation_reasoning_effort=='high' and model.brief_preparation_output_tokens==32768
    assert body['tools']==[{'type':'function','function':{'name':TOOL,
        'description':'Return proposed working brief data for explicit buyer review; perform no action.',
        'parameters':request.response_schema}}]
    assert body['tool_choice']=={'type':'function','function':{'name':TOOL}}
    assert body['stream'] is True and body['stream_options']=={'include_usage':True}
    assert body['chat_template_kwargs']=={'reasoning_effort':'high'} and body['max_tokens']==32768 and request.timeout_seconds==120
    assert 'response_format' not in body and 'parallel_tool_calls' not in body and 'strict' not in body['tools'][0]['function']
    assert [m['role'] for m in body['messages']]==['system','user'] and body['messages'][1]['content']==request.prompt
    assert 'no sourcing action' in body['messages'][0]['content']
    visible=json.dumps({key:body[key] for key in ('messages','tools','tool_choice')},ensure_ascii=False).encode()
    assert len(visible)<=len(request.prompt.encode())+len(json_text(request.response_schema).encode())+2048
    assert '$ref' in json.dumps(body['tools']) and body['tools'][0]['function']['parameters']==preparation_schema()


@pytest.mark.parametrize('changes',[{'agent':'qualification'},{'task':'research_intake'},{'prompt_version':'goal-first-brief-v16'}])
def test_tool_mode_is_exactly_version_role_and_task_bound(changes):
    if 'agent' in changes or 'task' in changes:
        with pytest.raises(ValueError): req(**changes)
        return
    request=req(**changes);body=provider().request_body(request)
    assert 'tools' not in body and not provider()._brief_preparation_tool_request(request)
    assert body['response_format']['type']=='json_schema' and 'stream' not in body


def test_generic_provider_never_selects_the_ifm_function_wire():
    body=provider('other-model').request_body(req())
    assert 'tools' not in body and body['response_format']=={'type':'json_object'} and 'stream' not in body


def test_fragmented_function_assembles_only_after_terminal_usage_without_progress_text():
    progress=[]
    result=transport.read_stream(stream(events()),lambda value:progress.append(deepcopy(value)),expected_tool=TOOL)
    message=result['choices'][0]['message']
    assert json.loads(message['tool_calls'][0]['function']['arguments'])==canonical()
    assert message['tool_calls'][0]['function']['name']==TOOL and message['content']==''
    assert result['usage']['total_tokens']==78 and progress[-1]['response_complete'] is True
    assert 'private scratch' not in json.dumps(progress) and 'office chairs' not in json.dumps(progress)
    assert progress[-1]['partial_response']['choices'][0]['message']=={}


@pytest.mark.parametrize('defect',['second_call','wrong_name','index','identity','type','fields','nontext','mixed','stop','missing_call','missing_type','late_arguments'])
def test_invalid_function_envelopes_retain_terminal_usage_before_rejection(defect,monkeypatch):
    rows=events();delta=rows[1]['choices'][0]['delta'];c=delta['tool_calls'][0]
    if defect=='second_call':delta['tool_calls'].append(call('{}',index=1,ident='other'))
    elif defect=='wrong_name':c['function']['name']='purchase_'
    elif defect=='index':c['index']=True
    elif defect=='identity':rows[2]['choices'][0]['delta']['tool_calls'][0]['id']='changed'
    elif defect=='type':c['type']='purchase'
    elif defect=='fields':c['function']['execute']=True
    elif defect=='nontext':c['function']['arguments']={}
    elif defect=='mixed':delta['content']='An answer outside the function'
    elif defect=='stop':rows[2]['choices'][0]['finish_reason']='stop'
    elif defect=='missing_call':rows=[chunk({},'tool_calls'),rows[-1]]
    elif defect=='missing_type':del c['type']
    elif defect=='late_arguments':rows.insert(3,chunk({'tool_calls':[{'index':0,'function':{'arguments':'late'}}]}))
    sent=install(monkeypatch,rows);observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(sent)==len(observed)==1
    data=caught.value.attribution
    assert data['input_units']==31 and data['output_units']==47 and data['provider_total_units']==78
    assert data['provider_outcome']=='response' and data['finish_reason'] in {'tool_calls','stop'}


@pytest.mark.parametrize('arguments',[
    '{"facts":[],"facts":[],"questions":[]}', '{"facts":NaN}', '{"facts":[],"questions":[]',
    '{"facts":[],"questions":[],"approve_purchase":true}', '{"facts":[true],"questions":[]}',
    '```json\n{"facts":[],"questions":[]}\n```', '{"facts":[],"questions":[]} trailing',
    '{"facts":[{"key":"n","label":"N","role":"buyer_fact","value":1e309,"origin":"buyer_statement","sources":[]}]}',
])
def test_argument_json_and_complete_local_schema_are_strict_with_reported_usage(arguments,monkeypatch):
    sent=install(monkeypatch,events(arguments));observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(sent)==len(observed)==1 and caught.value.attribution['input_units']==31
    assert caught.value.attribution['output_units']==47 and caught.value.attribution['finish_reason']=='tool_calls'


@pytest.mark.parametrize('done,finish',[(False,'tool_calls'),(True,None)])
def test_partial_tool_stream_never_becomes_a_proposal(done,finish,monkeypatch):
    rows=events();rows[2]['choices'][0]['finish_reason']=finish
    sent=install(monkeypatch,rows,done=done);observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(sent)==len(observed)==1 and caught.value.attribution['provider_outcome']=='stream_incomplete'
    assert caught.value.attribution['input_units']==31 and caught.value.attribution['output_units']==47


@pytest.mark.parametrize('reported',[False,True])
def test_one_valid_function_response_has_no_execution_or_second_request(reported,monkeypatch):
    sent=install(monkeypatch,events(reported=reported));observed=[]
    result=provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert result.content==canonical() and result.finish_reason=='tool_calls'
    assert result.input_units==(31 if reported else None) and result.output_units==(47 if reported else None)
    assert len(sent)==len(observed)==1


def test_length_response_preserves_usage_without_accepting_partial_arguments(monkeypatch):
    sent=install(monkeypatch,events('{"facts":',finish='length'));observed=[]
    with pytest.raises(ModelUnavailable,match='exceeded') as caught:provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert caught.value.attribution['finish_reason']=='length' and caught.value.attribution['output_units']==47
    assert len(sent)==len(observed)==1


def test_tool_argument_byte_bound_fails_immediately_without_draining(monkeypatch):
    monkeypatch.setattr(transport,'MAX_SUCCESS_BYTES',1024)
    first=chunk({'tool_calls':[call('x'*700)]});second=chunk({'tool_calls':[{'index':0,'function':{'arguments':'x'*400}}]})
    assert all(len(('data: '+json.dumps(row)+'\n').encode())<1024 for row in (first,second))
    response=stream([first,second,{'choices':[],'usage':{'prompt_tokens':31,'completion_tokens':47}}])
    with pytest.raises(transport.ModelTransportError) as caught:transport.read_stream(response,lambda _:None,expected_tool=TOOL)
    assert 'usage' not in caught.value.progress['partial_response']
    assert response.tell()==len(stream([first,second],done=False).getvalue())<len(response.getvalue())


@pytest.mark.parametrize('defect',['name','tools','function','choice','format'])
def test_child_function_mode_requires_the_declared_contract_before_spawn(monkeypatch,defect):
    from urllib.request import Request
    body=provider().request_body(req())
    if defect=='name':body['tools'][0]['function']['name']='purchase'
    elif defect=='tools':body['tools']=[None]
    elif defect=='function':body['tools'][0]['function']=None
    elif defect=='choice':body['tool_choice']='auto'
    elif defect=='format':body['response_format']={'type':'json_object'}
    spawned=[];monkeypatch.setattr(transport.subprocess,'Popen',lambda *args,**kwargs:spawned.append(args))
    with pytest.raises(ValueError):transport.bounded_urlopen(Request('https://fixture.invalid',data=json.dumps(body).encode()),timeout=120,expected_tool=TOOL)
    assert spawned==[]


def test_other_task_streams_continue_rejecting_function_calls():
    with pytest.raises(transport.ModelTransportError):transport.read_stream(stream(events()),lambda _:None)


def test_historical_json_response_with_tool_is_rejected_after_usage_capture(monkeypatch):
    observed=[]
    def exchange(*args,**kwargs):
        return Stream(json.dumps({'choices':[{'message':{'content':'{"facts":[],"questions":[]}',
            'tool_calls':[{'id':'unexpected','type':'function','function':{'name':TOOL,'arguments':'{}'}}]},'finish_reason':'tool_calls'}],
            'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}).encode())
    monkeypatch.setattr(provider_module,'urlopen',exchange)
    with pytest.raises(ModelUnavailable):provider()._complete(req(prompt_version='goal-first-brief-v9',reasoning_effort='medium'),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(observed)==1 and observed[0]['provider_total_units']==78


@pytest.mark.parametrize('reported',[False,True])
@pytest.mark.parametrize('invalid',[False,'json','envelope'])
def test_native_function_preserves_usage_capacity_authority_and_idempotency(client,monkeypatch,reported,invalid):
    from test_goal_first_intake import enable,create,model_proposal,prepare
    from saqr.storage.working_brief import WorkingBrief
    enable(client);case=create(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case['id'],))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(name,'0')
    arguments=json.dumps(model_proposal(case['id'])) if invalid!='json' else '{"facts":'
    rows=events(arguments,reported=reported)
    if invalid=='envelope':rows[1]['choices'][0]['delta']['tool_calls'][0]['function']['name']='unexpected_'
    sent=install(monkeypatch,rows);model=AccountedModelService(repo,provider());client.app.state.flow.model=model
    checked=[]
    from saqr.api import goal_first as api
    historical_globals=api.GoalPreparation.prepare.__globals__
    original=historical_globals['require_assistance']
    def check(*args,**kwargs):checked.append(kwargs['request']);return original(*args,**kwargs)
    monkeypatch.setitem(historical_globals,'require_assistance',check)
    result=prepare(client,case['id']);assert result.status_code==200
    assert result.json()['status']==('fallback' if invalid else 'succeeded'),result.text
    assert len(sent)==len(checked)==1 and checked[0].reasoning_effort=='high'
    row=repo.database.fetch_one('SELECT * FROM model_calls');op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['prompt_version']=='goal-first-brief-v14' and row['finish_reason']=='tool_calls'
    assert row['usage_state']==('reported' if reported else 'unknown') and row['usage_receipt_sha256']
    assert row['request_fingerprint']==json_digest([model.binding_id,sent[0][0]])
    assert op['state']==('failed' if invalid else 'completed') and op['actual_units']==('78' if reported else None)
    assert op['reserved_units']==len(checked[0].prompt.encode())+len(json_text(checked[0].response_schema).encode())+2048+32768
    assert budget['status']==('settled' if reported else 'uncertain')
    state=WorkingBrief(repo).projection(case['id']);assert state['confirmed_requirement_version'] is None
    assert all(fact['state'] in {'proposed','unknown'} for fact in state['facts'])
    repeat=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert repeat.status_code==200 and repeat.json()['id']==result.json()['id']
    assert len(sent)==1 and repo.database.fetch_one('SELECT * FROM model_calls')==row


def test_legacy_v9_and_rejected_candidate_request_bodies_are_exactly_preserved():
    phase=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-preparation-tool'
    old=runpy.run_path(str(phase/'before/backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    for version,effort in [('v3','low'),('v4','low'),('v5','low'),('v6','low'),('v7','high'),('v8','high'),('v9','medium'),('v10','low'),('v11','medium'),('v12','high')]:
        current=req(prompt_version='goal-first-brief-'+version,reasoning_effort=effort)
        assert provider().request_body(current)==old.request_body(legacy_model_request(current))


def test_mixed_legacy_and_named_complete_response_is_rejected_after_usage(monkeypatch):
    observed=[]
    def exchange(*args,**kwargs):
        return Stream(json.dumps({'choices':[{'message':{'content':None,
            'function_call':{'name':'legacy','arguments':'{}'},
            'tool_calls':[{'id':'authored-call','type':'function','function':{'name':TOOL,'arguments':json.dumps(canonical())}}]},'finish_reason':'tool_calls'}],
            'usage':{'prompt_tokens':31,'completion_tokens':47,'total_tokens':78}}).encode())
    monkeypatch.setattr(provider_module,'urlopen',exchange)
    with pytest.raises(ModelUnavailable):provider()._complete(req(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(observed)==1 and observed[0]['finish_reason']=='tool_calls' and observed[0]['provider_total_units']==78


def test_production_transport_is_given_the_exact_explicit_function_mode(monkeypatch):
    seen=[]
    monkeypatch.setattr(provider_module,'urlopen',provider_module._DEFAULT_URLOPEN)
    def bounded(http_request,*,timeout,expected_tool):
        seen.append((json.loads(http_request.data),timeout,expected_tool))
        result=transport.read_stream(stream(events()),lambda _:None,expected_tool=expected_tool)
        return Stream(json.dumps(result).encode())
    monkeypatch.setattr(provider_module,'bounded_urlopen',bounded)
    assert provider()._complete(req(),capture_usage=lambda *args,**kwargs:None).content==canonical()
    assert len(seen)==1 and seen[0][1:]==(120,TOOL)


@pytest.mark.parametrize('reported',[False,True])
def test_incomplete_native_stream_retains_full_capacity_and_budget_through_receipt_recovery(client,monkeypatch,reported):
    from test_goal_first_intake import enable,create,model_proposal,prepare
    actor=enable(client);case=create(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case['id'],))
    mandate=repo.require_case(case['id'])['mandate'];mandate['operating_budget']='1'
    repo.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',(json_text(mandate),case['id']))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(name,'1')
    rows=events(json.dumps(model_proposal(case['id'])),reported=reported)
    rows[2]['choices'][0]['finish_reason']=None
    sent=install(monkeypatch,rows,done=False);model=AccountedModelService(repo,provider());client.app.state.flow.model=model
    result=prepare(client,case['id']);assert result.json()['status']=='fallback',result.text
    row=repo.database.fetch_one('SELECT * FROM model_calls');op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert row['provider_outcome']=='incomplete:generating_answer:incomplete_terminal' and row['finish_reason'] is None
    assert row['input_units']==(31 if reported else None) and row['output_units']==(47 if reported else None)
    assert row['usage_state']==('reported' if reported else 'unknown') and row['usage_receipt_sha256']
    assert op['state']=='uncertain' and op['actual_units'] is None
    assert budget['status']=='uncertain' and budget['charged_aed']==budget['reserved_aed']
    restarted=AccountedModelService(repo,provider());assert restarted.accounting_blocked is False
    restarted.receipts.recover()
    assert repo.database.fetch_one('SELECT * FROM model_calls')==row
    assert repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")==op
    assert repo.database.fetch_one('SELECT * FROM budget_reservations')==budget
    repeat=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert repeat.status_code==200 and repeat.json()['id']==result.json()['id'] and len(sent)==1
    from saqr.controls.operations import RuntimeControl,AdmissionDenied
    from saqr.model_service import lifecycle
    runtime=RuntimeControl(repo.database)
    with pytest.raises(AdmissionDenied,match='owner exit'):
        runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review')
    monkeypatch.setattr(lifecycle,'owner_has_exited',lambda *args:True)
    with pytest.raises(AdmissionDenied,match='exact provider operation'):
        runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review')
    def proof(model_id,*,case_id=None,status='supported'):
        return repo.add_evidence(case_id or case['id'],dict(claim_key='authored-completion',claim_type='billing',
            value={'model_call_id':model_id,'provider_completed':True},evidence_status=status,
            source_label='Authored completion evidence',passage='Offline exact completion assertion; no invoice or final usage claim.'))
    wrong=proof('model-other')
    with pytest.raises(AdmissionDenied,match='exact provider operation'):
        runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review',completion_evidence_id=wrong)
    unsupported=proof(row['id'],status='unsupported')
    from conftest import create_case
    wrong_case=proof(row['id'],case_id=create_case(repo))
    for denied in (unsupported,wrong_case):
        with pytest.raises(AdmissionDenied,match='exact provider operation'):
            runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review',completion_evidence_id=denied)
    assert repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")==op
    exact=proof(row['id'])
    from contextlib import contextmanager
    original_transaction=repo.database.transaction
    @contextmanager
    def superseded_proof():
        with original_transaction() as con:con.execute("UPDATE evidence SET evidence_status='superseded' WHERE id=?",(exact,))
        with original_transaction() as con:yield con
    monkeypatch.setattr(repo.database,'transaction',superseded_proof)
    with pytest.raises(AdmissionDenied,match='completion proof changed'):
        runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review',completion_evidence_id=exact)
    monkeypatch.setattr(repo.database,'transaction',original_transaction)
    with original_transaction() as con:con.execute("UPDATE evidence SET evidence_status='supported' WHERE id=?",(exact,))
    runtime.reconcile(op['id'],actor=actor,reason='Offline exact completion review',completion_evidence_id=exact)
    reconciled=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert reconciled['state']=='failed' and reconciled['actual_units'] is None and reconciled['reserved_units']==op['reserved_units']
    assert repo.database.fetch_one('SELECT * FROM model_calls')==row
    assert repo.database.fetch_one('SELECT * FROM budget_reservations')==budget


@pytest.mark.parametrize('defect',['source','page','value','stop'])
def test_native_provenance_and_late_stop_still_reject_without_losing_completed_usage(client,monkeypatch,defect):
    from test_goal_first_intake import enable,create,model_proposal,prepare
    from saqr.storage.working_brief import WorkingBrief
    enable(client);case=create(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case['id'],))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(name,'0')
    proposal=model_proposal(case['id'])
    if defect=='source':proposal['facts'][0]['sources'][0]['id']='case-not-supplied'
    elif defect=='page':proposal['facts'][0]['sources'][0]['page']='invented-page'
    elif defect=='value':
        proposal['facts'][0]['value']='CPUs';proposal['facts'][0]['requirement']['value']='CPUs'
    sent=install(monkeypatch,events(json.dumps(proposal)))
    exchange=provider_module.urlopen
    if defect=='stop':
        def stopped(*args,**kwargs):
            reply=exchange(*args,**kwargs)
            assert client.post(f"/api/cases/{case['id']}/stop",json={'reason':'Buyer stops this authored test'}).status_code==200
            return reply
        monkeypatch.setattr(provider_module,'urlopen',stopped)
    model=AccountedModelService(repo,provider());client.app.state.flow.model=model
    result=prepare(client,case['id']);assert result.status_code==200 and result.json()['status']!='succeeded',result.text
    row=repo.database.fetch_one('SELECT * FROM model_calls');op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert len(sent)==1 and row['input_units']==31 and row['output_units']==47 and row['finish_reason']=='tool_calls'
    assert row['usage_state']=='reported' and row['usage_receipt_sha256']
    assert op['state'] in {'completed','failed'} and op['actual_units']=='78' and budget['status']=='settled'
    view=WorkingBrief(repo).projection(case['id'])
    assert view['confirmed_requirement_version'] is None
    assert not any(fact['key']=='product' for fact in view['facts'])


@pytest.mark.parametrize('change,expected',[({},True),({'prompt_version':'goal-first-brief-v14'},True),({'prompt_version':'goal-first-brief-v15'},True),({'prompt_version':'goal-first-brief-v12'},False),
    ({'provider_outcome':'response'},False),({'agent':'research'},False),({'task':'agent_conversation'},False),
    ({'model_id':'other-model'},False),({'provider':'development_replay'},False)])
def test_incomplete_tool_attempt_classification_is_exact_and_kept_behind_model_service(change,expected):
    from saqr.model_service.service import incomplete_brief_tool_attempt
    record={'provider':'openai_compatible','model_id':'IFM/K2-Horizon-375B-A23B','agent':'brief',
        'task':'intake','prompt_version':'goal-first-brief-v13','provider_outcome':'stream_incomplete'}
    assert incomplete_brief_tool_attempt(record|change) is expected

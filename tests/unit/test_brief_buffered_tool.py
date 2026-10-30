from conftest import legacy_model_request
"""Documented buffered function output and content-free v14 diagnostics."""
from dataclasses import replace
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
from urllib.request import Request

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers import transport
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.storage.database import json_text
from test_brief_preparation_json import canonical,provider
from test_brief_preparation_tool import req,TOOL


@pytest.fixture(autouse=True)
def historical_tool_constructor(request,monkeypatch):
    if 'client' not in request.fixturenames:return
    from saqr.api import goal_first as api
    saved=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-canonical-example/before/backend/src/saqr/workflows/goal_first.py'
    monkeypatch.setattr(api,'GoalPreparation',runpy.run_path(str(saved))['GoalPreparation'])


def current(**changes):return req(**({'prompt_version':'goal-first-brief-v14'}|changes))


def payload(*,reported=True):
    result={'id':'authored-buffered-response','model':'authored-model','choices':[{'index':0,'finish_reason':'tool_calls',
        'message':{'content':None,'tool_calls':[{'id':'authored-call','type':'function',
            'function':{'name':TOOL,'arguments':json.dumps(canonical())}}]}}]}
    if reported:result['usage']={'prompt_tokens':71,'completion_tokens':43,'total_tokens':114,
        'completion_tokens_details':{'reasoning_tokens':17}}
    return result


class Response(BytesIO):
    status=200
    headers={'x-request-id':'authored-buffered-request'}


def install(monkeypatch,data):
    sent=[]
    def exchange(request,*,timeout):
        sent.append((json.loads(request.data),timeout))
        return Response(json.dumps(data).encode() if not isinstance(data,bytes) else data)
    monkeypatch.setattr(module,'urlopen',exchange)
    return sent


def test_v14_is_only_a_buffering_change_to_the_exact_v13_function_wire():
    before=provider().request_body(req());after=provider().request_body(current())
    assert before==after|{'stream':True,'stream_options':{'include_usage':True}}
    assert 'stream' not in after and 'stream_options' not in after and 'response_format' not in after
    assert after['tools'][0]['function']['parameters']==current().response_schema
    assert after['chat_template_kwargs']=={'reasoning_effort':'high'} and after['max_tokens']==32768 and current().timeout_seconds==120


@pytest.mark.parametrize('reported',[False,True])
def test_complete_buffered_function_retains_usage_without_an_execution_or_second_turn(monkeypatch,reported):
    sent=install(monkeypatch,payload(reported=reported));observed=[]
    result=provider()._complete(current(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert result.content==canonical() and result.finish_reason=='tool_calls'
    assert result.input_units==(71 if reported else None) and result.output_units==(43 if reported else None)
    assert len(sent)==len(observed)==1 and observed[0]['provider_outcome']=='response'


@pytest.mark.parametrize('defect',['multiple_choices','choice_index','multiple_calls','wrong_name','mixed_content','legacy_action','missing_finish','arguments_type','duplicate_argument_key','truncated_arguments','extra_native_field'])
def test_complete_envelope_and_arguments_stay_strict_and_usage_precedes_rejection(monkeypatch,defect):
    body=payload();choice=body['choices'][0];message=choice['message'];function=message['tool_calls'][0]['function']
    if defect=='multiple_choices':body['choices'].append(choice.copy())
    elif defect=='choice_index':choice['index']=True
    elif defect=='multiple_calls':message['tool_calls'].append(message['tool_calls'][0].copy())
    elif defect=='wrong_name':function['name']='make_purchase'
    elif defect=='mixed_content':message['content']='A separate answer'
    elif defect=='legacy_action':message['function_call']={'name':TOOL,'arguments':'{}'}
    elif defect=='missing_finish':choice['finish_reason']=None
    elif defect=='arguments_type':function['arguments']={}
    elif defect=='duplicate_argument_key':function['arguments']='{"facts":[],"facts":[]}'
    elif defect=='truncated_arguments':function['arguments']='{"facts":'
    elif defect=='extra_native_field':function['arguments']='{"facts":[],"questions":[],"approve":true}'
    sent=install(monkeypatch,body);observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(current(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert len(sent)==len(observed)==1 and observed[0]['input_units']==71 and observed[0]['output_units']==43
    assert caught.value.attribution['provider_total_units']==114


def test_v14_production_uses_the_bounded_buffered_child_with_safe_diagnostics(monkeypatch):
    sent=[];monkeypatch.setattr(module,'urlopen',module._DEFAULT_URLOPEN)
    def bounded(request,*,timeout,diagnostics):
        sent.append((json.loads(request.data),timeout,diagnostics));return Response(json.dumps(payload()).encode())
    monkeypatch.setattr(module,'bounded_urlopen',bounded)
    assert provider()._complete(current(),capture_usage=lambda *args,**kwargs:None).content==canonical()
    assert len(sent)==1 and sent[0][1:]==(120,True) and 'stream' not in sent[0][0]


@pytest.mark.parametrize('error,code',[(ValueError('Model response exceeds byte limit'),'byte_limit'),
    (UnicodeDecodeError('utf-8',b'\xff',0,1,'private reason'),'invalid_utf8'),
    (json.JSONDecodeError('private reason','private content',0),'invalid_json'),
    (OSError('private URL and content'),'transport_io'),(RuntimeError('private secret'),'transport_error')])
def test_failure_classifier_emits_only_allowlisted_constants(error,code):
    assert transport.failure_reason(error)==code
    assert transport.failure_reason(transport.ModelTransportError('private error',{'failure_reason':{'private':'value'}}))=='transport_io'


@pytest.mark.parametrize('code',['byte_limit','unexpected_action','invalid_json','private error text'])
def test_subprocess_failure_code_survives_parent_adapter_without_prose(monkeypatch,code):
    class Process:
        def communicate(self,*args,**kwargs):
            return json.dumps({'error':'ModelTransportError','failure_reason':code,
                'progress':{'phase':'waiting_body','http_status':200}}).encode(),b''
    monkeypatch.setattr(transport.subprocess,'Popen',lambda *args,**kwargs:Process())
    with pytest.raises(transport.ModelTransportError) as caught:
        transport.bounded_urlopen(Request('https://fixture.invalid',data=b'{}'),timeout=120,diagnostics=True)
    expected=code if code in transport.FAILURE_REASONS else 'transport_error'
    assert caught.value.progress['failure_reason']==expected and caught.value.progress['phase']=='waiting_body'
    assert 'private error text' not in json.dumps(caught.value.progress)


def test_total_deadline_kills_reaps_and_preserves_constant_reason_with_observed_headers(monkeypatch):
    class Process:
        killed=False;reaped=False
        def communicate(self,*args,**kwargs):
            if not self.killed:raise subprocess.TimeoutExpired('authored child',120)
            self.reaped=True
            return (json.dumps({'type':'progress','value':{'phase':'waiting_body','http_status':200}})+'\n').encode(),b''
        def kill(self):self.killed=True
    process=Process();monkeypatch.setattr(transport.subprocess,'Popen',lambda *args,**kwargs:process)
    with pytest.raises(transport.ModelTransportTimeout) as caught:
        transport.bounded_urlopen(Request('https://fixture.invalid',data=b'{}'),timeout=120,diagnostics=True)
    assert process.killed and process.reaped and caught.value.progress['failure_reason']=='deadline_exceeded'
    assert caught.value.progress['phase']=='waiting_body' and caught.value.progress['http_status']==200


@pytest.mark.parametrize('defect',['invalid_json','transport_io','deadline_exceeded','missing_finish'])
def test_native_diagnostics_are_durable_and_unknown_counts_holds_and_history_survive_recovery(client,monkeypatch,defect):
    from test_goal_first_intake import enable,create,prepare
    enable(client);case=create(client);repo=client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case['id'],))
    mandate=repo.require_case(case['id'])['mandate'];mandate['operating_budget']='1'
    repo.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',(json_text(mandate),case['id']))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(name,'1')
    sent=[]
    def exchange(request,*,timeout):
        sent.append(json.loads(request.data))
        if defect=='invalid_json':return Response(b'{"private body":')
        if defect=='missing_finish':
            observed=payload();observed['choices'][0]['finish_reason']=None
            return Response(json.dumps(observed).encode())
        error=transport.ModelTransportTimeout if defect=='deadline_exceeded' else transport.ModelTransportError
        progress={'phase':'waiting_body','http_status':200,'provider_request_id':'authored-request','failure_reason':defect}
        if error is transport.ModelTransportTimeout:raise error(progress)
        raise error('private content must not leak',progress)
    monkeypatch.setattr(module,'urlopen',exchange);model=AccountedModelService(repo,provider());client.app.state.flow.model=model
    result=prepare(client,case['id']);assert result.json()['status']=='fallback',result.text
    row=repo.database.fetch_one('SELECT * FROM model_calls');op=repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'");budget=repo.database.fetch_one('SELECT * FROM budget_reservations')
    phase='received_body' if defect in {'invalid_json','missing_finish'} else 'waiting_body'
    code='incomplete_terminal' if defect=='missing_finish' else defect
    assert row['provider_outcome']==f'incomplete:{phase}:{code}' and row['prompt_version']=='goal-first-brief-v14'
    assert row['input_units']==(71 if defect=='missing_finish' else None) and row['output_units']==(43 if defect=='missing_finish' else None)
    assert row['usage_state']==('reported' if defect=='missing_finish' else 'unknown') and row['usage_receipt_sha256']
    assert row['finish_reason'] is None and op['state']=='uncertain' and op['actual_units'] is None
    if defect=='deadline_exceeded':assert row['error']=='timeout'
    assert budget['status']=='uncertain' and budget['charged_aed']==budget['reserved_aed']
    prep=repo.database.fetch_one('SELECT * FROM sourcing_preparations')
    if defect!='missing_finish':assert defect in prep['error']
    assert 'private' not in prep['error']
    receipt=json.loads((model.receipts.path/(row['id']+'.json')).read_bytes())
    assert receipt['fields']['provider_outcome']==row['provider_outcome'] and 'private' not in json.dumps(receipt)
    restarted=AccountedModelService(repo,provider());restarted.receipts.recover()
    assert repo.database.fetch_one('SELECT * FROM model_calls')==row and repo.database.fetch_one('SELECT * FROM budget_reservations')==budget
    assert repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")==op
    again=client.post(f"/api/cases/{case['id']}/working-brief/prepare",json={'request_key':'prepare-one','expected_draft_version':1,'expected_input_version':1})
    assert again.json()['id']==result.json()['id'] and len(sent)==1


def test_v13_request_body_remains_exact_and_diagnostics_are_not_enabled_for_it(monkeypatch):
    phase=Path(__file__).resolve().parents[2]/'docs/history/governance/implementation/brief-completion-2026-10-28/phase-buffered-tool'
    previous=runpy.run_path(str(phase/'before/backend/src/saqr/model_service/providers/openai_compatible.py'))['OpenAICompatibleProvider'](
        base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    assert previous.request_body(legacy_model_request(req()))==provider().request_body(req())
    sent=[];monkeypatch.setattr(module,'urlopen',module._DEFAULT_URLOPEN)
    def bounded(request,*,timeout,expected_tool):
        sent.append(expected_tool);return Response(json.dumps(payload()).encode())
    monkeypatch.setattr(module,'bounded_urlopen',bounded)
    assert provider()._complete(req(),capture_usage=lambda *args,**kwargs:None).content==canonical()
    assert sent==[TOOL]


def test_diagnostic_classification_is_bounded_even_for_a_cyclic_exception_chain():
    error=transport.ModelTransportError('private error');error.__cause__=error
    assert transport.failure_reason(error)=='transport_io'


def test_unrecognized_diagnostic_phase_and_reason_cannot_leak_provider_prose(monkeypatch):
    def exchange(*args,**kwargs):
        raise transport.ModelTransportError('private prose',{'phase':'private phase','failure_reason':'private reason','http_status':200})
    monkeypatch.setattr(module,'urlopen',exchange);observed=[]
    with pytest.raises(ModelUnavailable) as caught:provider()._complete(current(),capture_usage=lambda value,**kwargs:observed.append(value))
    assert caught.value.attribution['provider_outcome']=='incomplete:received_body:transport_io'
    assert 'private' not in str(caught.value) and 'private' not in json.dumps(observed)

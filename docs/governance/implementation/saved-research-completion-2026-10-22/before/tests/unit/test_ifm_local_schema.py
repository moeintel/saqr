"""Candidate regression evidence; no network or runtime authority."""
from pathlib import Path
from copy import deepcopy
from io import BytesIO
import json
import pytest
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import ModelRequest,ModelUnavailable
P=Path(__file__).parents[2]/"docs/governance/implementation/ifm-local-json-schema-2026-10-22/fixtures"

def provider(model='IFM/K2-Horizon-375B-A23B'):
 return module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id=model)


def send(monkeypatch,content,schema,finish='stop'):
 seen=[];usage=[]
 class Response(BytesIO):status=200;headers={}
 def load(request,**kw):
  seen.append((json.loads(request.data),kw));return Response(json.dumps({'choices':[{'message':{'content':content},'finish_reason':finish}],'usage':{'prompt_tokens':13,'completion_tokens':21,'total_tokens':34}}).encode())
 monkeypatch.setattr(module,'urlopen',load)
 request=ModelRequest('research_plan','Public fixture',schema,reasoning_effort='low',max_output_tokens=32768,timeout_seconds=180)
 try:return provider()._complete(request,capture_usage=lambda value,**kw:usage.append(value)),seen,usage
 except Exception as exc:exc.observed=(seen,usage);raise


@pytest.mark.parametrize('task',['research_plan','research_review'])
def test_measured_buffered_json_wire_preserves_full_system_contract(task):
 request=ModelRequest(task,'Public fixture',{'type':'object','required':['value'],'properties':{'value':{'const':'exact'}}},reasoning_effort='low',session_id='b'*64,max_output_tokens=32768,timeout_seconds=180 if task=='research_plan' else 60)
 body=provider().request_body(request)
 assert body['stream'] is False and body['response_format']=={'type':'json_object'}
 assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==request.response_schema
 assert body['messages'][1]['content']==request.prompt
 assert body['chat_template_kwargs']=={'reasoning_effort':'low'} and body['max_tokens']==32768
 assert not {'add_generation_prompt','continue_final_message'}&body.keys()


@pytest.mark.parametrize('label',['json_stream','json_buffered'])
def test_both_actual_received_answers_pass_the_complete_candidate_schema(monkeypatch,label):
 saved=json.loads((P/'SAVED_PUBLIC_REQUEST.json').read_text());received=json.loads((P/'run'/(label+'-response.json')).read_text())
 result,seen,usage=send(monkeypatch,json.dumps(received['content']),saved['response_schema'])
 assert result.content==received['content'] and seen[0][0]['response_format']=={'type':'json_object'}
 assert len(usage)==1 and usage[0]['output_units']==21


@pytest.mark.parametrize('content',[
 {'value':'wrong'}, {}, {'value':'ok','extra':True}, {'value':True},
])
def test_local_schema_rejects_enum_missing_extra_and_type_without_losing_usage(monkeypatch,content):
 schema={'type':'object','properties':{'value':{'type':'string','enum':['ok']}},'required':['value'],'additionalProperties':False}
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,json.dumps(content),schema)
 assert caught.value.attribution['response_schema_failed'] is True
 seen,usage=caught.value.observed;assert len(seen)==len(usage)==1
 assert caught.value.attribution['input_units']==13 and caught.value.attribution['output_units']==21
 assert 'wrong' not in str(caught.value) and 'extra' not in str(caught.value)


@pytest.mark.parametrize('keyword',['$ref','$dynamicRef','$recursiveRef'])
def test_external_references_stop_before_dispatch_without_fetching(monkeypatch,keyword):
 calls=[];monkeypatch.setattr(module,'urlopen',lambda *a,**kw:calls.append(True))
 with pytest.raises(ModelUnavailable) as caught:provider().request_body(ModelRequest('research_review','Public fixture',{keyword:'https://fixture.invalid/schema'}))
 assert caught.value.attribution['not_sent'] and not calls


def test_invalid_schema_is_no_send(monkeypatch):
 with pytest.raises(ModelUnavailable) as caught:provider().request_body(ModelRequest('research_plan','Public fixture',{'type':'not-a-type'}))
 assert caught.value.attribution['not_sent']


def test_local_defs_and_const_remain_exact(monkeypatch):
 schema={'$defs':{'Exact':{'type':'string','const':'native-id'}},'type':'object','properties':{'ref':{'$ref':'#/$defs/Exact'}},'required':['ref'],'additionalProperties':False}
 result,_,_=send(monkeypatch,'{"ref":"native-id"}',schema);assert result.content=={'ref':'native-id'}
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,'{"ref":"invented-id"}',schema)
 assert caught.value.attribution['response_schema_failed']


def test_unresolved_local_reference_is_rejected_without_a_hidden_fetch(monkeypatch):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,'{}',{'$ref':'#/$defs/missing'})
 assert caught.value.attribution['response_schema_failed'] and len(caught.value.observed[0])==1


@pytest.mark.parametrize('text,finish',[("{\"value\":NaN}",'stop'),('{"value":1,"value":2}','stop'),('{}','length')])
def test_existing_json_and_output_limit_guards_remain_strict(monkeypatch,text,finish):
 with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,text,{'type':'object'},finish)
 assert len(caught.value.observed[0])==len(caught.value.observed[1])==1
 assert caught.value.attribution['finish_reason']==finish


def test_other_provider_and_ifm_intake_wire_stay_unchanged():
 req=ModelRequest('research_intake','Public fixture',{'type':'object'},reasoning_effort='high')
 body=provider().request_body(req);assert body['response_format']['type']=='json_schema' and 'stream' not in body
 body=provider('generic').request_body(ModelRequest('research_plan','Public fixture',{'type':'object'}));assert body['temperature']==0 and 'stream' not in body

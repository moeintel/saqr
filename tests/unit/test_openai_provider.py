"""OpenAI migration wire and native custody, entirely offline."""
from dataclasses import replace
import json

import pytest

from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable, configured_model, incomplete_brief_tool_attempt
from test_ifm_stream_delivery import endpoint


def request(**changes):
    return replace(ModelRequest('intake','Authored source data',
        {'type':'object','properties':{'ok':{'const':True}},'required':['ok'],'additionalProperties':False},
        agent='lead',capability='brief',prompt_version='document-brief-packet-v3',max_output_tokens=32768,
        timeout_seconds=120,reasoning_effort='low'),**changes)


@pytest.mark.parametrize('model_id',['gpt-6-luna','gpt-6.1-sol'])
def test_openai_wire_uses_supported_parameters_and_preserves_native_schema(model_id):
    p=OpenAIProvider(base_url='https://api.openai.com/v1',api_key='offline',model_id=model_id);r=request();body=p.request_body(r)
    assert p.base_url=='https://api.openai.com' and p.model_id==model_id
    assert body['max_completion_tokens']==32768 and body['reasoning_effort']=='low'
    assert body['stream'] and body['stream_options']=={'include_usage':True}
    assert body['response_format']=={'type':'json_object'} and body['store'] is False
    assert body['service_tier']=='default'
    assert body['messages'][0]['role']=='developer' and body['messages'][1]['content']==r.prompt
    assert json.loads(body['messages'][0]['content'].split(': ',1)[1])==r.response_schema
    assert not {'max_tokens','temperature','top_p','chat_template_kwargs','tools'} & body.keys()
    assert p.narrative_input_bytes==p.research_protocol['draft_prompt_bytes']==128000
    assert not p.research_protocol['session_routing']
    assert 'draft_wire_format' not in p.research_protocol and 'review_wire_format' not in p.research_protocol


@pytest.mark.parametrize('task',['brief','intake','rfq','assessment','clarification','decision',
    'commercial_review','commercial_extraction','research_plan','research_intake','research_review',
    'lead_decision','lead_review'])
def test_every_declared_task_accepts_the_native_finite_default_timeout(task):
    from saqr.contracts.lead import PROMPT_VERSION, REVIEW_PROMPT_VERSION
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    version=REVIEW_PROMPT_VERSION if task=='lead_review' else PROMPT_VERSION if task=='lead_decision' else 'native-contract-test'
    req=ModelRequest(task,'Authored contract shape only',request().response_schema,prompt_version=version)
    assert req.timeout_seconds is None
    body=provider.request_body(req)
    assert body['model']=='gpt-6-luna' and body['max_completion_tokens']==2048
    assert 0<provider.timeout_seconds<=120


def test_commercial_review_with_no_explicit_timeout_uses_the_finite_transport_default(monkeypatch):
    from io import BytesIO
    from saqr.contracts.commercial import CommercialReview
    from saqr.model_service.providers import openai_compatible as transport
    provider=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    req=ModelRequest('commercial_review','Authored source only',CommercialReview.model_json_schema(),
        prompt_version='commercial-review-v2',max_output_tokens=4096)
    observed=[]
    class Reply(BytesIO):
        status=200;headers={}
    def exchange(request,**options):
        observed.append(options['timeout'])
        return Reply(json.dumps({'choices':[{'message':{'content':'{"observations":[]}'},'finish_reason':'stop'}],
            'usage':{'prompt_tokens':13,'completion_tokens':7,'total_tokens':20}}).encode())
    monkeypatch.setattr(transport,'urlopen',exchange)
    result=provider._complete(req,capture_usage=lambda value,**kwargs:None)
    assert result.content=={'observations':[]} and observed==[provider.timeout_seconds]


def test_new_packet_wire_constrains_generation_without_duplicating_schema_or_mutating_native_contract():
    from copy import deepcopy
    from saqr.workflows.document_preparation import PassageProposal
    from saqr.workflows.goal_first import _without_schema_annotations
    schema=_without_schema_annotations(PassageProposal.model_json_schema());original=deepcopy(schema)
    req=request(prompt_version='document-brief-packet-v9',response_schema=schema)
    body=OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(req)
    wire=body['response_format']['json_schema']
    assert body['response_format']['type']=='json_schema' and wire['strict'] is True
    assert schema==original and 'Return only valid JSON matching this schema' not in body['messages'][0]['content']
    def check(node):
        if isinstance(node,dict):
            if 'properties' in node:
                assert node['additionalProperties'] is False
                assert set(node['required'])==set(node['properties'])
            for value in node.values():check(value)
        elif isinstance(node,list):
            for value in node:check(value)
    check(wire['schema'])
    # Decoder configuration is sent once and remains inside the existing
    # conservative native schema/envelope reservation.
    assert len(json.dumps(wire).encode())+len(body['messages'][0]['content'].encode()) < len(json.dumps(schema).encode())+2048


@pytest.mark.parametrize('base,model',[
    ('https://api.ifm.ai','gpt-6.1-sol'),('https://api.openai.com.attacker.invalid','gpt-6.1-sol'),
    ('http://api.openai.com','gpt-6.1-sol'),('https://user@api.openai.com','gpt-6.1-sol'),
    ('https://api.openai.com/?key=invalid','gpt-6.1-sol'),('https://api.openai.com','unreviewed-model'),
])
def test_endpoint_and_model_are_exact_before_any_transport(base,model):
    with pytest.raises(ValueError):OpenAIProvider(base_url=base,api_key='offline',model_id=model)


@pytest.mark.parametrize('changes',[
    {'session_id':'a'*64},{'max_output_tokens':32769},{'max_output_tokens':True},
    {'reasoning_effort':'unsupported'},{'timeout_seconds':181},
    {'response_schema':{'x-saqr-review-wire':'json-lines-v2'}},
    {'response_schema':{'$ref':'https://offline.invalid/schema'}},
])
def test_incompatible_or_unbounded_request_is_proven_unsent(changes):
    p=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    with pytest.raises(ModelUnavailable) as caught:p.request_body(request(**changes))
    assert caught.value.attribution['not_sent'] is True


@pytest.mark.parametrize('model_id',['gpt-6-luna','gpt-6.1-sol'])
def test_configured_service_selects_the_explicit_adapter_without_network(repository,monkeypatch,model_id):
    for k,v in {'SAQR_MODEL_BASE_URL':'https://api.openai.com/v1','SAQR_MODEL_API_KEY':'offline',
                'SAQR_MODEL_ID':model_id}.items():monkeypatch.setenv(k,v)
    model=configured_model(repository)
    assert isinstance(model._provider,OpenAIProvider) and model.kind=='live'
    assert model.brief_preparation_output_tokens==32768 and model.brief_preparation_reasoning_effort=='low'
    assert not repository.database.fetch_all('SELECT * FROM model_calls')


def test_real_loopback_stream_uses_common_usage_and_strict_local_validation():
    # Only the test instance endpoint is replaced after the production guard.
    p=OpenAIProvider(base_url='https://api.openai.com',api_key='offline');usage=[]
    with endpoint('{"ok":true}') as (base,received):
        p.base_url=base
        result=p._complete(request(timeout_seconds=3),capture_usage=lambda value,**kw:usage.append(value))
    assert result.content=={'ok':True} and result.input_units==11 and result.output_units==7
    assert len(received)==len(usage)==1 and result.finish_reason=='stop'
    assert usage[0]['provider_request_id']=='loopback-public-request'


@pytest.mark.parametrize('content',['{"ok":false}','{"ok":true,"extra":1}',
    '{"ok":true,"ok":false}','```json\n{"ok":true}\n```','{"ok":NaN}'])
def test_openai_never_accepts_invalid_native_json(content):
    p=OpenAIProvider(base_url='https://api.openai.com',api_key='offline');usage=[]
    with endpoint(content) as (base,received):
        p.base_url=base
        with pytest.raises(ModelUnavailable):
            p._complete(request(timeout_seconds=3),capture_usage=lambda value,**kw:usage.append(value))
    assert len(usage)==len(received)==1 and usage[0]['output_units']==7


@pytest.mark.parametrize('model_id',['gpt-6-luna','gpt-6.1-sol'])
def test_nonterminal_openai_preparation_needs_exact_recovery_proof(model_id):
    call=dict(provider='openai_compatible',model_id=model_id,agent='lead',capability='brief',role_contract_version=2,
              task='intake',prompt_version='document-brief-packet-v3',provider_outcome='incomplete:waiting_tokens:deadline_exceeded')
    assert incomplete_brief_tool_attempt(call)
    assert not incomplete_brief_tool_attempt(call|{'provider_outcome':'response'})


@pytest.mark.parametrize('code',['insufficient_quota','credit_balance_exhausted','rate_limit_exceeded','private-sentinel'])
def test_http_diagnostics_distinguish_only_allowlisted_codes_without_relaxing_holds(monkeypatch,code):
    from urllib.error import HTTPError
    from io import BytesIO
    from saqr.model_service.providers import openai_compatible as module
    captured=[]
    def rejected(*args,**kwargs):
        raw=json.dumps({'error':{'code':code,'message':'PRIVATE PROVIDER PROSE'}}).encode()
        raise HTTPError('https://api.openai.com',429,'private prose',{'x-request-id':'authored-rejection'},BytesIO(raw))
    monkeypatch.setattr(module,'urlopen',rejected)
    p=OpenAIProvider(base_url='https://api.openai.com',api_key='offline')
    with pytest.raises(ModelUnavailable) as caught:p._complete(request(),capture_usage=lambda value,**kw:captured.append(value))
    assert 'HTTP 429' in str(caught.value) and 'PRIVATE' not in str(caught.value)
    assert (code in str(caught.value)) is (code!='private-sentinel')
    assert len(captured)==1 and captured[0]['provider_outcome']=='http_error'
    assert captured[0]['input_units'] is None and captured[0]['output_units'] is None

@pytest.mark.parametrize('title',[False,True])
def test_research_intake_uses_strict_complete_schema_with_native_roles(title):
    from saqr.workflows.research_intake import intake_request
    req=intake_request('case_fixture',{'conversation':[{'role':'buyer','text':'Find two photographers in Abu Dhabi.'}]},
        {'jurisdiction':'Abu Dhabi'},categories=['Marketing & Media'],auto_title=title)
    body=OpenAIProvider(base_url='https://api.openai.com',api_key='not-a-secret').request_body(req)
    wire=body['response_format']['json_schema']
    assert wire['strict'] is True
    assert wire['schema']['required']==list(wire['schema']['properties'])
    detail=wire['schema']['properties']['known_details']['items']
    assert set(detail['required'])=={'label','role','value','passage'}
    assert 'unclassified' not in detail['properties']['role']['enum']

@pytest.mark.parametrize('overrides,accepted',[
    ({},True),({'operator':'true'},False),
    ({'value_type':'boolean','boolean':True,'operator':'true'},True),
    ({'value_type':'boolean','boolean':False,'operator':'true'},False),
    ({'value_type':'number','number':250,'operator':'equals','unit':None},False),
    ({'role':'buyer_fact','value_type':'number','number':250,'operator':'equals','unit':None},True),
    ({'role':'buyer_unknown','question':None},False),
])
def test_typed_packet_wire_prevents_contradictory_roles_and_scalars_before_generation(overrides,accepted):
    from jsonschema import Draft202012Validator
    from saqr.workflows.document_preparation import PassageProposal,typed_passage_schema
    from saqr.workflows.goal_first import _without_schema_annotations
    schema=typed_passage_schema(_without_schema_annotations(PassageProposal.model_json_schema()))
    req=request(prompt_version='document-brief-packet-v11',response_schema=schema)
    wire=OpenAIProvider(base_url='https://api.openai.com',api_key='offline').request_body(req)
    fact={'start_ref':'p1','end_ref':'p1','label':'Delivery','role':'mandatory_requirement',
          'value_type':'text','number':None,'boolean':None,'operator':'contains','unit':None,'question':None}|overrides
    content={'facts':[fact],'reviewed_segments':['segment_example']}
    assert Draft202012Validator(wire['response_format']['json_schema']['schema']).is_valid(content) is accepted
    # The complete typed schema is bound/priced natively, before wire conversion.
    assert len(json.dumps(wire['response_format']).encode())+len(wire['messages'][0]['content'].encode())<len(json.dumps(schema).encode())+2048

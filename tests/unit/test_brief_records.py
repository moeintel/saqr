"""Offline exact Brief wire checks; no model, private case or runtime database."""
from copy import deepcopy
from io import BytesIO
import json
import pytest
from jsonschema import ValidationError
from saqr.model_service.providers import brief_records,openai_compatible as module
from saqr.model_service.service import ModelRequest,ModelUnavailable
from saqr.workflows.goal_first import PreparationProposal,PreparationFact,PreparationQuestion,BriefProposal


def fact():
    return PreparationFact.model_validate(dict(key='service',label='Service',role='buyer_fact',value='breakfast catering',origin='buyer_statement',sources=[dict(kind='goal',id='case-example',passage='breakfast catering')])).model_dump(mode='json')


def schema(advisory=False,title=False):
    if not advisory:return PreparationProposal.model_json_schema()
    proposal=BriefProposal.model_json_schema();defs=proposal.pop('$defs',{})
    fields={'reply':{'type':'string'},'source_ids':{'type':'array','items':{'type':'string'}},'proposed_patch':{'anyOf':[proposal,{'type':'null'}]}}
    if title:fields['conversation_title']={'type':'string','minLength':3,'maxLength':100}
    return {'type':'object','properties':fields,'required':list(fields),'additionalProperties':False,'$defs':defs}


def wire(*rows):return '\n'.join(json.dumps(row,ensure_ascii=False) for row in rows)

def decode(text,s):return brief_records.decode_records(text,s,loads=lambda text:json.loads(text,object_pairs_hook=module._unique_object,parse_constant=module._invalid_constant))


def test_preparation_is_lossless_and_validates_the_entire_original_schema():
    s=schema();before=deepcopy(s);f=fact()
    q=PreparationQuestion.model_validate(dict(fact_key='budget',text='What budget?',reason='Needed for affordability.',blocks=['check_affordability'],deferrable=True)).model_dump(mode='json')
    result=decode(wire({'record':'fact','fact':f},{'record':'question','question':q},{'record':'end'}),s)
    assert result=={'facts':[f],'questions':[q]};module._local_response_schema(s).validate(result);assert s==before


@pytest.mark.parametrize('title',[False,True])
@pytest.mark.parametrize('proposed',[False,True])
def test_advisory_preserves_reply_sources_optional_complete_patch_and_title(title,proposed):
    s=schema(True,title);rows=[{'record':'reply','reply':'Two choices:\n- Budget\n- Date.','source_ids':['case-example']},{'record':'proposal','present':proposed}]
    if proposed:rows.append({'record':'fact','fact':fact()})
    if title:rows.append({'record':'title','title':'Breakfast catering for thirty'})
    result=decode(wire(*rows,{'record':'end'}),s);module._local_response_schema(s).validate(result)
    assert result['proposed_patch']==({'facts':[fact()],'questions':[]} if proposed else None)
    assert result['reply']==rows[0]['reply'] and result['source_ids']==['case-example']


@pytest.mark.parametrize('rows',[
    [],[{'record':'fact','fact':fact()}],
    [{'record':'end'},{'record':'end'}],
    [{'record':'fact','fact':fact()},{'record':'fact','fact':fact()},{'record':'end'}],
    [{'record':'fact','fact':{**fact(),'id':'invented'}},{'record':'end'}],
    [{'record':'fact','fact':{**fact(),'approve_purchase':True}},{'record':'end'}],
    [{'record':'unknown'},{'record':'end'}],
    [{'record':'end','count':0}],
    [{'record':'reply','reply':'not a fact','source_ids':[]},{'record':'end'}],
])
def test_incomplete_duplicate_unknown_or_invalid_native_records_fail_whole_preparation(rows):
    with pytest.raises((ValueError,ValidationError)):decode(wire(*rows),schema())


@pytest.mark.parametrize('raw',[
    '{"record":"end","record":"end"}',
    '{"record":"fact","fact":NaN}\n{"record":"end"}',
    '```json\n{"record":"end"}\n```',
    '{"record":"end"}\ntrailing prose',
    '[{"record":"end"}]',
])
def test_malformed_json_nonfinite_and_undeclared_envelopes_are_never_repaired(raw):
    with pytest.raises((ValueError,ValidationError)):decode(raw,schema())


@pytest.mark.parametrize('rows',[
    [{'record':'reply','reply':'Hello','source_ids':[]},{'record':'end'}],
    [{'record':'proposal','present':False},{'record':'reply','reply':'Hello','source_ids':[]},{'record':'end'}],
    [{'record':'reply','reply':'Hello','source_ids':[]},{'record':'proposal','present':False},{'record':'proposal','present':True},{'record':'end'}],
    [{'record':'reply','reply':'Hello','source_ids':[]},{'record':'proposal','present':False},{'record':'fact','fact':fact()},{'record':'end'}],
])
def test_advisory_needs_exact_reply_and_proposal_presence_before_any_patch(rows):
    with pytest.raises(ValidationError):decode(wire(*rows),schema(True))


def test_title_is_required_exactly_when_requested():
    rows=[{'record':'reply','reply':'Hello','source_ids':[]},{'record':'proposal','present':False}]
    with pytest.raises(ValidationError):decode(wire(*rows,{'record':'end'}),schema(True,True))
    with pytest.raises(ValidationError):decode(wire(*rows,{'record':'title','title':'Extra title'},{'record':'end'}),schema(True))


@pytest.mark.parametrize(('task','version','advisory','title'),[
    ('intake','goal-first-brief-v4',False,False),
    ('intake','goal-first-brief-v5',False,False),
    ('agent_conversation','goal-first-brief-conversation-v3',True,False),
    ('agent_conversation','goal-first-brief-conversation-v3-title-v1',True,True),
])
def test_current_ifm_wire_retains_usage_and_validates_assembled_content(monkeypatch,task,version,advisory,title):
    s=schema(advisory,title);rows=[{'record':'fact','fact':fact()}] if not advisory else [{'record':'reply','reply':'- Budget\n- Date','source_ids':[]},{'record':'proposal','present':False}]
    if title:rows.append({'record':'title','title':'A clear breakfast brief'})
    raw=wire(*rows,{'record':'end'});captured=[];sent=[]
    class Response(BytesIO):status=200;headers={}
    def transport(req,**kwargs):
        sent.append(json.loads(req.data));return Response(json.dumps({'choices':[{'message':{'content':raw},'finish_reason':'stop'}],'usage':{'prompt_tokens':12,'completion_tokens':20,'total_tokens':32}}).encode())
    monkeypatch.setattr(module,'urlopen',transport)
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    request=ModelRequest(task,'Authored fixture data',s,agent='brief',prompt_version=version,max_output_tokens=4096,timeout_seconds=120,reasoning_effort='low')
    result=provider._complete(request,capture_usage=lambda value,**kwargs:captured.append(value))
    assert len(sent)==len(captured)==1;body=sent[0]
    assert body['stream_options']=={'include_usage':True} and body['stream'] is True and 'response_format' not in body
    assert body['messages'][1]['content']==request.prompt and body['max_tokens']==4096
    assert result.input_units==12 and result.output_units==20;module._local_response_schema(s).validate(result.content)


@pytest.mark.parametrize('version',['goal-first-brief-v4','goal-first-brief-v5'])
@pytest.mark.parametrize('raw',[
    '{"record":"end"}\ntrailing text',
    '{"record":"fact","fact":}\n{"record":"end"}',
    '{"record":"end","count":0}',
])
def test_invalid_records_keep_observed_usage_with_one_transport_and_no_repair(monkeypatch,raw,version):
    sent=[];captured=[]
    class Response(BytesIO):status=200;headers={}
    def transport(req,**kwargs):
        sent.append(True);return Response(json.dumps({'choices':[{'message':{'content':raw},'finish_reason':'stop'}],'usage':{'prompt_tokens':22,'completion_tokens':33,'total_tokens':55}}).encode())
    monkeypatch.setattr(module,'urlopen',transport)
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    with pytest.raises(ModelUnavailable) as failed:
        provider._complete(ModelRequest('intake','Fixture',schema(),agent='brief',prompt_version=version),capture_usage=lambda value,**kwargs:captured.append(value))
    assert len(sent)==len(captured)==1
    assert failed.value.attribution['input_units']==22 and failed.value.attribution['output_units']==33


@pytest.mark.parametrize('version',['goal-first-brief-v4','goal-first-brief-v5'])
def test_record_contract_preflight_is_proven_unsent(monkeypatch,version):
    sent=[];monkeypatch.setattr(module,'urlopen',lambda *a,**k:sent.append(True))
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    with pytest.raises(ModelUnavailable) as failed:
        provider.request_body(ModelRequest('intake','Fixture',{'type':'object'},agent='brief',prompt_version=version))
    assert failed.value.attribution['not_sent'] and not sent


def test_declared_ifm_post_think_record_frame_is_exact_and_never_searches_reasoning(monkeypatch):
    observed=[]
    class Response(BytesIO):status=200;headers={}
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    raw='private reasoning</ifm|think_faster> **\n\n'+wire({'record':'fact','fact':fact()},{'record':'end'})
    def send(req,**kwargs):
        observed.append(True);return Response(json.dumps({'choices':[{'message':{'reasoning_content':raw},'finish_reason':'stop'}],'usage':{'prompt_tokens':9,'completion_tokens':17}}).encode())
    monkeypatch.setattr(module,'urlopen',send)
    result=provider._complete(ModelRequest('intake','Fixture',schema(),agent='brief',prompt_version='goal-first-brief-v4'),capture_usage=lambda *a,**k:None)
    assert result.content['facts']==[fact()] and len(observed)==1

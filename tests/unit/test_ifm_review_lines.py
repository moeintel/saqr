"""Declared review records decode losslessly; malformed/ambiguous data never repairs."""
from copy import deepcopy
from io import BytesIO
import json
import pytest
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import ModelRequest, ModelUnavailable


def schema():
    verdict={'type':'object','properties':{'text_support':{'enum':['supported','unsupported','contradicted','unclear']},
        'reason':{'type':'string','minLength':1,'maxLength':1000}},'required':['text_support','reason'],'additionalProperties':False}
    return {'type':'object','properties':{'items':{'type':'object','properties':{'review_a':deepcopy(verdict),'review_b':deepcopy(verdict)},
        'required':['review_a','review_b'],'additionalProperties':False}},'required':['items'],'additionalProperties':False,
        module.REVIEW_LINES_KEY:module.REVIEW_LINES_VERSION}


def lines():
    return '\n'.join(json.dumps(x) for x in [
        {'item_id':'review_a','text_support':'supported','reason':'Exact public text; no independent truth claim.'},
        {'item_id':'review_b','text_support':'unclear','reason':'Missing supplier confirmation stays unknown.'}])


def send(monkeypatch,text,*,finish='stop'):
    observed=[];requests=[]
    class Reply(BytesIO):status=200;headers={}
    def load(request,**kwargs):
        requests.append(json.loads(request.data))
        return Reply(json.dumps({'choices':[{'message':{'content':text},'finish_reason':finish}],
            'usage':{'prompt_tokens':12,'completion_tokens':34}}).encode())
    monkeypatch.setattr(module,'urlopen',load)
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    request=ModelRequest('research_review','Every supplied item remains mandatory.',schema(),timeout_seconds=180,max_output_tokens=32768)
    try:return provider._complete(request,capture_usage=lambda x,**kw:observed.append(x)),observed,requests
    except Exception as error:error.observed=(observed,requests);raise


def test_declared_rows_keep_exact_ids_judgments_reasons_and_full_canonical_schema(monkeypatch):
    result,usage,requests=send(monkeypatch,lines())
    canonical={'items':{r['item_id']:{k:r[k] for k in ('text_support','reason')} for r in map(json.loads,lines().splitlines())}}
    assert result.content==canonical
    module._local_response_schema(schema()).validate(result.content)
    assert len(usage)==len(requests)==1 and result.output_units==34
    assert 'ONE compact JSON object PER LINE' in requests[0]['messages'][0]['content']
    assert json.dumps(schema()) in requests[0]['messages'][0]['content']
    assert requests[0]['stream'] is True and 'response_format' not in requests[0]


@pytest.mark.parametrize('change',['missing','extra','duplicate_id','unknown_id','duplicate_key','nonfinite','wrong_enum',
    'missing_reason','extra_field','wrapped','escaped_document','blank_line','truncated','markdown','empty_reason','long_reason'])
def test_any_malformed_incomplete_or_ambiguous_rows_reject_without_fallback_or_retry(monkeypatch,change):
    rows=list(map(json.loads,lines().splitlines()));text=None
    if change=='missing':rows.pop()
    elif change=='extra':rows.append(dict(rows[0],item_id='review_extra'))
    elif change=='duplicate_id':rows[1]['item_id']='review_a'
    elif change=='unknown_id':rows[1]['item_id']='invented'
    elif change=='duplicate_key':text=lines().replace('"item_id": "review_a"','"item_id":"review_a","item_id":"review_b"')
    elif change=='nonfinite':text=lines().replace('"supported"','NaN')
    elif change=='wrong_enum':rows[0]['text_support']='verified'
    elif change=='missing_reason':rows[0].pop('reason')
    elif change=='extra_field':rows[0]['evidence_refs']=['invented']
    elif change=='wrapped':text=json.dumps({'items':{r['item_id']:r for r in rows}})
    elif change=='escaped_document':text=json.dumps(lines())
    elif change=='blank_line':text=lines().replace('\n','\n\n')
    elif change=='truncated':text=lines()[:-1]
    elif change=='markdown':text='```jsonl\n'+lines()+'\n```'
    elif change=='empty_reason':rows[0]['reason']=''
    elif change=='long_reason':rows[0]['reason']='x'*1001
    text=text if text is not None else '\n'.join(map(json.dumps,rows))
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,text)
    usage,requests=caught.value.observed
    assert len(usage)==len(requests)==1 and usage[0]['output_units']==34


def test_output_limit_never_accepts_even_a_complete_looking_row_set(monkeypatch):
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,lines(),finish='length')
    assert caught.value.attribution['finish_reason']=='length'


@pytest.mark.parametrize('model,task',[('generic','research_review'),('IFM/K2-Horizon-375B-A23B','research_plan'),('IFM/K2-Horizon-375B-A23B','research_intake')])
def test_unsupported_models_or_tasks_are_proven_unsent(model,task):
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id=model)
    with pytest.raises(ModelUnavailable) as caught:provider.request_body(ModelRequest(task,'Public fixture',schema()))
    assert caught.value.attribution['not_sent']


def test_undeclared_legacy_json_does_not_gain_a_lines_fallback(monkeypatch):
    value=schema();value.pop(module.REVIEW_LINES_KEY)
    provider=module.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    assert provider.request_body(ModelRequest('research_review','Public fixture',value))['messages'][0]['content'].startswith('Return only valid JSON matching this schema: ')


@pytest.mark.parametrize('mixed',[False,True])
def test_v2_declared_keyed_and_explicit_rows_preserve_exact_verdicts(monkeypatch,mixed):
    rows=list(map(json.loads,lines().splitlines()))
    expected={'items':{r['item_id']:{k:r[k] for k in ('text_support','reason')} for r in rows}}
    wire=[{r['item_id']:expected['items'][r['item_id']]} if not mixed or index==0 else r for index,r in enumerate(rows)]
    result,usage,requests=send(monkeypatch,'\n'.join(map(json.dumps,wire)))
    assert result.content==expected and len(usage)==len(requests)==1
    assert schema()[module.REVIEW_LINES_KEY]=='json-lines-v2'


@pytest.mark.parametrize('change',['unknown','duplicate','extra_verdict_field','missing_verdict_field','two_keys','not_object','duplicate_json_key','wrong_enum','empty_reason'])
def test_v2_keyed_rows_reject_ambiguity_or_incomplete_judgments(monkeypatch,change):
    rows=list(map(json.loads,lines().splitlines()))
    wire=[{r['item_id']:{k:r[k] for k in ('text_support','reason')}} for r in rows];text=None
    if change=='unknown':wire[0]['invented']=wire[0].pop('review_a')
    elif change=='duplicate':wire[1]={'review_a':wire[1]['review_b']}
    elif change=='extra_verdict_field':wire[0]['review_a']['extra']='forbidden'
    elif change=='missing_verdict_field':wire[0]['review_a'].pop('reason')
    elif change=='two_keys':wire[0]['extra']={}
    elif change=='not_object':wire[0]['review_a']='supported'
    elif change=='duplicate_json_key':text='{"review_a":{"text_support":"supported","reason":"one"},"review_a":{"text_support":"unclear","reason":"two"}}\n'+json.dumps(wire[1])
    elif change=='wrong_enum':wire[0]['review_a']['text_support']='verified'
    elif change=='empty_reason':wire[0]['review_a']['reason']=''
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,text if text is not None else '\n'.join(map(json.dumps,wire)))
    usage,requests=caught.value.observed
    assert len(usage)==len(requests)==1

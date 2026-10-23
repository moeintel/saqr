"""Short review labels have an exact frozen native mapping; no guessed hashes."""
from copy import deepcopy
from io import BytesIO
import json
import pytest
from saqr.model_service.providers import openai_compatible as m
from saqr.model_service.service import ModelRequest,ModelUnavailable
from test_ifm_review_lines import schema as native_schema


def schema():
    s=native_schema();s[m.REVIEW_LINES_KEY]=m.REVIEW_ALIAS_VERSION;s[m.REVIEW_ALIAS_KEY]={'i1':'review_a','i2':'review_b'}
    return s


def prompt():
    return 'Review every item against the complete exact source.\n'+json.dumps({'items':[{'item_id':'review_a','statement':'Keep literal review_a in this quotation unchanged.','evidence_refs':['public_quote']},{'item_id':'review_b','statement':'Supplier capacity remains unknown.','evidence_refs':[]}],'evidence':[{'id':'public_quote','text':'Exact source quote, including review_a.'}]})


def lines():return '\n'.join(map(json.dumps,[{'i1':{'text_support':'supported','reason':'Exact quoted source supports the stated wording.'}},{'item_id':'i2','text_support':'unclear','reason':'Supplier capacity remains unconfirmed.'}]))


def send(monkeypatch,text,*,contract=None,body_prompt=None,finish='stop'):
    calls=[];usage=[]
    class Reply(BytesIO):status=200;headers={}
    def load(request,**kw):
        calls.append(json.loads(request.data));return Reply(json.dumps({'choices':[{'message':{'content':text},'finish_reason':finish}],'usage':{'prompt_tokens':12,'completion_tokens':34}}).encode())
    monkeypatch.setattr(m,'urlopen',load);p=m.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B');request=ModelRequest('research_review',body_prompt or prompt(),contract or schema(),timeout_seconds=180,max_output_tokens=32768)
    try:return p._complete(request,capture_usage=lambda x,**kw:usage.append(x)),calls,usage
    except Exception as e:e.observed=(calls,usage);raise


def test_exact_alias_bijection_changes_only_typed_labels_and_restores_whole_native_contract(monkeypatch):
    result,calls,usage=send(monkeypatch,lines());assert result.content=={'items':{'review_a':{'text_support':'supported','reason':'Exact quoted source supports the stated wording.'},'review_b':{'text_support':'unclear','reason':'Supplier capacity remains unconfirmed.'}}}
    m._local_response_schema(schema()).validate(result.content);assert len(calls)==len(usage)==1
    body=calls[0];wire=json.loads(body['messages'][1]['content'].rsplit('\n',1)[1]);original=json.loads(prompt().rsplit('\n',1)[1]);expected=deepcopy(original)
    for i,item in enumerate(expected['items']):item['item_id']='i'+str(i+1)
    assert wire==expected and wire['evidence']==original['evidence']
    assert '"review_a"' not in body['messages'][0]['content'] and '"i1"' in body['messages'][0]['content']
    assert body['stream'] is True and 'response_format' not in body


@pytest.mark.parametrize('fault',['unknown','duplicate','native_id','missing','extra','partial','wrong_enum','extra_field','blank','wrapper','escaped','nonfinite','duplicate_json_key'])
def test_alias_rows_reject_any_incomplete_unknown_or_ambiguous_response(monkeypatch,fault):
    rows=list(map(json.loads,lines().splitlines()));text=None
    if fault=='unknown':rows[1]['item_id']='i3'
    elif fault=='duplicate':rows[1]['item_id']='i1'
    elif fault=='native_id':rows[1]['item_id']='review_b'
    elif fault=='missing':rows.pop()
    elif fault=='extra':rows.append({'i3':{'text_support':'supported','reason':'Unknown'}})
    elif fault=='partial':rows[0]['i1'].pop('reason')
    elif fault=='wrong_enum':rows[0]['i1']['text_support']='verified'
    elif fault=='extra_field':rows[0]['i1']['evidence_refs']=['invented']
    elif fault=='blank':text=lines().replace('\n','\n\n')
    elif fault=='wrapper':text=json.dumps({'items':rows})
    elif fault=='escaped':text=json.dumps(lines())
    elif fault=='nonfinite':text=lines().replace('"supported"','NaN')
    elif fault=='duplicate_json_key':text=lines().replace('"i1":','"i1":{},"i1":',1)
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,text if text is not None else '\n'.join(map(json.dumps,rows)))
    calls,usage=caught.value.observed;assert len(calls)==len(usage)==1 and usage[0]['output_units']==34


@pytest.mark.parametrize('fault',['missing_map','unknown_native','duplicate_native','wrong_label','missing_context_item','duplicate_context_item'])
def test_ambiguous_or_unbound_alias_contract_is_proven_unsent(monkeypatch,fault):
    s=schema();p=prompt()
    if fault=='missing_map':s.pop(m.REVIEW_ALIAS_KEY)
    elif fault=='unknown_native':s[m.REVIEW_ALIAS_KEY]['i2']='invented'
    elif fault=='duplicate_native':s[m.REVIEW_ALIAS_KEY]['i2']='review_a'
    elif fault=='wrong_label':s[m.REVIEW_ALIAS_KEY]['i3']=s[m.REVIEW_ALIAS_KEY].pop('i2')
    else:
        prefix,body=p.rsplit('\n',1);ctx=json.loads(body)
        if fault=='missing_context_item':ctx['items'].pop()
        else:ctx['items'][1]['item_id']='review_a'
        p=prefix+'\n'+json.dumps(ctx)
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,lines(),contract=s,body_prompt=p)
    assert caught.value.attribution['not_sent'] and caught.value.observed==([],[])


def test_alias_mapping_is_not_row_order_or_nearest_native_id_inference(monkeypatch):
    s=schema();s[m.REVIEW_ALIAS_KEY]={'i1':'review_b','i2':'review_a'}
    result,calls,_=send(monkeypatch,lines(),contract=s)
    assert result.content['items']['review_b']['text_support']=='supported' and result.content['items']['review_a']['text_support']=='unclear'
    first=json.loads(calls[0]['messages'][1]['content'].rsplit('\n',1)[1])['items'][0];assert first['item_id']=='i2'


def test_binding_metadata_changes_with_the_exact_native_alias_map():
    p=m.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B');s=schema();before=p.request_body(ModelRequest('research_review',prompt(),s));other=deepcopy(s);other[m.REVIEW_ALIAS_KEY]={'i1':'review_b','i2':'review_a'};after=p.request_body(ModelRequest('research_review',prompt(),other));assert before!=after and before['messages'][0]!=after['messages'][0]


def test_old_v2_native_review_schema_keeps_its_exact_declared_wire():
    p=m.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B');s=native_schema();body=p.request_body(ModelRequest('research_review',prompt(),s));assert body['messages'][1]['content']==prompt() and 'Packet binding metadata' not in body['messages'][0]['content']

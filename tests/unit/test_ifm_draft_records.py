"""Complete declared draft records, with no network or tolerant JSON recovery."""
from copy import deepcopy
from io import BytesIO
import json
import pytest
from saqr.contracts.research import ResearchDecision
from saqr.model_service.providers import draft_records as rows, openai_compatible as provider
from saqr.model_service.service import ModelRequest, ModelUnavailable


def schema():
    s=ResearchDecision.model_json_schema();s['properties'].pop('outcome');s['required']=['action','rationale','plan','retrieval_assessment']
    candidate=s['$defs']['ResearchCandidate'];claim=s['$defs']['ResearchClaim']
    for item in (candidate,claim):
        item['properties'].pop('passage');item['required'].remove('passage')
        item['properties']['quote_ref']={'enum':['quote_public']};item['required'].append('quote_ref')
    candidate['properties'].pop('source_id');candidate['required'].remove('source_id')
    candidate['properties']['candidate_ref']={'enum':['','lead_native']};candidate['required'].append('candidate_ref')
    candidate['properties']['questions']['maxItems']=0
    s['properties']['action']={'type':'object','properties':{'kind':{'enum':['finish','clarify']}},'required':['kind'],'additionalProperties':False}
    s['properties']['plan']['const']=['Event photography · Dubai']
    s[rows.KEY]=rows.VERSION
    return s


def records():
    return [{'record':'header','action':{'kind':'finish'},'rationale':'The saved public material supports leads, with unresolved supplier facts.','plan':['Event photography · Dubai']},
        {'record':'assessment','retrieval_action_id':'receipt_native','next_step':'partial','reason':'Supplier-only questions remain unconfirmed.'},
        {'record':'condition','request_key':'goal','area':'Event photography · Dubai','status':'missing','gap_owner':'public_source','source_refs':[],'reason':'Not every requirement is supported.'},
        {'record':'finding_update','item_id':'','statement':'The page describes event photography.','evidence_ref':'quote_public'},
        {'record':'open_point_update','question':'Can the supplier cover this event?','owner':'supplier','next_action':'Prepare a condition-linked question.','material':True},
        {'record':'supplier','supplier_key':'s1','candidate_ref':'lead_native','name':'Example Studio','website':'','quote_ref':'quote_public','summary':'A public lead, not qualified.','fit':'partial'},
        {'record':'claim','supplier_key':'s1','claim_key':'service','statement':'Event photography is supplier-stated.','source_id':'source_public','quote_ref':'quote_public'}]


def encode(value):return '\n'.join(map(json.dumps,[*value,{'record':'end'}]))


def send(monkeypatch,text,*,finish='stop',contract=None):
    calls=[];usage=[]
    class Reply(BytesIO):status=200;headers={}
    def load(request,**kw):
        calls.append(json.loads(request.data))
        return Reply(json.dumps({'choices':[{'message':{'content':text},'finish_reason':finish}],'usage':{'prompt_tokens':20,'completion_tokens':40}}).encode())
    monkeypatch.setattr(provider,'urlopen',load)
    model=provider.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    try:return model._complete(ModelRequest('research_plan','Authored saved-public-only need',contract or schema(),timeout_seconds=180,max_output_tokens=32768),capture_usage=lambda x,**kw:usage.append(x)),calls,usage
    except Exception as e:e.observed=(calls,usage);raise


def test_declared_records_assemble_exact_native_fields_and_validate_whole_schema(monkeypatch):
    result,calls,usage=send(monkeypatch,encode(records()))
    c=result.content
    assert c['action']=={'kind':'finish'} and c['plan']==['Event photography · Dubai']
    assert c['retrieval_assessment']['conditions']==[{k:v for k,v in records()[2].items() if k!='record'}]
    assert c['candidates']==[{'candidate_ref':'lead_native','name':'Example Studio','website':'','quote_ref':'quote_public','summary':'A public lead, not qualified.','fit':'partial','claims':[{'claim_key':'service','statement':'Event photography is supplier-stated.','source_id':'source_public','quote_ref':'quote_public'}],'questions':[]}]
    assert not c['findings'] and not c['open_points'] and len(c['finding_updates'])==len(c['open_point_updates'])==1
    assert 'outcome' not in c
    provider._local_response_schema(schema()).validate(c)
    assert len(calls)==len(usage)==1 and result.output_units==40
    assert len(calls[0]['messages'][0]['content'].encode())<=len(json.dumps(schema(),separators=(',',':')).encode())+1792
    assert 'JSON RECORDS' in calls[0]['messages'][0]['content'] and 'response_format' not in calls[0] and calls[0]['stream']


@pytest.mark.parametrize('fault',['missing_end','wrong_count','double_end','row_after_end','missing_header','double_header','double_assessment',
    'duplicate_supplier','orphan_claim','duplicate_claim','duplicate_condition','unknown_record','unknown_key','nested_claims','nested_questions',
    'unknown_quote','unknown_candidate','wrong_plan','unknown_condition_source','nonfinite','duplicate_json_key','whole_wrapper','whole_escaped',
    'blank','markdown','truncated','extra_closing','missing_required','too_many_suppliers','bool_count','oversize_rows'])
def test_incomplete_ambiguous_or_invalid_rows_reject_whole_answer_without_retry(monkeypatch,fault):
    value=records();contract=schema();text=None
    if fault=='missing_end':text='\n'.join(map(json.dumps,value))
    elif fault=='wrong_count':text=encode(value).replace('{"record": "end"}','{"record":"end","records":19}')
    elif fault=='double_end':value.append({'record':'end','records':7})
    elif fault=='row_after_end':text=encode(value)+'\n'+json.dumps(value[2])
    elif fault=='missing_header':value.pop(0)
    elif fault=='double_header':value.insert(2,deepcopy(value[0]))
    elif fault=='double_assessment':value.insert(2,deepcopy(value[1]))
    elif fault=='duplicate_supplier':value.append(deepcopy(value[5]))
    elif fault=='orphan_claim':value[6]['supplier_key']='s2'
    elif fault=='duplicate_claim':value.append(deepcopy(value[6]))
    elif fault=='duplicate_condition':value.append(deepcopy(value[2]))
    elif fault=='unknown_record':value[2]['record']='invented'
    elif fault=='unknown_key':value[5]['secret']='forbidden'
    elif fault=='nested_claims':value[5]['claims']=[]
    elif fault=='nested_questions':value[5]['questions']=[]
    elif fault=='unknown_quote':value[5]['quote_ref']='invented'
    elif fault=='unknown_candidate':value[5]['candidate_ref']='invented'
    elif fault=='wrong_plan':value[0]['plan']=['Unconfirmed extra stage']
    elif fault=='unknown_condition_source':
        contract['$defs']['RetrievalCondition']['properties']['source_refs']['items']['enum']=['source_public'];value[2]['source_refs']=['private_id']
    elif fault=='nonfinite':text=encode(value).replace('"partial"','NaN',1)
    elif fault=='duplicate_json_key':text=encode(value).replace('"record": "header"','"record":"header","record":"end"')
    elif fault=='whole_wrapper':text=json.dumps({'records':value})
    elif fault=='whole_escaped':text=json.dumps(encode(value))
    elif fault=='blank':text=encode(value).replace('\n','\n\n',1)
    elif fault=='markdown':text='```jsonl\n'+encode(value)+'\n```'
    elif fault=='truncated':text=encode(value)[:-1]
    elif fault=='extra_closing':text=encode(value)+']}'
    elif fault=='missing_required':value[5].pop('quote_ref')
    elif fault=='too_many_suppliers':value.extend([{**value[5],'supplier_key':'s'+str(n)} for n in range(2,10)])
    elif fault=='bool_count':text=encode(value).replace('{"record": "end"}','{"record":"end","records":true}')
    elif fault=='oversize_rows':text='\n'.join([json.dumps(value[0])]*256)
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,text if text is not None else encode(value),contract=contract)
    calls,usage=caught.value.observed
    assert len(calls)==len(usage)==1 and usage[0]['output_units']==40


def test_canonical_cross_row_constraints_still_reject_after_lossless_assembly(monkeypatch):
    contract=schema();contract['properties']['candidates']['minItems']=2
    with pytest.raises(ModelUnavailable) as caught:send(monkeypatch,encode(records()),contract=contract)
    assert caught.value.attribution['response_schema_failed']


def test_output_limit_never_becomes_a_valid_batch(monkeypatch):
    with pytest.raises(ModelUnavailable):send(monkeypatch,encode(records()),finish='length')


@pytest.mark.parametrize('model,task',[('generic','research_plan'),('IFM/K2-Horizon-375B-A23B','research_review'),('IFM/K2-Horizon-375B-A23B','research_intake')])
def test_other_tasks_or_models_cannot_activate_declared_records(model,task):
    p=provider.OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id=model)
    with pytest.raises(ModelUnavailable) as caught:p.request_body(ModelRequest(task,'Authored',schema()))
    assert caught.value.attribution['not_sent']


def test_no_undeclared_legacy_fallback_and_original_malformed_tail_remains_rejected(monkeypatch):
    contract=schema();contract.pop(rows.KEY)
    with pytest.raises(ModelUnavailable):send(monkeypatch,encode(records()),contract=contract)
    with pytest.raises(ModelUnavailable):send(monkeypatch,'{"action":{"kind":"finish"},"candidates":[]}]}')


def test_records_accept_only_the_declared_separator_at_one_explicit_ifm_final_boundary(monkeypatch):
    result,calls,usage=send(monkeypatch,'<ifm|think_fast>private reasoning is not parsed</ifm|think_fast> **\n\n'+encode(records()))
    assert result.content['candidates'][0]['candidate_ref']=='lead_native' and len(calls)==1


@pytest.mark.parametrize('prefix',[' **\n\n','</ifm|think_fast>**\n\n','</ifm|think_fast> **\nprose\n','</ifm|think_fast> **\n\n```jsonl\n','</ifm|think_fast></ifm|think_fast> **\n\n'])
def test_separator_never_becomes_general_markdown_stripping_or_json_search(monkeypatch,prefix):
    with pytest.raises(ModelUnavailable):send(monkeypatch,prefix+encode(records()))


def test_generic_or_undeclared_wire_does_not_strip_the_records_separator(monkeypatch):
    contract=schema();contract.pop(rows.KEY)
    with pytest.raises(ModelUnavailable):send(monkeypatch,'</ifm|think_fast> **\n\n'+json.dumps({'action':{'kind':'finish'},'rationale':'Authored','plan':['Event photography · Dubai']}),contract=contract)

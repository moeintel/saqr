"""Authored flat-wire and deterministic completion regressions; no network."""
from copy import deepcopy
import json
import pytest
from saqr.workflows.market_research import decode_candidate_quotes, research_view
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.model_service.service import ModelResponse
from saqr.workflows.research_methods import evidence_reference
from test_draft_format_correction import format_flow, hybrid


def quote_state():
    source={'id':'public_fixture','text':'Example Studio offers event photography. Availability and service area remain unknown.'}
    ref=evidence_reference(source,source['text'])
    return {'sources':[source],'evidence_refs':{ref:{'source_id':source['id'],'passage':source['text']}}},ref


def lead(ref,**kw):
    return {'name':'Example Studio','website':'','summary':'Possible supplier; current coverage is unconfirmed.','quote_ref':ref,'questions':[],**kw}


def test_flat_quote_selection_keeps_exact_native_text_and_does_not_mutate_inputs():
    state,ref=quote_state();value=[lead(ref,claims=[{'claim_key':'service','statement':'Event photography is stated.','source_id':'public_fixture','quote_ref':ref}])]
    before=deepcopy((state,value));out=decode_candidate_quotes(value,state,flat=True)
    assert (state,value)==before
    assert out[0]['passage']==out[0]['claims'][0]['passage']==state['sources'][0]['text']
    assert out[0]['source_id']=='public_fixture' and 'quote_ref' not in out[0]


@pytest.mark.parametrize('fault',['missing','unknown','source_override','passage_override','wrong_claim_source','missing_claim_ref','changed_text','changed_quote','nine','wrong_container'])
def test_flat_candidates_keep_explicit_reference_and_full_native_backstops(fault):
    state,ref=quote_state();value=[lead(ref)]
    if fault=='missing':value[0].pop('quote_ref')
    elif fault=='unknown':value[0]['quote_ref']='invented'
    elif fault=='source_override':value[0]['source_id']='public_fixture'
    elif fault=='passage_override':value[0]['passage']=state['sources'][0]['text']
    elif fault=='wrong_claim_source':value[0]['claims']=[{'claim_key':'service','statement':'Saved service.','source_id':'wrong','quote_ref':ref}]
    elif fault=='missing_claim_ref':value[0]['claims']=[{'claim_key':'service','statement':'Saved service.','source_id':'public_fixture'}]
    elif fault=='changed_text':state['sources'][0]['text']+=' Changed.'
    elif fault=='changed_quote':state['evidence_refs'][ref]['passage']='Fabricated source text.'
    elif fault=='nine':value*=9
    else:value={ref:value}
    with pytest.raises(ValueError):decode_candidate_quotes(value,state,flat=True)


def test_empty_flat_selection_is_not_inferred_and_eight_total_is_enforced():
    assert decode_candidate_quotes([],{'sources':[],'evidence_refs':{}},flat=True)==[]
    state,ref=quote_state();assert len(decode_candidate_quotes([lead(ref)]*8,state,flat=True))==8


def test_current_schema_has_one_flat_array_no_model_outcome_and_no_repeated_questions(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch);result=flow.drive(case)
    request,ctx=next((q,c) for q,c in calls if q.task=='research_plan')
    assert request.prompt_version=='market-research-structured-v6-flat-native'
    props=request.response_schema['properties'];candidate=request.response_schema['$defs']['ResearchCandidate']
    assert props['candidates']['type']=='array' and props['candidates']['maxItems']==8
    assert 'outcome' not in props and 'outcome' not in request.response_schema['required']
    assert 'quote_ref' in candidate['required'] and candidate['properties']['questions']['maxItems']==0
    assert 'passage' not in candidate['properties'] and 'source_id' not in candidate['properties']
    assert 'Do not emit outcome' in request.prompt and len(request.prompt.encode())<=25000
    corrected=next(a for a in result['actions'] if a['kind']=='model' and a['status']=='completed' and a['input']['task']=='research_plan')
    assert corrected['result']['completion_authority']=={'version':'native-supplier-completion-v1','model_outcome_absent':True,'outcome':'diminishing_returns','complete_review_required':True}
    assert result['state']['review_current'] and result['state']['review']['complete']
    schema={'type':'object','properties':{'candidates':props['candidates']},'required':['candidates'],'additionalProperties':False,'$defs':request.response_schema['$defs']}
    ref=ctx['sources'][0]['quote_refs'][0]['ref'];validator=_local_response_schema(schema)
    validator.validate({'candidates':[lead(ref)]})
    for bad in ({ref:[lead(ref)]},[lead('unknown')],[lead(ref,questions=[{'question':'Can you confirm availability?','reason':'Unconfirmed.','requirement_key':'area'}])]):
        assert list(validator.iter_errors({'candidates':bad}))


def test_same_false_readiness_scenario_becomes_reviewed_partial_with_local_questions(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch,max_requests=40)
    provider=flow.model._provider;original=provider._complete
    def answer(request,**kwargs):
        response=original(request,**kwargs)
        if request.task!='research_plan':return response
        ctx=json.loads(request.prompt.split('\n',1)[1]);content=deepcopy(response.content)
        source=next(s for s in ctx['sources'] if 'Shutter Studio' in s['text'])
        ref=source['quote_refs'][0]['ref']
        content['candidates']=[lead(ref),lead(ref,name='Shutter Studio')]
        content['finding_updates']=[{'item_id':'','statement':'The saved directory names Example Studio and Shutter Studio as photography leads.','evidence_ref':ref}]
        content['open_points']=[{'question':'Saved evidence does not establish five distinct suppliers.','owner':'public_source','next_action':'Keep the incomplete shortlist visible.','material':True}]
        conditions=content['retrieval_assessment']['conditions'];area=next(c for c in conditions if c['request_key']=='area')
        area.update(status='needs_supplier',gap_owner='supplier',reason='Current Dubai service needs supplier confirmation.')
        content['retrieval_assessment']['next_step']='supplier_questions'
        _local_response_schema(request.response_schema).validate(content)
        return ModelResponse(content,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
    monkeypatch.setattr(provider,'_complete',answer)
    before=research_view(repository,case);result=flow.drive(case)
    assert result['status']=='diminishing_returns',result['reason']
    assert len(result['state']['candidates'])==2 and result['state']['review']['complete'] and result['state']['review_current']
    assert result['report']['status']=='Partial' and not result['report']['recommendation']['handover_available']
    assert all(any(q['requirement_key']=='area' for q in c['questions']) for c in result['state']['candidates'])
    assert result['state']['completion_proposal']['outcome']=='diminishing_returns'
    assert result['state']['deadline']==before['state']['deadline'] and result['state']['limits']==before['state']['limits']
    assert sum(q.task=='research_plan' for q,c in calls)==2
    assert not flow.database.fetch_all('select * from outbox') and not flow.database.fetch_all('select * from index_jobs')


def test_model_selected_outcome_is_rejected_even_if_a_provider_bypasses_schema(hybrid,repository,monkeypatch):
    case,flow,calls=format_flow(hybrid,repository,monkeypatch)
    provider=flow.model._provider;original=provider._complete
    def false_ready(request,**kwargs):
        response=original(request,**kwargs)
        if request.task!='research_plan':return response
        content={**response.content,'outcome':'ready_for_qualification'}
        assert list(_local_response_schema(request.response_schema).iter_errors(content))
        return ModelResponse(content,response.provider,response.model_id,response.model_version,response.latency_ms,response.input_units,response.output_units)
    monkeypatch.setattr(provider,'_complete',false_ready)
    result=flow.drive(case)
    assert result['status']=='failed' and not result['state']['review_current']
    assert not result['report']['recommendation']['handover_available'] and sum(q.task=='research_plan' for q,c in calls)==2


def test_old_or_nonunified_keyed_contract_is_preserved(repository):
    from test_keyed_quote_candidates import contract
    _,_,request,validator=contract(repository)
    assert request.prompt_version=='market-research-structured-v5-draft-format'
    assert request.response_schema['properties']['candidates']['type']=='object' and 'outcome' in request.response_schema['properties']


@pytest.mark.parametrize(('target','next_step','expected'),[(1,'review_findings','ready_for_qualification'),(2,'review_findings','diminishing_returns'),(1,'partial','diminishing_returns')])
def test_native_completion_can_distinguish_ready_from_insufficient_distinct_suppliers(hybrid,repository,monkeypatch,target,next_step,expected):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.controls.access import AccessService
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from test_hybrid_retrieval import build, OWNER
    db,_,encoder,_=hybrid;build(hybrid)
    case=repository.create_case(title='Authored native completion control',description='Offline engineering only',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(OWNER,case,'owner',granted_by='test')
    provider=OpenAICompatibleProvider(base_url='https://fixture.invalid',api_key='offline',model_id='IFM/K2-Horizon-375B-A23B')
    calls=[]
    def complete(request,**kwargs):
        ctx=json.loads(request.prompt.split('\n',1)[1]);calls.append(request)
        if request.task=='research_review':
            body={'items':{i['item_id']:{'text_support':'supported','reason':'Authored engineering control, not sourcing evidence.'} for i in ctx['items']}}
        else:
            s=next(s for s in ctx['sources'] if s.get('supplier_name')=='Example Studio');ref=s['quote_refs'][0]['ref']
            body={'action':{'kind':'finish'},'plan':ctx['plan'],'rationale':'Authored evidence-based completion control.',
                'candidates':[lead(ref,website=s['supplier_website'])],
                'finding_updates':[{'item_id':'','statement':'The saved supplier page describes event photography in Dubai.','evidence_ref':ref}],
                'retrieval_assessment':{'retrieval_action_id':ctx['retrieval_receipt']['action_id'],
                    'conditions':[{'request_key':c['key'],'area':ctx['plan'][0],'status':'missing' if c['key']=='goal' or c['key']=='supplier_target' and target>1 else 'supported',
                        'gap_owner':'public_source' if c['key']=='goal' or c['key']=='supplier_target' and target>1 else 'none',
                        'source_refs':[] if c['key']=='goal' or c['key']=='supplier_target' and target>1 else [s['id']],
                        'reason':'More distinct suppliers remain needed.' if c['key']=='supplier_target' and target>1 else 'Authored exact source support.'} for c in ctx['research_conditions']],
                    'next_step':next_step,'reason':'Review the complete draft; qualification remains separate.'}}
        _local_response_schema(request.response_schema).validate(body)
        return ModelResponse(body,'openai_compatible',provider.model_id,'fixture',1,100,50)
    monkeypatch.setattr(provider,'_complete',complete)
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:monkeypatch.setenv(key,'0')
    flow=ResearchFlow(repository,provider,SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','mode':'suppliers','category_group':'Marketing & Media','specific_purchase':'event photography','target_supplier_count':target,'depth':'standard','source_mode':'public','automatic_public':False,'request_key':'native-completion-positive','max_requests':30,'minutes':15},principal_id=OWNER)
    result=flow.drive(case)
    assert result['status']==expected,result['reason']
    assert result['state']['review_current'] and result['state']['review']['complete']
    assert len(result['state']['candidates'])==1 and sum(q.task=='research_plan' for q in calls)==1
    assert result['report']['recommendation']['handover_available']==(expected=='ready_for_qualification')
    assert not db.fetch_all('select * from outbox') and not db.fetch_all('select * from index_jobs')

"""Authored reference-ownership controls; no sourcing-quality or model claims."""
from copy import deepcopy
from types import SimpleNamespace
import pytest
from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows import research_review as review
from saqr.workflows.research_retrieval import ResearchContextLimit


def items():
    return [{'item_id':'review_unknown','kind':'question','statement':'Availability is unknown.','evidence_refs':[]},
            {'item_id':'review_fact','kind':'finding','statement':'Authored service wording.','evidence_refs':['ref_one','ref_two']}]


def body(support='supported'):
    return {'items':{i['item_id']:{'text_support':support,'reason':'Explicit authored judgment; not independent truth.'} for i in items()}}


def schema(native=True):
    flow=object.__new__(ResearchFlow);flow._model=SimpleNamespace(research_protocol={'constrained':True})
    return _local_response_schema(flow._review_schema(items(),native_refs=native))


@pytest.mark.parametrize('support',['supported','unsupported','contradicted','unclear'])
def test_exact_native_basis_including_empty_never_changes_the_explicit_judgment(support):
    authored,original=body(support),items();before=deepcopy((authored,original))
    schema().validate(authored)
    decision=review.decode_native_verdicts(authored,original)
    assert (authored,original)==before
    assert [i.evidence_refs for i in decision.items]==[[],['ref_one','ref_two']]
    assert all(i.text_support==support for i in decision.items)
    decision.items[1].evidence_refs.append('mutation')
    assert original==before[1]


@pytest.mark.parametrize('field,value',[('evidence_refs',[]),('evidence_refs',['foreign']),('item_id','review_unknown'),('extra',True)])
def test_reference_or_extra_model_fields_are_rejected_not_removed(field,value):
    authored=body();authored['items']['review_unknown'][field]=value
    assert list(schema().iter_errors(authored))
    with pytest.raises(ValueError):review.decode_native_verdicts(authored,items())


@pytest.mark.parametrize('fault',['missing','foreign','wrong_root','wrong_item','bad_reason','bad_verdict','extra_root'])
def test_incomplete_unknown_or_malformed_answers_cannot_bind_to_another_item(fault):
    authored=body()
    if fault=='missing':authored['items'].pop('review_fact')
    elif fault=='foreign':authored['items']['review_foreign']=authored['items'].pop('review_fact')
    elif fault=='wrong_root':authored=[]
    elif fault=='wrong_item':authored['items']['review_fact']=[]
    elif fault=='bad_reason':authored['items']['review_fact']['reason']=''
    elif fault=='bad_verdict':authored['items']['review_fact']['text_support']='qualified'
    else:authored['extra']=True
    with pytest.raises(ValueError):review.decode_native_verdicts(authored,items())


@pytest.mark.parametrize('refs',[None,['same','same'],[''],[False],['ref']*13])
def test_corrupt_native_basis_is_not_inferred_normalized_or_truncated(refs):
    original=items();original[1]['evidence_refs']=refs
    with pytest.raises(ValueError):review.decode_native_verdicts(body(),original)


def test_saved_failure_shape_stays_rejected_in_legacy_and_new_wire_contracts():
    rejected={'items':{'review_unknown':{'text_support':'supported','reason':'Authored unknown remains.','evidence_refs':['ref_one']},
                       'review_fact':{'text_support':'supported','reason':'Authored support.','evidence_refs':['ref_one']}}}
    assert any(e.validator=='maxItems' for e in schema(False).iter_errors(rejected))
    assert list(schema(True).iter_errors(rejected))
    with pytest.raises(ValueError):review.decode_native_verdicts(rejected,items())
    assert rejected['items']['review_unknown']['evidence_refs']==['ref_one']


def test_planner_reserves_the_actual_joint_prompt_and_retains_complete_scans():
    source={'id':'authored','text':'Authored source context.\n'*1700}
    evidence={'ref':{'evidence_ref':'ref','source_id':'authored','passage':'Authored source context.','context':source['text']}}
    original=[{'item_id':'review_authored','kind':'finding','statement':'Authored review.','evidence_refs':['ref']}]
    def long(*args):raise ResearchContextLimit('Authored direct request cannot fit')
    plan=review.build_plan(original,evidence,{'authored':source},long,{},final_prefix=review.native_final_prompt())
    review.validate_plan(plan,original,evidence,{'authored':source})
    assert any(s['stage']=='scan' for s in plan['steps']) and plan['steps'][-1]['stage']=='adjudicate'
    with pytest.raises(review.ReviewCapacity):
        review.build_plan(original,evidence,{'authored':source},long,{},final_prefix='x'*25001)
    assert 'Return only text_support and reason' in review.native_final_prompt()
    assert 'Supported factual items need a nonempty own reference' not in review.native_final_prompt()

"""Adversarial complete-source fan-in controls; authored data, no model labels."""
from copy import deepcopy
import pytest
from saqr.workflows import research_review as review
from saqr.workflows.research_methods import evidence_packet
from saqr.workflows.research_retrieval import ResearchContextLimit
from saqr.contracts.research import ResearchReviewScan
from saqr.model_service.providers.openai_compatible import _local_response_schema


def plan_case(length=30000,metadata=9000,max_steps=200):
 source={'id':'public-authored-source','text':'Example Studio. '+('Exact authored public text, no authority. '*1000)[:length],
  'url':'https://example.com/','type':'page'}
 packet=evidence_packet(source,source['text'][:1200]);evidence={packet['evidence_ref']:packet};sources={source['id']:source}
 item={'item_id':'review_authored','statement':'Authored composite item. '+'x'*metadata,
  'evidence_refs':[packet['evidence_ref']],'kind':'report_consistency','entity':{}}
 def direct(*a):raise ResearchContextLimit('Authored direct overflow')
 plan=review.build_plan([item],evidence,sources,direct,{},max_steps=max_steps)
 return plan,[item],evidence,sources


def test_oversized_four_selection_fan_in_gets_a_finite_plan_without_omitting_source_tail():
 plan,items,evidence,sources=plan_case();scans=[s for s in plan['steps'] if s['stage']=='scan']
 assert any(s['selection_limit']<4 for s in scans)
 review.validate_plan(plan,items,evidence,sources)
 assert scans[0]['start']==0 and scans[-1]['end']==len(sources[scans[0]['source_id']]['text'])
 for a,b in zip(scans,scans[1:]):assert b['start']<=a['end']
 final=plan['steps'][-1];assert final['item_ids']==['review_authored'] and final['scan_indices']==[s['index'] for s in scans]
 payload=review.adjudication_payload({},items,evidence,scans,sources)
 assert len(review.bounded_prompt(review.FINAL_PROMPT,payload).encode())<=25000


def test_existing_four_selection_capacity_remains_available_when_it_fits():
 plan,items,evidence,sources=plan_case(length=18000,metadata=3000)
 assert all(s['selection_limit']==4 for s in plan['steps'] if s['stage']=='scan')
 review.validate_plan(plan,items,evidence,sources)


@pytest.mark.parametrize('limit',[1,2,3,4])
def test_wire_and_native_share_the_frozen_distinct_selection_limit_with_both_relations(limit):
 plan,items,evidence,sources=plan_case();step=deepcopy(next(s for s in plan['steps'] if s['stage']=='scan'));step['selection_limit']=limit
 body={'items':[{'item_id':items[0]['item_id'],'selections':[{'block_id':b['block_id'],'relation':'both'} for b in step['blocks'][:limit]],'overflow':True,'unresolved_context':False}]}
 original=deepcopy(body);schema=review.scan_schema(items,step['blocks'],False,limit)
 _local_response_schema(schema).validate(body)
 result=review.validate_scan(step,review.decode_scan(body));assert body==original
 assert result[0]['support']==result[0]['challenge']==[b['block_id'] for b in step['blocks'][:limit]]
 assert result[0]['overflow'] is True
 if limit<4:
  excess=deepcopy(body);excess['items'][0]['selections'].append({'block_id':step['blocks'][limit]['block_id'],'relation':'challenge'})
  assert list(_local_response_schema(schema).iter_errors(excess))
  with pytest.raises(ValueError):review.validate_scan(step,review.decode_scan(excess))


@pytest.mark.parametrize('limit',[True,0,-1,5,None])
def test_invalid_limits_cannot_be_smuggled_into_schema_native_validation_or_resealed_plan(limit):
 plan,items,evidence,sources=plan_case();step=next(s for s in plan['steps'] if s['stage']=='scan');step['selection_limit']=limit
 with pytest.raises(ValueError):review.scan_schema(items,step['blocks'],True,limit)
 with pytest.raises(ValueError):review.validate_scan(step,ResearchReviewScan(items=[{'item_id':items[0]['item_id'],'support':[],'challenge':[],'overflow':False,'unresolved_context':False}]))
 plan['digest']=review.digest({k:v for k,v in plan.items() if k!='digest'})
 with pytest.raises(ValueError):review.validate_plan(plan,items,evidence,sources)


@pytest.mark.parametrize('flag',['overflow','unresolved_context'])
def test_a_smaller_limit_never_hides_overflow_or_unresolved_context(flag):
 plan,items,evidence,sources=plan_case();step=next(s for s in plan['steps'] if s['stage']=='scan')
 value={'item_id':items[0]['item_id'],'support':[],'challenge':[],'overflow':False,'unresolved_context':False,flag:True}
 result=review.validate_scan(step,ResearchReviewScan(items=[value]))
 assert review.forced_unclear({'scan_results':{str(step['index']):result}}, {'scan_indices':[step['index']]})=={items[0]['item_id']}


@pytest.mark.parametrize('fault',['action_bound','irreducible_metadata'])
def test_unrepresentable_complete_review_still_stops_without_omissions(fault):
 with pytest.raises(review.ReviewCapacity):plan_case(max_steps=1) if fault=='action_bound' else plan_case(metadata=30000)

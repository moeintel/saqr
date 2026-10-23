"""Offline wording/guard controls; no fixture verdict proves model quality."""
from copy import deepcopy
import json
import pytest
from saqr.contracts.research import ResearchReview
from saqr.workflows import research_review as review
from saqr.workflows.research_methods import (final_review_items,ready_supported,review_is_current,
    research_item_id,review_fingerprint)
from test_research_review import drafted,verdict
from test_long_source_review import long_draft


@pytest.mark.parametrize(('status','wording'),[
    ('open','remains open: relevant requirements are unresolved'),
    ('needs_supplier','needs supplier confirmation: relevant supplier-only facts remain unconfirmed'),
    ('investigated','has been investigated using the cited sources'),
])
def test_coverage_reviews_a_status_qualified_statement_without_mutating_native_state(repository,status,wording):
    _,_,_,_,state=drafted(repository);state['coverage'][0]['status']=status;before=deepcopy(state)
    items,evidence=final_review_items(state);item=next(i for i in items if i['kind']=='coverage')
    assert wording in item['statement'] and item['statement']!=state['coverage'][0]['area']
    assert json.dumps(state['coverage'][0]['area'],ensure_ascii=False) in item['statement']
    assert item['conditions']=={'status':status,'requirement_keys':state['coverage'][0]['requirement_keys']}
    assert {evidence[r]['source_id'] for r in item['evidence_refs']}==set(state['coverage'][0]['source_ids'])
    assert state==before
    assert 'does not establish' in item['statement']


def test_bare_label_receipt_cannot_be_reused_as_the_new_coverage_statement(repository):
    _,_,_,_,state=drafted(repository);state['coverage'][0]['status']='open'
    items,_=final_review_items(state);item=next(i for i in items if i['kind']=='coverage')
    old={k:v for k,v in item.items() if k!='item_id'};old['statement']=state['coverage'][0]['area']
    old_id=research_item_id('review',old)
    assert old_id!=item['item_id']
    no_coverage=deepcopy(state);no_coverage['coverage']=[]
    assert [i for i in items if i['kind']!='coverage']==final_review_items(no_coverage)[0]


def test_open_label_is_delimited_and_cannot_become_a_supplier_absence_claim(repository):
    _,_,_,_,state=drafted(repository);label='Photography · دبي "Dubai"\nNew label'
    state['coverage'][0].update(status='open',area=label)
    item=next(i for i in final_review_items(state)[0] if i['kind']=='coverage')
    assert json.dumps(label,ensure_ascii=False) in item['statement']
    assert 'does not establish supplier fit or show that no suitable suppliers exist' in item['statement']


def test_the_same_progress_guidance_reaches_direct_scan_and_joint_review(repository):
    case,flow,_,_,state=long_draft(repository)
    versions=set()
    for n,step in enumerate(state['review']['plan']['steps']):
        request=flow._review_request(case,deepcopy(state),n,capacity=True)
        assert review.COVERAGE_REVIEW_GUIDANCE in request.prompt
        assert len(request.prompt.encode())<=25000
        versions.add(step['stage'])
    assert versions=={'direct','scan','adjudicate'}
    assert 'Never auto-accept a status' in review.COVERAGE_REVIEW_GUIDANCE


@pytest.mark.parametrize('support',['unsupported','contradicted','unclear'])
def test_open_status_never_overrides_a_rejected_model_verdict(repository,support):
    case,flow,_,_,state=drafted(repository);state['coverage'][0]['status']='open';flow._begin_review(case,state)
    coverage=next(i for i in final_review_items(state)[0] if i['kind']=='coverage')
    for _ in state['review']['batches']:
        reply=verdict(state)
        for i in reply.items:
            if i.item_id==coverage['item_id']:i.text_support=support
        status,_=flow._apply_review(case,state,reply)
    assert state['review']['results'][coverage['item_id']]['text_support']==support
    assert not review_is_current(state) and status!='ready_for_qualification'
    assert state['phase']=='repair' and state['repair_cycles']==1


def test_supported_gap_wording_leaves_partial_and_native_handover_rules_in_place(repository):
    case,flow,_,_,state=drafted(repository);state['coverage'][0]['status']='open'
    state['completion_proposal']['outcome']='diminishing_returns';flow._begin_review(case,state)
    for _ in state['review']['batches']:status,_=flow._apply_review(case,state,verdict(state))
    assert status=='diminishing_returns' and state['phase']=='partial'
    assert review_is_current(state) and not ready_supported(state)
    assert state['coverage'][0]['status']=='open'
    assert not repository.suppliers(case) and not flow.database.fetch_all('SELECT * FROM outbox')


def test_changed_status_or_wording_invalidates_review_and_missing_items_still_fail(repository):
    case,flow,_,_,state=drafted(repository);state['coverage'][0]['status']='open';flow._begin_review(case,state)
    original=state['review']['fingerprint'];state['coverage'][0]['status']='investigated'
    assert original!=review_fingerprint(state)
    with pytest.raises(ValueError,match='no longer matches'):flow._apply_review(case,state,verdict(state))
    flow._begin_review(case,state);reply=verdict(state);reply.items=[]
    with pytest.raises(ValueError,match='exactly one'):flow._apply_review(case,state,reply)


def test_unknown_progress_status_fails_closed_instead_of_inventing_a_safe_gap(repository):
    _,_,_,_,state=drafted(repository);state['coverage'][0]['status']='qualified'
    with pytest.raises(KeyError):final_review_items(state)

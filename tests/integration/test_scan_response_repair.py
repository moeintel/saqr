"""Authored controls, not independent quality labels or real-model results."""
from copy import deepcopy
from dataclasses import replace
import json
import pytest
from pydantic import ValidationError
from saqr.workflows import research_review as review
from saqr.storage.database import read_json,json_text
from saqr.workflows.research_methods import final_review_items,review_is_current
from test_long_source_review import long_draft,native_replay


def wire(step,relation='both',count=None):
    if count is None:count=step['selection_limit']
    return {'items':[{'item_id':key,'selections':[{'block_id':b['block_id'],'relation':relation} for b in step['blocks'][:count]],
        'overflow':True,'unresolved_context':False} for key in step['item_ids']]}


def test_one_shared_selection_budget_replaces_individually_valid_but_combined_excess(repository):
    _,_,_,_,state=long_draft(repository);step=next(s for s in state['review']['plan']['steps'] if s['stage']=='scan')
    body=wire(step,count=5)
    original=deepcopy(body)
    with pytest.raises(ValidationError):review.decode_scan(body)
    assert body==original  # No clipping of support or challenges.
    for constrained in (False,True):
        schema=review.scan_schema([{'item_id':k} for k in step['item_ids']],step['blocks'],constrained)
        definition=schema['$defs']['ResearchScanWireItem']
        assert definition['properties']['selections']['maxItems']==4
        assert not {'support','challenge'} & set(definition['properties'])
        assert schema['$defs']['ResearchScanSelection']['properties']['block_id']['enum']==[b['block_id'] for b in step['blocks']]
        assert schema['$defs']['ResearchScanSelection']['properties']['relation']['enum']==['support','challenge','both']


@pytest.mark.parametrize('fault',['duplicate','foreign','legacy','extra','relation','boolean','missing_item','extra_item'])
def test_selection_wire_and_native_guards_reject_invalid_output(repository,fault):
    _,_,_,_,state=long_draft(repository);step=next(s for s in state['review']['plan']['steps'] if s['stage']=='scan');body=wire(step)
    first=body['items'][0]
    if fault=='duplicate':first['selections'][1]['block_id']=first['selections'][0]['block_id']
    if fault=='foreign':first['selections'][0]['block_id']='foreign_block'
    if fault=='legacy':first['support']=[];first['challenge']=[];first.pop('selections')
    if fault=='extra':first['private_notes']='must not be accepted'
    if fault=='relation':first['selections'][0]['relation']='qualification'
    if fault=='boolean':first['overflow']='false'
    if fault=='missing_item':body['items'].pop()
    if fault=='extra_item':body['items'].append({**first,'item_id':'foreign_item'})
    with pytest.raises((ValueError,ValidationError)):review.validate_scan(step,review.decode_scan(body))


def test_frozen_explicit_both_selections_retain_every_relation_and_overflow(repository):
    _,_,_,_,state=long_draft(repository);step=next(s for s in state['review']['plan']['steps'] if s['stage']=='scan')
    decision=review.decode_scan(wire(step));saved=review.validate_scan(step,decision)
    for item in saved:
        assert item['support']==item['challenge']==[b['block_id'] for b in step['blocks'][:step['selection_limit']]]
        assert item['overflow'] is True and item['unresolved_context'] is False
    state['review']['scan_results']={str(step['index']):saved}
    assert review.forced_unclear(state['review'],{'scan_indices':[step['index']]})==set(step['item_ids'])


def test_both_relation_observations_fit_the_conservative_joint_capacity(repository):
    _,flow,_,_,state=long_draft(repository);items,evidence=final_review_items(state);sources={s['id']:s for s in state['sources']}
    for step in state['review']['plan']['steps']:
        if step['stage']!='adjudicate':continue
        selected=[i for i in items if i['item_id'] in step['item_ids']];scans=[state['review']['plan']['steps'][n] for n in step['scan_indices']]
        results={str(s['index']):review.validate_scan(s,review.decode_scan(wire(s))) for s in scans}
        actual=review.adjudication_payload({},selected,evidence,scans,sources,results)
        capacity=review.adjudication_payload({},selected,evidence,scans,sources)
        assert len(json_text(actual).encode())<=len(json_text(capacity).encode())
        for observation in capacity['observations']:assert observation['support']==observation['challenge']


def test_received_invalid_scan_has_accurate_stage_usage_and_no_automatic_retry(repository,monkeypatch):
    case,flow,_,model,state=native_replay(repository,monkeypatch)
    while True:
        current=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
        if current['pending'].get('review_stage')=='scan':break
        assert flow.step(case)['status']=='running'
    original=model.complete
    def invalid(request):
        response=original(request);step=current['review']['plan']['steps'][current['pending']['batch']]
        body=wire(step,count=5)
        return replace(response,content={'items':{i['item_id']:{k:v for k,v in i.items() if k!='item_id'} for i in body['items']}},finish_reason='stop')
    model.complete=invalid
    result=flow.step(case);count=len(model.calls);last=result['actions'][-1]
    assert result['status']=='failed' and not result['state']['review_current']
    assert 'source-scan answer failed validation' in result['reason']
    assert 'Reported usage is saved' in result['reason']
    assert 'connection' not in result['reason'] and 'uncertain' not in result['reason']
    assert last['result']['received_response'] and last['result']['validation_stage']=='source_scan'
    assert last['usage_state']=='reported' and last['charged_units']==150
    assert result['state']['deadline']==state['deadline'] and result['state']['limits']==state['limits']
    assert flow.step(case) is None and len(model.calls)==count
    assert not repository.suppliers(case) and not flow.database.fetch_all('SELECT * FROM outbox')

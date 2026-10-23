"""Authored control tests; model verdicts here do not establish sourcing quality."""
from copy import deepcopy
from datetime import UTC,datetime,timedelta
import hashlib,json
import pytest
from pydantic import ValidationError
from saqr.contracts.research import ResearchReview,ResearchReviewScan
from saqr.model_service.service import ModelResponse,ModelUnavailable,accounted_model
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.storage.database import json_text,read_json
from saqr.workflows import research_review as review
from saqr.workflows.research_methods import final_review_items,review_fingerprint,review_is_current
from saqr.workflows.research_privacy import public_state,correction_blocks,PrivateContextRequired
from test_research_review import drafted,save_state,verdict


def long_draft(repository):
    case,flow,tool,model,state=drafted(repository,max_requests=40,minutes=15)
    source={**state['sources'][-1],'id':'long-authored-source','url':'https://example.com/long-directory'}
    original=source['text']
    source['text']=original+'\n'+('Authored background with no qualification authority.\n'*590)+'\nNamed photographer: Boundary Studio. Only after written confirmation.\n'+original
    state['sources'].append(source)
    state['findings'] += [{'source_id':source['id'],'passage':original,'statement':'Authored long-source assertion for complete-review control.'},
        {'source_id':source['id'],'passage':original,'statement':'Authored second interpretation requiring the same complete source.'}]
    state['completion_proposal']['outcome']='diminishing_returns'
    flow._begin_review(case,state)
    return case,flow,tool,model,state


def scan_decision(state,**changes):
    step=state['review']['plan']['steps'][state['pending']['batch']]
    return ResearchReviewScan(items=[{'item_id':key,'support':[],'challenge':[],
        'overflow':False,'unresolved_context':False,**changes} for key in step['item_ids']])


def settle_all(flow,case,state,**flags):
    while state.get('pending') and state['pending']['action']=='review':
        index=state['pending']['batch'];step=state['review']['plan']['steps'][index]
        decision=scan_decision(state,**flags) if step['stage']=='scan' else verdict(state)
        result=flow._apply_review(case,state,decision)
    return result


def test_long_plan_is_lossless_bounded_and_incomplete_until_every_native_final_item(repository):
    case,flow,_,_,state=long_draft(repository)
    items,evidence=final_review_items(state);sources={s['id']:s for s in state['sources']}
    review.validate_plan(state['review']['plan'],items,evidence,sources)
    assert not review_is_current(state)
    for n,step in enumerate(state['review']['plan']['steps']):
        request=flow._review_request(case,state,n,capacity=True)
        assert len(request.prompt.encode())<=25000
        assert len(step['item_ids'])<=6
    status,_=settle_all(flow,case,state)
    assert status=='diminishing_returns' and review_is_current(state)
    assert state['phase']=='partial' and set(state['review']['results'])=={i['item_id'] for i in items}
    assert len(state['review']['scan_results'])==sum(s['stage']=='scan' for s in state['review']['plan']['steps'])


@pytest.mark.parametrize('fault',['foreign','duplicate','too_many','missing_item','extra_item'])
def test_scan_rejects_foreign_duplicate_excess_or_incomplete_references(repository,fault):
    _,_,_,_,state=long_draft(repository)
    step=next(s for s in state['review']['plan']['steps'] if s['stage']=='scan')
    body={'items':[{'item_id':key,'support':[],'challenge':[],'overflow':False,'unresolved_context':False} for key in step['item_ids']]}
    first=body['items'][0]
    if fault=='foreign':first['support']=['b_foreign']
    if fault=='duplicate':first['support']=[step['blocks'][0]['block_id']]*2
    if fault=='too_many':first['support']=[b['block_id'] for b in step['blocks'][:3]];first['challenge']=[b['block_id'] for b in step['blocks'][3:5]]
    if fault=='missing_item':body['items'].pop()
    if fault=='extra_item':body['items'].append({**first,'item_id':'review_foreign'})
    with pytest.raises((ValueError,ValidationError)):review.validate_scan(step,ResearchReviewScan.model_validate(body))


@pytest.mark.parametrize('flag',['overflow','unresolved_context'])
def test_scan_flags_cannot_be_overridden_by_a_supported_final_reply(repository,flag):
    case,flow,_,_,state=long_draft(repository)
    status,_=settle_all(flow,case,state,**{flag:True})
    assert status=='running' and state['phase']=='repair' and state['repair_cycles']==1
    assert not review_is_current(state)
    assert any(v['text_support']=='unclear' for v in state['review']['results'].values())


@pytest.mark.parametrize('fault',['missing_scan','gap','tail','foreign_source','changed_text','duplicate_final'])
def test_native_plan_checks_coverage_even_when_an_attacker_rehashes_it(repository,fault):
    _,_,_,_,state=long_draft(repository)
    items,evidence=final_review_items(state);sources={s['id']:s for s in state['sources']};plan=state['review']['plan']
    scan=next(s for s in plan['steps'] if s['stage']=='scan');joint=next(s for s in plan['steps'] if s['stage']=='adjudicate')
    if fault=='missing_scan':joint['scan_indices']=joint['scan_indices'][1:]
    if fault=='gap':scan['blocks']=scan['blocks'][1:];scan['start']=scan['blocks'][0]['start']
    if fault=='tail':
        last=plan['steps'][joint['scan_indices'][-1]];last['blocks']=last['blocks'][:-1];last['end']=last['blocks'][-1]['end']
    if fault=='foreign_source':scan['blocks'][0]['source_id']='foreign'
    if fault=='changed_text':sources[scan['source_id']]['text']+='Changed condition.'
    if fault=='duplicate_final':joint['item_ids'].append(joint['item_ids'][0])
    plan['digest']=review.digest({k:v for k,v in plan.items() if k!='digest'})
    with pytest.raises((ValueError,KeyError)):review.validate_plan(plan,items,evidence,sources)


def test_unicode_paragraph_boundary_and_tail_reconstruct_exactly():
    source={'id':'unicode','text':('αβ🌍 line\n'*2000)+'TAIL: not available without a signed order.'}
    blocks=review.source_blocks(source)
    text=''.join(review.text_block(b,{'unicode':source})['text'] for b in blocks)
    assert text==source['text'] and blocks[0]['start']==0 and blocks[-1]['end']==len(text)
    assert all(len(review.text_block(b,{'unicode':source})['text'].encode())<=1000 for b in blocks)


def test_foreign_schema_notes_and_non_boolean_flags_are_rejected():
    base={'items':[{'item_id':'review_item','support':[],'challenge':[],'overflow':False,'unresolved_context':False}]}
    for field,value in [('overflow',0),('unresolved_context','false'),('reason','PRIVATE MODEL NOTE')]:
        body=deepcopy(base);body['items'][0][field]=value
        with pytest.raises(ValidationError):ResearchReviewScan.model_validate(body)


def test_final_capacity_envelope_counts_shared_ids_and_one_relation_separator_overhead():
    source={'id':'small-source','text':'A'*2200};sources={source['id']:source};blocks=review.source_blocks(source)
    items=[{'item_id':key,'evidence_refs':['ref'],'statement':'Authored assertion','kind':'finding'} for key in ('review_one','review_two')]
    evidence={'ref':{'source_id':source['id'],'context':source['text'],'passage':'A'*10,'evidence_ref':'ref'}}
    scan={'index':0,'item_ids':[i['item_id'] for i in items],'blocks':blocks,'source_id':source['id'],
        'source_hash':hashlib.sha256(source['text'].encode()).hexdigest(),'start':0,'end':len(source['text'])}
    # Both items can select the SAME three blocks: count all six IDs in the
    # observation rows even though delivery shares three exact text blocks.
    result={'0':[{'item_id':i['item_id'],'support':[b['block_id'] for b in blocks],
        'challenge':[],'overflow':False,'unresolved_context':False} for i in items]}
    capacity=review.adjudication_payload({},items,evidence,[scan],sources)
    actual=review.adjudication_payload({},items,evidence,[scan],sources,result)
    assert len(json_text(actual).encode())<=len(json_text(capacity).encode())


def test_multi_source_whole_references_keep_subject_negation_and_both_complete_tails():
    from saqr.workflows.research_methods import evidence_packet
    sources={'a':{'id':'a','type':'page','text':'Same Name Studio A offers photography.\n'+('Context A.\n'*2600)+'END A: date availability is unconfirmed.'},
             'b':{'id':'b','type':'page','text':'Same Name Studio B is a DIFFERENT supplier.\n'+('Context B.\n'*2600)+'END B: does NOT serve this event.'}}
    packets=[evidence_packet(s,s['text']) for s in sources.values()];evidence={p['evidence_ref']:p for p in packets}
    item={'item_id':'review_joint','kind':'report_consistency','statement':'Studio A coverage is not confirmed.',
        'entity':{'name':'Same Name Studio A','website':'https://a.example/'},'evidence_refs':list(evidence),
        'conditions':{'linked_conditions':[{'key':'area','status':'missing','requirement':'Serve this event'}]}}
    def direct(batch):
        if len(json_text([evidence[r]['context'] for i in batch for r in i['evidence_refs']]).encode())>25000:
            raise review.ResearchContextLimit('Authored complete-context capacity')
    plan=review.build_plan([item],evidence,sources,direct,{'goal':'Photography','requirements':[]})
    review.validate_plan(plan,[item],evidence,sources)
    joint=plan['steps'][-1];scans=[plan['steps'][n] for n in joint['scan_indices']];results={}
    for scan in scans:
        tail=[b['block_id'] for b in scan['blocks'] if 'END ' in review.text_block(b,sources)['text']]
        results[str(scan['index'])]=[{'item_id':item['item_id'],'support':[],'challenge':tail,'overflow':False,'unresolved_context':False}]
    final=review.adjudication_payload({},[item],evidence,scans,sources,results)
    wire=review.bounded_prompt(review.FINAL_PROMPT,final)
    assert 'END A: date availability is unconfirmed.' in wire and 'END B: does NOT serve this event.' in wire
    assert {b['source_id'] for b in final['selected_blocks']}=={'a','b'}
    assert final['items'][0]['entity']['name']=='Same Name Studio A'
    assert all(p['whole_reference'] and 'passage' not in p for p in final['evidence'])


def test_joint_request_waits_for_all_sections_and_preserves_later_challenges(repository):
    case,flow,_,_,state=long_draft(repository)
    joint_index=next(n for n,s in enumerate(state['review']['plan']['steps']) if s['stage']=='adjudicate')
    with pytest.raises(ValueError,match='section'):flow._review_request(case,state,joint_index)
    while state['pending']['batch']<joint_index:
        step=state['review']['plan']['steps'][state['pending']['batch']]
        if step['stage']=='scan':
            found=[b['block_id'] for b in step['blocks'] if 'Named photographer:' in review.text_block(b,{s['id']:s for s in state['sources']})['text']]
            decision=scan_decision(state,challenge=found)
        else:decision=verdict(state)
        flow._apply_review(case,state,decision)
    request=flow._review_request(case,state,joint_index)
    assert 'Named photographer: Boundary Studio' in request.prompt
    payload=json.loads(request.prompt.split('\n',1)[1])
    assert any(o['challenge'] for o in payload['observations'])
    assert all(b['text'] in next(s['text'] for s in state['sources'] if s['id']==b['source_id']) for b in payload['selected_blocks'])


def test_exact_plan_allowance_counts_scan_and_final_schemas_without_mutating_state(repository):
    case,flow,_,_,state=long_draft(repository);before=deepcopy(state)
    closing=flow._closure_allowance(state,case_id=case,include_finish=False)
    requests=[flow._review_request(case,deepcopy(state),n,capacity=True) for n in range(len(state['review']['batches']))]
    assert closing['requests']==len(requests)>((len(final_review_items(state)[0])+5)//6)
    assert closing['model_units']==sum(len(r.prompt.encode())+len(json_text(r.response_schema).encode())+2048+r.max_output_tokens for r in requests)
    assert state==before


def test_rejected_verdict_cannot_borrow_another_items_valid_reference(repository):
    case,flow,_,_,state=drafted(repository)
    source={'id':'other-company','type':'page','text':'A different company is unavailable.','url':'https://other.example/','title':'Other company'}
    state['sources'].append(source);state['findings'].append({'source_id':source['id'],'passage':source['text'],'statement':'Other company evidence.'})
    flow._begin_review(case,state);decision=verdict(state,'contradicted')
    foreign=next(i.evidence_refs[0] for i in decision.items if i.evidence_refs!=decision.items[0].evidence_refs)
    decision.items[0].evidence_refs=[foreign]
    with pytest.raises(ValueError,match='another item'):flow._apply_review(case,state,decision)


def test_oversized_final_selection_or_finite_plan_refuses_without_clipping(repository):
    case,flow,_,_,state=long_draft(repository)
    state['sources'][-1]['text']+='More retained evidence.\n'*8000
    with pytest.raises(review.ReviewCapacity):flow._begin_review(case,state)
    # A tiny finite count also refuses the whole plan, never a partial plan.
    state['limits']['max_requests']=1
    with pytest.raises(review.ReviewCapacity):flow._begin_review(case,state)


def test_private_and_mixed_source_text_is_never_sent_by_the_scan_path(repository):
    case,flow,_,_,state=long_draft(repository)
    state['unified']={'authorization':{}}
    source=state['sources'][-1];source.update(directory_record_id='private-row',source_profile_id='public-profile')
    with pytest.raises(PermissionError):flow._begin_review(case,state)


def test_failed_public_scans_supply_only_exact_native_text_to_correction(repository):
    case,flow,_,_,state=long_draft(repository)
    for source in state['sources']:source['source_profile_id']='reviewed-public-fixture'
    flow._begin_review(case,state)
    while state.get('pending'):
        step=state['review']['plan']['steps'][state['pending']['batch']]
        if step['stage']=='scan':decision=scan_decision(state,challenge=[step['blocks'][-1]['block_id']])
        else:decision=verdict(state,'contradicted')
        flow._apply_review(case,state,decision)
        if state['phase']=='repair':break
    pins=correction_blocks(state,public_state(state))
    assert pins and all(set(p)=={'source_id','passage','source_start','source_end'} for p in pins)
    assert all(p['passage']==next(s['text'] for s in state['sources'] if s['id']==p['source_id'])[p['source_start']:p['source_end']] for p in pins)
    public=public_state(state);public['sources']=[]
    with pytest.raises(PrivateContextRequired):correction_blocks(state,public)


class OfflineScanModel(OpenAICompatibleProvider):
    """A provider-shape replay, with no HTTP transport or quality claim."""
    def __init__(self):
        super().__init__(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
        self.calls=[];self.hook=None
    def complete(self,request):
        self.calls.append(request);ctx=json.loads(request.prompt.split('\n',1)[1])
        if self.hook:self.hook(request)
        if ctx.get('stage')=='source_scan':
            result={i['item_id']:{'selections':[],'overflow':False,'unresolved_context':False} for i in ctx['items']}
        else:result={i['item_id']:{'text_support':'supported','evidence_refs':i['evidence_refs'],'reason':'Authored offline control, not a real quality result.'} for i in ctx['items']}
        return ModelResponse({'items':result},'openai_compatible',self.model_id,self.model_id,1,100,50)


def native_replay(repository,monkeypatch):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    case,flow,tool,_,state=long_draft(repository);model=OfflineScanModel();flow.model=accounted_model(model,repository)
    state['runtime_model']={'provider':'openai_compatible','model_id':model.model_id,'model_version':model.model_id}
    state['model_binding']=flow._model_binding();state['price_rates']=['0','0','0']
    # This authored fixture started under replay's smaller output reservation.
    # Configure its explicit test allowance for the IFM-shape replay protocol.
    state['limits']['max_model_units']=state['limits']['max_requests']*flow.model_units_per_request
    # Authored IFM-shape control reserves all 180-second review requests.
    # Generic replay fixtures and deliberate insufficient-time tests stay unchanged.
    state['deadline']=(datetime.now(UTC)+timedelta(seconds=3600)).isoformat();state['remaining_seconds']=3600
    flow._begin_review(case,state);save_state(repository,case,state)
    return case,flow,tool,model,state


def test_offline_native_decoder_restart_and_ledger_settle_each_scan_once(repository,monkeypatch):
    case,flow,tool,model,state=native_replay(repository,monkeypatch);before=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    count=len(flow.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,)))
    first=flow.step(case)
    assert first['status']=='running',first['reason']
    from saqr.workflows.market_research import ResearchFlow
    restarted=ResearchFlow(repository,model,tool)
    result=restarted.drive(case)
    assert result['status']=='diminishing_returns' and result['state']['review_current'],result['reason']
    assert result['state']['deadline']==before['deadline'] and result['state']['limits']==before['limits']
    assert result['usage']['requests']==count+len(model.calls)
    assert any(r.prompt_version=='market-research-scan-structured-v2' for r in model.calls)
    assert any(r.prompt_version=='market-research-review-structured-v5' for r in model.calls)
    assert all(a['status']=='completed' for a in result['actions'] if a['input'].get('task')=='research_review')
    assert not repository.suppliers(case) and not flow.database.fetch_all('SELECT * FROM outbox') and not flow.database.fetch_all('SELECT * FROM index_requests')


def test_review_preflight_insufficient_allowance_sends_no_model_call(repository,monkeypatch):
    case,flow,_,model,state=native_replay(repository,monkeypatch)
    state['limits']['max_requests']=len(flow.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,)))+1
    save_state(repository,case,state);result=flow.drive(case)
    assert not model.calls and result['status']=='limit'
    assert 'complete evidence review' in result['reason'] and result['state']['review']['block_reason']==result['reason']


def test_uncertain_scan_survives_restart_and_does_not_automatically_replay(repository,monkeypatch):
    case,flow,tool,model,state=native_replay(repository,monkeypatch)
    while True:
        current=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
        if current['pending'].get('review_stage')=='scan':break
        assert flow.step(case)['status']=='running'
    def crash(request):raise SystemExit('Authored interruption after dispatch')
    model.hook=crash
    with pytest.raises(SystemExit):flow.step(case)
    count=len(model.calls);used=flow.database.fetch_one('SELECT count(*) AS n FROM research_actions WHERE case_id=?',(case,))['n']
    flow.database.execute("UPDATE market_research SET lease_until='2000-01-01' WHERE case_id=?",(case,))
    from saqr.workflows.market_research import ResearchFlow,research_view
    restarted=ResearchFlow(repository,model,tool);assert restarted.step(case)['status']=='paused'
    assert restarted.step(case) is None and len(model.calls)==count
    result=research_view(repository,case)
    assert result['usage']['requests']==used and result['actions'][-1]['status']=='interrupted'
    assert result['actions'][-1]['charged_units']>0 and not result['state']['review_current']


def test_failed_scan_retains_uncertain_usage_and_never_automatically_calls_again(repository,monkeypatch):
    case,flow,_,model,state=native_replay(repository,monkeypatch)
    while True:
        current=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
        if current['pending'].get('review_stage')=='scan':break
        assert flow.step(case)['status']=='running'
    def timeout(request):raise ModelUnavailable('Authored uncertain timeout; no HTTP')
    model.hook=timeout;result=flow.step(case);count=len(model.calls)
    assert result['status']=='failed' and result['actions'][-1]['charged_units']>0
    assert flow.step(case) is None and len(model.calls)==count
    assert not result['state']['review_current'] and result['state']['deadline']==state['deadline']


@pytest.mark.parametrize('fault',['deadline','source','model','stop'])
def test_late_or_changed_review_output_stays_in_action_history(repository,monkeypatch,fault):
    case,flow,_,model,state=native_replay(repository,monkeypatch)
    def change(request):
        row=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
        if fault=='deadline':row['deadline']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
        if fault=='source':row['sources'][-1]['text']+=' Native evidence changed during dispatch.'
        if fault=='model':model.model_id='IFM/K2-Horizon-changed'
        if fault=='stop':flow.database.execute("UPDATE cases SET status='stopped' WHERE id=?",(case,))
        if fault!='model':flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(row),case))
    model.hook=change;result=flow.step(case)
    assert not result['state']['review_current'] and result['status'] in {'needs_review','changed','stopped','failed'},result
    assert not result['state']['review']['results']
    assert result['actions'][-1]['charged_units']>0

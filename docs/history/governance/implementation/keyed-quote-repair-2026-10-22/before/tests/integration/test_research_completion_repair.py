"""Deterministic completion controls; authored verdicts never prove model quality."""
from copy import deepcopy
from datetime import datetime, UTC, timedelta
import json
import pytest
from conftest import create_case
from saqr.storage.database import json_text, read_json
from saqr.workflows.research_retrieval import select_passages, ResearchContextLimit
from saqr.workflows.research_privacy import CORRECTION_PROMPT
from saqr.workflows.research_methods import final_review_items, review_fingerprint, review_is_current
from saqr.workflows import research_review
from test_research_review import drafted, save_state, verdict
from test_market_correction_packing import repair_state
from test_long_source_review import long_draft
from saqr.workflows.market_research import saved_active_seconds, LEGACY_CONTEXT_LIMIT_REASON


def page(text, sid='public'):
    return {'id':sid,'type':'page','title':'Authored exact span','url':'https://example.com/'+sid,'text':text}


def test_exact_span_packing_keeps_all_thirteen_anchors_in_five_passages(repository):
    case=create_case(repository)
    text='x'*3000;pins=[]
    for n,gap in enumerate([0,1,2,3,4,5,6,7,80,90,100,110,120]):
        text+='·'*gap;start=len(text);quote=f'Exact anchor {n}: not available without written confirmation.'
        text+=quote;pins.append({'source_id':'public','passage':quote,'source_start':start,'source_end':len(text)})
    source=page(text);before=deepcopy(source)
    out=select_passages(repository.database,case,[source],'NO_MATCH',pinned=pins,compact_contained=True,limit=5,
        retrieval_action_id='current')
    assert len(out)==5 and source==before
    assert all(x['text'] in text for x in out)
    assert all(any(p['passage'] in x['text'] for x in out) for p in pins)
    # Eight cheapest UTF-8 gaps are merged. The larger gaps remain outside.
    assert sum(len(x['text'].encode()) for x in out)==sum(len(p['passage'].encode()) for p in pins)+2*sum([1,2,3,4,5,6,7,80])
    assert all(x['evidence_ref'].startswith('e_') for x in out)


def test_packing_never_stitches_or_crosses_source_identity(repository):
    case=create_case(repository);a=page('ABC---KEEP THIS EXCEPTION---XYZ','a');b=page('ABC different company XYZ','b')
    pins=[{'source_id':'a','passage':'ABC'},{'source_id':'a','passage':'XYZ'},{'source_id':'b','passage':'ABC'}]
    out=select_passages(repository.database,case,[a,b],'absent',pinned=pins,compact_contained=True,limit=2,retrieval_action_id='current')
    assert len(out)==2 and next(x['text'] for x in out if x['id']=='a')==a['text']
    assert 'KEEP THIS EXCEPTION' in next(x['text'] for x in out if x['id']=='a')
    with pytest.raises(ResearchContextLimit):
        select_passages(repository.database,case,[a,b],'absent',pinned=pins,compact_contained=True,limit=1,retrieval_action_id='current')


@pytest.mark.parametrize('fault',['changed','negative','boolean','outside'])
def test_native_scan_coordinates_are_not_reinterpreted_as_an_earlier_identical_quote(repository,fault):
    case=create_case(repository);source=page('same quote FIRST qualification | same quote SECOND qualification')
    start=source['text'].rindex('same quote');pin={'source_id':'public','passage':'same quote','source_start':start,'source_end':start+10}
    if fault=='changed':pin['source_start']=1
    if fault=='negative':pin['source_start']=-1
    if fault=='boolean':pin['source_start']=True
    if fault=='outside':pin['source_end']=1000
    with pytest.raises(ValueError,match='coordinates'):
        select_passages(repository.database,case,[source],'absent',pinned=[pin],compact_contained=True,retrieval_action_id='current')


def test_repeated_text_keeps_the_selected_occurrence_and_distant_challenge(repository):
    case=create_case(repository);text='x'*3000+'same quote FIRST qualification | same quote SECOND qualification';start=text.rindex('same quote')
    out=select_passages(repository.database,case,[page(text)],'absent',pinned=[
        {'source_id':'public','passage':'same quote','source_start':start,'source_end':start+10},
        {'source_id':'public','passage':'SECOND qualification'}],compact_contained=True,limit=1,retrieval_action_id='current')
    assert len(out)==1 and out[0]['text']=='same quote SECOND qualification'
    assert out[0]['locator']==f'characters {start}:{len(text)}'


def test_public_correction_context_removes_repeats_without_losing_refs_or_requirements(repository):
    case,flow,state=repair_state(repository);state['private_processing']='local-only-v2';state['repair_cycles']=0;flow._begin_review(case,state)
    for _ in state['review']['batches']:flow._apply_review(case,state,verdict(state,'unsupported'))
    before=deepcopy(state);request=flow._model_request(case,state);ctx=json.loads(request.prompt.rsplit('\n',1)[-1])
    assert request.prompt.startswith(CORRECTION_PROMPT) and len(request.prompt.encode())<=25000
    assert len(ctx['sources'])<=5 and ctx['goal']==before['goal']
    assert 'working_findings' in ctx and 'source_metadata' in ctx and 'public_review_feedback' in ctx
    assert 'focus_question' not in ctx and 'index_coverage' not in ctx and 'candidate_notes' not in ctx
    assert {i['item_id'] for i in ctx['public_review_feedback']['issues']}==set(before['review']['results'])
    refs={q['ref']:(s,q) for s in ctx['sources'] for q in s['quote_refs']}
    assert all(x['quote_ref'] in refs for x in ctx['working_findings'])
    for x in ctx['public_review_feedback']['issues']:
        if 'statement_ref' in x:assert x['statement_ref'] in refs
    metadata={x['id']:x for x in ctx['source_metadata']}
    for source in ctx['sources']:
        native=next(s for s in before['sources'] if s['id']==source['id'])
        assert source['text'] in native['text'] and metadata[source['id']]['url']==native['url']
    assert request.response_schema['properties']['action']['enum']==['finish','clarify']
    assert state['deadline']==before['deadline'] and state['limits']==before['limits']
    assert state['review']==before['review'] and not flow.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('support',['unsupported','contradicted','unclear'])
def test_uncertainty_wording_never_auto_upgrades_a_rejected_verdict(repository,support):
    case,flow,_,_,state=drafted(repository);condition=state['retrieval_assessment']['conditions'][-1]
    condition.update(status='needs_supplier',gap_owner='supplier',source_refs=[],reason='Crew availability requires confirmation.')
    native=deepcopy(condition);flow._begin_review(case,state)
    item=next(i for i in final_review_items(state)[0] if i['kind']=='retrieval_condition' and i['conditions']['status']=='needs_supplier')
    assert 'remains unconfirmed and needs supplier confirmation' in item['statement']
    assert 'does not establish supplier fit, availability or absence' in item['statement']
    for _ in state['review']['batches']:
        response=verdict(state)
        for value in response.items:
            if value.item_id==item['item_id']:value.text_support=support
        flow._apply_review(case,state,response)
    assert state['review']['results'][item['item_id']]['text_support']==support
    assert not review_is_current(state) and state['retrieval_assessment']['conditions'][-1]==native


def test_uncertainty_guidance_reaches_every_review_stage(repository):
    case,flow,_,_,state=long_draft(repository);stages=set()
    for n,step in enumerate(state['review']['plan']['steps']):
        request=flow._review_request(case,deepcopy(state),n,capacity=True);stages.add(step['stage'])
        assert research_review.COVERAGE_REVIEW_GUIDANCE in request.prompt
        assert 'No status is automatically supported' in request.prompt
        assert len(request.prompt.encode())<=25000
    assert stages=={'direct','scan','adjudicate'}


@pytest.mark.parametrize('error',['limit','permission','state'])
def test_no_dispatch_exit_spends_time_and_preserves_all_usage_and_deadline(repository,monkeypatch,error):
    case,flow,_,model,state=drafted(repository);state['remaining_seconds']=120;state['deadline']=(datetime.now(UTC)+timedelta(seconds=45)).isoformat()
    save_state(repository,case,state);before=flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,));calls=len(model.calls)
    def fail(*a,**kw):
        if error=='limit':raise ResearchContextLimit('RAW SECRET DETAILS')
        if error=='permission':raise PermissionError('RAW SECRET DETAILS')
        raise ValueError('RAW SECRET DETAILS')
    monkeypatch.setattr(flow,'_model_request',fail);result=flow.step(case)
    saved=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    assert 0<saved['remaining_seconds']<=45 and saved['deadline']==state['deadline'] and saved['limits']==state['limits']
    assert len(model.calls)==calls and flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,))==before
    assert 'RAW SECRET' not in result['reason'] and 'Refine the research goal' not in result['reason']
    assert result['status']==('failed' if error=='limit' else 'needs_review')


def test_correction_capacity_failure_is_explicit_and_an_old_lease_cannot_overwrite_buyer_control(repository):
    case,flow,_,_,state=drafted(repository);state['remaining_seconds']=120;state['deadline']=(datetime.now(UTC)+timedelta(seconds=45)).isoformat();save_state(repository,case,state)
    flow.database.execute("UPDATE market_research SET lease_token='new-buyer-lease',status='paused' WHERE case_id=?",(case,))
    before=flow.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(case,))
    flow._stop_before_dispatch(case,'old-worker-lease','failed','Late failure')
    assert flow.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(case,))==before


def test_a_buyer_pause_with_the_same_inflight_lease_is_not_overwritten(repository):
    case,flow,_,_,state=drafted(repository);save_state(repository,case,state)
    flow.database.execute("UPDATE market_research SET lease_token='inflight',status='paused',reason='Buyer paused' WHERE case_id=?",(case,))
    before=flow.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(case,))
    flow._stop_before_dispatch(case,'inflight','failed','Late capacity error')
    after=flow.database.fetch_one('SELECT * FROM market_research WHERE case_id=?',(case,))
    assert after['status']=='paused' and after['reason']=='Buyer paused' and after['state_json']==before['state_json']
    assert after['lease_token'] is None


def test_a_new_start_cannot_restore_time_spent_before_a_no_send_failure(repository,monkeypatch):
    case,flow,_,_,state=drafted(repository);state['remaining_seconds']=120;state['deadline']=(datetime.now(UTC)+timedelta(seconds=45)).isoformat();save_state(repository,case,state)
    def fail(*a,**kw):raise ResearchContextLimit('capacity')
    monkeypatch.setattr(flow,'_model_request',fail);flow.step(case)
    spent=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])['remaining_seconds']
    flow.start(case,{'goal':state['goal'],'location':state['location'],'mode':state.get('mode','suppliers'),'depth':'standard','max_requests':state['limits']['max_requests'],'minutes':15,'request_key':'new-after-no-send'})
    fresh=read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    assert fresh['remaining_seconds']==spent and 0<spent<=45


def test_reservation_guard_failure_also_settles_time_without_an_action(repository,monkeypatch):
    from saqr.workflows import research_order
    case,flow,_,_,state=drafted(repository);state['remaining_seconds']=120;state['deadline']=(datetime.now(UTC)+timedelta(seconds=45)).isoformat();save_state(repository,case,state)
    def fail_on_reservation(*args):
        if len(args)>4:raise ValueError('Changed before reservation')
    monkeypatch.setattr(research_order,'execution_guard',fail_on_reservation)
    before=flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,));flow.step(case)
    row=flow.database.fetch_one('SELECT status,state_json FROM market_research WHERE case_id=?',(case,));saved=read_json(row['state_json'])
    assert row['status']=='needs_review' and 0<saved['remaining_seconds']<=45
    assert flow.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?',(case,))==before


def test_old_uncheckpointed_capacity_balance_cannot_be_reused_or_top_upped_whole():
    state={'remaining_seconds':120,'deadline':'2026-10-22T10:24:00+00:00'};before=deepcopy(state)
    row={'status':'failed','reason':LEGACY_CONTEXT_LIMIT_REASON,'updated_at':'2026-10-22T10:23:00+00:00'}
    assert saved_active_seconds(row,state)==0 and state==before
    row['updated_at']='2026-10-22T10:25:00+00:00';assert saved_active_seconds(row,state)==0
    # An explicitly reviewed later allowance is not clipped against an older
    # deadline; new authorized minutes survive after the legacy balance settles.
    row['reason']='Allowance updated by the buyer. Earlier usage is retained; continue explicitly when paused.'
    assert saved_active_seconds(row,state)==120


def test_compact_correction_decodes_the_actual_structured_action_and_quote_contract(repository,monkeypatch):
    from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
    from saqr.model_service.service import ModelResponse, accounted_model
    class LocalWire(OpenAICompatibleProvider):
        calls=[]
        def complete(self,request):
            self.calls.append(request);ctx=json.loads(request.prompt.rsplit('\n',1)[-1]);source=ctx['sources'][0];meta={x['id']:x for x in ctx['source_metadata']}
            assert request.prompt_version=='market-research-correction-v2-exact-spans'
            assert request.response_schema['properties']['action']['anyOf'][0]['properties']['kind']['enum']==['finish','clarify']
            return ModelResponse({'action':{'kind':'finish'},'outcome':'diminishing_returns','plan':ctx['plan'],
                'rationale':'Authored protocol replay, not real quality evidence.',
                'candidates':[{'name':'Example Studio','website':meta[source['id']]['url'],'source_id':source['id'],
                    'quote_ref':source['quote_refs'][0]['ref'],'summary':'Possible supplier; no confirmed event availability.','questions':[]}],
                'finding_updates':[],'retrieval_assessment':{'retrieval_action_id':ctx['retrieval_receipt']['action_id'],
                        'conditions':[{'request_key':c['key'],'area':ctx['plan'][0],'status':'missing','source_refs':[],
                            'gap_owner':'public_source','reason':'Authored unresolved condition.'} for c in ctx['research_conditions']],
                        'next_step':'partial','reason':'Authored incomplete coverage.'}},'openai_compatible',self.model_id,self.model_id,1,100,50)
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:monkeypatch.setenv(key,'0')
    from saqr.storage.supplier_index import SupplierIndex
    from test_supplier_index import profile
    profile(SupplierIndex(repository.database),'reviewed-public-fixture',seed_urls=['https://example.com/'])
    case,flow,state=repair_state(repository);model=LocalWire(base_url='https://fixture.invalid',api_key='fixture',model_id='IFM/K2-Horizon-375B-A23B')
    flow.model=accounted_model(model,repository);state['private_processing']='local-only-v2';state['model_binding']=flow._model_binding();state['runtime_model']={'provider':'openai_compatible','model_id':model.model_id,'model_version':model.model_id}
    state['repair_cycles']=0;state['limits'].update(max_requests=24,max_model_units=24*48000,max_tool_credits=48)
    state['deadline']=(datetime.now(UTC)+timedelta(minutes=10)).isoformat();flow._begin_review(case,state)
    for _ in state['review']['batches']:flow._apply_review(case,state,verdict(state,'unsupported'))
    assert state['phase']=='repair';flow._model_request(case,deepcopy(state));save_state(repository,case,state)
    result=flow.step(case);action=flow.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model' ORDER BY rowid DESC LIMIT 1",(case,))
    assert len(model.calls)==1 and action['status']=='completed',action['result_json']
    candidate=result['state']['candidates'][0];native=next(s for s in state['sources'] if s['id']==candidate['source_id'])
    assert candidate['passage'] in native['text'] and 'quote_ref' not in candidate
    assert action['charged_units']==150 and action['usage_state']=='reported'
    assert not flow.database.fetch_all('SELECT * FROM outbox') and not flow.database.fetch_all('SELECT * FROM index_requests')

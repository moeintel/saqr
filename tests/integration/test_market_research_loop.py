from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import pytest
from conftest import create_case
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.storage.database import json_text, read_json
from saqr.workflows.market_research import ResearchFlow, research_view


from saqr.integrations.search.replay import ReplaySearchAdapter

class Tools(ReplaySearchAdapter):
    provider = 'replay'
    def __init__(self): self.calls = []
    def execute(self, kind, **kwargs):
        self.calls.append((kind, kwargs))
        return {'sources':[{'url':'https://example.com/services', 'title':'Example services', 'text':'Example Studio provides photography in Abu Dhabi.', 'type':'page' if kind == 'read' else 'search_excerpt'}], 'links':[], 'credits':1}


def fixture_assessment(body, context):
    """Explicit synthetic verdicts for order/control tests, never sourcing-quality labels."""
    receipt=context.get('retrieval_receipt')
    if not receipt or body['action']=='search':return body
    source=next((s for s in reversed(context['sources']) if s['type'] in {'page','saved_record','recorded_reply'}),None)
    supported=body['action']=='finish' and body.get('outcome') in {'ready_for_qualification','answer_ready'} and source
    owner='none' if supported else 'buyer' if body['action']=='clarify' else 'public_source'
    body['retrieval_assessment']={'retrieval_action_id':receipt['action_id'],
        'conditions':[{'request_key':c['key'],'area':body['plan'][i%len(body['plan'])],
            'status':'supported' if supported else 'missing','source_refs':[source['id']] if supported else [],
            'reason':'Synthetic workflow-test assessment; not independently labelled supplier truth.','gap_owner':owner}
            for i,c in enumerate(context['research_conditions'])],
        'next_step':'review_findings' if supported else 'inspect_current' if body['action'] in {'read','map'} else 'clarify_buyer' if body['action']=='clarify' else 'partial',
        'reason':'Explicit offline control-test next step.'}
    return body


class Planner(ReplayModelService):
    def __init__(self): self.calls = []
    def complete(self, request):
        import json
        self.calls.append(request)
        state=json.loads(request.prompt.split('\n',1)[1])
        if request.task == 'research_review':
            return ModelResponse({'items':[{'item_id':item['item_id'],'text_support':'supported','evidence_refs':item['evidence_refs'],'reason':'Fixture support verdict for workflow testing only.'} for item in state['items']]},'development_replay','fixture','1',1,100,50)
        base={'plan':['Supplier capabilities'], 'rationale':'Inspect the scope behind relevant suppliers.'}
        if not state['sources']: body={**base,'action':'search','query':'photography Abu Dhabi'}
        elif state['sources'][-1]['type'] != 'page': body={**base,'action':'read','url':state['sources'][-1]['url']}
        else:
            source=state['sources'][-1]
            body={**base,'action':'finish','outcome':'ready_for_qualification','coverage':[{'area':'Supplier capabilities','status':'investigated','requirement_keys':['lead_time_days'],'source_ids':[source['id']]}], 'candidates':[{'name':'Example Studio','website':source['url'],'source_id':source['id'],'passage':'Example Studio provides photography in Abu Dhabi.','summary':'Photography services stated; capacity and availability need checking.','fit':'potential'}], 'findings':[{'statement':'Photography services are stated in Abu Dhabi.','source_id':source['id'],'passage':source['text']}], 'open_points':[{'question':'Confirm date and capacity.','owner':'supplier','next_action':'Ask the supplier after the buyer supplies a date.'}], 'gaps':['Confirm date and capacity with the supplier.']}
        return ModelResponse(fixture_assessment(body,state),'development_replay','fixture','1',1,100,50)


def start(repository, **changes):
    case_id=create_case(repository)
    tool, model=Tools(), Planner()
    flow=ResearchFlow(repository, model, tool)
    payload={'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi','depth':'standard','request_key':'request-1','max_requests':12,'minutes':5,'max_cost_aed':None,**changes}
    flow.start(case_id,payload)
    return case_id,flow,tool,model,payload


def test_investigation_adapts_reads_sources_and_has_supported_finish(repository):
    case,flow,tool,model,payload=start(repository)
    result=flow.drive(case)
    assert result['status']=='ready_for_qualification'
    assert result['state']['scope']=='offline_replay'
    assert [call[0] for call in tool.calls]==['search','read']
    assert len(model.calls)==4
    assert result['state']['candidates'][0]['evidence_state']=='supplier_stated'
    assert result['usage']['requests']==6
    assert result['usage']['model_units']==600
    assert result['usage']['cost_aed'] is None
    assert repository.suppliers(case)==[] # discovery does not silently qualify or add a supplier


def test_request_limit_is_case_lifetime_and_restart_does_not_reset(repository):
    case,flow,tool,model,payload=start(repository,max_requests=4)
    assert flow.drive(case)['status']=='limit'
    assert research_view(repository,case)['usage']['requests']==2 # local search and planning leave room for closure
    flow.start(case,{**payload,'request_key':'request-2'})
    assert flow.drive(case)['status']=='limit'
    assert len(model.calls)==1
    with pytest.raises(ValueError,match='explicitly increase'): flow.start(case,{**payload,'request_key':'request-3','max_requests':12})
    flow.control(case,{'action':'increase','reason':'Investigate the remaining page evidence','max_requests':8,'additional_minutes':1})
    flow.control(case,{'action':'resume'})
    assert flow.drive(case)['usage']['requests'] <= 8


def test_pause_before_execution_prevents_calls_and_resume_retains_usage(repository):
    case,flow,tool,model,_=start(repository)
    flow.step(case)
    before=research_view(repository,case)['usage']
    before_tools=list(tool.calls)
    flow.control(case,{'action':'pause'})
    flow.step(case)
    assert tool.calls==before_tools
    assert research_view(repository,case)['usage']==before
    flow.control(case,{'action':'resume'})
    flow.step(case)
    assert len(tool.calls)==1


def test_changed_brief_and_stopped_case_prevent_remote_execution(repository):
    case,flow,tool,model,_=start(repository)
    repository.database.execute('UPDATE cases SET active_requirement_version=2 WHERE id=?',(case,))
    flow.step(case)
    assert not model.calls
    assert research_view(repository,case)['status']=='changed'
    repository.stop_case(case,'Buyer stopped')
    assert flow.step(case) is None
    assert research_view(repository,case)['status']=='stopped'


def test_lost_response_keeps_reservation_and_is_not_retried(repository):
    case,flow,tool,model,_=start(repository)
    state=research_view(repository,case)['state']
    repository.database.execute("UPDATE market_research SET status='running',lease_until=?,lease_token='lost' WHERE case_id=?",((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),case))
    repository.database.execute("INSERT INTO research_actions(id,case_id,request_key,kind,status,input_json,reserved_units,charged_units,started_at) VALUES ('lost',?,'request-1','model','running','{}',1000,1000,?)",(case,datetime.now(UTC).isoformat()))
    flow.step(case)
    view=research_view(repository,case)
    assert view['status']=='paused'
    assert view['usage']['model_units']==1000
    assert view['usage']['estimated'] is True
    assert model.calls==[]


def test_concurrent_workers_do_not_duplicate_paid_calls(repository):
    case,flow,tool,model,_=start(repository)
    with ThreadPoolExecutor(max_workers=2) as pool: list(pool.map(lambda _:flow.step(case),range(2)))
    view=research_view(repository,case)
    assert len(model.calls)<=1
    assert view['usage']['requests'] in {1,2} # second worker may execute the next checkpoint
    assert len(tool.calls)<=1


def test_finish_without_read_pages_is_rejected_and_usage_is_retained(repository):
    case,flow,tool,model,_=start(repository)
    flow.model=ReplayModelService({'research_plan':{'action':'finish','rationale':'Enough companies found','plan':['Supplier capabilities'],'outcome':'ready_for_qualification'}})
    result=flow.drive(case)
    assert result['status']=='failed'
    assert result['usage']['requests']==2
    assert result['usage']['model_units']>0
    assert result['usage']['estimated'] is True


def test_money_limits_require_prices_and_reserve_before_call(repository,monkeypatch):
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']: monkeypatch.delenv(key,raising=False)
    with pytest.raises(ValueError,match='configured AED prices'): start(repository,max_cost_aed='1')
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']: monkeypatch.setenv(key,'100')
    case,flow,tool,model,_=start(repository,max_cost_aed='0.01')
    assert flow.drive(case)['status']=='limit'
    assert model.calls==[] and tool.calls==[]


def test_candidate_citation_must_be_exact_and_saved_with_identity_only(repository):
    case,flow,tool,model,_=start(repository)
    result=flow.drive(case)
    candidate=result['state']['candidates'][0]
    with pytest.raises(ValueError,match='exact source'): flow.save_candidate(case,**{key:candidate[key] for key in ['source_id','name','website']},passage='Invented passage')
    saved=flow.save_candidate(case,**{key:candidate[key] for key in ['source_id','name','website','passage']})
    evidence=repository.evidence(case)[0]
    assert evidence['supplier_id']==saved['id']
    assert evidence['scope']=='candidate_only' and evidence['evidence_status']=='unresolved'
    assert repository.suppliers(case)[0]['qualification_status']=='unknown'


def test_pause_during_request_keeps_result_without_starting_next_call(repository):
    case,flow,tool,model,_=start(repository)
    original = model.complete
    def pause_in_flight(request):
        flow.control(case, {'action':'pause'})
        return original(request)
    model.complete = pause_in_flight
    result=flow.drive(case)
    assert result['status']=='paused'
    assert len(model.calls)==1 and [k for k,_ in tool.calls]==['search']
    assert result['usage']['requests']==2


def test_invalid_candidate_records_existing_acc_intervention(repository):
    case,flow,tool,model,_=start(repository)
    flow.model=ReplayModelService({'research_plan':{'action':'finish','rationale':'Claim unsupported capability','plan':['Capability'],'outcome':'ready_for_qualification'}})
    flow.drive(case)
    interventions=repository.get_case_view(case)['interventions']
    assert interventions[0]['response']=='revise_action'
    assert interventions[0]['assessment']['flags'][0]['type']=='unsupported_action'


def test_api_unconfigured_research_is_saved_without_model_calls(client):
    case=client.post('/api/demo').json()
    base=f"/api/cases/{case['id']}"
    response=client.post(base+'/agents/research/start',json={'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi','request_key':'ui-start','max_requests':12,'minutes':5})
    assert response.status_code==200
    saved=client.get(base).json()['research']
    assert saved['status']=='internal_only' and saved['usage']['requests']==1
    assert saved['state']['scope']=='internal_only'
    assert saved['actions'][0]['kind']=='search'
    assert saved['actions'][0]['result']['retrieval']['pools']['public_index']['status']=='disabled'
    assert client.post(base+'/agents/research/control',json={'action':'resume'}).status_code==200
    assert client.post(base+'/agents/research/start',json={'goal':'Find photography suppliers','location':'Unconfirmed','request_key':'bad-area'}).status_code==409
    assert client.post(base+'/agents/research/start',json={'goal':'Find photography suppliers','location':'Buyer location requires confirmation','request_key':'missing-area'}).status_code==409


def test_coordinated_flow_does_not_skip_research_when_candidates_exist(client):
    case=client.post('/api/demo').json()
    flow=client.app.state.flow
    flow.search=Tools(); flow.model=Planner()
    result=client.post(f"/api/cases/{case['id']}/continue")
    assert result.status_code==202
    saved=client.get(f"/api/cases/{case['id']}").json()
    # Native drive includes the index-first checkpoint and the bounded planner.
    assert saved['research']['usage']['requests']==2
    assert saved['run']['stage']=='research'


def test_fresh_plan_preserves_explicit_large_allowance_and_waits_for_inflight(repository):
    from saqr.contracts.research import ResearchStart
    case,flow,tool,model,payload=start(repository)
    flow.control(case,{'action':'pause'})
    flow.control(case,{'action':'increase','reason':'Buyer approved additional investigation','max_requests':64,'additional_minutes':2})
    parsed=ResearchStart.model_validate({**payload,'max_requests':64,'request_key':'new-large-plan'})
    assert flow.start(case,parsed.model_dump())['state']['limits']['max_requests']==64
    flow.control(case,{'action':'pause'})
    repository.database.execute('UPDATE market_research SET lease_until=? WHERE case_id=?',((datetime.now(UTC)+timedelta(seconds=60)).isoformat(),case))
    with pytest.raises(ValueError,match='in-flight'):
        flow.start(case,{**payload,'request_key':'too-soon'})


def test_excess_reported_usage_pauses_and_retains_actual_charge(repository):
    case,flow,tool,model,payload=start(repository)
    class Excess(Planner):
        def complete(self,request):
            reply=super().complete(request)
            return ModelResponse(reply.content,'development_replay','fixture','1',1,1000000,50)
    flow.step(case) # required local checkpoint has no model usage
    flow.model=Excess()
    result=flow.step(case)
    assert result['status']=='failed'
    assert result['usage']['model_units']==1000050
    assert 'exceeded' in result['reason']
    assert [k for k,_ in tool.calls]==['search']


def test_stopped_investigation_blocks_manual_search_and_handoff_until_fresh_plan(repository):
    case,flow,tool,model,payload=start(repository)
    completed=flow.drive(case)
    candidate=completed["state"]["candidates"][0]
    flow.control(case,{"action":"stop"})
    calls=len(tool.calls)
    with pytest.raises(ValueError,match="fresh investigation"):
        flow.manual_search(case,"photography Abu Dhabi")
    with pytest.raises(ValueError,match="current brief"):
        flow.save_candidate(case,**{key:candidate[key] for key in ["source_id","name","website","passage"]})
    assert len(tool.calls)==calls
    restarted=flow.start(case,{**payload,"request_key":"fresh-after-stop"})
    assert restarted["usage"]["requests"]==completed["usage"]["requests"]
    assert restarted["status"]=="queued"


def test_waiting_after_completed_research_does_not_spend_remaining_time(repository):
    case,flow,_,_,payload=start(repository)
    done=flow.drive(case);remaining=done['state']['remaining_seconds']
    state=done['state'];state['deadline']=(datetime.now(UTC)-timedelta(days=1)).isoformat()
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    fresh=flow.start(case,{**payload,'request_key':'after-waiting'})
    assert fresh['state']['remaining_seconds'] > remaining-1
    assert fresh['usage']['requests']==done['usage']['requests']


def test_ready_requires_mandatory_coverage_and_no_public_material_gap(repository):
    from saqr.contracts.research import ResearchDecision
    from copy import deepcopy
    case,flow,_,_,_=start(repository)
    done=flow.drive(case);state=done['state'];source=state['sources'][-1]
    decision={'action':'finish','outcome':'ready_for_qualification','rationale':'Review the evidence-backed scope.','plan':state['plan'],
              'coverage':state['coverage'],'findings':state['findings'],
              'open_point_updates':[{'question':'Is the advertised authorization current?','owner':'public_source','next_action':'Inspect the issuing authority.','material':True}]}
    with pytest.raises(ValueError,match='public-source gaps'):
        flow._apply_decision(case,deepcopy(state),ResearchDecision.model_validate(decision))
    decision['open_point_updates']=[];decision['coverage']=[{**state['coverage'][0],'requirement_keys':[]}]
    with pytest.raises(ValueError,match='cannot discard mapped mandatory'):
        flow._apply_decision(case,deepcopy(state),ResearchDecision.model_validate(decision))


def install_read_assessment(flow,case,url):
    """Prepare an explicit offline model verdict for tests of reader/source invariants."""
    from saqr.contracts.research import ResearchDecision
    state=research_view(flow.repository,case)['state']
    state['plan']=state.get('plan') or ['Supplier capabilities']
    body={'action':'read','url':url,'plan':state['plan'],'rationale':'Inspect a recorded public evidence gap.'}
    context={'retrieval_receipt':{'action_id':state['order']['retrieval_action_id']},'research_conditions':state['research_conditions'],'sources':state['sources']}
    decision=ResearchDecision.model_validate(fixture_assessment(body,context))
    flow._apply_decision(case,state,decision);state['pending']=decision.model_dump()
    flow.database.execute("UPDATE market_research SET status='queued',state_json=? WHERE case_id=?",(json_text(state),case))
    return state

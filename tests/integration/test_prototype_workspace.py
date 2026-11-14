"""The opt-in builder uses native contracts and only constructed inputs."""
from saqr.prototype_workspace import workspace, seed, validate
from saqr.contracts.roles import OWNERS


def test_constructed_workspace_has_five_independent_entries_and_offline_validation(tmp_path,monkeypatch):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    app=workspace(tmp_path); manifest=seed(app); repo=app.state.repository
    assert set(manifest['cases'])=={'brief','research','qualification','comparison','outreach'}
    for capability,case in manifest['cases'].items():
        view=repo.get_case_view(case)
        assert view['data_label']=='development_fixture'
        entry=repo.agent_entries(case)[capability]['first']
        assert entry['agent']==OWNERS[capability]
        assert entry['capability']==capability
    app.state.prototype.arm_once()
    results=validate(app,manifest,tmp_path/'offline.json')
    assert len(results)==10
    assert {r['step'] for r in results if r['status']=='completed'}=={'Native qualification','Native commercial comparison'}
    research=next(r for r in results if r['step'].startswith('Autonomous research'))
    assert research.get('reason')!="'depth'"
    saved = repo.get_case_view(manifest['cases']['research'])['research']['state']
    assert saved['source_mode'] == 'saved'
    assert saved['unified']['authorization']['automatic_public'] is False
    assert any('Cedar Automation Lab supplies fictional R6 Scholar' in source['text'] for source in saved['sources'])
    assert app.state.prototype.snapshot()['requests']==0
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n']==0


def test_native_lead_executes_eligible_work_and_returns_unresolved_conditions(tmp_path, monkeypatch):
    import json
    from saqr.model_service.service import ReplayModelService, ModelResponse
    from saqr.workflows.lead_decision import HOLD_REASON
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','2')
    app=workspace(tmp_path); manifest=seed(app); repo=app.state.repository

    class AuthoredWorkflow(ReplayModelService):
        """Offline action choices exercise execution, not model quality."""
        def complete(self, request):
            if request.task == 'lead_decision':
                packet = json.loads(request.prompt.rsplit('\n', 1)[1])
                options = packet['options']
                qualified = {q['supplier_ref'] for q in packet['native_outcomes']['qualifications'] if q['current'] and q['status']=='qualified'}
                option = next((o for o in options if o['description'].startswith('Check current supplier')),
                              next((o for o in options if o.get('supplier_ref') in qualified), None))
                body = {'kind':'execute' if option else 'hold',
                    'basis':request.response_schema['properties']['basis']['const'],
                    'option_id':option['option_id'] if option else None,
                    'claims':[], 'buyer_question':None, 'reason':HOLD_REASON}
            elif request.task == 'agent_conversation':
                body = {'reply':'Review the saved synthetic inputs.', 'source_ids':[]}
            elif request.task == 'rfq':
                body = {'text':'Please confirm the required quantity and delivery terms.', 'source_ids':[]}
            else:
                body = {}  # Deliberately invalid Research answer; it must remain failed.
            return ModelResponse(body, 'development_replay', 'fixture', '1', 1, 100, 50)

    from saqr.prototype import PrototypeModelService
    app.state.flow.model = PrototypeModelService(repo, AuthoredWorkflow({}), app.state.prototype)
    app.state.prototype.arm_once()
    results = validate(app,manifest,tmp_path/'offline-execution.json')
    lead = next(r for r in results if r['step']=='Lead autonomous native coordination')
    assert 'result' in lead, lead
    assert lead['status'] == 'needs_buyer'
    assert lead['result'][-1]['status'] == 'needs_buyer'
    assert lead['result'][-1]['reason'] in {HOLD_REASON, 'A material fact is missing. Review the saved buyer or supplier question before continuing.'}
    case = manifest['cases']['brief']; view = repo.get_case_view(case)
    assert all(s['qualification_checked_at'] for s in view['suppliers'])
    assert view['latest_decision_package']['status'] == 'decision_ready'
    drafts = repo.database.fetch_all("SELECT * FROM generation_drafts WHERE case_id=? AND surface='rfq'", (case,))
    assert 1 <= len(drafts) <= 2 and len(view['suppliers']) == 3
    qualified = {s['id'] for s in view['suppliers'] if s['qualification_status']=='qualified'}
    assert all(d['supplier_id'] in qualified for d in drafts)
    assert all(d['status']=='proposed' for d in drafts)
    actions = repo.database.fetch_all("SELECT action_type,status FROM actions WHERE case_id=? AND action_type IN ('qualify_supplier','compare_offers','draft_outreach')",(case,))
    assert len(actions) == 2 + len(drafts) and all(a['status']=='completed' for a in actions)
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n'] == 0
    assert app.state.prototype.snapshot()['requests'] > 0  # Counted authored replay; no provider network.
    assert app.state.prototype.snapshot()['unsettled_requests'] == 0
    exchange = next(r for r in results if r['step']=='Simulated supplier reply')
    assert exchange['status'] == 'needs_buyer'
    inbound = repo.database.fetch_all("SELECT * FROM messages WHERE direction='inbound'")
    assert len(inbound) == 1 and inbound[0]['status'] == 'needs_review'
    assert 'Constructed reply' in inbound[0]['body']


def test_native_comparison_progress_and_reply_review_keep_buyer_authority(tmp_path):
    from saqr.controls.operations import acting_as
    from saqr.workflows.goal_runner import GoalRunner
    app=workspace(tmp_path); manifest=seed(app); repo=app.state.repository
    case=manifest['cases']['brief']; actor=manifest['actor']; flow=app.state.flow
    with acting_as(actor):
        result=flow.compare_case(case)
        assert result['status']=='decision_ready'
        GoalRunner(flow).advance(case)  # Settle the queued check after native confirmation.
        assert GoalRunner(flow).project(case,actor)['progress']['status']=='ready'
        # Only Supplier B was fully supported in the authored fixture.
        supplier=next(s for s in repo.suppliers(case) if s['name']=='Fixture Supplier B')
        event={'event_id':'changed-terms','event_type':'supplier_reply', 'payload':{
            'supplier_id':supplier['id'], 'subject':'Simulated changed delivery',
            'body':'Constructed supplier reply: delivery now takes 14 days.'}}
        flow.process_event(case,**event)
        assert flow.process_event(case,**event)['status']=='duplicate_ignored'
        view=repo.get_case_view(case)
        assert view['latest_decision_package']['is_stale']
        reply=next(m for m in view['messages'] if m['direction']=='inbound')
        assert reply['status']=='needs_review'
        assert flow.compare_case(case)['status']!='decision_ready'
        # Explicit authored buyer review records the exact reply as quote source.
        from saqr.contracts.schemas import QuotationInput
        quote=QuotationInput(supplier_id=supplier['id'],currency='AED',lead_time_days=14).model_dump()
        repo.review_inbound_message(case,reply['id'],'Reviewed the synthetic delivery change.',quote)
        source=next(q for q in repo.latest_quotations(case) if q['supplier_id']==supplier['id'])['source_evidence_id']
        assert next(e for e in repo.evidence(case) if e['id']==source)['passage']==reply['body']
        flow.qualify_case(case)
        assert flow.compare_case(case)['status']!='decision_ready' # 14 exceeds the confirmed 10-day ceiling.
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n']==0
    assert repo.require_case(case)['mandate']['purchase_authority'] is False


def test_saved_source_research_keeps_partial_evidence_without_refreshing_approval(tmp_path, monkeypatch):
    import json
    from saqr.contracts.research import ResearchStart
    from saqr.controls.operations import acting_as
    from saqr.model_service.service import ModelResponse, ReplayModelService
    from saqr.prototype import PrototypeModelService
    from test_market_research_loop import fixture_assessment
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','2')
    app=workspace(tmp_path); manifest=seed(app); repo=app.state.repository
    case=manifest['cases']['research']; calls=[]
    from saqr.integrations.search.replay import DisabledSearchAdapter
    app.state.flow.search = DisabledSearchAdapter()

    class SavedSourcePlanner(ReplayModelService):
        def complete(self, request):
            calls.append(request.task)
            context=json.loads(request.prompt.split('\n',1)[1])
            assert request.task=='research_plan'
            source=next(s for s in context['sources'] if s['type']=='saved_record')
            body=fixture_assessment({'action':'finish','outcome':'diminishing_returns',
                'rationale':'The constructed passage leaves date and availability unresolved.',
                'plan':['Saved supplier capability'],
                'coverage':[{'area':'Saved supplier capability','status':'needs_supplier',
                    'source_ids':[source['id']], 'requirement_keys':[]}],
                'findings':[{'statement':'The constructed passage states photography services in Abu Dhabi.',
                    'source_id':source['id'], 'passage':source['text']}],
                'gaps':['Confirm date and availability before supplier qualification.']},context)
            return ModelResponse(body,'development_replay','fixture','1',1,100,50)

    app.state.flow.model=PrototypeModelService(repo,SavedSourcePlanner({}),app.state.prototype)
    app.state.prototype.arm_once()
    approval=repo.database.fetch_one('SELECT * FROM prototype_inputs WHERE case_id=?',(case,))
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        app.state.flow.research.start(case,ResearchStart(goal=repo.require_case(case)['description'],
            location='Abu Dhabi',source_mode='case',automatic_public=False,request_key='saved-research',
            max_requests=12,minutes=10,max_cost_aed='3').model_dump(mode='json'),manifest['actor'])
        result=app.state.flow.research.drive(case)
    assert result['status']=='diminishing_returns', result
    assert result['state']['order']['stage']=='partial'
    assert calls==['research_plan']
    assert result['state']['findings'] and result['state']['gaps']
    assert repo.database.fetch_one('SELECT * FROM prototype_inputs WHERE case_id=?',(case,))==approval
    assert app.state.prototype.snapshot()['requests']==len(calls)
    assert app.state.prototype.snapshot()['unsettled_requests']==0
    assert repo.suppliers(case)==[]

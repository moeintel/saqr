"""Incomplete document review holds handoff without blocking independent leads."""
import pytest
from test_market_research_loop import start
from saqr.workflows.market_research import research_view


def test_incomplete_document_review_keeps_research_partial_but_can_save_a_lead(repository,monkeypatch):
    case,flow,*_=start(repository)
    done=flow.drive(case);assert done['status']=='ready_for_qualification'
    candidate=done['state']['candidates'][0]
    monkeypatch.setattr('saqr.storage.document_coverage.status',lambda con,ident:{'required':True,'complete':False,'basis':'x','review_id':None,'protocol':2})
    viewed=research_view(repository,case)
    assert viewed['status']=='needs_review' and viewed['document_coverage_incomplete']
    values={key:candidate[key] for key in ('source_id','name','website','passage')}
    with pytest.raises(ValueError,match='Review selected document text'):
        flow.save_candidate(case,**values,handoff_to='qualification')
    saved=flow.save_candidate(case,**values)
    assert repository.require_supplier(case,saved['id'])['qualification_status']=='unknown'


def test_document_case_research_does_not_cross_source_data_class(client):
    from saqr.controls.operations import acting_as
    from saqr.workflows.market_research import ResearchFlow
    from test_document_coverage import prepared_case, payload
    from test_market_research_loop import Planner, Tools

    actor,case,_,_=prepared_case(client);repo=client.app.state.repository
    review_path=f'/api/cases/{case}/working-brief/document-coverage'
    reviewed=client.post(review_path,json=payload(client.get(review_path).json()))
    assert reviewed.status_code==200,reviewed.text
    flow=ResearchFlow(repo,Planner(),Tools())
    with acting_as(actor):
        flow.start(case,{'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi',
            'depth':'standard','request_key':'document-case-research','max_requests':12,'minutes':5,'max_cost_aed':None},actor)
        result=flow.drive(case)
        assert result['status']=='limit'
        assert any('data class does not match' in str(action.get('result')) for action in result['actions'])
    assert not repo.suppliers(case)
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))


def test_constructed_document_case_reaches_independent_research_and_qualification(client):
    from saqr.controls.operations import acting_as
    from saqr.model_service.service import ReplayModelService, accounted_model
    from saqr.prototype import PrototypeAllowance
    from saqr.prototype_simulation import install_simulation
    from saqr.workflows.market_research import ResearchFlow
    from test_document_coverage import prepared_case, payload
    from test_market_research_loop import Planner, Tools

    class DocumentPlanner(Planner):
        def complete(self, request):
            response=super().complete(request)
            if response.content.get('coverage'):
                response.content['coverage'][0]['requirement_keys']=['quantity']
            return response

    actor,case,_,_=prepared_case(client,constructed=True);repo=client.app.state.repository
    view=client.get(f'/api/cases/{case}').json()
    authority=client.put(f'/api/cases/{case}/authority',json={
        'mandate':{**view['mandate'],'allowed_actions':['compare_offers','draft_rfq']},
        'completion':{'minimum_qualified_suppliers':1,'minimum_comparable_quotes':1},
        'expected_version':view['active_authority_version'],'reason':'Synthetic comparison and draft only'})
    assert authority.status_code==200,authority.text
    path=f'/api/cases/{case}/working-brief/document-coverage'
    reviewed=client.post(path,json=payload(client.get(path).json()))
    assert reviewed.status_code==200,reviewed.text
    flow=ResearchFlow(repo,DocumentPlanner(),Tools())
    with acting_as(actor):
        flow.start(case,{'goal':'Find photography suppliers for a corporate event','location':'Abu Dhabi',
            'depth':'standard','request_key':'document-case-research','max_requests':12,'minutes':5,'max_cost_aed':None},actor)
        result=flow.drive(case)
        assert result['status']=='ready_for_qualification', (result['status'], result.get('reason'))
        candidate=result['state']['candidates'][0]
        supplier=flow.save_candidate(case,**{key:candidate[key] for key in ('source_id','name','website','passage')})['id']
    checked=client.post(f'/api/cases/{case}/qualify',json={})
    assert checked.status_code==200,checked.text
    assert checked.json()['assessments'][0]['supplier_id']==supplier
    assert not any(g['key']=='document:coverage' for g in checked.json()['assessments'][0]['gates'])
    client.app.state.flow.model=accounted_model(ReplayModelService({'rfq':{
        'text':'Please confirm your capacity and quotation for two units.','source_ids':[]}}),repo)
    with acting_as(actor):
        draft=client.app.state.flow.generate_draft(case,{'surface':'rfq','supplier_id':supplier,'request_key':'same-case-draft'})
    assert draft['status']=='proposed',draft
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    client.app.state.prototype.approve_synthetic_inputs(case)
    reply=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':draft['id']})
    assert reply.status_code==200,reply.text
    message=repo.database.fetch_one('SELECT id FROM messages WHERE case_id=? AND status=?',(case,'needs_review'))
    assert message
    reviewed_reply=client.post(f'/api/cases/{case}/messages/{message["id"]}/review',json={
        'note':'Reviewed the synthetic reply',
        'quotation':{'supplier_id':supplier,'currency':'AED','unit_price':'100','quantity':2,'lead_time_days':5}})
    assert reviewed_reply.status_code==200,reviewed_reply.text
    compared=client.post(f'/api/cases/{case}/compare',json={})
    assert compared.status_code==200,compared.text
    assert compared.json()['status']=='incomplete'
    assert not any(g['key']=='document:coverage' for g in compared.json()['comparison'][0]['gates'])
    assert not repo.require_case(case)['mandate']['purchase_authority']
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))

    # The buyer may separately ask the Lead to coordinate this same case.
    from datetime import UTC, datetime, timedelta
    from saqr.storage.working_brief import WorkingBrief
    from saqr.workflows.coordination import delegate
    from saqr.workflows.goal_runner import GoalRunner
    from test_lead_decisions import StrategyReplay
    state=WorkingBrief(repo).projection(case);view=repo.get_case_view(case)
    lead_model=StrategyReplay();client.app.state.flow.model=lead_model
    with acting_as(actor):
        delegated=delegate(repo,case,{'request_key':'same-case-lead-delegation',
            'expected_draft_version':state['draft_version'],'expected_input_version':state['input_version'],
            'expected_control_version':state['control_version'],
            'expected_native_requirement_version':view['active_requirement_version'],
            'expected_authority_version':view['active_authority_version'],
            'scope':'Review the current synthetic case and advise the buyer on missing supplier evidence.',
            'actions':['qualify_supplier','compare_offers'],
            'deadline':(datetime.now(UTC)+timedelta(minutes=3)).isoformat(),
            'max_decisions':2,'max_work_items':2},actor)
        assert delegated['run_id']
        lead_result=GoalRunner(client.app.state.flow).advance(case)
    assert lead_result['status']=='needs_buyer' and 'Review the evidence' in lead_result['reason'],lead_result
    assert [request.task for request in lead_model.requests]==['lead_decision','lead_review']
    assert not repo.require_case(case)['mandate']['purchase_authority']
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))

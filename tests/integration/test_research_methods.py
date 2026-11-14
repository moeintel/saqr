"""Research methods: permitted history, exact claims and sourced question handoffs."""
import json
from datetime import UTC,datetime,timedelta
import pytest
from conftest import create_case
from saqr.contracts.research import ResearchDecision
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.model_service.service import UnavailableModelService
from saqr.storage.database import json_text, read_json
from saqr.workflows.market_research import ResearchFlow, research_view
from saqr.workflows.research_methods import prepare_records, record_answer, refresh_answers
from test_market_research_loop import start,fixture_assessment
from saqr.contracts.research import RetrievalAssessment


def evidence(repo, case, supplier, **changes):
    return repo.add_evidence(case, {'supplier_id':supplier, 'claim_key':'capacity', 'claim_type':'supplier_claim',
        'value':'Current capacity', 'evidence_status':'supplier_stated', 'source_label':'Recorded supplier reply',
        'passage':'We can deliver the requested quantity on the requested date.', 'observed_at':datetime.now(UTC).isoformat(), **changes})


def review_saved_state(repo, case, flow, state):
    state['runtime_model'] = {'provider':'development_replay', 'model_id':'fixture', 'model_version':'1'}
    state['model_binding'] = flow._model_binding()
    state['completion_proposal'] = {'outcome':'ready_for_qualification', 'rationale':'Fixture final draft.'}
    refresh_answers(repo, case, state)
    flow._begin_review(case, state)
    repo.database.execute("UPDATE market_research SET status='queued',state_json=? WHERE case_id=?", (json_text(state),case))
    result = flow.drive(case)
    assert result['status'] == 'ready_for_qualification', result
    return result['state']


def candidate_with_questions(repo):
    case, flow, _, model, _ = start(repo)
    result = flow.drive(case)
    state = result['state']
    candidate = state['candidates'][0]
    candidate['questions'] = [{'question':'Can you cover our requested delivery date?',
        'reason':'Current availability is supplier-only information.', 'requirement_key':'lead_time_days'}]
    review_saved_state(repo, case, flow, state)
    saved = flow.save_candidate(case, **{key:candidate[key] for key in ('source_id','name','website','passage')})
    question = research_view(repo,case)['state']['supplier_questions'][0]
    return case, flow, model, candidate, saved['id'], question['id']


def test_history_requires_source_case_access_reuse_permission_and_relevant_scope(repository):
    target = create_case(repository)
    history = create_case(repository)
    supplier = repository.add_supplier(history, name='Earlier supplier', website='https://example.com')
    reusable = evidence(repository,history,supplier,confidentiality='reusable',valid_until='2000-01-01')
    evidence(repository,history,supplier,confidentiality='case')
    assert prepare_records(repository.scoped({target}),target)[0] == []
    sources, suppliers = prepare_records(repository.scoped({target,history}),target)
    assert [source['id'] for source in sources] == [reusable]
    assert sources[0]['expired'] is True
    assert sources[0]['request_conditions_match'] is False
    assert suppliers[0]['requires_recheck'] is True
    repository.database.execute("UPDATE cases SET category='different' WHERE id=?",(history,))
    assert prepare_records(repository,target)[0] == []


def test_saved_records_local_checkpoint_keeps_original_date_with_public_and_model_disabled(repository):
    case = create_case(repository)
    supplier = repository.add_supplier(case,name='Known supplier',website=None)
    source_id = evidence(repository,case,supplier,observed_at='2024-01-02T00:00:00+00:00')
    flow = ResearchFlow(repository,UnavailableModelService(),DisabledSearchAdapter())
    result = flow.start(case,{'goal':'Review saved suppliers for this request','location':'Abu Dhabi',
        'depth':'standard','request_key':'records','max_requests':12,'minutes':5})
    result=flow.step(case)
    assert result['status']=='internal_only'
    assert result['state']['sources'][0]['id']==source_id
    assert result['state']['sources'][0]['retrieved_at']=='2024-01-02T00:00:00+00:00'
    assert result['usage']['requests']==1 and result['actions'][0]['kind']=='search'
    assert result['actions'][0]['result']['retrieval']['pools']['public_index']['status']=='disabled'


def test_claims_bind_exact_distinct_sources_and_never_auto_verify_official_text(repository):
    case,flow,_,_,_ = start(repository)
    flow.step(case)
    state = research_view(repository,case)['state']
    today = datetime.now(UTC).date()
    supplier_date = (today - timedelta(days=1)).isoformat()
    register_date = (today - timedelta(days=2)).isoformat()
    state['sources']=[{'id':'supplier','type':'page','url':'https://example.com/services','title':'Supplier',
        'text':'Example Studio provides photography in Abu Dhabi.','retrieved_at':supplier_date},
        {'id':'register','type':'page','url':'https://official.example.org/entry','title':'Public register','source_family':'register',
        'text':'Example Studio is listed under registration ABC123.','retrieved_at':register_date}]
    decision = ResearchDecision.model_validate({'action':'finish','outcome':'ready_for_qualification',
        'findings':[{'statement':'Photography capability is supplier-stated.','source_id':'supplier','passage':state['sources'][0]['text']}], 'rationale':'Relevant capability source and registration lead retained.','plan':['Capability'],
        'coverage':[{'area':'Capability','status':'needs_supplier','requirement_keys':['lead_time_days'],'source_ids':['supplier']}],
        'candidates':[{'name':'Example Studio','website':'https://example.com/services','source_id':'supplier',
            'passage':state['sources'][0]['text'],'summary':'Potential supplier; current dates remain unknown.','fit':'potential',
            'claims':[{'claim_key':'registration','statement':'Registration ABC123 appears in the register.',
                'source_id':'register','passage':state['sources'][1]['text']}]}]})
    decision.retrieval_assessment=RetrievalAssessment.model_validate(fixture_assessment(decision.model_dump(),{'retrieval_receipt':{'action_id':state['order']['retrieval_action_id']},'research_conditions':state['research_conditions'],'sources':state['sources']})['retrieval_assessment'])
    flow._apply_decision(case,state,decision)
    claim = state['candidates'][0]['claims'][0]
    assert claim['source_id']=='register' and claim['evidence_state']=='unresolved'
    state = review_saved_state(repository, case, flow, state)
    saved = flow.save_candidate(case,**{k:state['candidates'][0][k] for k in ('source_id','name','website','passage')})
    record = next(e for e in repository.evidence(case) if e['claim_key']=='registration')
    assert record['supplier_id']==saved['id'] and record['evidence_status']=='unresolved'
    assert record['source_uri']=='https://official.example.org/entry' and record['observed_at']==register_date
    decision.candidates[0].claims[0].passage='Invented registration information'
    with pytest.raises(ValueError,match='Claim excerpt'): flow._apply_decision(case,state,decision)


def test_historical_record_cannot_establish_current_coverage(repository):
    case,flow,_,_,_ = start(repository)
    flow.step(case)
    state = research_view(repository,case)['state']
    state['sources']=[{'id':'old','type':'historical_record','url':'https://example.com',
        'text':'Example Studio provides photography in Abu Dhabi.'}]
    decision = ResearchDecision.model_validate({'action':'finish','outcome':'ready_for_qualification',
        'rationale':'History alone is insufficient.','plan':['Capability'],
        'coverage':[{'area':'Capability','status':'investigated','requirement_keys':['lead_time_days'],'source_ids':['old']}],
        'candidates':[{'name':'Example Studio','website':'https://example.com','source_id':'old',
            'passage':state['sources'][0]['text'],'summary':'Historical lead only.','fit':'potential'}]})
    with pytest.raises(ValueError,match='count alone|receipt-linked'): flow._apply_decision(case,state,decision)


def test_questions_are_idempotent_supplier_scoped_and_answer_survives_restart(repository):
    case,flow,model,candidate,supplier,question = candidate_with_questions(repository)
    flow.save_candidate(case,**{k:candidate[k] for k in ('source_id','name','website','passage')})
    assert len(research_view(repository,case)['state']['supplier_questions'])==1
    assert repository.database.fetch_one('SELECT count(*) AS n FROM unresolved_questions WHERE supplier_id=?',(supplier,))['n']==1
    answer = evidence(repository,case,supplier)
    record_answer(repository,case,question,answer)
    reopened = ResearchFlow(repository,model,flow.search)
    saved = research_view(repository,case)['state']
    assert saved['supplier_questions'][0]['answer_supported'] is True
    assert saved['supplier_questions'][0]['answer_evidence_id']==answer
    reopened.control(case,{'action':'resume'})
    reopened.step(case) # refreshed local search after the new answer
    reopened.step(case) # interpret the permitted current answer
    context = json.loads(model.calls[-1].prompt.split('\n',1)[1])
    assert context['supplier_questions'][0]['answer_supported'] is True
    assert any(s['id']==answer for s in context['sources'])
    repository.database.execute("UPDATE evidence SET evidence_status='superseded' WHERE id=?",(answer,))
    assert research_view(repository,case)['state']['supplier_questions'][0]['answer_supported'] is False


def test_answer_rejects_wrong_supplier_case_expired_stale_and_active_research(repository):
    case,flow,_,_,supplier,question = candidate_with_questions(repository)
    other_supplier = repository.add_supplier(case,name='Other supplier',website=None)
    other_case = create_case(repository)
    foreign_supplier = repository.add_supplier(other_case,name='Foreign supplier',website=None)
    wrong = [evidence(repository,case,other_supplier),evidence(repository,other_case,foreign_supplier)]
    for answer in wrong:
        with pytest.raises(ValueError,match='case and supplier'): record_answer(repository,case,question,answer)
    expired = evidence(repository,case,supplier,valid_until='2000-01-01')
    with pytest.raises(ValueError,match='current supported'): record_answer(repository,case,question,expired)
    current = evidence(repository,case,supplier)
    flow.control(case,{'action':'resume'})
    with pytest.raises(ValueError,match='Pause'): record_answer(repository,case,question,current)
    flow.control(case,{'action':'pause'})
    repository.database.execute('UPDATE cases SET active_requirement_version=2 WHERE id=?',(case,))
    with pytest.raises(ValueError,match='current brief'): record_answer(repository,case,question,current)


def test_revoked_history_is_removed_from_saved_view(repository):
    case = create_case(repository)
    history = create_case(repository)
    supplier = repository.add_supplier(history,name='Earlier supplier',website='https://example.com')
    evidence(repository,history,supplier,confidentiality='reusable')
    ResearchFlow(repository,UnavailableModelService(),DisabledSearchAdapter()).start(case,{
        'goal':'Find relevant earlier supplier evidence','location':'Abu Dhabi','depth':'standard',
        'request_key':'history','max_requests':12,'minutes':5})
    assert research_view(repository,case)['state']['historical_suppliers']
    assert research_view(repository.scoped({case}),case)['state']['sources']==[]


def test_answer_api_records_evidence_without_messages_or_paid_requests(client):
    repo=client.app.state.repository
    case,_,_,_,supplier,question=candidate_with_questions(repo)
    answer=evidence(repo,case,supplier)
    before=research_view(repo,case)['usage']['requests']
    result=client.post(f'/api/cases/{case}/agents/research/questions/{question}/answer',json={'evidence_id':answer})
    assert result.status_code==200
    assert result.json()['evidence_id']==answer
    saved=client.get(f'/api/cases/{case}').json()
    assert saved['research']['state']['supplier_questions'][0]['answer_supported'] is True
    assert saved['messages']==[]
    assert repo.database.fetch_one('SELECT count(*) AS n FROM outbox')['n']==0
    assert saved['research']['usage']['requests']==before


def test_changed_saved_evidence_revokes_ready_outcome(repository):
    case,flow,_,_,_=start(repository)
    supplier=repository.add_supplier(case,name='Example Studio',website='https://example.com')
    source_id=evidence(repository,case,supplier,source_uri='https://example.com',evidence_status='supported')
    flow.step(case)
    sources,_=prepare_records(repository,case)
    state=research_view(repository,case)['state'];state['sources']=sources
    decision=ResearchDecision.model_validate({'action':'finish','outcome':'ready_for_qualification',
        'findings':[{'statement':'The current case record supports a research lead.','source_id':source_id,'passage':sources[0]['text']}], 'rationale':'Current supported case record establishes an investigation basis.','plan':['Capability'],
        'coverage':[{'area':'Capability','status':'needs_supplier','requirement_keys':['lead_time_days'],'source_ids':[source_id]}],
        'candidates':[{'name':'Example Studio','website':'https://example.com','source_id':source_id,
            'passage':sources[0]['text'],'summary':'Current record; other facts need supplier confirmation.','fit':'potential'}]})
    decision.retrieval_assessment=RetrievalAssessment.model_validate(fixture_assessment(decision.model_dump(),{'retrieval_receipt':{'action_id':state['order']['retrieval_action_id']},'research_conditions':state['research_conditions'],'sources':state['sources']})['retrieval_assessment'])
    flow._apply_decision(case,state,decision)
    review_saved_state(repository, case, flow, state)
    assert research_view(repository,case)['status']=='ready_for_qualification'
    repository.database.execute("UPDATE evidence SET evidence_status='superseded' WHERE id=?",(source_id,))
    assert research_view(repository,case)['status']=='needs_review'

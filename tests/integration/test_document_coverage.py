"""Selected text is reviewed explicitly; stale or partial work never implies readiness."""
from saqr.controls.operations import acting_as
from saqr.storage.working_brief import WorkingBrief
from test_goal_first_intake import enable, create


def prepared_case(client, content=None, *, constructed=False):
    actor = enable(client)
    if constructed:
        # Build an explicitly labelled synthetic case before adding fixture input.
        from conftest import create_case
        repo = client.app.state.repository
        case = create_case(repo)
        client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
        brief = WorkingBrief(repo)
        with repo.database.transaction() as con:
            brief.initialize(con,case,'Find photography suppliers for a corporate event',actor)
            con.execute("UPDATE working_briefs SET initial_attachment_count=1,input_state='awaiting_inputs' WHERE case_id=?",(case,))
    else:
        view = create(client, attachments=1); case = view['id']
    content = content or 'Quantity 2 units.\n' + 'Synthetic context. ' * 150
    upload = client.post(f'/api/cases/{case}/documents?request_key=doc-one',
                         files={'file': ('source.txt', content.encode(), 'text/plain')})
    assert upload.status_code == 201, upload.text
    doc = upload.json()['id']; state = client.get(f'/api/cases/{case}/working-brief').json()
    finalized = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={
        'request_key':'settle-coverage','expected_draft_version':state['draft_version'],
        'expected_input_version':state['input_version'],'document_ids':[doc]})
    assert finalized.status_code == 200, finalized.text
    repo = client.app.state.repository; brief = WorkingBrief(repo); state = brief.projection(case)
    brief.patch(case, {'request_key':'doc-quantity','expected_draft_version':state['draft_version'],
        'facts':[{'key':'quantity','label':'Quantity','role':'supplier_requirement','value':2,
            'origin':'document_extraction','sources':[{'kind':'document','id':doc,'page':'1','passage':'Quantity 2 units.'}],
            'requirement':{'key':'quantity','label':'Quantity','value':2,'mandatory':True,'operator':'gte','value_type':'number','unit':'units'}}], 'questions':[]}, actor)
    state=brief.projection(case); current=repo.require_case(case)
    command={'request_key':'propose-coverage','expected_draft_version':state['draft_version'],
        'expected_confirmed_requirement_version':None,'expected_native_requirement_version':current['active_requirement_version'],
        'selected_fact_ids':[state['facts'][0]['id']]}
    decision=brief.propose_confirmation(case,command,actor)
    brief.confirm(case,{**command,'request_key':'confirm-coverage','decision_id':decision['decision_id'],
        'expected_decision_version':decision['decision_version'],'correction_note':'Buyer reviewed the quantity'},actor)
    return actor, case, doc, content


def payload(projection):
    decisions=[]
    for segment in projection['segments']:
        ids=segment['linked_fact_ids']
        decisions.append({'segment_id':segment['id'],'disposition':'requirement' if ids else 'context',
                          'fact_ids':ids,'note':'Reviewed this extracted text'})
    return {'request_key':'review-all','expected_basis':projection['basis'],'expected_progress_version':projection['draft_version'],'decisions':decisions,
            'original_documents_reviewed':True}


def test_complete_exact_inventory_is_version_bound_and_never_dispatches(client):
    actor,case,doc,content=prepared_case(client); path=f'/api/cases/{case}/working-brief/document-coverage'
    projected=client.get(path); assert projected.status_code==200,projected.text
    data=projected.json();assert data['required'] and not data['complete']
    assert ''.join(s['text'] for s in data['segments']) == content
    assert len(data['segments']) >= 3
    body=payload(data); missing={**body,'decisions':body['decisions'][:-1]}
    assert client.post(path,json=missing).status_code in {400,409,422}
    assert not client.get(path).json()['complete']
    assert client.post(path,json={**body,'original_documents_reviewed':False}).status_code == 422
    saved=client.post(path,json=body);assert saved.status_code==200,saved.text
    assert client.post(path,json=body).json()==saved.json()
    reviewed=client.get(path).json();assert reviewed['complete']
    assert reviewed['draft_decisions']==body['decisions'] and reviewed['draft_version']==1
    repo=client.app.state.repository; brief=WorkingBrief(repo); state=brief.projection(case)
    brief.statement(case, {'request_key':'changed-input','expected_draft_version':state['draft_version'],
                           'message':'The scope changed.'},actor)
    assert not client.get(path).json()['complete']
    state=brief.projection(case); facts=[{**f,'state':'proposed'} for f in state['facts']]
    brief.patch(case,{'request_key':'changed-draft','expected_draft_version':state['draft_version'],
                      'facts':facts,'questions':[]},actor)
    assert not client.get(path).json()['complete']
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))


def test_missing_or_wrong_links_cannot_confirm_and_native_readiness_is_blocked(client):
    actor,case,doc,content=prepared_case(client); repo=client.app.state.repository
    path=f'/api/cases/{case}/working-brief/document-coverage'; data=client.get(path).json(); body=payload(data)
    body['decisions'][0]['fact_ids']=['fact_unknown']
    assert client.post(path,json=body).status_code in {400,409,422}
    with acting_as(actor): supplier=repo.add_supplier(case,name='Synthetic supplier',website=None,data_label='development_fixture')
    result=client.post(f'/api/cases/{case}/qualify',json={})
    assert result.status_code == 200, result.text
    row=result.json()['assessments'][0]
    assert row['qualification_status'] != 'qualified'
    assert any(g['key']=='document:coverage' and g['status']=='unknown' for g in row['gates'])
    import pytest
    with acting_as(actor):
        with pytest.raises(ValueError,match='Review selected document'):
            repo.record_decision_package(case,status='decision_ready',recommendation={},comparison=[],evidence_version=0)


def test_a_citation_crossing_segments_must_be_linked_on_both_sides(client):
    content='x'*1195+'Quantity 2 units.'+'z'*1300
    _,case,_,_=prepared_case(client,content);path=f'/api/cases/{case}/working-brief/document-coverage'
    data=client.get(path).json();assert len(data['segments'])>=2
    assert data['segments'][0]['linked_fact_ids'] == data['segments'][1]['linked_fact_ids']
    assert data['segments'][0]['linked_fact_ids']
    body=payload(data);body['decisions'][1].update(disposition='context',fact_ids=[])
    assert client.post(path,json=body).status_code in {400,409,422}
    assert not client.get(path).json()['complete']


def test_case_viewer_can_read_but_cannot_confirm_the_review(client):
    import pytest
    from saqr.contracts.document_coverage import CoverageConfirmation
    from saqr.storage.document_coverage import projection, confirm
    owner,case,_,_=prepared_case(client);access=client.app.state.access;repo=client.app.state.repository
    viewer=access.upsert_oidc_principal(issuer='urn:test',subject='coverage-viewer',display_name='Fixture viewer',email=None)
    access.assign_role(viewer.id,'buyer',assigned_by=owner)
    access.grant_case(viewer.id,case,'view',granted_by=owner)
    with acting_as(viewer.id):
        data=projection(repo,case,viewer.id)
        assert data['segments']
        with pytest.raises((PermissionError,ValueError)):
            confirm(repo,case,CoverageConfirmation.model_validate(payload(data)),viewer.id)
    assert not client.get(f'/api/cases/{case}/working-brief/document-coverage').json()['complete']


def test_partial_progress_is_resumable_versioned_and_never_marks_coverage_complete(client):
    actor,case,_,_=prepared_case(client);path=f'/api/cases/{case}/working-brief/document-coverage'
    data=client.get(path).json();full=payload(data)
    draft={'expected_basis':data['basis'],'expected_version':0,'decisions':full['decisions'][:1]}
    first=client.put(path,json=draft);assert first.status_code==200,first.text
    assert first.json()['draft_version']==1
    assert client.put(path,json=draft).json()==first.json()
    other={**draft,'decisions':full['decisions'][:2]}
    assert client.put(path,json=other).status_code==409
    reloaded=client.get(path).json()
    assert reloaded['draft_decisions']==draft['decisions'] and reloaded['draft_version']==1
    assert not reloaded['complete']
    assert client.post(path,json=full).status_code==409
    current_confirmation=payload(reloaded)
    saved=client.post(path,json=current_confirmation);assert saved.status_code==200,saved.text
    reviewed=client.get(path).json()
    assert reviewed['complete'] and reviewed['draft_decisions']==current_confirmation['decisions']
    assert reviewed['draft_version']==2
    repo=client.app.state.repository;brief=WorkingBrief(repo);state=brief.projection(case)
    brief.statement(case,{'request_key':'new-scope','expected_draft_version':state['draft_version'],
                          'message':'A changed buyer instruction.'},actor)
    changed=client.get(path).json()
    assert changed['draft_decisions']==[] and changed['draft_version']==2
    assert client.put(path,json={**draft,'expected_version':2}).status_code==409


def test_one_case_keeps_coverage_gate_through_simulated_reply_and_comparison(client):
    from saqr.prototype import PrototypeAllowance
    from saqr.prototype_simulation import install_simulation
    from test_prototype_simulation import make_draft
    actor,case,_,_=prepared_case(client,constructed=True);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    view=client.get(f'/api/cases/{case}').json()
    authority=client.put(f'/api/cases/{case}/authority',json={
        'mandate':{**view['mandate'],'allowed_actions':['compare_offers']},
        'completion':{'minimum_qualified_suppliers':1,'minimum_comparable_quotes':1},
        'expected_version':view['active_authority_version'],'reason':'Synthetic comparison approval'})
    assert authority.status_code==200,authority.text
    with acting_as(actor): supplier=repo.add_supplier(case,name='Synthetic supplier',website=None,data_label='development_fixture')
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    reply=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert reply.status_code==200,reply.text
    message=repo.database.fetch_one('SELECT * FROM messages WHERE case_id=?',(case,))
    reviewed=client.post(f'/api/cases/{case}/messages/{message["id"]}/review',json={
        'note':'Reviewed the constructed supplier reply',
        'quotation':{'supplier_id':supplier,'currency':'AED','unit_price':'100','quantity':2,'lead_time_days':5}})
    assert reviewed.status_code==200,reviewed.text
    before=client.post(f'/api/cases/{case}/compare',json={});assert before.status_code==200,before.text
    assert before.json()['status']=='incomplete'
    assert any(g['key']=='document:coverage' and g['status']=='unknown' for g in before.json()['comparison'][0]['gates'])
    path=f'/api/cases/{case}/working-brief/document-coverage';data=client.get(path).json()
    confirmed=client.post(path,json=payload(data));assert confirmed.status_code==200,confirmed.text
    assert client.get(path).json()['complete']
    after=client.post(f'/api/cases/{case}/compare',json={});assert after.status_code==200,after.text
    assert all(g['key']!='document:coverage' for g in after.json()['comparison'][0]['gates'])
    assert after.json()['status']=='incomplete'  # Delivery charge and minimum order are still unknown.
    current=client.get(f'/api/cases/{case}').json()
    assert current['id']==case and not current['goal_first'].get('coordination')
    assert current['mandate']['purchase_authority'] is False
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))


def test_116_document_requirements_survive_native_confirmation_and_qualification(client):
    import pytest
    from saqr.workflows.research_order import conditions
    lines=[f'deliverable {i:03d}' for i in range(116)]
    content='Quantity 2 units.\n'+'\n'.join(lines)
    actor,case,doc,_=prepared_case(client,content);repo=client.app.state.repository;brief=WorkingBrief(repo)
    state=brief.projection(case)
    facts=[{'key':f'item_{i:03d}','label':f'Deliverable {i:03d}','role':'supplier_requirement',
            'value':line,'origin':'document_extraction','sources':[{'kind':'document','id':doc,'page':'1','passage':line}],
            'requirement':{'key':f'item_{i:03d}','label':f'Deliverable {i:03d}','value':line,
                           'mandatory':True,'operator':'contains','value_type':'text'}} for i,line in enumerate(lines)]
    brief.patch(case,{'request_key':'all-deliverables','expected_draft_version':state['draft_version'],
                     'facts':facts,'questions':[]},actor)
    state=brief.projection(case);current=repo.require_case(case)
    command={'request_key':'review-all-conditions','expected_draft_version':state['draft_version'],
             'expected_confirmed_requirement_version':state['confirmed_requirement_version'],
             'expected_native_requirement_version':current['active_requirement_version'],
             'selected_fact_ids':[fact['id'] for fact in state['facts']]}
    decision=brief.propose_confirmation(case,command,actor)
    brief.confirm(case,{**command,'request_key':'confirm-all-conditions','decision_id':decision['decision_id'],
        'expected_decision_version':decision['decision_version'],'correction_note':'Reviewed all synthetic conditions'},actor)
    current=client.get(f'/api/cases/{case}/working-brief').json()
    attempt=client.post(f'/api/cases/{case}/working-brief/prepare',json={'request_key':'bounded-preparation',
        'expected_draft_version':current['draft_version'],'expected_input_version':current['input_version']})
    assert attempt.status_code==200 and attempt.json()['status']=='fallback'
    assert 'No staged proposal was applied' in attempt.json()['result']['notice']
    assert len(brief.projection(case)['facts'])==116
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))
    path=f'/api/cases/{case}/working-brief/document-coverage';data=client.get(path).json()
    confirmed=client.post(path,json=payload(data));assert confirmed.status_code==200,confirmed.text
    with acting_as(actor): repo.add_supplier(case,name='Synthetic supplier',website=None,data_label='development_fixture')
    result=client.post(f'/api/cases/{case}/qualify',json={});assert result.status_code==200,result.text
    gates=result.json()['assessments'][0]['gates']
    assert len(gates)==116 and {g['key'] for g in gates}=={f'item_{i:03d}' for i in range(116)}
    assert all(g['status']=='unknown' for g in gates)
    # Research retains the complete native rule set for the same case.
    with acting_as(actor):
        research_conditions=conditions(repo,case,{'goal':'Find a synthetic supplier','location':'Abu Dhabi'})
        assert {c['key'] for c in research_conditions if c['key'].startswith('req:')} == {f'req:item_{i:03d}' for i in range(116)}


def test_model_proposal_that_omits_a_saved_fact_is_not_applied(client):
    from saqr.model_service.service import ReplayModelService, accounted_model
    actor,case,_,_=prepared_case(client);repo=client.app.state.repository
    client.app.state.flow.model=accounted_model(ReplayModelService({'intake':{'facts':[],'questions':[]}}),repo)
    before=client.get(f'/api/cases/{case}/working-brief').json()
    response=client.post(f'/api/cases/{case}/working-brief/prepare',json={'request_key':'omitting-proposal',
        'expected_draft_version':before['draft_version'],'expected_input_version':before['input_version']})
    assert response.status_code==200 and response.json()['status']=='fallback'
    after=client.get(f'/api/cases/{case}/working-brief').json()
    assert after['draft_version']==before['draft_version'] and after['facts']==before['facts']
    row=repo.database.fetch_one('SELECT error FROM sourcing_preparations WHERE case_id=? ORDER BY rowid DESC',(case,))
    assert 'omitted saved facts' in row['error']


def test_model_revision_preserves_an_unanswered_question(client):
    from saqr.model_service.service import ReplayModelService, accounted_model
    actor,case,_,_=prepared_case(client);repo=client.app.state.repository;brief=WorkingBrief(repo)
    state=brief.projection(case)
    facts=[{**fact, 'state':'proposed'} for fact in state['facts']]
    facts.append({'key':'budget','label':'Budget','role':'buyer_unknown','value':None,'state':'unknown',
                  'origin':'buyer_statement','sources':[{'kind':'goal','id':case,'passage':state['original_goal']}]})
    brief.patch(case,{'request_key':'add-unknown-budget','expected_draft_version':state['draft_version'],
        'facts':facts,'questions':[{'fact_key':'budget','text':'What is the budget?',
        'reason':'Needed for affordability.','blocks':['check_affordability'],'deferrable':True}]},actor)
    before=brief.projection(case)
    model_facts=[{**fact,'id':None,'state':'proposed' if fact['value'] is not None else 'unknown'} for fact in before['facts']]
    client.app.state.flow.model=accounted_model(ReplayModelService({'intake':{'facts':model_facts,'questions':[]}}),repo)
    result=client.post(f'/api/cases/{case}/working-brief/prepare',json={'request_key':'preserve-question',
        'expected_draft_version':before['draft_version'],'expected_input_version':before['input_version']})
    assert result.status_code==200 and result.json()['status']=='succeeded',result.text
    after=brief.projection(case)
    assert len(after['questions'])==1
    assert after['questions'][0]['id']==before['questions'][0]['id']
    assert after['questions'][0]['status']=='open'

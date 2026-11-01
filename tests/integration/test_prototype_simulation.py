"""Constructed-only reply simulation has no supplier or provider side effects."""
import pytest

from saqr.controls.operations import acting_as
from saqr.prototype import PrototypeAllowance
from saqr.prototype_simulation import install_simulation
from saqr.storage.database import utc_now
from test_goal_first_intake import enable, create


def make_draft(repo, case, supplier):
    now=utc_now(); fingerprint=repo.context_fingerprint(case,supplier)
    requirement_version=repo.require_case(case)['active_requirement_version']
    repo.database.execute('''INSERT INTO generation_drafts
      (id,case_id,supplier_id,surface,request_key,context_fingerprint,requirement_version,input_text,body,status,created_at,updated_at)
      VALUES (?,?,?,'rfq','simulation-draft',?,?,'Constructed request','Synthetic request wording','proposed',?,?)''',
      ('draft-simulated',case,supplier,fingerprint,requirement_version,now,now))


@pytest.mark.parametrize('goal_first',[False,True])
def test_constructed_reply_is_idempotent_reviewable_and_never_sends(client,goal_first):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    assert client.get('/api/runtime-status').json()['prototype']['simulation_available'] is True
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    view=repo.get_case_view(case);supplier=view['suppliers'][0]['id']
    if goal_first:
        from saqr.storage.working_brief import WorkingBrief
        WorkingBrief(repo).adopt(case,{'request_key':'simulation-adopt','expected_context_fingerprint':view['context_fingerprint'],
            'expected_native_requirement_version':view['active_requirement_version'],'expected_authority_version':view['active_authority_version']},actor)
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    path=f'/api/cases/{case}/prototype/simulated-reply'
    response=client.post(path,json={'draft_id':'draft-simulated'})
    assert response.status_code==200,response.text
    assert client.post(path,json={'draft_id':'draft-simulated'}).json()['status']=='duplicate_ignored'
    # An already committed event remains idempotent even if its draft is later stale.
    repo.database.execute("UPDATE generation_drafts SET requirement_version=requirement_version+1 WHERE id='draft-simulated'")
    assert client.post(path,json={'draft_id':'draft-simulated'}).json()['status']=='duplicate_ignored'
    message=repo.database.fetch_one('SELECT * FROM messages WHERE case_id=?',(case,))
    assert message['direction']=='inbound' and message['status']=='needs_review'
    assert 'Simulated' in message['subject'] and 'no real supplier' in message['body']
    assert repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))==[]
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))==[]
    reviewed=client.post(f'/api/cases/{case}/messages/{message["id"]}/review',json={'note':'Reviewed the constructed reply'})
    assert reviewed.status_code==200,reviewed.text
    assert repo.database.fetch_one('SELECT status FROM messages WHERE id=?',(message['id'],))['status']=='reviewed'


def test_private_or_changed_case_cannot_be_used_for_simulation(client):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    private=create(client)['id']
    assert client.post(f'/api/cases/{private}/prototype/simulated-reply',json={'draft_id':'missing'}).status_code in {400,403,409}
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    supplier=repo.get_case_view(case)['suppliers'][0]['id']
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    repo.database.execute('UPDATE cases SET description=? WHERE id=?',('Changed case inputs',case))
    result=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert result.status_code in {400,403,409}
    assert not repo.database.fetch_all('SELECT * FROM messages WHERE case_id=?',(case,))


def test_late_case_change_is_rechecked_under_the_event_write_lock(client,monkeypatch):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    supplier=repo.get_case_view(case)['suppliers'][0]['id']
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    original=client.app.state.flow.process_event
    def changed(*args,**kwargs):
        repo.database.execute('UPDATE cases SET description=? WHERE id=?',('Changed just before event',case))
        return original(*args,**kwargs)
    monkeypatch.setattr(client.app.state.flow,'process_event',changed)
    response=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert response.status_code in {400,403,409}
    assert not repo.database.fetch_all('SELECT * FROM events WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM messages WHERE case_id=?',(case,))


@pytest.mark.parametrize('change_at_write',[False,True])
def test_simulation_rejects_draft_with_a_different_requirement_version(client,monkeypatch,change_at_write):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    supplier=repo.get_case_view(case)['suppliers'][0]['id']
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    def change():
        repo.database.execute("UPDATE generation_drafts SET requirement_version=requirement_version+1 WHERE id='draft-simulated'")
    if change_at_write:
        original=client.app.state.flow.process_event
        def changed(*args,**kwargs):
            change()
            return original(*args,**kwargs)
        monkeypatch.setattr(client.app.state.flow,'process_event',changed)
    else:
        change()
    response=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert response.status_code in {400,409},response.text
    assert not repo.database.fetch_all('SELECT * FROM events WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM messages WHERE case_id=?',(case,))


def test_competing_duplicate_is_recognized_under_the_event_write_lock(client,monkeypatch):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    supplier=repo.get_case_view(case)['suppliers'][0]['id']
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    original=client.app.state.flow.process_event
    def competing(*args,**kwargs):
        monkeypatch.setattr(client.app.state.flow,'process_event',original)
        first=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
        assert first.status_code==200,first.text
        return original(*args,**kwargs)
    monkeypatch.setattr(client.app.state.flow,'process_event',competing)
    result=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert result.status_code==200,result.text
    assert result.json()['status']=='duplicate_ignored'
    assert len(repo.database.fetch_all('SELECT * FROM events WHERE case_id=?',(case,)))==1
    assert len(repo.database.fetch_all('SELECT * FROM messages WHERE case_id=?',(case,)))==1


def test_production_app_has_no_simulation_route(client):
    enable(client);case=create(client)['id']
    assert client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'missing'}).status_code==404


def test_new_independent_goal_case_can_receive_only_a_simulated_reply(client):
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    case=create(client)['id']
    # This isolated test database contains only authored fixture inputs.
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case,))
    with acting_as(actor): supplier=repo.add_supplier(case,name='Synthetic supplier',website=None,data_label='development_fixture')
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    response=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert response.status_code==200,response.text
    current=client.get(f'/api/cases/{case}').json()
    assert current['id']==case and not current['goal_first'].get('coordination')
    assert current['messages'][0]['status']=='needs_review'
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))


def test_new_independent_case_keeps_one_case_through_buyer_review_and_comparison(client):
    from saqr.storage.working_brief import WorkingBrief
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    response=client.post('/api/sourcing-tasks',json={'goal':'Buy 2 synthetic GPUs','request_key':'direct-compare',
        'entry_intent':'specialist_task','entry_capability':'comparison'})
    assert response.status_code==201,response.text
    view=response.json();case=view['id'];brief=WorkingBrief(repo)
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?",(case,))
    brief.patch(case,{'request_key':'quantity','expected_draft_version':1,
        'facts':[{'key':'quantity','label':'Quantity','role':'supplier_requirement','value':2,
            'origin':'buyer_statement','sources':[{'kind':'goal','id':case,'passage':'Buy 2 synthetic GPUs'}],
            'requirement':{'key':'quantity','label':'Quantity','value':2,'mandatory':True,
                'operator':'gte','value_type':'number','unit':'units'}}], 'questions':[]},actor)
    state=brief.projection(case)
    command={'request_key':'review-quantity','expected_draft_version':state['draft_version'],
        'expected_confirmed_requirement_version':None,'expected_native_requirement_version':view['active_requirement_version'],
        'selected_fact_ids':[state['facts'][0]['id']]}
    decision=brief.propose_confirmation(case,command,actor)
    brief.confirm(case,{**command,'request_key':'confirm-quantity','decision_id':decision['decision_id'],
        'expected_decision_version':decision['decision_version'],'correction_note':'Buyer confirmed the exact quantity'},actor)
    authority=client.put(f'/api/cases/{case}/authority',json={
        'mandate':{**view['mandate'],'allowed_actions':['compare_offers']},
        'completion':{'minimum_comparable_quotes':1},'expected_version':view['active_authority_version'],
        'reason':'Buyer authorized a synthetic comparison'})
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
    assert client.post(f'/api/cases/{case}/qualify',json={}).status_code==200
    compared=client.post(f'/api/cases/{case}/compare',json={})
    assert compared.status_code==200,compared.text
    assert any(row['supplier_id']==supplier for row in compared.json()['comparison'])
    after=client.get(f'/api/cases/{case}').json()
    assert after['id']==case and not after['goal_first'].get('coordination')
    assert after['mandate']['purchase_authority'] is False
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))


@pytest.mark.parametrize('lead_led',[False,True])
def test_one_goal_first_case_preserves_buyer_review_through_a_simulated_reply(client,lead_led):
    from datetime import UTC, datetime, timedelta
    from saqr.storage.working_brief import WorkingBrief
    from saqr.workflows.coordination import delegate
    actor=enable(client);repo=client.app.state.repository
    client.app.state.prototype=PrototypeAllowance(repo);install_simulation(client.app)
    with acting_as(actor): case=client.app.state.flow.create_development_scenario()
    client.app.state.access.grant_case(actor,case,'owner',granted_by=actor)
    before=repo.get_case_view(case);supplier=before['suppliers'][0]['id'];brief=WorkingBrief(repo)
    brief.adopt(case,{'request_key':'case-adopt','expected_context_fingerprint':before['context_fingerprint'],
        'expected_native_requirement_version':before['active_requirement_version'],'expected_authority_version':before['active_authority_version']},actor)
    current=client.get(f'/api/cases/{case}').json();g=current['goal_first']
    if lead_led:
        delegate(repo,case,{'request_key':'test-lead-scope','expected_draft_version':g['draft_version'],
            'expected_input_version':g['input_version'],'expected_control_version':g['control_version'],
            'expected_native_requirement_version':current['active_requirement_version'],
            'expected_authority_version':current['active_authority_version'],
            'scope':'Review the constructed supplier and prepare a draft for buyer review.',
            'actions':['qualify_supplier','compare_offers'],
            'deadline':(datetime.now(UTC)+timedelta(minutes=5)).isoformat(),'max_decisions':2,'max_work_items':2},actor)
    client.app.state.prototype.approve_synthetic_inputs(case);make_draft(repo,case,supplier)
    reply=client.post(f'/api/cases/{case}/prototype/simulated-reply',json={'draft_id':'draft-simulated'})
    assert reply.status_code==200,reply.text
    message=repo.database.fetch_one('SELECT * FROM messages WHERE case_id=?',(case,))
    assert message['status']=='needs_review'
    review=client.post(f'/api/cases/{case}/messages/{message["id"]}/review',json={
        'note':'Reviewed illustrative terms from this simulated reply',
        'quotation':{'supplier_id':supplier,'currency':'AED','unit_price':'100','quantity':2,'lead_time_days':5}})
    assert review.status_code==200,review.text
    assert client.post(f'/api/cases/{case}/qualify',json={}).status_code==200
    comparison=client.post(f'/api/cases/{case}/compare',json={})
    assert comparison.status_code==200,comparison.text
    row=next(item for item in comparison.json()['comparison'] if item['supplier_id']==supplier)
    assert row['eligible'] is False  # Other suppliers can still make the package decision-ready.
    after=client.get(f'/api/cases/{case}').json()
    assert after['id']==case and after['mandate']['purchase_authority'] is False
    assert bool(after['goal_first'].get('coordination'))==lead_led
    assert not repo.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case,))
    assert not repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?',(case,))

"""Finite multi-round drafting through the native case, model ledger and outbox."""
import json

from test_engagement_runs import setup,current,selection
from saqr.contracts.engagement import EngagementControl,NON_COMMITMENT
from saqr.storage.database import read_json
from saqr.workflows.outbox import deliver_pending


def drafting(repository,app_paths):
    runs,flow,cid,sid,old,payload,replay=setup(repository,app_paths)
    runs.control(cid,sid,old,EngagementControl(expected_version=current(runs,cid,sid)['version'],action='stop',reason='Replace the unused offline fixture with explicit question authority'))
    payload.update(request_key='source-questions',allow_source_questions=True,allow_reply_quotes=True,question_topics=['scope'])
    payload['positions'][0]['max_uses']=2
    run=runs.start(cid,sid,payload)['id']
    return runs,flow,cid,sid,run,payload,replay


def test_three_round_history_questions_and_exact_position_reuse(repository,app_paths):
    runs,flow,cid,sid,run,payload,replay=drafting(repository,app_paths)
    packets=[]
    complete=replay.complete
    def capture(request):
        packets.append(json.loads(request.prompt.rsplit('\n',1)[1]))
        return complete(request)
    replay.complete=capture
    assert runs.step(cid,sid,run)['status']=='waiting'
    deliver_pending(repository,flow.mailbox)
    flow.process_event(cid,event_id='scope-question',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Please confirm the scope requested.'})
    replay.responses['clarification']={**selection(position=None,slots=[0]),'draft':[{'kind':'question','source_slot':0,'topic':'scope','question':'explain'}]}
    assert runs.step(cid,sid,run)['status']=='waiting',current(runs,cid,sid)
    second=current(runs,cid,sid)['turns'][1]
    assert second['position_id'] is None and second['message']['body'].startswith(NON_COMMITMENT)
    assert '> Please confirm the scope requested.' in second['message']['body']
    assert deliver_pending(repository,flow.mailbox)[0]['status']=='sent'
    flow.process_event(cid,event_id='scope-answer',event_type='supplier_reply',payload={'supplier_id':sid,'body':'We mean the complete requirement.'})
    replay.responses['clarification']={**selection(position=None,slots=[0]),'draft':[{'kind':'position','position_id':'ask'}]}
    assert runs.step(cid,sid,run)['status']=='waiting',current(runs,cid,sid)
    assert deliver_pending(repository,flow.mailbox)[0]['status']=='sent'
    assert len(packets[2]['original_replies'])==len(packets[2]['prior_outgoing_messages'])==2
    assert packets[2]['source_slots'][0]['excerpt']=='We mean the complete requirement.'
    rows=repository.database.fetch_all('SELECT * FROM outbox ORDER BY rowid')
    assert read_json(rows[0]['payload_json'])['body']==read_json(rows[2]['payload_json'])['body']==payload['positions'][0]['body']
    assert [r['status'] for r in repository.database.fetch_all('SELECT status FROM model_calls')]==['succeeded']*3


def test_original_reply_edit_fences_staged_question_before_delivery(repository,app_paths):
    runs,flow,cid,sid,run,_,replay=drafting(repository,app_paths)
    runs.step(cid,sid,run);deliver_pending(repository,flow.mailbox)
    flow.process_event(cid,event_id='source-to-change',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Please explain the scope.'})
    replay.responses['clarification']={**selection(position=None,slots=[0]),'draft':[{'kind':'question','source_slot':0,'topic':'scope','question':'explain'}]}
    runs.step(cid,sid,run)
    repository.database.execute("UPDATE messages SET body='Edited after the original source seal' WHERE case_id=? AND direction='inbound'",(cid,))
    assert deliver_pending(repository,flow.mailbox)[0]['status']=='cancelled'
    assert len(list(app_paths['mailbox'].glob('*.json')))==1


def test_outcome_and_staging_rollback_together_without_losing_charged_attempt(repository,app_paths,monkeypatch):
    runs,flow,cid,sid,run,_,_=drafting(repository,app_paths)
    def fail(*args,**kwargs):raise ValueError('Injected publication failure after model outcome')
    monkeypatch.setattr('saqr.workflows.outbox.stage_message',fail)
    assert runs.step(cid,sid,run)['status']=='escalated'
    assert not repository.database.fetch_all('SELECT * FROM outbox')
    row=repository.database.fetch_one('SELECT status,dispatch_state FROM model_calls')
    assert row=={'status':'failed','dispatch_state':'local'}
    assert current(runs,cid,sid)['known_cost_aed']=='0'


def test_paused_setup_and_run_only_escalations_appear_in_existing_action_inbox(client):
    repo=client.app.state.repository
    actor=client.app.state.access.ensure_development_principal().id
    from conftest import create_case
    from saqr.controls.operations import acting_as
    from saqr.model_service.service import ReplayModelService
    from saqr.workflows.case_flow import CaseFlow
    from saqr.workflows.engagement import EngagementRuns
    from datetime import UTC,datetime,timedelta
    cid=create_case(repo);sid=repo.add_supplier(cid,name='No messages yet',website=None,data_label='development_fixture')
    client.app.state.access.grant_case(actor,cid,'owner',granted_by=actor)
    flow=CaseFlow(repo,model=ReplayModelService({'clarification':selection('escalate',None)}))
    runs=EngagementRuns(flow)
    with acting_as(actor):
        run=runs.start(cid,sid,dict(request_key='setup-paused',mode='conversation',start_paused=True,recipient='supplier@example.test',objective='Ask for complete scope',deadline=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),max_turns=2,max_model_calls=2,max_cost_aed='0',follow_up_after_minutes=60,positions=[dict(id='ask',action='clarify_terms',purpose='Request scope',subject='Scope',body=NON_COMMITMENT+'\n\nPlease confirm scope.')],approved_context=repo.context_fingerprint(cid,sid),exact_recipient_and_wording_approved=True))['id']
    listing=client.get('/api/portfolio/engage',params={'data_class':'fixture','folder':'action'})
    assert listing.status_code==200,listing.text
    data=listing.json();assert data['counts']['conversations_needing_attention']==1
    assert data['items'][0]['supplier_id']==sid and data['items'][0]['engagement_attention']
    with acting_as(actor):
        runs.control(cid,sid,run,EngagementControl(expected_version=current(runs,cid,sid)['version'],action='resume',reason='Continue the prepared local fixture'))
        assert runs.step(cid,sid,run)['status']=='escalated'
    assert client.get('/api/portfolio/engage',params={'data_class':'fixture','folder':'action'}).json()['items'][0]['engagement_attention']
    assert not repo.database.fetch_all('SELECT * FROM messages')

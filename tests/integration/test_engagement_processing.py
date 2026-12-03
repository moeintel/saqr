"""Actual shared Model Service with an injected HTTP transport, never live AI."""
from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json

import pytest

from test_mailbox_controls import seed
from test_mailbox_journey import flow_with_transport,fixture
from test_accounted_model_service import setup as live_fixture
from saqr.contracts.engagement import EngagementControl, EngagementProcessingInput
from saqr.controls.operations import acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.storage.database import read_json
from saqr.workflows.engagement import EngagementRuns
from saqr.workflows.outbox import deliver_pending


def approval(repo,flow,actor,cid,sid,run,*,scope='approved_mailbox_thread'):
    row=repo.database.fetch_one('SELECT * FROM engagement_runs WHERE id=?',(run,))
    payload=EngagementProcessingInput(request_key='ai-thread-one',expected_plan_digest=row['plan_digest'],
        expected_provider_binding=flow.model.binding_id,scope=scope,expires_at=(datetime.now(UTC)+timedelta(minutes=10)).isoformat(),
        reason='Fictional provider terms and exact bounded conversation input reviewed for this offline software test.',terms_and_source_rights_confirmed=True)
    return ProviderDataPermissions(repo).approve_engagement(cid,sid,run,payload,provider_binding=flow.model.binding_id,approved_by=actor)


def gateway(repo,monkeypatch):
    response={'id':'offline-source-bound','model':'resolved-fixture','usage':{'prompt_tokens':10,'completion_tokens':3},
        'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'decision':'send','position_id':'ask','source_slots':[],'draft':[]})}}]}
    model,_,sends,_=live_fixture(repo,monkeypatch,payload=response)
    return model,sends,response


def test_shared_service_requires_specific_permission_even_for_constructed_fixture(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,response=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        result=EngagementRuns(flow).step(cid,sid,run)
        assert result['status']=='escalated' and not sends
        assert not repo.database.fetch_all("SELECT * FROM model_calls WHERE dispatch_state='attempted'")
        assert repo.database.fetch_one('SELECT dispatch_state,status FROM model_calls')=={'dispatch_state':'not_sent','status':'failed'}
        permission=approval(repo,flow,actor,cid,sid,run)
        runs=EngagementRuns(flow)
        current=runs.view(cid,sid)['runs'][0]
        runs.control(cid,sid,run,EngagementControl(expected_version=current['version'],action='pause',reason='Known unsent permission failure; review setup'))
        current=runs.view(cid,sid)['runs'][0]
        runs.control(cid,sid,run,EngagementControl(expected_version=current['version'],action='resume',reason='Explicitly continue with new current source/use permission'))
        assert runs.step(cid,sid,run)['status']=='waiting',runs.view(cid,sid)['runs'][0]['reason']
        assert len(sends)==1 and runs.view(cid,sid)['runs'][0]['model_calls']==2


@pytest.mark.parametrize('body_kind',['plain','html','alternative'])
def test_one_finite_mail_thread_permission_covers_verified_new_reply_not_whole_case(client,monkeypatch,tmp_path,body_kind):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,template,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,response=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        approval(repo,flow,actor,cid,sid,run)
        runs=EngagementRuns(flow)
        assert runs.step(cid,sid,run)['status']=='waiting',runs.view(cid,sid)['runs'][0]['reason']
        assert deliver_pending(repo,flow.mailbox)[0]['status']=='sent'
        outbox=repo.database.fetch_one('SELECT * FROM outbox WHERE case_id=?',(cid,))
        raw=fixture.reply(template,reference=outbox['provider_id'])
        if body_kind!='plain':
            mail=fixture.BytesParser(policy=fixture.policy.default).parsebytes(raw)
            html='<p>The warranty excludes onsite repair.</p><p>Please clarify the requested scope.</p>'
            if body_kind=='html':mail.set_content(html,subtype='html')
            else:mail.add_alternative(html,subtype='html')
            raw=mail.as_bytes()
        state.inbox[b'10']=raw
        assert flow.mailbox.poll_run(flow,run)['status']=='recorded'
        response['choices'][0]['message']['content']=json.dumps({'decision':'terms_changed','position_id':None,'source_slots':[0],'draft':[]})
        result=runs.step(cid,sid,run)
        assert result['status']=='needs_recheck',runs.view(cid,sid)['runs'][0]['reason']
        assert len(sends)==2
        packet=json.loads(sends[1]['messages'][-1]['content'].rsplit('\n',1)[1])
        assert len(packet['original_replies'])==len(packet['prior_outgoing_messages'])==1
        assert packet['fresh_reply_ids']==[packet['original_replies'][0]['id']]
        assert 'fixture-account' not in json.dumps(sends)
        assert 'private-test-only' not in json.dumps(sends)
        assert not repo.latest_quotations(cid)


def test_manual_source_cannot_enter_prospective_mail_thread_permission(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,response=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        approval(repo,flow,actor,cid,sid,run)
        flow.process_event(cid,event_id='not-a-mail-receipt',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Private manually inserted source; never sent to the model.'})
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    assert sends==[] and not repo.database.fetch_all('SELECT * FROM outbox')


def test_saved_snapshot_permission_does_not_expand_to_new_sources(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,response=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        approval(repo,flow,actor,cid,sid,run,scope='saved_snapshot')
        flow.process_event(cid,event_id='new-source-after-snapshot',event_type='supplier_reply',payload={'supplier_id':sid,'body':'A new source is outside the frozen snapshot.'})
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    assert not sends


def test_changed_instruction_version_needs_fresh_consent_without_resetting_original_limits(client,monkeypatch,tmp_path):
    import saqr.language.engagement as language
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,_=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        with monkeypatch.context() as old:
            old.setattr(language,'VERSION','engagement-source-bound-dialogue-v2')
            permit=approval(repo,flow,actor,cid,sid,run)
        original=repo.database.fetch_one('SELECT * FROM engagement_processing_permissions WHERE id=?',(permit['id'],))
        before=repo.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(run,))['plan_json']
        runs=EngagementRuns(flow)
        assert runs.step(cid,sid,run)['status']=='escalated'
        assert not sends
        status=ProviderDataPermissions(repo).engagement_view(repo.database.fetch_one('SELECT * FROM engagement_runs WHERE id=?',(run,)),model.binding_id)[0]
        assert status['status']=='blocked' and 'instructions changed' in status['reason']
        row=runs.view(cid,sid)['runs'][0]
        paused=runs.control(cid,sid,run,EngagementControl(expected_version=row['version'],action='pause',reason='Review current instruction source/use scope'))['runs'][0]
        payload=EngagementProcessingInput.model_validate({**read_json(original['approval_json']),'request_key':'ai-thread-current-instructions'})
        fresh=ProviderDataPermissions(repo).approve_engagement(cid,sid,run,payload,provider_binding=model.binding_id,approved_by=actor)
        assert fresh['id']!=permit['id']
        runs.control(cid,sid,run,EngagementControl(expected_version=paused['version'],action='resume',reason='Explicitly continue under the current reviewed source/use scope'))
        assert runs.step(cid,sid,run)['status']=='waiting'
    assert len(sends)==1 and runs.view(cid,sid)['runs'][0]['model_calls']==2
    assert repo.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(run,))['plan_json']==before
    assert repo.database.fetch_one('SELECT * FROM engagement_processing_permissions WHERE id=?',(permit['id'],))==original


@pytest.mark.parametrize('change',['revoked','expired','service_changed','owner_revoked'])
def test_current_processing_permission_is_rechecked_before_dispatch(client,monkeypatch,tmp_path,change):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,_=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        permission=approval(repo,flow,actor,cid,sid,run)
        if change=='revoked':ProviderDataPermissions(repo).revoke_engagement(permission['id'],actor)
        elif change=='expired':
            import saqr.controls.provider_data as module
            class Clock(datetime):
                @classmethod
                def now(cls,tz=None):return datetime.now(UTC)+timedelta(minutes=20)
            monkeypatch.setattr(module,'datetime',Clock)
        elif change=='service_changed':model.binding_id='f'*64
        else:client.app.state.access.remove_role(actor,'data_owner')
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    assert not sends and not repo.database.fetch_all('SELECT * FROM outbox')


def test_prior_outgoing_edit_is_outside_prospective_processing_scope(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,template,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,_=gateway(repo,monkeypatch);flow.model=model
    with acting_as(actor):
        approval(repo,flow,actor,cid,sid,run)
        runs=EngagementRuns(flow);runs.step(cid,sid,run);deliver_pending(repo,flow.mailbox)
        outgoing=repo.database.fetch_one('SELECT * FROM outbox WHERE case_id=?',(cid,))
        state.inbox[b'10']=fixture.reply(template,reference=outgoing['provider_id'])
        assert flow.mailbox.poll_run(flow,run)['status']=='recorded'
        repo.database.execute("UPDATE messages SET body='Unapproved private source inserted into prior outgoing history' WHERE case_id=? AND direction='outbound'",(cid,))
        assert runs.step(cid,sid,run)['status']=='escalated'
    assert len(sends)==1


def test_malformed_returned_response_stays_charged_and_failed(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,_,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    model,sends,response=gateway(repo,monkeypatch);flow.model=model
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):monkeypatch.setenv(key,'1')
    response['choices'][0]['message']['content']=json.dumps({'decision':'send','position_id':'not-approved','source_slots':[]})
    with acting_as(actor):
        approval(repo,flow,actor,cid,sid,run)
        runs=EngagementRuns(flow)
        assert runs.step(cid,sid,run)['status']=='escalated'
        view=runs.view(cid,sid)['runs'][0]
    assert len(sends)==1 and view['known_cost_aed']=='0.000013'
    assert repo.database.fetch_one("SELECT m.status,b.charged_aed FROM model_calls m JOIN budget_reservations b ON b.id=m.budget_reservation_id WHERE m.case_id=?",(cid,))=={'status':'failed','charged_aed':'0.000013'}
    assert not repo.database.fetch_all('SELECT * FROM outbox')


def test_native_processing_approval_and_revocation_are_scoped_and_execute_nothing(client):
    _,repo,actor,cid,sid,run,_,_,_=seed(client)
    base=f'/api/cases/{cid}/engage/{sid}/runs'
    preview=client.get(base)
    assert preview.status_code==200,preview.text
    view=preview.json();assert view['can_approve_data']
    assert 'fixture-account' not in preview.text and 'SAQR_TEST_MAIL_PASSWORD' not in preview.text
    row=view['runs'][0]
    payload=dict(request_key='api-source-use',expected_plan_digest=row['plan_digest'],expected_provider_binding=view['model']['binding'],scope='approved_mailbox_thread',expires_at=(datetime.now(UTC)+timedelta(minutes=10)).isoformat(),reason='Fictional provider terms and exact native thread source/use permission reviewed for this API test.',terms_and_source_rights_confirmed=True)
    saved=client.post(base+f'/{run}/processing-permission',json=payload)
    assert saved.status_code==201,saved.text
    assert client.post(base+f'/{run}/processing-permission',json=payload).json()==saved.json()
    assert client.get(base).json()['runs'][0]['processing_permissions'][0]['status']=='current'
    bad=client.post(base+f'/{run}/processing-permission',json={**payload,'request_key':'mismatch','expected_plan_digest':'f'*64})
    assert bad.status_code in {400,403,409},bad.text
    assert client.post(base+f'/{run}/processing-permissions/{saved.json()["id"]}/revoke',json={}).status_code==200
    assert client.get(base).json()['runs'][0]['processing_permissions'][0]['status']=='blocked'
    assert not repo.database.fetch_all('SELECT * FROM model_calls') and not repo.database.fetch_all('SELECT * FROM outbox')

"""Offline native mandates, exact-message selection, outbox and recovery."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest

from conftest import create_case
from saqr.contracts.engagement import EngagementControl, EngagementMandate, NON_COMMITMENT
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import read_json
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns, material_context
from saqr.workflows.outbox import deliver_pending


def selection(decision='send', position='ask', slots=()):
    return {'decision': decision, 'position_id': position, 'source_slots': list(slots)}


def setup(repository, app_paths, response=None, *, plan_overrides=None):
    cid = create_case(repository)
    case = repository.require_case(cid)
    repository.revise_authority(cid, {**case['mandate'], 'allowed_actions': [*case['mandate']['allowed_actions'], 'compare_offers']}, case['completion'], 'Fixture permits current comparison rechecks', 1)
    sid = repository.add_supplier(cid, name='Fixture Supplier', website=None, data_label='development_fixture')
    replay = ReplayModelService({'clarification': response or selection()})
    mailbox = SandboxMailbox(app_paths['mailbox'])
    flow = CaseFlow(repository, model=replay, mailbox=mailbox)
    runs = EngagementRuns(flow)
    payload = dict(request_key='approved-one', mode='negotiation', recipient='fixture@example.test',
                   objective='Request a documented offer and then clarification without commitments',
                   deadline=(datetime.now(UTC) + timedelta(hours=1)).isoformat(), max_turns=3, max_model_calls=5,
                   max_cost_aed='0', follow_up_after_minutes=60,
                   positions=[dict(id='ask', action='clarify_terms', purpose='Request an offer', subject='Offer request', body=NON_COMMITMENT + '\n\nPlease send a complete offer.'),
                              dict(id='revise', action='request_revision', purpose='Request better documented terms', subject='Revision request', body=NON_COMMITMENT + '\n\nCan you submit a revised offer?')],
                   approved_context=repository.context_fingerprint(cid, sid), exact_recipient_and_wording_approved=True)
    payload.update(plan_overrides or {})
    ident = runs.start(cid, sid, payload)['id']
    return runs, flow, cid, sid, ident, payload, replay


def current(runs, cid, sid):
    return runs.view(cid, sid)['runs'][0]


def test_finite_exact_message_flow_and_source_bound_reply(repository, app_paths):
    runs, flow, cid, sid, ident, payload, replay = setup(repository, app_paths)
    assert runs.start(cid, sid, payload) == {'id': ident, 'duplicate': True}
    first = runs.step(cid, sid, ident)
    assert first['status'] == 'waiting', current(runs, cid, sid)
    staged = repository.database.fetch_one('SELECT * FROM outbox')
    wire = read_json(staged['payload_json'])
    assert wire['to'] == payload['recipient']
    assert wire['body'] == payload['positions'][0]['body']
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'sent'
    assert runs.step(cid, sid, ident)['status'] == 'waiting'
    flow.process_event(cid, event_id='reply-1', event_type='supplier_reply', payload={'supplier_id': sid, 'body': 'Thank you. Can you clarify the requested scope?'})
    replay.responses['clarification'] = selection(position='revise', slots=[1])
    result = runs.step(cid, sid, ident)
    assert result['status'] == 'waiting', current(runs, cid, sid)
    second = current(runs, cid, sid)['turns'][1]
    assert second['source'][1]['excerpt'] == 'Can you clarify the requested scope?'
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'sent'
    assert len(list(app_paths['mailbox'].glob('*.json'))) == 2
    assert len(repository.database.fetch_all('SELECT * FROM interventions')) == 2
    assert repository.require_case(cid)['active_requirement_version'] == 1
    assert not repository.latest_quotations(cid)
    assert not repository.database.fetch_all("SELECT * FROM actions WHERE action_type IN ('purchase','award','payment','sign_contract','change_requirement')")
    call = repository.database.fetch_all('SELECT * FROM model_calls')
    assert len(call) == 2 and all(r['provider'] == 'development_replay' for r in call)


def test_ai_limit_keeps_bounded_monitoring_and_escalates_a_new_reply_without_another_call(repository,app_paths,monkeypatch):
    runs,flow,cid,sid,old,payload,replay=setup(repository,app_paths,selection('wait',None))
    runs.control(cid,sid,old,EngagementControl(expected_version=current(runs,cid,sid)['version'],action='stop',reason='Replace the unused fixture with a single-call approval'))
    payload.update(request_key='one-ai-call',max_model_calls=1,follow_up_after_minutes=1)
    ident=runs.start(cid,sid,payload)['id']
    assert runs.step(cid,sid,ident)['status']=='waiting'
    import saqr.workflows.engagement as module
    original=module.now;monkeypatch.setattr(module,'now',lambda:original()+timedelta(seconds=61))
    assert runs.step(cid,sid,ident)['status']=='waiting'
    assert current(runs,cid,sid)['status']=='waiting'
    flow.process_event(cid,event_id='late-within-mail-window',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Please clarify the scope.'})
    assert runs.step(cid,sid,ident)['status']=='escalated'
    assert len(repository.database.fetch_all('SELECT * FROM model_calls'))==1
    assert not repository.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('bad', [selection(position='invented'), selection(slots=[99]), selection(slots=[0,0]),
                                  selection('terms_changed', None), selection('complete', 'ask')])
def test_invalid_or_unapproved_model_selection_never_stages(repository, app_paths, bad):
    runs, _, cid, sid, ident, _, _ = setup(repository, app_paths, bad)
    assert runs.step(cid, sid, ident)['status'] == 'escalated'
    assert not repository.database.fetch_all('SELECT * FROM outbox')
    row = current(runs, cid, sid)
    assert row['model_calls'] == 1 and row['turns'][0]['status'] == 'failed'
    assert runs.step(cid, sid, ident)['status'] == 'escalated'
    assert len(repository.database.fetch_all('SELECT * FROM model_calls')) == 1


def test_changed_terms_need_original_review_and_current_qualification_comparison(repository, app_paths):
    runs, flow, cid, sid, ident, _, replay = setup(repository, app_paths)
    assert runs.step(cid, sid, ident)['status'] == 'waiting'
    deliver_pending(repository, flow.mailbox)
    flow.process_event(cid, event_id='revised-price', event_type='supplier_reply', payload={'supplier_id': sid, 'body': 'The revised price is AED 25 per item.'})
    replay.responses['clarification'] = selection('terms_changed', None, [0])
    assert runs.step(cid, sid, ident)['status'] == 'needs_recheck'
    row = current(runs, cid, sid)
    with pytest.raises(ValueError,match='pausing cannot clear'):
        runs.control(cid,sid,ident,EngagementControl(expected_version=row['version'],action='pause',reason='Attempt to bypass the current changed-term recheck'))
    command = EngagementControl(expected_version=row['version'], action='recheck', reason='Reviewed original supplier terms', approve_current_context=True)
    with pytest.raises(ValueError, match='Review the original replies'):
        runs.control(cid, sid, ident, command)
    # This fixture intentionally confirms no extracted new price. It remains unknown.
    repository.database.execute("UPDATE messages SET status='reviewed' WHERE direction='inbound' AND case_id=?", (cid,))
    checked = runs.control(cid, sid, ident, command)['runs'][0]
    assert checked['status'] == 'paused'
    package = repository.database.fetch_one('SELECT * FROM decision_packages WHERE case_id=? ORDER BY rowid DESC LIMIT 1', (cid,))
    assert package and package['context_fingerprint'] == repository.context_fingerprint(cid)
    supplier = repository.require_supplier(cid, sid)
    assert supplier['qualification_fingerprint'] == repository.context_fingerprint(cid)
    assert checked['model_calls'] == 2
    assert checked['material_context'] == material_context(repository, cid, sid)
    assert len(repository.database.fetch_all('SELECT * FROM outbox')) == 1
    # Explicit resume may pursue the next already-approved position using the
    # reviewed reply as context; retaining the original is not a new reply.
    resumed=runs.control(cid,sid,ident,EngagementControl(expected_version=checked['version'],action='resume',reason='Continue the original finite negotiation after current recheck'))['runs'][0]
    assert resumed['status']=='queued'
    replay.responses['clarification']=selection(position='revise',slots=[0])
    assert runs.step(cid,sid,ident)['status']=='waiting'
    turn=repository.database.fetch_one('SELECT request_json,context_json FROM engagement_turns WHERE run_id=? ORDER BY ordinal DESC LIMIT 1',(ident,))
    request=read_json(turn['request_json']);context=read_json(turn['context_json'])
    assert context['new_inbound_ids']==[] and context['inbound'][0]['status']=='reviewed'
    assert 'new or still-unreviewed reply' in request['prompt']
    assert 'reviewed historical replies remain context' in request['prompt']
    assert deliver_pending(repository,flow.mailbox)[0]['status']=='sent'
    assert current(runs,cid,sid)['model_calls']==3
    assert not repository.latest_quotations(cid)
    # Another actual revision is still new material and cannot inherit the
    # preceding source review or authorize a third message.
    flow.process_event(cid,event_id='another-revision',event_type='supplier_reply',payload={'supplier_id':sid,'body':'The delivery is now 90 days.'})
    replay.responses['clarification']=selection('terms_changed',None,[0])
    assert runs.step(cid,sid,ident)['status']=='needs_recheck'
    assert len(repository.database.fetch_all('SELECT * FROM outbox'))==2


def test_ordinary_pause_resume_waits_instead_of_sending_an_unused_revision(repository,app_paths):
    runs,flow,cid,sid,ident,plan,replay=setup(repository,app_paths)
    original_plan=repository.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(ident,))['plan_json']
    runs.step(cid,sid,ident);deliver_pending(repository,flow.mailbox)
    row=current(runs,cid,sid)
    paused=runs.control(cid,sid,ident,EngagementControl(expected_version=row['version'],action='pause',reason='Temporarily pause the existing supplier wait'))['runs'][0]
    resumed=runs.control(cid,sid,ident,EngagementControl(expected_version=paused['version'],action='resume',reason='Resume the original supplier wait'))['runs'][0]
    assert resumed['status']=='waiting'
    replay.responses['clarification']=selection(position='revise')
    assert runs.step(cid,sid,ident)['status']=='waiting'
    assert current(runs,cid,sid)['model_calls']==1
    assert len(repository.database.fetch_all('SELECT * FROM outbox'))==1
    assert repository.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(ident,))['plan_json']==original_plan


def follow_up_plan():
    return {'deadline':(datetime.now(UTC)+timedelta(hours=2)).isoformat(),'positions':[
        dict(id='ask',action='clarify_terms',purpose='Request the original offer',subject='Offer request',body=NON_COMMITMENT+'\n\nPlease send a complete offer.'),
        dict(id='follow',action='follow_up',purpose='Follow up after the approved wait',subject='Offer follow-up',body=NON_COMMITMENT+'\n\nPlease reply to the original offer request.')
    ]}


def test_follow_up_wait_uses_original_submission_not_pause_resume_state_time(repository,app_paths,monkeypatch):
    import saqr.workflows.engagement as module
    runs,flow,cid,sid,ident,plan,replay=setup(repository,app_paths,plan_overrides=follow_up_plan())
    original_plan=repository.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(ident,))['plan_json']
    runs.step(cid,sid,ident);deliver_pending(repository,flow.mailbox)
    original=repository.database.fetch_one("SELECT sent_at FROM messages WHERE direction='outbound'")['sent_at']
    submitted=datetime.fromisoformat(original);clock=[submitted+timedelta(minutes=30)]
    monkeypatch.setattr(module,'now',lambda:clock[0]);monkeypatch.setattr(module,'utc_now',lambda:clock[0].isoformat())
    row=current(runs,cid,sid)
    paused=runs.control(cid,sid,ident,EngagementControl(expected_version=row['version'],action='pause',reason='Pause halfway through the original response wait'))['runs'][0]
    runs.control(cid,sid,ident,EngagementControl(expected_version=paused['version'],action='resume',reason='Keep the original response wait and limits'))
    replay.responses['clarification']=selection(position='follow')
    clock[0]=submitted+timedelta(minutes=59)
    assert runs.step(cid,sid,ident)['status']=='waiting' and current(runs,cid,sid)['model_calls']==1
    clock[0]=submitted+timedelta(minutes=61)
    assert runs.step(cid,sid,ident)['status']=='waiting'
    assert current(runs,cid,sid)['model_calls']==2
    assert len(repository.database.fetch_all('SELECT * FROM outbox'))==2
    request=read_json(repository.database.fetch_one('SELECT request_json FROM engagement_turns WHERE run_id=? ORDER BY ordinal DESC LIMIT 1',(ident,))['request_json'])
    assert '"follow_up_only":true' in request['prompt']
    assert repository.database.fetch_one("SELECT sent_at FROM messages WHERE direction='outbound' ORDER BY rowid LIMIT 1")['sent_at']==original
    assert repository.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(ident,))['plan_json']==original_plan


def test_unknown_original_submission_time_never_invents_a_follow_up_anchor(repository,app_paths,monkeypatch):
    runs,flow,cid,sid,ident,_,_=setup(repository,app_paths,plan_overrides=follow_up_plan())
    original_send=flow.mailbox.send
    monkeypatch.setattr(flow.mailbox,'send',lambda **kwargs:{**original_send(**kwargs),'sent_at':None})
    runs.step(cid,sid,ident);deliver_pending(repository,flow.mailbox)
    assert repository.database.fetch_one("SELECT sent_at FROM messages WHERE direction='outbound'")['sent_at'] is None
    assert runs.step(cid,sid,ident)['status']=='escalated'
    assert 'submission time is unknown' in current(runs,cid,sid)['reason']
    assert current(runs,cid,sid)['model_calls']==1 and len(repository.database.fetch_all('SELECT * FROM outbox'))==1


def test_question_only_output_cannot_bypass_unsolicited_follow_up_authority(repository,app_paths,monkeypatch):
    import saqr.workflows.engagement as module
    plan={**follow_up_plan(),'allow_source_questions':True,'question_topics':['scope']}
    runs,flow,cid,sid,ident,_,replay=setup(repository,app_paths,plan_overrides=plan)
    runs.step(cid,sid,ident);deliver_pending(repository,flow.mailbox)
    submitted=datetime.fromisoformat(repository.database.fetch_one("SELECT sent_at FROM messages WHERE direction='outbound'")['sent_at'])
    flow.process_event(cid,event_id='scope-acknowledgement',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Please clarify the requested scope.'})
    replay.responses['clarification']=selection('wait',None,[0]);runs.step(cid,sid,ident)
    monkeypatch.setattr(module,'now',lambda:submitted+timedelta(minutes=61))
    replay.responses['clarification']={**selection('send',None,[0]),'draft':[dict(kind='question',source_slot=0,topic='scope',question='explain')]}
    assert runs.step(cid,sid,ident)['status']=='escalated'
    assert 'follow-up position' in current(runs,cid,sid)['reason']
    assert current(runs,cid,sid)['model_calls']==3 and len(repository.database.fetch_all('SELECT * FROM outbox'))==1


def test_pause_takeover_late_output_and_pending_dispatch_are_fenced(repository, app_paths):
    runs, flow, cid, sid, ident, _, replay = setup(repository, app_paths)
    complete = replay.complete
    def pause_during_call(request):
        row = current(runs, cid, sid)
        runs.control(cid, sid, ident, EngagementControl(expected_version=row['version'], action='pause', reason='Buyer paused during planning'))
        return complete(request)
    replay.complete = pause_during_call
    assert runs.step(cid, sid, ident)['status'] == 'paused'
    row = current(runs, cid, sid)
    assert row['status'] == 'paused' and not repository.database.fetch_all('SELECT * FROM outbox')
    assert row['model_calls'] == 1
    runs.control(cid, sid, ident, EngagementControl(expected_version=row['version'], action='take_over', reason='Buyer will reply personally'))
    assert runs.step(cid, sid, ident)['status'] == 'taken_over'


def test_uncertain_delivery_retains_original_intent_and_no_retry(repository, app_paths):
    runs, flow, cid, sid, ident, _, _ = setup(repository, app_paths)
    result = runs.step(cid, sid, ident)
    flow.mailbox.uncertain_intent_keys.add(result['turn_id'])
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'uncertain'
    assert runs.step(cid, sid, ident)['status'] == 'escalated'
    assert deliver_pending(repository, flow.mailbox) == []
    row = repository.database.fetch_one('SELECT * FROM outbox')
    assert row['attempt_count'] == 1 and row['uncertain'] == 1


def test_pause_holds_pending_intent_and_resume_dispatches_it_once(repository, app_paths):
    runs, flow, cid, sid, ident, _, _ = setup(repository, app_paths)
    assert runs.step(cid, sid, ident)['status'] == 'waiting'
    row = current(runs, cid, sid)
    runs.control(cid, sid, ident, EngagementControl(expected_version=row['version'], action='pause', reason='Hold the original unsent turn'))
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'held'
    saved = repository.database.fetch_one('SELECT * FROM outbox')
    assert saved['status'] == 'pending' and saved['attempt_count'] == 0
    row = current(runs, cid, sid)
    runs.control(cid, sid, ident, EngagementControl(expected_version=row['version'], action='resume', reason='Resume the original unsent turn'))
    # Resuming retains the original intent and consumes no second language call.
    assert runs.step(cid, sid, ident)['status'] == 'waiting'
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'sent'
    assert deliver_pending(repository, flow.mailbox) == []
    assert current(runs, cid, sid)['model_calls'] == 1


def test_deadline_and_material_change_cancel_stale_dispatch(repository, app_paths, monkeypatch):
    runs, flow, cid, sid, ident, payload, _ = setup(repository, app_paths)
    assert runs.step(cid, sid, ident)['status'] == 'waiting'
    import saqr.workflows.engagement as module
    monkeypatch.setattr(module, 'now', lambda: datetime.fromisoformat(payload['deadline']) + timedelta(seconds=1))
    assert deliver_pending(repository, flow.mailbox)[0]['status'] == 'cancelled'
    assert runs.step(cid, sid, ident)['status'] == 'expired'
    assert not list(app_paths['mailbox'].glob('*.json'))


def test_concurrent_steps_claim_only_one_model_call(repository, app_paths):
    runs, _, cid, sid, ident, _, _ = setup(repository, app_paths)
    with ThreadPoolExecutor(2) as pool:
        outcomes = list(pool.map(lambda _: runs.step(cid, sid, ident), range(2)))
    assert {r['status'] for r in outcomes} <= {'waiting','planning'}
    assert current(runs, cid, sid)['model_calls'] == 1
    assert len(repository.database.fetch_all('SELECT * FROM model_calls')) == 1
    assert len(repository.database.fetch_all('SELECT * FROM outbox')) == 1


def test_interrupted_planning_is_not_implicitly_reopened(repository, app_paths):
    runs, _, cid, sid, ident, _, _ = setup(repository, app_paths)
    repository.database.execute("UPDATE engagement_runs SET status='planning',lease_token='lost',lease_until='2000-01-01T00:00:00+00:00',model_calls=1 WHERE id=?", (ident,))
    assert runs.step(cid, sid, ident)['status'] == 'escalated'
    assert not repository.database.fetch_all('SELECT * FROM model_calls')


def test_complete_reply_over_source_bound_escalates_without_truncation_or_new_call(repository, app_paths):
    runs, flow, cid, sid, ident, _, _ = setup(repository, app_paths)
    runs.step(cid, sid, ident)
    deliver_pending(repository, flow.mailbox)
    complete = '\n'.join('Complete fixture clause ' + str(i) for i in range(501))
    flow.process_event(cid, event_id='large-complete-reply', event_type='supplier_reply', payload={'supplier_id':sid,'body':complete})
    assert runs.step(cid, sid, ident)['status'] == 'escalated'
    row = current(runs, cid, sid)
    assert '500 source-block' in row['reason'] and row['model_calls'] == 1
    assert repository.database.fetch_one("SELECT body FROM messages WHERE dedupe_key='large-complete-reply'")['body'] == complete


def test_contract_rejects_unreviewed_recipient_wording_and_implicit_times(repository, app_paths):
    _, _, _, _, _, payload, _ = setup(repository, app_paths)
    for change in ({'recipient':'a@example.test,b@example.test'}, {'deadline':1234567890}, {'exact_recipient_and_wording_approved':1}):
        with pytest.raises(ValueError):
            EngagementMandate.model_validate({**payload, **change})
    payload['positions'][0]['body'] = 'I accept your offer.'
    with pytest.raises(ValueError, match='mandatory request-only'):
        EngagementMandate.model_validate(payload)


def native_run(client, repository, app_paths):
    runs, _, cid, sid, ident, payload, replay = setup(repository, app_paths)
    row = current(runs, cid, sid)
    runs.control(cid, sid, ident, EngagementControl(expected_version=row['version'], action='stop', reason='End fixture-only setup before native buyer approval'))
    access = client.app.state.access
    actor = access.ensure_development_principal().id
    access.grant_case(actor, cid, 'owner', granted_by=actor)
    client.app.state.flow.model = replay
    base = f'/api/cases/{cid}/engage/{sid}/runs'
    payload['request_key'] = 'native-approved-run'
    payload['approved_context'] = client.get(base).json()['context_fingerprint']
    started = client.post(base, json=payload)
    assert started.status_code == 201, started.text
    return base, started.json()['id'], actor, replay, cid


def test_native_actor_case_downgrade_blocks_work_before_model(client, repository, app_paths):
    base, ident, actor, _, cid = native_run(client, repository, app_paths)
    client.app.state.access.grant_case(actor, cid, 'operate', granted_by=actor)
    before = repository.database.fetch_one('SELECT model_calls FROM engagement_runs WHERE id=?', (ident,))['model_calls']
    response = client.post(base + '/' + ident + '/step')
    assert response.status_code == 403
    assert repository.database.fetch_one('SELECT model_calls FROM engagement_runs WHERE id=?', (ident,))['model_calls'] == before == 0
    assert not repository.database.fetch_all('SELECT * FROM outbox')


def test_native_late_case_revocation_withholds_output_and_preserves_attempt(client, repository, app_paths):
    base, ident, actor, replay, cid = native_run(client, repository, app_paths)
    original = replay.complete
    def revoked(request):
        response = original(request)
        client.app.state.access.revoke_case(actor, cid)
        return response
    replay.complete = revoked
    response = client.post(base + '/' + ident + '/step')
    assert response.status_code == 403
    assert 'turn_id' not in response.json()
    assert not repository.database.fetch_all('SELECT * FROM outbox')
    row = repository.database.fetch_one('SELECT * FROM engagement_runs WHERE id=?', (ident,))
    assert row['model_calls'] == 1 and row['status'] == 'escalated'


def test_existing_worker_progresses_finite_engagement_without_inbox_step(repository,app_paths):
    from saqr.worker import run_once
    runs,flow,cid,sid,ident,plan,replay=setup(repository,app_paths)
    first=run_once(flow=flow)
    assert first['engagement_advanced']==[{'run_id':ident,'status':'waiting','turn_id':current(runs,cid,sid)['turns'][0]['id']}]
    assert current(runs,cid,sid)['model_calls']==1
    second=run_once(flow=flow)
    assert len(second['delivered'])==1 and second['delivered'][0]['status']=='sent'
    assert current(runs,cid,sid)['model_calls']==1
    paused=runs.control(cid,sid,ident,EngagementControl(expected_version=current(runs,cid,sid)['version'],action='pause',reason='Buyer temporarily pauses the automatic worker'))['runs'][0]
    flow.process_event(cid,event_id='worker-reply',event_type='supplier_reply',payload={'supplier_id':sid,'body':'Please clarify the requested scope.'})
    assert run_once(flow=flow)['engagement_advanced']==[]
    assert current(runs,cid,sid)['model_calls']==1
    replay.responses['clarification']=selection(position='revise',slots=[0])
    runs.control(cid,sid,ident,EngagementControl(expected_version=paused['version'],action='resume',reason='Explicitly continue the original automatic worker scope'))
    assert run_once(flow=flow)['engagement_advanced'][0]['status']=='waiting'
    assert current(runs,cid,sid)['model_calls']==2
    pending=repository.database.fetch_one("SELECT id FROM outbox WHERE status='pending'")
    assert pending
    runs.control(cid,sid,ident,EngagementControl(expected_version=current(runs,cid,sid)['version'],action='take_over',reason='Buyer takes over before the pending second request can leave'))
    final=run_once(flow=flow)
    assert final['engagement_advanced']==[] and final['delivered']==[]
    boxes=repository.database.fetch_all('SELECT status,attempt_count FROM outbox ORDER BY rowid')
    assert boxes==[{'status':'sent','attempt_count':1},{'status':'cancelled','attempt_count':0}]
    assert current(runs,cid,sid)['model_calls']==2

"""Native account/source/use approvals and finite shared operating controls."""
from datetime import UTC, datetime, timedelta
from copy import deepcopy

import pytest

from conftest import create_case
from saqr.contracts.mailbox import MailboxProfile, MailboxRelease, MailboxRunPermission
from saqr.contracts.schemas import OperatingConfigInput
from saqr.controls.mailbox import MailboxPermissions
from saqr.controls.operations import acting_as
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import json_digest
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns
from saqr.contracts.engagement import NON_COMMITMENT

PROFILE=dict(smtp_host='smtp.example.test',smtp_port=587,smtp_tls='starttls',imap_host='imap.example.test',
    sender='buyer@example.test',username='fixture-account',password_env='SAQR_MAILBOX_TEST_PASSWORD',
    inbox_folder='INBOX',sent_folder='Sent Mail',send_cost_aed='0.02',read_cost_aed='0.01')


def seed(client, *, operations=5, ceiling='0.10', profile=None):
    repo=client.app.state.repository
    actor=client.app.state.access.ensure_development_principal().id
    settings=client.app.state.settings
    settings.ensure_initial_config(actor)
    cid=create_case(repo)
    case=repo.require_case(cid)
    repo.revise_authority(cid,{**case['mandate'],'operating_budget':'1','allowed_actions':[*case['mandate']['allowed_actions'],'compare_offers']},case['completion'],'Fixture finite mail cost allowance',1)
    sid=repo.add_supplier(cid,name='Mail Fixture Supplier',website=None,data_label='development_fixture')
    client.app.state.access.grant_case(actor,cid,'owner',granted_by=actor)
    flow=CaseFlow(repo,model=ReplayModelService({'clarification':{'decision':'send','position_id':'ask','source_slots':[]}}),mailbox=client.app.state.mailbox)
    with acting_as(actor):
        plan=dict(request_key='native-mail-run',mode='conversation',delivery_mode='approved_mailbox',recipient='supplier@example.test',objective='Ask for the complete supplier conditions',deadline=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),max_turns=3,max_model_calls=5,max_cost_aed='0.2',follow_up_after_minutes=60,
                  positions=[dict(id='ask',action='clarify_terms',purpose='Request a documented offer',subject='Offer request',body=NON_COMMITMENT+'\n\nPlease send a complete offer.')],approved_context=repo.context_fingerprint(cid,sid),exact_recipient_and_wording_approved=True)
        run=EngagementRuns(flow).start(cid,sid,plan)['id']
        permissions=MailboxPermissions(repo)
        value=MailboxProfile.model_validate(profile or PROFILE)
        release_payload=MailboxRelease(request_key='release-one',profile=value,expected_binding=json_digest(value.model_dump(mode='json')),
            expires_at=(datetime.now(UTC)+timedelta(hours=2)).isoformat(),reason='Fictional provider terms and account access reviewed for isolated test only.',terms_and_source_rights_confirmed=True)
        release=permissions.approve_release(release_payload,actor)
        active=settings.configurations(actor)[0]
        config=deepcopy(active['config'])
        config['integrations']['mailbox']={'provider':'smtp_imap','enabled':True,'profile':release_payload.profile.model_dump(mode='json'),'release_id':release['id']}
        draft=settings.create_draft(actor,OperatingConfigInput.model_validate(config),'Fictional transport control test; no credentials or real mail')
        validated=settings.validate(draft['id'],actor)
        assert validated['validation']['valid'],validated['validation']
        settings.activate(draft['id'],actor)
        plan_digest=repo.database.fetch_one('SELECT plan_digest FROM engagement_runs WHERE id=?',(run,))['plan_digest']
        grant=MailboxRunPermission(request_key='permission-one',expected_binding=release['profile_digest'],expected_plan_digest=plan_digest,
            expires_at=(datetime.now(UTC)+timedelta(minutes=30)).isoformat(),reason='Fictional exact recipient, complete disclosure messages and mail cost policy reviewed.',terms_and_source_rights_confirmed=True,max_operations=operations,max_cost_aed=ceiling)
        permission=permissions.approve_run(cid,sid,run,grant,actor)
    return permissions,repo,actor,cid,sid,run,release,permission,grant


def test_native_mail_approvals_execute_nothing_and_operation_settles_exactly(client):
    control,repo,actor,cid,sid,run,release,permission,grant=seed(client)
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    with acting_as(actor):
        assert control.approve_run(cid,sid,run,grant,actor)==permission
        operation,profile=control.begin(run,'poll')
        assert operation['reserved_aed']=='0.01'
        assert control.guard(operation['id'],operation['profile_digest'])['id']==operation['id']
        control.finish(operation['id'],{'status':'received','messages':[]})
    saved=repo.database.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(operation['id'],))
    assert saved['status']=='completed' and saved['charged_aed']=='0.01'
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(saved['budget_id'],))
    assert budget['status']=='settled' and budget['charged_aed']=='0.01'


def test_native_expiry_revocation_and_buyer_downgrade_fence_operations(client):
    control,repo,actor,cid,sid,run,release,permission,grant=seed(client)
    with acting_as(actor):
        operation,_=control.begin(run,'poll')
        control.revoke(permission['id'],actor,case_id=cid)
        with pytest.raises(PermissionError,match='case-bound permission'):
            control.guard(operation['id'],operation['profile_digest'])
        control.finish(operation['id'],{'status':'cancelled','reason':'Fixture permission withdrawn before transport'})
    assert repo.database.fetch_one('SELECT charged_aed FROM mailbox_operations WHERE id=?',(operation['id'],))['charged_aed']=='0'
    client.app.state.access.grant_case(actor,cid,'operate',granted_by=actor)
    with acting_as(actor),pytest.raises(PermissionError,match='approving buyer'):
        control.begin(run,'poll')
    assert len(repo.database.fetch_all('SELECT * FROM mailbox_operations'))==1


def test_original_operation_and_cost_ceilings_do_not_reset(client):
    control,repo,actor,cid,sid,run,release,permission,grant=seed(client,operations=2,ceiling='0.02')
    with acting_as(actor):
        for _ in range(2):
            operation,_=control.begin(run,'poll')
            control.finish(operation['id'],{'status':'received','messages':[]})
        with pytest.raises(ValueError,match='operation limit'):
            control.begin(run,'poll')
    assert [r['reserved_aed'] for r in repo.database.fetch_all('SELECT * FROM mailbox_operations')]==['0.01','0.01']


def test_uncertain_operation_keeps_full_budget_and_shared_capacity(client):
    control,repo,actor,cid,sid,run,release,permission,grant=seed(client)
    with acting_as(actor):
        flow=CaseFlow(repo,model=ReplayModelService({'clarification':{'decision':'send','position_id':'ask','source_slots':[]}}))
        EngagementRuns(flow).step(cid,sid,run)
        outbox=repo.database.fetch_one('SELECT id FROM outbox WHERE case_id=?',(cid,))
        operation,_=control.begin(run,'send',outbox_id=outbox['id'])
        assert operation['reserved_aed']=='0.03'
        control.finish(operation['id'],{'status':'uncertain','reason':'Fictional SMTP outcome unknown'})
        with pytest.raises(ValueError,match='uncertain mail operation'):
            control.begin(run,'poll')
    budget=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(operation['budget_id'],))
    capacity=repo.database.fetch_one('SELECT * FROM runtime_operations WHERE id=?',(operation['runtime_id'],))
    assert budget['status']=='uncertain' and budget['charged_aed']=='0.03'
    assert capacity['state']=='uncertain' and capacity['actual_units'] is None


def test_expired_release_cannot_validate_new_activation(client,monkeypatch):
    control,repo,actor,cid,sid,run,release,permission,grant=seed(client)
    import saqr.controls.mailbox as module
    monkeypatch.setattr(module,'now',lambda:datetime.now(UTC)+timedelta(days=1))
    settings=client.app.state.settings
    config=settings.configurations(actor)[0]['config']
    draft=settings.create_draft(actor,OperatingConfigInput.model_validate(config),'Check that an old release receipt grants no new activation')
    checked=settings.validate(draft['id'],actor)
    assert checked['validation']['valid'] is False
    assert 'P4 mailbox gate' in checked['validation']['errors'][0]

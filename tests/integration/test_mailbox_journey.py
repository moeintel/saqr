"""The concrete mail adapter through native mandates/outbox/source retention.

SMTP and IMAP clients are explicitly injected offline fixtures. These checks do
not establish credentials, account terms, real TLS service or supplier success.
"""
import importlib.util
from pathlib import Path
from datetime import timedelta

import pytest

from test_mailbox_controls import seed
from saqr.controls.operations import acting_as
from saqr.integrations.mailbox.configured import ConfiguredMailbox
from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import json_text, read_json
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.engagement import EngagementRuns
from saqr.workflows.outbox import deliver_pending, reconcile_uncertain
from saqr.contracts.engagement import EngagementControl, NON_COMMITMENT

spec=importlib.util.spec_from_file_location('offline_smtp_imap_fixture',Path(__file__).parents[1]/'unit/test_mailbox_transport.py')
fixture=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


def flow_with_transport(repo,monkeypatch,path, *, append_ok=True):
    template,state=fixture.transport(monkeypatch,append_ok=append_ok)
    def factory(profile,**callbacks):
        def smtp(*args,**kwargs):
            client=template.smtp_factory(*args,**kwargs)
            original=client.sendmail
            def submit(*params):
                # This write would fail if native dispatch held a SQLite lock
                # while calling SMTP. It mutates no business record.
                with repo.database.transaction(timeout=.1) as connection:
                    assert connection.execute('SELECT 1').fetchone()[0]==1
                return original(*params)
            client.sendmail=submit
            return client
        return SMTPIMAPMailbox(profile,**callbacks,smtp_factory=smtp,imap_factory=template.imap_factory,resolver=template.resolver)
    mailbox=ConfiguredMailbox(repo,path,adapter_factory=factory)
    replay=ReplayModelService({'clarification':{'decision':'send','position_id':'ask','source_slots':[]}})
    return CaseFlow(repo,model=replay,mailbox=mailbox),state,template,replay


def test_native_concrete_send_poll_original_and_duplicate_receipt(client,monkeypatch,tmp_path):
    control,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,template,replay=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    with acting_as(actor):
        first=EngagementRuns(flow).step(cid,sid,run)
        assert first['status']=='waiting'
        result=deliver_pending(repo,flow.mailbox)
        assert result[0]['status']=='sent',result
        outbox=repo.database.fetch_one('SELECT * FROM outbox WHERE case_id=?',(cid,))
        assert outbox['attempt_count']==1 and outbox['status']=='sent'
        assert len(state.sent)==1
        raw=fixture.reply(template,reference=outbox['provider_id'])
        state.inbox[b'10']=raw
        received=flow.mailbox.poll_run(flow,run)
        assert received['status']=='recorded'
        source=repo.database.fetch_one('SELECT * FROM mailbox_messages WHERE run_id=?',(run,))
        assert source['status']=='recorded' and source['original_rfc822']==raw
        parsed=read_json(source['parsed_json'])
        original_url=f'/api/cases/{cid}/engage/{sid}/runs/{run}/mail-sources/{source["id"]}/original'
        download=client.get(original_url)
        assert download.status_code==200 and download.content==raw
        assert 'attachment' in download.headers['content-disposition']
        assert download.headers['x-content-type-options']=='nosniff'
        current=client.get(f'/api/cases/{cid}/engage/{sid}/runs').json()
        assert current['case_id']==cid and current['supplier_id']==sid
        assert current['live_delivery_enabled'] is True
        assert current['runs'][0]['total_known_cost_aed']=='0.04'
        assert parsed['date_header'] is None
        inbound=repo.database.fetch_one('SELECT * FROM messages WHERE id=?',(source['native_message_id'],))
        assert inbound['body']==parsed['text'] and inbound['status']=='needs_review'
        assert not repo.latest_quotations(cid) and not repo.evidence(cid)
        assert flow.mailbox.poll_run(flow,run)['status']=='waiting'
        import saqr.integrations.mailbox.configured as module
        original=module.now
        monkeypatch.setattr(module,'now',lambda:original()+timedelta(seconds=61))
        assert flow.mailbox.poll_run(flow,run)['status']=='recorded'
        assert len(repo.database.fetch_all('SELECT * FROM mailbox_messages WHERE run_id=?',(run,)))==1
        assert len(repo.database.fetch_all("SELECT * FROM messages WHERE case_id=? AND direction='inbound'",(cid,)))==1
        replay.responses['clarification']={'decision':'terms_changed','position_id':None,'source_slots':[0]}
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='needs_recheck'
        assert len(state.sent)==1


def test_uncertain_smtp_is_not_resubmitted_or_silently_reconciled(client,monkeypatch,tmp_path):
    control,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox',append_ok=False)
    with acting_as(actor):
        EngagementRuns(flow).step(cid,sid,run)
        result=deliver_pending(repo,flow.mailbox)
        assert result[0]['status']=='uncertain'
        assert deliver_pending(repo,flow.mailbox)==[]
        assert reconcile_uncertain(repo,flow.mailbox)[0]['status']=='uncertain'
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    assert len(state.sent)==1
    operation=repo.database.fetch_one('SELECT * FROM mailbox_operations')
    assert operation['status']=='uncertain' and operation['reserved_aed']=='0.03'
    assert repo.database.fetch_one('SELECT status FROM budget_reservations WHERE id=?',(operation['budget_id'],))['status']=='uncertain'


def test_changed_outgoing_body_is_held_before_provider_or_budget_admission(client,monkeypatch,tmp_path):
    control,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    with acting_as(actor):
        EngagementRuns(flow).step(cid,sid,run)
        outgoing=repo.database.fetch_one('SELECT * FROM outbox WHERE case_id=?',(cid,))
        payload=read_json(outgoing['payload_json']);payload['body']='Unapproved disclosure'
        repo.database.execute('UPDATE outbox SET payload_json=? WHERE id=?',(json_text(payload),outgoing['id']))
        result=deliver_pending(repo,flow.mailbox)
        assert result[0]['status']=='held' and 'differs' in result[0]['reason']
    assert not state.sent and not repo.database.fetch_all('SELECT * FROM mailbox_operations')


def test_active_account_never_promotes_a_sandbox_mandate(client,monkeypatch,tmp_path):
    control,repo,actor,cid,sid,run,_,_,_=seed(client)
    flow,state,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox')
    with acting_as(actor):
        runs=EngagementRuns(flow)
        old=runs.view(cid,sid)['runs'][0]
        runs.control(cid,sid,run,EngagementControl(expected_version=old['version'],action='stop',reason='End the explicit fixture mail mandate'))
        plan={**old['mandate'],'request_key':'sandbox-only','delivery_mode':'sandbox','approved_context':repo.context_fingerprint(cid,sid)}
        ident=runs.start(cid,sid,plan)['id']
        assert runs.step(cid,sid,ident)['status']=='waiting'
        assert deliver_pending(repo,flow.mailbox)[0]['status']=='sent'
    assert not state.sent and not repo.database.fetch_all('SELECT * FROM mailbox_operations')
    assert len(list((tmp_path/'mailbox').glob('*.json')))==1


def test_configured_sandbox_concurrent_claim_loser_has_no_synthetic_receipt(client,repository,monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    case=client.post('/api/demo').json()
    client.app.state.flow.queue_message(case['id'],case['suppliers'][0]['id'],action_type='clarify_terms',subject='Terms',body='Please confirm applicable terms.')
    mailbox=client.app.state.mailbox
    original=mailbox.deliver
    selected=Barrier(2)
    def competing(repo,outbox_id):
        selected.wait(timeout=5)
        return original(repo,outbox_id)
    # Both workers select the same pending candidate before either may claim it.
    with monkeypatch.context() as patch:
        patch.setattr(mailbox,'deliver',competing)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:deliver_pending(repository,mailbox),range(2)))
    assert sum(map(len,results))==1
    box=repository.database.fetch_all('SELECT * FROM outbox WHERE case_id=?',(case['id'],))
    assert len(box)==1 and box[0]['status']=='sent' and box[0]['attempt_count']==1
    assert len(repository.database.fetch_all("SELECT id FROM messages WHERE case_id=? AND direction='outbound'",(case['id'],)))==1
    assert original(repository,box[0]['id']) is None
    assert deliver_pending(repository,mailbox)==[]

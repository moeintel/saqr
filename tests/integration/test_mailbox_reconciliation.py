"""Original submission recovery, with explicit fake mail clients and native ledgers."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import pytest

from test_mailbox_controls import seed,PROFILE
from test_mailbox_journey import flow_with_transport
from saqr.contracts.mailbox import MailboxReconcileInput
from saqr.contracts.engagement import EngagementControl
from saqr.controls.operations import acting_as
from saqr.storage.database import read_json
from saqr.workflows.engagement import EngagementRuns
from saqr.workflows.mailbox import MailboxOperations
from saqr.workflows.outbox import deliver_pending


def uncertain(client,monkeypatch,tmp_path,*,free_read=False):
    control,repo,actor,cid,sid,run,_,permit,_=seed(client,profile={**PROFILE,'read_cost_aed':'0'} if free_read else None)
    flow,state,_,_=flow_with_transport(repo,monkeypatch,tmp_path/'mailbox',append_ok=False)
    with acting_as(actor):
        EngagementRuns(flow).step(cid,sid,run)
        assert deliver_pending(repo,flow.mailbox)[0]['status']=='uncertain'
        assert EngagementRuns(flow).step(cid,sid,run)['status']=='escalated'
    parent=repo.database.fetch_one("SELECT * FROM mailbox_operations WHERE run_id=? AND kind='send'",(run,))
    version=repo.database.fetch_one('SELECT version FROM engagement_runs WHERE id=?',(run,))['version']
    payload=MailboxReconcileInput(request_key='read-original-once',expected_version=version,operation_id=parent['id'],reason='Operator explicitly reviews the exact original submission without resending it.')
    return control,repo,actor,cid,sid,run,permit,flow,state,parent,payload


def work(repo,flow):return MailboxOperations(repo,adapter_factory=flow.mailbox.adapter_factory)


def test_current_worker_exit_is_required_before_any_recovery_read(client,monkeypatch,tmp_path):
    _,repo,actor,_,_,run,_,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path)
    searches=len(state.searches)
    with acting_as(actor),pytest.raises(ValueError,match='worker has not exited'):
        work(repo,flow).reconcile(run,payload,actor)
    assert len(state.searches)==searches and len(state.sent)==1
    assert len(repo.database.fetch_all('SELECT * FROM mailbox_operations'))==1
    assert repo.database.fetch_one('SELECT state FROM runtime_operations WHERE id=?',(parent['runtime_id'],))['state']=='uncertain'


def test_exact_copy_confirms_submission_without_resend_or_invented_charge(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path,free_read=True)
    original_receipt=parent['receipt_json']
    deadline=read_json(repo.database.fetch_one('SELECT plan_json FROM engagement_runs WHERE id=?',(run,))['plan_json'])['deadline']
    state.copies[b'10']=state.sent[0][2]
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    client.app.state.mailbox=flow.mailbox
    url=f'/api/cases/{cid}/engage/{sid}/runs/{run}/reconcile'
    response=client.post(url,json=payload.model_dump(mode='json'))
    assert response.status_code==200,response.text
    assert response.json()['submission_status']=='sent'
    count=len(state.searches)
    assert client.post(url,json=payload.model_dump(mode='json')).json()==response.json()
    assert len(state.searches)==count and len(state.sent)==1
    operations=repo.database.fetch_all('SELECT * FROM mailbox_operations ORDER BY rowid')
    assert len(operations)==2
    original,lookup=operations
    assert original['receipt_json']==original_receipt and original['status']=='uncertain' and original['charged_aed'] is None
    assert original['resolution_operation_id']==lookup['id'] and lookup['charged_aed']=='0'
    budget=repo.database.fetch_one('SELECT status,charged_aed FROM budget_reservations WHERE id=?',(original['budget_id'],))
    assert budget=={'status':'uncertain','charged_aed':'0.02'}
    assert repo.database.fetch_one('SELECT state,actual_units FROM runtime_operations WHERE id=?',(original['runtime_id'],))=={'state':'failed','actual_units':None}
    outbound=repo.database.fetch_one('SELECT status,sent_at FROM messages WHERE direction=\'outbound\' AND case_id=?',(cid,))
    assert outbound=={'status':'sent','sent_at':None}
    with acting_as(actor):
        runs=EngagementRuns(flow);view=runs.view(cid,sid)['runs'][0]
        assert view['status']=='paused' and view['model_calls']==1
        assert view['total_known_cost_aed'] is None and view['total_max_cost_held_aed']=='0.02'
        assert view['mandate']['deadline']==deadline
        runs.control(cid,sid,run,EngagementControl(expected_version=view['version'],action='resume',reason='Buyer explicitly resumes the confirmed original conversation'))
        assert runs.step(cid,sid,run)['status']=='waiting'
        assert runs.view(cid,sid)['runs'][0]['status']=='waiting'
    assert len(state.sent)==1 and len(repo.database.fetch_all('SELECT * FROM model_calls'))==1


@pytest.mark.parametrize('copies',['missing','different','duplicate'])
def test_missing_or_ambiguous_copy_never_means_unsent_or_authorizes_resend(client,monkeypatch,tmp_path,copies):
    _,repo,actor,_,_,run,_,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path,free_read=True)
    if copies=='different':state.copies[b'10']=state.sent[0][2].replace(b'complete offer',b'changed offer')
    if copies=='duplicate':state.copies.update({b'10':state.sent[0][2],b'11':state.sent[0][2]})
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    with acting_as(actor):result=work(repo,flow).reconcile(run,payload,actor)
    assert result['submission_status']=='uncertain' and result['lookup_status'] in {'not_found','uncertain'}
    assert len(state.sent)==1
    assert repo.database.fetch_one('SELECT resolution_operation_id FROM mailbox_operations WHERE id=?',(parent['id'],))['resolution_operation_id'] is None


@pytest.mark.parametrize('cause',['expiry','revoked','case_access','version','budget'])
def test_recovery_keeps_current_permission_original_deadline_and_finite_limits(client,monkeypatch,tmp_path,cause):
    control,repo,actor,cid,_,run,permit,flow,state,_,payload=uncertain(client,monkeypatch,tmp_path)
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    if cause=='expiry':
        import saqr.controls.mailbox as module
        current=module.now;monkeypatch.setattr(module,'now',lambda:current()+timedelta(days=1))
    elif cause=='revoked':control.revoke(permit['id'],actor,case_id=cid)
    elif cause=='case_access':client.app.state.access.grant_case(actor,cid,'view',granted_by=actor)
    elif cause=='version':repo.database.execute('UPDATE engagement_runs SET version=version+1 WHERE id=?',(run,))
    else:
        # A prior held model allowance leaves no room in the original ceiling.
        repo.database.execute("UPDATE engagement_runs SET max_cost_held_aed='0.2' WHERE id=?",(run,))
    count=len(state.searches)
    with acting_as(actor),pytest.raises((ValueError,PermissionError)):
        work(repo,flow).reconcile(run,payload,actor)
    assert len(state.searches)==count and len(state.sent)==1
    assert len(repo.database.fetch_all('SELECT * FROM mailbox_operations'))==1


def test_two_identical_recovery_requests_admit_only_one_read(client,monkeypatch,tmp_path):
    _,repo,actor,_,_,run,_,flow,state,_,payload=uncertain(client,monkeypatch,tmp_path,free_read=True)
    state.copies[b'10']=state.sent[0][2]
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    def request():
        with acting_as(actor):return work(repo,flow).reconcile(run,payload,actor)
    with ThreadPoolExecutor(2) as pool:results=list(pool.map(lambda _:request(),range(2)))
    assert {r['status'] for r in results}<={'running','completed'}
    assert len(repo.database.fetch_all("SELECT * FROM mailbox_operations WHERE kind='reconcile'"))==1
    assert len(state.sent)==1


def test_unknown_billing_blocks_a_paid_recovery_read_without_changing_original_charge(client,monkeypatch,tmp_path):
    _,repo,actor,_,_,run,_,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path)
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    queries=len(state.searches)
    with acting_as(actor),pytest.raises(ValueError,match='uncertain charges'):
        work(repo,flow).reconcile(run,payload,actor)
    assert len(state.searches)==queries and len(state.sent)==1
    assert repo.database.fetch_one('SELECT status,charged_aed FROM budget_reservations WHERE id=?',(parent['budget_id'],))=={'status':'uncertain','charged_aed':'0.03'}


def test_paid_lookup_uses_separately_reviewed_native_billing_without_rewriting_original_receipt(client,monkeypatch,tmp_path):
    _,repo,actor,cid,sid,run,_,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path)
    from saqr.controls.budget import reconcile
    original_receipt=parent['receipt_json']
    source=repo.add_evidence(cid,dict(claim_key='fixture-mail-bill',claim_type='billing',value={
        'case_id':cid,'budget_reservation_id':parent['budget_id'],'operation_key':parent['id'],
        'actual_aed':'0.03','currency':'AED','provider_invoice_observed':True},evidence_status='supported',
        source_label='Authored offline invoice fixture',passage='Fictional provider invoice for this exact test mail operation: AED 0.03. No real provider invoice or request exists.'))
    with acting_as(actor):
        reconcile(repo,cid,parent['budget_id'],'0.03',source,'Buyer records the exact authored fixture billing amount, without inferring delivery.')
        runs=EngagementRuns(flow);view=runs.view(cid,sid)['runs'][0]
        assert view['context_changed']
        reviewed=runs.control(cid,sid,run,EngagementControl(expected_version=view['version'],action='recheck',reason='Buyer reviews the current fixture evidence and case comparison',approve_current_context=True))['runs'][0]
        payload=payload.model_copy(update={'expected_version':reviewed['version']})
    state.copies[b'10']=state.sent[0][2]
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    with acting_as(actor):
        result=work(repo,flow).reconcile(run,payload,actor)
        view=EngagementRuns(flow).view(cid,sid)['runs'][0]
    assert result['submission_status']=='sent' and view['total_known_cost_aed']=='0.04'
    assert repo.database.fetch_one('SELECT charged_aed,receipt_json FROM mailbox_operations WHERE id=?',(parent['id'],))=={'charged_aed':None,'receipt_json':original_receipt}
    assert len(state.sent)==1


def test_revoked_permission_after_a_complete_copy_lookup_withholds_promotion(client,monkeypatch,tmp_path):
    control,repo,actor,cid,_,run,permit,flow,state,parent,payload=uncertain(client,monkeypatch,tmp_path,free_read=True)
    state.copies[b'10']=state.sent[0][2]
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited',lambda *args:True)
    service=work(repo,flow);factory=service.adapter_factory
    def wrapped(profile,**callbacks):
        adapter=factory(profile,**callbacks);original=adapter.reconcile
        def lookup(**kwargs):
            result=original(**kwargs)
            control.revoke(permit['id'],actor,case_id=cid)
            return result
        adapter.reconcile=lookup
        return adapter
    service.adapter_factory=wrapped
    with acting_as(actor),pytest.raises(PermissionError):service.reconcile(run,payload,actor)
    assert repo.database.fetch_one('SELECT status FROM outbox WHERE id=?',(parent['outbox_id'],))['status']=='uncertain'
    assert repo.database.fetch_one('SELECT resolution_operation_id FROM mailbox_operations WHERE id=?',(parent['id'],))['resolution_operation_id'] is None
    lookup=repo.database.fetch_one("SELECT * FROM mailbox_operations WHERE kind='reconcile'")
    assert lookup['status']=='completed' and read_json(lookup['receipt_json'])['status']=='sent'

"""Completed Brief applications survive real owner exit; usage/history stay exact."""
import json
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

from test_goal_first_intake import enable, create, prepare, model_proposal
from saqr.model_service.lifecycle import owner_has_exited
from saqr.model_service.receipts import UsageReceipts, AccountingUnavailable
from saqr.model_service.service import ReplayModelService, accounted_model
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.model_usage import recover_interrupted, usage_view
from saqr.storage.working_brief import WorkingBrief


CHILD = '''
import json,sys,os
from dataclasses import replace
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.service import ReplayModelService
from saqr.workflows.goal_first import GoalPreparation
import saqr.workflows.goal_first as workflow
repo=CaseRepository(Database(sys.argv[1]));ident,actor,mode=sys.argv[2:5]
class Replay(ReplayModelService):
    def complete(self,request):
        response=super().complete(request)
        return replace(response,input_units=None,output_units=None) if mode=='unknown' else response
model=Replay({'intake':json.loads(sys.argv[5])})
if mode=='crash':
    workflow.finish_preparation_attempt=lambda *args:os._exit(19)
result=GoalPreparation(repo,model).prepare(ident,dict(request_key='child-prepare',expected_draft_version=1,expected_input_version=1),actor)
assert result['status']=='succeeded',result
if mode in {'historical','unknown'}:
    # Construct the exact old missing-ack state in this isolated fixture only.
    repo.database.execute("UPDATE model_calls SET status='returned' WHERE case_id=?",(ident,))
    repo.database.execute("DELETE FROM audit_log WHERE case_id=? AND event_type='brief_model_outcome_recorded'",(ident,))
print(json.dumps(result))
'''


def child_preparation(client, mode='historical'):
    actor=enable(client);ident=create(client)['id'];repo=client.app.state.repository
    child=subprocess.run([sys.executable,'-c',CHILD,str(repo.database.path),ident,actor,mode,
                          json.dumps(model_proposal(ident))],capture_output=True,text=True,timeout=30)
    assert child.returncode==(19 if mode=='crash' else 0),child.stderr+child.stdout
    row=repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?',(ident,))
    assert owner_has_exited(repo.database.path,row['execution_owner_id'])
    return repo,ident,row


def audit_rows(repo):
    return repo.database.fetch_all('SELECT * FROM audit_log ORDER BY rowid')


def test_new_completion_is_atomic_and_survives_real_process_restart(client):
    repo,ident,before=child_preparation(client,'current')
    assert before['status']=='succeeded' and before['error'] is None
    receipt=UsageReceipts(repo).path/(before['id']+'.json');raw=receipt.read_bytes()
    state=WorkingBrief(repo).projection(ident)
    # Independent process performs the same startup accounting recovery.
    program='from saqr.storage.database import Database;from saqr.storage.repository import CaseRepository;from saqr.model_service.receipts import UsageReceipts;import sys;UsageReceipts(CaseRepository(Database(sys.argv[1]))).recover()'
    subprocess.run([sys.executable,'-c',program,str(repo.database.path)],check=True,timeout=30)
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(before['id'],))==before
    assert receipt.read_bytes()==raw and WorkingBrief(repo).projection(ident)==state
    assert not repo.database.fetch_all("SELECT * FROM audit_log WHERE event_type='brief_model_outcome_recovered'")


@pytest.mark.parametrize('old_status',['returned','interrupted'])
def test_exact_committed_preparation_recovers_only_status_with_full_history(client,old_status):
    repo,ident,row=child_preparation(client)
    if old_status=='interrupted':recover_interrupted(repo)
    before=repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],));old_audits=audit_rows(repo)
    receipt=UsageReceipts(repo).path/(row['id']+'.json');raw=receipt.read_bytes();state=WorkingBrief(repo).projection(ident)
    UsageReceipts(repo).recover();UsageReceipts(repo).recover(pending_only=True)
    after=repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))
    assert after=={**before,'status':'succeeded','error':None}
    assert receipt.read_bytes()==raw and WorkingBrief(repo).projection(ident)==state
    current={r['id']:r for r in audit_rows(repo)}
    assert all(current[r['id']]==r for r in old_audits)
    events=repo.database.fetch_all("SELECT * FROM audit_log WHERE event_type='brief_model_outcome_recovered'")
    assert len(events)==1
    proof=read_json(events[0]['detail_json'])
    assert proof['attempt_id']==row['id'] and proof['previous_status']==old_status
    assert proof['previous_error']==before['error'] and proof['previous_interrupted_at']==before['interrupted_at']
    assert proof['usage_receipt_sha256']==before['usage_receipt_sha256']
    assert proof['draft_version']==2 and proof['command_request_key']=='prepared:'+row['operation_key']
    # This constructed historical fixture is exposed to the same ledger projection,
    # with no network provider or change to its receipt/quantities.
    repo.database.execute("UPDATE model_calls SET dispatch_state='attempted' WHERE id=?",(row['id'],))
    view=usage_view(repo,days=0,call_id=row['id'])
    assert view['totals']['failed']==0 and view['totals']['calls']==1
    assert view['selected']['application_recovery']=='saved_preparation_and_verified_receipt'


@pytest.mark.parametrize('damage', ['pending','fallback','stale','missing_command','wrong_command_version',
                                   'missing_version','wrong_actor','wrong_owner','wrong_scope','wrong_agent',
                                   'wrong_task','missing_success_audit','failed_attempt'])
def test_missing_or_conflicting_application_proof_cannot_claim_completion(client,damage):
    repo,ident,row=child_preparation(client);db=repo.database
    if damage in {'pending','fallback','stale'}:db.execute('UPDATE sourcing_preparations SET status=? WHERE id=?',(damage,row['operation_key']))
    if damage=='missing_command':db.execute('DELETE FROM working_brief_commands WHERE case_id=?',(ident,))
    if damage=='wrong_command_version':db.execute("UPDATE working_brief_commands SET result_json=? WHERE case_id=?",(json_text({'draft_version':999}),ident))
    if damage=='missing_version':db.execute("UPDATE working_brief_versions SET created_by='different-actor' WHERE case_id=? AND version=2",(ident,))
    if damage=='wrong_actor':db.execute("UPDATE model_calls SET requested_by='different-actor' WHERE id=?",(row['id'],))
    if damage=='wrong_owner':db.execute("UPDATE sourcing_preparations SET owner_id='different-owner' WHERE id=?",(row['operation_key'],))
    if damage=='wrong_scope':db.execute("UPDATE model_calls SET scope_key='another-case' WHERE id=?",(row['id'],))
    if damage=='wrong_agent':
        import sqlite3
        with pytest.raises(sqlite3.IntegrityError, match='immutable'):
            db.execute("UPDATE model_calls SET agent='research' WHERE id=?", (row['id'],))
        return  # Invalid current identity cannot become a recoverable historical row.
    if damage=='wrong_task':db.execute("UPDATE model_calls SET task='agent_conversation' WHERE id=?",(row['id'],))
    if damage=='missing_success_audit':db.execute("DELETE FROM audit_log WHERE case_id=? AND event_type='sourcing_prepared'",(ident,))
    if damage=='failed_attempt':db.execute("UPDATE model_calls SET status='failed',error='task_validation_failed' WHERE id=?",(row['id'],))
    UsageReceipts(repo).recover()
    assert db.fetch_one('SELECT status FROM model_calls WHERE id=?',(row['id'],))['status']!='succeeded'
    assert db.fetch_all("SELECT * FROM audit_log WHERE event_type='brief_model_outcome_recovered'")==[]


def test_correction_preserves_unknown_usage_positive_hold_and_all_receipt_bytes(client):
    repo,ident,row=child_preparation(client,'unknown');db=repo.database
    db.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at) VALUES ('old-hold',?,'old-hold','intake','uncertain','2.300','2.300',?)",(ident,utc_now()))
    db.execute("UPDATE model_calls SET budget_reservation_id='old-hold' WHERE id=?",(row['id'],))
    before=db.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],));budgets=db.fetch_all('SELECT * FROM budget_reservations')
    UsageReceipts(repo).recover()
    after=db.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))
    assert after=={**before,'status':'succeeded','error':None}
    assert after['usage_state']=='unknown' and after['input_units'] is None and after['output_units'] is None
    assert db.fetch_all('SELECT * FROM budget_reservations')==budgets


def test_missing_original_receipt_blocks_correction_instead_of_inventing_completion(client):
    repo,ident,row=child_preparation(client);path=UsageReceipts(repo).path/(row['id']+'.json');path.unlink()
    with pytest.raises(AccountingUnavailable):UsageReceipts(repo).recover()
    assert repo.database.fetch_one('SELECT status FROM model_calls WHERE id=?',(row['id'],))['status']=='returned'
    assert (UsageReceipts(repo).path/'.blocked').exists()


def test_scoped_recovery_does_not_read_or_correct_another_cases_preparation(client,monkeypatch):
    repo,ident,row=child_preparation(client)
    def private(*args):raise AssertionError('Private preparation must not be read')
    monkeypatch.setattr('saqr.storage.model_usage.brief_completion_proof',private)
    UsageReceipts(repo.scoped(set())).recover()
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))==row


def test_parallel_startups_append_one_correction_and_do_not_dispatch(client):
    repo,ident,row=child_preparation(client)
    program='from saqr.storage.database import Database;from saqr.storage.repository import CaseRepository;from saqr.model_service.receipts import UsageReceipts;import sys;UsageReceipts(CaseRepository(Database(sys.argv[1]))).recover()'
    def recover():return subprocess.run([sys.executable,'-c',program,str(repo.database.path)],capture_output=True,text=True,timeout=30)
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda _:recover(),range(2)))
    assert all(p.returncode==0 for p in results),[p.stderr for p in results]
    assert repo.database.fetch_one("SELECT count(*) n FROM audit_log WHERE event_type='brief_model_outcome_recovered'")['n']==1
    assert repo.database.fetch_one('SELECT count(*) n FROM model_calls')['n']==1


def test_crash_during_application_transaction_has_no_committed_success(client):
    repo,ident,row=child_preparation(client,'crash')
    assert row['status']=='returned'  # Provider receipt exists; application did not commit.
    assert WorkingBrief(repo).projection(ident)['draft_version']==1
    assert repo.database.fetch_one('SELECT status FROM sourcing_preparations WHERE id=?',(row['operation_key'],))['status']=='pending'
    UsageReceipts(repo).recover()
    assert repo.database.fetch_one('SELECT status FROM model_calls WHERE id=?',(row['id'],))['status']=='interrupted'
    assert not repo.database.fetch_all("SELECT * FROM audit_log WHERE event_type='brief_model_outcome_recovered'")
    assert prepare(client,ident,key='another-key').status_code==409
    assert repo.database.fetch_one('SELECT count(*) n FROM model_calls')['n']==1


def test_failure_writing_terminal_audit_rolls_back_application_and_acknowledgement(client,monkeypatch):
    enable(client);ident=create(client)['id'];repo=client.app.state.repository
    client.app.state.flow.model=accounted_model(ReplayModelService({'intake':model_proposal(ident)}),repo)
    audit=repo._audit
    def fail(con,case,actor,event,detail):
        if event=='brief_model_outcome_recorded':raise sqlite3.OperationalError('Offline simulated disk failure')
        return audit(con,case,actor,event,detail)
    monkeypatch.setattr(repo,'_audit',fail)
    with pytest.raises(sqlite3.OperationalError):prepare(client,ident)
    assert WorkingBrief(repo).projection(ident)['draft_version']==1
    assert repo.database.fetch_one('SELECT status FROM sourcing_preparations WHERE case_id=?',(ident,))['status']=='pending'
    row=repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?',(ident,))
    assert row['status']=='returned' and row['usage_receipt_sha256']
    assert repo.database.fetch_all('SELECT * FROM working_brief_commands WHERE case_id=?',(ident,))==[]


def test_pending_recovery_reverifies_the_original_receipt_before_correcting_status(client):
    repo,ident,row=child_preparation(client);receipt=UsageReceipts(repo).path/(row['id']+'.json')
    altered=read_json(receipt.read_text());altered['fields']['input_units']=999
    receipt.write_text(json_text(altered))
    before=repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))
    with pytest.raises(AccountingUnavailable):UsageReceipts(repo).recover(pending_only=True)
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))==before
    assert not repo.database.fetch_all("SELECT * FROM audit_log WHERE event_type='brief_model_outcome_recovered'")


def test_historical_correction_cannot_commit_without_its_audit(client,monkeypatch):
    repo,ident,row=child_preparation(client);recover_interrupted(repo)
    before=repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))
    def fail(*args):raise sqlite3.OperationalError('Offline simulated correction audit failure')
    monkeypatch.setattr(repo,'_audit',fail)
    with pytest.raises(AccountingUnavailable):UsageReceipts(repo).recover()
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['id'],))==before

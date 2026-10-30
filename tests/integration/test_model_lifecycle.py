"""Real local process/fork/crash and indexed-poll proofs. No model traffic."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import time

import pytest

from conftest import create_case
from saqr.model_service.lifecycle import execution_owner, owner_has_exited, owner_path
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.receipts import AccountingUnavailable, UsageReceipts
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelUnavailable, UnavailableModelService
from saqr.storage.database import json_text, utc_now
from saqr.storage.model_usage import usage_view, validate_retry
from saqr.workflows.case_flow import CaseFlow
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.worker import run_once


CHILD = r'''
import json,os,socket,sys
def blocked(*args,**kwargs):raise AssertionError('External network disabled')
socket.socket.connect=blocked
for key in list(os.environ):
    if key.startswith(('SAQR_','TAVILY_','OPENAI_','ANTHROPIC_')):del os.environ[key]
os.environ['SAQR_MODEL_INPUT_AED_PER_MILLION']='1'
os.environ['SAQR_MODEL_OUTPUT_AED_PER_MILLION']='1'
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.service import AccountedModelService,ModelRequest,ModelResponse,model_attribution
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.workflows.agent_conversation import converse
from saqr.workflows.case_flow import CaseFlow
repository=CaseRepository(Database(sys.argv[1]));case,stage=sys.argv[2:4]
def ready():
    print(json.dumps({'owner':gateway.execution_owner_id,'rows':repository.database.fetch_all('SELECT id,status FROM model_calls')}),flush=True)
    sys.stdin.readline()
class Fake(OpenAICompatibleProvider):
    def _complete(self,request,*,capture_usage):
        if stage in ('before','chat','draft'):ready()
        response=ModelResponse({'reply':'Saved answer','text':'Saved wording','source_ids':[]},'offline_fixture','fixture','fixture',1,input_units=10,output_units=3)
        capture_usage(model_attribution(response))
        if stage=='returned':ready()
        return response
gateway=AccountedModelService(repository,Fake(base_url='https://offline.invalid',api_key='unused',model_id='fixture'))
if stage=='receipt':
    def after_save(*args,**kwargs):
        print(json.dumps({'owner':gateway.execution_owner_id,'rows':repository.database.fetch_all('SELECT id,status FROM model_calls')}),flush=True)
        os._exit(0)
    gateway.receipts.apply=after_save
if stage in ('pre-chat','pre-draft'):gateway.complete=lambda *args,**kwargs:ready()
if stage in ('chat','pre-chat'):
    converse(repository,gateway,case,'brief',{'message':'Preserve this buyer message','request_key':'owned-chat'})
elif stage in ('draft','pre-draft'):
    CaseFlow(repository,model=gateway).generate_draft(case,{'surface':'brief','request_key':'owned-draft','input_text':'Preserve this buyer wording'})
else:
    gateway.complete(ModelRequest('agent_conversation','Fixture',{},case_id=case,agent='brief'),operation_key='original')
'''


def child(repository, stage):
    case=create_case(repository)
    mandate=repository.require_case(case)['mandate']
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?',(json_text({**mandate,'operating_budget':'10'}),case))
    process=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(repository.database.path),case,stage],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    line=process.stdout.readline()
    if not line:
        _,error=process.communicate(timeout=5)
        pytest.fail('Fixture child failed: '+error)
    return case,process,json.loads(line)


def stop(process):
    if process.poll() is None:process.terminate()
    process.communicate(timeout=10)


@pytest.mark.parametrize('stage,known',[('before',False),('returned',True),('receipt',True)])
def test_real_owner_exit_recovers_once_preserving_receipt_usage_and_reservation(repository,monkeypatch,stage,known):
    case,process,info=child(repository,stage)
    try:
        original=repository.database.fetch_one('SELECT * FROM model_calls')
        reservation=repository.database.fetch_one('SELECT * FROM budget_reservations')
        assert float(reservation['reserved_aed'])>0
        repository.database.execute("UPDATE model_calls SET started_at='2000-01-01T00:00:00+00:00'")
        if stage!='receipt':
            assert not owner_has_exited(repository.database.path,info['owner'])
            UsageReceipts(repository).recover(pending_only=True)
            current=usage_view(repository,days=0)['selected']
            assert current['status'] in {'running','returned'} and current['interrupted_at'] is None
            with pytest.raises(ValueError,match='Retry must refer'):
                validate_retry(repository,ModelRequest('agent_conversation','Fixture',{},case_id=case,agent='brief',retry_of=original['id']))
        stop(process)
        assert owner_has_exited(repository.database.path,info['owner'])
        program="""import socket,sys
socket.socket.connect=lambda *a,**k:(_ for _ in ()).throw(AssertionError('Network disabled'))
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.receipts import UsageReceipts
print(UsageReceipts(CaseRepository(Database(sys.argv[1]))).recover(pending_only=True))
"""
        recoverers=[subprocess.Popen([sys.executable,'-c',program,str(repository.database.path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
        results=[p.communicate(timeout=20) for p in recoverers]
        assert all(p.returncode==0 for p in recoverers),results
        assert sum(int(out.strip()) for out,_ in results)==(1 if stage=='receipt' else 0)
        row=repository.database.fetch_one('SELECT * FROM model_calls')
        assert row['status']=='interrupted' and row['interrupted_at'] and row['execution_owner_id']==info['owner']
        assert row['input_units']==(10 if known else None) and row['output_units']==(3 if known else None)
        assert row['usage_state']==('reported' if known else 'unknown')
        assert bool(row['usage_receipt_sha256'])==known
        assert ('response_unobserved' in json.loads(row['usage_flags_json'])) is not known
        assert repository.database.fetch_one('SELECT * FROM budget_reservations')==reservation
        assert repository.database.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='model_attempt_interrupted'")['n']==1
        view=usage_view(repository,days=0)
        assert view['selected']['status']=='interrupted' and view['totals']['failed']==1
        assert view['coverage']['accounting_pending']==0 and view['totals']['unknown']==(0 if known else 1)
        validate_retry(repository,ModelRequest('agent_conversation','Fixture',{},case_id=case,agent='brief',retry_of=row['id']))
        # New explicit operation succeeds; old reservation and attempt remain intact.
        # This successor also retains dispatch capacity. A current Operator
        # reconciles proven prior-owner exit, separately from monetary history.
        from saqr.controls.operations import RuntimeControl
        from saqr.controls.access import AccessService
        runtime=RuntimeControl(repository.database);runtime.recover()
        actor=AccessService(repository.database).ensure_development_principal().id
        completion=repository.add_evidence(case,{'claim_key':'fixture_provider_completed','claim_type':'billing',
            'value':{'model_call_id':row['id'],'provider_completed':True},'evidence_status':'supported',
            'source_label':'Constructed subprocess completion proof','passage':'The injected offline provider has exited; no real remote call exists.',
            'scope':'fixture','version':1,'confidentiality':'case'})
        operation=repository.database.fetch_one('SELECT id FROM runtime_operations WHERE attempt_id=?',(row['id'],))
        runtime.reconcile(operation['id'],actor=actor,reason='Explicit constructed completion review after proven owner exit',completion_evidence_id=completion)
        from test_accounted_model_service import setup
        gateway,request,sends,_=setup(repository,monkeypatch)
        request=replace(request,case_id=case,retry_of=row['id'])
        response=gateway.complete(request,operation_key='explicit-retry')
        assert response.attempt_id!=row['id'] and len(sends)==1
        with pytest.raises(ModelUnavailable):gateway.complete(request,operation_key='explicit-retry')
        assert len(sends)==1 and usage_view(repository,days=0)['totals']['calls']==2
        assert repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(reservation['id'],))==reservation
    finally:stop(process)


@pytest.mark.parametrize('stage,table,pending',[('chat','agent_conversations','pending'),('draft','generation_drafts','generating'),
    ('pre-chat','agent_conversations','pending'),('pre-draft','generation_drafts','generating')])
def test_live_pending_work_is_protected_and_real_exit_preserves_saved_inputs(repository,stage,table,pending):
    case,process,info=child(repository,stage)
    try:
        column='created_at' if table=='agent_conversations' else 'updated_at'
        repository.database.execute(f"UPDATE {table} SET {column}='2000-01-01T00:00:00+00:00'")
        before=repository.database.fetch_one(f'SELECT * FROM {table}')
        assert json.loads(before['model_json'])['execution_owner_id']==info['owner']
        gateway=AccountedModelService(repository,UnavailableModelService())
        gateway.recover()
        assert repository.database.fetch_one(f'SELECT status FROM {table}')['status']==pending
        stop(process);gateway.recover();gateway.recover()
        after=repository.database.fetch_one(f'SELECT * FROM {table}')
        assert after['status']=='failed'
        for key in ('body','input_text','message','reply','parent_id','source_ids_json','model_json'):
            if key in before:assert after[key]==before[key]
        assert repository.database.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='pending_work_interrupted'")['n']==1
        if stage.startswith('pre-'):assert usage_view(repository,days=0)['totals']['calls']==0
    finally:stop(process)


def test_missing_owner_proof_and_unowned_legacy_remain_unconfirmed(repository, tmp_path):
    case,process,info=child(repository,'before')
    try:
        owner_path(repository.database.path,info['owner']).unlink()
        gateway=AccountedModelService(repository,UnavailableModelService())
        assert gateway._fault
        with pytest.raises(AccountingUnavailable):gateway.recover()
        row=repository.database.fetch_one('SELECT * FROM model_calls')
        assert row['status']=='running' and row['interrupted_at'] is None and row['input_units'] is None
        repository.database.execute('UPDATE model_calls SET execution_owner_id=NULL')
        # Losing proof leaves a durable block; changing a row cannot clear it.
        assert (gateway.receipts.path/'.blocked').exists()
        assert AccountedModelService(repository,UnavailableModelService()).accounting_blocked
        # A separate legacy fixture has no earlier accounting fault to clear.
        from saqr.storage.database import Database
        from saqr.storage.repository import CaseRepository
        legacy_path=tmp_path/'legacy'/'saqr.db';legacy_path.parent.mkdir()
        with sqlite3.connect(repository.database.path) as source, sqlite3.connect(legacy_path) as target:
            source.backup(target)
        repository=CaseRepository(Database(legacy_path))
        restarted=AccountedModelService(repository,UnavailableModelService())
        assert restarted._fault is None
        view=usage_view(repository,days=0)
        assert view['coverage']['recovery_unconfirmed']==1 and view['selected']['status']=='running'
    finally:stop(process)


def test_schema_rejects_exempting_missing_received_usage_from_receipt_checks(repository):
    case,process,info=child(repository,'before')
    try:
        with pytest.raises(sqlite3.IntegrityError):
            repository.database.execute("UPDATE model_calls SET status='interrupted',interrupted_at=?,input_units=1",(utc_now(),))
        assert repository.database.fetch_one('SELECT status FROM model_calls')['status']=='running'
    finally:stop(process)


def test_received_usage_missing_its_receipt_still_blocks_recovery(repository):
    case,process,info=child(repository,'returned')
    try:
        stop(process)
        row=repository.database.fetch_one('SELECT * FROM model_calls')
        (UsageReceipts(repository).path/(row['id']+'.json')).unlink()
        repository.database.execute('UPDATE model_calls SET usage_receipt_sha256=NULL')
        gateway=AccountedModelService(repository,UnavailableModelService())
        assert gateway._fault
        with pytest.raises(AccountingUnavailable):gateway.recover()
        after=repository.database.fetch_one('SELECT * FROM model_calls')
        assert after['input_units']==10 and after['output_units']==3 and after['interrupted_at'] is None
        assert after['status']=='returned'
    finally:stop(process)


def test_legacy_pending_chat_is_review_required_and_never_released_by_age(legacy_repository):
    repository = legacy_repository
    from saqr.workflows.agent_conversation import converse
    from saqr.model_service.service import ReplayModelService
    case=create_case(repository)
    repository.database.execute("""INSERT INTO agent_conversations(id,case_id,agent,request_key,message,context_fingerprint,status,created_at)
        VALUES ('legacy_turn',?,'brief','legacy','Saved message','snapshot','pending','2000-01-01T00:00:00+00:00')""",(case,))
    repository.database.migrate()
    gateway=AccountedModelService(repository,ReplayModelService({'agent_conversation':{'reply':'Fixture','source_ids':[]}}))
    with pytest.raises(ValueError,match='no recorded execution owner'):
        converse(repository,gateway,case,'brief',{'message':'New request','request_key':'new'})
    assert repository.database.fetch_one('SELECT status,message FROM agent_conversations')=={'status':'pending','message':'Saved message'}
    assert usage_view(repository,days=0)['totals']['calls']==0


def test_threaded_ownership_is_single_and_not_inheritable(repository):
    with ThreadPoolExecutor(8) as pool:
        ids=list(pool.map(lambda _:execution_owner(repository.database.path),range(24)))
    assert len(set(ids))==1 and not owner_has_exited(repository.database.path,ids[0])
    from saqr.model_service import lifecycle
    assert all(not os.get_inheritable(fd) for _,fd,_ in lifecycle._owners.values())
    assert owner_path(repository.database.path,ids[0]).parent.stat().st_mode & 0o777==0o700


@pytest.mark.parametrize('mode',['fork','exec'])
def test_child_cannot_keep_exited_parent_ownership_alive(repository,mode):
    program=r'''
import os,sys,time,subprocess,json
from saqr.model_service.lifecycle import execution_owner
owner=execution_owner(sys.argv[1])
if sys.argv[2]=='fork':
    child=os.fork()
    if child==0:time.sleep(20);os._exit(0)
else:child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(20)']).pid
print(json.dumps({'owner':owner,'child':child}),flush=True)
os._exit(0)
'''
    process=subprocess.Popen([sys.executable,'-u','-c',program,str(repository.database.path),mode],stdout=subprocess.PIPE,text=True)
    info=json.loads(process.stdout.readline());process.wait(timeout=10)
    try:
        os.kill(info['child'],0)
        assert owner_has_exited(repository.database.path,info['owner'])
    finally:
        os.kill(info['child'],signal.SIGTERM)
        process.stdout.close()


def test_fork_and_grandchild_register_distinct_owners_without_deadlock(repository):
    program=r'''
import os,sys,json
from saqr.model_service.lifecycle import execution_owner
original=execution_owner(sys.argv[1]);child=os.fork()
if child==0:
    second=execution_owner(sys.argv[1]);grandchild=os.fork()
    if grandchild==0:
        third=execution_owner(sys.argv[1]);print(json.dumps([original,second,third]),flush=True);os._exit(0)
    os.waitpid(grandchild,0);os._exit(0)
os.waitpid(child,0)
'''
    result=subprocess.run([sys.executable,'-c',program,str(repository.database.path)],capture_output=True,text=True,timeout=10,check=True)
    ids=json.loads(result.stdout)
    assert len(set(ids))==3 and all(owner_has_exited(repository.database.path,x) for x in ids)


def test_actual_worker_loop_constructs_its_runtime_once(repository,monkeypatch):
    from saqr import worker
    counts={'startup':0,'polls':0}
    def opened():
        counts['startup']+=1
        return CaseFlow(repository,model=UnavailableModelService(),mailbox=SandboxMailbox(repository.database.path.parent/'mailbox'))
    original=worker.run_once
    def polled(*,flow):
        counts['polls']+=1
        return original(flow=flow)
    def bounded_sleep(_):
        if counts['polls']==3:raise StopIteration
    monkeypatch.setattr(worker,'_open_flow',opened)
    monkeypatch.setattr(worker,'run_once',polled)
    monkeypatch.setattr(worker.time,'sleep',bounded_sleep)
    monkeypatch.setattr(sys,'argv',['saqr-worker','--interval','0'])
    with pytest.raises(StopIteration):worker.run()
    assert counts=={'startup':1,'polls':3}


@pytest.mark.parametrize('size',[1000,10000])
def test_idle_worker_never_rescans_completed_history_and_queries_use_indexes(repository,monkeypatch,size):
    receipts=UsageReceipts(repository)
    receipts.path.mkdir(mode=0o700,parents=True,exist_ok=True)
    fields=receipts.normalized({'provider':'offline_fixture','model_id':'fixture','input_units':10,'output_units':3})
    now=utc_now();values=[]
    for i in range(size):
        attempt=f'model_seed_{i:05d}'
        receipt={'version':1,'attempt_id':attempt,'request_fingerprint':attempt,'observed_at':now,'status':'returned','fields':fields}
        raw=json_text(receipt).encode();digest=hashlib.sha256(raw).hexdigest()
        (receipts.path/(attempt+'.json')).write_bytes(raw)
        values.append((attempt,now,now,now,attempt,digest))
    with repository.database.transaction() as connection:
        connection.executemany("""INSERT INTO model_calls(id,provider,model_id,prompt_version,status,created_at,started_at,finished_at,
            accounting_version,request_fingerprint,usage_receipt_sha256,dispatch_state,input_units,output_units,usage_state,role_contract_version,agent,capability,task)
            VALUES (?,'offline_fixture','fixture','fixture','succeeded',?,?,?,2,?,?,'attempted',10,3,'reported',2,'lead','brief','intake')""",values)
    counters={'full_audits':0,'completed_receipt_reads':0,'migrations':0}
    original_recover=UsageReceipts.recover;original_read=Path.read_bytes;original_migrate=repository.database.migrate
    def observe_recover(self,*,pending_only=False):
        if not pending_only:counters['full_audits']+=1
        return original_recover(self,pending_only=pending_only)
    def observe_read(path):
        if path.parent==receipts.path and path.suffix=='.json':counters['completed_receipt_reads']+=1
        return original_read(path)
    def observe_migrate():
        counters['migrations']+=1
        return original_migrate()
    monkeypatch.setattr(UsageReceipts,'recover',observe_recover)
    monkeypatch.setattr(Path,'read_bytes',observe_read)
    monkeypatch.setattr(repository.database,'migrate',observe_migrate)
    started=time.perf_counter()
    flow=CaseFlow(repository,model=UnavailableModelService(),mailbox=SandboxMailbox(repository.database.path.parent/'mailbox'))
    startup_ms=(time.perf_counter()-started)*1000
    assert counters['full_audits']==1 and counters['completed_receipt_reads']==size
    counters.update(full_audits=0,completed_receipt_reads=0)
    times=[]
    for _ in range(100):
        started=time.perf_counter();assert run_once(flow=flow)['model_accounting']=='ready';times.append((time.perf_counter()-started)*1000)
    assert counters=={'full_audits':0,'completed_receipt_reads':0,'migrations':0}
    queries={
        'model_usage_receipt_pending':"SELECT id FROM model_calls WHERE accounting_version=2 AND usage_receipt_sha256 IS NULL AND interrupted_at IS NULL",
        'model_usage_unfinished':"SELECT * FROM model_calls WHERE status IN ('running','returned')",
        'conversation_pending':"SELECT id FROM agent_conversations WHERE status='pending'",
        'draft_generating':"SELECT id FROM generation_drafts WHERE status='generating'",
    }
    # Prove the actual parameterized workflow joins use the pending indexes too.
    for table,status,index in [('agent_conversations','pending','conversation_pending'),('generation_drafts','generating','draft_generating')]:
        plan=repository.database.fetch_all(f"""EXPLAIN QUERY PLAN SELECT t.id,t.case_id,t.model_json,
            m.status attempt_status,m.execution_owner_id attempt_owner FROM {table} t LEFT JOIN model_calls m
            ON m.origin='case_assistance' AND m.scope_key=t.case_id AND m.operation_key=t.id
            AND m.operation_key IS NOT NULL WHERE t.status=?""",(status,))
        assert any(index in row['detail'] for row in plan),plan
    plans={key:[r['detail'] for r in repository.database.fetch_all('EXPLAIN QUERY PLAN '+sql)] for key,sql in queries.items()}
    assert all(any(index in detail for detail in plan) for index,plan in plans.items()),plans
    output=os.getenv('SAQR_SCALE_PROOF_PATH')
    if output:
        p=Path(output);previous=json.loads(p.read_text()) if p.exists() else {}
        previous[str(size)]={'completed_receipts':size,'startup_full_audits':1,'startup_receipt_reads':size,'startup_ms':round(startup_ms,2),
            'idle_polls':100,**counters,'poll_p50_ms':round(sorted(times)[49],2),'poll_p95_ms':round(sorted(times)[94],2),'query_plans':plans,'live_model_calls':0}
        p.write_text(json.dumps(previous,indent=2)+'\n')


def test_exit_handler_keeps_owner_locked_until_daemon_request_and_process_end(repository):
    """Regression: atexit cleanup must not release a still-progressing request."""
    case=create_case(repository)
    program=r'''
import atexit,json,os,socket,sys,threading
socket.socket.connect=lambda *a,**k:(_ for _ in ()).throw(AssertionError('Network disabled'))
for key in list(os.environ):
 if key.startswith(('SAQR_','TAVILY_','OPENAI_','ANTHROPIC_')):del os.environ[key]
os.environ['SAQR_MODEL_INPUT_AED_PER_MILLION']='0'
os.environ['SAQR_MODEL_OUTPUT_AED_PER_MILLION']='0'
started=threading.Event();release=threading.Event()
def cleanup():
 print('cleanup_waiting',flush=True);sys.stdin.readline();release.set();thread.join(10)
atexit.register(cleanup)
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import AccountedModelService,ModelRequest,ModelResponse,model_attribution
repo=CaseRepository(Database(sys.argv[1]))
class Fake(OpenAICompatibleProvider):
 def _complete(self,request,*,capture_usage):
  started.set();assert release.wait(20)
  response=ModelResponse({},'offline_fixture','fixture','fixture',1,input_units=10,output_units=3)
  capture_usage(model_attribution(response));return response
gateway=AccountedModelService(repo,Fake(base_url='https://offline.invalid',api_key='unused',model_id='fixture'))
def request():
 gateway.complete(ModelRequest('brief','Fixture',{},case_id=sys.argv[2]),operation_key='shutdown-race')
 print('model_returned_successfully',flush=True)
thread=threading.Thread(target=request,daemon=True);thread.start();assert started.wait(10)
print(json.dumps({'owner':gateway.execution_owner_id}),flush=True)
'''
    process=subprocess.Popen([sys.executable,'-u','-c',program,str(repository.database.path),case],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        info=json.loads(process.stdout.readline())
        assert process.stdout.readline().strip()=='cleanup_waiting'
        assert process.poll() is None and not owner_has_exited(repository.database.path,info['owner'])
        original=repository.database.fetch_one('SELECT * FROM model_calls')
        assert original['status']=='running'
        UsageReceipts(repository).recover(pending_only=True)
        assert repository.database.fetch_one('SELECT * FROM model_calls')==original
        with pytest.raises(ValueError):validate_retry(repository,ModelRequest('brief','Fixture',{},case_id=case,retry_of=original['id']))
        stdout,stderr=process.communicate('\n',timeout=20)
        assert process.returncode==0 and 'model_returned_successfully' in stdout,stderr
        assert owner_has_exited(repository.database.path,info['owner'])
        UsageReceipts(repository).recover(pending_only=True)
        row=repository.database.fetch_one('SELECT * FROM model_calls')
        assert row['status']=='interrupted' and (row['input_units'],row['output_units'])==(10,3)
        assert row['usage_receipt_sha256']
        before=dict(row);UsageReceipts(repository).recover()
        assert repository.database.fetch_one('SELECT * FROM model_calls')==before
        assert repository.database.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='model_attempt_interrupted'")['n']==1
    finally:
        stop(process)

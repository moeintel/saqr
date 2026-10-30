"""Offline release gates for the mandatory boundary and recovery receipts."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import ast
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from urllib.error import HTTPError

import pytest

from conftest import create_case
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.receipts import AccountingUnavailable, UsageReceipts
from saqr.model_service.service import AccountedModelService, ModelRequest, ModelUnavailable, complete_recorded
from saqr.storage.database import Database, json_text
from saqr.storage.model_usage import record_outcome, usage_view
from saqr.storage.repository import CaseRepository


def setup(repository, monkeypatch, *, payload=None):
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '0')
    case = create_case(repository)
    sends = []
    if payload is None:
        payload = {'id':'reply-fixture','model':'resolved-fixture','usage':{'prompt_tokens':10,'completion_tokens':3},
                   'choices':[{'finish_reason':'stop','message':{'content':'{}'}}]}
    class Reply:
        status = 200
        headers = {'x-request-id':'request-fixture'}
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def read(self, size=-1): return json.dumps(payload).encode()
    def transport(request, **kwargs):
        rows = repository.database.fetch_all("SELECT * FROM model_calls WHERE status='running'")
        assert rows and rows[-1]['accounting_version']==2 and rows[-1]['request_fingerprint']
        sends.append(json.loads(request.data))
        return Reply()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', transport)
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid',api_key='private-test-only',model_id='fixture')
    gateway = AccountedModelService(repository,provider)
    request = ModelRequest('agent_conversation','Private prompt',{},case_id=case,agent='brief')
    return gateway,request,sends,provider


def test_four_owners_preserve_five_capabilities_and_reconcile_totals(repository,monkeypatch):
    gateway,request,sends,_ = setup(repository,monkeypatch)
    for agent in ('brief','research','qualification','outreach','comparison'):
        response = gateway.complete(replace(request,agent=None,capability=agent),operation_key=agent)
        record_outcome(repository,request.case_id,{'attempt_id':response.attempt_id},'succeeded')
    view = usage_view(repository,days=0)
    assert len(sends)==view['totals']['calls']==5
    assert view['totals']['reported_units']==65
    assert sum(g['calls'] for g in view['groups']['agent'])==5
    assert len(view['groups']['agent'])==4 and len(view['groups']['capability'])==5
    assert usage_view(repository,days=0,case_id=request.case_id)['totals']==view['totals']
    assert view['coverage']['accounting_pending']==0
    assert all(c['provider_request_id']=='request-fixture' and c['provider_response_id']=='reply-fixture' for c in view['calls'])
    receipts = list(gateway.receipts.path.glob('model_*.json'))
    assert len(receipts)==5 and all('Private prompt' not in p.read_text() and 'private-test-only' not in p.read_text() for p in receipts)


def test_raw_provider_and_missing_repository_cannot_send(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    with pytest.raises(ModelUnavailable,match='accounted Model Service'): provider.complete(request)
    with pytest.raises(ModelUnavailable,match='repository'): complete_recorded(provider,request,operation_key='no-store')
    with pytest.raises(ModelUnavailable,match='role and capability'): gateway.complete(replace(request,agent=None,capability=None),operation_key='no-agent')
    assert sends==[]


def test_ledger_failure_before_admission_blocks_send(repository,monkeypatch):
    gateway,request,sends,_ = setup(repository,monkeypatch)
    def broken(*args,**kwargs): raise sqlite3.OperationalError('Storage unavailable')
    monkeypatch.setattr(repository.database,'transaction',broken)
    with pytest.raises(sqlite3.OperationalError): gateway._recorded(request,operation_key='no-send')
    assert sends==[]


@pytest.mark.parametrize('body', [b'{"usage":{"prompt_tokens":15,"completion_tokens":4},"id":"error-reply"}', b'not-json', b'x'*65537])
def test_http_errors_capture_only_complete_valid_usage(repository,monkeypatch,body):
    gateway,request,sends,_ = setup(repository,monkeypatch)
    def error(*args,**kwargs):
        sends.append('error')
        raise HTTPError('https://private.invalid',429,'private prose',{'x-request-id':'error-request'},io.BytesIO(body))
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',error)
    with pytest.raises(ModelUnavailable): gateway.complete(request,operation_key='http-error')
    row = repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['http_status']==429 and row['provider_outcome']=='http_error' and row['provider_request_id']=='error-request'
    assert row['input_units']==(15 if body.startswith(b'{') else None)
    assert row['usage_state']==('reported' if body.startswith(b'{') else 'unknown')
    assert row['status']=='failed' and row['usage_receipt_sha256'] and len(sends)==1


def test_receipt_replay_is_idempotent_and_never_downgrades_final_outcome(repository,monkeypatch):
    gateway,request,sends,_ = setup(repository,monkeypatch)
    response = gateway.complete(request,operation_key='once')
    record_outcome(repository,request.case_id,{'attempt_id':response.attempt_id},'succeeded')
    before = repository.database.fetch_one('SELECT * FROM model_calls')
    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(lambda _:UsageReceipts(repository).recover(),range(2)))==[0,0]
    assert UsageReceipts(repository).recover()==0
    assert repository.database.fetch_one('SELECT * FROM model_calls')==before and len(sends)==1


def test_saved_receipt_recovers_after_ledger_write_failure(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    def broken(*args,**kwargs): raise sqlite3.OperationalError('Final write failed')
    monkeypatch.setattr(gateway.receipts,'apply',broken)
    with pytest.raises(AccountingUnavailable): gateway.complete(request,operation_key='received')
    row = repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['input_units']==10 and row['usage_receipt_sha256'] is None
    restarted = AccountedModelService(repository,provider)
    assert restarted._fault is None
    row = repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['input_units']==10 and row['usage_receipt_sha256'] and row['status']=='failed'
    assert len(sends)==1


def test_receipt_storage_failure_preserves_usage_in_ledger_and_blocks_other_process(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    def full(*args,**kwargs): raise OSError('Disk full')
    monkeypatch.setattr(gateway.receipts,'_atomic_write',full)
    with pytest.raises(AccountingUnavailable): gateway.complete(request,operation_key='disk-full')
    row = repository.database.fetch_one('SELECT * FROM model_calls')
    assert row['input_units']==10 and row['output_units']==3 and row['usage_receipt_sha256'] is None
    restarted = AccountedModelService(repository,provider)
    assert restarted._fault
    with pytest.raises(AccountingUnavailable): restarted._recorded(request,operation_key='blocked')
    assert len(sends)==1


def test_total_post_reply_database_outage_retains_attempt_identity_and_receipt(repository,monkeypatch):
    gateway,request,sends,provider=setup(repository,monkeypatch)
    transport = __import__('saqr.model_service.providers.openai_compatible',fromlist=['urlopen']).urlopen
    original_transaction=repository.database.transaction
    def broken(): raise sqlite3.OperationalError('Database unavailable after reply')
    def receive_then_fail(*args,**kwargs):
        reply=transport(*args,**kwargs)
        monkeypatch.setattr(repository.database,'transaction',broken)
        return reply
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',receive_then_fail)
    with pytest.raises(AccountingUnavailable) as failure:
        gateway.complete(request,operation_key='post-reply-outage')
    assert failure.value.attribution['attempt_id']
    monkeypatch.setattr(repository.database,'transaction',original_transaction)
    restarted=AccountedModelService(repository,provider)
    assert restarted._fault is None
    record_outcome(repository,request.case_id,failure.value.attribution,'failed')
    rows=repository.database.fetch_all('SELECT * FROM model_calls')
    assert len(rows)==len(sends)==1 and rows[0]['input_units']==10 and rows[0]['status']=='failed'


def test_pending_accounting_coverage_respects_case_permissions(repository,monkeypatch):
    gateway,request,_,_=setup(repository,monkeypatch)
    gateway.complete(request,operation_key='visible')
    hidden=create_case(repository,title='Hidden accounting case')
    from saqr.storage.model_usage import begin_attempt
    begin_attempt(repository,replace(request,case_id=hidden),gateway,'hidden',fingerprint='offline-only')
    assert usage_view(repository,days=0)['coverage']['accounting_pending']==1
    scoped=usage_view(repository.scoped({request.case_id}),principal_id='buyer',days=0)
    assert scoped['coverage']['accounting_pending']==0 and hidden not in str(scoped)


def test_pending_recovery_does_not_reread_confirmed_receipts(repository,monkeypatch):
    gateway,request,_,_=setup(repository,monkeypatch)
    gateway.complete(request,operation_key='saved')
    original=Path.read_bytes
    def read(path):
        assert not path.name.startswith('model_'), 'Routine recovery must not reread confirmed receipts'
        return original(path)
    monkeypatch.setattr(Path,'read_bytes',read)
    assert gateway.receipts.recover(pending_only=True)==0


def test_new_receipt_directory_is_durable_before_provider_send(repository,monkeypatch):
    import os
    parent_inode=os.stat(repository.database.path.parent).st_ino
    events=[]
    real_sync=os.fsync
    def sync(fd):
        if os.fstat(fd).st_ino==parent_inode:
            events.append('parent_synced')
        return real_sync(fd)
    monkeypatch.setattr(os,'fsync',sync)
    gateway,request,sends,_=setup(repository,monkeypatch)
    transport=__import__('saqr.model_service.providers.openai_compatible',fromlist=['urlopen']).urlopen
    def send(*args,**kwargs):
        assert 'parent_synced' in events
        events.append('send')
        return transport(*args,**kwargs)
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',send)
    gateway.complete(request,operation_key='durable-directory')
    assert events.index('parent_synced')<events.index('send') and len(sends)==1


def test_crash_after_receipt_recovers_without_reissuing_request(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    class Crash(BaseException): pass
    def crash(*args,**kwargs): raise Crash()
    monkeypatch.setattr(gateway.receipts,'apply',crash)
    with pytest.raises(Crash): gateway.complete(request,operation_key='crash')
    assert repository.database.fetch_one('SELECT input_units FROM model_calls')['input_units'] is None
    # Real independent processes simulate API/worker startup against the same files.
    program = 'from saqr.storage.database import Database; from saqr.storage.repository import CaseRepository; from saqr.model_service.receipts import UsageReceipts; import sys; print(UsageReceipts(CaseRepository(Database(sys.argv[1]))).recover())'
    processes=[subprocess.Popen([sys.executable,'-c',program,str(repository.database.path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
    results=[p.communicate(timeout=20) for p in processes]
    assert all(p.returncode==0 for p in processes), results
    assert sum(int(out.strip()) for out,_ in results)==1
    assert repository.database.fetch_one('SELECT input_units FROM model_calls')['input_units']==10
    assert len(sends)==1


def test_crash_before_reply_remains_unknown_and_duplicate_never_resends(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    class Crash(BaseException): pass
    def crash(*args,**kwargs): sends.append('dispatched'); raise Crash()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen',crash)
    with pytest.raises(Crash): gateway.complete(request,operation_key='interrupted')
    repository.database.execute("UPDATE model_calls SET started_at='2000-01-01T00:00:00+00:00'")
    restarted=AccountedModelService(repository,provider)
    with pytest.raises(ModelUnavailable,match='already reserved'): restarted.complete(request,operation_key='interrupted')
    view=usage_view(repository,days=0)
    assert view['selected']['status']=='running' and view['totals']['unknown']==1 and len(sends)==1
    assert view['selected']['interrupted_at'] is None  # The owning process is still alive.


def test_conflicting_receipt_blocks_recovery(repository,monkeypatch):
    gateway,request,sends,provider = setup(repository,monkeypatch)
    gateway.complete(request,operation_key='conflict')
    path=next(gateway.receipts.path.glob('model_*.json'))
    receipt=json.loads(path.read_text());receipt['fields']['input_units']=999
    path.write_text(json_text(receipt))
    restarted=AccountedModelService(repository,provider)
    assert restarted._fault
    with pytest.raises(AccountingUnavailable): restarted._recorded(request,operation_key='later')
    assert repository.database.fetch_one('SELECT input_units FROM model_calls')['input_units']==10 and len(sends)==1


def test_binding_identity_is_unchanged_by_accounting_wrapper(repository,monkeypatch):
    gateway,_,_,provider=setup(repository,monkeypatch)
    expected=hashlib.sha256(json_text([type(provider).__module__,type(provider).__qualname__,provider.base_url,provider.model_id]).encode()).hexdigest()
    assert gateway.binding_id==expected
    changed=OpenAICompatibleProvider(base_url=provider.base_url,api_key='unused',model_id='different')
    assert AccountedModelService(repository,changed).binding_id!=expected


def test_existing_reported_cost_field_survives_receipt_replay(repository,monkeypatch):
    from saqr.model_service.service import ModelResponse, ReplayModelService
    gateway,request,_,_=setup(repository,monkeypatch)
    class Fixture(ReplayModelService):
        def complete(self,request):
            return ModelResponse({},'development_replay','fixture','1',1,10,3,cost='0.25')
    gateway=AccountedModelService(repository,Fixture({}))
    response=gateway.complete(request,operation_key='reported-cost')
    assert repository.database.fetch_one('SELECT cost FROM model_calls WHERE id=?',(response.attempt_id,))['cost']=='0.25'
    assert gateway.receipts.recover()==0
    assert repository.database.fetch_one('SELECT cost FROM model_calls WHERE id=?',(response.attempt_id,))['cost']=='0.25'


def test_runtime_pragmas_and_unsupported_library_guard(repository,monkeypatch,tmp_path):
    with repository.database.connect() as connection:
        assert connection.execute('PRAGMA journal_mode').fetchone()[0]=='wal'
        assert connection.execute('PRAGMA synchronous').fetchone()[0]==2
        assert connection.execute('PRAGMA foreign_keys').fetchone()[0]==1
        assert connection.execute('PRAGMA busy_timeout').fetchone()[0]==10000
    monkeypatch.setattr(sqlite3,'sqlite_version_info',(3,50,4))
    with pytest.raises(RuntimeError,match='validated SQLite'): Database(tmp_path/'never-created.db')
    assert not (tmp_path/'never-created.db').exists()


def test_production_transport_and_provider_imports_stay_inside_model_service():
    source=Path(__file__).parents[2]/'backend/src/saqr'
    for path in source.rglob('*.py'):
        tree=ast.parse(path.read_text())
        if 'model_service' in path.relative_to(source).parts: continue
        for node in ast.walk(tree):
            if isinstance(node,ast.ImportFrom):
                assert not (node.module or '').startswith('saqr.model_service.providers'), path
            if isinstance(node,ast.Attribute):
                assert node.attr not in {'_provider','_complete','_recorded'}, path

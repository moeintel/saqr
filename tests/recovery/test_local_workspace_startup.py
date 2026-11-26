"""Real OS ownership and signals, using disposable stores and no network calls."""
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
from io import StringIO
from types import SimpleNamespace

import pytest

from saqr.controls.access import AccessService
from saqr.controls.local_workspace import local_api_session
from saqr.controls.operations import AdmissionDenied, RuntimeControl
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository

ROOT=Path(__file__).parents[2]


def workspace(tmp_path):
    directory=tmp_path/'selected';directory.mkdir(mode=0o700)
    db=Database(directory/'case.db');db.migrate()
    RuntimeControl(db).control()
    CaseRepository(db).create_case(title='Synthetic restart case',description='Isolated startup test only',
        category='test',jurisdiction='UAE',language='en',mandate={'operating_budget':'2.50'},
        completion={},requirements=[],unresolved=[],data_label='development_fixture')
    return directory,db


def preserved(db):
    with db.read_snapshot() as con:
        names=[row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
               if row[0] not in {'runtime_control','runtime_control_versions'}]
        return {name:sorted((tuple(row) for row in con.execute('SELECT * FROM "'+name+'"')),key=repr) for name in names}


def spawn(code,directory,**extra):
    env={**os.environ,'FIXTURE_DIR':str(directory),'PYTHONPATH':str(ROOT/'backend/src'),
         'SAQR_MODEL_INPUT_AED_PER_MILLION':'0','SAQR_MODEL_OUTPUT_AED_PER_MILLION':'0',**extra}
    return subprocess.Popen([sys.executable,'-c',code],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)


def ready(proc):
    with selectors.DefaultSelector() as selector:
        selector.register(proc.stdout, selectors.EVENT_READ)
        assert selector.select(10), 'Isolated process did not start in time'
    line=proc.stdout.readline().strip()
    assert line=='ready',line


def terminate(proc):
    if proc.poll() is None:
        proc.kill();proc.wait(timeout=5)


def test_readiness_accepts_high_numbered_pipe_without_owning_the_stream():
    import fcntl
    read_fd, write_fd = os.pipe()
    try:
        high_fd = fcntl.fcntl(read_fd, fcntl.F_DUPFD_CLOEXEC, 1024)
        with os.fdopen(high_fd) as stdout:
            os.write(write_fd, b'ready\n')
            ready(SimpleNamespace(stdout=stdout))
            assert not stdout.closed
    finally:
        os.close(read_fd)
        os.close(write_fd)


@pytest.mark.parametrize('message,available,error', [
    ('ready\n', True, None),
    ('wrong\n', True, AssertionError),
    ('', True, AssertionError),
    ('ready\n', False, AssertionError),
    ('ready\n', OSError('readiness failed'), OSError),
])
def test_readiness_preserves_wait_errors_and_closes_its_selector(monkeypatch, message, available, error):
    stdout = StringIO(message)
    class Selector:
        closed = False
        def __enter__(self): return self
        def __exit__(self, *args): self.closed = True
        def register(self, stream, events):
            assert stream is stdout and events == selectors.EVENT_READ
        def select(self, timeout):
            assert timeout == 10
            if isinstance(available, Exception): raise available
            return [object()] if available else []
    selector = Selector()
    monkeypatch.setattr(selectors, 'DefaultSelector', lambda: selector)
    proc = SimpleNamespace(stdout=stdout)
    if error:
        with pytest.raises(error) as failure:
            ready(proc)
        if available is False:
            assert 'Isolated process did not start in time' in str(failure.value)
            assert stdout.tell() == 0
        elif isinstance(available, Exception):
            assert failure.value is available
        elif message:
            assert message.strip() in str(failure.value)
    else:
        ready(proc)
    assert selector.closed
    assert not stdout.closed


def test_idle_unclean_exit_opens_paused_without_rewriting_saved_work(tmp_path):
    directory,db=workspace(tmp_path);runtime=RuntimeControl(db);before=preserved(db)
    version=runtime.control()['version'];policy=runtime.control()['policy_version']
    with local_api_session(directory):
        assert runtime.control()['state']=='draining'
        assert runtime.control()['version']==version+1
        assert runtime.control()['policy_version']==policy
        assert runtime.control()['reason'].startswith('Local startup after verified owner exit:')
        assert preserved(db)==before
    # A normal paused start adds neither a new allowance nor another drain event.
    with local_api_session(directory):assert runtime.control()['version']==version+1


def test_two_apis_cannot_own_the_same_selected_workspace(tmp_path):
    directory,db=workspace(tmp_path)
    with local_api_session(directory):
        version=RuntimeControl(db).control()['version']
        with pytest.raises(RuntimeError,match='Another API'):
            with local_api_session(directory):pytest.fail('Second API must not enter')
        assert RuntimeControl(db).control()['version']==version


def test_live_old_owner_is_refused_and_killed_work_is_never_settled(tmp_path):
    directory,db=workspace(tmp_path)
    code='''
import os,time
from pathlib import Path
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.service import AccountedModelService,ModelRequest
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
db=Database(Path(os.environ['FIXTURE_DIR'])/'case.db');repo=CaseRepository(db)
case=db.fetch_one('SELECT id FROM cases')['id']
class Waiting(OpenAICompatibleProvider):
    def __init__(self):self.model_id='offline-restart-test'
    def complete(self,request):
        print('ready',flush=True)
        time.sleep(60)
AccountedModelService(repo,Waiting()).complete(ModelRequest(task='decision',case_id=case,
    prompt='Synthetic request only',response_schema={}),operation_key='unknown-restart')
'''
    proc=spawn(code,directory)
    try:
        ready(proc);before=preserved(db)
        with pytest.raises(AdmissionDenied,match='still owns'):
            with local_api_session(directory):pytest.fail('Live owner must not be replaced')
        assert RuntimeControl(db).control()['state']=='accepting'
        proc.kill();proc.wait(timeout=5)
        with local_api_session(directory):
            assert RuntimeControl(db).control()['state']=='draining'
            assert preserved(db)==before
            assert db.fetch_one('SELECT state,actual_units FROM runtime_operations')=={'state':'running','actual_units':None}
            assert db.fetch_one('SELECT status FROM budget_reservations')['status']=='reserved'
    finally:terminate(proc)


@pytest.mark.parametrize('owner',[None,'exec_'+'0'*32])
def test_missing_owner_proof_does_not_become_proof_of_exit(tmp_path,owner):
    directory,db=workspace(tmp_path);runtime=RuntimeControl(db)
    case=db.fetch_one('SELECT id FROM cases')['id']
    runtime.acquire(CaseRepository(db),kind='model',key='synthetic-unproven',case_id=case,units=10)
    db.execute('UPDATE runtime_operations SET owner_id=?',(owner,))
    before=preserved(db)
    with pytest.raises(AdmissionDenied,match='cannot be verified'):
        with local_api_session(directory):pytest.fail('Unknown ownership must remain blocked')
    assert runtime.control()['state']=='accepting' and preserved(db)==before


def test_api_lock_rejects_symlinks_and_shared_permissions(tmp_path):
    directory,db=workspace(tmp_path);target=tmp_path/'keep.txt';target.write_text('Keep exact')
    lock=directory/'api-owner.lock';lock.symlink_to(target)
    with pytest.raises(OSError):
        with local_api_session(directory):pytest.fail('Never follow a lock symlink')
    assert target.read_text()=='Keep exact'
    lock.unlink();lock.write_text('');lock.chmod(0o644)
    with pytest.raises(ValueError,match='owner-only'):
        with local_api_session(directory):pytest.fail('Shared lock must be refused')
    assert RuntimeControl(db).control()['state']=='accepting'


def test_an_exception_during_server_start_still_leaves_dispatch_paused(tmp_path):
    directory,db=workspace(tmp_path);runtime=RuntimeControl(db)
    actor=AccessService(db).ensure_development_principal().id
    before=preserved(db)
    with pytest.raises(RuntimeError,match='synthetic failure'):
        with local_api_session(directory):
            runtime.resume(actor=actor,expected_version=runtime.control()['version'],reason='Explicit synthetic test resume')
            raise RuntimeError('synthetic failure')
    assert runtime.control()['state']=='draining' and preserved(db)==before


SERVER='''
import os,socket
from pathlib import Path
import uvicorn
from saqr.api import app as api
from saqr.api import local_workspace
from saqr.controls.access import AccessService
from saqr.model_service.service import UnavailableModelService
from saqr.integrations.search.replay import DisabledSearchAdapter
def blocked(*args,**kwargs):raise AssertionError('External connections are disabled')
socket.socket.connect=blocked
root=Path(os.environ['FIXTURE_DIR']);original_factory=api.create_app
def fixture_app():
    result=original_factory(database_path=root/'case.db',document_path=root/'documents',
        mailbox_path=root/'mailbox',model_service=UnavailableModelService(),search_adapter=DisabledSearchAdapter())
    AccessService(result.state.database).ensure_development_principal()
    return result
api.create_app=fixture_app
local_workspace.create_local_workspace=lambda directory:fixture_app()
original_config=uvicorn.Config
def config(*args,**kwargs):
    kwargs['port']=0
    return original_config(*args,**kwargs)
uvicorn.Config=config
original_startup=uvicorn.Server.startup
async def startup(self,*args,**kwargs):
    await original_startup(self,*args,**kwargs)
    print('ready',flush=True)
uvicorn.Server.startup=startup
if os.environ.get('SELECTED')=='yes':os.environ['SAQR_LOCAL_BUYER_WORKSPACE']=str(root)
else:os.environ.pop('SAQR_LOCAL_BUYER_WORKSPACE',None)
api.run()
'''


@pytest.mark.parametrize('selected',['yes','no'])
def test_real_terminal_hangup_pauses_the_api_before_exit(tmp_path,selected):
    directory,db=workspace(tmp_path);proc=spawn(SERVER,directory,SELECTED=selected)
    try:
        ready(proc);runtime=RuntimeControl(db)
        if runtime.control()['state']=='draining':
            runtime.resume(actor='principal_development_owner',expected_version=runtime.control()['version'],
                           reason='Explicit synthetic terminal-close test')
        proc.send_signal(signal.SIGHUP);proc.wait(timeout=5)
        assert proc.returncode==0
        assert runtime.control()['state']=='draining'
    finally:terminate(proc)


def test_real_killed_api_restarts_paused_without_resetting_cases(tmp_path):
    directory,db=workspace(tmp_path);proc=spawn(SERVER,directory,SELECTED='yes')
    try:
        ready(proc);runtime=RuntimeControl(db)
        runtime.resume(actor='principal_development_owner',expected_version=runtime.control()['version'],
                       reason='Explicit synthetic crash test')
        proc.kill();proc.wait(timeout=5)
        assert runtime.control()['state']=='accepting'
        before=preserved(db)
        proc=spawn(SERVER,directory,SELECTED='yes');ready(proc)
        assert runtime.control()['state']=='draining'
        # Startup's existing local identity refresh changes its timestamp only.
        after=preserved(db)
        before.pop('principals');after.pop('principals')
        assert before==after
        proc.send_signal(signal.SIGHUP);proc.wait(timeout=5)
    finally:terminate(proc)

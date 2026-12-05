"""The image command uses native stop/drain without exposing personal login."""
import json
from hashlib import sha256
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

from saqr.api import app as api
from saqr.controls.local_workspace import SELECTION
from saqr.controls.operations import RuntimeControl
from saqr.storage.database import Database

ROOT = Path(__file__).parents[2]


def fixture_environment(folder):
    env = {key: value for key, value in os.environ.items() if not key.startswith('SAQR_')}
    return {**env, 'PYTHONPATH': str(ROOT / 'backend/src'),
            'SAQR_ENV': 'development', 'SAQR_AUTH_MODE': 'development',
            'SAQR_DATABASE_PATH': str(folder / 'case.db'),
            'SAQR_DOCUMENT_PATH': str(folder / 'documents'),
            'SAQR_MAILBOX_PATH': str(folder / 'mailbox'),
            'SAQR_WEB_PATH': str(folder / 'missing-web'),
            'SAQR_MODEL_INPUT_AED_PER_MILLION': '0',
            'SAQR_MODEL_OUTPUT_AED_PER_MILLION': '0'}


@pytest.mark.parametrize('args,host', [([], '127.0.0.1'), (['--container'], '0.0.0.0')])
def test_both_native_modes_use_the_same_shutdown_wrapper(tmp_path, monkeypatch, args, host):
    import uvicorn
    from saqr.controls import shutdown
    for key in list(os.environ):
        if key.startswith('SAQR_'): monkeypatch.delenv(key)
    for key, value in fixture_environment(tmp_path).items():
        if key.startswith('SAQR_'): monkeypatch.setenv(key, value)
    calls = []
    monkeypatch.setattr(shutdown, 'shutdown_handler', lambda database: (None, lambda sig, frame: calls.append(('drain', sig))))

    class Server:
        def __init__(self, config):
            assert config.host == host
            assert not config.proxy_headers
            assert config.timeout_graceful_shutdown == 30
        def handle_exit(self, sig, frame): calls.append(('exit', sig))
        def run(self): self.handle_exit(signal.SIGTERM, None)

    monkeypatch.setattr(uvicorn, 'Server', Server)
    api.run(args)
    assert calls == [('drain', signal.SIGTERM), ('exit', signal.SIGTERM)]
    assert 'CMD ["saqr-api", "--container"]' in (ROOT / 'deploy/Dockerfile').read_text()


@pytest.mark.parametrize('settings', [
    {SELECTION: '/constructed/not-opened'},
    {'SAQR_AUTH_MODE': 'local'},
    {'SAQR_ENV': 'production', 'SAQR_AUTH_MODE': 'development'},
    {'SAQR_ENV': 'production', 'SAQR_AUTH_MODE': 'oidc'},
])
def test_container_refuses_personal_modes_and_unready_production_before_open(monkeypatch, settings):
    for key in list(os.environ):
        if key.startswith('SAQR_'): monkeypatch.delenv(key)
    for key, value in settings.items(): monkeypatch.setenv(key, value)
    monkeypatch.setattr(api, 'create_app', lambda **kw: pytest.fail('No store may open'))
    from saqr.api import local_workspace
    monkeypatch.setattr(local_workspace, 'create_local_workspace', lambda selected: pytest.fail('No personal workspace may open'))
    with pytest.raises(SystemExit): api.run(['--container'])


def wait_for_file(path, process, seconds=10):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if path.exists(): return
        if process.poll() is not None:
            raise AssertionError(process.communicate()[1])
        time.sleep(.02)
    raise AssertionError('Disposable process did not reach its expected boundary')


@pytest.mark.parametrize('blocked_startup', [False, True])
def test_image_entrypoint_sigterm_drains_separate_worker_and_preserves_unknown_usage(tmp_path, blocked_startup):
    # Real native Server.run and signals; only the socket port and provider are
    # injected. Port zero avoids the normal app and all external sockets fail.
    code = '''
import json,os,socket,time,threading
from contextlib import asynccontextmanager
from pathlib import Path
import uvicorn
from saqr.api import app as api
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest,ModelResponse,model_attribution
def forbidden(*args,**kwargs):raise AssertionError('No outbound fixture sockets')
socket.socket.connect=forbidden
folder=Path(os.environ['FIXTURE_ROOT'])
class Waiting(OpenAICompatibleProvider):
    def __init__(self):self.model_id='offline-waiting'
    def complete(self,request):
        if request.prompt=='Seed retained receipt':
            return ModelResponse({'text':'Constructed prior result'},'openai_compatible',self.model_id,'fixture',1,input_units=1,output_units=1,finish_reason='stop')
        (folder/'blocked.json').write_text(json.dumps({'case':request.case_id}))
        time.sleep(60)
original=api.create_app
def create(**kwargs):
    app=original(model_service=Waiting(),**kwargs);db=app.state.database
    repo=app.state.repository
    case=repo.create_case(title='Synthetic image shutdown',description='Offline process test',category='test',jurisdiction='UAE',language='en',mandate={'operating_budget':'0'},completion={},requirements=[],unresolved=[],data_label='development_fixture')
    prior=app.state.flow.model.complete(ModelRequest(task='decision',case_id=case,prompt='Seed retained receipt',response_schema={}),operation_key='retained-before-stop')
    app.state.flow.model.record_outcome(case,model_attribution(prior),'succeeded')
    with db.transaction() as con:
        con.execute("UPDATE runtime_control SET version=version+1,policy_json=json_set(policy_json,'$.drain_seconds',1)")
    @asynccontextmanager
    async def lifespan(application):
        thread=threading.Thread(target=lambda: app.state.flow.model.complete(ModelRequest(task='decision',case_id=case,prompt='Fixture only',response_schema={}),operation_key='held-native-api'))
        thread.start()
        if os.environ['FIXTURE_BLOCK_STARTUP']=='1':time.sleep(60)
        yield
    app.router.lifespan_context=lifespan
    return app
api.create_app=create
config=uvicorn.Config
def ephemeral(*args,**kwargs):
    assert kwargs['host']=='0.0.0.0'
    kwargs['port']=0
    return config(*args,**kwargs)
uvicorn.Config=ephemeral
api.run(['--container'])
'''
    probe = '''
import json,os,time
from pathlib import Path
from saqr.controls.operations import AdmissionDenied,RuntimeControl
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
folder=Path(os.environ['FIXTURE_ROOT']);db=Database(folder/'case.db');runtime=RuntimeControl(db)
case=json.loads((folder/'blocked.json').read_text())['case']
(folder/'worker-ready').write_text('ready')
deadline=time.monotonic()+10
while time.monotonic()<deadline:
    if runtime.snapshot()['state']=='draining':
        try:runtime.acquire(CaseRepository(db),kind='source',key='after-api-stop',case_id=case)
        except AdmissionDenied:
            (folder/'worker-result.json').write_text(json.dumps({'dispatch_denied':True,'state':'draining'}));break
        raise AssertionError('Separate worker admitted new work after API stop')
    time.sleep(.02)
else:raise AssertionError('Separate worker did not observe API drain')
'''
    env = {**fixture_environment(tmp_path), 'FIXTURE_ROOT': str(tmp_path),
           'FIXTURE_BLOCK_STARTUP': '1' if blocked_startup else '0'}
    processes = []
    try:
        server = subprocess.Popen([sys.executable, '-c', code], env=env, cwd=ROOT,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        processes.append(server)
        wait_for_file(tmp_path / 'blocked.json', server)
        db = Database(tmp_path / 'case.db')
        before_rows = db.fetch_all('SELECT * FROM model_calls ORDER BY rowid')
        before = before_rows[-1]
        reservations = db.fetch_all('SELECT * FROM budget_reservations ORDER BY rowid')
        assert before['dispatch_state'] == 'attempted'
        receipts = {str(path.relative_to(tmp_path)): sha256(path.read_bytes()).hexdigest()
                    for path in (tmp_path / 'model-usage-receipts').rglob('*.json')}
        assert receipts
        worker = subprocess.Popen([sys.executable, '-c', probe], env=env, cwd=ROOT,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        processes.append(worker)
        wait_for_file(tmp_path / 'worker-ready', worker)
        began = time.monotonic()
        server.send_signal(signal.SIGTERM)
        server.wait(timeout=5)
        assert time.monotonic() - began < 5
        # Uvicorn can re-raise the captured OS signal after its normal shutdown;
        # blocked shutdown instead reaches the existing native forced-exit timer.
        assert server.returncode in {-signal.SIGTERM, 128 + signal.SIGTERM}
        if blocked_startup: assert server.returncode == 128 + signal.SIGTERM
        worker.wait(timeout=5)
        assert worker.returncode == 0, worker.communicate()[1]
        assert json.loads((tmp_path / 'worker-result.json').read_text()) == {'dispatch_denied': True, 'state': 'draining'}
        runtime = RuntimeControl(db)
        assert runtime.snapshot()['state'] == 'draining'
        assert db.fetch_all('SELECT * FROM budget_reservations ORDER BY rowid') == reservations
        after = db.fetch_all('SELECT * FROM model_calls ORDER BY rowid')[-1]
        assert after['input_units'] is None and after['output_units'] is None
        assert db.fetch_all('SELECT * FROM model_calls ORDER BY rowid') == before_rows
        assert {name: sha256((tmp_path / name).read_bytes()).hexdigest() for name in receipts} == receipts
        runtime.recover()
        row = db.fetch_one("SELECT * FROM runtime_operations WHERE state='uncertain'")
        assert row['state'] == 'uncertain' and row['reserved_units'] > 0 and row['actual_units'] is None
        assert db.fetch_one('SELECT COUNT(*) n FROM runtime_operations')['n'] == 2
        assert db.fetch_all('SELECT * FROM budget_reservations ORDER BY rowid') == reservations
    finally:
        for process in processes:
            if process.poll() is None: process.kill()
            process.communicate(timeout=5)

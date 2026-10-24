import importlib.util
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import pytest

from saqr.controls.operations import RuntimeControl
from saqr.storage.database import Database

ROOT=Path(__file__).parents[2]


def test_real_forced_exit_closes_dispatch_and_keeps_unknown_work(tmp_path):
    code='''
import os,time
from saqr.storage.database import Database,json_text
from saqr.storage.repository import CaseRepository
from saqr.controls.operations import RuntimeControl
from saqr.controls.shutdown import install_worker_shutdown
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import AccountedModelService,ModelRequest
db=Database(os.environ['FIXTURE_DB']);db.migrate();repo=CaseRepository(db)
case=repo.create_case(title='Synthetic shutdown',description='Constructed private subprocess test only',category='test',jurisdiction='UAE',language='en',mandate={'operating_budget':'0'},completion={},requirements=[],unresolved=[],data_label='development_fixture')
runtime=RuntimeControl(db);runtime.control()
with db.transaction() as con:
    con.execute("UPDATE runtime_control SET version=version+1,policy_json=json_set(policy_json,'$.drain_seconds',1)")
install_worker_shutdown(db)
class Waiting(OpenAICompatibleProvider):
    def __init__(self):self.model_id='offline-waiting'
    def complete(self,request):
        print('dispatched',flush=True)
        time.sleep(60)
model=AccountedModelService(repo,Waiting())
model.complete(ModelRequest(task='decision',case_id=case,prompt='Fixture only',response_schema={}),operation_key='held')
'''
    proc=subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,
        env={**os.environ,'FIXTURE_DB':str(tmp_path/'saqr.db'),'PYTHONPATH':str(ROOT/'backend/src'),
             'SAQR_MODEL_INPUT_AED_PER_MILLION':'0','SAQR_MODEL_OUTPUT_AED_PER_MILLION':'0'})
    try:
        assert proc.stdout.readline().strip()=='dispatched'
        began=time.monotonic();proc.send_signal(signal.SIGTERM);proc.wait(timeout=5)
        assert time.monotonic()-began<5
        db=Database(tmp_path/'saqr.db');runtime=RuntimeControl(db)
        assert runtime.snapshot()['state']=='draining'
        runtime.recover()
        row=db.fetch_one('SELECT * FROM runtime_operations')
        assert row['state']=='uncertain' and row['reserved_units']>0 and row['actual_units'] is None
        assert db.fetch_one('SELECT status FROM budget_reservations')['status']=='reserved'
    finally:
        if proc.poll() is None:proc.kill();proc.wait()


def test_isolated_restore_never_overwrites_newer_usage():
    spec=importlib.util.spec_from_file_location('rehearse',ROOT/'scripts/rehearse_course_runtime.py')
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    report=tool.rehearse()
    assert report['receipts_and_rows_preserved'] and report['owner_exit_proven']
    assert report['older_backup_overwrite_refused'] and report['later_model_calls_retained']==2
    assert report['later_committed_aed']=='0.3'
    assert report['previous_source_on_upgraded_fixture']=={'source_read_ok':True,'model_dispatch_disabled':True,'newer_calls_preserved':2}
    assert not report['target_host_validated'] and not report['container_built']


def test_fixture_preparation_refuses_existing_runtime_files(tmp_path):
    spec=importlib.util.spec_from_file_location('rehearse_guard',ROOT/'scripts/rehearse_course_runtime.py')
    tool=importlib.util.module_from_spec(spec);spec.loader.exec_module(tool)
    marker=tmp_path/'saqr.db';marker.write_bytes(b'Existing runtime must never be opened')
    with pytest.raises(ValueError,match='empty disposable'):
        tool.fixture_child(tmp_path)
    assert marker.read_bytes()==b'Existing runtime must never be opened'
    assert list(tmp_path.iterdir())==[marker]

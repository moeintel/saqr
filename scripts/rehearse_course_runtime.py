"""Isolated fixture-only restart/restore rehearsal. No runtime-path option exists."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from saqr.controls.access import AccessService
from saqr.controls.budget import reserve,settle
from saqr.model_service.lifecycle import owner_has_exited
from saqr.model_service.service import AccountedModelService,ReplayModelService,ModelRequest,model_attribution
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow

ROOT=Path(__file__).resolve().parents[1]
PREDECESSOR='f80d53692a0f4afb2fcee9b693924affaae254c9'


def hashes(folder):
    return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}


def restore_new(bundle,destination):
    if destination.exists():raise ValueError('Restore only to a new isolated directory; never replace later usage or owner proofs')
    shutil.copytree(bundle,destination)
    return CaseRepository(Database(destination/'saqr.db'))


def replay(repo,case,key):
    model=AccountedModelService(repo,ReplayModelService({'decision':{'text':'Constructed rehearsal only'}}))
    result=model.complete(ModelRequest(task='decision',case_id=case,prompt='Fixture-only recovery rehearsal',response_schema={}),operation_key=key)
    model.record_outcome(case,model_attribution(result),'succeeded')


def fixture_child(folder):
    if folder.is_symlink() or not folder.is_dir() or any(folder.iterdir()):
        raise ValueError('Fixture preparation requires an empty disposable directory; existing files are never opened')
    old=folder/'old-migrations';old.mkdir()
    for p in (ROOT/'backend/migrations').glob('*.sql'):
        if p.name<'030_runtime_controls.sql':shutil.copyfile(p,old/p.name)
    db=Database(folder/'saqr.db',migrations_path=old);db.migrate();repo=CaseRepository(db)
    case=CaseFlow(repo,model=ReplayModelService({})).create_development_scenario()
    model=AccountedModelService(repo,ReplayModelService({'decision':{'text':'Constructed pre-upgrade receipt'}}))
    response=model.complete(ModelRequest(task='decision',case_id=case,prompt='Constructed old-schema receipt',response_schema={}),operation_key='before-upgrade')
    model.record_outcome(case,model_attribution(response),'succeeded')
    with db.transaction() as con:
        con.execute("UPDATE cases SET mandate_json=json_set(mandate_json,'$.operating_budget','1') WHERE id=?",(case,))
        rid=reserve(con,case,'fixture-old-charge','fixture_rehearsal','0.1');settle(con,rid,'0.1')
    return case


def rehearse():
    from saqr.controls.operations import RuntimeControl
    with TemporaryDirectory(prefix='saqr-course-rehearsal-') as root:
        root=Path(root);root.chmod(0o700);source=root/'source';source.mkdir(mode=0o700)
        old_source=root/'previous-source';old_source.mkdir()
        if (ROOT/'HANDOFF_MANIFEST.json').is_file():
            # A source handoff has no Git history. Its sealed predecessor is the same exact input.
            receipt=json.loads((ROOT/'docs/handoff/RECOVERY_SOURCE.json').read_text())
            if receipt['predecessor']!=PREDECESSOR or receipt['archive']!='test-recovery-predecessor.tar.gz':
                raise ValueError('The packaged recovery predecessor identity changed')
            packed=(ROOT/'docs/handoff'/receipt['archive']).read_bytes()
            if hashlib.sha256(packed).hexdigest()!=receipt['sha256']:
                raise ValueError('The packaged recovery predecessor bytes changed')
            import gzip
            archive=gzip.decompress(packed)
        else:
            archive=subprocess.run(['git','-C',str(ROOT),'archive',PREDECESSOR,'backend/src'],capture_output=True,check=True,timeout=30).stdout
        with tarfile.open(fileobj=io.BytesIO(archive)) as source_archive:
            source_archive.extractall(old_source,filter='data')
        child=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--fixture-child',str(source)],capture_output=True,text=True,timeout=60,
                             env={**os.environ,'PYTHONPATH':str(old_source/'backend/src')})
        if child.returncode:raise RuntimeError('Isolated fixture preparation failed: '+child.stderr)
        case=child.stdout.strip();db=Database(source/'saqr.db');repo=CaseRepository(db)
        before_rows=db.fetch_all('SELECT * FROM model_calls')
        schema_before=[r['version'] for r in db.fetch_all('SELECT version FROM schema_migrations ORDER BY version')]
        db.migrate()
        upgraded_rows=db.fetch_all('SELECT * FROM model_calls')
        assert [{k: row[k] for k in before} for row,before in zip(upgraded_rows,before_rows,strict=True)]==before_rows
        assert all(row['role_contract_version']==1 and row['capability'] is None for row in upgraded_rows)
        actor=AccessService(db).ensure_development_principal().id
        control=RuntimeControl(db);state=control.snapshot()
        control.set_draining(actor=actor,reason='All isolated predecessor writers exited; fixture backup',expected_version=state['version'])
        assert RuntimeControl(db).snapshot()['in_flight']==0
        owners=db.fetch_all('SELECT DISTINCT execution_owner_id FROM model_calls WHERE execution_owner_id IS NOT NULL')
        assert owners and all(owner_has_exited(db.path,r['execution_owner_id']) for r in owners)
        bundle=root/'bundle';bundle.mkdir(mode=0o700)
        with sqlite3.connect(f'file:{db.path}?mode=ro',uri=True) as original,sqlite3.connect(bundle/'saqr.db') as target:
            original.backup(target)
        shutil.copytree(source/'model-usage-receipts',bundle/'model-usage-receipts')
        receipt_hashes=hashes(bundle/'model-usage-receipts')
        restored=restore_new(bundle,root/'restored')
        with restored.database.read_snapshot() as con:
            assert con.execute('PRAGMA quick_check').fetchone()[0]=='ok'
            con.execute("CREATE VIRTUAL TABLE temp.fts_probe USING fts5(text)")
        assert hashes(root/'restored/model-usage-receipts')==receipt_hashes
        assert restored.database.fetch_all('SELECT * FROM model_calls')==db.fetch_all('SELECT * FROM model_calls')
        actor=AccessService(db).ensure_development_principal().id;runtime=RuntimeControl(db);state=runtime.snapshot()
        runtime.resume(actor=actor,reason='Synthetic post-upgrade accounting test',expected_version=state['version'])
        replay(repo,case,'after-upgrade')
        with db.transaction() as con:
            rid=reserve(con,case,'fixture-new-charge','fixture_rehearsal','0.2');settle(con,rid,'0.2')
        after=db.fetch_all('SELECT * FROM model_calls')
        try:restore_new(bundle,source)
        except ValueError:pass
        else:raise AssertionError('Unsafe rollback overwrote later history')
        assert db.fetch_all('SELECT * FROM model_calls')==after
        assert len(after)==2
        assert repo.get_case_view(case)['operating_budget']['committed_aed']=='0.3'
        # Run exact retained predecessor source against the upgraded fixture.
        # No old database is restored and the provider is explicitly disabled.
        previous_code='''
import json,sys
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.model_service.service import AccountedModelService,UnavailableModelService
db=Database(sys.argv[1]);repo=CaseRepository(db)
before=db.fetch_all('SELECT * FROM model_calls')
model=AccountedModelService(repo,UnavailableModelService())
assert model.kind=='unavailable'
view=repo.get_case_view(sys.argv[2])
assert view['operating_budget']['committed_aed']=='0.3'
assert db.fetch_all('SELECT * FROM model_calls')==before
print(json.dumps({'source_read_ok':True,'model_dispatch_disabled':True,'newer_calls_preserved':len(before)}))
'''
        previous=subprocess.run([sys.executable,'-c',previous_code,str(db.path),case],cwd=old_source,capture_output=True,text=True,timeout=60,
                                env={**os.environ,'PYTHONPATH':str(old_source/'backend/src')})
        if previous.returncode:raise RuntimeError('Predecessor-source fixture rehearsal failed: '+previous.stderr)
        previous_result=json.loads(previous.stdout)
        assert db.fetch_all('SELECT * FROM model_calls')==after
        candidate={}
        for parent,pattern in [('backend/src','*.py'),('backend/migrations','*.sql'),('web/src','*.js'),('web/src','*.css'),('evaluations','*.py'),('scripts','*.py')]:
            for p in sorted((ROOT/parent).rglob(pattern)):candidate[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
        for name in ('backend/uv.lock','web/package-lock.json','deploy/requirements.lock','deploy/Dockerfile','deploy/docker-compose.yml'):
            p=ROOT/name;candidate[name]=hashlib.sha256(p.read_bytes()).hexdigest()
        return {'data_label':'development_fixture','sqlite_version':sqlite3.sqlite_version,'fts5':True,
                'upgraded_from':schema_before[-1],'migration':'035_four_role_contract','pre_upgrade_model_rows_unchanged':True,
                'owner_exit_proven':True,'restore_to_new_directory':True,'receipts_and_rows_preserved':True,
                'later_model_calls_retained':len(after),'later_committed_aed':'0.3',
                'older_backup_overwrite_refused':True,'candidate_digest':hashlib.sha256(json.dumps(candidate,sort_keys=True).encode()).hexdigest(),
                'previous_source_revision':PREDECESSOR,'previous_source_archive_sha256':hashlib.sha256(archive).hexdigest(),
                'previous_source_on_upgraded_fixture':previous_result,
                'candidate_files':candidate,'container_built':False,'target_host_validated':False,
                'claim_limit':'Synthetic local storage/accounting and predecessor-source rehearsal only. No provider, private runtime, actual target-host deployment or released-binary rollback was executed.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--fixture-child',type=Path);parser.add_argument('--output',type=Path);args=parser.parse_args()
    if args.fixture_child:print(fixture_child(args.fixture_child))
    else:
        result=rehearse();text=json.dumps(result,indent=2)+'\n'
        if args.output:args.output.write_text(text)
        else:print(text)

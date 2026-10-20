"""Synthetic bundles only: path safety, frozen input and commit/recovery boundaries."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest
from saqr.controls.local_accounts import LocalAccounts
from saqr.controls.identity import IdentityService,AuthSettings
from saqr.controls.settings import SettingsService
from saqr.controls.access import AccessService
from saqr.storage.database import Database


@pytest.fixture
def importer():
    spec=importlib.util.spec_from_file_location('private_import_cli',Path(__file__).parents[2]/'scripts/import_private_directory.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


@pytest.fixture
def prepared(tmp_path,importer):
    source=tmp_path/'source.xlsx';source.write_bytes(b'Fictional export with no personal data')
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    row={k:None for k in importer.SOURCE_FIELDS};row.update({'Source Excel row':3,'SUPPLIER_NUMBER':'1','SUPPLIER_NAME':'Fictional event studio','SUPPLIER_TYPE':'Supplier'})
    fields={'Access Scope':'Restricted'}
    payloads=[{'kind':'Suppliers','fields':{**fields,'Supplier ID':'MBZ-1','Supplier Name':row['SUPPLIER_NAME'],'Products or Services':'Not provided in the ERP export.','Relationship Status':'Needs review','Notes':json.dumps({'source_sha256':digest})}},
              {'kind':'Evidence','fields':{**fields,'Evidence ID':'EV1','Supplier ID':'MBZ-1','Source Type':'Buyer record','Source Title':'Fictional record','Source Reference':'source:'+digest,'Exact Passage or Observation':json.dumps({k:row[k] for k in importer.SEARCH_FIELDS},ensure_ascii=False,sort_keys=True),'Permission or Reuse Basis':'Synthetic test only','Review Status':'Unreviewed','Notes':json.dumps({'non_bank_source_rows':[row]})}},
              {'kind':'Contacts','fields':{**fields,'Contact ID':'CON1','Supplier ID':'MBZ-1','Contact Name':'Fictional contact','Evidence ID':'EV1'}}]
    bundle=tmp_path/'bundle.json';bundle.write_text(json.dumps(payloads));bundle.chmod(0o600)
    db=Database(tmp_path/'saqr.db');db.migrate();owner=LocalAccounts(db).create('owner','fictional purple orchard river')
    SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(owner)
    IdentityService(db,AccessService(db),AuthSettings(environment='development',mode='local')).issue_session(AccessService(db).get_principal(owner))
    return {'db':db,'source':source,'bundle':bundle,'payloads':payloads,'source_hash':digest,'bundle_hash':hashlib.sha256(bundle.read_bytes()).hexdigest(),'backup':tmp_path/'before.db','receipt':tmp_path/'receipt.json'}


def invoke(module,p,monkeypatch,**overrides):
    values={'database':p['db'].path,'username':'owner','bundle':p['bundle'],'source-file':p['source'],'source-sha256':p['source_hash'],'bundle-sha256':p['bundle_hash'],'expected-suppliers':1,'expected-contacts':1,'backup':p['backup'],'receipt':p['receipt'],**overrides}
    argv=['import_private_directory']
    for k,v in values.items():argv.extend(['--'+k,str(v)])
    monkeypatch.setattr(sys,'argv',argv);module.main()


@pytest.mark.parametrize('alias',['database','bundle','source','backup'])
def test_receipt_cannot_replace_any_input_or_backup(importer,prepared,monkeypatch,alias):
    target=prepared['db'].path if alias=='database' else prepared[alias]
    before=prepared['db'].fetch_one('SELECT count(*) n FROM directory_records')['n']
    with pytest.raises(ValueError,match='distinct paths'):invoke(importer,prepared,monkeypatch,receipt=target)
    assert prepared['db'].fetch_one('SELECT count(*) n FROM directory_records')['n']==before
    assert not prepared['backup'].exists()


def test_backups_and_receipts_cannot_enter_git(importer,prepared,tmp_path,monkeypatch):
    repo=tmp_path/'repo';repo.mkdir();(repo/'.git').mkdir()
    for key in ['backup','receipt']:
        with pytest.raises(ValueError,match='outside Git'):invoke(importer,prepared,monkeypatch,**{key:repo/(key+'.json')})
    assert not prepared['backup'].exists()


def test_symlink_and_hardlink_paths_are_rejected(importer,prepared,tmp_path,monkeypatch):
    symlink=tmp_path/'link.json';symlink.symlink_to(prepared['bundle'])
    with pytest.raises(ValueError,match='symlinks'):invoke(importer,prepared,monkeypatch,bundle=symlink)
    hardlink=tmp_path/'hardlink.json';hardlink.hardlink_to(prepared['bundle'])
    with pytest.raises(ValueError,match='alias'):invoke(importer,prepared,monkeypatch,receipt=hardlink)


def test_runtime_db_inside_git_must_be_ignored_and_untracked(importer,prepared,tmp_path):
    repo=tmp_path/'repo';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
    (repo/'var').mkdir();db=repo/'var/saqr.db';db.write_bytes(b'fictional database placeholder')
    (repo/'.gitignore').write_text('var/*.db\n')
    importer.validate_paths(db,prepared['bundle'],prepared['source'],prepared['backup'],prepared['receipt'])
    subprocess.run(['git','-C',str(repo),'add','-f','var/saqr.db'],check=True)
    with pytest.raises(ValueError,match='ignored and untracked'):importer.validate_paths(db,prepared['bundle'],prepared['source'],prepared['backup'],prepared['receipt'])


def test_changed_cleaned_payload_or_contact_count_stops_before_backup(importer,prepared,monkeypatch):
    prepared['bundle'].write_text(prepared['bundle'].read_text()+' ')
    with pytest.raises(ValueError,match='reviewed private preview'):invoke(importer,prepared,monkeypatch)
    assert not prepared['backup'].exists()
    prepared['bundle_hash']=hashlib.sha256(prepared['bundle'].read_bytes()).hexdigest()
    with pytest.raises(ValueError,match='counts differ'):invoke(importer,prepared,monkeypatch,**{'expected-contacts':2})
    assert not prepared['backup'].exists()


def test_logout_during_backup_stops_before_any_import_write(importer,prepared,monkeypatch):
    backup=importer.backup
    def revoke(*args):
        backup(*args);prepared['db'].execute("UPDATE auth_sessions SET revoked_at='2026-01-01T00:00:00+00:00'")
    monkeypatch.setattr(importer,'backup',revoke)
    with pytest.raises(PermissionError,match='changed or expired'):invoke(importer,prepared,monkeypatch)
    assert prepared['backup'].exists()
    assert not prepared['db'].fetch_one('SELECT 1 FROM directory_records')


def test_receipt_failure_reports_commit_and_safe_replay_recovers(importer,prepared,monkeypatch,tmp_path):
    replace=importer.os.replace
    monkeypatch.setattr(importer.os,'replace',lambda *_:(_ for _ in ()).throw(OSError('Synthetic failure')))
    with pytest.raises(SystemExit,match='Import committed'):invoke(importer,prepared,monkeypatch)
    assert prepared['db'].fetch_one('SELECT count(*) n FROM directory_records')['n']==3
    assert not prepared['receipt'].exists() and not list(tmp_path.glob('.saqr-import-*'))
    monkeypatch.setattr(importer.os,'replace',replace)
    invoke(importer,prepared,monkeypatch,backup=tmp_path/'before-replay.db')
    result=json.loads(prepared['receipt'].read_text());assert result['replayed'] and result['bundle_sha256']==prepared['bundle_hash']
    assert prepared['db'].fetch_one('SELECT count(*) n FROM directory_records')['n']==3
    assert prepared['db'].fetch_one('SELECT count(*) n FROM directory_versions')['n']==3
    assert prepared['receipt'].stat().st_mode&0o077==0


def test_backup_closes_both_connections_before_return(importer,prepared,tmp_path,monkeypatch):
    connections=[];connect=importer.sqlite3.connect
    def capture(*args,**kwargs):
        c=connect(*args,**kwargs);connections.append(c);return c
    monkeypatch.setattr(importer.sqlite3,'connect',capture)
    importer.backup(prepared['db'].path,tmp_path/'closed-backup.db')
    assert len(connections)==2
    for connection in connections:
        with pytest.raises(importer.sqlite3.ProgrammingError):connection.execute('SELECT 1')

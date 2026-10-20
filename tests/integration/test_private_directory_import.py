import hashlib
import json
import pytest
from saqr.controls.local_accounts import LocalAccounts,import_authorization
from saqr.controls.settings import SettingsService
from saqr.controls.access import AccessService
from saqr.storage.directory import InternalDirectory

DIGEST=hashlib.sha256(b'fictional ERP test export').hexdigest()


@pytest.fixture
def directory(repository):
    db=repository.database
    owner=LocalAccounts(db).create('moe','amber orchard quiet harbor')
    SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(owner)
    from saqr.controls.identity import IdentityService,AuthSettings
    IdentityService(db,AccessService(db),AuthSettings(environment='development',mode='local')).issue_session(AccessService(db).get_principal(owner))
    return InternalDirectory(db,owner)


def execute(directory,payloads,**kwargs):
    return directory.import_private_batch(payloads,authorization=import_authorization(directory.database,'moe'),**kwargs)


def batch(ref='ERP1'):
    return [{'kind':'Suppliers','fields':{'Supplier ID':ref,'Supplier Name':'Fictional photography studio','Products or Services':'Not provided in the ERP export.','Relationship Status':'Needs review','Access Scope':'Restricted','Notes':json.dumps({'source_sha256':DIGEST})}},
        {'kind':'Evidence','fields':{'Evidence ID':'EV'+ref,'Supplier ID':ref,'Source Type':'Buyer record','Source Title':'Fictional ERP listing','Source Reference':'source:'+DIGEST,'Exact Passage or Observation':'Fictional photography studio; recorded city Dubai. Service area unknown.','Permission or Reuse Basis':'Offline fictional test','Review Status':'Unreviewed','Access Scope':'Restricted'}},
        {'kind':'Contacts','fields':{'Contact ID':'CON'+ref,'Supplier ID':ref,'Contact Name':'Fictional private contact','Email':'private-contact-marker@example.test','Evidence ID':'EV'+ref,'Access Scope':'Restricted'}}]


def test_atomic_private_import_replay_and_no_shared_development_access(directory):
    result=execute(directory,batch(),source_sha256=DIGEST)
    assert not result['replayed'] and len(result['records'])==3
    again=execute(directory,batch(),source_sha256=DIGEST)
    assert again['replayed'] and again['records']==result['records']
    assert directory.list()['total']==3
    assert directory.search('photography')
    assert not directory.search('private-contact-marker')
    dev=AccessService(directory.database).ensure_development_principal()
    other=InternalDirectory(directory.database,dev.id)
    for record in result['records']:
        with pytest.raises(PermissionError):other.get(record['id'])
    assert not other.search('photography')
    assert not other.list()['items']
    assert not directory.database.fetch_one('SELECT 1 FROM directory_grants')
    assert directory.list(kind='Suppliers')['items'][0]['fields']['Relationship Status']=='Needs review'


def test_any_failed_reference_rolls_back_whole_batch(directory):
    payloads=batch();payloads[-1]['fields']['Supplier ID']='MISSING'
    with pytest.raises((PermissionError,ValueError)):execute(directory,payloads,source_sha256=DIGEST)
    for table in ['directory_records','directory_passages','directory_versions']:
        assert directory.database.fetch_one(f'SELECT count(*) n FROM {table}')['n']==0


@pytest.mark.parametrize('mutation',['shared','qualified','fixture','dated','wrong_source'])
def test_unapproved_import_shapes_rejected_without_writes(directory,mutation):
    payloads=batch()
    if mutation=='shared':payloads[0]['fields']['Access Scope']='Workspace'
    if mutation=='qualified':payloads[0]['fields']['Relationship Status']='Approval recorded'
    if mutation=='fixture':payloads[0]['data_label']='development_fixture'
    if mutation=='dated':payloads[1]['fields']['Observed or Captured Date']='2026-10-20'
    if mutation=='wrong_source':payloads[0]['fields']['Notes']='{}'
    with pytest.raises((ValueError,PermissionError)):execute(directory,payloads,source_sha256=DIGEST)
    assert not directory.database.fetch_one('SELECT 1 FROM directory_records')


def test_collision_or_edited_record_is_not_overwritten(directory):
    result=execute(directory,batch(),source_sha256=DIGEST)
    record=directory.get(result['records'][0]['id'])
    directory.save({'kind':'Suppliers','fields':{**record['fields'],'Notes':'Owner changed this record'},'expected_version':record['version']},record['id'])
    with pytest.raises(ValueError,match='changed'):execute(directory,batch(),source_sha256=DIGEST)
    assert directory.get(record['id'])['fields']['Notes']=='Owner changed this record'


def test_live_or_nondefault_retrieval_configuration_stops_import(directory):
    db=directory.database;row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    cfg=json.loads(row['config_json']);cfg['integrations']['search']['enabled']=True
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json.dumps(cfg),row['id']))
    with pytest.raises(PermissionError,match='live controls'):execute(directory,batch(),source_sha256=DIGEST)
    assert not db.fetch_one('SELECT 1 FROM directory_records')


def test_second_native_buyer_cannot_list_search_or_read_private_import(directory):
    from saqr.storage.database import utc_now
    result=execute(directory,batch(),source_sha256=DIGEST)
    access=AccessService(directory.database)
    stranger=access.upsert_oidc_principal(issuer='https://fictional.example.test',subject='other-buyer',display_name='Other buyer',email=None)
    directory.database.execute('INSERT INTO workspace_roles VALUES (?,?,?,?)',(stranger.id,'buyer','test',utc_now()))
    other=InternalDirectory(directory.database,stranger.id)
    assert other.list()['total']==0 and not other.search('photography')
    for record in result['records']:
        with pytest.raises(PermissionError):other.get(record['id'])


def test_private_cli_projection_rejects_employee_bank_and_invented_text():
    import importlib.util,copy
    from pathlib import Path
    spec=importlib.util.spec_from_file_location('private_import',Path(__file__).parents[2]/'scripts/import_private_directory.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    row={k:None for k in module.SOURCE_FIELDS};row.update({'Source Excel row':3,'SUPPLIER_NUMBER':'1','SUPPLIER_NAME':'Fictional photography studio','SUPPLIER_TYPE':'Supplier'})
    payload=batch('MBZ-1');payload[1]['fields'].update({'Notes':json.dumps({'non_bank_source_rows':[row]}),'Exact Passage or Observation':json.dumps({k:row[k] for k in module.SEARCH_FIELDS},ensure_ascii=False,sort_keys=True)})
    assert module.validate_bundle(payload,DIGEST,1,1)['Suppliers']==1
    for mutation in ['employee','bank','text']:
        changed=copy.deepcopy(payload)
        if mutation=='employee':row2={**row,'SUPPLIER_TYPE':'Employee'}
        elif mutation=='bank':row2={**row,'BANK_ACCOUNT_NUMBER':'excluded'}
        else:row2=row;changed[1]['fields']['Exact Passage or Observation']='invented service area'
        changed[1]['fields']['Notes']=json.dumps({'non_bank_source_rows':[row2]})
        with pytest.raises(ValueError):module.validate_bundle(changed,DIGEST,1,1)


def test_import_requires_a_current_selected_session(directory):
    with pytest.raises(PermissionError,match='sign-in'):
        directory.import_private_batch(batch(),source_sha256=DIGEST)
    binding=import_authorization(directory.database,'moe')
    directory.database.execute('UPDATE auth_sessions SET revoked_at=?',('2026-01-01T00:00:00+00:00',))
    with pytest.raises(PermissionError,match='changed or expired'):
        directory.import_private_batch(batch(),source_sha256=DIGEST,authorization=binding)
    assert not directory.database.fetch_one('SELECT 1 FROM directory_records')


def test_reset_during_backup_invalidates_the_frozen_import_session(directory):
    binding=import_authorization(directory.database,'moe')
    LocalAccounts(directory.database).reset_password('moe','a different private test orchard')
    with pytest.raises(PermissionError,match='changed or expired'):
        directory.import_private_batch(batch(),source_sha256=DIGEST,authorization=binding)
    assert not directory.database.fetch_one('SELECT 1 FROM directory_records')


def test_time_only_expiry_before_commit_rolls_back_import(directory,monkeypatch):
    from saqr.controls import local_accounts
    binding=import_authorization(directory.database,'moe');save=directory.save
    def expires(*args,**kwargs):
        record=save(*args,**kwargs)
        monkeypatch.setattr(local_accounts,'utc_now',lambda:'9999-01-01T00:00:00+00:00')
        return record
    monkeypatch.setattr(directory,'save',expires)
    with pytest.raises(PermissionError,match='changed or expired'):
        directory.import_private_batch(batch(),source_sha256=DIGEST,authorization=binding)
    assert not directory.database.fetch_one('SELECT 1 FROM directory_records')


def test_native_reference_corruption_cannot_be_blessed_by_replay(directory):
    result=execute(directory,batch(),source_sha256=DIGEST)
    rows={r['kind']:r['id'] for r in result['records']}
    directory.database.execute('DELETE FROM directory_references WHERE record_id=?',(rows['Contacts'],))
    with pytest.raises(ValueError,match='native references'):
        execute(directory,batch(),source_sha256=DIGEST)
    assert directory.list()['total']==3

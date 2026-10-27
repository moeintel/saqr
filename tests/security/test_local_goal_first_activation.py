"""Local entry activation has no general drafting or access-grant authority."""
import json
from copy import deepcopy

import pytest

from saqr.contracts.schemas import OperatingConfigInput
from saqr.controls.access import AccessService
from saqr.controls.local_accounts import LocalAccounts, activate_goal_first
from saqr.controls.operations import RuntimeControl
from saqr.controls.settings import SettingsService
from saqr.storage.database import Database

REASON='User approved the local goal-first activation with every live action disabled.'


@pytest.fixture
def setup(tmp_path):
    db=Database(tmp_path/'saqr.db');db.migrate()
    actor=LocalAccounts(db).create('moe','fictional amber orchard harbor')
    access=AccessService(db)
    for role in ('operator','release_owner'):access.assign_role(actor,role,assigned_by='synthetic_test')
    service=SettingsService(db,{'category':'event photography services','jurisdiction':'Abu Dhabi, UAE','primary_language':'en'})
    service.ensure_initial_config(actor)
    runtime=RuntimeControl(db)
    runtime.set_draining(actor=actor,reason=REASON,expected_version=runtime.snapshot()['version'])
    active=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    return db,actor,service,active


def activate(setup,**kw):
    db,actor,service,active=setup
    return activate_goal_first(db,'moe',kw.pop('enabled',True),expected_config_id=kw.pop('expected',active['id']),reason=REASON,**kw)


def test_only_entry_flag_changes_and_no_admin_access_is_granted(setup):
    db,actor,service,active=setup
    tables=['workspace_roles','case_access','directory_grants','local_credentials','budget_reservations']
    before={t:db.fetch_all('SELECT * FROM '+t) for t in tables}
    assert not AccessService(db).permits(AccessService(db).get_principal(actor),'config:draft')[0]
    result=activate(setup)
    assert result['status']=='active' and result['version']==active['version']+1
    old=OperatingConfigInput.model_validate(json.loads(active['config_json'])).model_dump(mode='json');new=deepcopy(result['config'])
    assert new.pop('goal_first_entry') is True
    old.pop('goal_first_entry',None);assert old==new
    assert before=={t:db.fetch_all('SELECT * FROM '+t) for t in tables}
    assert db.fetch_one("SELECT principal_id FROM access_audit WHERE action='local_goal_first_activated'")['principal_id']==actor
    assert RuntimeControl(db).control()['state']=='draining'


@pytest.mark.parametrize('role',['operator','release_owner'])
def test_current_native_responsibilities_are_required(setup,role):
    db,actor,service,active=setup;AccessService(db).remove_role(actor,role)
    with pytest.raises(PermissionError):activate(setup)
    assert db.fetch_one("SELECT id FROM operating_config_versions WHERE status='active'")['id']==active['id']


def test_role_revocation_after_validation_cannot_race_activation(setup,monkeypatch):
    db,actor,service,active=setup;validate=SettingsService.validate
    def revoke(self,*args,**kw):
        result=validate(self,*args,**kw);AccessService(db).remove_role(actor,'release_owner');return result
    monkeypatch.setattr(SettingsService,'validate',revoke)
    with pytest.raises(PermissionError):activate(setup)
    assert db.fetch_one("SELECT id FROM operating_config_versions WHERE status='active'")['id']==active['id']


@pytest.mark.parametrize('change',['retention','public_read','mailbox','collection','automatic'])
def test_direct_activation_cannot_smuggle_other_settings(setup,change):
    db,actor,service,active=setup;config=OperatingConfigInput.model_validate(json.loads(active['config_json'])).model_dump(mode='json');config['goal_first_entry']=True
    if change=='retention':config['retention']['case_days']+=1
    if change=='public_read':config['integrations']['supplier_index']['public_read']=True
    if change=='mailbox':config['integrations']['mailbox']['enabled']=True
    if change=='collection':config['integrations']['supplier_index']['collection']=True
    if change=='automatic':config['integrations']['supplier_index']['automatic_discovery']['enabled']=True
    if change in {'public_read','collection'}:
        config['integrations']['supplier_index'].update(enabled=True,live_approved=True,permission_basis='Synthetic gate fixture only',budget_window='synthetic-window',maintenance_budget_aed='1',request_cost_aed='0',mib_cost_aed='0')
    candidate=OperatingConfigInput.model_validate(config);draft=service.create_draft(actor,candidate,REASON)
    if not service.validate(draft['id'],actor)['validation']['valid']:return
    with pytest.raises(ValueError):service.activate(draft['id'],actor,expected_active_id=active['id'],local_owner=True,goal_first_only=True)
    assert db.fetch_one("SELECT id FROM operating_config_versions WHERE status='active'")['id']==active['id']


def test_stale_version_and_accepting_dispatch_fail_without_a_new_draft(setup):
    db,actor,service,active=setup
    for change in ('stale','accepting'):
        if change=='accepting':
            runtime=RuntimeControl(db);runtime.resume(actor=actor,reason=REASON,expected_version=runtime.snapshot()['version'])
        with pytest.raises(ValueError):activate(setup,expected='stale' if change=='stale' else active['id'])
    assert db.fetch_one('SELECT COUNT(*) n FROM operating_config_versions')['n']==1


@pytest.mark.parametrize('value',[1,'true',None])
def test_entry_value_is_strict(setup,value):
    with pytest.raises(ValueError):activate(setup,enabled=value)


def test_disabled_local_identity_and_web_shortcut_are_rejected(setup):
    db,actor,service,active=setup
    with pytest.raises(PermissionError):service.activate(active['id'],actor,goal_first_only=True)
    db.execute("UPDATE principals SET status='disabled' WHERE id=?",(actor,))
    with pytest.raises(ValueError):activate(setup)


def test_existing_live_source_gate_blocks_entry_activation_without_erasing_it(setup):
    db,actor,service,active=setup
    config=OperatingConfigInput.model_validate(json.loads(active['config_json'])).model_dump(mode='json')
    config['integrations']['supplier_index'].update(enabled=True,public_read=True,live_approved=True,permission_basis='Synthetic gate fixture only',budget_window='synthetic-window',maintenance_budget_aed='1',request_cost_aed='0',mib_cost_aed='0')
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json.dumps(config),active['id']))
    with pytest.raises(ValueError,match='live-action'):activate(setup)
    assert json.loads(db.fetch_one('SELECT config_json FROM operating_config_versions WHERE id=?',(active['id'],))['config_json'])==config
    assert db.fetch_one('SELECT COUNT(*) n FROM operating_config_versions')['n']==1

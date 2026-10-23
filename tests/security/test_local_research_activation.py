"""The owner command grants no web administration, case or directory access."""
import json
import pytest
from saqr.controls.local_accounts import LocalAccounts,activate_research
from saqr.controls.settings import SettingsService
from saqr.storage.database import Database

REASON='User approved the bounded local Market Research activation.'


@pytest.fixture
def setup(tmp_path):
    db=Database(tmp_path/'saqr.db');db.migrate()
    actor=LocalAccounts(db).create('moe','fictional amber orchard harbor')
    service=SettingsService(db,{'category':'event photography services','jurisdiction':'Abu Dhabi, UAE','primary_language':'en'})
    service.ensure_initial_config(actor)
    active=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    return db,actor,active,json.loads(active['config_json'])


def test_owner_activation_is_versioned_and_changes_no_authority(setup):
    db,actor,active,config=setup
    before={t:db.fetch_all(f'SELECT * FROM {t}') for t in ['workspace_roles','case_access','directory_grants','local_credentials']}
    result=activate_research(db,'moe',config,expected_config_id=active['id'],reason=REASON)
    assert result['status']=='active' and result['id']!=active['id']
    assert before=={t:db.fetch_all(f'SELECT * FROM {t}') for t in before}
    assert db.fetch_one("SELECT * FROM access_audit WHERE action='local_research_activated'")['principal_id']==actor


@pytest.mark.parametrize('change',['scope','retention','session','mailbox','release'])
def test_owner_research_command_cannot_expand_other_settings(setup,change):
    db,actor,active,config=setup
    if change=='scope':config['operating_scope']['jurisdiction']='London'
    if change=='retention':config['retention']['evidence_days']=1
    if change=='session':config['session_minutes']=60
    if change=='mailbox':config['integrations']['mailbox']['enabled']=True
    if change=='release':config['release']['external_actions']='enabled'
    with pytest.raises(ValueError):activate_research(db,'moe',config,expected_config_id=active['id'],reason=REASON)
    assert db.fetch_one("SELECT id FROM operating_config_versions WHERE status='active'")['id']==active['id']


def test_stale_active_config_or_disabled_identity_stops_activation(setup):
    db,actor,active,config=setup
    with pytest.raises(ValueError,match='configuration changed'):activate_research(db,'moe',config,expected_config_id='old',reason=REASON)
    db.execute("UPDATE principals SET status='disabled' WHERE id=?",(actor,))
    with pytest.raises(ValueError,match='active local account'):activate_research(db,'moe',config,expected_config_id=active['id'],reason=REASON)

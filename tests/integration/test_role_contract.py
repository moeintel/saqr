"""Real migration and application boundaries; synthetic data and no provider IO."""
import shutil
import sqlite3
from pathlib import Path

import pytest

from conftest import create_case
from saqr.contracts.roles import OWNERS, VERSION, capability_of, identity, resolve
from saqr.controls.provider_data import source_digest
from saqr.model_service.service import ModelRequest, ReplayModelService
from saqr.storage.database import Database, utc_now
from saqr.storage.repository import CaseRepository
from saqr.workflows.agent_conversation import converse, conversations


@pytest.fixture
def predecessor(tmp_path):
    migrations = Path(__file__).parents[2] / 'backend/migrations'
    old = tmp_path / 'schema034'
    old.mkdir()
    for migration in migrations.glob('*.sql'):
        if migration.name < '035':
            shutil.copyfile(migration, old / migration.name)
    db = Database(tmp_path / 'fixture.sqlite', migrations_path=old)
    db.migrate()
    repo = CaseRepository(db)
    case = create_case(repo)
    return db, repo, case


def upgrade(db):
    current = Database(db.path)
    current.migrate()
    current.migrate()  # Once-only, including all identity triggers.
    return CaseRepository(current)


def old_turn(db, case, key, *, rowid=7, status='succeeded', agent='brief'):
    db.execute('''INSERT INTO agent_conversations
        (rowid,id,case_id,agent,request_key,message,reply,context_fingerprint,status,created_at)
        VALUES (?,?,?,?,?,'Explain this need','Saved reply','saved',?,?)''',
        (rowid, key, case, agent, key, status, utc_now()))


def test_migration_preserves_old_bytes_order_identity_permissions_and_guards(predecessor):
    db, repo, case = predecessor
    old_turn(db, case, 'old-first', rowid=7)
    old_turn(db, case, 'old-second', rowid=19)
    db.execute('''INSERT INTO documents
        (id,case_id,filename,media_type,storage_path,sha256,extracted_text,extraction_status,created_at,agent)
        VALUES ('source',?,'fixture.txt','text/plain','fixture','hash','Exact old source','extracted',?,'brief')''',
        (case, utc_now()))
    before = db.fetch_all('SELECT rowid,* FROM agent_conversations ORDER BY rowid')
    digest = source_digest(repo, case)
    repo = upgrade(db)
    after = repo.database.fetch_all('SELECT rowid,* FROM agent_conversations ORDER BY rowid')
    assert [{key: row[key] for key in before[0]} for row in after] == before
    assert source_digest(repo, case) == digest
    assert all(row['role_contract_version'] == 1 and row['capability'] is None for row in after)
    assert all(identity(row) == ('lead', 'brief') for row in after)
    assert [row['id'] for row in conversations(repo, case)] == ['old-first', 'old-second']
    assert repo.database.fetch_all('PRAGMA foreign_key_check') == []
    with pytest.raises(sqlite3.IntegrityError, match='Current writes'):
        old_turn(repo.database, case, 'old-writer', rowid=25)
    with pytest.raises(sqlite3.IntegrityError, match='immutable'):
        repo.database.execute("UPDATE agent_conversations SET agent='lead',capability='brief',role_contract_version=2")


def test_old_and_current_requests_share_idempotency_and_capability_limit(predecessor):
    db, _, case = predecessor
    for index in range(19):
        old_turn(db, case, f'old-{index}', rowid=index * 2 + 1, status='failed')
    repo = upgrade(db)
    model = ReplayModelService({'agent_conversation': {'reply': 'Review the need.', 'source_ids': []}})
    duplicate = converse(repo, model, case, 'lead', {'message': 'Explain this need', 'request_key': 'old-0'})
    assert duplicate['id'] == 'old-0' and duplicate['role_contract_version'] == 1
    with pytest.raises(ValueError, match='another message'):
        converse(repo, model, case, 'lead', {'message': 'Changed payload', 'request_key': 'old-0'})
    result = converse(repo, model, case, 'lead', {'message': 'Explain this need', 'request_key': 'current'})
    assert (result['agent'], result['capability'], result['role_contract_version']) == ('lead', 'brief', VERSION)
    with pytest.raises(ValueError, match='20-message'):
        converse(repo, model, case, 'brief', {'message': 'Another request', 'request_key': 'over-limit'})
    assert repo.conversation_activity(case)['brief']['turn_count'] == 20
    # The same key in a different capability remains distinct native work.
    separate = converse(repo, model, case, 'supplier_intelligence',
                        {'capability': 'qualification', 'message': 'Explain the checks', 'request_key': 'current'})
    assert capability_of(separate) == 'qualification'


def test_old_pending_turn_blocks_current_owner(predecessor):
    db, _, case = predecessor
    old_turn(db, case, 'pending-key', status='pending', agent='qualification')
    repo = upgrade(db)
    with pytest.raises(ValueError, match='execution owner'):
        converse(repo, ReplayModelService({}), case, 'supplier_intelligence',
                 {'capability': 'qualification', 'message': 'New request', 'request_key': 'new-key'})


@pytest.mark.parametrize('capability', list(OWNERS))
def test_canonical_identity_and_task_mapping(capability):
    assert resolve(None, capability) == (OWNERS[capability], capability)
    task = {'coordination': 'lead_decision', 'research': 'research_plan'}.get(capability, 'agent_conversation')
    request = ModelRequest(task, 'fixture', {}, agent=OWNERS[capability], capability=capability)
    assert request.role_contract_version == VERSION
    assert request.agent == OWNERS[capability] and request.capability == capability


@pytest.mark.parametrize('agent,capability,task', [
    ('supplier_intelligence', None, 'agent_conversation'),
    ('lead', 'research', 'research_plan'),
    ('brief', 'qualification', 'agent_conversation'),
    ('lead', 'brief', 'lead_decision'),
    ('supplier_intelligence', 'qualification', 'unknown_task'),
])
def test_invalid_identity_never_reaches_admission(agent, capability, task):
    with pytest.raises(ValueError):
        ModelRequest(task, 'fixture', {}, agent=agent, capability=capability)


def test_interrupted_successor_rolls_back_all_schema_and_original_rows(predecessor, tmp_path):
    db, _, case = predecessor
    old_turn(db, case, 'retained', rowid=23, status='failed')
    before_rows = db.fetch_all('SELECT rowid,* FROM agent_conversations')
    before_schema = db.fetch_all("SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY name")
    before_versions = db.fetch_all('SELECT * FROM schema_migrations ORDER BY version')
    broken = tmp_path / 'broken-successor'; broken.mkdir()
    source = Path(__file__).parents[2] / 'backend/migrations/035_four_role_contract.sql'
    (broken / source.name).write_text(source.read_text() + '\nSELECT * FROM injected_missing_table;\n')
    with pytest.raises(sqlite3.OperationalError, match='injected_missing_table'):
        Database(db.path, migrations_path=broken).migrate()
    assert db.fetch_all('SELECT rowid,* FROM agent_conversations') == before_rows
    assert db.fetch_all('SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY name') == before_schema
    assert db.fetch_all('SELECT * FROM schema_migrations ORDER BY version') == before_versions
    current = upgrade(db)
    assert current.database.fetch_one('SELECT role_contract_version FROM agent_conversations')['role_contract_version'] == 1
    assert current.database.fetch_all('PRAGMA foreign_key_check') == []


def test_fresh_and_upgraded_schema_have_the_same_tables_indexes_and_guards(predecessor, tmp_path):
    db, _, _ = predecessor
    current = upgrade(db).database
    fresh = Database(tmp_path / 'fresh.sqlite'); fresh.migrate()
    sql = "SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY name"
    assert current.fetch_all(sql) == fresh.fetch_all(sql)

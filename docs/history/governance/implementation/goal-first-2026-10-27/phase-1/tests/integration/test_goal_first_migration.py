"""Additive migration leaves representative historical state byte-for-byte alone."""
from pathlib import Path
import shutil

from conftest import create_case
from saqr.controls.provider_data import source_digest
from saqr.storage.database import Database, json_text
from saqr.storage.repository import CaseRepository
from saqr.storage.working_brief import workspace


def test_legacy_states_migrate_without_promotion_wake_or_digest_change(tmp_path):
    source = Path(__file__).parents[2] / 'backend/migrations'
    old = tmp_path / 'old-migrations'; old.mkdir()
    for path in source.glob('*.sql'):
        if path.name < '031': shutil.copyfile(path, old / path.name)
    db = Database(tmp_path / 'fixture.db', old); db.migrate()
    repository = CaseRepository(db)
    cases = [create_case(repository, title=title) for title in
             ('empty legacy case', 'confirmed legacy case', 'open questions', 'active research',
              'stopped case', 'missing authority', 'uncertain usage')]
    db.execute('UPDATE requirement_versions SET requirements_json=\'[]\' WHERE case_id=?', (cases[0],))
    db.execute("INSERT INTO unresolved_questions(id,case_id,question,materiality,status,created_at) VALUES ('legacy-question',?,'Which city?','material','open','2026-10-26')", (cases[2],))
    db.execute("INSERT INTO case_runs(case_id,status,stage,reason,created_at,updated_at) VALUES (?,'running','research','Preserved active work','2026-10-26','2026-10-26')", (cases[3],))
    db.execute("INSERT INTO market_research(case_id,request_key,requirement_version,status,reason,state_json,created_at,updated_at) VALUES (?,'old-scope',1,'running','Preserved investigation','{}','2026-10-26','2026-10-26')", (cases[3],))
    repository.stop_case(cases[4], 'Historical stop')
    db.execute('DELETE FROM authority_versions WHERE case_id=?', (cases[5],))
    db.execute("INSERT INTO budget_reservations VALUES ('held-legacy',?,'old-request','model','uncertain','1','0','2026-10-26',NULL)", (cases[6],))
    db.execute("INSERT INTO research_actions(id,case_id,request_key,kind,status,input_json,started_at) VALUES ('unknown-old-call',?,'old-call','model','failed','{}','2026-10-26')", (cases[6],))
    tables = [r['name'] for r in db.fetch_all("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='schema_migrations'")]
    def rows(name):
        # Some native FTS shadow tables are WITHOUT ROWID.
        return sorted(json_text({key: value.hex() if isinstance(value, bytes) else value
                                 for key, value in row.items()})
                      for row in db.fetch_all(f'SELECT * FROM {name}'))
    before = {name: rows(name) for name in tables}
    digests = [source_digest(repository, ident) for ident in cases]
    Database(db.path).migrate()
    assert all(rows(name) == saved for name, saved in before.items())
    assert [source_digest(repository, ident) for ident in cases] == digests
    assert all(workspace(db, ident) is None for ident in cases)
    assert db.fetch_all('SELECT * FROM working_brief_commands') == []

import sqlite3
import zipfile
import pytest
from saqr.storage.database import Database, json_digest
from saqr.integrations.documents.parser import extract_pages, UnsupportedDocument


def test_failed_migration_leaves_no_partial_schema_and_can_retry(tmp_path):
    migrations = tmp_path / 'migrations'; migrations.mkdir()
    migration = migrations / '001_change.sql'
    migration.write_text('CREATE TABLE durable(id INTEGER); INVALID SQL;')
    database = Database(tmp_path / 'db.sqlite', migrations)
    with pytest.raises(sqlite3.OperationalError):
        database.migrate()
    assert database.fetch_one("SELECT name FROM sqlite_master WHERE name='durable'") is None
    assert database.fetch_all('SELECT * FROM schema_migrations') == []
    migration.write_text('CREATE TABLE durable(id INTEGER);')
    database.migrate(); database.migrate()
    assert len(database.fetch_all('SELECT * FROM schema_migrations')) == 1


def test_read_connections_close_after_repeated_case_reads(tmp_path):
    closed = []
    class TrackedConnection(sqlite3.Connection):
        def close(self):
            closed.append(True)
            super().close()
    database = Database(tmp_path / 'db.sqlite')
    def connect():
        connection = sqlite3.connect(':memory:', factory=TrackedConnection)
        connection.row_factory = sqlite3.Row
        return connection
    database.connect = connect
    for _ in range(5):
        assert database.fetch_one('SELECT 1 AS value')['value'] == 1
        assert database.fetch_all('SELECT 1 AS value')[0]['value'] == 1
    assert len(closed) == 10


def test_compressed_office_document_cannot_bypass_the_read_budget(tmp_path):
    path = tmp_path / 'oversized.docx'
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('word/document.xml', b'<root>' + b' ' * (26 * 1024 * 1024) + b'</root>')
    assert path.stat().st_size < 100000
    with pytest.raises(UnsupportedDocument, match='25 MB'):
        extract_pages(path, 'application/octet-stream')


def test_concurrent_startups_apply_each_migration_once(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    path = tmp_path/'concurrent.db'
    # Both API and worker call migrate at startup.
    with ThreadPoolExecutor(max_workers=2) as executor:
        list(executor.map(lambda _: Database(path).migrate(), range(2)))
    rows = Database(path).fetch_all('SELECT version FROM schema_migrations')
    expected = {migration.stem for migration in Database(path).migrations_path.glob('*.sql')}
    assert {row['version'] for row in rows} == expected
    assert len(rows) == len(expected)
    assert Database(path).fetch_all('PRAGMA foreign_key_check') == []


def test_migration_keeps_semicolons_inside_sql_strings(tmp_path):
    migrations=tmp_path/'migrations';migrations.mkdir()
    (migrations/'001_strings.sql').write_text("CREATE TABLE notes(value TEXT); INSERT INTO notes VALUES ('confirmed; source retained');")
    database=Database(tmp_path/'db.sqlite',migrations);database.migrate()
    assert database.fetch_one('SELECT value FROM notes')['value'] == 'confirmed; source retained'


@pytest.mark.parametrize("value, expected", [
    (None, '74234e98afe7498fb5daf1f36ac2d78acc339464f950703b8c019892f982b90b'),
    ({}, '44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a'),
    ({'b': 2, 'a': 1}, '43258cff783fe7036d8a43033f830adfc60ec037382473548ac742b888292777'),
    ({'a': 1, 'b': 2}, '43258cff783fe7036d8a43033f830adfc60ec037382473548ac742b888292777'),
    (['Saqr', 'صقر', 'é', True, None, 9223372036854775807, -0.0, 1.0], '7355eec3db790851982550660f297b52e76de1a731d02b1707b9f49109ee6773')
])
def test_json_fingerprints_preserve_existing_native_identifiers(value, expected):
    from saqr.workflows.research_order import digest as order_digest
    from saqr.workflows.research_review import digest as review_digest
    from saqr.storage.vector_index import digest as vector_digest
    for fingerprint in (json_digest, order_digest, review_digest, vector_digest):
        assert fingerprint(value) == expected

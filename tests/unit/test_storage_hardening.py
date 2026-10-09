import sqlite3
import zipfile
import pytest
from saqr.storage.database import Database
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

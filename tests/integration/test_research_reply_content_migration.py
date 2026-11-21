"""Add structured local references without rewriting earlier chat or native state."""
from pathlib import Path
import shutil

from saqr.storage.database import Database, json_text
from saqr.controls.access import AccessService


def test_reply_content_migration_preserves_all_previous_columns_and_rows(tmp_path):
    migrations = Path(__file__).parents[2] / 'backend/migrations'
    previous = tmp_path / 'previous'; previous.mkdir()
    for path in migrations.glob('*.sql'):
        if path.name < '040': shutil.copyfile(path, previous / path.name)
    db = Database(tmp_path/'old.db', previous); db.migrate()
    owner = AccessService(db).ensure_development_principal()
    db.execute("INSERT INTO specialist_conversations VALUES ('thread',?,'research',NULL,'old','old')", (owner.id,))
    db.execute("""INSERT INTO specialist_chat_turns(id,conversation_id,request_key,message,reply,status,shareable,created_at)
        VALUES ('turn','thread','original-key','why those?','Original response','local',0,'original-date')""")
    tables = [row['name'] for row in db.fetch_all("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='schema_migrations'")]
    before = {name: db.fetch_all('SELECT * FROM "'+name+'"') for name in tables}
    Database(db.path).migrate()
    for name, rows in before.items():
        current = db.fetch_all('SELECT * FROM "'+name+'"')
        if name == 'specialist_chat_turns':
            assert all(row.pop('reply_content_json') == '{}' for row in current)
        def encoded(row):
            return json_text({key: {'binary_hex':value.hex()} if isinstance(value,bytes) else value for key,value in row.items()})
        assert sorted(map(encoded,current)) == sorted(map(encoded,rows))

"""Owner-only local Operator management; fictional accounts, never runtime data."""
import json
import sys
import pytest
from saqr.controls import local_accounts as local
from saqr.controls.access import AccessService
from saqr.storage.database import Database


@pytest.fixture
def account(tmp_path):
    db=Database(tmp_path/'saqr.db');db.migrate()
    ident=local.LocalAccounts(db).create('moe','fictional amber orchard harbor')
    return db,ident


def invoke(monkeypatch,db,action,*extra):
    monkeypatch.setattr(sys,'argv',['saqr-account',action,'--username','MOE','--database',str(db.path),*extra])
    local.main()


def test_cli_changes_only_operator_and_is_idempotent(account,monkeypatch,capsys):
    db,ident=account
    before={t:db.fetch_all(f'SELECT * FROM {t} ORDER BY 1') for t in ['principals','local_credentials','case_access','directory_grants']}
    monkeypatch.setattr(local.getpass,'getpass',lambda *_:pytest.fail('Role commands must not read a password'))
    invoke(monkeypatch,db,'roles');assert json.loads(capsys.readouterr().out)=={'username':'moe','roles':['buyer'],'changed':False}
    for expected in [True,False]:
        invoke(monkeypatch,db,'grant-operator')
        assert json.loads(capsys.readouterr().out)=={'username':'moe','roles':['buyer','operator'],'changed':expected}
    assert AccessService(db).permits(AccessService(db).get_principal(ident),'collection:operate')[0]
    for expected in [True,False]:
        invoke(monkeypatch,db,'revoke-operator')
        assert json.loads(capsys.readouterr().out)=={'username':'moe','roles':['buyer'],'changed':expected}
    assert before=={t:db.fetch_all(f'SELECT * FROM {t} ORDER BY 1') for t in before}
    audits=db.fetch_all("SELECT * FROM access_audit WHERE action LIKE 'local_operator_%'")
    assert len(audits)==4 and all(a['method']=='CLI' and 'uid=' in a['reason'] and a['principal_id']==ident for a in audits)
    assert 'password_hash' not in capsys.readouterr().out


def test_change_and_audit_are_atomic(account,monkeypatch):
    db,_=account
    def fail(*args,**kwargs):raise RuntimeError('audit storage unavailable')
    monkeypatch.setattr(local.LocalAccounts,'_audit',fail)
    with pytest.raises(RuntimeError,match='audit storage'):local.local_operator(db,'moe',enabled=True)
    assert not db.fetch_one("SELECT 1 FROM workspace_roles WHERE role='operator'")


@pytest.mark.parametrize('change',['missing','disabled','issuer','credentials'])
def test_role_target_must_be_current_native_local_identity(account,change):
    db,ident=account;username='absent' if change=='missing' else 'moe'
    if change=='disabled':db.execute("UPDATE principals SET status='disabled' WHERE id=?",(ident,))
    if change=='issuer':db.execute("UPDATE principals SET issuer='urn:saqr:development' WHERE id=?",(ident,))
    if change=='credentials':db.execute('DELETE FROM local_credentials WHERE principal_id=?',(ident,))
    with pytest.raises(ValueError,match='active local account'):local.local_operator(db,username,enabled=True)
    assert not db.fetch_one("SELECT 1 FROM workspace_roles WHERE role='operator'")


def test_cli_cannot_select_admin_or_release_role(account,monkeypatch):
    db,_=account
    for extra in [('grant-role','--role','workspace_admin'),('grant-operator','--role','release_owner')]:
        with pytest.raises(SystemExit):invoke(monkeypatch,db,extra[0],*extra[1:])
    assert [r['role'] for r in db.fetch_all('SELECT role FROM workspace_roles')]==['buyer']


def test_role_cli_reuses_owned_regular_database_guard(account,monkeypatch):
    db,_=account;link=db.path.parent/'linked.db';link.symlink_to(db.path)
    monkeypatch.setattr(sys,'argv',['saqr-account','grant-operator','--username','moe','--database',str(link)])
    with pytest.raises(SystemExit):local.main()
    monkeypatch.setattr(local.os,'getuid',lambda:db.path.stat().st_uid+1)
    monkeypatch.setattr(sys,'argv',['saqr-account','grant-operator','--username','moe','--database',str(db.path)])
    with pytest.raises(SystemExit):local.main()
    assert not db.fetch_one("SELECT 1 FROM workspace_roles WHERE role='operator'")


def test_browser_buyer_still_cannot_self_assign_operator(tmp_path):
    from fastapi.testclient import TestClient
    from saqr.api.app import create_app
    from saqr.controls.identity import AuthSettings,CSRF_COOKIE
    origin='http://127.0.0.1:4310'
    app=create_app(database_path=tmp_path/'saqr.db',document_path=tmp_path/'documents',mailbox_path=tmp_path/'mail',web_path=tmp_path/'web',auth_settings=AuthSettings(environment='development',mode='local'))
    ident=app.state.identity.local_accounts.create('moe','fictional amber orchard harbor')
    with TestClient(app,base_url=origin,client=('127.0.0.1',50000)) as client:
        context=client.get('/api/auth/local/context').json()
        assert client.post('/api/auth/local/login',json={'username':'moe','password':'fictional amber orchard harbor'},headers={'Origin':origin,'X-CSRF-Token':context['csrf_token']}).status_code==200
        response=client.put(f'/api/settings/memberships/{ident}/role',json={'role':'operator','enabled':True},headers={'Origin':origin,'X-CSRF-Token':client.cookies.get(CSRF_COOKIE)})
        assert response.status_code==403
        assert not app.state.database.fetch_one("SELECT 1 FROM workspace_roles WHERE principal_id=? AND role='operator'",(ident,))


@pytest.mark.parametrize('suffix',['-wal','-shm','-journal'])
@pytest.mark.parametrize('kind',['broken_symlink','directory','fifo','hardlink'])
def test_owner_guard_rejects_unsafe_sidecars_before_chmod(account,suffix,kind):
    import os
    db,_=account;side=type(db.path)(str(db.path)+suffix)
    side.unlink(missing_ok=True)
    if kind=='broken_symlink':side.symlink_to(db.path.parent/'missing-target')
    elif kind=='directory':side.mkdir()
    elif kind=='fifo':os.mkfifo(side)
    else:
        target=db.path.parent/'sidecar-bytes';target.write_bytes(b'not a SQLite sidecar');os.link(target,side)
    old_mode=db.path.stat().st_mode
    with pytest.raises(ValueError,match='sidecar'):local.owner_database(db.path)
    assert db.path.stat().st_mode==old_mode
    assert not (db.path.parent/'missing-target').exists()


def test_owner_guard_rejects_hardlinked_database(account):
    import os
    db,_=account;alias=db.path.parent/'alias.db';os.link(db.path,alias)
    with pytest.raises(ValueError):local.owner_database(alias)


@pytest.mark.parametrize('schema',['foreign','older','newer'])
def test_role_commands_never_migrate_wrong_schema(account,monkeypatch,schema):
    import hashlib,sqlite3
    db,_=account
    if schema=='foreign':
        path=db.path.parent/'foreign.db'
        with sqlite3.connect(path) as c:c.execute('CREATE TABLE unrelated (value TEXT)')
        db=Database(path)
    elif schema=='older':db.execute("DELETE FROM schema_migrations WHERE version='028_local_credentials'")
    else:db.execute("INSERT INTO schema_migrations VALUES ('999_future','future')")
    before=hashlib.sha256(db.path.read_bytes()).hexdigest()
    with pytest.raises(SystemExit):invoke(monkeypatch,db,'grant-operator')
    assert hashlib.sha256(db.path.read_bytes()).hexdigest()==before
    if schema=='foreign':
        with sqlite3.connect(db.path) as c:assert c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()==[('unrelated',)]
    else:assert not db.fetch_one("SELECT 1 FROM workspace_roles WHERE role='operator'")


def test_schema_is_rechecked_in_same_transaction_as_role_change(account,monkeypatch):
    db,_=account;original=local.require_current_schema
    def changed(database,*,connection=None):
        result=original(database,connection=connection)
        if connection is None:db.execute("INSERT INTO schema_migrations VALUES ('999_future','future')")
        return result
    monkeypatch.setattr(local,'require_current_schema',changed)
    with pytest.raises(SystemExit):invoke(monkeypatch,db,'grant-operator')
    assert not db.fetch_one("SELECT 1 FROM workspace_roles WHERE role='operator'")

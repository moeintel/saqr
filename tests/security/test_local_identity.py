import json
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings,SESSION_COOKIE,CSRF_COOKIE
from saqr.controls.local_accounts import LocalAccounts,LoginRejected,LOCAL_ISSUER,LOGIN_COOKIE,HASHER
from saqr.controls import local_accounts as local
from saqr.model_service.service import UnavailableModelService
from saqr.storage.database import json_text, read_json
from saqr.storage.supplier_index import SupplierIndex

PASS='amber orchard quiet harbor'
ORIGIN='http://127.0.0.1:4310'


@pytest.fixture
def client(tmp_path):
    app=create_app(database_path=tmp_path/'saqr.db',document_path=tmp_path/'documents',mailbox_path=tmp_path/'mail',web_path=tmp_path/'missing',auth_settings=AuthSettings(environment='development',mode='local'))
    return TestClient(app,headers={"X-Saqr-Money-Contract":"decimal-v1"},base_url=ORIGIN,client=('127.0.0.1',50000))


def create(client):return client.app.state.identity.local_accounts.create('Moe',PASS)


def sign_in(client,username='moe',password=PASS):
    context=client.get('/api/auth/local/context')
    assert context.status_code==200,context.text
    return client.post('/api/auth/local/login',json={'username':username,'password':password},headers={'Origin':ORIGIN,'X-CSRF-Token':context.json()['csrf_token']})


def test_empty_local_mode_fails_closed_without_development_fallback(client):
    status=client.get('/api/auth/status').json()
    assert status['setup_required'] and not status['ready'] and not status['authenticated']
    assert client.get('/api/directory/records').status_code==503
    assert not client.app.state.database.fetch_one('SELECT 1 FROM principals')


def test_local_account_uses_no_email_and_buyer_only(client):
    ident=create(client)
    row=client.app.state.database.fetch_one('SELECT * FROM principals WHERE id=?',(ident,))
    assert row['issuer']==LOCAL_ISSUER and row['email'] is None and row['subject']!='moe'
    assert [r['role'] for r in client.app.state.database.fetch_all('SELECT role FROM workspace_roles WHERE principal_id=?',(ident,))]==['buyer']
    assert not client.app.state.database.fetch_one('SELECT 1 FROM case_access WHERE principal_id=?',(ident,))
    with pytest.raises(ValueError,match='already exists'):client.app.state.identity.local_accounts.create('MOE',PASS)
    assert client.get('/api/directory/records').status_code==401
    response=sign_in(client)
    assert response.status_code==200,response.text
    status=client.get('/api/auth/status').json()
    assert status['authenticated'] and status['principal']['id']==ident
    assert not status['principal']['development'] and status['principal']['email'] is None
    assert client.get('/api/directory/records').status_code==200
    cookie=response.headers.get_list('set-cookie')
    session=next(x for x in cookie if x.startswith(SESSION_COOKIE+'='))
    assert 'HttpOnly' in session and 'SameSite=strict' in session and 'Secure' not in session and 'Domain=' not in session
    assert response.headers['cache-control']=='no-store'
    assert LOGIN_COOKIE not in client.cookies


def test_normal_local_buyer_can_start_reviewed_explore_without_fixture_gate(client):
    actor = create(client)
    app = client.app
    assert not hasattr(app.state, 'local_research_available')
    database = app.state.database
    app.state.settings.ensure_initial_config(actor)
    row = database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(row['config_json'])
    config['goal_first_entry'] = True
    profile = {
        'id':'reviewed-desk-lamps', 'label':'Example Desk Lamps', 'kind':'supplier_site', 'family':'supplier',
        'permission':'permitted', 'permission_basis':'Synthetic source for native Explore test',
        'purchase':'desk lamps', 'area':'Abu Dhabi', 'category':'Facilities',
        'seed_urls':['https://lamps.example.org/abu-dhabi'], 'required_markers':['desk lamps'],
    }
    config['integrations'].setdefault('supplier_index', {}).update(
        enabled=True, collection=True, live_approved=True, permission_basis='Reviewed synthetic scope',
        budget_window='local-explore-test', maintenance_budget_aed='0.03', request_cost_aed='0.001',
        mib_cost_aed='0.01', case_online_sources=[profile],
    )
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),row['id']))
    SupplierIndex(database).save_profile(profile, actor=actor)

    folder = database.path.parent
    app = create_app(database_path=database.path,document_path=folder/'documents',
                     mailbox_path=folder/'mail',web_path=folder/'missing',
                     auth_settings=app.state.auth_settings,model_service=UnavailableModelService())
    client = TestClient(app,headers={"X-Saqr-Money-Contract":"decimal-v1"},base_url=ORIGIN,client=('127.0.0.1',50000))
    assert sign_in(client).status_code == 200
    headers = {'Origin':ORIGIN,'X-CSRF-Token':client.cookies.get(CSRF_COOKIE)}
    created = client.post('/api/sourcing-tasks', headers=headers, json={
        'goal':'Find desk lamps', 'request_key':'local-explore-native', 'entry_intent':'specialist_task',
        'entry_capability':'research',
    }).raise_for_status().json()
    base = '/api/cases/'+created['id']
    route = base+'/agents/research/chat'
    initial = client.get(base).raise_for_status().json()
    assert initial['local_research_available'] and initial['research_chat']['area'] == ''
    assert client.post(route+'/reply',json={'message':'Abu Dhabi'}).status_code == 403
    accepted = client.post(route+'/reply',headers=headers,json={'message':'Abu Dhabi'}).raise_for_status().json()
    assert accepted['area'] == 'Abu Dhabi' and accepted['index_only']
    started = client.post(route+'/start',headers=headers,json={
        'expected_basis':accepted['basis'], 'terms_confirmed':False,
    })
    assert started.status_code == 200, started.text
    current = client.get(base).raise_for_status().json()
    assert current['research']['state']['index_only']
    assert current['research_online'] is None

    local.local_operator(database,'moe',enabled=True)
    current = client.get(base).raise_for_status().json()
    # A new zero-spend grant cannot admit this fixture's priced collection.
    assert current['mandate']['public_research']['max_cost_aed'] == '0'
    assert current['research_online']['status'] == 'blocked'
    # Continue the original manual-source approval/role-revocation scenario.
    client.put(base+'/authority',headers=headers,json={
        'expected_version':current['active_authority_version'],
        'reason':'Explicit opt-out before the security test reviews a separate source offer',
        'mandate':{**current['mandate'],'public_research':None},
        'completion':current['completion'],
    }).raise_for_status()
    current = client.get(base).raise_for_status().json()
    assert current['research_online']['status'] == 'available'
    assert current['research_online']['offer_sources'][0]['url'] == profile['seed_urls'][0]
    assert not database.fetch_all('SELECT id FROM index_jobs')
    assert not database.fetch_all('SELECT id FROM model_calls')
    assert not database.fetch_all('SELECT id FROM outbox')

    unsigned = TestClient(app,base_url=ORIGIN,client=('127.0.0.1',50001))
    assert unsigned.get(base).status_code == 401
    local.local_operator(database,'moe',enabled=False)
    online = current['research_online']
    assert client.post(route+'/online',headers=headers,json={
        'expected_basis':online['basis'],'expected_offer':online['offer_basis'],
    }).status_code == 403
    assert not database.fetch_all('SELECT id FROM index_jobs')


def test_password_storage_and_policy(client):
    ident=create(client);db=client.app.state.database
    stored=db.fetch_one('SELECT password_hash FROM local_credentials WHERE principal_id=?',(ident,))['password_hash']
    assert stored.startswith('$argon2id$v=19$m=65536,t=3,p=1$') and PASS not in stored
    for name in ['aa','1moe','person@example.com',' space','x'*33]:
        with pytest.raises(ValueError):local.username_key(name)
    for value in ['short','passwordpassword','correct horse battery staple','a'*129,' '*15,'x'*20,'moe'*6]:
        with pytest.raises(ValueError):local.new_password(value,'moe')
    assert local.new_password('  amber orchard quiet harbor  ','moe').startswith('  ')
    assert local.new_password('cafe\u0301 long private orchard','moe')=='café long private orchard'
    assert all(PASS not in json.dumps(r) for r in db.fetch_all('SELECT * FROM access_audit'))


@pytest.mark.parametrize('payload',[{'username':'moe','password':12345},{'username':'moe','password':PASS,'extra':PASS},{'username':'x','password':PASS}])
def test_validation_errors_do_not_echo_credentials(client,payload):
    create(client);context=client.get('/api/auth/local/context').json()
    response=client.post('/api/auth/local/login',json=payload,headers={'Origin':ORIGIN,'X-CSRF-Token':context['csrf_token']})
    assert response.status_code==400
    assert PASS not in response.text and '12345' not in response.text
    assert all(PASS not in json.dumps(r) for r in client.app.state.database.fetch_all('SELECT * FROM access_audit'))


def test_signin_requires_exact_origin_cookie_and_single_use_token(client):
    create(client)
    context=client.get('/api/auth/local/context').json();cookie=client.cookies.get(LOGIN_COOKIE)
    payload={'username':'moe','password':PASS}
    assert client.post('/api/auth/local/login',json=payload).status_code==403
    assert client.post('/api/auth/local/login',json=payload,headers={'Origin':'http://attacker.example','X-CSRF-Token':context['csrf_token']}).status_code==403
    response=client.post('/api/auth/local/login',json=payload,headers={'Origin':ORIGIN,'X-CSRF-Token':context['csrf_token']})
    assert response.status_code==200
    client.cookies.set(LOGIN_COOKIE,cookie,path='/api/auth/local')
    assert client.post('/api/auth/local/login',json=payload,headers={'Origin':ORIGIN,'X-CSRF-Token':context['csrf_token']}).status_code==403


def test_expired_context_and_body_bound(client,monkeypatch):
    create(client);clock=10000;monkeypatch.setattr(local,'now_seconds',lambda:clock)
    context=client.get('/api/auth/local/context').json();clock+=301
    response=client.post('/api/auth/local/login',json={'username':'moe','password':PASS},headers={'Origin':ORIGIN,'X-CSRF-Token':context['csrf_token']})
    assert response.status_code==403
    response=client.post('/api/auth/local/login',content=b'X'*4097,headers={'Origin':ORIGIN})
    assert response.status_code==413 and PASS not in response.text


def test_logout_and_password_reset_revoke_sessions(client):
    ident=create(client);assert sign_in(client).status_code==200
    assert client.post('/api/auth/logout',headers={'Origin':ORIGIN}).status_code==403
    csrf=client.cookies.get(CSRF_COOKIE)
    assert client.post('/api/auth/logout',headers={'Origin':ORIGIN,'X-CSRF-Token':csrf}).status_code==204
    assert not client.get('/api/auth/status').json()['authenticated']
    assert sign_in(client).status_code==200
    accounts=client.app.state.identity.local_accounts
    accounts.reset_password('moe','new amber orchard quiet harbor')
    assert not client.get('/api/auth/status').json()['authenticated']
    assert client.app.state.database.fetch_one('SELECT credential_version FROM local_credentials WHERE principal_id=?',(ident,))['credential_version']==2
    assert sign_in(client,password=PASS).status_code==401
    assert sign_in(client,password='new amber orchard quiet harbor').status_code==200


def test_reset_between_verification_and_session_issue_stops_old_login(client,monkeypatch):
    create(client);accounts=client.app.state.identity.local_accounts
    verified=accounts.verify('moe',PASS)
    accounts.reset_password('moe','new amber orchard quiet harbor')
    monkeypatch.setattr(accounts,'verify',lambda *_:verified)
    assert sign_in(client).status_code==401
    assert not client.app.state.database.fetch_one('SELECT 1 FROM auth_sessions WHERE revoked_at IS NULL')


def test_throttling_is_atomic_and_survives_service_restart(client,monkeypatch):
    create(client);accounts=client.app.state.identity.local_accounts;clock=10000
    monkeypatch.setattr(local,'now_seconds',lambda:clock)
    with ThreadPoolExecutor(max_workers=10) as pool:
        outcomes=list(pool.map(lambda _:reserve(accounts),range(10)))
    assert outcomes.count(True)==5
    restarted=LocalAccounts(client.app.state.database)
    with pytest.raises(LoginRejected) as error:restarted.reserve_attempt('moe')
    assert error.value.status==429
    clock+=61;restarted.reserve_attempt('moe')
    with pytest.raises(LoginRejected):restarted.reserve_attempt('moe')


def reserve(accounts):
    try:accounts.reserve_attempt('moe');return True
    except LoginRejected:return False


def test_global_budget_and_context_capacity(client):
    create(client);accounts=client.app.state.identity.local_accounts
    for i in range(30):accounts.reserve_attempt(f'user{i}')
    with pytest.raises(LoginRejected):accounts.reserve_attempt('another')
    for _ in range(64):accounts.context()
    with pytest.raises(LoginRejected):accounts.context()
    assert client.app.state.database.fetch_one('SELECT count(*) n FROM local_login_contexts')['n']==64


def test_local_host_and_peer_are_required(client):
    create(client)
    assert client.get('/api/auth/status',headers={'Host':'attacker.example'}).status_code==403
    assert client.get('/api/auth/local/context',headers={'Sec-Fetch-Site':'cross-site'}).status_code==403
    with TestClient(client.app,base_url=ORIGIN,client=('192.0.2.1',2000)) as remote:
        assert remote.get('/api/auth/status',headers={'X-Forwarded-For':'127.0.0.1'}).status_code==403


def test_local_mode_not_available_in_production(client):
    settings=AuthSettings(environment='production',mode='local')
    assert not settings.ready


def test_local_session_rejects_development_principal(client):
    create(client)
    dev=client.app.state.access.ensure_development_principal()
    session,csrf,_=client.app.state.identity.issue_session(dev)
    client.cookies.set(SESSION_COOKIE,session);client.cookies.set(CSRF_COOKIE,csrf)
    assert not client.get('/api/auth/status').json()['authenticated']
    assert client.get('/api/directory/records').status_code==401


def test_corrupt_or_overbudget_hash_is_rejected_without_using_its_cost(client):
    ident=create(client)
    client.app.state.database.execute('UPDATE local_credentials SET password_hash=? WHERE principal_id=?',('$argon2id$v=19$m=999999999,t=3,p=1$bad$bad',ident))
    assert sign_in(client).status_code==401


def test_hash_concurrency_is_bounded_before_expensive_dispatch(client):
    create(client);accounts=client.app.state.identity.local_accounts
    assert local.HASH_SLOTS.acquire(blocking=False)
    assert local.HASH_SLOTS.acquire(blocking=False)
    try:
        with pytest.raises(LoginRejected) as error:accounts.verify('moe',PASS)
        assert error.value.status==429
    finally:local.HASH_SLOTS.release();local.HASH_SLOTS.release()


def test_owner_cli_prompts_privately_and_reset_preserves_identity(client,monkeypatch):
    import sys
    db=client.app.state.database
    monkeypatch.setattr(local.os,'isatty',lambda _:True)
    monkeypatch.setattr(local.getpass,'getpass',lambda _:PASS)
    monkeypatch.setattr(sys,'argv',['saqr-account','init','--username','moe','--database',str(db.path)])
    local.main();ident=db.fetch_one('SELECT principal_id FROM local_credentials')['principal_id']
    assert sign_in(client).status_code==200
    monkeypatch.setattr(sys,'argv',['saqr-account','reset-password','--username','moe','--database',str(db.path)])
    local.main()
    assert db.fetch_one('SELECT principal_id,credential_version FROM local_credentials')=={'principal_id':ident,'credential_version':2}
    assert not client.get('/api/auth/status').json()['authenticated']
    assert db.path.stat().st_mode&0o077==0


def test_cli_rejects_noninteractive_password_and_symlink(client,monkeypatch):
    import sys
    monkeypatch.setattr(local.os,'isatty',lambda _:False)
    monkeypatch.setattr(sys,'argv',['saqr-account','init','--username','moe','--database',str(client.app.state.database.path)])
    with pytest.raises(SystemExit):local.main()
    link=client.app.state.database.path.parent/'linked.db';link.symlink_to(client.app.state.database.path)
    with pytest.raises(ValueError,match='non-symlink'):local.owner_database(link)
    assert not client.app.state.database.fetch_one('SELECT 1 FROM local_credentials')


def test_cli_never_uses_an_echoing_getpass_fallback(client,monkeypatch,capsys):
    import sys,warnings
    monkeypatch.setattr(local.os,'isatty',lambda _:True)
    monkeypatch.setattr(sys,'argv',['saqr-account','init','--username','moe','--database',str(client.app.state.database.path)])
    def unavailable(*_):
        warnings.warn('Can not control echo on the terminal.',local.getpass.GetPassWarning)
        pytest.fail('A warning must stop before password input')
    monkeypatch.setattr(local.getpass,'getpass',unavailable)
    with pytest.raises(SystemExit) as error:local.main()
    assert error.value.code==1 and 'hidden password prompt' in capsys.readouterr().err
    assert not client.app.state.database.fetch_one('SELECT 1 FROM local_credentials')

"""Local passwords and finite sign-in attempts; no public account registration.

Argon2id protects stored credentials. Existing native principals and sessions,
not usernames or ownership labels, remain the authorization boundary.
"""
from __future__ import annotations
import argparse
from contextlib import closing
import getpass
import hashlib
import hmac
import ipaddress
import json
import os
from pathlib import Path
import secrets
import sqlite3
import stat
import subprocess
import threading
import time
import warnings
from urllib.parse import urlsplit

from argon2 import PasswordHasher,Type,extract_parameters
from argon2.exceptions import Argon2Error
from saqr.contracts.auth import password_text,username_key
from saqr.controls.access import AccessService
from saqr.storage.database import Database,utc_now
from saqr.storage.repository import new_id

LOCAL_ISSUER='urn:saqr:local'
LOGIN_COOKIE='saqr_login_context'
HASHER=PasswordHasher(time_cost=3,memory_cost=65536,parallelism=1,salt_len=16,hash_len=32,type=Type.ID)
HASH_SLOTS=threading.BoundedSemaphore(2)
DUMMY_HASH='$argon2id$v=19$m=65536,t=3,p=1$25yHgEah9DaYv4JWbs+WrA$NTo1v1g5CaRieHBv3FLrz9WsqTOnz+lDrkbPHuk5u/0'
# Offline, context-specific minimum blocklist. This is not a breach corpus.
BLOCKLIST=frozenset({'passwordpassword','password123456789','123456789012345','qwertyuiopasdfgh','correct horse battery staple',
                    'saqrsaqrsaqrsaqr','letmeinletmeinletmein','administrator12345'})


def digest(value):return hashlib.sha256(value.encode('utf-8')).hexdigest()
def now_seconds():return int(time.time())


class LoginRejected(Exception):
    def __init__(self,message='Incorrect username or password.',status=401,retry_after=None):
        super().__init__(message);self.status=status;self.retry_after=retry_after


def local_origin_valid(origin):
    try:
        p=urlsplit(origin)
        return p.scheme=='http' and p.hostname in {'127.0.0.1','localhost','::1'} and p.port is not None and not p.username and not p.password and p.path in {'','/'} and not p.query and not p.fragment
    except (TypeError,ValueError):return False


def local_request_allowed(request,origin,*,unsafe=False):
    try:
        peer=request.client.host if request.client else ''
        allowed_peer=ipaddress.ip_address(peer).is_loopback
        expected=urlsplit(origin)
        exact=(request.url.scheme==expected.scheme and request.url.netloc==expected.netloc)
        return bool(allowed_peer and exact and (not unsafe or request.headers.get('origin')==origin.rstrip('/')))
    except (ValueError,TypeError):return False


def new_password(value,username):
    text=password_text(value)
    if len(text)<15:raise ValueError('Use a passphrase of 15–128 characters. Spaces are allowed.')
    key=username_key(username)
    # Screening may compare a padded/common pattern; the hashed password itself
    # keeps every space and is never trimmed or silently truncated.
    screen=text.casefold().strip()
    repeated=bool(screen and len(screen)%len(key)==0 and screen==key*(len(screen)//len(key)))
    if screen in BLOCKLIST or not screen or len(set(screen))==1 or repeated:
        raise ValueError('Choose a less common passphrase that is different from your username.')
    return text


class LocalAccounts:
    def __init__(self,database):
        self.database=database

    def available(self):
        return bool(self.database.fetch_one("SELECT 1 FROM local_credentials l JOIN principals p ON p.id=l.principal_id WHERE p.status='active' AND p.issuer=? LIMIT 1",(LOCAL_ISSUER,)))

    def context(self):
        now=now_seconds();raw=secrets.token_urlsafe(40);csrf=secrets.token_urlsafe(32)
        with self.database.transaction(timeout=.1) as c:
            c.execute('DELETE FROM local_login_contexts WHERE expires_at<=? OR consumed_at IS NOT NULL',(now,))
            if c.execute('SELECT count(*) FROM local_login_contexts').fetchone()[0]>=64:
                raise LoginRejected('Sign-in is temporarily busy. Try again shortly.',429,5)
            c.execute('INSERT INTO local_login_contexts VALUES (?,?,?,NULL,?)',(digest(raw),digest(csrf),now+300,now))
        return raw,csrf

    def consume_context(self,raw,csrf):
        now=now_seconds()
        with self.database.transaction(timeout=.1) as c:
            row=c.execute('SELECT * FROM local_login_contexts WHERE context_hash=?',(digest(raw or ''),)).fetchone()
            if not row or row['consumed_at'] is not None or row['expires_at']<=now or not hmac.compare_digest(row['csrf_hash'],digest(csrf or '')):
                raise LoginRejected('Sign-in form expired. Please try again.',403)
            c.execute('UPDATE local_login_contexts SET consumed_at=? WHERE context_hash=?',(now,row['context_hash']))

    def reserve_attempt(self,username):
        now=now_seconds();account=digest(username_key(username));blocked=None
        with self.database.transaction(timeout=.1) as c:
            c.execute('DELETE FROM local_login_limits WHERE updated_at<? AND blocked_until<=?',(now-900,now))
            if c.execute('SELECT count(*) FROM local_login_limits').fetchone()[0]>=1024 and not c.execute("SELECT 1 FROM local_login_limits WHERE scope='account' AND key_hash=?",(account,)).fetchone():
                blocked=60
            rows=[]
            for scope,key,window in [('global','all',60),('account',account,900)]:
                r=c.execute('SELECT * FROM local_login_limits WHERE scope=? AND key_hash=?',(scope,key)).fetchone()
                start=r['window_start'] if r else now;attempts=r['attempts'] if r else 0;until=r['blocked_until'] if r else 0
                if now>=start+window:start,attempts,until=now,0,0
                if until>now:blocked=max(blocked or 0,until-now)
                if scope=='global' and attempts>=30:blocked=max(blocked or 0,max(1,start+60-now))
                rows.append((scope,key,start,attempts,until))
            if blocked is None:
                for scope,key,start,attempts,until in rows:
                    attempts+=1
                    if scope=='account' and attempts>=5:until=now+min(900,60*2**min(4,attempts-5))
                    c.execute('INSERT INTO local_login_limits VALUES (?,?,?,?,?,?) ON CONFLICT(scope,key_hash) DO UPDATE SET window_start=excluded.window_start,attempts=excluded.attempts,blocked_until=excluded.blocked_until,updated_at=excluded.updated_at',
                        (scope,key,start,attempts,until,now))
        if blocked is not None:raise LoginRejected('Sign-in temporarily paused. Try again later.',429,blocked)

    def verify(self,username,password):
        key=username_key(username);text=password_text(password)
        self.reserve_attempt(key)
        if not HASH_SLOTS.acquire(blocking=False):raise LoginRejected('Sign-in is temporarily busy. Try again shortly.',429,1)
        try:
            row=self.database.fetch_one('SELECT l.*,p.status,p.issuer FROM local_credentials l JOIN principals p ON p.id=l.principal_id WHERE username_key=?',(key,))
            if row and row['issuer']==LOCAL_ISSUER:encoded=row['password_hash']
            else:encoded=DUMMY_HASH
            try:
                params=extract_parameters(encoded)
                if params.type!=Type.ID or params.version!=19 or not 1<=params.memory_cost<=65536 or not 1<=params.time_cost<=3 or params.parallelism!=1 or params.hash_len!=32 or params.salt_len!=16:
                    encoded=DUMMY_HASH
            except (ValueError,Argon2Error):encoded=DUMMY_HASH
            try:valid=HASHER.verify(encoded,text)
            except (Argon2Error,ValueError):valid=False
            if not valid or not row or row['status']!='active' or row['issuer']!=LOCAL_ISSUER:raise LoginRejected()
            replacement=HASHER.hash(text) if HASHER.check_needs_rehash(encoded) else None
            return {**row,'replacement_hash':replacement}
        finally:HASH_SLOTS.release()

    def confirm(self,c,credential):
        current=c.execute('SELECT l.*,p.status,p.issuer FROM local_credentials l JOIN principals p ON p.id=l.principal_id WHERE l.principal_id=?',(credential['principal_id'],)).fetchone()
        if not current or current['status']!='active' or current['issuer']!=LOCAL_ISSUER or current['credential_version']!=credential['credential_version'] or not hmac.compare_digest(current['password_hash'],credential['password_hash']):raise LoginRejected()
        if credential['replacement_hash']:
            c.execute('UPDATE local_credentials SET password_hash=?,credential_version=credential_version+1,updated_at=? WHERE principal_id=?',(credential['replacement_hash'],utc_now(),credential['principal_id']))
        c.execute("DELETE FROM local_login_limits WHERE scope='account' AND key_hash=?",(digest(credential['username_key']),))

    def create(self,username,password):
        key=username_key(username);encoded=HASHER.hash(new_password(password,username));now=utc_now();ident=new_id('principal')
        with self.database.transaction() as c:
            if c.execute('SELECT 1 FROM local_credentials LIMIT 1').fetchone():raise ValueError('A local account already exists. Use the owner-only reset command.')
            c.execute("INSERT INTO principals VALUES (?,?,?,?,NULL,'active',?,?)",(ident,LOCAL_ISSUER,secrets.token_hex(24),username,now,now))
            c.execute('INSERT INTO local_credentials VALUES (?,?,?,?,1,?,?)',(ident,key,username,encoded,now,now))
            c.execute('INSERT INTO workspace_roles VALUES (?,?,?,?)',(ident,'buyer','local_os_owner_bootstrap',now))
            self._audit(c,ident,'local_account_created')
        return ident

    def reset_password(self,username,password):
        key=username_key(username);encoded=HASHER.hash(new_password(password,username));now=utc_now()
        with self.database.transaction() as c:
            row=c.execute("SELECT l.principal_id FROM local_credentials l JOIN principals p ON p.id=l.principal_id WHERE l.username_key=? AND p.status='active' AND p.issuer=?",(key,LOCAL_ISSUER)).fetchone()
            if not row:raise ValueError('An active local account was not found.')
            ident=row['principal_id']
            c.execute('UPDATE local_credentials SET password_hash=?,credential_version=credential_version+1,updated_at=? WHERE principal_id=?',(encoded,now,ident))
            c.execute('UPDATE auth_sessions SET revoked_at=? WHERE principal_id=? AND revoked_at IS NULL',(now,ident))
            c.execute("DELETE FROM local_login_limits WHERE scope='account' AND key_hash=?",(digest(key),))
            self._audit(c,ident,'local_password_reset_sessions_revoked')
        return ident

    @staticmethod
    def _audit(c,ident,action,reason='Local OS owner account management'):
        c.execute("INSERT INTO access_audit VALUES (?,?, 'CLI','local-account',?,?,'allow',?,?)",(new_id('audit'),ident,action,ident,reason,utc_now()))


def local_operator(database, username, *, enabled=None):
    """Trusted owner CLI only. Web callers never dispatch this operation.

    A responsibility is not a record/case grant or a live release. Restrict this
    recovery path to Operator; creation remains Buyer-only.
    """
    if enabled is not None and type(enabled) is not bool:
        raise ValueError('Operator state must be explicit.')
    with database.transaction(timeout=.1) as c:
        require_current_schema(database,connection=c)
        row=c.execute("""SELECT p.id,l.username_display FROM principals p
            JOIN local_credentials l ON l.principal_id=p.id
            WHERE l.username_key=? AND p.issuer=? AND p.status='active'""",
            (username_key(username),LOCAL_ISSUER)).fetchone()
        if not row:raise ValueError('An active local account was not found.')
        ident=row['id']
        before=bool(c.execute("SELECT 1 FROM workspace_roles WHERE principal_id=? AND role='operator'",(ident,)).fetchone())
        if enabled is not None:
            access=AccessService(database)
            if enabled:access.assign_role(ident,'operator',assigned_by=f'local_os_owner:{os.getuid()}',connection=c)
            else:access.remove_role(ident,'operator',connection=c)
            action='local_operator_'+('granted' if enabled else 'revoked')
            LocalAccounts._audit(c,ident,action,
                f'Local OS owner uid={os.getuid()}; operator {before}->{enabled}; no record/case grants or release changes')
        roles=[r['role'] for r in c.execute('SELECT role FROM workspace_roles WHERE principal_id=? ORDER BY role',(ident,))]
        return {'username':row['username_display'],'roles':roles,'changed':enabled is not None and before!=enabled}


def import_authorization(database, username):
    """Freeze an existing personal sign-in, never create one for an import."""
    row=database.fetch_one("""SELECT p.id principal_id,l.credential_version,s.session_hash
        FROM principals p JOIN local_credentials l ON l.principal_id=p.id
        JOIN auth_sessions s ON s.principal_id=p.id
        WHERE l.username_key=? AND p.issuer=? AND p.status='active'
          AND s.revoked_at IS NULL AND s.expires_at>?
        ORDER BY s.created_at DESC,s.session_hash LIMIT 1""",(username_key(username),LOCAL_ISSUER,utc_now()))
    if not row:raise PermissionError('Sign into the actual local account before importing')
    return dict(row)


def activate_research(database, username, config, *, expected_config_id, reason):
    """OS-owner command: only research settings, never general administration.

    The CLI checks the owned DB before entering here. Browser routes do not call
    this function; their existing release-role requirements are unchanged.
    """
    from saqr.contracts.schemas import OperatingConfigInput
    from saqr.controls.settings import SettingsService
    require_current_schema(database)
    row=database.fetch_one("SELECT p.id FROM principals p JOIN local_credentials l ON l.principal_id=p.id WHERE l.username_key=? AND p.issuer=? AND p.status='active'",(username_key(username),LOCAL_ISSUER))
    if not row:raise ValueError('An active local account was not found.')
    if not 20<=len(reason.strip())<=1000:raise ValueError('Record the explicit research activation reason (20–1000 characters).')
    active=database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1")
    if not active or active['id']!=expected_config_id:raise ValueError('Active configuration changed; review a fresh activation')
    previous=OperatingConfigInput.model_validate(json.loads(active['config_json']),context={'historical_read':True})
    candidate=OperatingConfigInput.model_validate(config)
    old,new=previous.model_dump(mode='json'),candidate.model_dump(mode='json')
    for value in (old,new):
        value.pop('retrieval')
        value['integrations'].pop('supplier_index')
    if old!=new:raise ValueError('This owner command changes only retrieval and supplier-index settings.')
    if candidate.integrations.search.enabled or candidate.integrations.mailbox.enabled or candidate.release.external_actions!='disabled':
        raise ValueError('Keep retired search, supplier correspondence and external actions disabled.')
    service=SettingsService(database,previous.operating_scope.model_dump(),previous.session_minutes)
    draft=service.create_draft(row['id'],candidate,f'Local OS owner uid={os.getuid()}: {reason.strip()}')
    reviewed=service.validate(draft['id'],row['id'])
    if not reviewed['validation']['valid']:raise ValueError('Research configuration rejected: '+ '; '.join(reviewed['validation']['errors']))
    return service.activate(draft['id'],row['id'],expected_active_id=expected_config_id,local_owner=True)


def require_goal_first_activation(database, principal_id, previous, candidate, connection):
    """Narrow local maintenance boundary; never general configuration drafting."""
    access=AccessService(database);principal=access.get_principal(principal_id)
    if any(not access.permits(principal,p)[0] for p in ('config:validate','release:activate')):
        raise PermissionError('Current Operator and Release Owner responsibilities are required')
    old,new=previous.model_dump(mode='json'),candidate.model_dump(mode='json')
    for value in (old,new):value.pop('goal_first_entry')
    if old!=new:raise ValueError('This owner command changes only the goal-first entry flag')
    index=candidate.integrations.supplier_index
    if (candidate.integrations.search.enabled or candidate.integrations.mailbox.enabled
            or candidate.release.external_actions!='disabled' or index.public_read
            or index.collection or index.live_approved or index.automatic_discovery.enabled):
        raise ValueError('Keep every external live-action gate disabled')
    control=connection.execute('SELECT state FROM runtime_control WHERE id=1').fetchone()
    if not control or control['state']!='draining':raise ValueError('Drain local dispatch before activation')
    if connection.execute("SELECT 1 FROM runtime_operations WHERE state IN ('running','uncertain') AND kind!='case_queue'").fetchone():
        raise ValueError('Retain and review in-flight or uncertain capacity before activation')
    if any(connection.execute(f'SELECT 1 FROM {t} WHERE lease_token IS NOT NULL').fetchone()
           for t in ('case_runs','market_research','index_jobs','embedding_builds')):
        raise ValueError('Native writer leases must settle before activation')


def activate_goal_first(database, username, enabled, *, expected_config_id, reason):
    """OS-owned local store plus current native responsibilities; no grants."""
    from saqr.contracts.schemas import OperatingConfigInput
    from saqr.controls.settings import SettingsService
    owner_database(database.path);require_current_schema(database)
    if type(enabled) is not bool:raise ValueError('Choose a Boolean goal-first entry value')
    if not isinstance(reason,str) or not 20<=len(reason.strip())<=1000:
        raise ValueError('Record the explicit local activation reason (20–1000 characters)')
    row=database.fetch_one("SELECT p.id FROM principals p JOIN local_credentials l ON l.principal_id=p.id WHERE l.username_key=? AND p.issuer=? AND p.status='active'",(username_key(username),LOCAL_ISSUER))
    if not row:raise ValueError('An active local account was not found')
    with database.read_snapshot() as con:
        active=con.execute("SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY rowid DESC LIMIT 1").fetchone()
        if not active or active['id']!=expected_config_id:raise ValueError('Active configuration changed; review a fresh activation')
        previous=OperatingConfigInput.model_validate(json.loads(active['config_json']),context={'historical_read':True})
        candidate=previous.model_copy(update={'goal_first_entry':enabled})
        require_goal_first_activation(database,row['id'],previous,candidate,con)
    service=SettingsService(database,previous.operating_scope.model_dump(),previous.session_minutes)
    draft=service.create_draft(row['id'],candidate,f'Local OS owner uid={os.getuid()}: {reason.strip()}')
    reviewed=service.validate(draft['id'],row['id'])
    if not reviewed['validation']['valid']:raise ValueError('Goal-first configuration rejected: '+'; '.join(reviewed['validation']['errors']))
    return service.activate(draft['id'],row['id'],expected_active_id=expected_config_id,local_owner=True,goal_first_only=True)


def require_import_session(connection, authorization, principal_id):
    if not isinstance(authorization,dict) or set(authorization)!={'principal_id','credential_version','session_hash'} or authorization['principal_id']!=principal_id:
        raise PermissionError('A current personal sign-in is required for import')
    row=connection.execute("""SELECT 1 FROM principals p
        JOIN local_credentials l ON l.principal_id=p.id JOIN auth_sessions s ON s.principal_id=p.id
        WHERE p.id=? AND p.issuer=? AND p.status='active' AND l.credential_version=?
          AND s.session_hash=? AND s.revoked_at IS NULL AND s.expires_at>?""",
        (principal_id,LOCAL_ISSUER,authorization['credential_version'],authorization['session_hash'],utc_now())).fetchone()
    if not row:raise PermissionError('Personal sign-in changed or expired; sign in again before importing')


def check_database_location(path):
    """Runtime data inside a checkout must be ignored and never tracked."""
    path=Path(path).absolute()
    if any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError('Use the owned, non-symlink runtime database path.')
    path=path.resolve()
    repository=next((p for p in path.parents if (p/'.git').exists()),None)
    if repository:
        try:
            tracked=subprocess.run(['git','-C',str(repository),'ls-files','--error-unmatch','--',str(path)],capture_output=True,timeout=3).returncode
            ignored=subprocess.run(['git','-C',str(repository),'check-ignore','--quiet','--no-index','--',str(path)],capture_output=True,timeout=3).returncode
        except (OSError,subprocess.SubprocessError):
            raise ValueError('The runtime database ignore status could not be verified') from None
        if tracked!=1 or ignored!=0:raise ValueError('The runtime database must remain ignored and untracked')
    return path


def owner_database(path):
    """CLI trust is the OS owner of a private regular DB, never a web request."""
    path=check_database_location(path)
    if not path.exists() or not stat.S_ISREG(path.stat().st_mode) or path.stat().st_uid!=os.getuid() or path.stat().st_nlink!=1 or path.parent.stat().st_uid!=os.getuid():
        raise ValueError('The current OS account must own the existing database and its directory.')
    files=[path]
    for suffix in ('-wal','-shm','-journal'):
        side=Path(str(path)+suffix)
        # is_symlink also catches a broken link, unlike exists(). Inspect every
        # sidecar before chmod/open so a FIFO/directory/alias never reaches SQLite.
        if side.is_symlink():raise ValueError('Use owned, regular, single-link database sidecars.')
        if side.exists():
            info=side.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_nlink!=1:
                raise ValueError('Use owned, regular, single-link database sidecars.')
            files.append(side)
    path.parent.chmod(0o700)
    for file in files:file.chmod(0o600)
    return path


def require_current_schema(database, *, connection=None):
    """Role inspection/changes must not migrate a foreign, old or newer DB."""
    expected={p.stem for p in database.migrations_path.glob('*.sql')}
    try:
        if connection is None:
            with closing(sqlite3.connect(database.path.as_uri()+'?mode=ro',uri=True,timeout=.1)) as c:
                return require_current_schema(database,connection=c)
        applied={r[0] for r in connection.execute('SELECT version FROM schema_migrations')}
        connection.execute('SELECT principal_id,username_key FROM local_credentials LIMIT 0')
    except sqlite3.DatabaseError:
        raise ValueError('Use an initialized Saqr database with the current schema; role commands never migrate it.') from None
    if applied!=expected:
        raise ValueError('Use the matching current Saqr schema; role commands never run an older writer or migrate it.')


def main():
    parser=argparse.ArgumentParser(description='Manage the single local Saqr account without email.')
    parser.add_argument('action',choices=['init','reset-password','roles','grant-operator','revoke-operator','activate-research','activate-goal-first'])
    parser.add_argument('--username',required=True)
    parser.add_argument('--database',default=os.getenv('SAQR_DATABASE_PATH',str(Path(__file__).parents[4]/'var/saqr.db')))
    parser.add_argument('--config')
    parser.add_argument('--expected-config-id')
    parser.add_argument('--reason')
    parser.add_argument('--enabled',choices=['true','false'])
    args=parser.parse_args()
    try:
        username_key(args.username)
        db=Database(owner_database(args.database))
        if args.action=='activate-goal-first':
            if args.enabled is None or not args.expected_config_id or not args.reason:
                raise ValueError('Provide --enabled, --expected-config-id and --reason')
            result=activate_goal_first(db,args.username,args.enabled=='true',expected_config_id=args.expected_config_id,reason=args.reason)
            print(json.dumps({'id':result['id'],'status':result['status'],'version':result['version'],'goal_first_entry':result['config']['goal_first_entry']}))
            return
        if args.action=='activate-research':
            if not args.config or not args.expected_config_id or not args.reason:raise ValueError('Supply the reviewed private config, expected active ID and activation reason.')
            path=Path(args.config).absolute()
            if any(p.is_symlink() for p in (path,*path.parents)):raise ValueError('Use an owned regular private configuration file.')
            info=path.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_nlink!=1 or info.st_mode&0o077 or info.st_size>262144:
                raise ValueError('Use an owned, single-link configuration file of at most 256 KiB with owner-only permissions.')
            result=activate_research(db,args.username,json.loads(path.read_text()),expected_config_id=args.expected_config_id,reason=args.reason)
            print(json.dumps({'id':result['id'],'status':result['status'],'version':result['version'],'validation':result['validation']}))
            return
        if args.action in {'roles','grant-operator','revoke-operator'}:
            require_current_schema(db)
            enabled={'roles':None,'grant-operator':True,'revoke-operator':False}[args.action]
            print(json.dumps(local_operator(db,args.username,enabled=enabled)))
            return
        db.migrate();accounts=LocalAccounts(db)
        if args.action=='init' and db.fetch_one('SELECT 1 FROM local_credentials LIMIT 1'):raise ValueError('A local account already exists. Use reset-password.')
        if not os.isatty(0):raise ValueError('Run this command in your private interactive terminal.')
        with warnings.catch_warnings():
            # Refuse getpass's echoing fallback before it reads a password.
            warnings.simplefilter('error',getpass.GetPassWarning)
            first=getpass.getpass('New passphrase (15–128 characters): ')
            second=getpass.getpass('Repeat passphrase: ')
        if first!=second:raise ValueError('Passphrases did not match. Nothing changed.')
        ident=accounts.create(args.username,first) if args.action=='init' else accounts.reset_password(args.username,first)
        first=second=None
        print(f'Local account {args.username}: {args.action} completed. Account ID: {ident}.')
    except getpass.GetPassWarning:
        parser.exit(1,'A hidden password prompt is unavailable. Use a private interactive terminal.')
    except (ValueError,PermissionError,EOFError,KeyboardInterrupt) as exc:
        parser.exit(1,str(exc) if isinstance(exc,(ValueError,PermissionError)) else 'Setup cancelled. No password was printed.')


if __name__=='__main__':main()

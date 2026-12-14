"""Durable local admission, drain and content-free operation timing.

This is capacity control, never a grant of source access, provider permission or
money. No remote request runs under a database lock. Uncertain dispatch retains
its slot until explicitly reconciled after the original owner has exited.
"""
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from datetime import UTC, datetime, timedelta
from time import monotonic, sleep
from uuid import uuid4

from saqr.storage.database import json_text, read_json

ACTOR = ContextVar('saqr_request_actor', default=None)
BATCH = ContextVar('saqr_native_worker_batch', default=None)
DEFAULTS = dict(buyer_active=1, shared_active=2, buyer_pending=10,
                buyer_calls_24h=1000, shared_calls_24h=2000,
                buyer_units_24h=1000000, shared_units_24h=2000000,
                drain_seconds=30)


def timestamp():
    return datetime.now(UTC).isoformat(timespec='microseconds')


@contextmanager
def acting_as(actor_id):
    token = ACTOR.set(actor_id)
    try:
        yield
    finally:
        ACTOR.reset(token)


class AdmissionDenied(ValueError):
    pass


def actor_for(repository, case_id=None, explicit=None):
    """Current native identity only; fixture identities never authorize records."""
    actor = explicit or ACTOR.get()
    case = repository.require_case(case_id) if case_id else None
    if case and case['status'] == 'stopped':
        raise AdmissionDenied('The buyer stopped this case')
    if actor == 'fixture:' + str(case_id) and case and case['data_label'] == 'development_fixture':
        return actor
    if not actor:
        if case and case['data_label'] == 'development_fixture':
            return 'fixture:' + case_id
        raise AdmissionDenied('A current requesting account is required; historical ownership is unknown')
    from saqr.controls.access import AccessService
    service = AccessService(repository.database)
    principal = service.get_principal(actor)
    if not service.permits(principal, 'case:operate' if case else 'cases:create', case_id)[0]:
        raise AdmissionDenied('Current account or case permission no longer permits this work')
    return actor


class RuntimeControl:
    def __init__(self, database):
        self.database = database

    def control(self, connection=None):
        if connection is None:
            saved=self.database.fetch_one('SELECT * FROM runtime_control WHERE id=1')
            if saved:return saved
            with self.database.transaction() as con:
                return self.control(con)
        connection.execute("INSERT OR IGNORE INTO runtime_control(id,version,deployment_id,state,policy_json,changed_by,reason,updated_at) VALUES (1,1,?,'accepting',?,NULL,?,?)",
                           ('deployment_' + uuid4().hex, json_text(DEFAULTS), 'Initial conservative local limits; not measured capacity', timestamp()))
        return dict(connection.execute('SELECT * FROM runtime_control WHERE id=1').fetchone())

    def configure(self, policy, *, actor, expected_version, reason):
        self.authorize(actor)
        if not isinstance(policy,dict) or set(policy) != set(DEFAULTS) or any(type(v) is not int or not 1 <= v <= 100000000 for v in policy.values()):
            raise ValueError('Declare every bounded positive integer capacity limit')
        if policy['buyer_active'] > policy['shared_active'] or policy['drain_seconds'] > 60:
            raise ValueError('Buyer capacity must fit shared capacity; drain is at most 60 seconds')
        if not isinstance(reason, str) or len(reason.strip()) < 10:
            raise ValueError('Record the reviewed policy reason')
        with self.database.transaction() as con:
            self.authorize(actor)
            old = self.control(con)
            if type(expected_version) is not int or old['version'] != expected_version:
                raise ValueError('Runtime policy changed; review the current version')
            con.execute('UPDATE runtime_control SET version=version+1,policy_version=policy_version+1,policy_json=?,changed_by=?,reason=?,updated_at=? WHERE id=1',
                        (json_text(policy), actor, reason, timestamp()))
        return self.snapshot()

    def config_id(self, con):
        row = con.execute("SELECT id FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1").fetchone()
        return row[0] if row else None

    def require_accepting(self, connection=None):
        if self.control(connection)['state'] != 'accepting':
            raise AdmissionDenied('Saqr is draining; no new work may be dispatched')

    def require_pending(self,actor,connection):
        policy=read_json(self.control(connection)['policy_json'])
        count=connection.execute("SELECT COUNT(*) FROM runtime_operations WHERE actor_id=? AND state='queued'",(actor,)).fetchone()[0]
        count+=connection.execute("SELECT COUNT(*) FROM index_jobs WHERE actor=? AND status IN ('queued','running') AND lease_token IS NULL",(actor,)).fetchone()[0]
        count+=connection.execute("SELECT COUNT(*) FROM embedding_builds WHERE actor_id=? AND status IN ('queued','running') AND lease_token IS NULL",(actor,)).fetchone()[0]
        if count>=policy['buyer_pending']:raise AdmissionDenied('This account has reached its pending-work limit')

    def worker_actor(self,table,ident):
        from saqr.controls.access import AccessService
        if table not in {'index_jobs','embedding_builds'}:raise ValueError('Unknown native worker kind')
        row=self.database.fetch_one(f'SELECT * FROM {table} WHERE id=?',(ident,))
        if not row:raise KeyError('Native worker job not found')
        if row['status'] not in {'queued','running'}:raise AdmissionDenied('Native worker job is not eligible for dispatch')
        actor=row['actor'] if table=='index_jobs' else row['actor_id']
        access=AccessService(self.database)
        try:principal=access.get_principal(actor)
        except KeyError:
            if read_json(row['input_json']).get('fixture') is True:return 'fixture-job:'+table+':'+actor
            raise PermissionError('The saved requesting account is unavailable') from None
        permission='collection:operate' if table=='index_jobs' else 'retrieval:operate'
        if not access.permits(principal,permission)[0]:raise PermissionError('The saved requesting account no longer permits this worker')
        return actor

    def check_capacity(self, con, actor, kind, units, policy):
        """Read the same capacity guards used by atomic admission; reserve nothing."""
        active = list(con.execute("SELECT actor_id FROM runtime_operations WHERE state IN ('running','uncertain') AND kind!='case_queue'"))
        if len(active) >= policy['shared_active'] or sum(r[0]==actor for r in active) >= policy['buyer_active']:
            raise AdmissionDenied('Active or uncertain work occupies the account/shared capacity')
        cutoff = (datetime.now(UTC)-timedelta(hours=24)).isoformat()
        used = list(con.execute("SELECT actor_id,reserved_units,actual_units FROM runtime_operations WHERE kind='model' AND created_at>=?", (cutoff,)))
        # Earlier calls retain their actual attribution or an unknown owner.
        legacy = list(con.execute("SELECT requested_by,input_units,output_units FROM model_calls m WHERE created_at>=? AND dispatch_state='attempted' AND NOT EXISTS(SELECT 1 FROM runtime_operations o WHERE o.attempt_id=m.id)", (cutoff,)))
        if kind=='model':
            if any(r[1] is None or r[2] is None for r in legacy):
                raise AdmissionDenied('Earlier model usage in this accounting window needs reconciliation')
            shared = sum(int(r[2]) if r[2] is not None else r[1] for r in used) + sum(r[1]+r[2] for r in legacy)
            buyer = sum(int(r[2]) if r[2] is not None else r[1] for r in used if r[0]==actor) + sum(r[1]+r[2] for r in legacy if r[0]==actor)
            if (len(used)+len(legacy) >= policy['shared_calls_24h'] or sum(r[0]==actor for r in used+legacy) >= policy['buyer_calls_24h']
                    or shared+units > policy['shared_units_24h'] or buyer+units > policy['buyer_units_24h']):
                raise AdmissionDenied('The rolling 24-hour model work allowance is exhausted')

    def require_case_available(self, con, case_id):
        """Hold only new automated work; inspection and recovery remain available."""
        if case_id and con.execute("SELECT 1 FROM runtime_operations WHERE case_id=? AND state='uncertain' AND kind!='case_queue'", (case_id,)).fetchone():
            raise AdmissionDenied('This case has uncertain work; review its retained operation before starting new automated work')

    def acquire(self, repository, *, kind, key, case_id=None, actor=None, units=0, queued=False, connection=None, job_table=None, job_id=None):
        actor = self.worker_actor(job_table,job_id) if job_table else actor_for(repository, case_id, actor)
        if not isinstance(key,str) or not 1 <= len(key) <= 240 or type(units) is not int or not 0 <= units <= 100000000:
            raise ValueError('A stable bounded operation key and unit reservation are required')
        if kind not in {'model','case_queue','source','retrieval'} or queued != (kind == 'case_queue'):
            raise ValueError('Use a declared operation kind and queue mode')
        key = (job_id or case_id or 'intake') + ':' + key
        with (nullcontext(connection) if connection is not None else self.database.transaction()) as con:
            if job_table:self.worker_actor(job_table,job_id)
            else:actor_for(repository,case_id,actor)
            control = self.control(con); policy = read_json(control['policy_json'])
            if control['state'] != 'accepting':
                raise AdmissionDenied('Saqr is draining; existing work and receipts remain saved')
            self.require_case_available(con, case_id)
            if con.execute('SELECT id FROM runtime_operations WHERE kind=? AND actor_id=? AND operation_key=?', (kind,actor,key)).fetchone():
                raise AdmissionDenied('This operation key is already reserved; inspect its saved result')
            if queued:
                self.require_pending(actor,con)
            else:
                self.check_capacity(con, actor, kind, units, policy)
            ident = 'operation_' + uuid4().hex
            from saqr.model_service.lifecycle import execution_owner
            owner = None if queued else execution_owner(self.database.path)
            now = timestamp()
            con.execute('''INSERT INTO runtime_operations(id,case_id,actor_id,kind,operation_key,state,owner_id,policy_version,config_id,reserved_units,created_at,started_at,job_table,job_id)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (ident,case_id,actor,kind,key,'queued' if queued else 'running',owner,control['policy_version'],self.config_id(con),units,now,None if queued else now,job_table,job_id))
        return ident

    def bind_attempt(self, ident, attempt_id):
        self.database.execute('UPDATE runtime_operations SET attempt_id=? WHERE id=? AND state=\'running\'', (attempt_id,ident))

    def guard(self, repository, ident, *, publication=False):
        row = self.database.fetch_one('SELECT * FROM runtime_operations WHERE id=?', (ident,))
        if not row or row['state'] != 'running':
            raise AdmissionDenied('This operation is not running')
        if row['job_table']:
            if self.worker_actor(row['job_table'],row['job_id'])!=row['actor_id']:raise AdmissionDenied('Worker ownership changed')
        else:actor_for(repository,row['case_id'],None if row['actor_id'].startswith('fixture:') else row['actor_id'])
        with self.database.read_snapshot(fresh=True) as con:
            control = con.execute('SELECT * FROM runtime_control WHERE id=1').fetchone()
            if control['policy_version'] != row['policy_version'] or self.config_id(con) != row['config_id']:
                raise AdmissionDenied('Runtime policy or active configuration changed')
            if not publication and control['state'] != 'accepting':
                raise AdmissionDenied('New dispatch is closed while Saqr drains')
        return row

    @contextmanager
    def worker_batch(self,table,ident):
        from saqr.storage.repository import CaseRepository
        repo=CaseRepository(self.database)
        operation=self.acquire(repo,kind='source' if table=='index_jobs' else 'retrieval',key=uuid4().hex,job_table=table,job_id=ident)
        token=BATCH.set((str(self.database.path.resolve()),operation))
        try:
            self.guard(repo,operation)
            yield operation
        except BaseException as exc:
            self.finish(operation,state='failed' if isinstance(exc,Exception) else 'uncertain',units=0 if isinstance(exc,Exception) else None)
            raise
        else:self.finish(operation,units=0)
        finally:BATCH.reset(token)

    def guard_worker_batch(self):
        value=BATCH.get()
        if value:
            if value[0]!=str(self.database.path.resolve()):raise AdmissionDenied('Worker batch belongs to another database')
            from saqr.storage.repository import CaseRepository
            self.guard(CaseRepository(self.database),value[1],publication=True)

    def finish(self, ident, *, state='completed', units=None):
        if state not in ('completed','failed','uncertain','cancelled') or (units is not None and (type(units) is not int or units<0)):
            raise ValueError('Invalid operation settlement')
        self.database.execute("UPDATE runtime_operations SET state=?,actual_units=?,finished_at=? WHERE id=? AND state IN ('queued','running')",
                              (state,str(units) if units is not None else None,timestamp(),ident))

    def reconcile(self, ident, *, reason, actor=None, completion_evidence_id=None):
        from saqr.model_service.lifecycle import owner_has_exited
        row = self.database.fetch_one("SELECT * FROM runtime_operations WHERE id=? AND state='uncertain'", (ident,))
        if not isinstance(reason,str) or len(reason.strip())<10 or not row or not owner_has_exited(self.database.path,row['owner_id']):
            raise AdmissionDenied('Proven prior-owner exit and an explicit reconciliation reason are required')
        from saqr.controls.access import AccessService
        from saqr.storage.repository import CaseRepository
        access=AccessService(self.database);principal=access.get_principal(actor)
        if row['case_id'] is None and row['kind'] == 'model' and not row['job_table']:
            from saqr.model_service.receipts import UsageReceipts
            if row['actor_id'] != actor or not access.permits(principal, 'recovery:run')[0]:
                raise PermissionError('Only the original chat owner with recovery authority can review this hold')
            if not isinstance(completion_evidence_id, str) or not completion_evidence_id:
                raise AdmissionDenied('Review the exact pre-case authentication rejection receipt')
            receipts = UsageReceipts(CaseRepository(self.database))
            with receipts.locked(), self.database.transaction() as con, self.database.bind_reads(con):
                principal = access.get_principal(actor)
                if not all(access.permits(principal, p)[0] for p in (
                        'recovery:run', 'release:activate', 'cases:create', 'data:approve')):
                    raise PermissionError('Current chat, recovery and release authority are required')
                current = self.database.fetch_one('SELECT * FROM runtime_operations WHERE id=?', (ident,))
                if (current != row or self.control(con)['state'] != 'draining'
                        or not owner_has_exited(self.database.path, row['owner_id'])
                        or (receipts.path / '.blocked').exists()
                        or not receipts.chat_auth_rejection(con, row, expected_digest=completion_evidence_id)):
                    raise AdmissionDenied('A drained workspace and the exact failed pre-case authentication receipt are required')
                con.execute("UPDATE runtime_operations SET state='failed' WHERE id=? AND state='uncertain'", (ident,))
                CaseRepository._audit(con, None, actor, 'runtime_capacity_reconciled', {
                    'operation_id': ident, 'attempt_id': row['attempt_id'], 'reason': reason,
                    'completion_evidence_id': completion_evidence_id, 'basis': 'precase_chat_auth_rejection',
                    'units': None, 'budget_released': False})
            return
        if row['job_table']:
            table=row['job_table'];permission='collection:operate' if table=='index_jobs' else 'retrieval:operate'
            native=self.database.fetch_one(f'SELECT * FROM {table} WHERE id=?',(row['job_id'],))
            if not access.permits(principal,permission)[0] or not native or native['lease_token'] or native['status'] in {'queued','running'}:
                raise AdmissionDenied('Review/stop the interrupted native job with its current Operator before releasing capacity; retain its usage')
        elif not row['case_id'] or not access.permits(principal,'recovery:run')[0] or not access.permits(principal,'case:operate',row['case_id'])[0]:
            raise PermissionError('Current recovery responsibility and case permission are required')
        units=row['actual_units']
        incomplete_tool=False
        needs_completion_evidence=False
        if row['attempt_id']:
            call = self.database.fetch_one('SELECT * FROM model_calls WHERE id=?',(row['attempt_id'],))
            if not call or call['status'] in ('running','returned'):
                raise AdmissionDenied('Model outcome and usage remain unresolved')
            from saqr.model_service.service import incomplete_brief_tool_attempt
            incomplete_tool=incomplete_brief_tool_attempt(call)
            if call['usage_state']=='reported' and not incomplete_tool:units=str(call['input_units']+call['output_units'])
            else:
                needs_completion_evidence=True
                if incomplete_tool:units=None
                evidence=self.database.fetch_one("SELECT * FROM evidence WHERE id=? AND case_id=? AND claim_type='billing' AND evidence_status='supported'",(completion_evidence_id,row['case_id']))
                value=read_json(evidence['value_json'],{}) if evidence else {}
                if value.get('model_call_id')!=row['attempt_id'] or value.get('provider_completed') is not True:
                    raise AdmissionDenied('Reviewed billing evidence must confirm this exact provider operation has completed; token counts stay unknown')
        with self.database.transaction() as con:
            # Hold the native write boundary while checking current authority;
            # a revoked grant or newly resumed job cannot release capacity.
            principal=access.get_principal(actor)
            if row['job_table']:
                native=con.execute(f'SELECT status,lease_token FROM {table} WHERE id=?',(row['job_id'],)).fetchone()
                if not access.permits(principal,permission)[0] or not native or native['lease_token'] or native['status'] in {'queued','running'}:
                    raise AdmissionDenied('The native job or current Operator authority changed')
            elif not access.permits(principal,'recovery:run')[0] or not access.permits(principal,'case:operate',row['case_id'])[0]:
                raise PermissionError('Current recovery responsibility and case permission are required')
            if needs_completion_evidence:
                current_call=con.execute('SELECT * FROM model_calls WHERE id=?',(row['attempt_id'],)).fetchone()
                current_evidence=con.execute('SELECT * FROM evidence WHERE id=?',(completion_evidence_id,)).fetchone()
                if not current_call or dict(current_call)!=call or not current_evidence or dict(current_evidence)!=evidence:
                    raise AdmissionDenied('The reviewed provider-completion proof changed')
            changed=con.execute("UPDATE runtime_operations SET state='failed',actual_units=?,finished_at=? WHERE id=? AND state='uncertain'", (units,timestamp(),ident)).rowcount
            if not changed:raise AdmissionDenied('This capacity reservation was already reconciled')
            CaseRepository(self.database)._audit(con,row['case_id'],actor,'runtime_capacity_reconciled',{'operation_id':ident,'reason':reason,'completion_evidence_id':completion_evidence_id,'units':units,'budget_released':False})

    def authorize(self, actor):
        from saqr.controls.access import AccessService
        access = AccessService(self.database)
        if not access.permits(access.get_principal(actor), 'release:activate')[0]:
            raise PermissionError('A current Release Owner must control runtime policy and drain state')

    def recover(self, repository=None):
        """A lost process leaves uncertain work; elapsed leases never release it."""
        from saqr.model_service.lifecycle import owner_has_exited
        for row in self.database.fetch_all("SELECT id,owner_id,case_id FROM runtime_operations WHERE state='running'"):
            if repository is not None and repository.allowed_case_ids is not None and (not row['case_id'] or not repository.allows_case(row['case_id'])):
                continue
            if owner_has_exited(self.database.path, row['owner_id']):
                self.finish(row['id'], state='uncertain')

    def request_shutdown(self, owner, *, require_exited_owners=False):
        """Close dispatch for OS shutdown or verified local restart; grant no role."""
        from saqr.model_service.lifecycle import execution_owner
        if owner != execution_owner(self.database.path):
            raise PermissionError('Only this process may record its OS shutdown')
        with self.database.transaction(timeout=1) as con:
            control = self.control(con)
            if require_exited_owners:
                from saqr.model_service.lifecycle import owner_has_exited
                from saqr.model_service.receipts import AccountingUnavailable
                previous = {path.stem for path in (self.database.path.resolve().parent /
                            'model-usage-receipts' / 'owners').glob('*.lock')}
                previous.update(row[0] for row in con.execute(
                    "SELECT owner_id FROM runtime_operations WHERE state IN ('running','uncertain')"))
                for prior in previous - {owner}:
                    if prior is None:
                        raise AdmissionDenied('Previous workspace ownership cannot be verified. Review recovery before restarting.')
                    try:
                        exited = owner_has_exited(self.database.path, prior)
                    except AccountingUnavailable as error:
                        raise AdmissionDenied('Previous workspace ownership cannot be verified. Review recovery before restarting.') from error
                    if not exited:
                        raise AdmissionDenied('Another process still owns this workspace. Stop it before restarting.')
                if control['state'] == 'draining':
                    return
            reason = ('Local startup after verified owner exit' if require_exited_owners else 'OS shutdown')
            reason += ': preserve receipts and reservations; explicit Release Owner resume required'
            con.execute("UPDATE runtime_control SET state='draining',version=version+1,changed_by=?,reason=?,updated_at=? WHERE id=1",
                        (owner,reason,timestamp()))

    def set_draining(self, *, actor, reason, expected_version):
        self.authorize(actor)
        if not isinstance(reason,str) or len(reason.strip()) < 10:raise ValueError('Record a shutdown reason')
        with self.database.transaction() as con:
            self.authorize(actor)
            row = self.control(con)
            if type(expected_version) is not int or row['version'] != expected_version:raise ValueError('Runtime state changed')
            # State has its own CAS version. In-flight work remains bound to
            # the unchanged policy version and may settle while draining.
            con.execute("UPDATE runtime_control SET state='draining',version=version+1,changed_by=?,reason=?,updated_at=? WHERE id=1",(actor,reason,timestamp()))
        return self.snapshot()

    def resume(self, *, actor, reason, expected_version):
        self.authorize(actor)
        with self.database.transaction() as con:
            self.authorize(actor)
            row=self.control(con)
            if type(expected_version) is not int or row['version']!=expected_version or not isinstance(reason,str) or len(reason.strip())<10:raise ValueError('Review current runtime state and record a reason')
            if con.execute("SELECT 1 FROM runtime_operations WHERE state IN ('running','uncertain') AND kind!='case_queue'").fetchone():
                raise AdmissionDenied('In-flight or uncertain work must settle before reopening')
            if any(con.execute(f'SELECT 1 FROM {table} WHERE lease_token IS NOT NULL').fetchone() for table in ('case_runs','market_research','index_jobs','embedding_builds')):
                raise AdmissionDenied('Native writer leases must settle before reopening')
            con.execute("UPDATE runtime_control SET state='accepting',version=version+1,changed_by=?,reason=?,updated_at=? WHERE id=1", (actor,reason,timestamp()))
        return self.snapshot()

    def resume_independent(self, *, actor, reason, expected_version, uncertain_operation_ids):
        """Explicitly reopen spare capacity without retiring any unknown work."""
        from saqr.controls.access import AccessService
        from saqr.model_service.lifecycle import owner_has_exited
        from saqr.model_service.receipts import AccountingUnavailable
        from saqr.storage.repository import CaseRepository
        self.authorize(actor)
        if (not isinstance(uncertain_operation_ids, list) or not 1 <= len(uncertain_operation_ids) <= 100
                or any(not isinstance(ident, str) or not 1 <= len(ident) <= 160 for ident in uncertain_operation_ids)
                or len(set(uncertain_operation_ids)) != len(uncertain_operation_ids)):
            raise ValueError('Explicitly acknowledge a nonempty unique bounded set of uncertain operation IDs')
        with self.database.transaction() as con, self.database.bind_reads(con):
            self.authorize(actor)
            access = AccessService(self.database)
            principal = access.get_principal(actor)
            if not access.permits(principal, 'recovery:run')[0]:
                raise PermissionError('Current recovery responsibility is required')
            control = self.control(con)
            if (type(expected_version) is not int or control['version'] != expected_version
                    or not isinstance(reason, str) or len(reason.strip()) < 10):
                raise ValueError('Review current runtime state and record a reason')
            if control['state'] != 'draining':
                raise AdmissionDenied('Independent reopening requires the current draining state')
            if con.execute("SELECT 1 FROM runtime_operations WHERE state='running'").fetchone():
                raise AdmissionDenied('Running work must settle before independent reopening')
            holds = list(con.execute("SELECT * FROM runtime_operations WHERE state='uncertain' AND kind!='case_queue' ORDER BY id"))
            if {row['id'] for row in holds} != set(uncertain_operation_ids):
                raise AdmissionDenied('The complete current uncertain operation set must be reviewed')
            for row in holds:
                if not row['case_id'] or row['kind'] != 'model' or row['job_table'] or row['job_id']:
                    raise AdmissionDenied('Only case-bound model holds permit independent reopening')
                if not access.permits(principal, 'case:view', row['case_id'])[0]:
                    raise PermissionError('Current case access to every retained hold is required')
                call = con.execute('SELECT * FROM model_calls WHERE id=?', (row['attempt_id'],)).fetchone()
                if (not call or call['case_id'] != row['case_id'] or not row['owner_id']
                        or call['execution_owner_id'] != row['owner_id'] or call['status'] in {'running', 'returned'}):
                    raise AdmissionDenied('Every hold requires its exact native case, call and exited owner')
                try:
                    exited = owner_has_exited(self.database.path, row['owner_id'])
                except AccountingUnavailable as exc:
                    raise AdmissionDenied('Original owner exit could not be verified') from exc
                if not exited:
                    raise AdmissionDenied('The original owner must have genuinely exited')
            if any(con.execute(f'SELECT 1 FROM {table} WHERE lease_token IS NOT NULL').fetchone()
                   for table in ('case_runs', 'market_research', 'index_jobs', 'embedding_builds')):
                raise AdmissionDenied('Native writer leases must settle before independent reopening')
            # Retained holds still occupy slots, calls and reserved rolling units.
            # Each future request must separately reserve its full current bound.
            self.check_capacity(con, actor, 'model', 1, read_json(control['policy_json']))
            con.execute("UPDATE runtime_control SET state='accepting',version=version+1,changed_by=?,reason=?,updated_at=? WHERE id=1",
                        (actor, reason, timestamp()))
            CaseRepository._audit(con, None, actor, 'runtime_independent_resumed', {
                'retained_operation_ids': sorted(uncertain_operation_ids),
                'policy_version': control['policy_version'], 'capacity_released': False, 'budget_released': False})
        return self.snapshot()

    def wait_drained(self, seconds=None):
        policy=read_json(self.control()['policy_json']); seconds=policy['drain_seconds'] if seconds is None else seconds
        if type(seconds) is not int or not 0<=seconds<=policy['drain_seconds']:raise ValueError('Wait only within the reviewed drain limit')
        deadline=monotonic()+seconds
        while True:
            result=self.snapshot()
            if not result['in_flight'] or monotonic()>=deadline:return result
            sleep(min(.1,max(0,deadline-monotonic())))

    def snapshot(self):
        row=self.control(); policy=read_json(row.pop('policy_json'))
        active=self.database.fetch_one("SELECT COUNT(*) n FROM runtime_operations WHERE state IN ('running','uncertain') AND kind!='case_queue'")['n']
        writers = {}
        for table in ('case_runs','market_research','index_jobs','embedding_builds'):
            writers[table] = self.database.fetch_one(f"SELECT COUNT(*) n FROM {table} WHERE lease_token IS NOT NULL")['n']
        return {**row,'policy':policy,'in_flight':active+sum(writers.values()),'active_operations':active,
                'writer_leases':writers,'remote_readiness':'unknown','ready_for_dispatch':row['state']=='accepting' and active<policy['shared_active']}

    def operations(self,actor,case_id=None):
        """Scoped triage IDs, never prompts, source content or another case."""
        from saqr.controls.access import AccessService
        access=AccessService(self.database);principal=access.get_principal(actor)
        if not access.permits(principal,'recovery:run')[0]:raise PermissionError('Current Operator responsibility is required')
        if case_id and not access.permits(principal,'case:view',case_id)[0]:raise PermissionError('Current case access is required')
        permissions=access.permissions(principal)
        clause="(EXISTS(SELECT 1 FROM case_access ca WHERE ca.principal_id=? AND ca.case_id=o.case_id) OR (o.case_id IS NULL AND ((o.job_table='index_jobs' AND ?) OR (o.job_table='embedding_builds' AND ?) OR o.actor_id=?)))"
        values=[actor,int('collection:operate' in permissions),int('retrieval:operate' in permissions),actor]
        if case_id:clause+=' AND o.case_id=?';values.append(case_id)
        clause+=" AND o.state IN ('queued','running','uncertain')"
        count=self.database.fetch_one('SELECT COUNT(*) n FROM runtime_operations o WHERE '+clause,values)['n']
        rows=self.database.fetch_all('SELECT id,case_id,kind,state,job_table,job_id,attempt_id,policy_version,created_at FROM runtime_operations o WHERE '+clause+' ORDER BY created_at,id LIMIT 100',values)
        return {'items':rows,'count':count,'cutoff':count>len(rows),'notice':'Only current permitted cases and worker jobs are listed. Unknown completion and monetary reconciliation remain separate.'}


def start_span(repository, case_id, key, stage):
    repository.require_case(case_id)
    ident='span_'+uuid4().hex
    repository.database.execute('INSERT OR IGNORE INTO operation_spans(id,case_id,operation_key,stage,started_at) VALUES (?,?,?,?,?)', (ident,case_id,key,stage,timestamp()))
    return repository.database.fetch_one('SELECT id FROM operation_spans WHERE case_id=? AND operation_key=? AND stage=?',(case_id,key,stage))['id']


def end_span(repository, ident, outcome='completed'):
    if outcome not in ('completed','failed','interrupted'):raise ValueError('Invalid span outcome')
    repository.database.execute('UPDATE operation_spans SET finished_at=?,outcome=? WHERE id=? AND finished_at IS NULL',(timestamp(),outcome,ident))

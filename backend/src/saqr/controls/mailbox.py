"""Finite native mail permission and accounting; account reachability grants none."""
from datetime import UTC, datetime, timedelta

from saqr.contracts.mailbox import MailboxProfile, MailboxSettings
from saqr.controls.access import AccessService
from saqr.controls.budget import exact_sum, operating_amount, reserve, settle
from saqr.controls.operations import RuntimeControl
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id


def now():return datetime.now(UTC)


def active_mailbox(database):
    config=database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active' ORDER BY version DESC LIMIT 1")
    settings=MailboxSettings.model_validate(read_json(config['config_json']).get('integrations',{}).get('mailbox',{})) if config else MailboxSettings()
    return settings


class MailboxPermissions:
    def __init__(self, repository):
        self.repo,self.db=repository,repository.database
        self.access=AccessService(self.db)

    def _actor(self, actor, permissions, case_id=None):
        principal=self.access.get_principal(actor)
        if any(not self.access.permits(principal,permission,case_id if permission.startswith('case:') else None)[0] for permission in permissions):
            raise PermissionError('Current native mail release, Data Owner and case permissions are required')
        return principal

    def snapshot(self):
        """Workspace-admin projection of saved profiles; never return a secret value."""
        import os
        settings=active_mailbox(self.db)
        rows=self.db.fetch_all('SELECT * FROM mailbox_releases ORDER BY rowid DESC LIMIT 1001')
        if len(rows)>1000:raise ValueError('The complete retained mail profile history exceeds its native bound')
        receipts=[]
        for row in rows:
            item={k:row[k] for k in ('id','profile_digest','expires_at','revoked_at','created_at')}
            item['profile']=read_json(row['profile_json'])
            try:
                if row['revoked_at']:raise PermissionError('This approval was revoked; review a new profile before future account use')
                from pydantic import ValidationError
                try:self.require_release(item['profile'],row['id'])
                except ValidationError:raise ValueError('This saved profile uses an older account format; its original approval is preserved, and a new reviewed profile is required') from None
                item['status']='current'
            except (ValueError,KeyError,PermissionError) as exc:item.update(status='blocked',reason=str(exc))
            receipts.append(item)
        current=next((r for r in receipts if r['id']==settings.release_id and r['status']=='current' and settings.profile
                      and r['profile']==settings.profile.model_dump(mode='json')),None)
        return {'provider':settings.provider,'enabled':settings.enabled,'configured':bool(settings.profile and settings.enabled),
                'active':bool(settings.enabled and current),'credential_configured':bool(settings.profile and os.getenv(settings.profile.password_env)),
                'release_id':settings.release_id,'profile':settings.profile.model_dump(mode='json') if settings.profile else None,'releases':receipts,
                'notice':'Account configuration grants no case access, recipient disclosure or supplier action. Each finite conversation needs its own current source/use permission.'}

    def approve_release(self, payload, actor):
        self._actor(actor,('release:activate','data:approve'))
        profile=payload.profile.model_dump(mode='json');binding=json_digest(profile)
        if payload.expected_binding!=binding:raise ValueError('Review the exact current mail profile before approving release')
        if not now()<payload.expires_at<=now()+timedelta(days=7):raise ValueError('The finite mail release must expire within seven days')
        raw=payload.model_dump(mode='json')
        with self.db.transaction() as con,self.db.bind_reads(con):
            self._actor(actor,('release:activate','data:approve'))
            old=con.execute('SELECT * FROM mailbox_releases WHERE approved_by=? AND request_key=?',(actor,payload.request_key)).fetchone()
            if old:
                if read_json(old['approval_json'])!=raw:raise ValueError('This mail release request belongs to different reviewed inputs')
                return {'id':old['id'],'profile_digest':binding}
            if con.execute('SELECT count(*) FROM mailbox_releases').fetchone()[0]>=1000:
                raise ValueError('The complete retained mail profile history bound is reached')
            ident=new_id('mail_release')
            con.execute('INSERT INTO mailbox_releases(id,request_key,profile_digest,profile_json,approved_by,approval_json,expires_at,created_at) VALUES (?,?,?,?,?,?,?,?)',
                        (ident,payload.request_key,binding,json_text(profile),actor,json_text(raw),payload.expires_at.astimezone(UTC).isoformat(),utc_now()))
            self.repo._audit(con,None,actor,'mailbox_release_approved',{'release_id':ident,'profile_digest':binding,'note':'Configuration still needs explicit native activation; this receipt sends nothing'})
        return {'id':ident,'profile_digest':binding}

    def require_release(self, profile, release_id):
        profile=profile if isinstance(profile,MailboxProfile) else MailboxProfile.model_validate(profile)
        binding=json_digest(profile.model_dump(mode='json'))
        release=self.db.fetch_one('SELECT * FROM mailbox_releases WHERE id=?',(release_id,))
        if (not release or release['revoked_at'] or now()>=datetime.fromisoformat(release['expires_at'])
                or release['profile_digest']!=binding or read_json(release['profile_json'])!=profile.model_dump(mode='json')):
            raise PermissionError('A current exact-profile mail release approval is required')
        self._actor(release['approved_by'],('release:activate','data:approve'))
        return release,profile

    def approve_run(self, case_id, supplier_id, run_id, payload, actor):
        self._actor(actor,('data:approve','case:control'),case_id)
        self.repo.require_supplier(case_id,supplier_id)
        with self.db.transaction() as con,self.db.bind_reads(con):
            self._actor(actor,('data:approve','case:control'),case_id)
            self.repo.require_result_publication(case_id,con)
            run=self.db.fetch_one('SELECT * FROM engagement_runs WHERE id=? AND case_id=? AND supplier_id=?',(run_id,case_id,supplier_id))
            if not run or run['status'] not in {'queued','waiting','paused'}:raise ValueError('Approve mail source/use only for this current finite conversation')
            settings=active_mailbox(self.db)
            if not settings.enabled or settings.provider!='smtp_imap' or settings.profile is None:raise PermissionError('The reviewed SMTP/IMAP profile is not active')
            release,profile=self.require_release(settings.profile,settings.release_id)
            binding=json_digest(profile.model_dump(mode='json'));plan=read_json(run['plan_json'])
            if plan.get('delivery_mode','sandbox')!='approved_mailbox':raise PermissionError('A sandbox mandate cannot be promoted to external delivery; approve a separate explicit mail mandate')
            if payload.expected_binding!=binding or payload.expected_plan_digest!=run['plan_digest']:raise ValueError('Mail profile or exact recipient/disclosure mandate changed before approval')
            if (not now()<payload.expires_at<=min(datetime.fromisoformat(plan['deadline']),datetime.fromisoformat(release['expires_at']))
                    or operating_amount(payload.max_cost_aed)>operating_amount(plan['max_cost_aed'])):
                raise ValueError('Mail permission must fit the original conversation time and total operating ceiling')
            if profile.send_cost_aed is None or profile.read_cost_aed is None:raise ValueError('Review the actual per-operation mail cost policy; unknown costs are not zero')
            raw=payload.model_dump(mode='json')
            old=con.execute('SELECT * FROM mailbox_run_permissions WHERE approved_by=? AND request_key=?',(actor,payload.request_key)).fetchone()
            if old:
                if old['run_id']!=run_id or read_json(old['approval_json'])!=raw:raise ValueError('This mail permission request belongs to different approved inputs')
                return {'id':old['id']}
            if con.execute('SELECT count(*) FROM mailbox_run_permissions WHERE run_id=?',(run_id,)).fetchone()[0]>=100:
                raise ValueError('This conversation has reached its complete retained mail-permission bound')
            ident=new_id('mail_permission')
            con.execute('''INSERT INTO mailbox_run_permissions(id,run_id,release_id,profile_digest,plan_digest,approved_by,request_key,approval_json,max_operations,max_cost_aed,expires_at,created_at)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
                        (ident,run_id,release['id'],binding,run['plan_digest'],actor,payload.request_key,json_text(raw),payload.max_operations,payload.max_cost_aed,payload.expires_at.astimezone(UTC).isoformat(),utc_now()))
            self.repo._audit(con,case_id,actor,'mailbox_run_source_use_approved',{'run_id':run_id,'permission_id':ident,'plan_digest':run['plan_digest'],'profile_digest':binding})
        return {'id':ident}

    def require_run(self, run_id, *, for_approval=False, recovery=False):
        from saqr.workflows.engagement import mandate_actor,material_context
        run=self.db.fetch_one('SELECT * FROM engagement_runs WHERE id=?',(run_id,))
        if not run:raise KeyError('The finite native mail conversation is unavailable')
        self.repo.require_supplier(run['case_id'],run['supplier_id'])
        mandate_actor(self.repo,run)
        if not for_approval:RuntimeControl(self.db).require_accepting()
        plan=read_json(run['plan_json'])
        if plan.get('delivery_mode','sandbox')!='approved_mailbox':raise PermissionError('This conversation authorizes sandbox delivery only')
        states={'queued','waiting','planning','paused','escalated'} if for_approval else {'waiting','paused','escalated'} if recovery else {'queued','waiting','planning'}
        if now()>=datetime.fromisoformat(plan['deadline']):raise PermissionError('The original conversation deadline has elapsed')
        if run['status'] not in states:raise PermissionError('The conversation is '+run['status'].replace('_',' ')+'; automatic mail operations are held')
        if run['material_context']!=material_context(self.repo,run['case_id'],run['supplier_id']):raise PermissionError('Current case terms require Qualification and Comparison recheck')
        settings=active_mailbox(self.db)
        if not settings.enabled or settings.provider!='smtp_imap' or settings.profile is None:raise PermissionError('Live mail remains disabled in the current native configuration')
        release,profile=self.require_release(settings.profile,settings.release_id)
        permission=self.db.fetch_one('SELECT * FROM mailbox_run_permissions WHERE run_id=? AND release_id=? AND revoked_at IS NULL ORDER BY rowid DESC LIMIT 1',(run_id,release['id']))
        if (not permission or now()>=datetime.fromisoformat(permission['expires_at']) or permission['plan_digest']!=run['plan_digest']
                or permission['profile_digest']!=release['profile_digest']):raise PermissionError('Current case-bound permission for this exact recipient, disclosure set and receiving account is required')
        self._actor(permission['approved_by'],('data:approve','case:control'),run['case_id'])
        if profile.send_cost_aed is None or profile.read_cost_aed is None:raise PermissionError('Mail operating cost is unknown')
        return run,plan,permission,profile

    def begin(self, run_id, kind, *, outbox_id=None, inputs=None):
        if kind not in {'send','reconcile','poll'}:raise ValueError('Unknown finite mail operation')
        with self.db.transaction() as con,self.db.bind_reads(con):
            run,plan,permission,profile=self.require_run(run_id,recovery=kind=='reconcile')
            self.repo.require_result_publication(run['case_id'],con)
            snapshot=inputs or {}
            operator=run['actor_id']
            if kind=='reconcile':
                operator=snapshot.get('operator')
                self._actor(operator,('recovery:run','case:operate'),run['case_id'])
                parent=self.db.fetch_one("SELECT * FROM mailbox_operations WHERE id=? AND run_id=? AND kind='send' AND status='uncertain' AND resolution_operation_id IS NULL",(snapshot.get('original_operation_id'),run_id))
                if not parent or parent['outbox_id']!=outbox_id or snapshot.get('approved_inputs',{}).get('expected_version')!=run['version']:
                    raise ValueError('The original uncertain submission or conversation version changed; refresh before recovery')
                original=read_json(parent['request_json'])
                outgoing=self.db.fetch_one("SELECT * FROM outbox WHERE id=? AND case_id=? AND supplier_id=? AND status='uncertain'",(outbox_id,run['case_id'],run['supplier_id']))
                native={'payload':{k:v for k,v in read_json(outgoing['payload_json']).items() if k!='_saqr'},'created_at':outgoing['created_at'],'intent_key':outgoing['intent_key']} if outgoing else None
                if parent['profile_digest']!=permission['profile_digest'] or original!=native or snapshot.get('outbound')!=original:
                    raise PermissionError('The exact original recipient, account or outgoing source changed; no new lookup was admitted')
                from saqr.integrations.mailbox.smtp_imap import outgoing as wire,message_id
                import hashlib
                if (snapshot.get('expected_wire_sha256')!=hashlib.sha256(wire(profile,parent['profile_digest'],original['intent_key'],original)).hexdigest()
                        or snapshot.get('expected_message_id')!=message_id(parent['profile_digest'],original['intent_key'],profile.sender)):
                    raise PermissionError('The original wire identity does not match this native recovery request')
            if kind=='send':
                outgoing=con.execute("SELECT * FROM outbox WHERE id=? AND status='pending'",(outbox_id,)).fetchone()
                if not outgoing or outgoing['case_id']!=run['case_id'] or outgoing['supplier_id']!=run['supplier_id']:
                    raise PermissionError('A new mail submission must own this exact pending native outbox intent')
                payload=read_json(outgoing['payload_json'])
                meta=payload.get('_saqr',{})
                from saqr.workflows.engagement import dispatch_guard
                from saqr.workflows.outbox import _authority
                _authority(self.repo,run['case_id'],run['supplier_id'],meta.get('action_type'),excluding=outgoing['intent_key'])
                engagement=meta.get('engagement',{})
                if engagement.get('run_id')!=run_id:raise PermissionError('The outgoing intent belongs to a different approved conversation')
                _,_,position=dispatch_guard(self.repo,run_id,position_id=engagement.get('position_id'),intent_key=outgoing['intent_key'])
                if (meta.get('context_fingerprint')!=self.repo.context_fingerprint(run['case_id'],run['supplier_id'])
                        or meta.get('requirement_version')!=self.repo.require_case(run['case_id'])['active_requirement_version']
                        or payload.get('to')!=plan['recipient'] or payload.get('subject')!=position['subject'] or payload.get('body')!=position['body']):
                    raise PermissionError('The complete outgoing mail differs from the current approved native intent')
                snapshot={'payload':{k:v for k,v in payload.items() if k!='_saqr'},'created_at':outgoing['created_at'],'intent_key':outgoing['intent_key']}
            operations=[dict(r) for r in con.execute('SELECT * FROM mailbox_operations WHERE run_id=?',(run_id,))]
            if len(operations)>=permission['max_operations']:raise ValueError('The original mail operation limit is reached')
            blocked=[r for r in operations if r['status']=='running' or r['status']=='uncertain' and not r['resolution_operation_id']]
            if kind=='reconcile':
                allowed={r['id'] for r in blocked if r['status']=='uncertain' and (r['id']==parent['id'] or r['kind']=='reconcile' and read_json(r['request_json']).get('original_operation_id')==parent['id'])}
                blocked=[r for r in blocked if r['id'] not in allowed or con.execute('SELECT state FROM runtime_operations WHERE id=?',(r['runtime_id'],)).fetchone()[0] in {'running','uncertain'}]
            if blocked:raise ValueError('A running or uncertain mail operation requires owner-exit and explicit capacity reconciliation; no implicit retry')
            maximum=exact_sum([profile.read_cost_aed,profile.send_cost_aed]) if kind=='send' else operating_amount(profile.read_cost_aed)
            held=exact_sum([*(r['reserved_aed'] for r in operations),maximum])
            if held>operating_amount(permission['max_cost_aed']) or exact_sum([held,run['max_cost_held_aed']])>operating_amount(plan['max_cost_aed']):raise ValueError('The original conversation operating ceiling cannot admit this mail operation')
            ident=new_id('mail_operation')
            runtime=RuntimeControl(self.db)
            operation=runtime.acquire(self.repo,kind='source',key=ident,case_id=run['case_id'],actor=operator,connection=con)
            budget=reserve(con,run['case_id'],ident,'mailbox',maximum)
            owner=con.execute('SELECT owner_id FROM runtime_operations WHERE id=?',(operation,)).fetchone()[0]
            deadline=min(datetime.fromisoformat(plan['deadline']),datetime.fromisoformat(permission['expires_at']),now()+timedelta(seconds=profile.timeout_seconds))
            if kind=='reconcile':
                snapshot={**snapshot,'run_version':run['version']+1}
                con.execute("UPDATE engagement_runs SET status='paused',version=version+1,reason=?,updated_at=? WHERE id=?",('Read-only original-submission check in progress; no send or automatic resume',utc_now(),run_id))
            con.execute('''INSERT INTO mailbox_operations(id,run_id,permission_id,outbox_id,kind,status,owner_id,runtime_id,budget_id,profile_digest,reserved_aed,deadline,request_json,created_at)
                           VALUES (?,?,?,?,?,'running',?,?,?,?,?,?,?,?)''',
                        (ident,run_id,permission['id'],outbox_id,kind,owner,operation,budget,permission['profile_digest'],str(maximum),deadline.isoformat(),json_text(snapshot),utc_now()))
            if kind=='send':
                con.execute("UPDATE outbox SET status='sending',attempt_count=attempt_count+1,updated_at=? WHERE id=? AND status='pending'",(utc_now(),outbox_id))
            self.repo._audit(con,run['case_id'],operator,'mailbox_operation_reserved',{'operation_id':ident,'kind':kind,'profile_digest':permission['profile_digest'],'maximum_aed':str(maximum),'cost_policy':'Reviewed exact per-operation costs; no provider retry'})
        return self.db.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(ident,)),profile

    def guard(self, operation_id, binding):
        operation=self.db.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(operation_id,))
        if not operation or operation['status']!='running' or now()>=datetime.fromisoformat(operation['deadline']):raise PermissionError('The original native mail operation is no longer active')
        run,_,permission,_=self.require_run(operation['run_id'],recovery=operation['kind']=='reconcile')
        if operation['kind']=='reconcile':
            snapshot=read_json(operation['request_json'])
            self._actor(snapshot['operator'],('recovery:run','case:operate'),run['case_id'])
            if run['version']!=snapshot['run_version']:raise PermissionError('The buyer changed the conversation during its read-only lookup')
        if operation['permission_id']!=permission['id'] or operation['profile_digest']!=binding:raise PermissionError('The native mail source/use approval or receiving service changed')
        RuntimeControl(self.db).guard(self.repo,operation['runtime_id'])
        return operation

    def finish(self, operation_id, receipt):
        # A known historical effect is recorded even after a permission change.
        # Returning its content still requires a separate current native read.
        with self.db.transaction() as con,self.db.bind_reads(con):
            operation=self.db.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(operation_id,))
            if not operation or operation['status']!='running':raise ValueError('This mail operation already has a retained outcome')
            terminal=receipt.get('status') in {'sent','received','not_found','failed','cancelled'} or operation['kind']=='reconcile' and receipt.get('lookup_complete') is True
            charged=operation['reserved_aed'] if terminal and receipt.get('status')!='cancelled' else '0' if terminal else None
            state='completed' if terminal and receipt.get('status') not in {'failed','cancelled'} else receipt.get('status') if terminal else 'uncertain'
            settle(con,operation['budget_id'],charged)
            con.execute('UPDATE mailbox_operations SET status=?,charged_aed=?,receipt_json=?,completed_at=? WHERE id=?',(state,charged,json_text(receipt),utc_now(),operation_id))
            con.execute("UPDATE runtime_operations SET state=?,actual_units=?,finished_at=? WHERE id=? AND state='running'",(state,'0' if terminal else None,utc_now(),operation['runtime_id']))
            run=self.db.fetch_one('SELECT case_id FROM engagement_runs WHERE id=?',(operation['run_id'],))
            self.repo._audit(con,run['case_id'],'Supplier Engagement & Negotiation','mailbox_operation_'+state,{'operation_id':operation_id,'receipt_status':receipt.get('status'),'reserved_aed':operation['reserved_aed'],'charged_aed':charged})
        return receipt

    def revoke(self, ident, actor, *, case_id=None):
        table='mailbox_run_permissions' if case_id else 'mailbox_releases'
        self._actor(actor,('data:approve','case:control') if case_id else ('release:activate',),case_id)
        with self.db.transaction() as con,self.db.bind_reads(con):
            self._actor(actor,('data:approve','case:control') if case_id else ('release:activate',),case_id)
            row=self.db.fetch_one(f'SELECT * FROM {table} WHERE id=?',(ident,))
            if not row:raise KeyError('Native mail approval not found')
            if case_id:
                run=self.db.fetch_one('SELECT case_id FROM engagement_runs WHERE id=?',(row['run_id'],))
                if not run or run['case_id']!=case_id:raise KeyError('Native mail approval not found in this case')
            con.execute(f'UPDATE {table} SET revoked_at=coalesce(revoked_at,?) WHERE id=?',(utc_now(),ident))
            self.repo._audit(con,case_id,actor,'mailbox_permission_revoked',{'approval_id':ident})
        return {'id':ident,'status':'revoked'}

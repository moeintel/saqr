"""The existing native outbox owns every optional mail side effect."""
import base64
from datetime import datetime
import hashlib

from saqr.controls.mailbox import MailboxPermissions, active_mailbox, now
from saqr.controls.operations import acting_as,RuntimeControl,AdmissionDenied
from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox, message_id,outgoing
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import new_id


class MailboxOperations:
    def __init__(self, repository, *, adapter_factory=SMTPIMAPMailbox):
        self.repo,self.db=repository,repository.database
        self.permissions=MailboxPermissions(repository)
        self.adapter_factory=adapter_factory

    def adapter(self, operation, profile):
        snapshot=read_json(operation['request_json'])
        def guard(kind,key,binding):
            self.permissions.guard(operation['id'],binding)
            if operation['kind']=='send':
                if kind not in {'send','reconcile'} or key!=snapshot['intent_key']:raise PermissionError('Mail operation does not own this exact outbound intent')
            elif operation['kind']=='reconcile':
                if kind!='reconcile' or key!=snapshot['outbound']['intent_key']:raise PermissionError('Recovery can inspect only its original outgoing intent; it cannot send')
            elif kind!=operation['kind'] or key!=operation['run_id']:
                raise PermissionError('Mail operation is outside its original finite purpose')
        def saved(key,binding):
            guard('send' if operation['kind']=='send' else 'reconcile',key,binding)
            row=self.db.fetch_one('SELECT * FROM outbox WHERE id=?',(operation['outbox_id'],))
            if not row:raise KeyError('The native original outbox intent is unavailable')
            native={'payload':{k:v for k,v in read_json(row['payload_json']).items() if k!='_saqr'},'created_at':row['created_at'],'intent_key':row['intent_key']}
            original=snapshot['outbound'] if operation['kind']=='reconcile' else snapshot
            if native!=original:raise PermissionError('The native original outgoing intent changed after reservation')
            return original
        return self.adapter_factory(profile,authorize=guard,load_outbound=saved,
            native_operation={'database':str(self.db.path.resolve()),'operation_id':operation['id'],'binding':operation['profile_digest'],'purpose':operation['kind']},
            load_poll=lambda key,binding:snapshot if key==operation['run_id'] and binding==operation['profile_digest'] else None,
            remaining_seconds=lambda:max(.001,(datetime.fromisoformat(operation['deadline'])-now()).total_seconds()))

    def deliver(self, outbox_id):
        # Claim and reserve atomically. No remote call runs in this transaction.
        row=self.db.fetch_one('SELECT * FROM outbox WHERE id=?',(outbox_id,))
        if not row or not self.repo.allows_case(row['case_id']):raise PermissionError('This outgoing intent is outside current case access')
        self.repo.require_case(row['case_id'])
        meta=read_json(row['payload_json']).get('_saqr',{}).get('engagement',{})
        if not meta.get('run_id'):raise PermissionError('Live mail requires an explicit finite conversation mandate')
        if row['status']!='pending':return {'intent_key':row['intent_key'],'status':row['status']}
        operation,profile=self.permissions.begin(meta['run_id'],'send',outbox_id=outbox_id)
        adapter=self.adapter(operation,profile)
        snapshot=read_json(operation['request_json'])
        try:
            prior=adapter.reconcile(intent_key=row['intent_key'])
            if prior['status']=='not_found':
                result=adapter.send(intent_key=row['intent_key'],payload=snapshot['payload'])
            elif prior['status']=='sent':result=prior
            else:result={'status':'uncertain','reason':'Prior submission cannot be excluded; original intent was not sent again'}
        except Exception as exc:
            result=getattr(exc,'native_mail_receipt',None) or {'status':'uncertain','reason':'Mail operation ended without a complete known receipt; no implicit retry'}
        self.permissions.finish(operation['id'],result)
        from saqr.workflows.outbox import _record_delivery
        with self.db.transaction() as con:
            current=con.execute("SELECT * FROM outbox WHERE id=? AND status='sending'",(outbox_id,)).fetchone()
            if current:_record_delivery(con,dict(current),result)
        return {'intent_key':row['intent_key'],**result}

    def reconcile(self,run_id,payload,actor):
        """Explicit finite sent-copy lookup; never resend or guess a billed charge."""
        from saqr.model_service.lifecycle import owner_has_exited
        run=self.db.fetch_one('SELECT * FROM engagement_runs WHERE id=?',(run_id,))
        if not run:raise KeyError('The original conversation is unavailable')
        self.repo.require_result_read(run['case_id'])
        self.permissions._actor(actor,('recovery:run','case:operate'),run['case_id'])
        approved=payload.model_dump(mode='json')
        if len(payload.reason.strip())<10:raise ValueError('Record a clear reason for this read-only recovery')
        prior=self.db.fetch_one("SELECT * FROM mailbox_operations WHERE run_id=? AND kind='reconcile' AND json_extract(request_json,'$.approved_inputs.request_key')=?",(run_id,payload.request_key))
        if prior:
            saved=read_json(prior['request_json'])
            if saved.get('approved_inputs')!=approved or saved.get('operator')!=actor:raise ValueError('This recovery request key belongs to different reviewed inputs')
            return self._recovery_result(prior)
        run,plan,permission,profile=self.permissions.require_run(run_id,recovery=True)
        if run['version']!=payload.expected_version:raise ValueError('The conversation changed; refresh before requesting recovery')
        parent=self.db.fetch_one("SELECT * FROM mailbox_operations WHERE id=? AND run_id=? AND kind='send' AND status='uncertain'",(payload.operation_id,run_id))
        if not parent:raise KeyError('The uncertain original submission is not in this conversation')
        if parent['resolution_operation_id']:
            return self._recovery_result(self.db.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(parent['resolution_operation_id'],)))
        if parent['profile_digest']!=permission['profile_digest']:raise PermissionError('The exact original receiving mail account is no longer approved')
        related=self.db.fetch_all("SELECT * FROM mailbox_operations WHERE run_id=? AND status='uncertain' AND (id=? OR kind='reconcile' AND json_extract(request_json,'$.original_operation_id')=?)",(run_id,parent['id'],parent['id']))
        # Capacity and money stay separate. Only the existing native Operator
        # path releases capacity, with proven exit; original charges stay held.
        for item in related:
            if not owner_has_exited(self.db.path,item['owner_id']):raise ValueError('The original mail worker has not exited. Stop that worker before explicit recovery; the submission and money remain uncertain')
            runtime=self.db.fetch_one('SELECT * FROM runtime_operations WHERE id=?',(item['runtime_id'],))
            if runtime and runtime['state']=='uncertain':
                try:RuntimeControl(self.db).reconcile(runtime['id'],reason=payload.reason,actor=actor)
                except AdmissionDenied:
                    settled=self.db.fetch_one('SELECT state FROM runtime_operations WHERE id=?',(runtime['id'],))
                    if not settled or settled['state']!='failed' or not owner_has_exited(self.db.path,item['owner_id']):raise
        original=read_json(parent['request_json'])
        snapshot={'outbound':original,'original_operation_id':parent['id'],'operator':actor,'approved_inputs':approved,
                  'expected_wire_sha256':hashlib.sha256(outgoing(profile,parent['profile_digest'],original['intent_key'],original)).hexdigest(),
                  'expected_message_id':message_id(parent['profile_digest'],original['intent_key'],profile.sender)}
        try:operation,profile=self.permissions.begin(run_id,'reconcile',outbox_id=parent['outbox_id'],inputs=snapshot)
        except Exception:
            # A concurrent identical request may already own the finite lookup.
            prior=self.db.fetch_one("SELECT * FROM mailbox_operations WHERE run_id=? AND kind='reconcile' AND json_extract(request_json,'$.approved_inputs.request_key')=?",(run_id,payload.request_key))
            if prior and read_json(prior['request_json']).get('approved_inputs')==approved and read_json(prior['request_json']).get('operator')==actor:return self._recovery_result(prior)
            raise
        adapter=self.adapter(operation,profile)
        try:receipt=adapter.reconcile(intent_key=original['intent_key'])
        except Exception as exc:receipt=getattr(exc,'native_mail_receipt',None) or {'status':'uncertain','reason':'The complete read-only lookup is unknown; no send was attempted'}
        proof=(receipt.get('status')=='sent' and receipt.get('lookup_complete') is True and type(receipt.get('matching_copies')) is int
               and receipt['matching_copies']==1 and receipt.get('provider_id')==snapshot['expected_message_id']
               and receipt.get('wire_sha256')==snapshot['expected_wire_sha256'])
        if receipt.get('status')=='sent' and not proof:receipt={'status':'uncertain','reason':'The lookup has no exact complete original-message proof; submission remains uncertain'}
        self.permissions.finish(operation['id'],receipt)
        try:self._publish_recovery(run,operation,parent,receipt,proof,actor)
        except (ValueError,KeyError,PermissionError):
            sealed=read_json(operation['request_json'])
            with self.db.transaction() as con:
                changed=con.execute("UPDATE engagement_runs SET reason=?,version=version+1,updated_at=? WHERE id=? AND status='paused' AND version=?",('The lookup receipt is saved, but current permission, inputs or deadline changed. Its result was withheld; buyer review is required.',utc_now(),run_id,sealed['run_version'])).rowcount
                if changed:self.repo._audit(con,run['case_id'],actor,'mailbox_recovery_result_withheld',{'operation_id':operation['id']})
            raise
        return self._recovery_result(self.db.fetch_one('SELECT * FROM mailbox_operations WHERE id=?',(operation['id'],)))

    def _publish_recovery(self,run,operation,parent,receipt,proof,actor):
        run_id=run['id']
        with self.db.transaction() as con,self.db.bind_reads(con):
            current,_,current_permission,_=self.permissions.require_run(run_id,recovery=True)
            self.permissions._actor(actor,('recovery:run','case:operate'),run['case_id'])
            sealed=read_json(operation['request_json'])
            runtime=self.db.fetch_one('SELECT * FROM runtime_operations WHERE id=?',(operation['runtime_id'],))
            controller=RuntimeControl(self.db)
            if (now()>=datetime.fromisoformat(operation['deadline']) or current['version']!=sealed['run_version'] or current_permission['id']!=operation['permission_id']
                    or runtime['config_id']!=controller.config_id(con) or runtime['policy_version']!=controller.control(con)['policy_version']):
                raise PermissionError('Conversation, source permission or runtime policy changed; the lookup receipt is saved but its result was withheld')
            row=self.db.fetch_one("SELECT * FROM outbox WHERE id=? AND status='uncertain'",(parent['outbox_id'],))
            if proof and row:
                from saqr.workflows.outbox import _record_delivery
                _record_delivery(con,row,{**receipt,'sent_at':None,'confirmed_at':utc_now(),'recovery_operation_id':operation['id']})
                con.execute('UPDATE mailbox_operations SET resolution_operation_id=? WHERE id=? AND resolution_operation_id IS NULL',(operation['id'],parent['id']))
            reason='The exact original submission is confirmed; billing remains separate. Buyer review is required before resuming.' if proof else 'The original submission remains uncertain; no exact sent copy was confirmed and no resend is permitted.'
            con.execute("UPDATE engagement_runs SET status='paused',reason=?,version=version+1,updated_at=? WHERE id=?",(reason,utc_now(),run_id))
            self.repo._audit(con,run['case_id'],actor,'mailbox_read_only_recovery_recorded',{'operation_id':operation['id'],'original_operation_id':parent['id'],'submission_confirmed':proof,'original_budget_released':False})

    def _recovery_result(self,operation):
        source=self.db.fetch_one('SELECT case_id,status FROM outbox WHERE id=?',(operation['outbox_id'],))
        self.repo.require_result_read(source['case_id'])
        receipt=read_json(operation['receipt_json'],{})
        return {'operation_id':operation['id'],'status':operation['status'],'lookup_status':receipt.get('status','pending'),
                'submission_status':source['status'],'notice':'Read-only inspection only. No original submission was resent; unknown billing stays held.'}

    def poll(self, flow, run_id):
        run,plan,permission,profile=self.permissions.require_run(run_id)
        capacity=self.db.fetch_one('SELECT count(*) AS records,coalesce(sum(length(original_rfc822)),0) AS bytes FROM mailbox_messages WHERE run_id=?',(run_id,))
        if capacity['records']>=100 or capacity['bytes']>=16777216:raise ValueError('The finite retained-mail capacity is reached; buyer takeover is required')
        native=self.db.fetch_all("SELECT intent_key,payload_json FROM outbox WHERE case_id=? AND supplier_id=? AND status='sent' ORDER BY rowid",(run['case_id'],run['supplier_id']))
        keys=[r['intent_key'] for r in native if read_json(r['payload_json']).get('_saqr',{}).get('engagement',{}).get('run_id')==run_id]
        if not keys:return {'status':'waiting','reason':'No native submitted message exists to bind an incoming reply'}
        if len(keys)>10:raise ValueError('The native outgoing thread exceeds its original ten-message bound')
        binding=json_digest(profile.model_dump(mode='json'))
        refs=[message_id(binding,key,profile.sender) for key in keys]
        operation,profile=self.permissions.begin(run_id,'poll',inputs={'recipient':plan['recipient'],'reply_ids':refs})
        adapter=self.adapter(operation,profile)
        try:receipt=adapter.poll(run_id=run_id,recipient=plan['recipient'],reply_ids=refs)
        except Exception as exc:receipt=getattr(exc,'native_mail_receipt',None) or {'status':'uncertain','reason':'The complete mailbox reply set is unknown; inspect the original operation'}
        self.permissions.finish(operation['id'],receipt)
        if receipt.get('status')!='received':return {'status':receipt.get('status','uncertain')}
        from saqr.integrations.mailbox.smtp_imap import incoming
        if not isinstance(receipt.get('messages'),list) or len(receipt['messages'])>20:
            raise ValueError('The complete received batch exceeds its original twenty-message bound')
        verified=[]
        for source in receipt['messages']:
            raw=base64.b64decode(source['original_base64'],validate=True)
            exact=incoming(raw,maximum=profile.max_message_bytes,expected_sender=plan['recipient'],own_address=profile.sender,reply_ids=refs)
            if exact!=source:raise ValueError('The retained mail projection differs from its complete original MIME source')
            verified.append((source,raw))
        # Retain every original before applying any event. Lost publication never
        # implies an empty mailbox or permission to repeat the provider call.
        with self.db.transaction() as con,self.db.bind_reads(con):
            self.permissions.require_run(run_id)
            for source,raw in verified:
                prior=con.execute('SELECT * FROM mailbox_messages WHERE run_id=? AND message_id=?',(run_id,source['message_id'])).fetchall()
                if any(r['sha256']==source['sha256'] for r in prior):continue
                capacity=con.execute('SELECT count(*),coalesce(sum(length(original_rfc822)),0) FROM mailbox_messages WHERE run_id=?',(run_id,)).fetchone()
                if capacity[0]>=100 or capacity[1]+len(raw)>16777216:raise ValueError('The complete received batch exceeds retained-mail capacity; its original operation receipt remains saved for review')
                status='identity_conflict' if prior else 'review_required' if source['source_review_required'] else 'pending'
                con.execute('''INSERT INTO mailbox_messages(id,operation_id,run_id,message_id,sha256,original_rfc822,parsed_json,status,created_at)
                               VALUES (?,?,?,?,?,?,?,?,?)''',(new_id('mail_source'),operation['id'],run_id,source['message_id'],source['sha256'],raw,json_text({k:v for k,v in source.items() if k!='original_base64'}),status,utc_now()))
        return self.ingest(flow,run_id)

    def ingest(self, flow, run_id):
        run,_,_,_=self.permissions.require_run(run_id)
        sources=self.db.fetch_all("SELECT * FROM mailbox_messages WHERE run_id=? AND status!='recorded' ORDER BY rowid",(run_id,))
        if any(s['status'] in {'identity_conflict','review_required'} for s in sources):
            with self.db.transaction() as con:
                con.execute("UPDATE engagement_runs SET status='escalated',reason=?,version=version+1,updated_at=? WHERE id=? AND status IN ('queued','waiting')",('Complete original email, identity or MIME needs buyer review; no automatic reply',utc_now(),run_id))
            return {'status':'escalated','retained_sources':len(sources)}
        for source in sources:
            parsed=read_json(source['parsed_json'])
            event='mailbox:'+json_digest([run_id,source['message_id'],source['sha256']])
            with acting_as(run['actor_id']):
                flow.process_event(run['case_id'],event_id=event,event_type='supplier_reply',
                    payload={'supplier_id':run['supplier_id'],'subject':parsed['subject'],'body':parsed['text']},
                    _precondition=lambda con:self.permissions.require_run(run_id))
            with self.db.transaction() as con:
                native=con.execute('SELECT id FROM messages WHERE case_id=? AND dedupe_key=?',(run['case_id'],event)).fetchone()
                if not native:raise ValueError('The complete mail source has no durable native inbound event')
                con.execute("UPDATE mailbox_messages SET status='recorded',native_message_id=? WHERE id=?",(native[0],source['id']))
        return {'status':'recorded','sources':len(sources)}

    def recover(self):
        from saqr.model_service.lifecycle import owner_has_exited
        # A dead process never turns an in-flight SMTP attempt back into pending.
        for operation in self.db.fetch_all("SELECT * FROM mailbox_operations WHERE status='running'"):
            run=self.db.fetch_one('SELECT case_id FROM engagement_runs WHERE id=?',(operation['run_id'],))
            if not run or not self.repo.allows_case(run['case_id']):continue
            if not owner_has_exited(self.db.path,operation['owner_id']):continue
            self.permissions.finish(operation['id'],{'status':'uncertain','reason':'Original mail worker exited without a terminal receipt; inspect and reconcile, never resend'})
            if operation['outbox_id']:
                with self.db.transaction() as con:
                    con.execute("UPDATE outbox SET status='uncertain',uncertain=1,last_error=?,updated_at=? WHERE id=? AND status='sending'",('Original mail worker exited without a known SMTP outcome',utc_now(),operation['outbox_id']))
                    con.execute("UPDATE messages SET status='uncertain' WHERE dedupe_key=(SELECT intent_key FROM outbox WHERE id=?) AND direction='outbound'",(operation['outbox_id'],))
        return {'status':'inspected'}

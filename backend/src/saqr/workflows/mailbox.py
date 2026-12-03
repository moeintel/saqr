"""The existing native outbox owns every optional mail side effect."""
import base64
from datetime import datetime
import hashlib

from saqr.controls.mailbox import MailboxPermissions, active_mailbox, now
from saqr.controls.operations import acting_as
from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox, message_id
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
            elif kind!=operation['kind'] or key!=operation['run_id']:
                raise PermissionError('Mail operation is outside its original finite purpose')
        def saved(key,binding):
            guard('send' if operation['kind']=='send' else 'reconcile',key,binding)
            row=self.db.fetch_one('SELECT * FROM outbox WHERE id=?',(operation['outbox_id'],))
            if not row:raise KeyError('The native original outbox intent is unavailable')
            native={'payload':{k:v for k,v in read_json(row['payload_json']).items() if k!='_saqr'},'created_at':row['created_at'],'intent_key':row['intent_key']}
            if native!=snapshot:raise PermissionError('The native original outgoing intent changed after reservation')
            return snapshot
        return self.adapter_factory(profile,authorize=guard,load_outbound=saved,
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
        # Retain every original before applying any event. Lost publication never
        # implies an empty mailbox or permission to repeat the provider call.
        with self.db.transaction() as con,self.db.bind_reads(con):
            self.permissions.require_run(run_id)
            for source in receipt['messages']:
                raw=base64.b64decode(source['original_base64'],validate=True)
                if hashlib.sha256(raw).hexdigest()!=source['sha256']:raise ValueError('The retained email original differs from its received hash')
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

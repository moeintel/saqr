"""Select an existing sandbox or an explicitly approved finite native mail run."""
from datetime import datetime, timedelta

from saqr.controls.mailbox import now
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox
from saqr.storage.database import read_json


class ConfiguredMailbox:
    is_external=True  # Route before SQLite locking; individual mandates choose transport.

    def __init__(self, repository, path, *, adapter_factory=SMTPIMAPMailbox):
        self.repository=repository
        self.sandbox=SandboxMailbox(path)
        self.adapter_factory=adapter_factory

    @property
    def path(self):return self.sandbox.path

    @property
    def uncertain_intent_keys(self):return self.sandbox.uncertain_intent_keys

    @uncertain_intent_keys.setter
    def uncertain_intent_keys(self,value):self.sandbox.uncertain_intent_keys=value

    def _mode(self, repository, row):
        repository.require_case(row['case_id'])
        payload=read_json(row['payload_json'])
        ref=payload.get('_saqr',{}).get('engagement',{})
        run=repository.database.fetch_one('SELECT * FROM engagement_runs WHERE id=? AND case_id=? AND supplier_id=?',
            (ref.get('run_id'),row['case_id'],row['supplier_id'])) if ref else None
        if not run and payload.get('data_label')=='mailbox':raise PermissionError('The explicit native mail mandate is missing; this intent is not converted into sandbox success')
        return read_json(run['plan_json']).get('delivery_mode','sandbox') if run else 'sandbox'

    def deliver(self, repository, outbox_id):
        row=repository.database.fetch_one('SELECT * FROM outbox WHERE id=?',(outbox_id,))
        if not row or not repository.allows_case(row['case_id']):raise PermissionError('Outgoing intent is outside current native case access')
        if self._mode(repository,row)=='sandbox':
            from saqr.workflows.outbox import deliver_pending
            result=deliver_pending(repository,self.sandbox,intent_key=row['intent_key'])
            return result[0] if result else {'intent_key':row['intent_key'],'status':row['status']}
        from saqr.workflows.mailbox import MailboxOperations
        return MailboxOperations(repository,adapter_factory=self.adapter_factory).deliver(outbox_id)

    def reconcile(self, *, intent_key):
        row=self.repository.database.fetch_one('SELECT * FROM outbox WHERE intent_key=?',(intent_key,))
        if not row:raise KeyError('Native outgoing intent not found')
        if self._mode(self.repository,row)=='sandbox':return self.sandbox.reconcile(intent_key=intent_key)
        return {'status':'uncertain','reason':'An uncertain live submission requires explicit native recovery and current source permission; never resent automatically'}

    def send(self, *, intent_key,payload):
        if payload.get('data_label')=='mailbox':raise PermissionError('External submissions must use the native finite outbox operation')
        return self.sandbox.send(intent_key=intent_key,payload=payload)

    def poll_run(self, flow, run_id):
        row=flow.repository.database.fetch_one('SELECT * FROM engagement_runs WHERE id=?',(run_id,))
        if not row:raise KeyError('Native conversation not found')
        if read_json(row['plan_json']).get('delivery_mode','sandbox')=='sandbox':return {'status':'sandbox'}
        from saqr.workflows.mailbox import MailboxOperations
        work=MailboxOperations(flow.repository,adapter_factory=self.adapter_factory)
        retained=flow.repository.database.fetch_one("SELECT 1 FROM mailbox_messages WHERE run_id=? AND status!='recorded'",(run_id,))
        if retained:return work.ingest(flow,run_id)
        last=flow.repository.database.fetch_one("SELECT created_at FROM mailbox_operations WHERE run_id=? AND kind='poll' ORDER BY rowid DESC LIMIT 1",(run_id,))
        if last and now()<datetime.fromisoformat(last['created_at'])+timedelta(seconds=60):return {'status':'waiting','reason':'The finite mailbox polling interval has not elapsed'}
        return work.poll(flow,run_id)

    def recover(self, repository):
        from saqr.workflows.mailbox import MailboxOperations
        return MailboxOperations(repository,adapter_factory=self.adapter_factory).recover()

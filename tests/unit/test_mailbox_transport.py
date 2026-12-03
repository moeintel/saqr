"""Injected SMTP/IMAP clients prove transport behavior, not a live mail service."""
import base64
from copy import deepcopy
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
import hashlib
import ssl
import subprocess
import sys
from time import monotonic
from types import SimpleNamespace

import pytest

from saqr.contracts.mailbox import MailboxProfile
from saqr.integrations.mailbox.smtp_imap import SMTPIMAPMailbox, incoming, message_id, outgoing, folder_name


PROFILE = dict(smtp_host='smtp.example.test',smtp_port=587,smtp_tls='starttls',imap_host='imap.example.test',
               sender='buyer@example.test',username='fixture-account',password_env='SAQR_MAILBOX_TEST_PASSWORD',
               inbox_folder='Approved Inbox',sent_folder='Sent Mail',send_cost_aed='0.01',read_cost_aed='0.001')
PAYLOAD = {'to':'supplier@example.test','subject':'Complete quotation request · résumé','body':'Please confirm the exact conditions.\nNo commitment is made.','data_label':'fixture'}
SAVED = {'payload':PAYLOAD,'created_at':'2026-12-03T00:00:00+00:00'}


def transport(monkeypatch, *, append_ok=True, refuse=False):
    monkeypatch.setenv('SAQR_MAILBOX_TEST_PASSWORD','fixture-only-password')
    state = SimpleNamespace(events=[],sent=[],copies={},inbox={},uids=None,append_ok=append_ok,refuse=refuse,contexts=[],searches=[])
    class Sock:
        def settimeout(self,value): assert 0<value<=20
    class SMTP:
        sock=Sock()
        def ehlo(self):state.events.append('ehlo')
        def starttls(self,*,context):state.events.append('tls');state.contexts.append(context)
        def login(self,user,password):
            assert (user,password)==('fixture-account','fixture-only-password')
            state.events.append('smtp_login')
        def sendmail(self,origin,recipients,wire):
            state.events.append('submit');state.sent.append((origin,recipients,wire))
            return {recipients[0]:(550,b'fixture refusal')} if state.refuse else {}
        def close(self):state.events.append('smtp_close')
    class IMAP:
        sock=Sock()
        folder=None
        def __enter__(self):return self
        def __exit__(self,*args):state.events.append('imap_logout')
        def login(self,user,password):
            assert (user,password)==('fixture-account','fixture-only-password')
            state.events.append('imap_login')
            return 'OK',[]
        def append(self,folder,flags,date,wire):
            assert folder=='"Sent Mail"'
            state.events.append('append')
            if state.append_ok:state.copies[b'1']=wire
            return ('OK' if state.append_ok else 'NO'),[]
        def select(self,folder,*,readonly):
            assert readonly is True
            self.folder=folder
            return 'OK',[]
        def uid(self,command,*args):
            records=state.copies if self.folder=='"Sent Mail"' else state.inbox
            if command=='SEARCH':
                state.searches.append(args)
                if state.uids is not None:return 'OK',[state.uids]
                _,_,header,ident=args
                ids=[uid for uid,raw in records.items() if ident.strip('"') in str(BytesParser(policy=policy.default).parsebytes(raw).get(header,''))]
                return 'OK',[b' '.join(ids)]
            uid,fields=args
            wire=records[uid]
            if fields=='(RFC822.SIZE)':return 'OK',[b'1 (UID '+uid+b' RFC822.SIZE '+str(len(wire)).encode()+b')']
            assert fields=='(BODY.PEEK[])'
            return 'OK',[(b'1 (BODY[] {'+str(len(wire)).encode()+b'}',wire),b')']
    def smtp_factory(host,port,**kwargs):
        assert (host,port)==('smtp.example.test',587)
        return SMTP()
    def imap_factory(host,port,**kwargs):
        assert (host,port)==('imap.example.test',993)
        state.contexts.append(kwargs['ssl_context'])
        return IMAP()
    def permit(operation,key,binding):state.events.append('permit:'+operation)
    adapter=SMTPIMAPMailbox(PROFILE,authorize=permit,load_outbound=lambda key,binding:deepcopy(SAVED),
        load_poll=lambda key,binding:{'recipient':PAYLOAD['to'],'reply_ids':[message_id(binding,'intent-one',PROFILE['sender'])]},
        smtp_factory=smtp_factory,imap_factory=imap_factory,resolver=lambda *a,**k:[(2,1,6,'',('93.184.216.34',443))])
    return adapter,state


def reply(adapter, *, origin=PAYLOAD['to'], reference=None, multipart=False):
    msg=EmailMessage(policy=policy.SMTP)
    msg['From'],msg['To'],msg['Subject']=origin,PROFILE['sender'],'Fixture response'
    msg['Message-ID']='<fixture-reply-1@example.test>'
    msg['In-Reply-To']=reference or message_id(adapter.binding,'intent-one',PROFILE['sender'])
    msg.set_content('The warranty excludes onsite repair.\nPlease clarify the requested scope.',charset='utf-8')
    if multipart:msg.add_alternative('<p>Different complete HTML conditions.</p>',subtype='html')
    return msg.as_bytes()


def test_unbound_configuration_is_not_permission_and_profile_has_no_invented_rates():
    profile=MailboxProfile.model_validate({k:v for k,v in PROFILE.items() if not k.endswith('_cost_aed')})
    assert profile.send_cost_aed is profile.read_cost_aed is None
    adapter=SMTPIMAPMailbox(profile)
    with pytest.raises(PermissionError,match='current native operation permission'):
        adapter.send(intent_key='intent-one',payload=PAYLOAD)
    for fields in ({'smtp_tls':'implicit'},{'smtp_host':'127.0.0.1'},{'sender':'buyer@example.test,other@example.test'},
                   {'sent_folder':'Sent\r\nNOOP'},{'send_cost_aed':0.1}):
        with pytest.raises(ValueError):MailboxProfile.model_validate({**PROFILE,**fields})


def test_exact_native_wire_submission_and_tls_before_authentication(monkeypatch):
    adapter,state=transport(monkeypatch)
    result=adapter.send(intent_key='intent-one',payload=PAYLOAD)
    assert result['status']=='sent' and 'recipient delivery is unproven' in result['receipt']
    assert state.events.index('tls')<state.events.index('smtp_login')<state.events.index('submit')
    sender,recipients,raw=state.sent[0]
    assert sender==PROFILE['sender'] and recipients==[PAYLOAD['to']]
    parsed=BytesParser(policy=policy.default).parsebytes(raw)
    assert parsed['Subject']==PAYLOAD['subject'] and str(parsed['Message-ID'])==result['provider_id']
    assert parsed.get('Cc') is parsed.get('Bcc') is None
    assert parsed.get_content().replace('\r\n','\n')==PAYLOAD['body']+'\n'
    assert raw==outgoing(adapter.profile,adapter.binding,'intent-one',SAVED)==state.copies[b'1']
    assert all(c.check_hostname and c.verify_mode==ssl.CERT_REQUIRED and c.minimum_version>=ssl.TLSVersion.TLSv1_2 for c in state.contexts)
    with pytest.raises(PermissionError,match='differs'):
        adapter.send(intent_key='intent-one',payload={**PAYLOAD,'to':'unapproved@example.test'})
    assert len(state.sent)==1


def test_known_recipient_refusal_and_uncertain_sent_copy_are_distinct(monkeypatch):
    adapter,state=transport(monkeypatch,refuse=True)
    assert adapter.send(intent_key='intent-one',payload=PAYLOAD)['status']=='failed'
    assert 'append' not in state.events
    adapter,state=transport(monkeypatch,append_ok=False)
    assert adapter.send(intent_key='intent-one',payload=PAYLOAD)['status']=='uncertain'
    assert len(state.sent)==1 and not state.copies
    assert adapter.reconcile(intent_key='intent-one')['status']=='not_found'
    assert len(state.sent)==1  # An absent sent copy is never a resend instruction.


def test_reconciliation_requires_one_exact_complete_native_copy(monkeypatch):
    adapter,state=transport(monkeypatch)
    adapter.send(intent_key='intent-one',payload=PAYLOAD)
    assert adapter.reconcile(intent_key='intent-one')['status']=='sent'
    state.copies[b'2']=state.copies[b'1']
    assert adapter.reconcile(intent_key='intent-one')['status']=='uncertain'
    del state.copies[b'2']
    state.copies[b'1']+=b'altered'
    assert adapter.reconcile(intent_key='intent-one')['status']=='uncertain'
    assert len(state.sent)==1


def test_finite_thread_poll_preserves_raw_original_and_unknown_source_date(monkeypatch):
    adapter,state=transport(monkeypatch)
    raw=reply(adapter)
    state.inbox[b'10']=raw
    ident=message_id(adapter.binding,'intent-one',PROFILE['sender'])
    result=adapter.poll(run_id='native-run',recipient=PAYLOAD['to'],reply_ids=[ident])
    assert result['status']=='received'
    source,=result['messages']
    assert source['date_header'] is None
    assert source['text']=='The warranty excludes onsite repair.\r\nPlease clarify the requested scope.\r\n'
    assert base64.b64decode(source['original_base64'])==raw and source['sha256']==hashlib.sha256(raw).hexdigest()
    assert not source['source_review_required'] and not state.sent
    assert all(args[2] in {'In-Reply-To','References'} for args in state.searches)


def test_changed_poll_recipient_or_reference_is_rejected_before_provider_read(monkeypatch):
    adapter,state=transport(monkeypatch)
    ident=message_id(adapter.binding,'intent-one',PROFILE['sender'])
    for recipient,refs in [('unapproved@example.test',[ident]),(PAYLOAD['to'],[message_id(adapter.binding,'another-intent',PROFILE['sender'])])]:
        with pytest.raises(PermissionError,match='exact native sender and thread scope'):
            adapter.poll(run_id='native-run',recipient=recipient,reply_ids=refs)
    assert not state.searches and not state.contexts


def test_unsupported_mime_retains_complete_source_for_buyer_review(monkeypatch):
    adapter,state=transport(monkeypatch)
    raw=reply(adapter,multipart=True)
    ident=message_id(adapter.binding,'intent-one',PROFILE['sender'])
    source=incoming(raw,maximum=262144,expected_sender=PAYLOAD['to'],own_address=PROFILE['sender'],reply_ids=[ident])
    assert source['source_review_required'] and source['text'] is None
    assert b'Different complete HTML conditions' in base64.b64decode(source['original_base64'])
    with pytest.raises(PermissionError,match='approved sender'):
        incoming(reply(adapter,origin='other@example.test'),maximum=262144,expected_sender=PAYLOAD['to'],own_address=PROFILE['sender'],reply_ids=[ident])
    with pytest.raises(PermissionError,match='native outgoing'):
        incoming(reply(adapter,reference='<unrelated@example.test>'),maximum=262144,expected_sender=PAYLOAD['to'],own_address=PROFILE['sender'],reply_ids=[ident])
    duplicate=raw.replace(b'Message-ID:',b'Message-ID: <another@example.test>\r\nMessage-ID:',1)
    with pytest.raises(ValueError,match='duplicate'):
        incoming(duplicate,maximum=262144,expected_sender=PAYLOAD['to'],own_address=PROFILE['sender'],reply_ids=[ident])


def test_oversized_or_excessive_complete_source_is_not_silently_truncated(monkeypatch):
    adapter,state=transport(monkeypatch)
    ident=message_id(adapter.binding,'intent-one',PROFILE['sender'])
    state.uids=b' '.join(str(i).encode() for i in range(1,22))
    with pytest.raises(ValueError,match='twenty messages'):
        adapter.poll(run_id='native-run',recipient=PAYLOAD['to'],reply_ids=[ident])
    state.uids=None
    state.inbox[b'1']=reply(adapter)+b'x'*262144
    with pytest.raises(ValueError,match='byte bound'):
        adapter.poll(run_id='native-run',recipient=PAYLOAD['to'],reply_ids=[ident])


def test_private_dns_and_revoked_permission_stop_submission(monkeypatch):
    adapter,state=transport(monkeypatch)
    adapter.resolver=lambda *a,**k:[(2,1,6,'',('127.0.0.1',443))]
    with pytest.raises(PermissionError,match='public addresses'):
        adapter.send(intent_key='intent-one',payload=PAYLOAD)
    assert not state.sent
    adapter,state=transport(monkeypatch)
    def revoke(operation,key,binding):
        if 'smtp_login' in state.events:raise PermissionError('Fixture authority revoked')
    adapter.authorize=revoke
    assert adapter.send(intent_key='intent-one',payload=PAYLOAD)['status']=='uncertain'
    assert not state.sent
    assert folder_name('Sent "Mail" \\ Folder') == r'"Sent \"Mail\" \\ Folder"'


def test_real_child_is_killed_at_original_mail_deadline_without_network(monkeypatch):
    import saqr.integrations.mailbox.smtp_imap as module
    original=subprocess.Popen
    children=[]
    def sleeping_child(*args,**kwargs):
        child=original([sys.executable,'-c','import time; time.sleep(5)'],**kwargs)
        children.append(child)
        return child
    monkeypatch.setattr(module.subprocess,'Popen',sleeping_child)
    adapter=SMTPIMAPMailbox({**PROFILE,'timeout_seconds':1},authorize=lambda *args:None,
        load_outbound=lambda *args:deepcopy(SAVED),native_operation={})
    started=monotonic()
    result=adapter.send(intent_key='intent-one',payload=PAYLOAD)
    elapsed=monotonic()-started
    assert result['status']=='uncertain' and 'original total deadline' in result['reason']
    assert .5<elapsed<3 and len(children)==1 and children[0].poll() is not None


def test_late_permission_change_keeps_known_receipt_for_native_accounting(monkeypatch):
    import saqr.integrations.mailbox.smtp_imap as module
    changed=False
    receipt={'status':'sent','provider_id':'fixture-accepted'}
    class Process:
        returncode=0
        def communicate(self,*args,**kwargs):
            nonlocal changed
            changed=True
            return b'{"status":"sent","provider_id":"fixture-accepted"}',b''
    def permit(*args):
        if changed:raise PermissionError('Fixture current case permission was withdrawn')
    monkeypatch.setattr(module.subprocess,'Popen',lambda *args,**kwargs:Process())
    adapter=SMTPIMAPMailbox(PROFILE,authorize=permit,load_outbound=lambda *args:deepcopy(SAVED),native_operation={})
    with pytest.raises(PermissionError) as caught:adapter.send(intent_key='intent-one',payload=PAYLOAD)
    assert caught.value.native_mail_receipt==receipt

"""Optional TLS mail transport. Native workflow owns authority and delivery intent.

SMTP acceptance is not recipient delivery. No SMTP operation is retried here.
Only an exact retained sent-folder copy can reconcile an uncertain submission.
Real DNS and transport run in a killable child; injected fixture clients do not
prove real network behavior. The caller must supply native current permission
and immutable outbound-intent loaders. An unbound adapter cannot execute.
"""
import base64
from datetime import datetime
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from email.utils import format_datetime, getaddresses
import hashlib
import imaplib
import ipaddress
import json
import os
import re
import smtplib
import socket
import ssl
import subprocess
import sys
from time import monotonic

from saqr.contracts.mailbox import MailboxProfile, mail_address
from saqr.storage.database import json_digest


def message_id(binding, intent_key, sender):
    return '<saqr-' + hashlib.sha256((binding + '\0' + intent_key).encode()).hexdigest() + '@' + sender.rsplit('@',1)[1] + '>'


def folder_name(value):
    return '"' + value.replace('\\','\\\\').replace('"','\\"') + '"'


def outgoing(profile, binding, intent_key, saved):
    """The Date and full wire bytes are deterministic for the original intent."""
    payload = saved['payload']
    to = mail_address(payload['to'])
    subject, body = payload['subject'], payload['body']
    if (not isinstance(subject,str) or not 1<=len(subject)<=200 or any(ord(c)<32 or ord(c)==127 for c in subject)
            or not isinstance(body,str) or not body or any(ord(c)<32 and c not in '\n\t' for c in body)):
        raise ValueError('The saved mail subject or complete body is malformed')
    created = datetime.fromisoformat(saved['created_at'])
    if created.utcoffset() is None: raise ValueError('The original intent needs a timezone-aware creation date')
    mail = EmailMessage(policy=policy.SMTP)
    mail['From'], mail['To'], mail['Subject'] = profile.sender, to, subject
    mail['Date'] = format_datetime(created)
    mail['Message-ID'] = message_id(binding,intent_key,profile.sender)
    mail['Auto-Submitted'] = 'auto-generated'
    mail['X-Auto-Response-Suppress'] = 'All'
    mail.set_content(body,charset='utf-8',cte='quoted-printable')
    raw = mail.as_bytes()
    if len(raw)>profile.max_message_bytes: raise ValueError('The complete outgoing mail exceeds its reviewed byte bound')
    return raw


def incoming(raw, *, maximum, expected_sender, own_address, reply_ids):
    """Retain the complete RFC message; unsupported MIME never becomes plain facts."""
    if not isinstance(raw,bytes) or not raw or len(raw)>maximum:
        raise ValueError('The complete received message exceeds its byte bound or is empty')
    mail = BytesParser(policy=policy.default).parsebytes(raw)
    for key in ('From','To','Subject','Message-ID','In-Reply-To','References','Date'):
        if len(mail.get_all(key,[]))>1: raise ValueError('The received message has duplicate identity or thread headers')
    sender = getaddresses(mail.get_all('From',[]))
    recipients = getaddresses(mail.get_all('To',[]))
    if len(sender)!=1 or sender[0][1]!=expected_sender or own_address not in {a for _,a in recipients}:
        raise PermissionError('The received message is outside the approved sender and mailbox')
    ident = str(mail.get('Message-ID','')).strip()
    if not re.fullmatch(r'<[^\s<>\x00-\x1f]{3,250}>',ident):
        raise ValueError('The received message needs one exact bounded Message-ID')
    refs = set(re.findall(r'<[^\s<>]+>',str(mail.get('In-Reply-To',''))+' '+str(mail.get('References',''))))
    if not refs.intersection(reply_ids): raise PermissionError('The reply does not cite a native outgoing message in this conversation')
    reason = None
    text = None
    if mail.defects: reason = 'Malformed email requires complete original-source review'
    elif mail.is_multipart() or mail.get_content_disposition()=='attachment' or mail.get_content_type()!='text/plain':
        reason = 'Multipart, HTML or attached content requires complete original-source review'
    else:
        try:
            data = mail.get_payload(decode=True)
            text = data.decode(mail.get_content_charset() or 'ascii',errors='strict')
            if mail.defects or any(getattr(h,'defects',()) for h in mail.values()): reason = 'Malformed email requires complete original-source review'
            elif any(ord(c)<32 and c not in '\r\n\t' for c in text): reason = 'Control characters require original-source review'
        except (UnicodeError,LookupError,TypeError): reason = 'The declared message encoding could not be decoded exactly'
    return {'message_id':ident,'from':sender[0][1],'to':[a for _,a in recipients],
            'subject':str(mail.get('Subject','')),'date_header':str(mail.get('Date','')) or None,
            'references':sorted(refs.intersection(reply_ids)), 'text':text,
            'source_review_required':bool(reason), 'review_reason':reason,
            'sha256':hashlib.sha256(raw).hexdigest(),'original_base64':base64.b64encode(raw).decode()}


class SMTPIMAPMailbox:
    is_external = True

    def __init__(self, profile, *, authorize=None, load_outbound=None, load_poll=None, remaining_seconds=None, smtp_factory=None, imap_factory=None, resolver=socket.getaddrinfo):
        self.profile = profile if isinstance(profile,MailboxProfile) else MailboxProfile.model_validate(profile)
        self.binding = json_digest(self.profile.model_dump(mode='json'))
        self.authorize, self.load_outbound = authorize, load_outbound
        self.load_poll=load_poll
        self.remaining_seconds = remaining_seconds or (lambda:self.profile.timeout_seconds)
        self.smtp_factory, self.imap_factory, self.resolver = smtp_factory, imap_factory, resolver

    def _guard(self, operation, key):
        if not callable(self.authorize): raise PermissionError('Mail transport has no current native operation permission')
        self.authorize(operation,key,self.binding)

    def _saved(self, key):
        if not callable(self.load_outbound): raise PermissionError('The native saved outbound intent is unavailable')
        return self.load_outbound(key,self.binding)

    def send(self, *, intent_key, payload):
        self._guard('send',intent_key)
        saved = self._saved(intent_key)
        if saved['payload'] != payload: raise PermissionError('The complete outgoing mail differs from the native approved intent')
        raw = outgoing(self.profile,self.binding,intent_key,saved)
        return self._execute('send',intent_key,{'wire':base64.b64encode(raw).decode(),'recipient':payload['to']})

    def reconcile(self, *, intent_key):
        self._guard('reconcile',intent_key)
        saved = self._saved(intent_key)
        raw = outgoing(self.profile,self.binding,intent_key,saved)
        return self._execute('reconcile',intent_key,{'wire':base64.b64encode(raw).decode(),
                             'message_id':message_id(self.binding,intent_key,self.profile.sender)})

    def poll(self, *, run_id, recipient, reply_ids):
        self._guard('poll',run_id)
        mail_address(recipient)
        if not isinstance(reply_ids,list) or not 1<=len(reply_ids)<=10 or len(set(reply_ids))!=len(reply_ids) or any(not re.fullmatch(r'<saqr-[a-f0-9]{64}@[A-Za-z0-9.-]+>',v) for v in reply_ids):
            raise ValueError('Poll only the finite exact native outgoing Message-IDs')
        if not callable(self.load_poll) or self.load_poll(run_id,self.binding)!={'recipient':recipient,'reply_ids':reply_ids}:
            raise PermissionError('The mailbox query differs from its exact native sender and thread scope')
        return self._execute('poll',run_id,{'recipient':recipient,'reply_ids':reply_ids})

    def _execute(self, operation, key, payload):
        self._guard(operation,key)
        if self.smtp_factory is not None or self.imap_factory is not None or self.resolver is not socket.getaddrinfo:
            return self._network(operation,payload,guard=lambda:self._guard(operation,key))
        process = subprocess.Popen([sys.executable,'-m','saqr.integrations.mailbox.smtp_imap'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            raw = json.dumps({'operation':operation,'profile':self.profile.model_dump(mode='json'),'payload':payload}).encode()
            output,_ = process.communicate(raw,timeout=min(self.profile.timeout_seconds,max(.001,self.remaining_seconds())))
        except subprocess.TimeoutExpired:
            process.kill();process.communicate()
            return {'status':'uncertain','reason':'Mail operation exceeded its original total deadline; do not retry an uncertain submission'}
        if process.returncode or len(output)>8*1048576:
            return {'status':'uncertain','reason':'Mail transport returned no bounded terminal receipt'}
        try: result=json.loads(output)
        except (ValueError,TypeError): return {'status':'uncertain','reason':'Mail transport returned no valid terminal receipt'}
        try:self._guard(operation,key)
        except Exception as exc:
            # Preserve a known historical effect for native accounting. The caller
            # must withhold case content after a late permission change.
            exc.native_mail_receipt=result
            raise
        return result

    def _network(self, operation, payload, *, guard=lambda:None):
        profile = self.profile
        deadline = monotonic()+min(profile.timeout_seconds,max(.001,self.remaining_seconds()))
        context = ssl.create_default_context()
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        password = os.environ.get(profile.password_env)
        if not password: raise PermissionError('The reviewed mail credential is not configured')
        def remaining():
            guard()
            seconds=deadline-monotonic()
            if seconds<=0: raise TimeoutError('The original mail operation deadline elapsed')
            return max(.001,seconds)
        def address(host,port):
            remaining()
            values={row[4][0] for row in self.resolver(host,port,type=socket.SOCK_STREAM)}
            if not values or any(not ipaddress.ip_address(a).is_global for a in values):
                raise PermissionError('The reviewed mail server does not resolve exclusively to public addresses')
            return sorted(values)[0]
        def arm(client):
            value=remaining()
            if getattr(client,'sock',None) is not None: client.sock.settimeout(value)
        def connect_imap():
            pinned=address(profile.imap_host,profile.imap_port)
            if self.imap_factory is not None:
                client=self.imap_factory(profile.imap_host,profile.imap_port,ssl_context=context,timeout=remaining())
            else:
                class PinnedIMAP(imaplib.IMAP4_SSL):
                    def _create_socket(inner,timeout):
                        sock=socket.create_connection((pinned,profile.imap_port),timeout)
                        return context.wrap_socket(sock,server_hostname=profile.imap_host)
                client=PinnedIMAP(profile.imap_host,profile.imap_port,ssl_context=context,timeout=remaining())
            arm(client);client.login(profile.username,password)
            return client
        if operation=='send':
            pinned=address(profile.smtp_host,profile.smtp_port)
            wire=base64.b64decode(payload['wire'],validate=True)
            if self.smtp_factory is not None:
                client=self.smtp_factory(profile.smtp_host,profile.smtp_port,timeout=remaining(),context=context if profile.smtp_tls=='implicit' else None)
            else:
                parent=smtplib.SMTP_SSL if profile.smtp_tls=='implicit' else smtplib.SMTP
                class PinnedSMTP(parent):
                    def _get_socket(inner,host,port,timeout):
                        sock=socket.create_connection((pinned,port),timeout)
                        return context.wrap_socket(sock,server_hostname=host) if profile.smtp_tls=='implicit' else sock
                client=PinnedSMTP(profile.smtp_host,profile.smtp_port,timeout=remaining(),local_hostname='saqr.local')
            submitted=False
            try:
                arm(client);client.ehlo()
                if profile.smtp_tls=='starttls':
                    arm(client);client.starttls(context=context)
                    arm(client);client.ehlo()
                arm(client);client.login(profile.username,password)
                arm(client)
                refused=client.sendmail(profile.sender,[payload['recipient']],wire)
                if refused: return {'status':'failed','reason':'SMTP refused the sole approved recipient; no automatic retry'}
                submitted=True
            except (smtplib.SMTPRecipientsRefused,smtplib.SMTPSenderRefused):
                return {'status':'failed','reason':'SMTP refused this approved envelope; no automatic retry'}
            except Exception:
                return {'status':'uncertain','reason':'SMTP acceptance is unknown; reconcile the original intent before any new action'}
            finally:
                try: client.close()
                except Exception: pass
            if submitted:
                try:
                    with connect_imap() as imap:
                        arm(imap);status,_=imap.append(folder_name(profile.sent_folder),'(\\Seen)',None,wire)
                        if status!='OK': raise ValueError('Sent copy not confirmed')
                    ident=str(BytesParser(policy=policy.default).parsebytes(wire)['Message-ID'])
                    return {'status':'sent','provider_id':ident,'receipt':'SMTP accepted; exact sent-folder copy retained; recipient delivery is unproven'}
                except Exception:
                    return {'status':'uncertain','reason':'SMTP accepted but the exact sent-folder copy is unconfirmed; never resend this intent'}
        with connect_imap() as imap:
            folder=profile.sent_folder if operation=='reconcile' else profile.inbox_folder
            arm(imap);status,_=imap.select(folder_name(folder),readonly=True)
            if status!='OK': raise ValueError('The reviewed mail folder is unavailable')
            uids=set()
            refs=[payload['message_id']] if operation=='reconcile' else payload['reply_ids']
            for ident in refs:
                for header in (['Message-ID'] if operation=='reconcile' else ['In-Reply-To','References']):
                    arm(imap);status,data=imap.uid('SEARCH',None,'HEADER',header,'"'+ident+'"')
                    if status!='OK' or len(data)!=1 or not isinstance(data[0],bytes) or len(data[0])>4096:
                        raise ValueError('Mail search returned no complete bounded UID set')
                    batch=data[0].split()
                    if any(not uid.isdigit() or len(uid)>20 for uid in batch):raise ValueError('Mail search returned malformed UIDs')
                    uids.update(batch)
            if len(uids)>20: raise ValueError('The complete matching mailbox set exceeds twenty messages; explicit review is required')
            originals=[]
            total_bytes=0
            for uid in sorted(uids,key=int):
                arm(imap);status,sizes=imap.uid('FETCH',uid,'(RFC822.SIZE)')
                size=b' '.join(x for x in sizes if isinstance(x,bytes)) if status=='OK' else b''
                match=re.search(rb'RFC822.SIZE ([0-9]+)',size)
                if not match or int(match[1])>profile.max_message_bytes: raise ValueError('A complete matched email is missing or exceeds its byte bound')
                total_bytes+=int(match[1])
                if total_bytes>2097152:raise ValueError('The complete matching mailbox set exceeds its two-MiB original-source bound')
                arm(imap);status,data=imap.uid('FETCH',uid,'(BODY.PEEK[])')
                chunks=[x[1] for x in data if isinstance(x,tuple) and len(x)==2 and isinstance(x[1],bytes)] if status=='OK' else []
                if len(chunks)!=1 or len(chunks[0])!=int(match[1]):raise ValueError('The complete matched message did not match its original size')
                originals.append(chunks[0])
            if operation=='reconcile':
                expected=base64.b64decode(payload['wire'],validate=True)
                if not originals:return {'status':'not_found','provider_id':None}
                if len(originals)!=1 or originals[0]!=expected:return {'status':'uncertain','reason':'Sent-folder copies are ambiguous or differ from the original native wire bytes'}
                return {'status':'sent','provider_id':payload['message_id'],'receipt':'Exact native sent-folder copy reconciled; recipient delivery is unproven'}
            messages=[incoming(raw,maximum=profile.max_message_bytes,expected_sender=payload['recipient'],own_address=profile.sender,reply_ids=payload['reply_ids']) for raw in originals]
            if len({m['message_id'] for m in messages})!=len(messages): raise ValueError('Duplicate received Message-IDs require original-source review')
            return {'status':'received','messages':messages}


if __name__=='__main__':
    # Private IPC only. Credentials stay in the inherited environment; no debug
    # transport logs or provider exception strings are printed.
    try:
        raw=sys.stdin.buffer.read(1048577)
        if len(raw)>1048576:raise ValueError('Mail IPC exceeds its complete bound')
        request=json.loads(raw)
        if request['operation'] not in {'send','reconcile','poll'}:raise ValueError('Unknown mail operation')
        result=SMTPIMAPMailbox(request['profile'])._network(request['operation'],request['payload'])
    except Exception as exc:
        result={'status':'uncertain','reason':'Mail transport did not complete ('+type(exc).__name__+'); no implicit retry'}
    sys.stdout.write(json.dumps(result,ensure_ascii=False))

"""Bounded MIME projection. Originals remain authoritative and are never rendered.

Only simple structural HTML is projected automatically. Alternative bodies must
have the same complete text; attachments and uncertain markup require review.
No URL, image, stylesheet, script or attachment is opened during mail polling.
"""
import hashlib
from html.parser import HTMLParser

VERSION = 'mail-source-v1'
MAX_PARTS = 40
MAX_DEPTH = 10


class SimpleHTML(HTMLParser):
    structural = set('html body div p span b strong i em u small big blockquote ul ol li pre table thead tbody tfoot tr td th h1 h2 h3 h4 h5 h6'.split())
    blocks = structural - set('html body span b strong i em u small big'.split())
    void = {'br', 'hr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.output, self.stack = [], []

    def handle_starttag(self, tag, attrs):
        # Attributes can conceal text, change reading order or reference terms.
        # Do not silently flatten them into a supposedly complete visible quote.
        if attrs or tag not in self.structural | self.void:
            raise ValueError('HTML formatting or linked material needs original-source review')
        if len(self.stack)>=100:raise ValueError('HTML nesting exceeds the complete projection bound')
        if tag in self.blocks | self.void:self.output.append('\n')
        if tag not in self.void:self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop()!=tag:
            raise ValueError('HTML nesting needs original-source review')
        if tag in self.blocks:self.output.append('\n')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.void:self.handle_endtag(tag)

    def handle_data(self, data):self.output.append(data)
    def handle_comment(self, data):
        if data.strip():raise ValueError('HTML comments need original-source review')
    def handle_decl(self, decl):
        if decl.casefold()!='doctype html':raise ValueError('HTML declaration needs original-source review')
    def unknown_decl(self, data):raise ValueError('HTML declaration needs original-source review')
    def handle_pi(self, data):raise ValueError('HTML processing instruction needs original-source review')


def html_text(value):
    parser=SimpleHTML()
    parser.feed(value);parser.close()
    if parser.stack:raise ValueError('Incomplete HTML needs original-source review')
    return ''.join(parser.output).strip('\n')


def leaves(mail):
    """Return every leaf with a stable MIME path, or reject the whole inventory."""
    result=[]
    def visit(part, path, depth):
        if depth>MAX_DEPTH:raise ValueError('Email nesting exceeds the complete MIME inventory bound')
        if any(len(part.get_all(key,[]))>1 for key in ('Content-Type','Content-Transfer-Encoding','Content-Disposition')):
            raise ValueError('Duplicate MIME headers need complete original-source review')
        if part.get_content_maintype()=='message':
            raise ValueError('An embedded message needs complete original-source review')
        if part.is_multipart():
            if part.get_content_type() not in {'multipart/mixed','multipart/alternative','multipart/related'}:
                raise ValueError('This multipart type needs complete original-source review')
            children=part.get_payload()
            if not isinstance(children,list) or not children:raise ValueError('Malformed multipart email')
            if part.preamble and part.preamble.strip() or part.epilogue and part.epilogue.strip():
                raise ValueError('Text outside MIME parts needs complete original-source review')
            for index,child in enumerate(children,1):visit(child, path+'.'+str(index) if path else str(index), depth+1)
        else:
            result.append((path or '1',part))
            if len(result)>MAX_PARTS:raise ValueError('Email exceeds the complete forty-part MIME inventory bound')
    visit(mail,'',0)
    return result


def project(mail):
    parts=[]; bodies=[]; reasons=[]
    try:items=leaves(mail)
    except ValueError as exc:return {'version':VERSION,'parts':[],'complete_inventory':False,'text':None,'reason':str(exc)}
    for path,part in items:
        if str(part.get('Content-Transfer-Encoding','7bit')).casefold() not in {'7bit','8bit','binary','base64','quoted-printable'}:
            reasons.append('Unsupported MIME transfer encoding needs original-source review')
        data=part.get_payload(decode=True)
        if not isinstance(data,bytes):
            reasons.append('A MIME part could not be decoded exactly');continue
        attachment=part.get_content_disposition()=='attachment' or part.get_filename() is not None
        metadata={'path':path,'media_type':part.get_content_type(),'filename':part.get_filename(),
                  'attachment':attachment,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}
        parts.append(metadata)
        if part.defects or any(getattr(h,'defects',()) for h in part.values()):reasons.append('Malformed MIME needs complete original-source review')
        if attachment:
            reasons.append('Attachments must be added to the case and reviewed with the complete original email before continuing');continue
        if part.get_content_type() not in {'text/plain','text/html'}:
            reasons.append('Non-text inline material needs complete original-source review');continue
        try:
            text=data.decode(part.get_content_charset() or 'ascii',errors='strict')
            if any(ord(c)<32 and c not in '\r\n\t' for c in text):raise ValueError('Control characters need original-source review')
            if part.get_content_type()=='text/html':text=html_text(text)
            bodies.append((path,text))
        except (UnicodeError,LookupError,ValueError) as exc:
            reasons.append(str(exc) if isinstance(exc,ValueError) and not isinstance(exc,UnicodeError) else 'The declared MIME text encoding could not be decoded exactly')
    if any(p.defects or any(getattr(h,'defects',()) for h in p.values()) for p in mail.walk()):
        reasons.append('Malformed MIME needs complete original-source review')
    text=None
    if not reasons:
        if not bodies or not any(value.strip() for _,value in bodies):reasons.append('The complete email has no readable body')
        elif len(bodies)==1:text=bodies[0][1]
        elif mail.get_content_type()=='multipart/alternative':
            if any(value.split()!=bodies[0][1].split() for _,value in bodies[1:]):
                reasons.append('Alternative email bodies disagree; review every original version')
            else:text=next((value for path,value in bodies if next(p for key,p in items if key==path).get_content_type()=='text/plain'),bodies[0][1])
        else:
            # Do not guess whether sibling bodies supplement or replace each other.
            reasons.append('Multiple non-alternative bodies need complete original-source review')
    return {'version':VERSION,'parts':parts,'complete_inventory':len(parts)==len(items),
            'text':text if not reasons else None,'reason':'; '.join(dict.fromkeys(reasons)) or None}


def attachment_bytes(mail, path):
    matches=[part for key,part in leaves(mail) if key==path]
    if len(matches)!=1:raise KeyError('MIME attachment is not in this complete original email')
    part=matches[0]
    if part.get_content_disposition()!='attachment' and part.get_filename() is None:
        raise ValueError('Only a retained attachment can be imported as a case document')
    data=part.get_payload(decode=True)
    if not isinstance(data,bytes) or part.defects:raise ValueError('The complete attachment could not be decoded exactly')
    return data

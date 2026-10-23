"""Bounded WARC/WET decoding. Archived content remains a dated discovery lead."""
from datetime import UTC, datetime
from io import BytesIO
import gzip
import hashlib
from urllib.parse import urlsplit, unquote, urljoin
import trafilatura
from warcio.archiveiterator import ArchiveIterator
from warcio.exceptions import ArchiveLoadFailed
from saqr.integrations.search.public_web import public_url


def archive_url(value):
    value=public_url(value)
    parts=urlsplit(value)
    if parts.scheme!='https' or parts.hostname!='data.commoncrawl.org' or not parts.path.startswith('/crawl-data/') or '..' in unquote(parts.path).split('/') or parts.query:
        raise ValueError('Archive requests require a reviewed Common Crawl data path')
    return value


def records(raw, *, terms, max_expanded=20971520, max_records=100, expected=None, include_links=False, diagnostics=None):
    """Bound framing before library decoding; count rejected records as inspected."""
    def note(reason, **values):
        if diagnostics is not None:diagnostics.append({'reason':reason,**values})
    stream=gzip.GzipFile(fileobj=BytesIO(raw)) if raw.startswith(b'\x1f\x8b') else BytesIO(raw)
    consumed=count=decoded_total=0
    while True:
        line=stream.readline(8193);consumed+=len(line)
        if consumed>max_expanded:raise ValueError('Archive exceeds expanded byte allowance')
        if not line:break
        if not line.strip():continue
        count+=1
        if count>max_records:raise ValueError('Archive record allowance exhausted; remaining input uninspected')
        if not line.startswith(b'WARC/'):raise ValueError('Malformed archive record')
        framing=bytearray(line);headers={}
        while True:
            line=stream.readline(8193);consumed+=len(line);framing.extend(line)
            if len(line)>8192 or len(framing)>65536 or consumed>max_expanded:raise ValueError('Archive header exceeds allowance')
            if not line:raise ValueError('Truncated archive header')
            if not line.strip():break
            key,separator,value=line.partition(b':')
            if not separator:raise ValueError('Malformed archive header')
            headers[key.decode('ascii').lower()]=value.decode('utf-8').strip()
        length=int(headers.get('content-length','-1'))
        if length<0 or consumed+length>max_expanded:raise ValueError('Archive record exceeds allowance')
        if length>350000:
            note('oversize',bytes=length)
            if expected:raise ValueError('Selected archived page exceeds its allowance')
            left=length
            while left:
                part=stream.read(min(left,65536));consumed+=len(part);left-=len(part)
                if not part:raise ValueError('Truncated archive record')
            continue
        body=stream.read(length);consumed+=len(body)
        if len(body)!=length:raise ValueError('Truncated archive record')
        if headers.get('warc-type') not in {'conversion','response'}:
            if expected:raise ValueError('Selected archive has an unsupported record type')
            continue
        url=public_url(headers.get('warc-target-uri',''))
        stamp=datetime.fromisoformat(headers.get('warc-date',''))
        stamp=stamp.replace(tzinfo=stamp.tzinfo or UTC)
        if stamp>datetime.now(UTC):raise ValueError('Archive capture date is in the future')
        if expected:
            if url!=expected['target'] or stamp!=datetime.fromisoformat(expected['captured_at']):
                raise ValueError('Archive target or capture date differs from selected record')
            digest=expected.get('payload_sha1_base32')
            if digest and headers.get('warc-payload-digest','').casefold()!='sha1:'+digest.casefold():
                raise ValueError('Selected SHA-1 payload digest differs from archive header')
        try:
            record=next(iter(ArchiveIterator(BytesIO(bytes(framing)+body+b'\r\n\r\n'),check_digests='raise')))
            if record.http_headers:
                if record.http_headers.get_statuscode()!='200':
                    note('skipped_status',status=record.http_headers.get_statuscode());continue
                mime=(record.http_headers.get_header('Content-Type') or '').split(';')[0].strip().lower()
                if mime not in {'text/html','text/plain','application/xhtml+xml'}:
                    note('skipped_content',mime=mime);continue
                encoding=(record.http_headers.get_header('Content-Encoding') or '').lower()
                if encoding not in {'','identity','gzip','deflate'}:raise ValueError('Unsupported archive HTTP encoding')
            decoded=record.content_stream().read(350001)
            decoded_total+=len(decoded)
            if decoded_total>max_expanded:raise ValueError('Decoded archive exceeds expanded allowance')
            if len(decoded)>350000:raise ValueError('Decoded archive page exceeds allowance')
            original=decoded.decode('utf-8',errors='replace')
            text=trafilatura.extract(original,include_tables=True,include_comments=False) if record.http_headers and mime!='text/plain' else original
            text=text or ''
        except (ArchiveLoadFailed, StopIteration, EOFError) as exc:
            raise ValueError('Malformed or invalid archive payload: '+str(exc)[:200]) from exc
        if len(text)<20:
            note('empty_extraction',characters=len(text));continue
        if not any(term.casefold() in text.casefold() for term in terms):
            note('no_service_terms',characters=len(text));continue
        note('retained',characters=len(text))
        from saqr.integrations.search.reader import PageLinks
        page=PageLinks();page.feed(original);links=[]
        for href in page.links[:100]:
            try:target=public_url(urljoin(url,href))
            except ValueError:continue
            if target not in links:links.append(target)
        yield {'url':url,'title':page.title.strip()[:240] or urlsplit(url).hostname,'text':text,
               'captured_at':stamp.isoformat(),'original_text':original,'extractor':'warcio-v1',
               'archive_record_id':headers.get('warc-record-id',''),'archive_content_hash':hashlib.sha256(raw).hexdigest(),
               'archived':True,'family':'supplier',**({'links':links} if include_links else {})}

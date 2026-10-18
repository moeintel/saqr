"""Bounded WARC/WET record processing. Archive text remains a dated lead."""
from io import BytesIO
import gzip
from urllib.parse import urlsplit,unquote
import trafilatura
from saqr.integrations.search.public_web import public_url


def archive_url(value):
    value=public_url(value)
    parts=urlsplit(value)
    if parts.scheme!='https' or parts.hostname != 'data.commoncrawl.org' or not parts.path.startswith('/crawl-data/') or '..' in unquote(parts.path).split('/') or parts.query:
        raise ValueError('Archive requests require a reviewed Common Crawl data path')
    return value


def records(raw, *, terms, max_expanded=20971520, max_records=100):
    """Parse length-delimited records; never split record bodies on WARC markers."""
    stream=gzip.GzipFile(fileobj=BytesIO(raw)) if raw.startswith(b'\x1f\x8b') else BytesIO(raw)
    consumed=0; count=0
    while True:
        line=stream.readline(8193);consumed+=len(line)
        if consumed>max_expanded: raise ValueError('Archive exceeds expanded byte allowance')
        if not line: break
        if not line.strip(): continue
        if count>=max_records: raise ValueError('Archive record allowance exhausted; remaining input uninspected')
        if not line.startswith(b'WARC/'): raise ValueError('Malformed archive record')
        headers={}
        while True:
            line=stream.readline(8193);consumed+=len(line)
            if len(line)>8192 or consumed>max_expanded: raise ValueError('Archive header exceeds allowance')
            if not line: raise ValueError('Truncated archive header')
            if not line.strip(): break
            key,separator,value=line.partition(b':')
            if not separator: raise ValueError('Malformed archive header')
            headers[key.decode('ascii').lower()]=value.decode('utf-8').strip()
        length=int(headers.get('content-length','-1'))
        if length<0 or consumed+length>max_expanded: raise ValueError('Archive record exceeds allowance')
        if length>350000:
            # Skip bounded oversized records without allocating their complete content.
            left=length
            while left:
                part=stream.read(min(left,65536));consumed+=len(part);left-=len(part)
                if not part: raise ValueError('Truncated archive record')
            continue
        body=stream.read(length);consumed+=len(body)
        if len(body)!=length: raise ValueError('Truncated archive record')
        if headers.get('warc-type') not in {'conversion','response'}: continue
        url=public_url(headers.get('warc-target-uri',''))
        text=body.decode('utf-8',errors='replace');original=text
        if headers['warc-type']=='response':
            http_headers,separator,text=text.partition('\r\n\r\n')
            status=http_headers.splitlines()[0].split() if http_headers else []
            if not separator or not http_headers.startswith('HTTP/') or len(status)<2 or status[1]!='200': continue
            text=trafilatura.extract(text,include_tables=True,include_comments=False) or ''
        if len(text)<20 or not any(term.casefold() in text.casefold() for term in terms): continue
        yield {'url':url,'title':urlsplit(url).hostname,'text':text,'captured_at':headers.get('warc-date',''),
               'original_text':original,'extractor':'warc-wet-v1','archive_record_id':headers.get('warc-record-id',''),
               'archived':True,'family':'supplier'}
        count+=1

"""One bounded public-page request per action; no crawler or implicit redirects."""
from importlib.metadata import version
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from time import monotonic
import hashlib
from html.parser import HTMLParser
import ipaddress
import socket
import re
import json
import subprocess
import sys
from urllib.parse import urljoin, urlsplit, urlunsplit
import httpx
import trafilatura
from saqr.contracts.supplier_index import DIRECT_SUPPLIER_PAGE_BYTES, LARGE_SUPPLIER_PAGE_BYTES, ROBOTS_PAGE_BYTES
from saqr.integrations.search.public_web import public_url
from saqr.integrations.search.supplier_preview import CASE_IMAGE_BYTES, IMAGE_TYPES, MAX_IMAGE_BYTES, photo_thumbnail
from saqr.integrations.search.certificate_reader import (
    CERTIFICATE_EXTRACTOR, MAX_CERTIFICATE_BYTES, certificate_url_allowed, extract_certificate,
)
from saqr.integrations.search.directory_reader import (
    DETAIL_EXTRACTOR, DIRECTORY_EXTRACTOR, DIRECTORY_URL, MAX_DIRECTORY_BYTES,
    extract_detail, extract_directory, is_detail_url,
)


_DNS = ThreadPoolExecutor(max_workers=2, thread_name_prefix="saqr-source-dns")


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.title = ''; self.in_title = False; self.anchor_labels={}; self.anchor=None
    def handle_starttag(self, tag, attrs):
        if tag == 'title': self.in_title = True
        if tag == 'a':
            value = dict(attrs).get('href')
            if value and len(self.links)<500:self.links.append(value);self.anchor=value;self.anchor_labels.setdefault(value,'')
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
        if tag == 'a':self.anchor=None
    def handle_data(self, data):
        if self.in_title: self.title += data
        if self.anchor:self.anchor_labels[self.anchor]=(self.anchor_labels[self.anchor]+data)[:500]


class Organizations(HTMLParser):
    """Read declared organization metadata as supplier statements, never code."""
    def __init__(self):
        super().__init__();self.active=False;self.buffer='';self.values=[]
    def handle_starttag(self,tag,attrs):
        if tag=='script' and dict(attrs).get('type','').casefold()=='application/ld+json':self.active=True;self.buffer=''
    def handle_data(self,data):
        if self.active and len(self.buffer)<100000:self.buffer+=data
    def handle_endtag(self,tag):
        if tag=='script' and self.active:
            self.active=False
            try:self.values.append(json.loads(self.buffer))
            except (ValueError,RecursionError):pass


def organization_identity(original,text,url):
    parser=Organizations();parser.feed(original);found=[]
    def visit(value,depth=0):
        if depth>8:return
        if isinstance(value,list):
            for item in value[:100]:visit(item,depth+1)
        elif isinstance(value,dict):
            types=value.get('@type',[]);types=[types] if isinstance(types,str) else types
            name=value.get('name');website=value.get('url') or url
            if isinstance(types,list) and any(isinstance(t,str) and t in {'Organization','LocalBusiness','ProfessionalService'} for t in types) and isinstance(name,str) and 2<=len(name)<=200 and name.casefold() in text.casefold():
                try:
                    website=public_url(website)
                    if urlsplit(website).hostname==urlsplit(url).hostname:found.append((name,website))
                except (TypeError,ValueError):pass
            if '@graph' in value:visit(value['@graph'],depth+1)
    for value in parser.values:visit(value)
    found=list(dict.fromkeys(found))
    return {'supplier_name':found[0][0],'supplier_website':found[0][1]} if len(found)==1 else {}


class ControlledPageReader:
    def __init__(self, transport=None, resolver=socket.getaddrinfo):
        self.transport, self.resolver = transport, resolver

    def execute(self, kind, *, url, directory=None, max_bytes=None, **_):
        # Real DNS and transport run in a killable process. Injected test transports
        # stay in-process; they cannot establish real network deadline guarantees.
        if self.transport is None and self.resolver is socket.getaddrinfo:
            process = subprocess.Popen([sys.executable, '-m', 'saqr.integrations.search.reader', kind],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                payload = {'url': public_url(url)}
                if directory:
                    payload['directory'] = directory
                if max_bytes is not None:
                    payload['max_bytes'] = max_bytes
                output, _ = process.communicate(json.dumps(payload).encode(), timeout=20)
            except subprocess.TimeoutExpired:
                process.kill(); process.communicate()
                raise ValueError('Source exceeded its total reading time') from None
            result = json.loads(output)
            if 'error' in result:
                if result.get('status'):
                    response=httpx.Response(result['status'],headers=result.get('headers',{}),request=httpx.Request('GET',url))
                    response.raise_for_status()
                raise ValueError(result['error'])
            return result
        return self._execute(kind, url=url, directory=directory, max_bytes=max_bytes)

    def _execute(self, kind, *, url, directory=None, max_bytes=None):
        url = public_url(url)
        if max_bytes is not None and not (
            kind == 'direct_supplier_page' and max_bytes in (DIRECT_SUPPLIER_PAGE_BYTES, LARGE_SUPPLIER_PAGE_BYTES)
            or kind == 'supplier_image' and max_bytes in (MAX_IMAGE_BYTES, CASE_IMAGE_BYTES)
        ):
            raise ValueError('Page size allowance applies only to an admitted supplier page')
        if kind == 'directory':
            if url != DIRECTORY_URL or not directory:
                raise ValueError('Directory reading needs the reviewed source and scope')
            byte_limit = MAX_DIRECTORY_BYTES
        elif kind == 'directory_detail':
            if not directory or not is_detail_url(url):
                raise ValueError('Directory details need a reviewed listing')
            byte_limit = 350000
        elif kind == 'directory_certificate':
            if not directory or not certificate_url_allowed(url):
                raise ValueError('Certificate reading needs a reviewed issuer document')
            byte_limit = MAX_CERTIFICATE_BYTES
        elif kind == 'supplier_image':
            byte_limit = max_bytes if max_bytes is not None else MAX_IMAGE_BYTES
        elif kind == 'direct_supplier_page':
            byte_limit = max_bytes if max_bytes is not None else DIRECT_SUPPLIER_PAGE_BYTES
        else:
            byte_limit = ROBOTS_PAGE_BYTES if kind == 'robots' else 350000
        parts = urlsplit(url)
        deadline = monotonic() + 20
        lookup = _DNS.submit(self.resolver, parts.hostname, parts.port or (443 if parts.scheme == 'https' else 80), type=socket.SOCK_STREAM)
        try:
            resolved = lookup.result(timeout=5)
        except TimeoutError as exc:
            lookup.cancel()
            raise ValueError('Source address lookup exceeded its time limit') from exc
        addresses = {row[4][0] for row in resolved}
        if not addresses or any(not ipaddress.ip_address(address).is_global for address in addresses):
            raise ValueError('The source does not resolve exclusively to public addresses')
        address = sorted(addresses)[0]
        host = '[' + address + ']' if ':' in address else address
        pinned = urlunsplit((parts.scheme, host + (':' + str(parts.port) if parts.port else ''), parts.path, parts.query, ''))
        with httpx.Client(transport=self.transport, timeout=5, follow_redirects=False, trust_env=False) as client:
            accept = {
                'directory_certificate': 'application/pdf', 'supplier_image': ','.join(IMAGE_TYPES),
                'market_feed': 'application/json,text/csv,text/plain',
            }.get(kind, 'text/html,text/plain')
            with client.stream('GET', pinned, headers={'Host':parts.netloc, 'User-Agent':'Saqr-Research/1.0', 'Accept':accept}, extensions={'sni_hostname':parts.hostname}) as response:
                if monotonic() >= deadline: raise ValueError('Source exceeded its total reading time')
                if response.status_code in {301,302,303,307,308}:
                    target = public_url(urljoin(url, response.headers.get('location', '')))
                    if target == url: raise ValueError('Source redirects to itself')
                    return {'sources':[], 'links':[target], 'redirect_url':target, 'response_bytes':0,
                            'credits':0, 'notice':'Redirect observed. Its destination requires a separate checked read.'}
                response.raise_for_status()
                restrictions = response.headers.get('x-robots-tag', '')
                content_type = response.headers.get('content-type', '').split(';')[0].strip()
                allowed = {'application/pdf'} if kind == 'directory_certificate' else {'text/html', 'text/plain', 'application/xhtml+xml'}
                if kind == 'supplier_image':
                    allowed = IMAGE_TYPES
                if kind == 'market_feed':
                    allowed = {'application/json', 'text/csv', 'text/plain'}
                if content_type not in allowed:
                    raise ValueError('The response has a different type from the reviewed source')
                raw = bytearray()
                for chunk in response.iter_bytes():
                    if monotonic() >= deadline: raise ValueError('Source exceeded its total reading time')
                    raw.extend(chunk)
                    if len(raw) > byte_limit: raise ValueError('Source exceeds the bounded reading size')
                is_html = content_type != 'text/plain'
                if kind not in {'directory_certificate', 'supplier_image'}:
                    original = bytes(raw).decode(response.encoding or 'utf-8', errors='replace')
        if kind == 'market_feed':
            if re.search(r'\b(?:noindex|nosnippet|noai|none)\b', restrictions, re.I):
                raise ValueError('Publisher restricts retention or automated use of this feed')
            original = bytes(raw).decode('utf-8')
            return {'response_bytes':len(raw), 'sources':[{'url':url, 'title':parts.hostname,
                'text':original, 'original_text':original,
                'original_hash':hashlib.sha256(bytes(raw)).hexdigest()}], 'links':[]}
        if kind == 'supplier_image':
            if re.search(r'\b(?:noindex|noimageindex|noai|noimageai|none)\b', restrictions, re.I):
                return {'response_bytes': len(raw), 'photo_error': 'Publisher restricts retention of this image'}
            try:
                photo = photo_thumbnail(bytes(raw), content_type, max_bytes=byte_limit)
            except (OSError, ValueError) as exc:
                reason = str(exc) if isinstance(exc, ValueError) else 'Image could not be decoded'
                return {'response_bytes': len(raw), 'photo_error': 'Supplier image rejected: ' + reason[:160],
                        'photo_alternative_allowed': True}
            return {'response_bytes': len(raw), 'photo': photo}
        if kind == 'directory_certificate':
            source = extract_certificate(bytes(raw), url=url, **directory)
            source['discovery']['snapshot_sha256'] = hashlib.sha256(raw).hexdigest()
            return {'response_bytes': len(raw),
                    'sources': [{**source, 'url': url, 'extractor': CERTIFICATE_EXTRACTOR}], 'links': []}
        if kind in {'directory', 'directory_detail'}:
            if not is_html:
                raise ValueError('Reviewed directory did not return its HTML layout')
            parser, extractor = ((extract_directory, DIRECTORY_EXTRACTOR) if kind == 'directory'
                                 else (extract_detail, DETAIL_EXTRACTOR))
            source = parser(original, url=url, **directory)
            source['discovery']['snapshot_sha256'] = hashlib.sha256(raw).hexdigest()
            return {'response_bytes': len(raw),
                    'sources': [{**source, 'url': url, 'extractor': extractor}], 'links': []}
        page = PageLinks(); page.feed(original)
        links = []
        labels = {}
        for href in page.links:
            try: target = public_url(urljoin(url, href))
            except ValueError: continue
            if target not in links: links.append(target)
            if kind == 'catalogue':
                labels[target] = page.anchor_labels.get(href, '')
            if len(links) == (100 if kind == 'catalogue' else 20): break
        if kind == 'map': return {'sources':[], 'links':links, 'credits':0, 'notice':'Observed links on this page only; no recursive crawling.'}
        text = original if not is_html or kind == 'robots' else trafilatura.extract(original, url=url, output_format='txt', include_comments=False, include_tables=True, include_formatting=True, favor_recall=True)
        if kind != 'robots' and (not text or len(text) < 20): raise ValueError('Source has no useful readable text; no browser fallback was attempted')
        identity=organization_identity(original,text,url) if is_html and kind!='robots' else {}
        if is_html and kind != 'robots':
            from lxml import html
            document = html.fromstring(original)
            restrictions += ' ' + ' '.join(document.xpath(
                '//meta[translate(@name,"ROBOTS","robots")="robots"]/@content'
            ))
        restricted = bool(re.search(r'\b(?:noindex|nosnippet|noai|noimageai|none)\b', restrictions, re.I))
        return {'response_bytes':len(raw),'sources':[{'url':url, 'title':page.title.strip()[:240] or parts.hostname, 'text':text, **identity,
                            'original_text':original, 'original_hash':hashlib.sha256(bytes(raw)).hexdigest(),
                            **({'publisher_restricted': True} if restricted else {}),
                            'extractor':'trafilatura-' + version('trafilatura'), 'type':'page'}], 'links':links, 'credits':0,
                **({'link_labels': labels} if kind == 'catalogue' else {})}


def _communicate_collection(process, payload):
    """Supervise total duration and RSS on the validated macOS/Linux runtimes."""
    started=monotonic();first=True
    while True:
        remaining=20-(monotonic()-started)
        if remaining<=0:
            process.kill();process.communicate();raise ValueError('Collection process exceeded total time')
        try:return process.communicate(payload if first else None,timeout=min(.25,remaining))
        except subprocess.TimeoutExpired:
            first=False
            try:
                if sys.platform.startswith('linux'):
                    try:
                        with open(f'/proc/{process.pid}/status') as source:status=source.read()
                        rss=next(int(line.split()[1]) for line in status.splitlines() if line.startswith('VmRSS:'))
                    except (FileNotFoundError,StopIteration):
                        if process.poll() is None:
                            # Linux can drop VmRSS before waitpid reports child exit.
                            # Observe exit within one sampling interval and the original deadline.
                            try:process.wait(timeout=min(.25,max(0,20-(monotonic()-started))))
                            except subprocess.TimeoutExpired:raise ValueError('Process memory measurement is unavailable') from None
                        rss=0
                elif sys.platform=='darwin':
                    result=subprocess.run(['/bin/ps','-o','rss=','-p',str(process.pid)],capture_output=True,text=True,timeout=min(2,remaining))
                    value=result.stdout.strip()
                    if not value and process.poll() is None:raise ValueError('Process memory measurement is unavailable')
                    rss=int(value or '0')
                else:raise ValueError('Unsupported memory-monitor platform')
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                process.kill();process.communicate()
                raise ValueError('Collection memory monitor is unavailable; child stopped') from exc
            if rss>524288:
                process.kill();process.communicate();raise ValueError('Collection process exceeded 512 MiB RSS allowance')


def fetch_collection(entry):
    """Typed finite collection request; one process and no implicit network reads."""
    from saqr.integrations.search.common_crawl_catalogue import collection_url
    import base64
    entry={**entry,'url':collection_url(entry['url'],entry['kind'])}
    process=subprocess.Popen([sys.executable,'-m','saqr.integrations.search.reader','collection'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:out,_=_communicate_collection(process,json.dumps(entry).encode())
    except subprocess.TimeoutExpired:
        process.kill();process.communicate();raise ValueError('Collection request exceeded total time') from None
    result=json.loads(out)
    if 'error' in result:raise ValueError(result['error'])
    result['body']=base64.b64decode(result['body'],validate=True)
    return result


def _collection_request(entry):
    from saqr.integrations.search.common_crawl_catalogue import collection_url
    import base64
    url=collection_url(entry['url'],entry['kind']);parts=urlsplit(url)
    addresses={row[4][0] for row in socket.getaddrinfo(parts.hostname,parts.port or (443 if parts.scheme=='https' else 80),type=socket.SOCK_STREAM)}
    if not addresses or any(not ipaddress.ip_address(a).is_global for a in addresses):raise ValueError('Collection source must resolve exclusively to public addresses')
    address=sorted(addresses)[0];host='['+address+']' if ':' in address else address
    pinned=urlunsplit((parts.scheme,host+(':'+str(parts.port) if parts.port else ''),parts.path,parts.query,''))
    headers={'Host':parts.netloc,'Accept-Encoding':'identity','User-Agent':'Saqr-Research/1.0'}
    if 'offset' in entry:
        if entry['offset']<0 or not 0<entry['length']<=entry['max_bytes']:raise ValueError('Invalid collection range')
        headers['Range']=f"bytes={entry['offset']}-{entry['offset']+entry['length']-1}"
    if entry.get('etag'):headers['If-Match']=entry['etag']
    elif entry.get('modified'):headers['If-Unmodified-Since']=entry['modified']
    with httpx.Client(timeout=5,follow_redirects=False,trust_env=False) as client:
        with client.stream('GET',pinned,headers=headers,extensions={'sni_hostname':parts.hostname}) as response:
            saved={k:response.headers[k][:2000] for k in ('content-type','content-range','etag','last-modified','location','retry-after','content-encoding') if k in response.headers}
            if response.status_code in {429,503} or ('offset' in entry and response.status_code!=206 and response.status_code!=200):
                return {'status':response.status_code,'headers':saved,'body':''}
            if entry['kind']=='summary' and entry.get('length')==1 and response.status_code in {404,410}:
                return {'status':response.status_code,'headers':saved,'body':''}
            if 'offset' in entry:
                expected=f"bytes {entry['offset']}-{entry['offset']+entry['length']-1}/"
                if response.status_code!=206 or not saved.get('content-range','').startswith(expected):raise ValueError('Collection range response does not match selection')
                if saved.get('content-encoding','identity').lower()!='identity':raise ValueError('Encoded catalogue range is not admitted')
            raw=bytearray()
            for part in response.iter_raw(chunk_size=min(65536,entry['max_bytes']+1)):
                raw.extend(part)
                if len(raw)>entry['max_bytes']:raise ValueError('Collection response exceeds its reservation')
            if 'length' in entry and len(raw)!=entry['length']:raise ValueError('Collection range was truncated')
    return {'status':response.status_code,'headers':saved,'body':base64.b64encode(raw).decode()}


def parse_collection_archive(raw, *, terms, expected, diagnostics=False):
    """Archive parsing has the same killable time and memory boundary as transport."""
    import base64
    process=subprocess.Popen([sys.executable,'-m','saqr.integrations.search.reader','archive-parse'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    payload={'body':base64.b64encode(raw).decode(),'terms':terms,'expected':expected,'diagnostics':diagnostics}
    try:out,_=_communicate_collection(process,json.dumps(payload).encode())
    except subprocess.TimeoutExpired:
        process.kill();process.communicate();raise ValueError('Archive parsing exceeded total time') from None
    result=json.loads(out)
    if 'error' in result:raise ValueError(result['error'])
    return result if diagnostics else result['documents']


def parse_collection_page(raw, *, url, headers):
    import base64
    process=subprocess.Popen([sys.executable,'-m','saqr.integrations.search.reader','page-parse'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:out,_=_communicate_collection(process,json.dumps({'body':base64.b64encode(raw).decode(),'url':url,'headers':headers}).encode())
    except subprocess.TimeoutExpired:
        process.kill();process.communicate();raise ValueError('Page parsing exceeded total time') from None
    result=json.loads(out)
    if 'error' in result:raise ValueError(result['error'])
    return result


def _parse_collection_page(data):
    import base64
    import zlib
    from saqr.storage.database import utc_now
    raw=base64.b64decode(data['body'],validate=True)
    encoding=data['headers'].get('content-encoding','identity').lower()
    if encoding in {'gzip','deflate'}:
        decoder=zlib.decompressobj(31 if encoding=='gzip' else 15)
        raw=decoder.decompress(raw,350001)
        if len(raw)>350000 or not decoder.eof:raise ValueError('Decoded public page exceeds its allowance or is truncated')
    elif encoding not in {'','identity'}:raise ValueError('Unsupported public page encoding')
    if len(raw)>350000:raise ValueError('Public page exceeds its text allowance')
    mime=data['headers'].get('content-type','').split(';')[0].strip().lower()
    if mime not in {'text/html','text/plain','application/xhtml+xml'}:raise ValueError('Public reader accepts HTML or plain text only')
    original=raw.decode('utf-8',errors='replace');url=public_url(data['url'])
    page=PageLinks();page.feed(original)
    text=original if mime=='text/plain' else trafilatura.extract(original,url=url,include_tables=True,include_comments=False)
    if not text or len(text)<20:raise ValueError('Public source has no useful readable text')
    identity=organization_identity(original,text,url) if mime!='text/plain' else {}
    links=[];labels={}
    for href in page.links[:500]:
        try:target=public_url(urljoin(url,href))
        except ValueError:continue
        if target not in links:links.append(target)
        labels[target]=page.anchor_labels.get(href,'')
    now=utc_now()
    return {'documents':[{'url':url,'title':page.title.strip()[:240] or urlsplit(url).hostname,'text':text,
            'original_text':original,'captured_at':now,'checked_at':now,'extractor':'trafilatura-'+version('trafilatura'),**identity}],
            'links':links[:100], 'link_labels':labels}


if __name__ == '__main__':
    try:
        mode=sys.argv[1]
        data=json.loads(sys.stdin.buffer.read(12000000 if mode in {'archive-parse','page-parse'} else 16385))
        if mode=='collection':result=_collection_request(data)
        elif mode=='page-parse':result=_parse_collection_page(data)
        elif mode=='archive-parse':
            import base64
            from saqr.integrations.search.common_crawl import records
            diagnostics=[]
            result={'documents':list(records(base64.b64decode(data['body'],validate=True),terms=data['terms'],expected=data['expected'],include_links=True,diagnostics=diagnostics))}
            if data.get('diagnostics'):result['diagnostics']=diagnostics
        else:
            result = ControlledPageReader()._execute(
                mode, url=data['url'], directory=data.get('directory'), max_bytes=data.get('max_bytes'),
            )
    except Exception as exc:
        response=getattr(exc,'response',None)
        result={'error':type(exc).__name__+': '+str(exc)[:300], 'status':getattr(response,'status_code',None),
                'headers':{'retry-after':response.headers['retry-after'][:100]} if response is not None and response.headers.get('retry-after') else {}}
    sys.stdout.write(json.dumps(result))

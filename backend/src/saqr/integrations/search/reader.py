"""One bounded public-page request per action; no crawler or implicit redirects."""
from importlib.metadata import version
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from time import monotonic
import hashlib
from html.parser import HTMLParser
import ipaddress
import socket
import json
import subprocess
import sys
from urllib.parse import urljoin, urlsplit, urlunsplit
import httpx
import trafilatura
from saqr.integrations.search.public_web import public_url


_DNS = ThreadPoolExecutor(max_workers=2, thread_name_prefix="saqr-source-dns")


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self.title = ''; self.in_title = False
    def handle_starttag(self, tag, attrs):
        if tag == 'title': self.in_title = True
        if tag == 'a':
            value = dict(attrs).get('href')
            if value: self.links.append(value)
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data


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

    def execute(self, kind, *, url, **_):
        # Real DNS and transport run in a killable process. Injected test transports
        # stay in-process; they cannot establish real network deadline guarantees.
        if self.transport is None and self.resolver is socket.getaddrinfo:
            process = subprocess.Popen([sys.executable, '-m', 'saqr.integrations.search.reader', kind],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                output, _ = process.communicate(json.dumps({'url':public_url(url)}).encode(), timeout=20)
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
        return self._execute(kind,url=url)

    def _execute(self, kind, *, url):
        url = public_url(url)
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
            with client.stream('GET', pinned, headers={'Host':parts.netloc, 'User-Agent':'Saqr-Research/1.0', 'Accept':'text/html,text/plain'}, extensions={'sni_hostname':parts.hostname}) as response:
                if monotonic() >= deadline: raise ValueError('Source exceeded its total reading time')
                if response.status_code in {301,302,303,307,308}:
                    target = public_url(urljoin(url, response.headers.get('location', '')))
                    if target == url: raise ValueError('Source redirects to itself')
                    return {'sources':[], 'links':[target], 'credits':0, 'notice':'Redirect observed. Its destination requires a separate checked read.'}
                response.raise_for_status()
                if response.headers.get('content-type','').split(';')[0].strip() not in {'text/html','text/plain','application/xhtml+xml'}:
                    raise ValueError('This reader accepts HTML or plain text sources')
                raw = bytearray()
                for chunk in response.iter_bytes():
                    if monotonic() >= deadline: raise ValueError('Source exceeded its total reading time')
                    raw.extend(chunk)
                    if len(raw) > (512000 if kind == 'robots' else 350000): raise ValueError('Source exceeds the bounded reading size')
                is_html = response.headers.get('content-type','').split(';')[0].strip() != 'text/plain'
                original = bytes(raw).decode(response.encoding or 'utf-8', errors='replace')
        page = PageLinks(); page.feed(original)
        links = []
        for href in page.links:
            try: target = public_url(urljoin(url, href))
            except ValueError: continue
            if target not in links: links.append(target)
            if len(links) == 20: break
        if kind == 'map': return {'sources':[], 'links':links, 'credits':0, 'notice':'Observed links on this page only; no recursive crawling.'}
        text = original if not is_html or kind == 'robots' else trafilatura.extract(original, url=url, output_format='txt', include_comments=False, include_tables=True, include_formatting=True, favor_recall=True)
        if kind != 'robots' and (not text or len(text) < 20): raise ValueError('Source has no useful readable text; no browser fallback was attempted')
        identity=organization_identity(original,text,url) if is_html and kind!='robots' else {}
        return {'response_bytes':len(raw),'sources':[{'url':url, 'title':page.title.strip()[:240] or parts.hostname, 'text':text, **identity,
                            'original_text':original, 'original_hash':hashlib.sha256(bytes(raw)).hexdigest(),
                            'extractor':'trafilatura-' + version('trafilatura'), 'type':'page'}], 'links':links, 'credits':0}


def fetch_archive(entry, *, max_bytes):
    """Killable allowlisted archive fetch; binary archives never use HTML parsing."""
    from saqr.integrations.search.common_crawl import archive_url
    import base64
    process=subprocess.Popen([sys.executable,'-m','saqr.integrations.search.reader','archive'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        out,_=process.communicate(json.dumps({**entry,'url':archive_url(entry['url']),'max_bytes':max_bytes}).encode(),timeout=20)
    except subprocess.TimeoutExpired:
        process.kill();process.communicate();raise ValueError('Archive exceeded total reading time') from None
    result=json.loads(out)
    if 'error' in result:
        if result.get('status'):httpx.Response(result['status'],headers=result.get('headers',{}),request=httpx.Request('GET',entry['url'])).raise_for_status()
        raise ValueError(result['error'])
    return base64.b64decode(result['body'],validate=True)


def _archive_request(entry):
    from saqr.integrations.search.common_crawl import archive_url
    import base64
    parts=urlsplit(archive_url(entry['url']))
    addresses={row[4][0] for row in socket.getaddrinfo(parts.hostname,443,type=socket.SOCK_STREAM)}
    if not addresses or any(not ipaddress.ip_address(a).is_global for a in addresses):raise ValueError('Archive must resolve to public addresses')
    address=sorted(addresses)[0]
    host='['+address+']' if ':' in address else address
    pinned=urlunsplit(('https',host,parts.path,parts.query,''))
    headers={'Host':parts.hostname,'Accept-Encoding':'identity','User-Agent':'Saqr-Research/1.0'}
    if 'offset' in entry:headers['Range']=f"bytes={entry['offset']}-{entry['offset']+entry['length']-1}"
    with httpx.Client(timeout=5,follow_redirects=False,trust_env=False) as client:
        with client.stream('GET',pinned,headers=headers,extensions={'sni_hostname':parts.hostname}) as response:
            response.raise_for_status()
            if 'offset' in entry and (response.status_code!=206 or not response.headers.get('content-range','').startswith(f"bytes {entry['offset']}-{entry['offset']+entry['length']-1}/")):
                raise ValueError('Archive range response does not match the manifest')
            raw=bytearray()
            for chunk in response.iter_bytes():
                raw.extend(chunk)
                if len(raw)>entry['max_bytes']:raise ValueError('Archive exceeds compressed byte allowance')
            if 'length' in entry and len(raw)!=entry['length']:raise ValueError('Archive range is truncated')
    return {'body':base64.b64encode(raw).decode()}


if __name__ == '__main__':
    try:
        data=json.loads(sys.stdin.buffer.read(8193))
        result=_archive_request(data) if sys.argv[1]=='archive' else ControlledPageReader()._execute(sys.argv[1],url=data['url'])
    except Exception as exc:
        response=getattr(exc,'response',None)
        result={'error':type(exc).__name__+': '+str(exc)[:300], 'status':getattr(response,'status_code',None),
                'headers':{'retry-after':response.headers['retry-after'][:100]} if response is not None and response.headers.get('retry-after') else {}}
    sys.stdout.write(json.dumps(result))

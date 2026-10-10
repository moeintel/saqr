"""One bounded public-page request per action; no crawler or implicit redirects."""
from importlib.metadata import version
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from time import monotonic
import hashlib
from html.parser import HTMLParser
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit, urlunsplit
import httpx
import trafilatura
from saqr.integrations.search.tavily import public_url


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


class ControlledPageReader:
    def __init__(self, transport=None, resolver=socket.getaddrinfo):
        self.transport, self.resolver = transport, resolver

    def execute(self, kind, *, url, **_):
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
                    if len(raw) > 350000: raise ValueError('Source exceeds the bounded reading size')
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
        text = original if not is_html else trafilatura.extract(original, url=url, output_format='txt', include_comments=False, include_tables=True, include_formatting=True, favor_recall=True)
        if not text or len(text) < 20: raise ValueError('Source has no useful readable text; no browser fallback was attempted')
        return {'sources':[{'url':url, 'title':page.title.strip()[:240] or parts.hostname, 'text':text,
                            'original_text':original, 'original_hash':hashlib.sha256(bytes(raw)).hexdigest(),
                            'extractor':'trafilatura-' + version('trafilatura'), 'type':'page'}], 'links':links, 'credits':0}

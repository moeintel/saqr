"""Replaceable public-source tools; no automatic crawl or generated answer."""
from __future__ import annotations
import ipaddress
import json
import os
from urllib.parse import urlsplit, urlunsplit
import httpx


class SearchUnavailable(RuntimeError):
    pass


def public_url(value: str) -> str:
    parts = urlsplit(value)
    host = (parts.hostname or '').lower()
    if parts.scheme not in {'https', 'http'} or not host or parts.username or parts.password:
        raise ValueError('Use a public website address without credentials')
    if host == 'localhost' or host.endswith(('.localhost', '.local', '.internal', '.invalid')) or '.' not in host:
        raise ValueError('Only public source addresses can be investigated')
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None and not address.is_global:
        raise ValueError('Private addresses cannot be investigated')
    if parts.port not in {None, 80, 443}:
        raise ValueError('Use a standard public website port')
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path or '/', parts.query, ''))


class TavilySearchAdapter:
    provider = 'Tavily'
    def __init__(self, api_key: str, *, transport=None):
        self.api_key = api_key
        self.transport = transport

    def execute(self, kind: str, *, query='', url='', case_id='') -> dict:
        endpoint = {'search': 'search', 'read': 'extract', 'map': 'map'}[kind]
        if kind == 'search':
            payload = dict(query=query, search_depth='basic', max_results=6, include_answer=False,
                           include_raw_content=False, auto_parameters=False, include_usage=True)
        elif kind == 'read':
            payload = dict(urls=[public_url(url)], extract_depth='basic', format='text', include_usage=True)
        else:
            payload = dict(url=public_url(url), max_depth=1, max_breadth=5, limit=5, include_usage=True)
        try:
            with httpx.Client(timeout=25, transport=self.transport, follow_redirects=False) as client:
                with client.stream('POST', f'https://api.tavily.com/{endpoint}',
                                   headers={'Authorization': f'Bearer {self.api_key}'}, json=payload) as response:
                    if response.status_code != 200:
                        raise SearchUnavailable(f'Search connection returned {response.status_code}. Check the connection; saved findings are retained.')
                    chunks = bytearray()
                    for chunk in response.iter_bytes():
                        chunks.extend(chunk)
                        if len(chunks) > 350_000:
                            raise SearchUnavailable('Source response exceeded the reading limit.')
                    body = json.loads(chunks)
        except (httpx.HTTPError, json.JSONDecodeError) as exc:
            raise SearchUnavailable('Search request did not complete. Usage may still have been charged.') from exc
        sources, links = [], []
        for result in body.get('results', [])[:6]:
            if isinstance(result, str):
                try: links.append(public_url(result))
                except ValueError: continue
                continue
            try: source_url = public_url(result.get('url', ''))
            except ValueError: continue
            text = result.get('raw_content') if kind == 'read' else result.get('content')
            if text:
                sources.append({'url': source_url, 'title': str(result.get('title') or source_url)[:240],
                                'text': str(text)[:12000], 'type': 'page' if kind == 'read' else 'search_excerpt'})
        usage = body.get('usage', {}).get('credits')
        return {'sources': sources, 'links': links,
                'credits': usage if isinstance(usage, int) and usage >= 0 else None,
                'request_id': str(body.get('request_id', ''))[:160]}

    def search(self, *, query: str, case_id: str) -> list[dict]:
        result = self.execute('search', query=query, case_id=case_id)
        return [{'name': source['title'], 'website': source['url'], 'source_uri': source['url'],
                 'passage': source['text'], 'source_label': source['title'], 'data_label': 'permitted_public'}
                for source in result['sources']]


def configured_search():
    from saqr.integrations.search.replay import DisabledSearchAdapter
    key = os.getenv('SAQR_SEARCH_API_KEY')
    # Credentials alone do not release a paid external integration.
    if (os.getenv('SAQR_SEARCH_PROVIDER', '').lower() == 'tavily' and key
            and os.getenv('SAQR_SEARCH_PILOT_APPROVED', '').lower() == 'true'):
        return TavilySearchAdapter(key)
    return DisabledSearchAdapter()

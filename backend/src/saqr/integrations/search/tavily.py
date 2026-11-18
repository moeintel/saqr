"""Tavily URL discovery. Search snippets never enter Saqr's evidence index."""

import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit

import httpx

from saqr.integrations.search.public_web import public_url

ENDPOINT = 'https://api.tavily.com/search'
MAX_RESULTS = 6
MAX_BYTES = 128 * 1024


class SearchUnavailable(ValueError):
    pass


def api_key():
    path = os.environ.get('SAQR_TAVILY_API_KEY_FILE')
    if not path:
        return None
    try:
        descriptor = os.open(Path(path), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, 'rb') as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                return None
            key = source.read(257).strip().decode('ascii')
    except (OSError, UnicodeError, ValueError):
        return None
    return key if key.startswith('tvly-') and 10 <= len(key) <= 256 and key.isprintable() else None


def search(query, *, key, seconds, transport=None, exclude_domains=()):
    if transport is not None:
        return _request(query, key=key, seconds=seconds, transport=transport, exclude_domains=exclude_domains)
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'saqr.integrations.search.tavily'],
            input=json.dumps({'query': query, 'seconds': seconds, 'exclude_domains': exclude_domains}), text=True,
            capture_output=True, timeout=seconds, check=True,
            env={name: os.environ[name] for name in ('SAQR_TAVILY_API_KEY_FILE', 'PYTHONPATH')
                 if name in os.environ},
        )
        value = json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        raise SearchUnavailable('Tavily exceeded the search time limit.') from None
    except (OSError, subprocess.SubprocessError, ValueError):
        raise SearchUnavailable('Tavily did not complete the search.') from None
    if 'error' in value:
        raise SearchUnavailable(value['error'])
    return value['links']


def _request(query, *, key, seconds, transport=None, exclude_domains=()):
    deadline = monotonic() + seconds
    options = {
        'query': query, 'search_depth': 'basic', 'auto_parameters': False,
        'max_results': MAX_RESULTS, 'include_answer': False, 'include_raw_content': False,
        'include_usage': True,
    }
    if not isinstance(exclude_domains, (list, tuple)) or len(exclude_domains)>12:
        raise SearchUnavailable('Invalid public supplier domain exclusions.')
    for domain in exclude_domains:
        if not isinstance(domain,str) or len(domain)>253 or not re.fullmatch(r'[a-z0-9.-]+',domain):
            raise SearchUnavailable('Invalid public supplier domain exclusion.')
        try:
            public_url('https://'+domain+'/')
        except ValueError:
            raise SearchUnavailable('Invalid public supplier domain exclusion.') from None
    if exclude_domains:
        options['exclude_domains']=list(exclude_domains)
    try:
        with httpx.Client(transport=transport, timeout=min(5, seconds), follow_redirects=False,
                          trust_env=False) as client:
            with client.stream('POST', ENDPOINT, json=options,
                               headers={'Authorization': f'Bearer {key}'}) as response:
                if response.status_code in (429, 432, 433):
                    raise SearchUnavailable('Tavily rejected the request because its quota or rate limit was reached.')
                response.raise_for_status()
                body = bytearray()
                for chunk in response.iter_bytes(chunk_size=8192):
                    body.extend(chunk)
                    if monotonic() >= deadline or len(body) > MAX_BYTES:
                        raise SearchUnavailable('Tavily exceeded the search response limit.')
                if monotonic() >= deadline:
                    raise SearchUnavailable('Tavily exceeded the search time limit.')
        payload = json.loads(body)
        results = payload['results']
        if not isinstance(results, list) or len(results) > MAX_RESULTS:
            raise ValueError('Invalid result count')
    except SearchUnavailable:
        raise
    except (httpx.HTTPError, ValueError, KeyError, TypeError, RecursionError):
        raise SearchUnavailable('Tavily did not return a usable search response.') from None
    links = {}
    for result in results:
        if not isinstance(result, dict) or not isinstance(result.get('url'), str):
            continue
        try:
            url = public_url(result['url'])
            parsed = urlsplit(url)
            if parsed.scheme != 'https' or '\\' in url or '%' in parsed.netloc or not parsed.hostname:
                continue
        except ValueError:
            continue
        if len(url) > 1000 or any(ord(char) < 33 for char in url):
            continue
        title = result.get('title')
        links.setdefault(url, {'url': url, 'title': ' '.join(title.split())[:160] if isinstance(title, str) else ''})
    return list(links.values())



if __name__ == '__main__':
    try:
        args = json.loads(sys.stdin.read(4096))
        key = api_key()
        if not key:
            raise SearchUnavailable('Tavily needs a server API key.')
        output = {'links': _request(args['query'], key=key, seconds=args['seconds'],
                                    exclude_domains=args.get('exclude_domains',()))}
    except SearchUnavailable as exc:
        output = {'error': str(exc)}
    sys.stdout.write(json.dumps(output))

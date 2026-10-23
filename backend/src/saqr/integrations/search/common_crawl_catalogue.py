"""Pure, bounded selection from Common Crawl's sorted capture catalogue."""
from datetime import UTC, datetime
from io import BytesIO
import gzip
import hashlib
import json
import re
from urllib.parse import unquote, urlsplit, urlunsplit
from tld import get_fld
from saqr.integrations.search.public_web import public_url

VERSION = 'cc-catalogue-v4'
WINDOW = 65536
LINE_LIMIT = 16384
BLOCK_LIMIT = 1048576
EXPANDED_LIMIT = 8388608
COLLECTIONS = 'https://index.commoncrawl.org/collinfo.json'
DATA = 'https://data.commoncrawl.org/'
CRAWL = r'CC-MAIN-20\d{2}-\d{2}'


def releases(raw, count):
    if len(raw) > 524288:
        raise ValueError('Release catalogue exceeds its bound')
    values = json.loads(raw)
    if not isinstance(values, list) or len(values) > 1000:
        raise ValueError('Invalid release catalogue')
    ids = {row.get('id') for row in values if isinstance(row, dict)
           and isinstance(row.get('id'), str) and re.fullmatch(CRAWL, row['id'])}
    if not ids:
        raise ValueError('No supported archive releases are available')
    return sorted(ids, reverse=True)[:count]


def catalogue_url(crawl, part='cluster.idx'):
    if not re.fullmatch(CRAWL, crawl) or not re.fullmatch(r'cluster\.idx|cdx-\d+\.gz', part):
        raise ValueError('Unsupported catalogue path')
    return DATA + f'cc-index/collections/{crawl}/indexes/{part}'


def normalized_address(value):
    parts=urlsplit(public_url(value));host=parts.hostname.encode('idna').decode('ascii')
    if ':' in host:host='['+host+']'
    return urlunsplit((parts.scheme,host+(':'+str(parts.port) if parts.port else ''),parts.path,parts.query,''))


def collection_url(url, kind):
    """Archive permission never grants arbitrary catalogue or supplier access."""
    url = normalized_address(url)
    parts = urlsplit(url)
    if kind == 'releases':
        if url != COLLECTIONS:
            raise ValueError('Only the release catalogue endpoint is admitted')
    elif kind in {'summary', 'cdx'}:
        pattern = r'/cc-index/collections/' + CRAWL + r'/indexes/' + (r'cluster\.idx' if kind == 'summary' else r'cdx-\d+\.gz')
        if parts.scheme != 'https' or parts.hostname != 'data.commoncrawl.org' or parts.query or not re.fullmatch(pattern, parts.path):
            raise ValueError('Only frozen catalogue paths are admitted')
    elif kind == 'archive':
        pattern = r'/crawl-data/' + CRAWL + r'/segments/[A-Za-z0-9._-]+/warc/[A-Za-z0-9._-]+\.warc\.gz'
        if parts.scheme != 'https' or parts.hostname != 'data.commoncrawl.org' or parts.query or not re.fullmatch(pattern, parts.path):
            raise ValueError('Only selected WARC record paths are admitted')
    elif kind not in {'page', 'robots'}:
        raise ValueError('Unknown collection request type')
    if '..' in unquote(parts.path).split('/'):
        raise ValueError('Archive path traversal is forbidden')
    return url


def summary_lines(raw, offset=0, total=None):
    """Return complete sorted lines with absolute positions; never guess a shard."""
    if len(raw) > WINDOW:
        raise ValueError('Summary window exceeds its bound')
    rows, position = [], offset
    chunks = raw.splitlines(keepends=True)
    for i, line in enumerate(chunks):
        start = position
        position += len(line)
        if len(line) > LINE_LIMIT:
            raise ValueError('Catalogue line exceeds its bound')
        if (offset and i == 0) or (not line.endswith(b'\n') and (total is None or position < total)):
            continue
        fields = line.rstrip(b'\r\n').decode('utf-8').split('\t')
        if len(fields) not in {4, 5}:
            raise ValueError('Malformed catalogue summary line')
        key = fields[0].rsplit(' ', 1)[0]
        if not re.fullmatch(r'cdx-\d+\.gz', fields[1]):
            raise ValueError('Unsupported compressed catalogue part')
        begin, length = int(fields[2]), int(fields[3])
        # Seeking inspects metadata for many blocks that are never admitted.
        # Enforce the download bound only when a sampled block is admitted.
        if begin < 0 or length <= 0 or begin + length >= 2**63:
            raise ValueError('Catalogue block is outside its bound')
        if rows and key < rows[-1]['key']:
            raise ValueError('Catalogue window is not sorted')
        rows.append({'key': key, 'part': fields[1], 'offset': begin, 'length': length,
                     'position': start, 'end': position})
    return rows


def seek_request(seek, size):
    if 'scan' in seek:
        start = seek['scan']
    elif seek['high'] - seek['low'] <= WINDOW:
        start = max(0, seek['low'] - WINDOW)
    else:
        start = max(0, (seek['low'] + seek['high']) // 2 - WINDOW // 2)
    return start, min(WINDOW, size - start)


def seek_result(seek, raw, offset, size):
    rows = summary_lines(raw, offset, size)
    target = seek['target']
    if not rows:
        if offset + len(raw) >= size:
            return {'position': size}
        raise ValueError('Summary has no complete bounded lines')
    before = [row for row in rows if row['key'] < target]
    after = [row for row in rows if row['key'] >= target]
    if after and (before or offset == 0):
        return {'position': after[0]['position']}
    if 'scan' in seek or seek['high'] - seek['low'] <= WINDOW:
        if after:
            return {'position': after[0]['position']}
        if rows[-1]['end'] >= size:
            return {'position': size}
        return {**seek, 'scan': rows[-1]['position']}
    if after:
        high = min(seek['high'], rows[0]['position'])
        if high >= seek['high']:
            return {**seek, 'scan': max(0, seek['low'] - WINDOW)}
        return {**seek, 'high': high}
    low = max(seek['low'], rows[-1]['end'])
    if low >= seek['high']:
        return {**seek, 'scan': max(0, seek['low'] - WINDOW)}
    return {**seek, 'low': low}


def sample_points(start, end, count, seed):
    if end <= start:
        return []
    count = max(1, count)
    width = end - start
    points = [start]
    for i in range(1, count):
        lo, hi = start + width*i//count, start + width*(i+1)//count
        number = int(hashlib.sha256(f'{seed}:{i}'.encode()).hexdigest(), 16)
        points.append(lo + number % max(1, hi-lo))
    return list(dict.fromkeys(points))


def sample_block(raw, offset, size, point, prefix, first=False):
    rows = summary_lines(raw, offset, size)
    candidates = [r for r in rows if prefix <= r['key'] < prefix[:-1] + '-']
    # The predecessor block can contain the first matching URL even if its key
    # belongs to an earlier suffix. Preserve it at the lower boundary.
    if first:
        previous = [r for r in rows if r['key'] < prefix]
        if previous:
            return previous[-1]
    if not candidates:
        return None
    return min(candidates, key=lambda r: abs(r['position']-point))


def company_key(url):
    host = urlsplit(public_url(url)).hostname.encode('idna').decode('ascii')
    # Uses packaged offline suffix data; never updates it from inside collection.
    return get_fld('https://' + host, fail_silently=True) or host


def captures(raw, crawl, recipe, *, limit=10000):
    if len(raw) > BLOCK_LIMIT:
        raise ValueError('Compressed catalogue block exceeds its bound')
    stream = gzip.GzipFile(fileobj=BytesIO(raw))
    used = count = 0
    candidates = []
    while True:
        line = stream.readline(65537)
        used += len(line)
        if used > EXPANDED_LIMIT or len(line) > 65536:
            raise ValueError('Expanded catalogue block exceeds its bound')
        if not line:
            break
        count += 1
        if count > limit:
            raise ValueError('Catalogue record allowance exhausted')
        fields = line.decode('utf-8').rstrip('\n').split(' ', 2)
        if len(fields) != 3:
            raise ValueError('Malformed capture index record')
        row = json.loads(fields[2])
        if str(row.get('status')) != '200' or row.get('mime', '').split(';')[0] not in {'text/html', 'text/plain', 'application/xhtml+xml'}:
            continue
        url = normalized_address(row['url'])
        if len(url)>2000:continue
        # The real CDX catalogue also indexes robots captures stored outside
        # /warc/. They are access-policy inputs, never supplier-page leads.
        if urlsplit(url).path.rstrip('/').casefold()=='/robots.txt':continue
        domain = company_key(url)
        if domain.rsplit('.', 1)[-1] not in recipe.suffixes:
            continue
        stamp = datetime.strptime(fields[1], '%Y%m%d%H%M%S').replace(tzinfo=UTC)
        if stamp > datetime.now(UTC):
            raise ValueError('Capture date is in the future')
        archive = collection_url(DATA + row['filename'], 'archive')
        if not row['filename'].startswith('crawl-data/' + crawl + '/'):
            raise ValueError('Capture points outside its frozen release')
        begin, length = int(row['offset']), int(row['length'])
        if begin < 0 or not 0 < length <= 8388608 or begin+length >= 2**63:
            continue
        name = re.sub(r'[-_+/]+',' ',unquote(url).casefold())
        service = any(t.casefold() in name for t in recipe.service_terms) or bool(recipe.strategy and any(t in name for t in ('photograph','photo studio','photo coverage')))
        location = any(t.casefold() in name for t in recipe.location_terms)
        home = urlsplit(url).path in {'', '/'}
        digest = row.get('digest', '')
        if digest and not re.fullmatch(r'[A-Z2-7]{32}', digest):
            raise ValueError('Unsupported Common Crawl payload digest')
        candidates.append({'target': url, 'company': domain, 'url': archive, 'offset': begin,
                           'length': length, 'captured_at': stamp.isoformat(), 'payload_sha1_base32': digest,
                           'crawl': crawl, 'score': 8*service + 4*location + 2*home,
                           'hinted': bool(service or location), 'scope_hint': ', '.join(recipe.location_terms), 'language_hint': row.get('languages', '')})
    return candidates, count


def select_candidates(rows, recipe, seed):
    """Bound candidate state and reserve space for neutral-name exploration."""
    companies = {}
    for row in rows:
        old = companies.get(row['company'])
        if old is None or (row['score'], row['captured_at'], row['target']) > (old['score'], old['captured_at'], old['target']):
            companies[row['company']] = row
    all_rows = list(companies.values())
    neutral = sorted((r for r in all_rows if not r['hinted']),
                     key=lambda r: hashlib.sha256((seed + r['company']).encode()).hexdigest())
    hinted = sorted((r for r in all_rows if r['hinted']), key=lambda r: (-r['score'], r['target']))
    maximum = min(recipe.candidates, recipe.companies)
    share = max(1, int(maximum * recipe.exploration_share))
    selected = hinted[:maximum-share] + neutral[:share]
    ids = {r['company'] for r in selected}
    remaining = hinted[maximum-share:] + neutral[share:]
    selected += [r for r in remaining if r['company'] not in ids][:maximum-len(selected)]
    return selected

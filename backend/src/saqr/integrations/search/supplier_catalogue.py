"""Select relevant links within a reviewed catalogue or directory."""
from html.parser import HTMLParser
import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from saqr.contracts.supplier_index import scope_phrase
from saqr.integrations.search.public_web import public_url

CATALOGUE_PAGES = 3
CATALOGUE_BYTES = 2 * 1048576


def catalogue_pages(profile):
    return 5 if profile.family == 'directory' else CATALOGUE_PAGES


def catalogue_requests(profile):
    return catalogue_pages(profile) + 2


def topic_matches(term, text):
    words = scope_phrase(term).split()
    if not words:
        return False
    last = words[-1].removesuffix('s')
    return re.search(r'\b' + ' '.join(map(re.escape, [*words[:-1], last])) + r's?\b',
                     scope_phrase(text)) is not None


def allows_catalogue_page(profile, url):
    seed = urlsplit(profile.seed_urls[0])
    target = urlsplit(url)
    path = target.path
    if profile.family == 'directory':
        path = path.replace('%20', ' ')
    segment = r'[A-Za-z0-9_ -]+' if profile.family == 'directory' else r'[A-Za-z0-9_-]+'
    return (
        (target.scheme, target.netloc) == (seed.scheme, seed.netloc)
        and not target.query
        and re.fullmatch(rf'(?:/{segment}(?:\.[A-Za-z0-9_-]+)?)*/?', path) is not None
        and any(target.path.startswith(prefix) for prefix in profile.catalogue_paths)
    )


def catalogue_links(profile, term, links, labels):
    selected = {}
    for raw in links[:100]:
        try:
            url = public_url(raw)
        except ValueError:
            continue
        parts = urlsplit(url)
        path = parts.path
        if profile.family == 'directory':
            # Some directories use legacy CMS paths in their HTML. Only the
            # reviewed same-host prefix may map to the equivalent public path.
            alias = profile.catalogue_link_alias
            if alias and path.startswith(alias):
                path = profile.catalogue_paths[0] + path[len(alias):]
            url = urlunsplit(parts._replace(path=quote(path, safe='/%')))
        if url == profile.seed_urls[0] or not allows_catalogue_page(profile, url):
            continue
        if topic_matches(term, unquote(path) + ' ' + labels.get(raw, '')):
            selected[url] = None
        if len(selected) >= catalogue_pages(profile) - 1:
            break
    return list(selected)


def catalogue_passage(term, text):
    """Keep a short, exact sentence even when the page presents it in a table."""
    for line in text.splitlines():
        if line.lstrip().startswith('#'):
            continue
        for sentence in re.split(r'(?<=[.!?])\s+|\s+\|\s+', line):
            passage = sentence.strip().strip('|').strip()
            if 30 <= len(passage) <= 500 and topic_matches(term, passage):
                return passage
    return ''


class ListingMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        if tag == 'meta':
            attributes = dict(attrs)
            key = attributes.get('property') or attributes.get('name')
            if key in {'og:title', 'og:description', 'description'} and attributes.get('content'):
                self.fields.setdefault(key, attributes['content'].strip())


def directory_listing(term, url, original_text):
    """Use publisher metadata whose name matches the inspected listing URL."""
    parser = ListingMetadata()
    parser.feed(original_text)
    name = parser.fields.get('og:title', '')
    leaf = unquote(urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1]).replace('-', ' ')
    if not 3 <= len(name) <= 200 or scope_phrase(name) != scope_phrase(leaf):
        return None
    description = '\n'.join(parser.fields.get(key, '') for key in ('og:description', 'description'))
    return name, catalogue_passage(term, description) or name

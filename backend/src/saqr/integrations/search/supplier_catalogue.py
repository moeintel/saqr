"""Select relevant links within a reviewed first-party catalogue."""
import re
from urllib.parse import urlsplit

from saqr.contracts.supplier_index import scope_phrase
from saqr.integrations.search.public_web import public_url

CATALOGUE_PAGES = 3
CATALOGUE_REQUESTS = 5
CATALOGUE_BYTES = 2 * 1048576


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
    return (
        (target.scheme, target.netloc) == (seed.scheme, seed.netloc)
        and not target.query
        and re.fullmatch(r'(?:/[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)?)*/?', target.path) is not None
        and any(target.path.startswith(prefix) for prefix in profile.catalogue_paths)
    )


def catalogue_links(profile, term, links, labels):
    selected = {}
    for raw in links[:100]:
        try:
            url = public_url(raw)
        except ValueError:
            continue
        if url == profile.seed_urls[0] or not allows_catalogue_page(profile, url):
            continue
        if topic_matches(term, urlsplit(url).path + ' ' + labels.get(raw, '')):
            selected[url] = None
        if len(selected) >= CATALOGUE_PAGES - 1:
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

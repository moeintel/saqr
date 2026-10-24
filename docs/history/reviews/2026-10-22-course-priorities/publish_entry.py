"""Keep the approved course discussion page beside five-agents-concepts.html.

The dated review remains the editable source. Shared assets and resize storage
remain the same; this introduces no separate product or preference state.
"""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENTRY = ROOT / 'ai-production-course-plan.html'
BASE = HERE.relative_to(ROOT).as_posix() + '/'


class Inspect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.rows = []
        self.ids = []
        self.weeks = 0
        self.field = None
        self.field_tag = None
        self.fields = []
        self.script_sources = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if 'id' in attr:
            self.ids.append(attr['id'])
        if tag == 'tbody':
            self.weeks += 1
        if tag == 'tr' and 'data-concept' in attr:
            self.rows.append(attr['data-concept'])
        if tag in ('a', 'link', 'script'):
            self.links.append(attr.get('href', attr.get('src', '')))
        if tag == 'script':
            self.script_sources.append(attr.get('src'))
        if 'data-field' in attr:
            assert self.field is None
            self.field = [attr['data-field'], '']
            self.field_tag = tag

    def handle_data(self, data):
        if self.field is not None:
            self.field[1] += data

    def handle_endtag(self, tag):
        if self.field is not None and tag == self.field_tag:
            self.fields.append(self.field)
            self.field = None
            self.field_tag = None


def publish():
    source = (HERE / 'index.html').read_text()

    def path_from_root(match):
        kind, quote, url = match.groups()
        parsed = urlsplit(url)
        if parsed.scheme or url.startswith(('/', '#')):
            return match.group(0)
        return kind + '=' + quote + BASE + url + quote

    page = re.sub(r'\b(href|src)=([\"\x27])([^\"\x27]+)\2', path_from_root, source)
    marker = '<nav class="week-jumps" aria-label="Jump to a course week">'
    assert page.count(marker) == 1
    concept_link = '<a href="five-agents-concepts.html" target="_blank" rel="noopener">Five Agent Concept ↗</a>'
    source_link = '<a href="' + escape(BASE + 'index.html', quote=True) + '" target="_blank" rel="noopener">Review source ↗</a>'
    # Put related repository documents after the existing week links.
    before_reset = '<button id="reset-column-widths"'
    assert page.count(before_reset) == 1
    page = page.replace(before_reset, concept_link + source_link + before_reset)
    page = page.replace('<!doctype html>', '<!doctype html>\n<!-- Generated from ' + BASE + 'index.html by publish_entry.py. Edit the review source and rebuild. -->', 1)

    original, copied = Inspect(), Inspect()
    original.feed(source)
    copied.feed(page)
    assert original.fields == copied.fields and len(copied.fields) == 1200
    assert original.rows == copied.rows and len(copied.rows) == 80
    assert copied.weeks == 14 and len(copied.ids) == len(set(copied.ids))
    assert copied.script_sources == [BASE + 'column-resize.js?v=' + hashlib.sha256((HERE / 'column-resize.js').read_bytes()).hexdigest()[:12]]
    assert 'saqr.course-fit.' not in (HERE / 'column-resize.js').read_text()
    for url in copied.links:
        parsed = urlsplit(url)
        if parsed.scheme:
            continue
        if not parsed.path:
            assert parsed.fragment in copied.ids, url
        else:
            assert (ROOT / parsed.path.lstrip('/')).is_file(), url

    ENTRY.write_text(page)
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    record = {
        'authorization': 'Keep the liked course-plan page in the main repository beside the Five Agent Concept.',
        'entry': str(ENTRY.relative_to(ROOT)),
        'editableSource': BASE + 'index.html',
        'builder': BASE + 'build.py',
        'publisher': BASE + 'publish_entry.py',
        'sharedAssets': [BASE + 'review.css', BASE + 'column-resize.js'],
        'rowCount': 80, 'weeks': 14, 'renderedFieldsExact': 1200,
        'sourceSha256': sha(HERE / 'index.html'), 'entrySha256': sha(ENTRY),
        'sourceDataSha256': sha(HERE / 'review.json'),
        'navigationAddedOnlyToNewEntry': ['Five Agent Concept', 'Review source'],
        'fiveAgentConceptUnchangedByPublisher': True,
        'preferenceStorageUnchanged': True,
        'noNewDecisionOrFilterStore': True,
        'status': 'Static checks passed; browser verification pending',
        'excluded': ['Master or course-text changes', 'Product or other-chat implementation changes', 'Original table or saved choices changes', 'Commit, push or deployment'],
    }
    (HERE / 'repository-entry.json').write_text(json.dumps(record, indent=2) + '\n')
    return record


if __name__ == '__main__':
    print(json.dumps(publish(), indent=2))

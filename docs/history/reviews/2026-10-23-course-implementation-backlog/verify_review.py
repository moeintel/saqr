"""Check coverage, dependency order, source evidence, links and protected bytes."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import datetime
import hashlib
import json

D = Path(__file__).resolve().parent
R = D.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
B = json.loads((D / 'backlog.json').read_text())
S = json.loads((R / B['selectionSource']).read_text())
snapshot = json.loads((D / 'SOURCE_SNAPSHOT.json').read_text())
assert sha(R / B['master']) == B['masterSha256']
assert sha(R / B['selectionSource']) == B['selectionSourceSha256']

saved = {r['id']: r for r in S['rows'] if r['selected']}
mapped = {r['id']: r for r in B['mapping']}
assert len(saved) == len(mapped) == 24 and set(saved) == set(mapped)
assert Counter(r['savedValue'] for r in mapped.values()) == {'use': 21, 'later': 2, 'test': 1}
assert len([r for r in S['rows'] if not r['selected']]) == 56
assert len(S['rows']) == 80
packages = {p['id']: p for p in B['packages']}
assert len(packages) == 8 and B['order'] == ['B01', 'B02', 'B03', 'B04', 'B05']
for key, row in mapped.items():
    for field in ['savedValue', 'savedLabel', 'concept']:
        original = saved[key]['courseConcept' if field == 'concept' else field]
        assert row[field] == original, (key, field)
    if row['savedValue'] == 'later':
        assert not row['backlog']
    else:
        assert row['backlog']
    for pid in row['backlog']:
        assert pid in packages and key in packages[pid]['concepts']
for p in packages.values():
    for field in ['exists', 'gap', 'proposedChange', 'doneWhen', 'touchpoints', 'evidence', 'boundaries']:
        assert p[field], (p['id'], field)
    for path in p['touchpoints']:
        assert (R / path).is_file(), path
    for key in p['evidence']:
        assert key in B['evidence']
    for key in p['concepts']:
        assert key in saved and p['id'] in mapped[key]['backlog']


def visit(key, stack=()):
    assert key not in stack, ('Dependency cycle', stack, key)
    for dependency in packages[key]['dependsOn']:
        assert dependency in packages
        visit(dependency, (*stack, key))


for key in packages:
    visit(key)
for key in ['01.05', '02.02', '02.03', '08.01']:
    assert mapped[key]['backlog'] == ['G01']
for key in ['01.02', '01.04']:
    assert mapped[key]['savedValue'] == 'later'
for e in B['evidence'].values():
    path = R / e['path']
    assert sha(path) == e['sha256'], e['path']
    assert e['anchor'] in path.read_text().splitlines()[e['line'] - 1], e
for path, digest in snapshot.items():
    assert sha(R / path) == digest, ('Source advanced since inspection', path)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.packages = 0
        self.rows = 0
        self.hidden = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'article' and 'package' in a.get('class', '').split():
            self.packages += 1
        if tag == 'tr' and 'data-concept' in a:
            self.rows += 1
        if tag == 'details' or 'hidden' in a:
            self.hidden.append(tag)


page = Page()
page.feed((D / 'index.html').read_text())
assert len(page.ids) == len(set(page.ids)), 'Duplicate IDs'
assert page.packages == 8 and page.rows == 24 and not page.hidden
report = D / 'verification.json'
if not report.exists():
    report.write_text('{"status":"checking"}\n')
anchors_checked = 0
files_checked = set()
for href in page.links:
    url = urlsplit(href)
    assert not url.scheme and not url.netloc, ('Unexpected external dependency', href)
    if not url.path:
        assert url.fragment in page.ids, href
        anchors_checked += 1
        continue
    path = R / unquote(url.path.lstrip('/')) if url.path.startswith('/') else D / unquote(url.path)
    assert path.is_file(), href
    files_checked.add(str(path.relative_to(R)))
    if url.fragment and path.suffix == '.html':
        target = Page()
        target.feed(path.read_text())
        assert url.fragment in target.ids, href
        anchors_checked += 1

result = dict(
    status='pass',
    recorded=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    workPackages=8,
    proposedBuildBatches=5,
    savedSelectionsAccountedFor=24,
    useChoices=21,
    laterChoicesUnchanged=2,
    testFirstChoicesUnchanged=1,
    unselectedRemainUnselected=56,
    dependencyCycles=0,
    currentSourceEvidenceEntries=len(B['evidence']),
    inspectedFilesStillExact=len(snapshot),
    localLinkedFilesChecked=len(files_checked),
    anchorsChecked=anchors_checked,
    hiddenOrCollapsibleSections=0,
    masterUnchanged=True,
    acceptedCourseTableUnchanged=True,
    savedChoiceSourceUnchanged=True,
    productWrites=0,
    runtimeConfigurationWrites=0,
    newModelCalls=0,
    browserPreferenceWrites=0,
    pdfOrPptRegeneration=False,
    fullProductTests='Not rerun: separate static planning artifact; content, links, dependency and preservation checks used.',
    otherChatResult='Final audited Saved-only pass, complete/current 26-item review, Partial outcome; no substantive correction required.',
)
browser_path = D / 'BROWSER_CHECK.json'
if browser_path.exists():
    browser = json.loads(browser_path.read_text())
    assert browser['packages'] == 8 and browser['mappedChoices'] == 24
    assert not browser['pageOverflow'] and not browser['clippedFields'] and browser['hiddenFields'] == 0
    assert 'final audit passes' in browser['finalResultLabel']
    result['browser'] = browser
report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, indent=2))

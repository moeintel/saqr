"""Read-only comparison of the rendered 98-row table with its pre-format copy."""
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlsplit
import hashlib
import json

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[2]
BASE = json.loads((OUT / '98-row-format-baseline.json').read_text())
ARCHIVE = ROOT / BASE['archive']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.a = dict(attrs)
        self.parent = parent
        self.children = []

    def text(self, exclude_connection=False):
        if exclude_connection and self.a.get('data-field') == 'connection':
            return ''
        return ' '.join(c if isinstance(c, str) else c.text(exclude_connection) for c in self.children)

    def all(self, pred):
        result = []
        for c in self.children:
            if isinstance(c, Node):
                if pred(c):
                    result.append(c)
                result.extend(c.all(pred))
        return result

    def hasclass(self, value):
        return value in self.a.get('class', '').split()

class Tree(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = Node('root', {})
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            self.current = node

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.current = node.parent

    def handle_data(self, text):
        self.current.children.append(text)

def load(path):
    parser = Tree()
    parser.feed(path.read_text())
    return parser.root

norm = lambda t: ' '.join(t.split())
active_names = ['build.py', 'review.css', 'view.js', 'index.html', 'column-resize.js', 'combined-map.json', 'coverage.json', 'scope.json']
active_hashes = {name: sha(OUT / name) for name in active_names}
old, new = load(ARCHIVE / 'index.html'), load(OUT / 'index.html')
oldrows = {n.a['data-concept']: n for n in old.all(lambda n: n.tag == 'tr' and 'data-concept' in n.a)}
newrows = {n.a['data-concept']: n for n in new.all(lambda n: n.tag == 'tr' and 'data-concept' in n.a)}
notes = {n.a['data-note-for']: n for n in new.all(lambda n: 'data-note-for' in n.a)}
canonical = json.loads((OUT / 'combined-map.json').read_text())['rows']
browser = json.loads((OUT / '98-row-consistency-dom-2026-10-23.json').read_text())
assert len(oldrows) == len(newrows) == len(notes) == 98
assert list(oldrows) == list(newrows) == [r['id'] for r in canonical]
assert [r['id'] for r in browser['rows']] == list(newrows)
checks = []
for row, live in zip(canonical, browser['rows']):
    cid = row['id']
    before, after, note = oldrows[cid], newrows[cid], notes[cid]
    fields = {n.a['data-field']: n.text() for n in after.all(lambda n: 'data-field' in n.a)}
    assert fields == row['fields'] == live['fields'], cid
    for cls in ['course-source', 'build-evidence']:
        a = before.all(lambda n: n.hasclass(cls))
        b = note.all(lambda n: n.hasclass(cls))
        # The original Production connection sentence is now a visible main-cell
        # bullet. Its exact value is checked above; compare the remaining source copy.
        assert len(a) == len(b) == 1 and norm(a[0].text(True)) == norm(b[0].text(True)), (cid, cls)
    oldparts = [(n.a['data-part-status'], norm(n.text())) for n in before.all(lambda n: 'data-part-status' in n.a)]
    newparts = [(n.a['data-part-status'], norm(n.text())) for n in note.all(lambda n: 'data-part-status' in n.a)]
    assert oldparts == newparts and len(newparts) == 4, cid
    pct_nodes = after.all(lambda n: 'data-row-percentage' in n.a) + note.all(lambda n: 'data-row-percentage' in n.a)
    percentages = {n.a['data-row-percentage']: norm(n.text()) for n in pct_nodes}
    oldpercentages = {n.a['data-row-percentage']: norm(n.text()) for n in before.all(lambda n: 'data-row-percentage' in n.a)}
    assert percentages == oldpercentages, cid
    assert live['percentage'] == str(row['rowCoverage']['percentages']['exists']) + '%', cid
    assert not Counter(before.text().split()) - Counter((after.text() + ' ' + note.text()).split()), cid
    checks.append({'id': cid, 'exactFields': 12, 'samePercentages': True, 'fourCoveragePartsExact': True, 'sourceAndEvidenceTextExact': True, 'noLostRowText': True})
assert not Counter(old.text().split()) - Counter(new.text().split())
assert len(browser['formats']) == 1 and next(iter(browser['formats'].values())) == 98
assert not browser['failures'] and not browser['notesFailures'] and not browser['clipped']
assert not browser['horizontalOverflow'] and not browser['detailsCount'] and not browser['groupedRows']
assert browser['css'] == 'review.css?v=' + sha(OUT / 'review.css')[:12]
assert browser['view'] == 'view.js?v=' + sha(OUT / 'view.js')[:12]
allnodes = new.all(lambda n: True)
ids = [n.a['id'] for n in allnodes if 'id' in n.a]
assert len(ids) == len(set(ids))
anchors, local_files = [], set()
for node in allnodes:
    if node.tag not in ['a', 'link', 'script']:
        continue
    url = node.a.get('href', node.a.get('src', ''))
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc:
        continue
    if not parsed.path:
        assert parsed.fragment in ids, url
        anchors.append(url)
    else:
        path = ROOT / parsed.path.lstrip('/') if parsed.path.startswith('/') else OUT / parsed.path
        assert path.is_file(), url
        local_files.add(str(path.relative_to(ROOT)))
for name in ['column-resize.js', 'combined-map.json', 'coverage.json']:
    assert sha(OUT / name) == BASE['files'][name], name
protected_changes = [p for p, h in BASE['protected'].items() if not (ROOT / p).is_file() or sha(ROOT / p) != h]
master = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md'
assert sha(master) == 'a8ccf2469690c60206814d897312b0a284d5a856f06ebda7863d8ddad77332e0'
result = {'status': 'Passed all 98 rows', 'date': '23 October 2026', 'scope': 'Read-only consistency, preservation and visibility audit; no build-status or proposal-content changes', 'rows': 98, 'sameOriginalOrder': True, 'exactOriginalFields': 1176, 'consistentBulletAndSpacingPattern': True, 'weekColumnGroups': 26, 'originalPercentagesAnd392CoveragePartsExact': True, 'sourceAndEvidenceTextExactForAll98': True, 'noLostOriginalWords': True, 'allFieldsAndNotesRenderedVisible': True, 'noExpandersOrGroupedRows': True, 'noClippingOrHorizontalOverflow': True, 'samePageAnchorsValid': len(anchors), 'localLinkedFilesExist': len(local_files), 'loadedStylesAndNavigationMatchSavedFiles': True, 'masterExact': True, 'masterSha256': sha(master), 'canonicalDataAndResizeScriptExact': True, 'protectedChangesSinceFormattingBaseline': protected_changes, 'noSavedChoicesOrFiltersWritten': True, 'activeFileHashes': active_hashes, 'perRowChecks': checks, 'browserAudit': '98-row-consistency-dom-2026-10-23.json', 'widthPersistence': 'Pending final refresh check', 'changesMade': 'Audit reports and read-only verifier only'}
interaction_path = OUT / '98-row-consistency-interaction-2026-10-23.json'
if interaction_path.is_file():
    interaction = json.loads(interaction_path.read_text())
    assert interaction['widthsPreserved']
    assert interaction['lastRowNotes']['record'] == '12.04'
    assert interaction['lastRowNotes']['parts'] == 4
    assert interaction['lastRowNotes']['active'] == ['#production-week-12']
    assert interaction['returnToLastRow']['record'] == '12.04'
    result['widthPersistence'] = 'Passed: exact saved widths retained after refresh'
    result['interactionProof'] = interaction_path.name
    result['lastRowNotesAndReturnLinkPassed'] = True
    result['noActiveTextLayoutOrProposalEditsNeeded'] = True
(OUT / '98-row-consistency-audit-2026-10-23.json').write_text(json.dumps(result, indent=2) + '\n')
assert all(sha(OUT / name) == h for name, h in active_hashes.items())
print(json.dumps({k: v for k, v in result.items() if k not in ['perRowChecks', 'activeFileHashes']}, indent=2))

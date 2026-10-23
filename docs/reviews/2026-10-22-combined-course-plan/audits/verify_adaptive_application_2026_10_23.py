"""Check the bounded responsive layout repair against preserved content."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json
import re

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[2]
AUDIT = OUT / 'audits'
norm = lambda text: re.sub(r'\s+', ' ', text).strip()
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


class Content(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.text, self.links, self.rows = [], [], []
        self.feed(path.read_text())

    def handle_data(self, data):
        self.text.append(data)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.links.append(attrs.get('href'))
        if tag == 'tr' and 'data-concept' in attrs:
            self.rows.append(attrs)


scope = json.loads((OUT / 'adaptive-application-scope-2026-10-23.json').read_text())
old = Content(ROOT / scope['beforeDirectory'] / 'index.html')
new = Content(OUT / 'index.html')
assert norm(''.join(old.text)) == norm(''.join(new.text)), 'Page wording changed'
assert old.links == new.links, 'Links changed'
assert old.rows == new.rows and len(new.rows) == 98, 'Topic mappings changed'
assert all(sha(ROOT / name) == digest for name, digest in scope['protectedHashes'].items())

canonical = {row['id']: row for row in json.loads((OUT / 'combined-map.json').read_text())['rows']}
proof = json.loads((AUDIT / 'adaptive-application-browser-2026-10-23.json').read_text())
expected = {'wide': (3, 2), 'three': (3, 1), 'two': (2, 2), 'one': (1, 2)}
assert {test['mode'] for test in proof} == set(expected)
for test in proof:
    assert test['topics'] == test['notes'] == 98
    for row in test['rows']:
        assert (row['layoutColumns'], row['tradeoffColumns']) == expected[test['mode']]
        assert min(row['sectionWidths']) >= 200
        assert min(row['tradeoffWidths']) >= 145
        assert row['insideCell'] and row['noAreaOverlap']
        assert not row['hidden'] and not row['clipped'] and not row['footerOverlap']
        fields = dict(canonical[row['id']]['fields'])
        if canonical[row['id']]['choice'] == 'use':
            fields['choice'] = 'My next step'
        assert {key: norm(value) for key, value in row['fields']} == {
            key: norm(value) for key, value in fields.items()
        }, row['id']

live = json.loads((AUDIT / 'adaptive-application-live-2026-10-23.json').read_text())
assert live['savedWidthsExact'] and not live['horizontalOverflow']
lock = json.loads((ROOT / 'docs/governance/reference-v2.5/SOURCE_LOCK.json').read_text())
assert sha(ROOT / lock['canonicalPath']) == lock['canonicalSha256']
report = {
    'status': 'Passed', 'topics': 98, 'widthScenarios': 4,
    'renderedFieldChecks': 98 * 13 * 4,
    'contentLinksAndMappingsUnchanged': True,
    'threeTwoOneColumnReflowVerified': True,
    'benefitAndCostStackBeforeCramping': True,
    'hiddenClippedOrOverlappingContent': 0,
    'savedWidthsExact': True, 'savedChoicesUnchanged': True,
    'widthStorageControllerUnchanged': True, 'masterUnchanged': True,
    'minimumSectionWidthInTestedScenarios': min(min(row['sectionWidths']) for test in proof for row in test['rows']),
    'minimumTradeoffWidthInTestedScenarios': min(min(row['tradeoffWidths']) for test in proof for row in test['rows']),
    'protectedFilesExact': len(scope['protectedHashes']),
    'beforeDirectory': scope['beforeDirectory'],
    'scope': 'Review presentation only; no product implementation, proposal or saved-preference changes.',
}
(OUT / 'adaptive-application-verification-2026-10-23.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))

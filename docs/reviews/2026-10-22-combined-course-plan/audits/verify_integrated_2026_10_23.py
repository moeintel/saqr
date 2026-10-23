"""Verify the current review without regenerating it or running Saqr."""
from pathlib import Path
from contextlib import redirect_stdout
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib
import io
import json
import runpy
import sys

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
active = [
    'build.py', 'review.css', 'column-resize.js', 'view.js', 'index.html',
    'combined-map.json', 'coverage.json', 'decision-copy-2026-10-23.json',
    'row_parts.py', 'build_status_2026_10_23.py', 'course-application-copy.json',
    'three-band-copy.json', 'saved-decision-check-2026-10-23.json',
]
before = {name: sha(OUT / name) for name in active}
lock = json.loads((ROOT / 'docs/governance/reference-v2.5/SOURCE_LOCK.json').read_text())
master = ROOT / lock['canonicalPath']
master_before = sha(master)
assert master_before == lock['canonicalSha256'], 'Master differs from its v2.5 lock'

# Exercise the real renderer and assertions while capturing its attempted writes.
captured = {}
original_write = Path.write_text
def capture(path, data, *args, **kwargs):
    assert path.resolve().parent == OUT, str(path)
    captured[path.name] = data
    return len(data)

sys.path.insert(0, str(OUT))
sys.argv = [str(OUT / 'build.py'), '--layout-only']
Path.write_text = capture
try:
    with redirect_stdout(io.StringIO()):
        rendered = runpy.run_path(str(OUT / 'build.py'), run_name='__main__')
finally:
    Path.write_text = original_write
assert set(captured) == {'index.html', 'verification.json'}, 'Unexpected renderer write'
assert captured['index.html'] == (OUT / 'index.html').read_text(), 'Rendered page is stale'

class AnchorIndex(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])

page = AnchorIndex(OUT / 'index.html')
cache = {OUT / 'index.html': page}
link_counts = Counter()
for href in page.links:
    url = urlsplit(href)
    if url.scheme or url.netloc:
        link_counts['external'] += 1
        continue
    path = ROOT / url.path.lstrip('/') if url.path.startswith('/') else OUT / url.path if url.path else OUT / 'index.html'
    assert path.is_file(), href
    link_counts['local'] += 1
    if url.fragment and path.suffix.lower() == '.html' and '=' not in url.fragment:
        if path not in cache:
            cache[path] = AnchorIndex(path)
        assert unquote(url.fragment) in cache[path].ids, href
        link_counts['htmlAnchorsChecked'] += 1

rows = rendered['rows']
assert len(rows) == 98 and len(rendered['check'].values) == 1274
for row in rows:
    parts = row['rowCoverage']['parts']
    shares = row['rowCoverage']['percentages']
    counts = Counter(part['status'] for part in parts)
    assert len(parts) == 4 and sum(shares.values()) == 100, row['id']
    assert all(shares[key] == counts[key] * 25 for key in shares), row['id']
    status = rendered['BUILD_STATUS'][row['id']]
    assert row['buildStatus'] == status['status'], row['id']
    assert row['recordedFields']['gap'] == status['fields']['gap'], row['id']
    assert row['choice'] == 'later' or shares['later'] == 0, row['id']

scope = json.loads((OUT / 'integrated-saqr-experience-scope-2026-10-23.json').read_text())
protected = {name: sha(ROOT / name) == digest for name, digest in scope['protectedHashes'].items()}
assert all(protected.values()), [name for name, ok in protected.items() if not ok]
assert all(sha(OUT / name) == digest for name, digest in before.items()), 'Active file changed'
assert sha(master) == master_before, 'Master changed during verification'

recovery_path = ROOT / 'docs/governance/implementation/keyed-quote-repair-2026-10-22/RECOVERY_VERIFICATION_2026-10-23.json'
recovery = json.loads(recovery_path.read_text())
assert recovery['actual_e2e_pass'] is False and recovery['review']['complete'] is False
assert (recovery['review']['settled_items'], recovery['review']['material_items'],
        recovery['review']['settled_scans']) == (24, 33, 0)
assert recovery['private_sources_or_names_transmitted'] == 0, 'Unexpected private transmission count'
report = {
    'status': 'Passed',
    'scope': 'Read-only current integrated-page verification; no regeneration, runtime activity or saved-setting writes.',
    'topics': 98, 'displayFields': 1274, 'coverageParts': 392,
    'percentageMethod': 'Four named parts per row, 25% each; component coverage, not measured quality/readiness.',
    'allRowsMatchCanonicalMapAndSources': True,
    'allLocalLinksAndHtmlAnchorsResolve': dict(link_counts),
    'renderedHtmlMatchesCurrentGeneratorExactly': True,
    'noActiveFilesChanged': True, 'masterMatchesV25Lock': True,
    'masterSha256': master_before, 'protectedFilesExact': len(protected),
    'statusCounts': dict(Counter(row['buildStatus'] for row in rows)),
    'recommendationCounts': dict(Counter(row['choice'] for row in rows)),
    'buildEvidence': {
        'scope': 'Recorded post-recovery snapshot, 23 October 2026; no new live run.',
        'actualFullRunPassed': False, 'reviewItemsSettled': 24,
        'reviewItemsTotal': 33, 'fullSourceScansSettled': 0,
        'independentQualityOrProductionClaim': recovery['independent_quality_or_production_claim'],
    },
    'activeFileHashes': before,
}
(OUT / 'audits/integrated-verification-static-2026-10-23.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({key: value for key, value in report.items() if key != 'activeFileHashes'}, indent=2))

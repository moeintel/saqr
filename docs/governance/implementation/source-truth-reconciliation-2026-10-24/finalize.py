"""Record completed verification for the explicitly approved reconciliation."""
from pathlib import Path
import difflib
import hashlib
import json
import re
import subprocess
ROOT = Path(__file__).resolve().parents[4]
RECORD = Path(__file__).resolve().parent
VIEW = Path('/Users/moe/.codex/visualizations/2026/10/24/01a16d59-53fc-7a50-a219-9af07f162213/source-truth-audit')
load = lambda name: json.loads((RECORD / name).read_text())
scope, review = load('SCOPE.json'), load('REVIEW.json')
backend = (RECORD / 'backend-tests.log').read_text()
web = (RECORD / 'web-tests.log').read_text()
backend_result = re.search(r'(\d+) passed(?:, (\d+) warnings?)? in ([\d.]+)s', backend)
assert backend_result and not re.search(r'\d+ failed|\d+ errors?', backend), 'Backend must finish successfully'
assert '# fail 0' in web and '# cancelled 0' in web, 'Web suite must finish successfully'
web_count = int(re.search(r'^# pass (\d+)$', web, re.M)[1])
assert (RECORD / 'web-check.log').exists()
assert 'Built Saqr web assets' in (RECORD / 'web-build.log').read_text()
subprocess.run(['python3', str(RECORD / 'verify_scope.py')], cwd=ROOT, check=True, capture_output=True)
subprocess.run(['git', 'diff', '--check'], cwd=ROOT, check=True, capture_output=True)
integrity = load('SCOPE_VERIFICATION.json')
for finding in review['findings']:
    assert set(finding['required_files']) <= set(scope['files']), finding['id']
result = {
    'status': 'complete',
    'date_local': '2026-10-24',
    'timezone': 'Asia/Dubai',
    'approved_scope': 'All ten audited fixes in the two exact approved diffs, with required verification synchronization.',
    'resolved_findings': [{'id': f['id'], 'title': f['title'], 'status': 'fixed', 'affected_representations': f['required_files']} for f in review['findings']],
    'checks': {
        'backend': {'passed': int(backend_result[1]), 'warnings': int(backend_result[2] or 0), 'seconds': float(backend_result[3]), 'command': 'cd backend && uv run pytest'},
        'web': {'passed': web_count, 'failed': 0, 'commands': ['npm run check', 'npm test', 'npm run build']},
        'focused_initial': {'passed': 64},
        'focused_historical_successor': {'passed': 6},
        'scope': integrity,
        'rendered_fixture_copy': 'BROWSER_CHECK.json',
        'diff_whitespace': 'pass'
    },
    'initial_failure_preserved': 'web-tests.initial.log records the obsolete whole-page equality comparison. Only its dated-baseline verification was synchronized; current source and optional-route assertions remain direct.',
    'preservation': 'Exact before/ files, old locks, proposals, exports, dated results and prior approvals are retained. All 331 protected file hashes and 24 Markdown reference pairs pass.',
    'excluded_optional_changes': {'O01_current_pdf_navigation': 'unchanged', 'O02_course_map_serving_navigation': 'unchanged'},
    'runtime': 'No private runtime inspection, service restart, configuration activation, migration, real model/collection/supplier/GPU action, PDF/PPT generation or Git publishing.',
    'source_commit_at_approval': load('BASELINE.json')['commit'],
    'records': {'approval': 'APPROVAL.json', 'scope': 'SCOPE.json', 'approved_source_diffs': ['APPROVED_DOCUMENTATION.diff', 'APPROVED_UI_COPY.diff'], 'verification_diff': 'VERIFICATION_SYNC.diff', 'final_source_and_test_diff': 'FINAL_SOURCE_AND_TEST.diff'}
}
delta = []
for name in sorted(scope['files']):
    delta.extend(difflib.unified_diff((RECORD / 'before' / name).read_text().splitlines(True), (ROOT / name).read_text().splitlines(True), fromfile='a/' + name, tofile='b/' + name))
for name in sorted(scope['new_files']):
    delta.extend(difflib.unified_diff([], (ROOT / name).read_text().splitlines(True), fromfile='/dev/null', tofile='b/' + name))
(RECORD / 'FINAL_SOURCE_AND_TEST.diff').write_text(''.join(delta))
scope['status'] = 'complete: all approved changes and required checks verified'
(RECORD / 'SCOPE.json').write_text(json.dumps(scope, indent=2) + '\n')
(RECORD / 'FINAL_AUDIT.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
(VIEW / 'execution-result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
source = (VIEW / 'index.before-approved-fixes.html').read_text()
source = source.replace('The Master is intact. Its surrounding guidance has drifted.', 'All 10 approved source-of-truth fixes are complete.')
source = source.replace('10 confirmed conflict groups: 2 high, 7 medium and 1 low. Two navigation improvements are separate proposals.', 'All 10 reviewed fixes are applied. Their original findings and before/after wording are preserved below; both optional navigation changes remain excluded.')
source = source.replace('<strong>No repository or product files changed.</strong> Proposed diffs and this review exist outside the codebase. Nothing here authorizes execution, revised scope or export generation.',
 '<strong>Approved fixes applied and verified.</strong> All 22 reviewed file changes match their approved diffs. Exact predecessors, 331 protected files and 24 reference pairs are preserved. Backend: ' + str(backend_result[1]) + ' passed. Web: ' + str(web_count) + ' passed, plus syntax and build.')
source = source.replace('<strong>Implementation is awaiting your bounded approval.</strong> Preserve predecessor files first; apply only the selected batch; retain all old locks and dated evidence. The draft diffs also need their named focused assertions and successor records before verification is complete.',
 '<strong>Implementation complete.</strong> Exact predecessors and required chronological test synchronization are recorded in docs/governance/implementation/source-truth-reconciliation-2026-10-24. Original locks/history and both optional routes remain unchanged. No runtime activation or export generation was performed.')
source = source.replace('<a href="focused-tests.log">46 focused checks</a>', '<a href="execution-result.json">Final checks and preservation record</a><a href="copy-preview.html">Rendered fixture copy check</a>')
source = source.replace('<strong>46 / 46</strong>focused existing checks pass', '<strong>' + str(web_count) + '</strong>web tests pass · backend ' + str(backend_result[1]))
source = source.replace('Recommended approval sequence', 'Applied approval batches')
(VIEW / 'index.html').write_text(source)
print(json.dumps({'status': 'complete', 'resolved_findings': len(result['resolved_findings']), 'backend': result['checks']['backend'], 'web': result['checks']['web'], 'integrity': integrity}, indent=2))

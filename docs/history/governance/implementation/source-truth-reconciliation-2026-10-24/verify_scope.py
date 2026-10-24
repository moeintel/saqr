"""Verify this bounded documentation/copy approval without changing product state."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[4]
RECORD = Path(__file__).resolve().parent
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
read_json = lambda path: json.loads(path.read_text())
scope = read_json(RECORD / 'SCOPE.json')
approved = read_json(RECORD / 'APPROVED_FILES.json')
baseline = read_json(RECORD / 'BASELINE.json')
approval = read_json(RECORD / 'APPROVAL.json')
for name, digest in approval['approved_patches'].items():
    assert sha(RECORD / name) == digest, name
for name, entry in scope['files'].items():
    assert sha(ROOT / name) == entry['after'], name + ' successor'
    assert sha(RECORD / 'before' / name) == entry['before'], name + ' predecessor'
for name, digest in scope['new_files'].items():
    assert sha(ROOT / name) == digest, name
for name, entry in approved.items():
    assert sha(ROOT / name) == entry['proposed_sha256'], name + ' exact approved diff'
for name, digest in baseline['protected'].items():
    assert sha(ROOT / name) == digest, name + ' protected'
changed = set(subprocess.check_output(['git', 'diff', '--name-only'], cwd=ROOT).decode().splitlines())
assert changed == set(scope['files']), ('Unexpected or missing tracked changes', changed ^ set(scope['files']))
untracked = subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard', '-z'], cwd=ROOT).decode().split('\0')
for name in filter(None, untracked):
    assert name in scope['new_files'] or name.startswith(str(RECORD.relative_to(ROOT)) + '/'), name
name = 'web/src/ai-project/project-workspace.js'
before, after = (RECORD / 'before' / name).read_text(), (ROOT / name).read_text()
for pattern in [r'const implementationPdf=.*;', r'href="http://127\.0\.0\.1:51283/course-map[^"\s]*"']:
    assert re.search(pattern, before).group() == re.search(pattern, after).group(), 'Optional route changed'
pairs = []
for path in (ROOT / 'docs/reference').glob('*.md'):
    copy = ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS' / path.name
    if copy.exists():
        assert path.read_bytes() == copy.read_bytes(), path.name
        pairs.append(path.name)
report = {
    'exact_approved_files': len(approved),
    'preserved_existing_files': len(scope['files']),
    'new_verification_files': len(scope['new_files']),
    'protected_files_unchanged': len(baseline['protected']),
    'reference_markdown_pairs_matching': len(pairs),
    'old_locks_history_and_exports_unchanged': True,
    'optional_navigation_unchanged': True,
    'tracked_changes_within_scope': True,
    'untracked_files_within_scope': True,
}
(RECORD / 'SCOPE_VERIFICATION.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))

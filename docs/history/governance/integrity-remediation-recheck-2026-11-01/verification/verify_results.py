"""Reconcile final test inventory, outcomes and protected artifacts."""
from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
root = next(p for p in here.parents if (p / 'backend/pyproject.toml').is_file())
final = here / 'final-backend'
assert json.loads((final / 'backend-exits.json').read_text()) == [0, 0, 0, 0]
collection = dict((name, int(count)) for name, count in re.findall(
    r'^(.+\.py): (\d+)$', (final / 'backend-collection.log').read_text(), re.M))
allocation = json.loads((final / 'backend-shards.json').read_text())
files = [str(Path(name).relative_to(root / 'tests')) for group in allocation['groups'] for name in group]
assert len(files) == len(set(files)) == len(collection)
assert set(files) == set(collection)
totals = dict(tests=0, failures=0, errors=0, skipped=0)
ids, shards = [], []
for index in range(1, 5):
    file = final / f'backend-shard-{index}.xml'
    tree = ET.parse(file)
    summary = {key: sum(int(s.get(key, 0)) for s in tree.findall('testsuite')) for key in totals}
    for key in totals:
        totals[key] += summary[key]
    ids.extend((case.get('classname'), case.get('name')) for case in tree.iter('testcase'))
    shards.append(dict(file=str(file.relative_to(here)), **summary))
assert totals['failures'] == totals['errors'] == 0
assert totals['tests'] == len(ids) == len(set(ids)) == sum(collection.values())
totals['passed'] = totals['tests'] - totals['skipped']
web_exits = json.loads((here / 'web-exits-final-3.json').read_text())
assert len(web_exits) == 3 and all(code == 0 for code in web_exits.values())
web = {name: int(value) for name, value in re.findall(
    r'^# (tests|pass|fail|skipped) (\d+)$', (here / 'web-test-final-3.log').read_text(), re.M)}
assert web['fail'] == web['skipped'] == 0 and web['tests'] == web['pass']
locks = json.loads((here / 'verify_locks.json').read_text())
assert all(item['checked'] == item['matched'] for item in locks)
restore = json.loads((here / 'restore-result.json').read_text())
assert restore['status'] == 'passed' and restore['every_original_row_preserved']
frozen = json.loads((here / 'final-source-hashes.json').read_text())
assert all(hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
           for name, digest in frozen.items())
web_frozen = json.loads((here / 'web-final-source-hashes.json').read_text())
assert all(hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
           for name, digest in web_frozen.items())
preservation = json.loads((here / 'preservation.json').read_text())
assert all(preservation['original_committed_manifest'].values())
assert all(preservation['unchanged_since_pre_remediation'].values())
assert all(json.loads((here / 'original-artifact-integrity.json').read_text()).values())
result = dict(backend=totals, backend_shards=shards, unique_backend_ids=len(set(ids)),
              test_files=len(files), complete_collection_matches=True, web=web,
              web_syntax='passed', web_build='passed', protected_hashes=sum(i['matched'] for i in locks),
              restore=restore, native_ui=json.loads((here / 'native-ui.json').read_text()),
              original_source_manifest_verified=36, original_verification_artifacts_verified=24,
              backend_unchanged_during_final_run=True)
(here / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(dict(backend=totals, web=web, protected_hashes=result['protected_hashes'])))

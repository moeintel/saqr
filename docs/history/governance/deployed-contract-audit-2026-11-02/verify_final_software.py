from pathlib import Path
from collections import Counter
import hashlib,json,xml.etree.ElementTree as ET
root=Path('/Users/moe/.codex/worktrees/saqr-e2e-contract-audit');out=Path(__file__).parent;g=root/'docs/history/governance/deployed-contract-audit-2026-11-02';audit=Path('/Users/moe/.codex/private-saqr/upgrades/integrity-r7-2026-11-02')
assert json.loads((out/'backend-exits.json').read_text())==[0,0,0,0]
nodes=json.loads((out/'backend-collection.json').read_text());groups=json.loads((out/'backend-shards.json').read_text());assigned=[f for group in groups['groups'] for f in group]
assert len(nodes)==len(set(nodes))==3309
assert len(assigned)==len(set(assigned))==197
assert set(assigned)=={str(p) for p in (root/'tests').rglob('test_*.py')}
counts=dict(tests=0,passed=0,skipped=0,failed=0,errors=0)
for i,group in enumerate(groups['groups'],1):
 cases=list(ET.parse(out/f'backend-shard-{i}.xml').iter('testcase'))
 expected=Counter(n.rsplit('::',1)[1] for n in nodes if str(root/'tests'/n.split('::',1)[0]) in group)
 assert expected==Counter(c.get('name') for c in cases),(i,expected-Counter(c.get('name') for c in cases))
 for c in cases:
  counts['tests']+=1
  if c.find('failure') is not None:counts['failed']+=1
  elif c.find('error') is not None:counts['errors']+=1
  elif c.find('skipped') is not None:counts['skipped']+=1
  else:counts['passed']+=1
assert counts==dict(tests=3309,passed=3307,skipped=2,failed=0,errors=0),counts
for p in [out/'web-test-sealed.log',audit/'web-test.log']:
 assert '# pass 1085\n' in p.read_text() and '# fail 0\n' in p.read_text()
assert 'Built Saqr web assets at' in (audit/'web-build.log').read_text()
manifest=json.loads((out/'source-hashes.json').read_text());assert len(manifest)==1000
release=Path(json.loads((audit/'release.json').read_text())['path'])
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in manifest.items())
assert all(hashlib.sha256((release/p).read_bytes()).hexdigest()==h for p,h in manifest.items())
locks=json.loads((audit/'protected_locks.json').read_text());assert sum(x['checked'] for x in locks)==89 and all(x['checked']==x['matched'] for x in locks)
assert '171 passed' in (audit/'release-tests.log').read_text()
assert json.loads((out/'browser-verification.json').read_text())['status']=='passed'
assert json.loads((g/'PLAN_RECHECK.json').read_text())['all_regression_references_present']==477
result={'status':'passed','backend':counts,'backend_files':197,'exact_collection_ids':3309,'web_passed':1085,'web_syntax':'passed','web_build':'passed','protected_hashes':89,'tested_files_match_candidate_and_release':1000,'release_targeted_tests_passed':171,'new_regressions':42,'external_provider_calls':0,'initial_failures':'Currency probes and16 regressions failed before repair. New later-upload regression failed409 before repair. Initial complete run saw stale dist while build ran; superseded run predated later-upload repair. Final build completed before this sealed complete run. Exact historical configuration inputs were retained to repair dated hash audits without rewriting their expectations. An initial release command used a nonexistent unit-role test path; corrected integration path ran171 tests. All original logs retained.','boundaries':'Authored offline language output, closed private inspection, no new SOW inference or independent quality evidence.'}
(out/'software-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

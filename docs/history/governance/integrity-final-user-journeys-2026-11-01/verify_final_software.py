from pathlib import Path
from collections import Counter
import hashlib,json,xml.etree.ElementTree as ET
root=Path('/Users/moe/.codex/worktrees/saqr-e2e-contract-audit');out=Path(__file__).parent;g=root/'docs/history/governance/integrity-final-user-journeys-2026-11-01';audit=Path('/Users/moe/.codex/private-saqr/upgrades/integrity-r6-2026-11-01')
assert json.loads((out/'backend-exits.json').read_text())==[0,0,0,0]
nodes=json.loads((out/'backend-collection.json').read_text());groups=json.loads((out/'backend-shards.json').read_text());assigned=[f for group in groups['groups'] for f in group]
assert len(nodes)==len(set(nodes))==3267
assert len(assigned)==len(set(assigned))==196
assert set(assigned)=={str(p) for p in (root/'tests').rglob('test_*.py')}
counts=dict(tests=0,passed=0,skipped=0,failed=0,errors=0)
for i,group in enumerate(groups['groups'],1):
 cases=list(ET.parse(out/f'backend-shard-{i}.xml').iter('testcase'))
 expected=Counter(n.rsplit('::',1)[1] for n in nodes if str(root/'tests'/n.split('::',1)[0]) in group)
 assert expected==Counter(c.get('name') for c in cases)
 for c in cases:
  counts['tests']+=1
  if c.find('failure') is not None:counts['failed']+=1
  elif c.find('error') is not None:counts['errors']+=1
  elif c.find('skipped') is not None:counts['skipped']+=1
  else:counts['passed']+=1
assert counts==dict(tests=3267,passed=3265,skipped=2,failed=0,errors=0),counts
assert '# pass 1085\n' in (out/'web-test-final.log').read_text() and '# fail 0\n' in (out/'web-test-final.log').read_text()
assert 'Built Saqr web assets at' in (out/'web-build.log').read_text()
manifest=json.loads((g/'source-hashes.json').read_text());assert len(manifest)==999
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in manifest.items())
release=Path(json.loads((audit/'release.json').read_text())['path']);assert all(hashlib.sha256((release/p).read_bytes()).hexdigest()==h for p,h in manifest.items())
locks=json.loads((audit/'protected_locks.json').read_text());assert sum(x['checked'] for x in locks)==89 and all(x['checked']==x['matched'] for x in locks)
fixture=json.loads((out/'fixture-restart.json').read_text());assert fixture['status']=='passed' and fixture['changed_tables']==[] and fixture['original_rows']==654
assert 'Quotation v2 · 200 units' in (out/'17-historical-after.txt').read_text()
assert 'proposal omitted saved facts' in (out/'13-rejected-incomplete-brief.txt').read_text()
assert 'Requirements confirmed · v2' in (out/'15-brief-confirmed.txt').read_text()
assert '1 / 1' in (out/'08-revised-incomplete.txt').read_text()
assert '0 / 1' in (out/'08-revised-incomplete.txt').read_text()
result={'status':'passed','backend':counts,'backend_files':196,'exact_collection_ids':3267,'web_passed':1085,'web_syntax':'passed','web_build':'passed','protected_hashes':89,'tested_files_match_candidate_and_release':999,'fixture_restart':fixture,'new_regressions':2,'external_provider_calls':0,'initial_failures':'Both new regressions failed before fix; six dated preservation tests failed until their exact native-actor predecessor input was retained. Original logs preserved.','limitations':'Authored offline language outputs; actual private SOW is not rerun; independent quality/research/production acceptance remains outstanding.'}
(out/'software-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

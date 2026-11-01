from collections import Counter
from pathlib import Path
import hashlib,json,re,xml.etree.ElementTree as ET

root=Path('/Users/moe/.codex/worktrees/saqr-e2e-contract-audit');out=Path(__file__).parent
assert json.loads((out/'backend-exits.json').read_text())==[0,0,0,0]
nodes=json.loads((out/'backend-collection.json').read_text());groups=json.loads((out/'backend-shards.json').read_text())
assert len(nodes)==len(set(nodes))
assigned=[p for group in groups['groups'] for p in group]
assert len(assigned)==len(set(assigned))==groups['files']
assert set(assigned)=={str(p) for p in (root/'tests').rglob('test_*.py')}
counts=dict(tests=0,passed=0,skipped=0,failed=0,errors=0);skips=[]
for i,group in enumerate(groups['groups'],1):
    cases=list(ET.parse(out/f'backend-shard-{i}.xml').iter('testcase'))
    expected=Counter(n.rsplit('::',1)[1] for n in nodes if str(root/'tests'/n.split('::',1)[0]) in group)
    actual=Counter(c.get('name') for c in cases)
    assert expected==actual,(i,actual-expected,expected-actual)
    for case in cases:
        counts['tests']+=1
        if case.find('failure') is not None:counts['failed']+=1
        elif case.find('error') is not None:counts['errors']+=1
        elif case.find('skipped') is not None:
            counts['skipped']+=1;skips.append(dict(test=case.get('name'),reason=case.find('skipped').get('message')))
        else:counts['passed']+=1
assert counts['tests']==len(nodes) and counts['failed']==counts['errors']==0
web=(out/'web-test.log').read_text();assert '# pass 1083\n' in web and '# fail 0\n' in web
assert json.loads((out/'web-exits.json').read_text())=={'check':0,'test':0,'build':0}
assert 'Built Saqr web assets at '+str(root/'web/dist') in (out/'web-build.log').read_text()
manifest=json.loads((out/'source-hashes.json').read_text())
assert all(hashlib.sha256((root/p).read_bytes()).hexdigest()==value for p,value in manifest.items())
locks=json.loads((out/'protected_locks.json').read_text());assert all(x['checked']==x['matched'] for x in locks)
browser=json.loads((out/'browser-verification.json').read_text());assert browser['status']=='passed'
journeys=list(ET.parse(out/'journeys-final.xml').iter('testcase'))
assert len(journeys)==39 and all(c.find('failure') is None and c.find('error') is None for c in journeys)
result=dict(status='passed',backend={**counts,'collected_files':groups['files'],'unique_collected_ids':len(nodes),'complete_collection_matches_each_file_group_and_test_name':True,'skips':skips},
    web={'tests':1083,'passed':1083,'failed':0,'syntax':'passed','build':'passed'},new_backend_cases=39,new_web_cases=1,
    protected_hashes=sum(x['checked'] for x in locks),source_test_hashes=len(manifest),browser='passed; API-seeded uploads/analyses, actual UI review/record/amend/compare, real fixture restart',
    provider_calls=0,initial_failures='Retained externally; five old native quotation setups now use current actors. Final complete suite rerun after response-read boundary and header changes; no suppressed failures.',
    limitations='Authored fixtures and software tests do not establish independent research quality, full SOW completion, target-host capacity, faculty acceptance or universal prose correctness.')
(out/'software-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))

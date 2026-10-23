"""Keep dated tests on exact historical snapshots; bind current tests to v2.4."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
GOV='docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/'
PRIOR='docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/'
for name in ['ai-project-copy','settings-experience','integration-repairs']:
    p=ROOT/'web/tests'/(name+'.test.js');s=p.read_text().replace('SAQR_MASTER_PROPOSAL_V2_3_2026-10-20','SAQR_MASTER_PROPOSAL_V2_4_2026-10-20')
    if name=='ai-project-copy':s=s.replace("referenceVersion,'2.3'","referenceVersion,'2.4'").replace('/Reference 2.3/','/Reference 2.4/').replace('reference-v2.3/SOURCE_LOCK.json','reference-v2.4/SOURCE_LOCK.json')
    p.write_text(s)
for name in ['ai-project-copy','command-refinement','project-body-layout','course-tab-revision','project-consolidation']:
    p=ROOT/'web/tests'/(name+'.test.js');lines=p.read_text().splitlines(True);out=[]
    for line in lines:
        out.append(line)
        if PRIOR in line and 'Object.assign' in line:out.append(line.replace(PRIOR,GOV))
    assert len(out)>len(lines),name
    p.write_text(''.join(out).replace('/AI in Production · Master v2.3 · Not submitted/','/AI in Production · Master v2.4 · Not submitted/'))
p=ROOT/'web/tests/master-v2.1-adoption.test.js';s=p.read_text()
needle="  assert.equal(latest.baseline_sha256,review.baseline_sha256);"
assert needle in s
s=s.replace(needle,needle+"\n  const editorial=json('"+GOV+"SNAPSHOT_SUCCESSORS.json');\n  assert.equal(editorial.baseline_sha256,review.baseline_sha256);")
s=s.replace('...latest.successors,...benchmark.successors','...latest.successors,...editorial.successors,...benchmark.successors')
p.write_text(s)
# v2.3 is an immutable historical adoption. Its UI/Settings/review assertions use
# the exact pre-v2.4 snapshots rather than weakening expectations to match a new UI.
p=ROOT/'web/tests/master-v2.3-adoption.test.js';s=p.read_text()
needle="const gov=new URL('"+PRIOR+"',root);";assert needle in s
s=s.replace(needle,needle+"\nconst successor=new URL('"+GOV+"',root);")
needle=":read(n,app),context);";assert needle in s
s=s.replace(needle, ":[ 'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js' ].includes(n)?read('before/web/src/ai-project/'+n,successor):read(n,app),context);")
s=s.replace("  assert.equal(read('web/src/settings-definition.js'),expected);","  assert.equal(read('before/web/src/settings-definition.js',successor),expected);")
s=s.replace("now=json(f+'exact-feedback-comparison.json');","now=json('before/'+f+'exact-feedback-comparison.json',successor);")
s=s.replace("const html=read(f+'index.html'),previous=", "const html=read('before/'+f+'index.html',successor),previous=")
s=s.replace("'v2.3 current reader contains", "'preserved v2.3 reader contains")
s=s.replace("'all eight professor After excerpts use v2.3", "'dated professor After excerpts use v2.3")
p.write_text(s)
print('Current version/copy assertions and exact historical snapshot chains updated.')

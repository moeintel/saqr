"""Register exact approved successors; retain dated tests against preserved versions."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
GOV='docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/'
PRIOR='docs/governance/implementation/master-v2.2-clarifications-2026-10-20/'
def change(name,before,after):
    p=ROOT/name;s=p.read_text();assert before in s,(name,before[:100]);p.write_text(s.replace(before,after))
for name in ['web/tests/ai-project-copy.test.js','web/tests/settings-experience.test.js','web/tests/integration-repairs.test.js']:
    p=ROOT/name;s=p.read_text().replace('SAQR_MASTER_PROPOSAL_V2_2_2026-10-20','SAQR_MASTER_PROPOSAL_V2_3_2026-10-20')
    if name.endswith('ai-project-copy.test.js'):
        s=s.replace("referenceVersion,'2.2'","referenceVersion,'2.3'").replace('/Reference 2.2/','/Reference 2.3/').replace('reference-v2.2/SOURCE_LOCK.json','reference-v2.3/SOURCE_LOCK.json')
    p.write_text(s)
for name in ['web/tests/ai-project-copy.test.js','web/tests/command-refinement.test.js','web/tests/project-body-layout.test.js','web/tests/course-tab-revision.test.js']:
    p=ROOT/name;lines=p.read_text().splitlines(True);added=[]
    for line in lines:
        added.append(line)
        if PRIOR in line and ('Object.assign' in line):
            added.append(line.replace(PRIOR,GOV))
    assert len(added)>len(lines),name
    p.write_text(''.join(added))
p=ROOT/'web/tests/master-v2.1-adoption.test.js';s=p.read_text()
needle="  assert.equal(revision.baseline_sha256,review.baseline_sha256);"
assert needle in s
s=s.replace(needle,needle+"\n  const latest=json('"+GOV+"SNAPSHOT_SUCCESSORS.json');\n  assert.equal(latest.baseline_sha256,review.baseline_sha256);")
s=s.replace('...navigation.successors,...revision.successors}','...navigation.successors,...revision.successors,...latest.successors}')
p.write_text(s)
p=ROOT/'web/tests/project-consolidation.test.js';s=p.read_text().replace('/AI in Production · Master v2.2 · Not submitted/','/AI in Production · Master v2.3 · Not submitted/')
needle="  const approved=JSON.parse(read('"+PRIOR+"APPROVED_CHANGED_FILES.json'));"
assert needle in s
s=s.replace(needle,needle+"\n  Object.assign(approved,JSON.parse(read('"+GOV+"APPROVED_CHANGED_FILES.json')));")
p.write_text(s)

# v2.2 assertions remain exact for that dated source and its captured reader/UI.
p=ROOT/'web/tests/master-v2.2-adoption.test.js';s=p.read_text()
needle="const gov=new URL('"+PRIOR+"',root);"
s=s.replace(needle,needle+"\nconst successor=new URL('"+GOV+"',root);")
s=s.replace(":read(name,app),context);", ":[\n      'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js'\n    ].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app),context);")
s=s.replace("  assert.equal(read('web/src/settings-definition.js'),expected);","  assert.equal(read('before/web/src/settings-definition.js',successor),expected);")
s=s.replace("current=json(folder+'exact-feedback-comparison.json');", "current=json('before/'+folder+'exact-feedback-comparison.json',successor);")
s=s.replace("  const html=read(folder+'index.html');", "  const html=read('before/'+folder+'index.html',successor);")
s=s.replace("  for(const manifest of ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']){", "  const latest=json('APPROVED_CHANGED_FILES.json',successor);\n  for(const manifest of ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']){")
s=s.replace("))),digest,path);", "))),latest[path]||digest,path);")
s=s.replace("'active reader and all thirteen sections use exactly the approved HTML fragments'", "'preserved v2.2 reader and all thirteen sections use exactly the approved HTML fragments'")
s=s.replace("'professor review retains all original Before excerpts and uses current exact After wording'", "'dated v2.2 professor review retains original Before and exact v2.2 After wording'")
p.write_text(s)
print('Current assertions and exact successor chains updated; historical expectations preserved.')

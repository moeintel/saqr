"""Bind current copies to v2.5 while preserving historical assertions on exact snapshots."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
OLD_GOV='docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/'
NEW_GOV='docs/governance/implementation/master-v2.5-simple-example-2026-10-20/'
for name in ['ai-project-copy','settings-experience','integration-repairs']:
 p=ROOT/'web/tests'/(name+'.test.js');s=p.read_text().replace('SAQR_MASTER_PROPOSAL_V2_4_2026-10-20','SAQR_MASTER_PROPOSAL_V2_5_2026-10-20')
 if name=='ai-project-copy':s=s.replace("referenceVersion,'2.4'","referenceVersion,'2.5'").replace('/Reference 2.4/','/Reference 2.5/').replace('reference-v2.4/SOURCE_LOCK.json','reference-v2.5/SOURCE_LOCK.json')
 p.write_text(s)
for name in ['ai-project-copy','command-refinement','project-body-layout','course-tab-revision','project-consolidation']:
 p=ROOT/'web/tests'/(name+'.test.js');lines=p.read_text().splitlines(True);out=[]
 for line in lines:
  out.append(line)
  if OLD_GOV in line and 'Object.assign' in line:out.append(line.replace(OLD_GOV,NEW_GOV))
 assert len(out)>len(lines),name
 p.write_text(''.join(out).replace('/AI in Production · Master v2.4 · Not submitted/','/AI in Production · Master v2.5 · Not submitted/'))
p=ROOT/'web/tests/master-v2.1-adoption.test.js';s=p.read_text();needle='  assert.equal(editorial.baseline_sha256,review.baseline_sha256);';assert needle in s
s=s.replace(needle,needle+"\n  const simpleExample=json('"+NEW_GOV+"SNAPSHOT_SUCCESSORS.json');\n  assert.equal(simpleExample.baseline_sha256,review.baseline_sha256);")
s=s.replace('...editorial.successors,...benchmark.successors','...editorial.successors,...simpleExample.successors,...benchmark.successors');p.write_text(s)
# Build current v2.5 coverage from the existing adoption checks, then freeze v2.4's reader checks.
p=ROOT/'web/tests/master-v2.4-adoption.test.js';old=p.read_text();s=old.replace(OLD_GOV,NEW_GOV).replace('reference-v2.4/SOURCE_LOCK.json','reference-v2.5/SOURCE_LOCK.json')
a=s.index("test('active v2.4");b=s.index("test('the active reader",a)
s=s[:a]+'''test('v2.5 is exactly the approved two-paragraph example and cover changes',()=>{
  const folder='docs/reviews/2026-10-20-simple-commencement-example/';
  const approval=json(folder+'changes.json'),source=read(lock.canonicalPath);
  assert.equal(source,read(folder+'proposed-master-v2.5.md'));
  assert.equal(hash(source),approval.proposedSha256);assert.equal(hash(source),lock.canonicalSha256);
  let expected=read(approval.sourcePath);
  assert.equal(hash(expected),approval.sourceSha256);
  assert.equal(approval.bodyReplacements.length,2);assert.equal(approval.metadataEdits.length,2);
  for(const c of [...approval.bodyReplacements,...approval.metadataEdits]){
    assert.equal(expected.split(c.before).length,2);expected=expected.replace(c.before,c.after);
  }
  assert.equal(source,expected,'all remaining Master wording is preserved');
  for(const name of ['changes.json','scope.json','proposed-master-v2.5.md','master-v2.4-to-proposed-v2.5.diff'])assert.equal(read(folder+name),read('before/'+folder+name,gov),name);
});

'''+s[b:]
s=s.replace('data-master-version="2.4"','data-master-version="2.5"').replace('Master v2.4 · Not submitted','Master v2.5 · Not submitted').replace("afterProvenance.version,'2.4'","afterProvenance.version,'2.5'")
s=s.replace("['2.3','2.2','2.1','2.0','1.10']","['2.4','2.3','2.2','2.1','2.0','1.10']")
s=s.replace("test('v2.3 source, reader", "test('v2.4 source, reader").replace("'docs/reference/archive/v2.3/SOURCE_LOCK.json'","'docs/reference/archive/v2.4/SOURCE_LOCK.json'")
s=s.replace("const start=oldHtml.indexOf('<h2>Thirteen replacements applied in Master v2.3</h2>')", "const start=oldHtml.indexOf('<h2>Full editorial rewrite applied in Master v2.4</h2>')")
s+='''
test('the readiness review uses exact v2.5 excerpts and retains every prior judgement',()=>{
  const folder='docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/';
  const before=json('before/'+folder+'review.json',gov),after=json(folder+'review.json'),source=read(lock.canonicalPath),html=read(folder+'index.html');
  assert.equal(after.activeMaster.sha256,lock.canonicalSha256);
  for(const [i,r] of after.rows.entries()){
    for(const key of ['professorComment','beforeHtml','beforeTextSha256','judgement','beforeMeeting','later','gate'])same(r[key],before.rows[i][key],key);
    for(const e of r.afterExcerpts){assert.ok(source.includes(e.markdown));assert.equal(e.sourceSha256,lock.canonicalSha256);}
    assert.ok(html.includes(r.afterHtml));
  }
  const audit=json('docs/reviews/2026-10-19-ai-in-production-revision/consistency-audit.json');
  assert.equal(audit.comments[0].status,'Buyer evidence pending');
  assert.ok(audit.comments[0].provides.includes(json('docs/reviews/2026-10-20-simple-commencement-example/changes.json').professorResponse.after));
});
'''
(ROOT/'web/tests/master-v2.5-adoption.test.js').write_text(s)
s=old;needle="const gov=new URL('"+OLD_GOV+"',root);";assert needle in s;s=s.replace(needle,needle+"\nconst successor=new URL('"+NEW_GOV+"',root);")
needle=":read(name,app),c);";assert needle in s;s=s.replace(needle, ":[ 'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js' ].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app),c);")
s=s.replace("assert.equal(read('web/src/settings-definition.js'),beforeSettings", "assert.equal(read('before/web/src/settings-definition.js',successor),beforeSettings")
s=s.replace("current=json(folder+'exact-feedback-comparison.json');","current=json('before/'+folder+'exact-feedback-comparison.json',successor);")
s=s.replace("const html=read(folder+'index.html'),oldHtml=", "const html=read('before/'+folder+'index.html',successor),oldHtml=")
s=s.replace("test('the active reader", "test('the preserved v2.4 reader").replace("test('all eight professor After", "test('preserved v2.4 professor After")
p.write_text(s)
print('Current assertions updated; archived v2.4 assertions retain exact snapshot semantics.')

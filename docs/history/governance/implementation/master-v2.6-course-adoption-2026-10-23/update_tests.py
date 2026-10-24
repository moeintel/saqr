"""Sync current-version assertions; preserve v2.5 checks on exact before snapshots."""
from pathlib import Path
import hashlib,json,shutil
GOV=Path(__file__).resolve().parent;ROOT=GOV.parents[3]
OLD_GOV='docs/governance/implementation/master-v2.5-simple-example-2026-10-20/'
NEW_GOV='docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['ai-project-copy','settings-experience','integration-repairs']:
    path=ROOT/'web/tests'/(name+'.test.js');text=path.read_text().replace('SAQR_MASTER_PROPOSAL_V2_5_2026-10-20','SAQR_MASTER_PROPOSAL_V2_6_2026-10-23')
    if name=='ai-project-copy':text=text.replace("referenceVersion,'2.5'","referenceVersion,'2.6'").replace('/Reference 2.5/','/Reference 2.6/').replace('reference-v2.5/SOURCE_LOCK.json','reference-v2.6/SOURCE_LOCK.json')
    path.write_text(text)
for name in ['ai-project-copy','command-refinement','project-body-layout','course-tab-revision','project-consolidation']:
    path=ROOT/'web/tests'/(name+'.test.js');lines=path.read_text().splitlines(True);out=[]
    for line in lines:
        out.append(line)
        if OLD_GOV in line and 'Object.assign' in line:out.append(line.replace(OLD_GOV,NEW_GOV))
    assert len(out)>len(lines),name
    path.write_text(''.join(out).replace('/AI in Production · Master v2.5 · Not submitted/','/AI in Production · Master v2.6 · Not submitted/'))
path=ROOT/'web/tests/master-v2.1-adoption.test.js';text=path.read_text();needle='  assert.equal(simpleExample.baseline_sha256,review.baseline_sha256);';assert needle in text
text=text.replace(needle,needle+"\n  const courseAdoption=json('"+NEW_GOV+"SNAPSHOT_SUCCESSORS.json');\n  assert.equal(courseAdoption.baseline_sha256,review.baseline_sha256);")
text=text.replace('...simpleExample.successors,...benchmark.successors','...simpleExample.successors,...courseAdoption.successors,...benchmark.successors');path.write_text(text)

# The v2.5 suite remains a historical contract; v2.6 has separate active-reader tests.
path=ROOT/'web/tests/master-v2.5-adoption.test.js';text=path.read_text();needle="const gov=new URL('"+OLD_GOV+"',root);";assert needle in text
text=text.replace(needle,needle+"\nconst successor=new URL('"+NEW_GOV+"',root);")
needle=":read(name,app),c);";assert needle in text
text=text.replace(needle,":[ 'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js' ].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app),c);")
text=text.replace("assert.equal(read('web/src/settings-definition.js'),beforeSettings","assert.equal(read('before/web/src/settings-definition.js',successor),beforeSettings")
text=text.replace("current=json(folder+'exact-feedback-comparison.json');","current=json('before/'+folder+'exact-feedback-comparison.json',successor);")
text=text.replace("const html=read(folder+'index.html'),oldHtml=","const html=read('before/'+folder+'index.html',successor),oldHtml=")
text=text.replace("after=json(folder+'review.json'),source=read(lock.canonicalPath),html=read(folder+'index.html');","after=json('before/'+folder+'review.json',successor),source=read(lock.canonicalPath),html=read('before/'+folder+'index.html',successor);")
text=text.replace("test('the active reader","test('the preserved v2.5 reader").replace("test('all eight professor After","test('preserved v2.5 professor After")
path.write_text(text)

# One exact approved successor entry extends the shared preservation checker.
path=ROOT/'web/tests/helpers/local-login-successor.js';before=path.read_text()
backup=GOV/'before/web/tests/helpers/local-login-successor.js';backup.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,backup)
baseline=json.loads((GOV/'BEFORE.json').read_text());baseline[str(path.relative_to(ROOT))]=sha(path);(GOV/'BEFORE.json').write_text(json.dumps(baseline,indent=2)+'\n')
text=before
marker='export function localLoginExpected(path,previous) {';assert marker in text
declaration="""const masterCourseGov=new URL('../../../docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/',import.meta.url);
const masterCourse=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',masterCourseGov),'utf8'));
assert.equal(createHash('sha256').update(readFileSync(new URL('APPROVED_SCOPE.json',masterCourseGov))).digest('hex'),masterCourse.approval_sha256);
"""
text=text.replace(marker,declaration+marker+"\n  // An active-copy manifest can already name this exact approved successor.\n  if(masterCourse.successors[path]?.after===previous)return previous;",1)
needle="['Declared IFM draft records',draftRecords]";assert needle in text
text=text.replace(needle,needle+",['Approved Master v2.6 course adoption',masterCourse]",1)
path.write_text(text)
record=json.loads((GOV/'APPROVED_SCOPE.json').read_text());record['necessaryTestSynchronization']='One exact-hash successor entry in the shared preservation checker; current-version assertions synchronized, historical v2.5 reader assertions bound to exact before snapshots. No runtime behavior or prior approval chain removed.';(GOV/'APPROVED_SCOPE.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
(GOV/'NECESSARY_TEST_SYNC.json').write_text(json.dumps(dict(reason='Required preservation assertions must recognize only the exact approved document successors; existing implementation history checks remain.',path=str(path.relative_to(ROOT)),before=hashlib.sha256(before.encode()).hexdigest(),after=sha(path),runtimeChange=False),indent=2)+'\n')
print('Current assertions synchronized; v2.5 reader tests use preserved snapshots; exact document successor checks extended.')

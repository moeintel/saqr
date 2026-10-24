"""Synchronize exact active/historical proposal checks for the approved successor."""
from pathlib import Path
import json

G=Path(__file__).resolve().parent
R=G.parents[3]
assert json.loads((G/"APPROVAL.json").read_text())["userAnswer"]=="Ok"
def edit(path, before, after):
    p=R/path
    text=p.read_text()
    assert text.count(before)==1,(path,before[:100])
    p.write_text(text.replace(before,after))
govpath="docs/governance/implementation/production-v2.6-alignment-2026-10-23/"

# Keep historical section assertions, and verify the new review by its own provenance.
p="web/tests/course-tab-revision.test.js"
edit(p,"function loadWorkspace(workspace=read('project-workspace.js',app),catalogSource=read('project-data.js',app)){",
     "function loadWorkspace(workspace=read('project-workspace.js',app),catalogSource=read('project-data.js',app),productionSource=read('sourcing-production-data.js',app)){")
edit(p,"vm.runInContext(read('sourcing-production-data.js',app),context);","vm.runInContext(productionSource,context);")
edit(p,"const review=read('docs/reviews/2026-10-19-ai-in-production-revision/index.html');","const review=read(canonical.sourceReview);")
edit(p,"const body=match[0].replace(/^<section[^>]*>\\s*<div class=\"section-title\">[\\s\\S]*?<\\/div>/,'').replace(/<\\/section>$/,'');",
     "const body=match[0].replace(/^<section[^>]*>\\s*(?:<div class=\"section-title\">[\\s\\S]*?<\\/div>|<p class=\"eyebrow\">[\\s\\S]*?<\\/p><h2>[\\s\\S]*?<\\/h2>)/,'').replace(/<\\/section>$/,'');")
with (R/p).open("a") as f:
    f.write(r"""
test('the previous eleven-section course draft remains tied to its exact original review',()=>{
  const canonical=JSON.parse(read('PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',app));
  const article=read('docs/reviews/2026-10-19-ai-in-production-revision/index.html').match(/<article\b[\s\S]*?<\/article>/)[0];
  assert.equal(hash(article),canonical.sourceReviewArticleSha256);
  const sections=[...article.matchAll(/<section class="proposal-section" id="section-(\d+)"[\s\S]*?<\/section>/g)];
  assert.equal(sections.length,11);
  for(const [index,match] of sections.entries()){
    const body=match[0].replace(/^<section[^>]*>\s*<div class="section-title">[\s\S]*?<\/div>/,'').replace(/<\/section>$/,'');
    assert.equal(plain(canonical.sections[index].html),plain(body),'Historical section '+(index+1));
  }
});
""")

p="web/tests/project-consolidation.test.js"
edit(p,"function load(before=false){","const alignment=new URL('"+govpath+"',root);\nfunction load(before=false,atConsolidation=false){")
edit(p,"for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(read(name,app),context);",
     "for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(atConsolidation&&name==='sourcing-production-data.js'?read('before/web/src/ai-project/'+name,alignment):read(name,app),context);")
edit(p,"vm.runInContext(before?read('before/web/src/ai-project/project-workspace.js',record):read('project-workspace.js',app),context);",
     "vm.runInContext(before?read('before/web/src/ai-project/project-workspace.js',record):atConsolidation?read('before/web/src/ai-project/project-workspace.js',alignment):read('project-workspace.js',app),context);")
edit(p,"assert.match(historical,/Historical course draft · archived 20 October 2026/);",
     "assert.match(historical,/Course companion aligned to Master v2.6/);\n  assert.match(historical,/Read the preserved earlier course draft/);")
edit(p,"const before=load(true),current=load();","const before=load(true,true),current=load(false,true);")
edit(p,"const expected=copy==='course-reader.json'?read('before/'+source,new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/',root)):read(source);",
     "const changed=JSON.parse(read('APPROVED_SUCCESSORS.json',alignment)).successors;\n    const expected=copy==='course-reader.json'?read('before/'+source,new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/',root)):changed[source]?read('before/'+source,alignment):read(source);")

p="web/tests/master-v2.6-adoption.test.js"
edit(p,"function load(before=false){",
     "const alignment=new URL('"+govpath+"',root);\nfunction alignmentExpected(path,previous){\n  const entry=json('APPROVED_SUCCESSORS.json',alignment).successors[path];\n  if(!entry)return previous;\n  assert.equal(entry.before,previous,path+' approved companion predecessor');\n  return entry.after;\n}\nfunction load(before=false,atAdoption=false){")
edit(p,"vm.runInContext(before&&name!=='sourcing-reference-appendix.js'?read('before/web/src/ai-project/'+name,gov):read(name,app),context);",
     "vm.runInContext(before&&name!=='sourcing-reference-appendix.js'?read('before/web/src/ai-project/'+name,gov):atAdoption&&['sourcing-production-data.js','project-workspace.js'].includes(name)?read('before/web/src/ai-project/'+name,alignment):read(name,app),context);")
edit(p,"const prior=load(true),current=load();","const prior=load(true),current=load(false,true);")
edit(p,"assert.equal(read(checklist).split('\\n').slice(1).join('\\n'),read('before/'+checklist,gov).split('\\n').slice(1).join('\\n'));",
     "assert.equal(read('before/'+checklist,alignment).split('\\n').slice(1).join('\\n'),read('before/'+checklist,gov).split('\\n').slice(1).join('\\n'));")
edit(p,"assert.equal(hash(readFileSync(new URL(path,root))),recorded?.after||digest,path);",
     "assert.equal(hash(readFileSync(new URL(path,root))),alignmentExpected(path,recorded?.after||digest),path);")
edit(p,"assert.equal(hash(read(path)),entry.currentSha256);",
     "assert.equal(hash(read(path)),alignmentExpected(path,entry.currentSha256));")

# Exact active-copy manifests retain the complete chronological predecessor list.
for path, variable in [
    ("web/tests/course-tab-revision.test.js","adopted"),
    ("web/tests/project-consolidation.test.js","approved"),
    ("web/tests/project-body-layout.test.js","adopted"),
    ("web/tests/ai-project-copy.test.js","approved.files"),
    ("web/tests/command-refinement.test.js","adopted.files"),
]:
    text=(R/path).read_text()
    line=next(l for l in text.splitlines() if "Object.assign("+variable in l and "master-v2.6-course-adoption-2026-10-23/" in l)
    new=line.replace("master-v2.6-course-adoption-2026-10-23/","production-v2.6-alignment-2026-10-23/")
    edit(path,line,line+"\n"+new)

p="web/tests/helpers/local-login-successor.js"
edit(p,"export function localLoginExpected(path, previous) {",
     "const productionAlignmentGov=new URL('../../../"+govpath+"',import.meta.url);\nconst productionAlignment=JSON.parse(readFileSync(new URL('APPROVED_SUCCESSORS.json',productionAlignmentGov),'utf8'));\nassert.equal(createHash('sha256').update(readFileSync(new URL('APPROVAL.json',productionAlignmentGov))).digest('hex'),productionAlignment.approval_sha256);\nexport function localLoginExpected(path, previous) {")
edit(p,"if(masterCourse.successors[path]?.after===previous)return previous;",
     "if(productionAlignment.successors[path]?.after===previous)return previous;\n  if(masterCourse.successors[path]?.after===previous){\n    const next=productionAlignment.successors[path];\n    if(!next)return previous;\n    assert.equal(next.before,previous,path+' Production companion approved predecessor');\n    assert.match(next.after,/^[a-f0-9]{64}$/);assert.ok(next.reason?.trim());return next.after;\n  }")
edit(p,"['Approved Master v2.6 course adoption',masterCourse]]){",
     "['Approved Master v2.6 course adoption',masterCourse],['Approved v2.6 Production companion',productionAlignment]]){")
print("Synchronized seven historical/active-source test files; original assertions retained against their dated sources.")

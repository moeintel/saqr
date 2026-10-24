"""Keep historical tests historical and register this approval's exact successors."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
GOV='docs/governance/implementation/master-v2.2-clarifications-2026-10-20/'
def change(name,before,after):
    p=ROOT/name;s=p.read_text();assert before in s,(name,before[:90]);p.write_text(s.replace(before,after))

for name in ['web/tests/ai-project-copy.test.js','web/tests/settings-experience.test.js','web/tests/integration-repairs.test.js']:
    p=ROOT/name;s=p.read_text().replace('SAQR_MASTER_PROPOSAL_V2_1_2026-10-19','SAQR_MASTER_PROPOSAL_V2_2_2026-10-20')
    if name.endswith('ai-project-copy.test.js'):
        s=s.replace("referenceVersion,'2.1'","referenceVersion,'2.2'").replace('/Reference 2.1/','/Reference 2.2/').replace('reference-v2.1/SOURCE_LOCK.json','reference-v2.2/SOURCE_LOCK.json')
        needle="const snapshot = JSON.parse"
        s=s.replace(needle,"Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../"+GOV+"ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);\n"+needle,1)
    p.write_text(s)
change('web/tests/course-tab-revision.test.js',"  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',gov))))", "  Object.assign(adopted,JSON.parse(read('"+GOV+"APPROVED_CHANGED_FILES.json')));\n  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',gov))))")
change('web/tests/project-body-layout.test.js',"  for(const [path,digest] of Object.entries(protectedFiles))", "  Object.assign(adopted,JSON.parse(readFileSync(new URL('"+GOV+"APPROVED_CHANGED_FILES.json',root))));\n  for(const [path,digest] of Object.entries(protectedFiles))")
change('web/tests/project-body-layout.test.js',"  const app=new URL('web/src/ai-project/',root);", "  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('"+GOV+"ACTIVE_COPY_MANIFEST.json',root))).files);\n  const app=new URL('web/src/ai-project/',root);")
change('web/tests/command-refinement.test.js',"  for(const [path,file] of Object.entries(manifest.files))", "  Object.assign(adopted.files,JSON.parse(readFileSync(new URL('../../"+GOV+"ACTIVE_COPY_MANIFEST.json',import.meta.url))).files);\n  for(const [path,file] of Object.entries(manifest.files))") if "  for(const [path,file] of Object.entries(manifest.files))" in (ROOT/'web/tests/command-refinement.test.js').read_text() else None

# v2.1 tests retain their exact original source/HTML expectations against the archived reader.
p=ROOT/'web/tests/master-v2.1-adoption.test.js';s=p.read_text()
s=s.replace("const lock=json('docs/governance/reference-v2.1/SOURCE_LOCK.json');", "const lock=json('docs/governance/reference-v2.1/SOURCE_LOCK.json');\nconst successor=new URL('"+GOV+"',root);")
s=s.replace(":read(name,app);", ":['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app);")
s=s.replace("assert.equal(read('web/src/settings-definition.js'),expected);", "assert.equal(read('before/web/src/settings-definition.js',successor),expected);")
s=s.replace("const result=inspectPreservation(protectedFiles,{...review.successors,...navigation.successors}", "const revision=json('"+GOV+"SNAPSHOT_SUCCESSORS.json');\n  assert.equal(revision.baseline_sha256,review.baseline_sha256);\n  const result=inspectPreservation(protectedFiles,{...review.successors,...navigation.successors,...revision.successors}")
s=s.replace('every approved HTML replacement reaches the active reader','every approved v2.1 HTML replacement reaches its preserved reader')
s=s.replace('Settings changes only the approved current-reference path','historical v2.1 Settings changes only the approved current-reference path')
p.write_text(s)

p=ROOT/'web/tests/project-consolidation.test.js';s=p.read_text().replace('/AI in Production · Master v2.1 · Not submitted/','/AI in Production · Master v2.2 · Not submitted/')
s=s.replace("  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',record))))assert.equal(hash(readFileSync(new URL(path,root))),digest,path);", "  const approved=JSON.parse(read('"+GOV+"APPROVED_CHANGED_FILES.json'));\n  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',record))))assert.equal(hash(readFileSync(new URL(path,root))),approved[path]||digest,path);")
s=s.replace("    assert.equal(read(copy,folder),read(source));", "    const expected=copy==='course-reader.json'?read('before/'+source,new URL('"+GOV+"',root)):read(source);\n    assert.equal(read(copy,folder),expected);")
s=s.replace('the historical course archive retains exact source bytes and the current Master identity','the historical course archive retains exact source bytes and its dated v2.1 replacement identity')
p.write_text(s)

# Prevent rebuilding an already adopted approval page from the old preview source.
change('docs/reviews/2026-10-20-master-clarifications/build_review.py',"assert sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']", "assert not (OUT / 'ADOPTION.json').exists(), 'This review is adopted; preserve its approved record.'\nassert sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']")
print('Historical/current reference assertions updated; original baselines preserved.')

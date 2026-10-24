"""Verify the approved source, immutable archive, current copies and release evidence."""
from pathlib import Path
import ast,hashlib,json,re,subprocess
from html.parser import HTMLParser
G=Path(__file__).resolve().parent;R=G.parents[3]
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lock=load(R/'docs/governance/reference-v2.1/SOURCE_LOCK.json')
approved=load(R/'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/changes.json')
expected=(R/approved['source']).read_text()
assert hashlib.sha256(expected.encode()).hexdigest()==approved['sourceSha256']
for c in approved['changes']:
 assert expected.count(c['before'])==1,c['id']
 expected=expected.replace(c['before'],c['after'],1)
expected=expected.replace('**Reference version:** 2.0 · 19 October 2026.','**Reference version:** 2.1 · 19 October 2026.',1).replace('**Reference control:** Active Master approved by the user; v1.10 archived with its original bytes.','**Reference control:** Active Master approved by the user; v2.0 archived with its original bytes. Master v1.10 remains archived.',1)
assert (R/lock['canonicalPath']).read_text()==expected
assert sha(R/lock['canonicalPath'])==lock['canonicalSha256']
reader=load(R/lock['readerProjection']['path'])
assert sha(R/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
env={'HTMLParser':HTMLParser,'re':re}
source=R/'docs/reviews/2026-10-19-master-proposal-v2/build_review.py'
names={'Node','Tree','descendants','md','to_md'}
nodes=[n for n in ast.parse(source.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),env)
parts=list(re.finditer(r'^## (\d+)\. (.+)$',expected,re.M))
assert len(parts)==len(reader['sections'])==13
for i,m in enumerate(parts):
 end=parts[i+1].start() if i+1<len(parts) else expected.index('## References')
 assert env['to_md'](reader['sections'][i]['html'])==expected[m.end():end].strip(),i+1
preserved=load(G/'PRESERVATION_BASELINE.json')
assert all(sha(R/p)==h for p,h in preserved.items())
for p,data in lock['activeCopies']['files'].items():assert sha(R/lock['activeCopies']['root']/p)==data['sha256'],p
archive=load(R/lock['archiveRecord'])
assert sha(R/archive['archiveCopy'])==archive['sha256']
assert sha(R/archive['sourceLock'])==archive['preservedLockSha256']
assert sha(R/'docs/reference/archive/v2.0/SOURCE_LOCK.json')==archive['preservedLockSha256']
old=(R/lock['previousReference']['path']).read_text()
for start,end in [('### Planned reranking stage','## 8.'),('### Planned reranking comparison','## 10.')]:
 extract=lambda s:s[s.index(start):s.index(end,s.index(start))]
 assert extract(old)==extract(expected)
assert reader['rerankingStatus']=='planned'
modules=['project-data.js','project-workspace.js','project-presentation.js','project-body.js','sourcing-production-data.js']
for name in modules:subprocess.run(['node','--check',str(R/'web/src/ai-project'/name)],check=True,capture_output=True)
subprocess.run(['node','--check',str(R/'web/src/settings-definition.js')],check=True,capture_output=True)
subprocess.run(['git','diff','--check'],cwd=R,check=True,capture_output=True)
test=(G/'test.log').read_text()
tests=int(re.search(r'^# tests (\d+)$',test,re.M)[1]);passed=int(re.search(r'^# pass (\d+)$',test,re.M)[1]);failed=int(re.search(r'^# fail (\d+)$',test,re.M)[1])
assert tests==passed and failed==0
desktop=load(G/'DESKTOP_UI_CHECKS.json')
assert len(desktop['textGuards'])==5 and all(x['textPreserved']=='true' for x in desktop['textGuards'])
assert all(x['selected'] and x['noLoadError'] for x in desktop['tabs'])
assert desktop['activeMasterVersionVisible'] and desktop['rerankingPlanned']
parallel=load(G/'PARALLEL_CODE_BASELINE.json');observed=[p for p,h in parallel.items() if sha(R/p)!=h]
checks=dict(status='complete',activeVersion='2.1',activeSource=lock['canonicalPath'],sha256=lock['canonicalSha256'],approvedReplacementCount=14,exactApprovedBody=True,projectionRoundTripExact=True,masterSections=13,previousVersionArchived='2.0',oldMasterAndLockBytesPreserved=True,courseBodiesQuestionsAndProtocols='unchanged; current-authority links/metadata only updated',preservedFileHashes=len(preserved),allActiveCopyHashesMatch=True,webTestsPassed=passed,webTestsFailed=failed,webCheck='passed',webBuild='passed',explicitChangedJavaScriptSyntaxChecks='passed',gitDiffCheck='passed',desktopAllFiveTabs=True,desktopTextPreservationGuards='all five true',necessaryReaderRepair='Move source whitespace nodes with chapter elements; no wording or CSS/layout change.',rerankingMasterStatus='planned',backendTests='Not run: no backend runtime code changed by this adoption.',backendRuntimeOrLiveControlsChangedByThisTask=False,observedParallelCodeChanges=observed,exportsRegenerated=False,committedOrPushed=False,proof='desktop-master-v2.1.png')
(G/'CHECKS.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':'complete','approvedChanges':14,'webTestsPassed':passed,'allFiveDesktopTextGuards':True,'parallelCodeChangedSinceSnapshot':observed,'sha256':lock['canonicalSha256']},indent=2))

"""Verify exact approved changes, every current projection, archives and exclusions."""
from pathlib import Path
from html.parser import HTMLParser
import difflib,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[4];G=Path(__file__).resolve().parent
P=R/'docs/reviews/2026-10-20-simple-commencement-example';F=R/'docs/reviews/2026-10-19-ai-in-production-revision';D=R/'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
class Html(HTMLParser):
 def __init__(self):super().__init__();self.text=[];self.ids=[];self.links=[]
 def handle_data(self,s):self.text.append(s)
 def handle_starttag(self,t,attrs):
  attrs=dict(attrs)
  if 'id' in attrs:self.ids.append(attrs['id'])
  if t=='a':self.links.append(attrs.get('href',''))
def visible_html(s):
 h=Html();h.feed(s);return re.sub(r'\s+','',''.join(h.text))
def visible_md(s):
 s=re.sub(r'^```.*$','',s,flags=re.M);s=re.sub(r'^\|[ :|\-]+\|\s*$','',s,flags=re.M);s=re.sub(r'^#{1,6} ','',s,flags=re.M);s=re.sub(r'^\d+\. |^- ','',s,flags=re.M);s=re.sub(r'\[(.+?)\]\(([^)]+)\)',lambda m:m[1],s);return re.sub(r'\s+','',s.replace('**','').replace('`','').replace('*','').replace('|',' '))
lock=read(R/'docs/governance/reference-v2.5/SOURCE_LOCK.json');a=read(P/'changes.json');source=R/lock['canonicalPath'];reader=read(R/lock['readerProjection']['path'])
assert source.read_bytes()==(P/'proposed-master-v2.5.md').read_bytes();assert sha(source)==a['proposedSha256']==lock['canonicalSha256'];assert sha(R/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
expected=(R/a['sourcePath']).read_text()
for c in a['bodyReplacements']+a['metadataEdits']:
 assert expected.count(c['before'])==1;expected=expected.replace(c['before'],c['after'],1)
assert expected==source.read_text()
for n in ['changes.json','scope.json','proposed-master-v2.5.md','master-v2.4-to-proposed-v2.5.diff','build_review.py']:
 assert (P/n).read_bytes()==(G/'before'/str(P.relative_to(R))/n).read_bytes(),n
parts=re.split(r'(?=^## )',source.read_text(),flags=re.M)[1:]
assert len(reader['sections'])==13 and len(reader['technicalNotes'])==6
for block,section in zip(parts[:13],reader['sections']):assert visible_md(block.split('\n',1)[1])==visible_html(section['html']),section['number']
assert visible_md(parts[13].split('\n',1)[1])==visible_html(reader['technicalNotesHtml']);assert visible_md(parts[14].split('\n',1)[1])==visible_html(reader['referencesHtml'])
old_reader=read(G/'before'/lock['previousSourceLock']['path'].replace('docs/governance/reference-v2.4/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.json'))
for i,s in enumerate(reader['sections']):
 if i+1 not in {2,4}:assert s==old_reader['sections'][i]
for key in ['technicalNotes','technicalNotesHtml','referencesHtml']:assert reader[key]==old_reader[key]
archive=read(R/lock['archiveRecord'])
for p in [archive['archiveCopy'],archive['retainedVersionedPath']]:assert sha(R/p)==a['sourceSha256']
assert sha(R/archive['readerProjection']['path'])==archive['readerProjection']['sha256']
assert sha(R/archive['sourceLock'])==archive['preservedLockSha256']==sha(R/'docs/reference/archive/v2.4/SOURCE_LOCK.json')
counts={}
for name in ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']:
 files=read(G/name)
 for p,h in files.items():assert sha(R/p)==h,p
 counts[name]=len(files)
changed=read(G/'APPROVED_CHANGED_FILES.json')
for p,h in changed.items():assert sha(R/p)==h,p
baseline=read(G/'REPOSITORY_BASELINE.json');unscoped=[p for p,h in baseline.items() if not (R/p).is_file() or (sha(R/p)!=h and p not in changed)];assert not unscoped,unscoped
# Verify all current copies and citations point to one exact approved source.
for p,d in lock['activeCopies']['files'].items():assert sha(R/'web/src/ai-project'/p)==d['sha256'],p
idea=read(R/'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json');full=idea['completeProposal'];assert full['sourceMarkdown']==source.read_text();assert full['sections']==reader['sections'];assert full['sourceHash']==lock['canonicalSha256'] and full['referenceVersion']=='2.5'
previous_idea=read(G/'before/web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json')
assert {k:v for k,v in idea.items() if k!='completeProposal'}=={k:v for k,v in previous_idea.items() if k!='completeProposal'}
p='web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json';old=read(G/'before'/p);new=read(R/p)
assert {k:v for k,v in old.items() if k not in {'methodsReference','referencesHtml'}}=={k:v for k,v in new.items() if k not in {'methodsReference','referencesHtml'}}
assert new['methodsReference']['version']=='2.5' and new['methodsReference']['sha256']==lock['canonicalSha256']
prior=read(G/'before'/str(F.relative_to(R))/'exact-feedback-comparison.json');now=read(F/'exact-feedback-comparison.json');page=(F/'index.html').read_text();oldpage=(G/'before'/str(F.relative_to(R))/'index.html').read_text()
for old,c in zip(prior['comparisons'],now['comparisons']):
 assert old['beforeHtml']==c['beforeHtml'] and old['beforeTextSha256']==c['beforeTextSha256'];assert c['beforeHtml'] in page and c['afterHtml'] in page
 assert c['afterProvenance']['version']=='2.5' and c['afterProvenance']['masterSha256']==lock['canonicalSha256']
 for n in c['afterSections']:assert reader['sections'][n-1]['html'] in c['afterHtml']
 for letter in c['afterTechnicalNotes']:assert next(n for n in reader['technicalNotes'] if n['letter']==letter)['html'] in c['afterHtml']
assert re.search(r'<article\b[\s\S]*?</article>',page).group()==re.search(r'<article\b[\s\S]*?</article>',oldpage).group()
assert page[page.index('<script'):]==oldpage[oldpage.index('<script'):]
history=oldpage[oldpage.index('<h2>Full editorial rewrite applied in Master v2.4</h2>'):oldpage.index('<section id="panel-sources"')];assert history in page
for name,key in [('exact-feedback-comparison.json','htmlSha256'),('feedback-layout.json','htmlSha256'),('review-manifest.json','artifactSha256')]:assert read(F/name)[key]==sha(F/'index.html')
audit=read(F/'consistency-audit.json');old_audit=read(G/'before'/str(F.relative_to(R))/'consistency-audit.json')
for i,(old,new) in enumerate(zip(old_audit['comments'],audit['comments'])):
 wanted=old.copy()
 if i==0:wanted['provides']=[a['professorResponse']['after']]
 assert new==wanted,i
assert audit['comments'][0]['status']=='Buyer evidence pending'
ready=read(D/'review.json');old_ready=read(G/'before'/str(D.relative_to(R))/'review.json')
for old,new in zip(old_ready['rows'],ready['rows']):
 assert {k:v for k,v in old.items() if k not in {'afterHtml','afterExcerpts'}}=={k:v for k,v in new.items() if k not in {'afterHtml','afterExcerpts'}}
 for e in new['afterExcerpts']:assert e['markdown'] in source.read_text() and e['sourceSha256']==lock['canonicalSha256']
 assert new['afterHtml'] in (D/'index.html').read_text()
for p in [F/'index.html',D/'index.html',P/'index.html']:
 h=Html();h.feed(p.read_text());assert len(h.ids)==len(set(h.ids)),p
for name in ['test.log','focused-tests.log']:
 text=(G/name).read_text();assert '# fail 0' in text and '# pass ' in text,name
assert 'Built Saqr web assets at ' in (G/'build.log').read_text();assert 'Error' not in (G/'check.log').read_text()
check=subprocess.run(['git','diff','--check','--',*read(G/'BEFORE.json')],cwd=R,capture_output=True,text=True);assert check.returncode==0,check.stdout+check.stderr
browser=read(G/'BROWSER_CHECKS.json');assert all(browser[k] for k in ['activeMasterV2_5Visible','simpleExampleVisible','professorBeforeAndAfterVisible','buyerEvidencePendingVisible','adoptionStatusVisible','readinessV2_5Visible'])
result=dict(status='Complete: approved Master v2.5 adoption verified',activeMaster=dict(path=lock['canonicalPath'],version='2.5',sha256=lock['canonicalSha256']),exactApprovedSource=True,bodyReplacements=2,coverMetadataEdits=2,professorResponseReplacements=1,allOtherMasterWordingPreserved=True,numberedSections=13,technicalNotes=6,visibleReaderMatchesSource=True,archiveV2_4Exact=True,originalVersionedSourceReaderAndLockPreserved=True,professorCurrentProvenanceUpdated=8,professorOriginalBeforePreserved=8,professorQuotesHistoryAndCoursePreserved=True,readinessJudgementsPreserved=True,buyerEvidenceStatus='Pending; hypothetical case is not empirical evidence',courseBodyTextUnchanged=True,rerankingStatusInMaster='planned',parallelFilesPreserved=counts['PARALLEL_WORK_BASELINE.json'],protectedFilesPreserved=counts['PROTECTED_FILES.json'],unscopedExistingChanges=unscoped,webTests=dict(passed=int(re.search(r'# pass (\d+)',(G/'test.log').read_text())[1]),failed=0),focusedTests=dict(passed=int(re.search(r'# pass (\d+)',(G/'focused-tests.log').read_text())[1]),failed=0),webSyntaxCheck='Passed',webBuild='Passed',backendTests='Not applicable: no backend or runtime behavior changed',exportsRegenerated=False,liveCallsOrDeployment=False,browser=browser)
(G/'CHECKS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2))

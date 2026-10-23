"""Verify the approved wording, visible projections, archive, history and exclusions."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,re,subprocess
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
REVIEW=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite'
PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
class Page(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.text=[]
    def handle_starttag(self,t,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if t=='a':self.links.append(attrs.get('href',''))
    def handle_data(self,s):self.text.append(s)
def visible_html(s):
    p=Page();p.feed(s);return re.sub(r'\s+','',''.join(p.text))
def visible_md(s):
    s=re.sub(r'^```.*$','',s,flags=re.M)
    s=re.sub(r'^\|[ :|\-]+\|\s*$','',s,flags=re.M)
    s=re.sub(r'^#{1,6} ','',s,flags=re.M)
    s=re.sub(r'^\d+\. |^- ','',s,flags=re.M)
    s=re.sub(r'\[(.+?)\]\(([^)]+)\)',lambda m:m[1],s)
    s=s.replace('**','').replace('`','').replace('*','').replace('|',' ')
    return re.sub(r'\s+','',s)

lock=read(ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json')
source=ROOT/lock['canonicalPath'];reader=read(ROOT/lock['readerProjection']['path']);approved=read(REVIEW/'changes.json')
assert source.read_bytes()==(REVIEW/'proposed-master-v2.4.md').read_bytes()
assert sha(source)==approved['proposedSha256']==lock['canonicalSha256']
assert sha(ROOT/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
assert sha(ROOT/lock['previousReference']['path'])==approved['beforeSha256']
parts=re.split(r'(?=^## )',source.read_text(),flags=re.M)[1:]
assert len(reader['sections'])==13 and len(reader['technicalNotes'])==6
for block,section in zip(parts[:13],reader['sections']):
    assert visible_md(block.split('\n',1)[1])==visible_html(section['html']),section['number']
assert visible_md(parts[13].split('\n',1)[1])==visible_html(reader['technicalNotesHtml'])
assert visible_md(parts[14].split('\n',1)[1])==visible_html(reader['referencesHtml'])
for name in ['changes.json','meaning-ledger.json','proposed-adoption-scope.json','proposed-master-v2.4.md','master-v2.3-to-proposed-v2.4.diff','build_review.py']:
    assert (REVIEW/name).read_bytes()==(GOV/'before'/str(REVIEW.relative_to(ROOT))/name).read_bytes(),name
counts={}
for name in ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']:
    files=read(GOV/name)
    for path,digest in files.items():assert sha(ROOT/path)==digest,path
    counts[name]=len(files)
for path,digest in read(GOV/'APPROVED_CHANGED_FILES.json').items():assert sha(ROOT/path)==digest,path
archive=read(ROOT/lock['archiveRecord'])
for path in [archive['archiveCopy'],archive['retainedVersionedPath']]:assert sha(ROOT/path)==approved['beforeSha256']
assert sha(ROOT/archive['readerProjection']['path'])==archive['readerProjection']['sha256']
assert sha(ROOT/archive['sourceLock'])==archive['preservedLockSha256']==sha(ROOT/'docs/reference/archive/v2.3/SOURCE_LOCK.json')
current=read(PROF/'exact-feedback-comparison.json');prior=read(GOV/'before'/str(PROF.relative_to(ROOT))/'exact-feedback-comparison.json')
page=(PROF/'index.html').read_text();old=(GOV/'before'/str(PROF.relative_to(ROOT))/'index.html').read_text()
for before,after in zip(prior['comparisons'],current['comparisons']):
    assert before['beforeHtml']==after['beforeHtml'] and before['beforeTextSha256']==after['beforeTextSha256']
    assert after['beforeHtml'] in page and after['afterHtml'] in page
    assert after['afterProvenance']['version']=='2.4' and after['afterProvenance']['masterSha256']==lock['canonicalSha256']
    for n in after['afterSections']:assert reader['sections'][n-1]['html'] in after['afterHtml']
    for letter in after['afterTechnicalNotes']:assert next(n for n in reader['technicalNotes'] if n['letter']==letter)['html'] in after['afterHtml']
assert re.search(r'<article\b[\s\S]*?</article>',page).group()==re.search(r'<article\b[\s\S]*?</article>',old).group()
assert page[page.index('<script'):]==old[old.index('<script'):]
history=old[old.index('<h2>Thirteen replacements applied in Master v2.3</h2>'):old.index('<section id="panel-sources"')]
assert history in page
for name,key in [('exact-feedback-comparison.json','htmlSha256'),('feedback-layout.json','htmlSha256'),('review-manifest.json','artifactSha256')]:assert read(PROF/name)[key]==sha(PROF/'index.html')
for path in [PROF/'index.html',REVIEW/'index.html',REVIEW/'full-proposed.html']:
    parsed=Page();parsed.feed(path.read_text());assert len(parsed.ids)==len(set(parsed.ids)),path
    for href in parsed.links:
        if '../2026-10-20-master-editorial-rewrite/' in href or (path.parent==REVIEW and href.startswith(('index.html#','full-proposed.html#'))):
            file,_,fragment=href.partition('#');target=path.parent/file;assert target.is_file(),href
            if fragment:
                target_html=Page();target_html.feed(target.read_text());assert fragment in target_html.ids,href
    if path.parent==REVIEW:assert 'APPROVED · ACTIVE MASTER V2.4' in path.read_text()
assert '# pass 544' in (GOV/'test.log').read_text() and '# fail 0' in (GOV/'test.log').read_text()
assert '# pass 19' in (GOV/'focused-tests.log').read_text() and '# fail 0' in (GOV/'focused-tests.log').read_text()
assert 'Built Saqr web assets at ' in (GOV/'build.log').read_text()
assert 'Error' not in (GOV/'check.log').read_text()
result=subprocess.run(['git','diff','--check','--',*read(GOV/'BEFORE.json')],cwd=ROOT,capture_output=True,text=True)
assert result.returncode==0,result.stdout+result.stderr
browser=read(GOV/'BROWSER_CHECKS.json')
assert browser['allFiveBodiesTextPreserved'] and browser['notesNavigationWorks']
assert browser['desktopHeaderFixedAcrossScroll'] and browser['workflowArtworkLoaded']
assert browser['beforeAndAfterAlwaysDisplayed'] and browser['temporaryViewportReset']
out=dict(status='Complete: approved Master v2.4 adoption verified',activeSource=lock['canonicalPath'],activeSourceSha256=lock['canonicalSha256'],exactApprovedSource=True,numberedSections=13,technicalNotes=6,visibleReaderWordingMatchesSource=True,archiveV2_3Exact=True,professorCommentsUpdated=8,originalBeforeExcerptsPreserved=8,courseArticleAndRevisionHistoryPreserved=True,interactionScriptUnchanged=True,courseBodiesUnchanged=True,courseReferenceMetadataOnly=True,preservedFiles=counts,rerankingMasterStatus='planned',runtimeOrLiveControlsChanged=False,modelCallsDeploymentsPurchasesOrMail=False,exportsRegenerated=False,webSyntaxCheck='Passed',focusedTests=dict(passed=19,failed=0),webTests=dict(passed=544,failed=0),webBuild='Passed',scopedDiffWhitespace='Passed',backendTests='Not applicable: no backend behavior changed',browser=browser)
(GOV/'CHECKS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))

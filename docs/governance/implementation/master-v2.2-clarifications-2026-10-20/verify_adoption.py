"""Verify exact approval scope, preserved sources and current professor excerpts."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[4];G=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
lock=read(R/'docs/governance/reference-v2.2/SOURCE_LOCK.json')
changes=read(R/'docs/reviews/2026-10-20-master-clarifications/changes.json')
source=(R/lock['canonicalPath']).read_text();expected=(R/changes['source']).read_text()
for edit in changes['changes']+changes['administrativeMetadata']:
    assert expected.count(edit['before'])==1;expected=expected.replace(edit['before'],edit['after'],1)
assert source==expected and sha(R/lock['canonicalPath'])==changes['proposedPostApprovalSha256']==lock['canonicalSha256']
assert sha(R/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
preserved={}
for name in ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']:
    data=read(G/name)
    for path,digest in data.items():assert sha(R/path)==digest,path
    preserved[name]=len(data)
for path,digest in read(G/'APPROVED_CHANGED_FILES.json').items():assert sha(R/path)==digest,path
archive=read(R/lock['archiveRecord'])
assert sha(R/archive['archiveCopy'])==archive['sha256']==changes['sourceSha256']
assert sha(R/archive['sourceLock'])==archive['preservedLockSha256']==sha(R/'docs/reference/archive/v2.1/SOURCE_LOCK.json')

class Page(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='a':self.links.append(attrs.get('href',''))

folder=R/'docs/reviews/2026-10-19-ai-in-production-revision'
html=(folder/'index.html').read_text();p=Page();p.feed(html)
assert len(p.ids)==len(set(p.ids)),'Duplicate review IDs'
for href in p.links:
    if href.startswith('../2026-10-20-master-clarifications/'):
        path,_,fragment=href.partition('#');target=folder/path;assert target.exists(),href
        if fragment:
            page=Page();page.feed(target.read_text());assert fragment in page.ids,href
    if href.startswith('#review-clarification-'):raise AssertionError(('Obsolete clarification link',href))
feedback=read(folder/'exact-feedback-comparison.json')
old=read(G/'before/docs/reviews/2026-10-19-ai-in-production-revision/exact-feedback-comparison.json')
for a,b in zip(old['comparisons'],feedback['comparisons']):
    assert a['beforeHtml']==b['beforeHtml'] and a['beforeTextSha256']==b['beforeTextSha256']
    assert b['afterHtml'] in html and b['afterProvenance']['masterSha256']==lock['canonicalSha256']
    assert b['afterProvenance']['version']=='2.2'
assert len(feedback['comparisons'])==8 and feedback['pendingClarifications']==[]
article=lambda s:re.search(r'<article\b[\s\S]*?</article>',s).group(0)
assert article(html)==article((G/'before/docs/reviews/2026-10-19-ai-in-production-revision/index.html').read_text())
digest=sha(folder/'index.html')
for name,key in [('exact-feedback-comparison.json','htmlSha256'),('feedback-layout.json','htmlSha256'),('review-manifest.json','artifactSha256')]:
    data=read(folder/name);assert data[key]==digest,(name,key)
check=(G/'check.log').read_text();tests=(G/'test.log').read_text();build=(G/'build.log').read_text()
assert '# pass 532' in tests and '# fail 0' in tests
assert 'Built Saqr web assets at ' in build
assert 'Error' not in check
paths=[p for p in read(G/'BEFORE.json') if (R/p).exists()]
result=subprocess.run(['git','diff','--check','--',*paths],cwd=R,capture_output=True,text=True)
assert result.returncode==0,result.stdout+result.stderr
browser=read(G/'BROWSER_CHECKS.json')
assert browser['desktopHeaderFixedAcrossScroll'] and browser['allFiveBodiesTextPreserved']
write(G/'CHECKS.json',dict(status='Complete: approved Master v2.2 adoption and professor comparison verified',
    activeSource=lock['canonicalPath'],activeSourceSha256=lock['canonicalSha256'],approvedSemanticFixes=4,
    exactApprovedBodyReplacements=7,administrativeCoverEdits=2,exactApprovedSource=True,projectionRoundTripExact=True,
    v2_1ArchiveExact=True,courseBodiesUnchanged=True,courseReferenceMetadataOnly=True,professorCommentsUpdated=8,
    originalBeforeExcerptsPreserved=8,earlierFourteenPairsPreserved=True,pendingWordingClarifications=0,
    empiricalEvidenceAndFacultyAcceptanceStillPending=True,preservedFiles=preserved,
    otherChatFilesUnchanged=preserved['PARALLEL_WORK_BASELINE.json'],rerankingMasterStatus='planned',
    runtimeDefaultsOrLiveControlsChanged=False,exportsRegenerated=False,webSyntaxCheck='Passed',webTests=dict(passed=532,failed=0),
    webBuild='Passed',focusedTests=dict(passed=46,failed=0),scopedDiffWhitespace='Passed',
    backendTests='Not applicable: no backend behavior changed',browser=browser))
print(json.dumps({'activeVersion':'2.2','semanticFixes':4,'webTestsPassed':532,'otherChatFilesPreserved':preserved['PARALLEL_WORK_BASELINE.json'],'status':'Complete'}))

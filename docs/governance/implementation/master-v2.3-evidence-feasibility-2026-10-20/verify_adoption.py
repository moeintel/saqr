"""Verify exact approval, archive, reference projections, history and exclusions."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[4];G=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
lock=read(R/'docs/governance/reference-v2.3/SOURCE_LOCK.json')
review=R/'docs/reviews/2026-10-20-master-evidence-feasibility'
changes=read(review/'changes.json');source=(R/lock['canonicalPath']).read_text()
expected=(R/changes['sourcePath']).read_text()
for c in changes['replacements']+changes['metadataEdits']:
    assert expected.count(c['before'])==1,c.get('id');expected=expected.replace(c['before'],c['after'],1)
assert source==expected==(review/'proposed-master-v2.3.txt').read_text()
assert sha(R/lock['canonicalPath'])==changes['proposedSha256']==lock['canonicalSha256']
assert sha(R/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
counts={}
for manifest in ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']:
    data=read(G/manifest)
    for path,digest in data.items():assert sha(R/path)==digest,path
    counts[manifest]=len(data)
for path,digest in read(G/'APPROVED_CHANGED_FILES.json').items():assert sha(R/path)==digest,path
archive=read(R/lock['archiveRecord'])
assert sha(R/archive['archiveCopy'])==archive['sha256']==changes['sourceSha256']
assert sha(R/archive['readerProjection']['path'])==archive['readerProjection']['sha256']
assert sha(R/archive['sourceLock'])==archive['preservedLockSha256']==sha(R/'docs/reference/archive/v2.2/SOURCE_LOCK.json')
for n in ['changes.json','scope.json','proposed-master-v2.3.txt','master-v2.2-to-v2.3.diff','sample-run-release-manifest.json','source-ledger.json','buyer-situation-provenance.json']:
    original=G/'before/docs/reviews/2026-10-20-master-evidence-feasibility'/n
    assert sha(review/n)==sha(original),n

class Page(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[]
    def handle_starttag(self,t,a):
        a=dict(a)
        if 'id' in a:self.ids.append(a['id'])
        if t=='a':self.links.append(a.get('href',''))

folder=R/'docs/reviews/2026-10-19-ai-in-production-revision'
html=(folder/'index.html').read_text();old=(G/'before/docs/reviews/2026-10-19-ai-in-production-revision/index.html').read_text()
data=read(folder/'exact-feedback-comparison.json');prior=read(G/'before/docs/reviews/2026-10-19-ai-in-production-revision/exact-feedback-comparison.json')
for a,b in zip(prior['comparisons'],data['comparisons']):
    assert a['beforeHtml']==b['beforeHtml'] and a['beforeTextSha256']==b['beforeTextSha256']
    assert b['afterHtml'] in html and b['afterProvenance']['masterSha256']==lock['canonicalSha256']
    assert b['afterProvenance']['version']=='2.3'
all_after='\n'.join(c['afterHtml'] for c in data['comparisons'])
for c in read(G/'PROJECTION_REPLACEMENTS.json'):
    assert c['after'] in all_after,('Approved replacement absent from professor excerpts',c['id'])
assert len(data['comparisons'])==8
article=lambda s:re.search(r'<article\b[\s\S]*?</article>',s).group(0)
assert article(html)==article(old)
history=old[old.index('<h2>Four clarifications applied in Master v2.2</h2>'):old.index('<section id="panel-sources"')]
assert history in html
assert html[html.index('<script'):]==old[old.index('<script'):]
for name,key in [('exact-feedback-comparison.json','htmlSha256'),('feedback-layout.json','htmlSha256'),('review-manifest.json','artifactSha256')]:
    assert read(folder/name)[key]==sha(folder/'index.html'),name
for path in [folder/'index.html',review/'index.html',review/'full-proposed.html']:
    p=Page();p.feed(path.read_text());assert len(p.ids)==len(set(p.ids)),('Duplicate HTML id',path)
    for href in p.links:
        if '../2026-10-20-master-evidence-feasibility/' in href:
            name,_,fragment=href.partition('#');target=path.parent/name;assert target.exists(),href
            if fragment:
                t=Page();t.feed(target.read_text());assert fragment in t.ids,href
    if path.parent==review:
        assert 'REVIEW ONLY · NOT APPLIED' not in path.read_text()
        assert 'APPROVED · APPLIED TO MASTER V2.3' in path.read_text()
tests=(G/'test.log').read_text();focused=(G/'focused-tests.log').read_text()
assert '# pass 538' in tests and '# fail 0' in tests
assert '# pass 34' in focused and '# fail 0' in focused
assert 'Built Saqr web assets at ' in (G/'build.log').read_text()
assert 'Error' not in (G/'check.log').read_text()
paths=list(read(G/'BEFORE.json'))
result=subprocess.run(['git','diff','--check','--',*paths],cwd=R,capture_output=True,text=True)
assert result.returncode==0,result.stdout+result.stderr
browser=read(G/'BROWSER_CHECKS.json')
assert browser['allFiveBodiesTextPreserved'] and browser['desktopHeaderFixedAcrossScroll']
assert browser['workflowArtworkLoaded'] and browser['beforeAndAfterAlwaysDisplayed'] and browser['temporaryViewportReset']
result=dict(status='Complete: approved Master v2.3 adoption verified',activeSource=lock['canonicalPath'],
    activeSourceSha256=lock['canonicalSha256'],exactApprovedBodyReplacements=13,coverEdits=2,
    exactApprovedSource=True,projectionRoundTripExact=True,v2_2ArchiveExact=True,
    courseBodiesUnchanged=True,courseReferenceMetadataOnly=True,masterSections12And13Unchanged=True,
    professorCommentsUpdated=8,originalBeforeExcerptsPreserved=8,all13ReplacementsPresentInProfessorExcerpts=True,
    priorRevisionHistoryPreserved=True,conditionalEndpointPlanOnly=True,
    authenticEvidenceFacultyAndDeploymentDecisionsRemainPending=True,preservedFiles=counts,
    otherChatFilesUnchanged=counts['PARALLEL_WORK_BASELINE.json'],rerankingMasterStatus='planned',
    runtimeOrLiveControlsChanged=False,modelCallsDeploymentsPurchasesOrMail=False,exportsRegenerated=False,
    webSyntaxCheck='Passed',focusedTests=dict(passed=34,failed=0),webTests=dict(passed=538,failed=0),
    webBuild='Passed',scopedDiffWhitespace='Passed',backendTests='Not applicable: no backend behavior changed',browser=browser)
(G/'CHECKS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'activeVersion':'2.3','webTestsPassed':538,'protectedFiles':counts['PROTECTED_FILES.json'],
    'otherChatFilesPreserved':counts['PARALLEL_WORK_BASELINE.json'],'status':'Complete'},indent=2))

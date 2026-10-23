"""Synchronize active After projections, preserving feedback and dated history."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast,copy,hashlib,json,re
GOV=Path(__file__).resolve().parent;ROOT=GOV.parents[3]
PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
READY=ROOT/'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness'
REVIEW=ROOT/'docs/reviews/2026-10-23-master-course-adoption'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
lock=read(ROOT/'docs/governance/reference-v2.6/SOURCE_LOCK.json');reader=read(ROOT/lock['readerProjection']['path'])
active=dict(path=lock['canonicalPath'],version='2.6',sha256=lock['canonicalSha256'])
approved=read(REVIEW/'changes.json');source=(ROOT/lock['canonicalPath']).read_text()
renderer=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py';env={'escape':escape,'re':re}
exec(compile(ast.Module(body=[n for n in ast.parse(renderer.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}],type_ignores=[]),str(renderer),'exec'),env);render=env['render']
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,data):self.parts.append(data)
    def handle_starttag(self,tag,attrs):
        if tag in {'div','p','tr','td','th','h2','h3','h4','li','br','pre'}:self.parts.append(' ')
    def handle_endtag(self,tag):self.parts.append(' ')
def plain(value):
    parser=Plain();parser.feed(value);return re.sub(r'\s+',' ',''.join(parser.parts)).strip()

page=(PROF/'index.html').read_text();script=page[page.index('<script'):];page=page[:page.index('<script')];preserved={}
def protect(start,end,key,include=True):
    global page
    a=page.index(start);b=page.index(end,a)+(len(end) if include else 0)
    preserved[key]=page[a:b];page=page[:a]+'@@'+key+'@@'+page[b:]
protect('<article','</article>','COURSE')
protect('<h2>Simpler hypothetical example applied in Master v2.5</h2>','<section id="panel-sources"','HISTORY',False)
protect('<details class="historical-build">','</details>','BUILD')
data=read(PROF/'exact-feedback-comparison.json');audit=read(PROF/'consistency-audit.json');old_audit=copy.deepcopy(audit)
for item in data['comparisons']:
    replacement=''
    for number in item['afterSections']:
        section=reader['sections'][number-1]
        replacement+='<div class="master-excerpt-heading">Master v2.6 §'+str(number)+' · '+escape(section['title'])+'</div>'+section['html']
    for letter in item['afterTechnicalNotes']:
        note=next(n for n in reader['technicalNotes'] if n['letter']==letter)
        replacement+='<div class="master-excerpt-heading">Master v2.6 · Technical note '+letter+' · '+escape(note['title'])+'</div>'+note['html']
    start=page.index('id="feedback-comment-'+str(item['comment'])+'"')
    end=page.index('id="feedback-comment-'+str(item['comment']+1)+'"',start) if item['comment']<8 else page.index('<section id="panel-changes"',start)
    card=page[start:end];assert card.count(item['afterHtml'])==1
    page=page[:start]+card.replace(item['afterHtml'],replacement,1)+page[end:]
    item.update(afterHtml=replacement,afterText=plain(replacement),afterTextSha256=hashlib.sha256(plain(replacement).encode()).hexdigest(),
        afterProvenance=dict(source=lock['readerProjection']['path'],masterSha256=active['sha256'],version='2.6'))
recon=read(PROF/'five-tab-reconciliation.json');old_recon=copy.deepcopy(recon)
def labels(value):
    if isinstance(value,str):return value.replace('Master v2.5','Master v2.6')
    if isinstance(value,list):return [labels(x) for x in value]
    if isinstance(value,dict):return {key:labels(x) for key,x in value.items()}
    return value
recon['rows']=labels(recon['rows'])
for row in recon['rows']:
    for key in ['difference','action']:
        for pair in row.get(key,[]):
            if pair[0]=='Parallel work':pair[1]='Hybrid/TinyBERT are implemented and enabled for the approved local trial; independent quality promotion and target deployment remain pending.'
            if pair[0]=='Read correctly':pair[1]=pair[1].replace('Master v2.1','Master v2.6')
            if pair[0]=='Follow active authority':pair[1]=pair[1].replace('Master v2.1','Master v2.6')
for before,after in zip(old_recon['rows'],recon['rows']):
    for key in ['status','difference','action']:
        a,b=before.get(key),after.get(key)
        if isinstance(a,str) and a!=b:page=page.replace(escape(a),escape(b))
        if isinstance(a,list):
            for first,last in zip(a,b):
                if first[1]!=last[1]:page=page.replace(escape(first[1]),escape(last[1]))
page=page.replace('Master v2.5','Master v2.6').replace('SAQR_MASTER_PROPOSAL_V2_5_2026-10-20','SAQR_MASTER_PROPOSAL_V2_6_2026-10-23')
page=page.replace('Master v2.6 active · v2.4,','Master v2.6 active · v2.5, v2.4,')
history='<h2>Course adoption applied in Master v2.6</h2><p>Approved 23 October 2026. The exact course-adoption patch adds the bounded GPU-first comparison, clarifies shared-service controls and operating evidence, and records local hybrid/TinyBERT implementation without claiming quality promotion. Research questions, study counts, five roles and buyer authority remain unchanged. v2.5 retains its exact source, reader and lock bytes.</p><p><a href="../2026-10-23-master-course-adoption/index.html">Exact approved v2.5 → v2.6 revision ↗</a></p><h2>Dated v2.5 and earlier history · preserved</h2>'
page=page.replace('@@HISTORY@@',history+preserved['HISTORY'])
for key in ['COURSE','BUILD']:page=page.replace('@@'+key+'@@',preserved[key])
page+=script;assert '@@' not in page
assert preserved['COURSE'] in page and preserved['HISTORY'] in page and preserved['BUILD'] in page
(PROF/'index.html').write_text(page)
audit.update(status='Approved Master v2.6 course adoption applied; buyer evidence and independent quality remain pending',reference=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
data.update(status='All eight exact After excerpts use active Master v2.6; original Before unchanged',activeMaster=active,
    scope='Approved course-adoption patch and active-reference synchronization; original feedback, Before, dated history and judgments preserved',
    preservedPriorVersion=str((GOV/'before'/str(PROF.relative_to(ROOT))).relative_to(ROOT)),htmlSha256=sha(PROF/'index.html'))
write(PROF/'consistency-audit.json',audit);write(PROF/'exact-feedback-comparison.json',data)
layout=read(PROF/'feedback-layout.json');layout.update(activeMaster=active,htmlSha256=sha(PROF/'index.html'),status='Eight-comment navigator and always-visible Before / After retained; current source v2.6');write(PROF/'feedback-layout.json',layout)
recon.update(status='Five retained documents reconciled to active Master v2.6; course bodies unchanged',comparisonTarget=active,approvedMasterRevision=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)));write(PROF/'five-tab-reconciliation.json',recon)
manifest=read(PROF/'review-manifest.json');manifest.update(status='Master v2.6 / professor / five-document comparison; course adoption applied',artifactSha256=sha(PROF/'index.html'),masterAuthority=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),courseAdoption=dict(sourceSha256=active['sha256'],bodyChanges=16,approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT))));write(PROF/'review-manifest.json',manifest)

review=read(READY/'review.json');old_review=copy.deepcopy(review);page=(READY/'index.html').read_text()
for row in review['rows']:
    previous=row['afterHtml']
    for excerpt in row['afterExcerpts']:
        for item in approved['changes']:
            if item['before'] in excerpt['markdown']:excerpt['markdown']=excerpt['markdown'].replace(item['before'],item['after'],1)
        assert source.count(excerpt['markdown'])==1,excerpt['label']
        excerpt.update(html=render(excerpt['markdown']),sourcePath=active['path'],sourceLine=source[:source.index(excerpt['markdown'])].count('\n')+1,sourceSha256=active['sha256'],excerptSha256=hashlib.sha256(excerpt['markdown'].encode()).hexdigest())
    row['afterHtml']=''.join('<div class="excerpt"><p class="excerpt-source">'+escape(x['label'])+' · <a href="/'+active['path']+'">source line '+str(x['sourceLine'])+'</a></p>'+x['html']+'</div>' for x in row['afterExcerpts'])
    assert page.count(previous)==1
    page=page.replace(previous,row['afterHtml'],1)
page=page.replace('Master v2.5','Master v2.6').replace('MASTER V2.5','MASTER V2.6').replace('SAQR_MASTER_PROPOSAL_V2_5_2026-10-20','SAQR_MASTER_PROPOSAL_V2_6_2026-10-23').replace(old_review['activeMaster']['sha256'],active['sha256']);(READY/'index.html').write_text(page)
review.update(activeMaster=active,status='Current excerpts synchronized to approved Master v2.6; original judgments and Before preserved');review['comparisonBasis']['after']=review['comparisonBasis']['after'].replace('v2.5','v2.6');write(READY/'review.json',review)
verification=read(READY/'verification.json');verification['preV2_6ReviewVerification']=copy.deepcopy(verification);verification.update(status='Current excerpts synchronized to approved Master v2.6; original findings unchanged',masterSha256=active['sha256'],synchronizationRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)));write(READY/'verification.json',verification)
path=READY/'build_review.py';text=path.read_text().replace('SAQR_MASTER_PROPOSAL_V2_5_2026-10-20','SAQR_MASTER_PROPOSAL_V2_6_2026-10-23').replace('reference-v2.5/SOURCE_LOCK.json','reference-v2.6/SOURCE_LOCK.json');text='''# Current excerpts are maintained by the approved v2.6 adoption; retain the dated baseline.
'''+text;path.write_text(text)
assert all({key:value for key,value in a.items() if key not in {'afterHtml','afterExcerpts'}}=={key:value for key,value in b.items() if key not in {'afterHtml','afterExcerpts'}} for a,b in zip(old_review['rows'],review['rows']))
assert audit['comments']==old_audit['comments']
write(GOV/'REVIEW_SYNC.json',dict(exactAfterExcerpts=8,originalBeforePreserved=True,courseArticlePreserved=True,
    interactionScriptUnchanged=True,datedV25AndEarlierHistoryPreserved=True,readinessJudgmentsUnchanged=True,
    originalCourseArticleSha256=hashlib.sha256(preserved['COURSE'].encode()).hexdigest(),activeMaster=active))

# Mark the approval preview applied, while keeping the reviewed draft and patch frozen.
path=REVIEW/'index.html';text=path.read_text().replace('Master v2.5 remains active','Master v2.6 active · v2.5 archived').replace('APPROVAL PENDING','APPROVED AND APPLIED').replace('proposed v2.6 becomes active only after approval.','v2.6 is now active after Moe’s approval.').replace('<strong>Decision to approve</strong>','<strong>Approved decision</strong>')
text=text.replace('<section class="lead" id="decision">','<section class="lead" id="decision"><p class="draft-banner">Applied 23 October 2026 · <a href="/'+active['path']+'">Active Master v2.6</a> · <a href="/docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/APPROVED_SCOPE.json">Approval and scope</a></p>');path.write_text(text)
write(REVIEW/'ADOPTION.json',dict(status='Approved and applied',activeMaster=active,archiveRecord=lock['archiveRecord'],approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),reviewedChangesSha256=sha(REVIEW/'changes.json'),reviewedDraftSha256=sha(REVIEW/'proposed-master-v2.6.md')))
verification=read(REVIEW/'verification.json');verification['preAdoptionVerification']=copy.deepcopy(verification);verification.update(status='Approved and applied; adoption checks are recorded in governance',adopted=True,activeMasterVersion='2.6',approvalStillRequired=False,adoptionRecord='ADOPTION.json');write(REVIEW/'verification.json',verification)
for name in ['prepare_review.py','build_review.py']:
    path=REVIEW/name;text=path.read_text();needle='ROOT = OUT.parents[2]';assert needle in text
    text=text.replace(needle,needle+"\nif (OUT/'ADOPTION.json').exists():\n    raise SystemExit('This approved review is frozen. Use the current adoption record; do not regenerate it.')",1);path.write_text(text)
print('Eight professor After projections and current readiness excerpts synchronized; original feedback and dated history preserved.')

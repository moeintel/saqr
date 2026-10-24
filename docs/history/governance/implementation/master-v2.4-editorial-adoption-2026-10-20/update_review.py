"""Synchronize all eight current excerpts and keep original course/history exact."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast, hashlib, json, re

ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
REVIEW=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
APPROVAL=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,s):self.parts.append(s)
    def handle_starttag(self,t,a):
        if t in {'div','p','tr','td','th','h2','h3','h4','li','br','pre'}:self.parts.append(' ')
    def handle_endtag(self,t):self.parts.append(' ')
def plain(s):
    p=Plain();p.feed(s);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
def bullets(values):return '<ul>'+''.join('<li>'+escape(v)+'</li>' for v in values)+'</ul>'

lock=read(ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json');reader=read(ROOT/lock['readerProjection']['path'])
active=dict(path=lock['canonicalPath'],version='2.4',sha256=lock['canonicalSha256'])
data=read(REVIEW/'exact-feedback-comparison.json');audit=read(REVIEW/'consistency-audit.json')
assert data['activeMaster']['version']=='2.3'
page=(REVIEW/'index.html').read_text();old_page=page
script_at=page.index('<script');script=page[script_at:];page=page[:script_at]
preserved={}
def protect(start_marker,end_marker,key,include_end=True):
    global page
    start=page.index(start_marker);end=page.index(end_marker,start)+(len(end_marker) if include_end else 0)
    preserved[key]=page[start:end];page=page[:start]+'@@'+key+'@@'+page[end:]
protect('<article','</article>','COURSE')
protect('<h2>Thirteen replacements applied in Master v2.3</h2>','<section id="panel-sources"','HISTORY',False)
protect('<details class="historical-build">','</details>','HISTORICAL_BUILD')
comments_node=next(n for n in ast.parse((APPROVAL/'build_review.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='comments' for t in n.targets))
comment_rows=ast.literal_eval(comments_node.value)
note_map={1:[],2:['F'],3:['F'],4:['A','D'],5:['B'],6:['C'],7:['C','D','E'],8:[]}
statuses={1:'Buyer evidence pending',2:'Course connection explained; scope to confirm',3:'Academic split explained',4:'Method and scoring explained; execution pending',5:'Harness explained; serving depth to confirm',6:'Conditional deployment plan; validation pending',7:'Lifecycle explained; operating evidence pending',8:'Tailored controls; provider admission pending'}
for i,c in enumerate(data['comparisons']):
    number=c['comment'];old=c['afterHtml'];html=''
    for n in c['afterSections']:
        s=reader['sections'][n-1]
        html+='<div class="master-excerpt-heading">Master v2.4 §'+str(n)+' · '+escape(s['title'])+'</div>'+s['html']
    for letter in note_map[number]:
        n=next(n for n in reader['technicalNotes'] if n['letter']==letter)
        html+='<div class="master-excerpt-heading">Master v2.4 · Technical note '+letter+' · '+escape(n['title'])+'</div>'+n['html']
    assert page.count(old)==1,number
    page=page.replace(old,html,1)
    c.update(afterHtml=html,afterText=plain(html),afterTextSha256=sha(plain(html).encode()),afterTechnicalNotes=note_map[number],afterProvenance=dict(source=lock['readerProjection']['path'],masterSha256=active['sha256'],version='2.4'))
    current=audit['comments'][i];row=comment_rows[i]
    new_provides=[row[3]];new_remaining=[row[4]]
    start=page.index('id="feedback-comment-'+str(number)+'"');end=page.index('<div class="feedback-comparison-title">',start)
    card=page[start:end]
    assert bullets(current['provides']) in card and bullets(current['remaining']) in card
    card=card.replace(bullets(current['provides']),bullets(new_provides),1).replace(bullets(current['remaining']),bullets(new_remaining),1)
    card=card.replace('<span class="review-status '+current['tone']+'">'+escape(current['status'])+'</span>','<span class="review-status '+current['tone']+'">'+escape(statuses[number])+'</span>',1)
    page=page[:start]+card+page[end:]
    current.update(provides=new_provides,remaining=new_remaining,status=statuses[number],technicalNotes=note_map[number])
    c.update(status=statuses[number],remaining=new_remaining)

def recon_list(values):return '<ul class="reconciliation-bullets">'+''.join('<li><strong>'+escape(a)+'.</strong> '+escape(b)+'</li>' for a,b in values)+'</ul>'
recon=read(REVIEW/'five-tab-reconciliation.json');old_recon=read(REVIEW/'five-tab-reconciliation.json')
row=recon['rows'][0];row['status']='Main Production submission · Master v2.4'
row['difference'][0]=['Editorial rewrite applied','All thirteen sections are clearer and shorter. Six technical notes retain detailed constraints inside the Master; the study, authority and conditional endpoint plan are unchanged.']
row['action'][2]=['Preserve history','Keep v2.3, v2.2, v2.1, v2.0 and v1.10 archives and their original adoption records.']
for old,new in zip(old_recon['rows'],recon['rows']):
    for key in ['matches','difference','action']:
        if old[key]!=new[key]:
            assert recon_list(old[key]) in page,(old['key'],key)
            page=page.replace(recon_list(old[key]),recon_list(new[key]),1)

# Only current regions are version-updated; course text and dated history are protected.
page=page.replace('Master v2.3','Master v2.4').replace('SAQR_MASTER_PROPOSAL_V2_3_2026-10-20','SAQR_MASTER_PROPOSAL_V2_4_2026-10-20')
page=page.replace('Master v2.4 active · v2.2, v2.1, v2.0 and v1.10 archived','Master v2.4 active · v2.3, v2.2, v2.1, v2.0 and v1.10 archived')
page=page.replace('13 replacements + 2 cover edits applied · prior revisions preserved · course text unchanged','Complete editorial rewrite applied · detailed notes retained · course text unchanged')
page=page.replace('../2026-10-20-master-evidence-feasibility/full-proposed.html#master-section-','../2026-10-20-master-editorial-rewrite/full-proposed.html#section-')
page=page.replace('Thirteen exact body replacements and two cover edits; all study counts and limits are retained.','Complete approved editorial rewrite; all study counts, targets and limits are retained.')
page=page.replace('Approved v2.3 revision','Approved v2.4 editorial revision')
page=page.replace('It was not rewritten by the fourteen Master changes.','The Master revisions did not rewrite this course body.')
page=page.replace('Its After excerpts therefore use that Master','Its After excerpts therefore use that Master')
new_history='<h2>Full editorial rewrite applied in Master v2.4</h2><p>Approved 20 October 2026. All thirteen sections are rewritten for clarity; six technical notes retain the detailed constraints inside the Master. The five-agent design, research questions, study protocol, evidence limits and conditional endpoint plan are preserved. v2.3 is archived; separate course text and the other chat’s work are unchanged.</p><div class="diff-row"><div class="diff-box"><span class="label">Before · exact archived Master v2.3</span><p>Read the complete source wording beside each approved replacement.</p></div><div class="diff-box after"><span class="label">After · exact active Master v2.4</span><p>The full approved rewrite, including notes and references, is available in the linked comparison.</p></div></div><p><a href="../2026-10-20-master-editorial-rewrite/index.html#comparison">Open all thirteen exact before / after pairs ↗</a> · <a href="../2026-10-20-master-editorial-rewrite/full-proposed.html">Read the full active Master v2.4 ↗</a></p><h2>Dated v2.3 and earlier history · preserved</h2><p>The following entries retain the wording and authority labels from their adoption dates. They are historical records, not the current Master text.</p>'
page=page.replace('@@HISTORY@@',new_history+preserved['HISTORY'])
for key in ['COURSE','HISTORICAL_BUILD']:page=page.replace('@@'+key+'@@',preserved[key])
assert '@@' not in page
page+=script
assert page[page.index('<script'):]==script
assert re.search(r'<article\b[\s\S]*?</article>',page).group()==preserved['COURSE']
assert preserved['HISTORY'] in page and preserved['HISTORICAL_BUILD'] in page
(REVIEW/'index.html').write_text(page)
for c in data['comparisons']:
    assert c['beforeHtml'] in page and c['afterHtml'] in page
audit.update(status='Approved Master v2.4 editorial rewrite applied; evidence/faculty/deployment gates unchanged',reference=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),courseArticleUnchanged=True,originalBeforeExcerptsUnchanged=True,editorialRewrite=dict(numberedSections=13,technicalNotes=6))
data.update(status='All eight exact After excerpts use active Master v2.4; original Before unchanged',activeMaster=active,scope='Approved complete editorial rewrite and required synchronization; course bodies preserved',preservedPriorVersion=str((GOV/'before'/str(REVIEW.relative_to(ROOT))).relative_to(ROOT)),htmlSha256=sha(page.encode()))
write(REVIEW/'consistency-audit.json',audit);write(REVIEW/'exact-feedback-comparison.json',data)
layout=read(REVIEW/'feedback-layout.json');layout.update(activeMaster=active,htmlSha256=sha(page.encode()),status='Eight-comment navigator and always-visible Before / After retained; current source v2.4');write(REVIEW/'feedback-layout.json',layout)
def versions(value):
    if isinstance(value,str):return value.replace('Master v2.3','Master v2.4')
    if isinstance(value,list):return [versions(v) for v in value]
    if isinstance(value,dict):return {k:versions(v) for k,v in value.items()}
    return value
recon['rows']=versions(recon['rows']);recon.update(status='Five retained documents reconciled to active Master v2.4; course bodies unchanged',comparisonTarget=active,approvedMasterRevision=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
write(REVIEW/'five-tab-reconciliation.json',recon)
manifest=read(REVIEW/'review-manifest.json');manifest.update(status='Comprehensive Master v2.4 / professor / five-document comparison; editorial rewrite applied',artifactSha256=sha(page.encode()),masterAuthority=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),editorialRewrite=dict(numberedSections=13,technicalNotes=6,sourceSha256=active['sha256']),notApplied=['No course bodies, runtime behavior, other-chat work, paid deployment, live controls or exports changed.'])
for coverage in manifest['coverage']:
    n=int(coverage['comment']);coverage['status']=audit['comments'][n-1]['status'];coverage['technicalNotes']=note_map[n]
write(REVIEW/'review-manifest.json',manifest)

# Mark only this approved review as applied. Candidate/diff/exact JSON remain immutable.
for name in ['index.html','full-proposed.html']:
    path=APPROVAL/name;s=path.read_text()
    s=s.replace('PROPOSED · NOT APPLIED','APPROVED · ACTIVE MASTER V2.4').replace('Master v2.3 remains active','Master v2.4 active · v2.3 archived')
    s=s.replace('Separate review only. Active proposal, course bodies and parallel implementation work are unchanged by this review.','Approved editorial adoption record. Master v2.4 is active; v2.3 archived. Course bodies and parallel implementation work remain unchanged.')
    s=s.replace('Approved Master v2.3 — exact current wording.','Archived Master v2.3 — exact preserved wording.').replace('Proposed editorial successor — exact wording, not approved.','Active Master v2.4 — exact approved wording.')
    s=s.replace('BEFORE · EXACT MASTER V2.3','BEFORE · EXACT ARCHIVED MASTER V2.3').replace('AFTER · PROPOSED EXACT WORDING','AFTER · EXACT ACTIVE MASTER V2.4')
    s=s.replace('<strong>No adoption has happened.</strong> The proposed cover describes the state after approval. v2.4 is not active and v2.3 has not been archived.','<strong>Approved and applied.</strong> Master v2.4 is active; v2.3 is archived with exact source, reader and lock bytes.')
    s=s.replace('<strong>Editorial proposal only.</strong> Master v2.3 is still active. The cover below shows the intended post-approval state; v2.4 is not adopted. Separate course text and reranking work are unchanged.','<strong>Active approved Master v2.4.</strong> This reading matches the approved source, including all technical notes. v2.3 is archived; separate course text and reranking work are unchanged. <a href="http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation">Open active Master tab ↗</a>')
    s=s.replace('Approve this complete editorial wording and its necessary synchronization only. No active file has been replaced.','Applied the approved complete editorial wording and necessary synchronization only. Master v2.4 is active; v2.3 is archived.')
    s=s.replace('Required after approval','Approved synchronization').replace('Keep unchanged','Preserved unchanged')
    s=s.replace('These are editorial changes.','These approved changes are editorial.').replace('Every original section is reproduced above.','Every original section is reproduced above.')
    s=s.replace('Prospective version and archive labels only take effect after approval.','Version and archive labels now describe the approved active state.')
    s=s.replace('Previous versions are preserved. The proposed cover’s adoption/archive labels become true only after approval and verification.','Previous versions are preserved. The cover’s adoption/archive labels now describe active Master v2.4 and archived v2.3.')
    s=s.replace('This preview is the review step; it is not that approval.','The user approved this bounded rewrite on 20 October 2026; the adoption record links the exact candidate and preserved source hashes.')
    path.write_text(s)
write(APPROVAL/'ADOPTION.json',dict(status='Applied',date='2026-10-20',activeMaster=active,approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),archiveRecord=lock['archiveRecord'],approvedChangesSha256=sha((APPROVAL/'changes.json').read_bytes()),professorReview='docs/reviews/2026-10-19-ai-in-production-revision/index.html#feedback'))
v=read(APPROVAL/'verification.json');v['preAdoptionStatus']=v['status'];v.update(status='Approved and applied; Master v2.4 active',activeMaster=active,adoptionRecord='ADOPTION.json',preservationNote='Original checks describe the pre-adoption review. Adoption verification is recorded in the v2.4 governance record.');write(APPROVAL/'verification.json',v)
write(GOV/'REVIEW_SYNC.json',dict(status='Applied',exactAfterExcerpts=8,originalBeforeExcerptsPreserved=8,originalCourseArticleSha256=sha(preserved['COURSE'].encode()),priorRevisionHistorySha256=sha(preserved['HISTORY'].encode()),priorRevisionHistoryPreserved=True,historicalBuildEvidencePreserved=True,interactionScriptUnchanged=True,technicalNoteCoverage=note_map))
print('All eight professor excerpts and current references synchronized; course/history/script preserved.')

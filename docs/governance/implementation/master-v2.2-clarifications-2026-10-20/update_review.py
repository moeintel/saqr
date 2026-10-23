"""Synchronize the current comprehensive professor comparison, retaining dated evidence."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[4]
GOV=Path(__file__).resolve().parent
REVIEW=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
NEW_REVIEW=ROOT/'docs/reviews/2026-10-20-master-clarifications'
sha=lambda b:hashlib.sha256(b).hexdigest()
read_json=lambda p:json.loads(p.read_text())
def write_json(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,s):self.parts.append(s)
    def handle_starttag(self,tag,attrs):
        if tag in {'div','p','tr','td','th','h2','h3','h4','li','br'}:self.parts.append(' ')
    def handle_endtag(self,tag):self.parts.append(' ')
def plain(s):
    p=Plain();p.feed(s);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
def bullets(items):return '<ul>'+''.join('<li>'+escape(x)+'</li>' for x in items)+'</ul>'

lock=read_json(ROOT/'docs/governance/reference-v2.2/SOURCE_LOCK.json')
active=dict(path=lock['canonicalPath'],version='2.2',sha256=lock['canonicalSha256'])
approved=read_json(NEW_REVIEW/'changes.json')
edits=read_json(GOV/'PROJECTION_REPLACEMENTS.json')
data=read_json(REVIEW/'exact-feedback-comparison.json')
audit=read_json(REVIEW/'consistency-audit.json')
page=(REVIEW/'index.html').read_text()
original_page=page
assert data['activeMaster']['version']=='2.1'

# First article and dated fourteen-pair / build records are immutable within this update.
preserved={}
def protect(start,end,key):
    global page
    a=page.index(start);b=page.index(end,a)+len(end)
    value=page[a:b];preserved[key]=value;page=page[:a]+'@@PRESERVED_'+key+'@@'+page[b:]
protect('<article','</article>','COURSE')
protect('<h2>Fourteen applied changes','</div></section>\n<section id="panel-sources"','FOURTEEN')
protect('<details class="historical-build">','</details>','HISTORICAL_BUILD')

for c in data['comparisons']:
    before_after=c['afterHtml'];after=before_after
    for edit in edits:
        if edit['before'] in after:after=after.replace(edit['before'],edit['after'])
    after=after.replace('Master v2.1','Master v2.2')
    assert page.count(before_after)==1,('exact excerpt count',c['comment'])
    page=page.replace(before_after,after,1)
    c.update(afterHtml=after,afterText=plain(after),afterTextSha256=sha(plain(after).encode()),
        afterProvenance=dict(source=lock['readerProjection']['path'],masterSha256=active['sha256'],version='2.2'))

# Replace method-related response/status bullets; keep all evidence and scope gates open.
updates={
    2:dict(status='Scope confirmation needed',tone='confirm',remaining=[
        'Confirm with Manzoor that external API-based serving, the engineering depth and the Master’s mapping to the eleven course areas meet his expectations.',
        'The ACC-specific matched comparison is now explicit in §9; its result remains unmeasured.']),
    4:dict(status='Method clarified; evidence pending',tone='confirm',remaining=[
        'Secure case permissions and an independent reviewer. The planned study and targets are not completed results.',
        'ACC attribution, the three-case buyer check and reviewer/system access are clarified in v2.2; execute the frozen protocol and report its actual limits.'])
}
for number,update in updates.items():
    comment=audit['comments'][number-1]
    old_status='<span class="review-status '+comment['tone']+'">'+escape(comment['status'])+'</span>'
    new_status='<span class="review-status '+update['tone']+'">'+escape(update['status'])+'</span>'
    a=page.index('id="feedback-comment-'+str(number)+'"');b=page.index('<div class="feedback-comparison-title">',a)
    card=page[a:b];assert old_status in card and bullets(comment['remaining']) in card
    revised=card.replace(old_status,new_status).replace(bullets(comment['remaining']),bullets(update['remaining']))
    page=page[:a]+revised+page[b:]
    comment.update(update)
    data['comparisons'][number-1].update(status=update['status'],remaining=update['remaining'])

start=page.index('<h2>All changes and remaining clarifications</h2>')
end=page.index('@@PRESERVED_FOURTEEN@@',start)
fixed='<h2>Four clarifications applied in Master v2.2</h2><p>Approved 20 October 2026: seven exact body replacements across four issues, plus two cover metadata edits. v2.1 is archived. The original fourteen v2.0 → v2.1 records remain below as history.</p>'
for group in approved['groups']:
    fixed+='<section class="adopted-change" id="applied-clarification-'+group['id']+'"><p class="audit-meta">'+group['number']+' / FOUR FIXES · APPLIED 20 OCTOBER</p><h3>'+escape(group['title'])+'</h3><p>'+escape(group['conceptAfter'])+'</p>'
    for change in [c for c in approved['changes'] if c['group']==group['id']]:
        fixed+='<h4>Master §'+str(change['section'])+' · '+escape(change['title'])+'</h4><div class="diff-row"><div class="diff-box"><span class="label">Before · exact archived Master v2.1</span><div class="exact-quotation" style="white-space:pre-wrap">'+escape(change['before'])+'</div></div><div class="diff-box after"><span class="label">After · exact active Master v2.2</span><div class="exact-quotation" style="white-space:pre-wrap">'+escape(change['after'])+'</div></div></div>'
    fixed+='<p class="small">'+escape(group['boundary'])+'</p></section>'
fixed+='<p><a href="../2026-10-20-master-clarifications/index.html">Approved four-fix record ↗</a> · <a href="../2026-10-20-master-clarifications/full-proposed.html">Full active v2.2 reading ↗</a></p>'
page=page[:start]+fixed+page[end:]

recon=read_json(REVIEW/'five-tab-reconciliation.json')
row=recon['rows'][0]
row.update(status='Main Production submission · Master v2.2')
row['difference'][0]=['Wording clarified','The four approved clarifications are applied in v2.2; their results and deployment evidence remain pending.']
row['action'][1]=['Apply the protocol','Collect the actual permitted buyer observations and review/deployment evidence; do not present proposed targets as results.']
row['action'][2]=['Preserve history','Keep v2.1, v2.0 and v1.10 archives and original adoption records.']
def recon_list(items):return '<ul class="reconciliation-bullets">'+''.join('<li><strong>'+escape(a)+'.</strong> '+escape(b)+'</li>' for a,b in items)+'</ul>'
old_recon=read_json(REVIEW/'five-tab-reconciliation.json')
for old,new in zip(old_recon['rows'],recon['rows']):
    for key in ['matches','difference','action']:
        if old[key]!=new[key]:
            assert recon_list(old[key]) in page,(old['key'],key)
            page=page.replace(recon_list(old[key]),recon_list(new[key]),1)
page=page.replace('Main Production submission · Master v2.1','Main Production submission · Master v2.2')

replacements={
    '14 changes applied · 4 clarifications pending · course text preserved':'14 earlier changes + 4 clarifications applied · course text preserved',
    'Master v2.1 active · v2.0 and v1.10 archived':'Master v2.2 active · v2.1, v2.0 and v1.10 archived',
    '<td>Four remaining clarifications</td><td>Reranking approval status, ACC attribution, three-case metric precision and held-out access wording remain open.</td><td>This review records them without changing the approved Master or study.</td>':'<td>Four approved clarifications</td><td>Reranking approval status, ACC attribution, three-case buyer metric and held-out access are clarified in active Master v2.2.</td><td>Seven exact body replacements; the existing study counts and limits are retained. No result, live activation or faculty agreement is implied.</td>',
    'Confirm the course scope and resolve the four document clarifications before presenting them as closed.':'Confirm the course scope and collect the actual buyer baseline. The four wording clarifications are applied; empirical and deployment evidence remain pending.',
    'The fourteen Master changes did not automatically rewrite the course bodies.':'Neither Master revision rewrites the preserved course bodies.',
}
for before,after in replacements.items():
    assert before in page,before;page=page.replace(before,after)
page=page.replace('Master v2.1','Master v2.2').replace('SAQR_MASTER_PROPOSAL_V2_1_2026-10-19','SAQR_MASTER_PROPOSAL_V2_2_2026-10-20')
page=page.replace('../2026-10-19-master-v2-manzoor-gap-proposal/full-proposed.html#master-section-','../2026-10-20-master-clarifications/full-proposed.html#master-section-')
# Restore exact v2.1 labels inside the newly added Before columns after current-label substitution.
page=page.replace('Before · exact archived Master v2.2','Before · exact archived Master v2.1')
for key,value in preserved.items():page=page.replace('@@PRESERVED_'+key+'@@',value)
assert not re.search(r'@@PRESERVED_',page)
assert re.search(r'<article\b[\s\S]*?</article>',page).group(0)==preserved['COURSE']
assert page.count('class="adopted-change"')==18
assert '4 clarifications pending' not in page
assert page[page.index('<script'):]==original_page[original_page.index('<script'):], 'Interaction script unchanged'
(REVIEW/'index.html').write_text(page)

old_pending=audit.pop('pendingClarifications')
applied_clarifications=[dict(group=g['id'],title=g['title'],status='Applied in Master v2.2',changeIds=[c['id'] for c in approved['changes'] if c['group']==g['id']]) for g in approved['groups']]
audit.update(status='Four approved clarifications applied to Master v2.2; empirical/faculty gates remain',reference=active,
    pendingClarifications=[],appliedClarifications=applied_clarifications,priorPendingClarifications=old_pending,
    courseArticleUnchanged=True,originalBeforeExcerptsUnchanged=True,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
data.update(status='All eight exact After excerpts use active Master v2.2; original Before excerpts unchanged',
    scope='Approved Master v2.2 adoption and professor-comparison synchronization; course bodies preserved',activeMaster=active,
    preservedPriorVersion=str((GOV/'before'/str(REVIEW.relative_to(ROOT))).relative_to(ROOT)),pendingClarifications=[],
    appliedClarifications=applied_clarifications,htmlSha256=sha(page.encode()))
for c in data['comparisons']:
    assert c['beforeHtml'] in page
    assert c['afterHtml'] in page
write_json(REVIEW/'exact-feedback-comparison.json',data)
write_json(REVIEW/'consistency-audit.json',audit)
layout=read_json(REVIEW/'feedback-layout.json');layout.update(activeMaster=active,htmlSha256=sha(page.encode()),status='Eight-comment navigator and always-visible Before / After retained; current source v2.2')
write_json(REVIEW/'feedback-layout.json',layout)
recon.update(status='Five retained documents reconciled to active Master v2.2; course bodies unchanged',comparisonTarget=active,
    originalTabsUnchanged=False,approvedMasterRevision=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
write_json(REVIEW/'five-tab-reconciliation.json',recon)
manifest=read_json(REVIEW/'review-manifest.json');manifest.update(status='Comprehensive Master v2.2 / professor / five-document comparison; four clarifications applied',
    artifactSha256=sha(page.encode()),masterAuthority=active,pendingClarifications=[],appliedClarifications=applied_clarifications,
    adoptedChanges=21,adoptedChangeGroups=dict(priorV2_1=14,currentV2_2=4,currentBodyReplacements=7),
    notApplied=['No course bodies, runtime, other-chat code/configuration/governance, live controls or exports changed.'],
    record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
for coverage in manifest['coverage']:
    coverage['status']=audit['comments'][int(coverage['comment'])-1]['status']
write_json(REVIEW/'review-manifest.json',manifest)

# Mark the approved preview adopted; keep its exact changes/scope JSON and full source bytes immutable.
for filename in ['index.html','full-proposed.html']:
    p=NEW_REVIEW/filename;s=p.read_text()
    s=s.replace('Exact proposed wording. Active Master v2.1 is unchanged. Proposed v2.2 takes effect only after approval.',
        'Approved and applied 20 October 2026. Master v2.2 is active; exact v2.1 source, reader and lock are archived. Course text is preserved.')
    s=s.replace('REVIEW ONLY · NOT APPLIED','APPROVED · APPLIED TO MASTER V2.2')
    s=s.replace('Separate review artifact. No active proposal, application, course body, export or other chat’s work has been changed.',
        'Applied adoption record. Active Master v2.2 contains the approved wording; course bodies, layout, exports and other chat’s reranking work remain preserved.')
    if filename=='index.html':
        s=s.replace('AFTER · EXACT PROPOSED WORDING','AFTER · EXACT ACTIVE V2.2 WORDING')
        s=s.replace('<strong>Decision needed:</strong> approve these exact four fixes and their required synchronization. The active Master remains v2.1 until that approval is given.',
            '<strong>Applied:</strong> the four fixes and required synchronization are complete in Master v2.2. Buyer observations and faculty decisions remain pending. <a href="../2026-10-19-ai-in-production-revision/index.html#feedback">Open updated professor comparison ↗</a>')
        s=s.replace('What approval would change','Approved scope · applied')
        s=s.replace('Publish Master v2.2 with exactly','Applied: Master v2.2 contains exactly').replace('archive v2.1 unchanged. Preserve the existing','v2.1 is archived unchanged. The existing')
        s=s.replace('adoption-status sentence and all remaining source wording.</p>','adoption-status sentence and all remaining source wording are preserved.</p>')
    else:
        s=s.replace('Full proposed Master v2.2','Active Master v2.2 · approved reading')
        s=s.replace('<strong>Unapproved candidate.</strong> The approved/archived wording in this complete reading is the proposed state after adoption. No new source is active and no archive has been made.',
            '<strong>Active approved source.</strong> This complete reading matches Master v2.2. v2.1 is archived with original bytes. <a href="http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation">Open active project tab ↗</a>')
    p.write_text(s)
write_json(NEW_REVIEW/'ADOPTION.json',dict(status='Applied',date='2026-10-20',activeMaster=active,
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),archiveRecord=lock['archiveRecord'],
    approvedChangesSha256=sha((NEW_REVIEW/'changes.json').read_bytes()),professorReview='docs/reviews/2026-10-19-ai-in-production-revision/index.html#feedback'))

# The older abbreviated review remains a dated v2.1 review; add a clear successor notice.
p=ROOT/'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/index.html';s=p.read_text()
needle='<main id="content">';assert s.count(needle)==1
s=s.replace(needle,needle+'<p class="notice"><strong>Dated v2.1 review retained as history.</strong> Master v2.2 now applies the four clarifications identified here. <a href="../2026-10-19-ai-in-production-revision/index.html#feedback">Open the current professor comparison ↗</a>. The fourteen dated before/after records below remain unchanged.</p>',1)
p.write_text(s)
write_json(GOV/'REVIEW_SYNC.json',dict(status='Applied',currentReview=str((REVIEW/'index.html').relative_to(ROOT)),
    exactAfterExcerpts=8,originalBeforeExcerptsPreserved=8,originalCourseArticleSha256=sha(preserved['COURSE'].encode()),
    priorFourteenPairRecordPreserved=True,historicalBuildEvidencePreserved=True,interactionScriptUnchanged=True,
    approvedFixes=4,approvedBodyReplacements=7,pendingWordingClarifications=0,empiricalAndFacultyGatesRemain=True))
print(json.dumps({'professorComments':8,'appliedClarifications':4,'priorHistoryPreserved':True}))

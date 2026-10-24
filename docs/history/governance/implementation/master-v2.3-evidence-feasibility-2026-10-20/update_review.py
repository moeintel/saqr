"""Synchronize current professor excerpts; preserve original Before and dated history."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
REVIEW=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
APPROVAL=ROOT/'docs/reviews/2026-10-20-master-evidence-feasibility'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,s):self.parts.append(s)
    def handle_starttag(self,t,a):
        if t in {'div','p','tr','td','th','h2','h3','h4','li','br'}:self.parts.append(' ')
    def handle_endtag(self,t):self.parts.append(' ')
def plain(s):
    p=Plain();p.feed(s);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
def bullets(items):return '<ul>'+''.join('<li>'+escape(x)+'</li>' for x in items)+'</ul>'

lock=read(ROOT/'docs/governance/reference-v2.3/SOURCE_LOCK.json')
active=dict(path=lock['canonicalPath'],version='2.3',sha256=lock['canonicalSha256'])
approved=read(APPROVAL/'changes.json');edits=read(GOV/'PROJECTION_REPLACEMENTS.json')
reader=read(ROOT/lock['readerProjection']['path'])
data=read(REVIEW/'exact-feedback-comparison.json');audit=read(REVIEW/'consistency-audit.json')
assert data['activeMaster']['version']=='2.2'
page=(REVIEW/'index.html').read_text();original_page=page
script_at=page.index('<script');script=page[script_at:];page=page[:script_at]
preserved={}
def protect(a,b,key,include_end=True):
    global page
    start=page.index(a);end=page.index(b,start)+(len(b) if include_end else 0)
    preserved[key]=page[start:end];page=page[:start]+'@@'+key+'@@'+page[end:]
protect('<article','</article>','COURSE')
protect('<h2>Four clarifications applied in Master v2.2</h2>','<section id="panel-sources"','DATED_CHANGES',False)
protect('<details class="historical-build">','</details>','HISTORICAL_BUILD')

for c in data['comparisons']:
    old=c['afterHtml'];after=old
    for e in edits:
        if e['before'] in after:after=after.replace(e['before'],e['after'])
    if c['comment']==6:
        section=reader['sections'][10]
        after+='<div class="master-excerpt-heading">Master v2.3 §11 · '+escape(section['title'])+'</div>'+section['html']
        c['afterSections']=[6,11]
    after=after.replace('Master v2.2','Master v2.3')
    assert page.count(old)==1,('Excerpt count',c['comment'])
    page=page.replace(old,after,1)
    c.update(afterHtml=after,afterText=plain(after),afterTextSha256=sha(plain(after).encode()),
             afterProvenance=dict(source=lock['readerProjection']['path'],masterSha256=active['sha256'],version='2.3'))

updates={
1:dict(status='Illustration added; evidence pending',tone='open',provides=[
    'Industry evidence and substantial SAP / Keelvar overlap remain acknowledged; no unsupported product limitation is claimed.',
    'The commencement event-company situation is explicitly motivating, with constructed photography details separated from user-supplied facts.',
    'The three-case / two-buyer baseline and matched usability plan remain proposals, with actual tools and difficulties to document.'],remaining=[
    'Actual workflow records, available tools/functions, specific difficulty and buyer effort have not been collected for the commencement situation.',
    'No observed saving, local problem size or demonstrated reason to replace SAP is established.']),
2:dict(status='Course mapping prepared; confirmation needed',tone='confirm',provides=[
    'The reliability question connects five-role sourcing to serving, persistent execution, monitoring, recovery, security and full cost.',
    'An eleven-area course mapping and three faculty discussion decisions are explicit in §3.',
    'One managed model-serving container is a conditional proposed responsibility, not a deployed service; live Outlook remains staged.'],remaining=[
    'Confirm expected serving depth, the replay/sandbox boundary and the thirteen-section structure with Manzoor.',
    'Record actual faculty dates and attribution decisions; no faculty acceptance is assumed.']),
3:dict(status='Explanation addressed',tone='addressed',provides=[
    'Production and Applied NLP remain concurrent Fall assessments with separately evaluable contributions.',
    'Production studies the service/runtime; Applied NLP studies language/retrieval/extraction and error analysis.',
    'Later integrated capstone work and SFT/DPO retain separate scope, resources and attribution.'],remaining=[
    'Confirm the actual faculty calendar and applicable reuse/attribution conditions.',
    'No independent course body was rewritten by this Master revision.']),
4:dict(status='Worked method and scoring added; evidence pending',tone='confirm',provides=[
    'The five-role method now links the constructed photography task to the commencement situation without expanding the frozen category scope.',
    'A manual answer key demonstrates a failed must-have, an unknown charge, supported arithmetic and a conditional usable package.',
    'The same 40 episodes, four variants, 240 runs, matched ACC comparison and independent review plan are retained.'],remaining=[
    'Obtain authentic case permissions, buyer participation and reviewer acceptance, then freeze and execute the declared protocol.',
    'The mock offers, prices and expected scores are illustrative; they establish no observed outcome or market price.']),
5:dict(status='Roles and harness explained; serving depth to confirm',tone='confirm',provides=[
    'All five specialist contracts and buyer controls share one durable case and replaceable Model Service.',
    'The application, common harness and model-facing responsibilities are explicit, with deterministic execution and commercial gates.',
    'The managed endpoint candidate adds configuration/validation ownership; it does not create five serving models or promise GPU optimization.'],remaining=[
    'Confirm course terminology and expected serving depth with Manzoor.',
    'The conditional endpoint needs actual compatibility, quality, accounting and resource validation before use.']),
6:dict(status='Costed conditional deployment plan adopted',tone='confirm',provides=[
    'The same API/case-worker arrangement, finite collection separation and proposed operating owners remain explicit.',
    'The proposed CPU host is costed; IFM/K2-Horizon-7B on one managed A10G endpoint is an unvalidated candidate.',
    '§11 separates verified tariff sources, the assumed 120-hour envelope, full-cost unknowns and the unchanged USD 400 ceiling.'],remaining=[
    'No account/region allocation, model memory/interface fit, complete cost forecast, target restoration or participant acceptance is established.',
    'Provider instance-time charges must be reconciled separately from per-call receipts; application allowances do not cap a cloud bill.']),
7:dict(status='Tailored lifecycle and template added',tone='confirm',provides=[
    'The evidence → versioned candidate → replay → release/recovery → monitoring loop remains specific to all five roles.',
    'The unexecuted sample manifest links role contracts, model/runtime identity, permissions/splits, contrasts, usage, review and release decisions.',
    'Actual hashes, permissions, results and approvals remain null; later training remains separate.'],remaining=[
    'Complete the applicable manifest fields and actual operating/release evidence when real batches run.',
    'The template is not an experiment, automated monitor or deployed lifecycle control.']),
8:dict(status='Provider-specific policy added; admission pending',tone='confirm',provides=[
    'The sourcing-specific threat, enforcement and verification table is retained.',
    'The candidate provider’s published log and DPA conditions are attributed explicitly, with actual account terms and locations to check.',
    'Confidential dispatch remains held until data-owner acceptance and payload/log, access, retention/deletion and recovery checks pass.'],remaining=[
    'Confirm actual contractual, processing/log location, reuse/training and diagnostic conditions for both providers.',
    'Verify the controls and data-owner decision; no zero-log retention, included Enterprise contract or UAE residency is assumed.'])}
for i,u in updates.items():
    c=audit['comments'][i-1]
    a=page.index('id="feedback-comment-'+str(i)+'"');b=page.index('<div class="feedback-comparison-title">',a)
    card=page[a:b]
    assert bullets(c['provides']) in card and bullets(c['remaining']) in card,i
    old_status='<span class="review-status '+c['tone']+'">'+escape(c['status'])+'</span>'
    new_status='<span class="review-status '+u['tone']+'">'+escape(u['status'])+'</span>'
    assert old_status in card,i
    card=card.replace(bullets(c['provides']),bullets(u['provides']),1).replace(bullets(c['remaining']),bullets(u['remaining']),1).replace(old_status,new_status,1)
    page=page[:a]+card+page[b:];c.update(u)
    if i==6:c['sections']=[6,11]
    data['comparisons'][i-1].update(status=u['status'],remaining=u['remaining'])

current='<h2>Thirteen replacements applied in Master v2.3</h2><p>Approved 20 October 2026: exactly thirteen body replacements and two cover edits, including the conditional endpoint plan. v2.2 is archived. Course text and the other chat’s reranking work are preserved. Actual buyer evidence, faculty decisions and deployment validation remain pending.</p>'
for c in approved['replacements']:
    current+='<section class="adopted-change" id="applied-v23-'+c['id']+'"><p class="audit-meta">MASTER V2.3 · APPROVED AND APPLIED 20 OCTOBER 2026</p><h3>§'+str(c['section'])+' · '+escape(c['title'])+'</h3><div class="diff-row"><div class="diff-box"><span class="label">Before · exact archived Master v2.2</span><div class="exact-quotation" style="white-space:pre-wrap">'+escape(c['before'])+'</div></div><div class="diff-box after"><span class="label">After · exact active Master v2.3</span><div class="exact-quotation" style="white-space:pre-wrap">'+escape(c['after'])+'</div></div></div></section>'
current+='<p><a href="../2026-10-20-master-evidence-feasibility/index.html">Approved v2.3 adoption record ↗</a> · <a href="../2026-10-20-master-evidence-feasibility/full-proposed.html">Full active Master v2.3 ↗</a></p><h2>Dated revision history · preserved below</h2><p>The following v2.2 and v2.1 records retain the exact wording and authority labels from their adoption dates.</p>'

recon=read(REVIEW/'five-tab-reconciliation.json');old_recon=read(REVIEW/'five-tab-reconciliation.json')
row=recon['rows'][0];row['status']='Main Production submission · Master v2.3'
row['difference'][0]=['Revision applied','Thirteen approved replacements and two cover edits are applied in v2.3. The commencement details and scoring are illustrative; the endpoint remains conditional.']
row['action'][1]=['Collect the evidence','Complete the permitted buyer baseline, actual provider/host checks, full cost forecast and review/deployment evidence; proposed values are not results.']
row['action'][2]=['Preserve history','Keep v2.2, v2.1, v2.0 and v1.10 archives and original adoption records.']
def recon_list(items):return '<ul class="reconciliation-bullets">'+''.join('<li><strong>'+escape(a)+'.</strong> '+escape(b)+'</li>' for a,b in items)+'</ul>'
for old,new in zip(old_recon['rows'],recon['rows']):
    for key in ['matches','difference','action']:
        if old[key]!=new[key]:
            assert recon_list(old[key]) in page,(old['key'],key)
            page=page.replace(recon_list(old[key]),recon_list(new[key]),1)

page=page.replace('Master v2.2','Master v2.3').replace('SAQR_MASTER_PROPOSAL_V2_2_2026-10-20','SAQR_MASTER_PROPOSAL_V2_3_2026-10-20')
page=page.replace('Master v2.3 active · v2.1, v2.0 and v1.10 archived','Master v2.3 active · v2.2, v2.1, v2.0 and v1.10 archived')
page=page.replace('14 earlier changes + 4 clarifications applied · course text preserved','13 replacements + 2 cover edits applied · prior revisions preserved · course text unchanged')
page=page.replace(' · approved source, unchanged',' · exact active approved source')
page=page.replace('../2026-10-20-master-clarifications/full-proposed.html#master-section-','../2026-10-20-master-evidence-feasibility/full-proposed.html#master-section-')
page=page.replace('<td>Four approved clarifications</td><td>Reranking approval status, ACC attribution, three-case buyer metric and held-out access are clarified in active Master v2.3.</td><td>Seven exact body replacements; the existing study counts and limits are retained. No result, live activation or faculty agreement is implied.</td>',
    '<td>Approved v2.3 revision</td><td>Commencement illustration, worked scoring, course mapping, a conditional costed endpoint plan, a sample manifest and provider admission are explicit.</td><td>Thirteen exact body replacements and two cover edits; all study counts and limits are retained. Evidence, compatibility and faculty decisions remain pending.</td>')
page=page.replace('The four wording clarifications are applied; empirical and deployment evidence remain pending.','The approved v2.3 wording is applied; empirical evidence, faculty acceptance and deployment validation remain pending.')
page=page.replace('@@DATED_CHANGES@@',current+preserved['DATED_CHANGES'])
for key in ['COURSE','HISTORICAL_BUILD']:page=page.replace('@@'+key+'@@',preserved[key])
assert '@@' not in page
page+=script
assert page[page.index('<script'):]==script
assert re.search(r'<article\b[\s\S]*?</article>',page).group()==preserved['COURSE']
assert preserved['DATED_CHANGES'] in page and preserved['HISTORICAL_BUILD'] in page
(REVIEW/'index.html').write_text(page)
for c in data['comparisons']:
    assert c['beforeHtml'] in page and c['afterHtml'] in page,c['comment']
    assert c['afterText']==plain(c['afterHtml'])
audit.update(status='Approved Master v2.3 revision applied; authentic evidence/faculty/deployment gates remain',reference=active,
    record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),courseArticleUnchanged=True,originalBeforeExcerptsUnchanged=True,
    appliedV2_3ReplacementIds=[c['id'] for c in approved['replacements']])
data.update(status='All eight exact After excerpts use active Master v2.3; original Before excerpts unchanged',
    activeMaster=active,scope='Approved thirteen-replacement v2.3 adoption; course bodies preserved',
    preservedPriorVersion=str((GOV/'before'/str(REVIEW.relative_to(ROOT))).relative_to(ROOT)),htmlSha256=sha(page.encode()),
    appliedV2_3ReplacementIds=[c['id'] for c in approved['replacements']])
write(REVIEW/'consistency-audit.json',audit);write(REVIEW/'exact-feedback-comparison.json',data)
layout=read(REVIEW/'feedback-layout.json');layout.update(activeMaster=active,htmlSha256=sha(page.encode()),status='Eight-comment navigator and always-visible Before / After retained; current source v2.3');write(REVIEW/'feedback-layout.json',layout)
# Reconciliation body prose gets only the current authority version in unchanged rows.
def version_strings(x):
    if isinstance(x,str):return x.replace('Master v2.2','Master v2.3')
    if isinstance(x,list):return [version_strings(v) for v in x]
    if isinstance(x,dict):return {k:version_strings(v) for k,v in x.items()}
    return x
recon['rows']=version_strings(recon['rows']);recon.update(status='Five retained documents reconciled to active Master v2.3; course bodies unchanged',comparisonTarget=active,approvedMasterRevision=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
write(REVIEW/'five-tab-reconciliation.json',recon)
manifest=read(REVIEW/'review-manifest.json');manifest.update(status='Comprehensive Master v2.3 / professor / five-document comparison; approved revision applied',
    artifactSha256=sha(page.encode()),masterAuthority=active,adoptedChanges=34,
    adoptedChangeGroups=dict(priorV2_1BodyReplacements=14,priorV2_2BodyReplacements=7,currentV2_3BodyReplacements=13),
    record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
    notApplied=['No course bodies, runtime, other-chat work, paid deployment, live controls or exports changed.'])
for coverage in manifest['coverage']:coverage['status']=audit['comments'][int(coverage['comment'])-1]['status']
write(REVIEW/'review-manifest.json',manifest)

# The exact approval JSON, candidate text, diff, provenance and source snapshots stay immutable.
for name in ['index.html','full-proposed.html']:
    p=APPROVAL/name;s=p.read_text()
    s=s.replace('SAQR / MANZOOR REVIEW / PROPOSED MASTER V2.3','SAQR / MANZOOR REVIEW / ACTIVE MASTER V2.3')
    s=s.replace('REVIEW ONLY · NOT APPLIED','APPROVED · APPLIED TO MASTER V2.3')
    s=s.replace('20 October 2026 · Active v2.2 preserved · 13 body replacements + 2 cover edits','Approved 20 October 2026 · v2.3 active · v2.2 archived · 13 body replacements + 2 cover edits')
    s=s.replace('Concrete examples and a costed candidate. Evidence and decisions still pending remain visible.','Approved wording is active. The endpoint remains conditional; actual evidence and external decisions remain pending.')
    s=s.replace('Separate editable review. No active proposal, course text, product behavior or other chat’s work has been changed.','Applied adoption record. Master v2.3 is active; v2.2 is archived. Course text, product behavior, exports and the other chat’s reranking work remain preserved.')
    if name=='index.html':
        s=s.replace('CURRENT STEP · REVIEW THE EXACT REVISION','CURRENT STATUS · APPROVED REVISION APPLIED')
        s=s.replace('After is the exact proposed replacement.','After is the exact approved replacement now active in v2.3.')
        s=s.replace('BEFORE · EXACT ACTIVE WORDING','BEFORE · EXACT ARCHIVED V2.2 WORDING')
        s=s.replace('AFTER · EXACT PROPOSED WORDING','AFTER · EXACT ACTIVE V2.3 WORDING')
        s=s.replace('What approval would apply','Approved scope · applied')
        s=s.replace('Adopt exactly these 13 body replacements and two cover edits as Master v2.3, archive v2.2 unchanged, and synchronize only the current reference/professor-review representations listed below. This approves proposal wording and the conditional candidate plan; it does not authorize paid deployment or live operations.',
            'Applied exactly these 13 body replacements and two cover edits as active Master v2.3. v2.2 is archived unchanged; the required current references and professor comparison are synchronized. The approval covers proposal wording and the conditional candidate plan; it authorizes no paid deployment or live operations.')
        s=s.replace('<strong>Approval boundary:</strong> active Master v2.2 remains unchanged.','<strong>Applied:</strong> Master v2.3 is active; the original v2.2 bytes remain unchanged in the archive. <a href="../2026-10-19-ai-in-production-revision/index.html#feedback">Open the updated professor comparison ↗</a>.')
    else:
        s=s.replace('Full proposed Master v2.3','Active Master v2.3 · approved reading')
        s=s.replace('<strong>Unapproved full reading.</strong> Cover adoption/archive wording shows the state after approval only. Active Master is still v2.2.',
            '<strong>Active approved source.</strong> This reading matches Master v2.3. v2.2 is archived with exact source, reader and lock bytes. The model endpoint is a conditional plan; no deployment or result is claimed. <a href="http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation">Open active Master tab ↗</a>')
    p.write_text(s)
write(APPROVAL/'ADOPTION.json',dict(status='Applied',date='2026-10-20',activeMaster=active,
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),archiveRecord=lock['archiveRecord'],
    approvedChangesSha256=sha((APPROVAL/'changes.json').read_bytes()),
    professorReview='docs/reviews/2026-10-19-ai-in-production-revision/index.html#feedback'))
v=read(APPROVAL/'verification.json');v.update(status='Approved and applied; active Master v2.3',activeMaster=active,
    historicalPreviewChecks=v.pop('browserChecks',None),adoptionRecord='ADOPTION.json',
    preservationNote='Original preview checks describe pre-adoption v2.2. Exact adoption checks are recorded separately in the v2.3 governance record.')
write(APPROVAL/'verification.json',v)
write(GOV/'REVIEW_SYNC.json',dict(status='Applied',exactAfterExcerpts=8,originalBeforeExcerptsPreserved=8,
    originalCourseArticleSha256=sha(preserved['COURSE'].encode()),priorRevisionHistoryPreserved=True,
    historicalBuildEvidencePreserved=True,interactionScriptUnchanged=True,approvedBodyReplacements=13,coverEdits=2,
    empiricalFacultyAndDeploymentGatesRemain=True))
print(json.dumps({'professorComments':8,'priorHistoryPreserved':True,'active':'2.3'}))

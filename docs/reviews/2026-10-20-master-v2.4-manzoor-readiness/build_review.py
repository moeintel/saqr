# Current excerpts are maintained by the approved v2.6 adoption; retain the dated baseline.
"""Read-only readiness review. Writes only inside this new review directory."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast, hashlib, json, re, subprocess

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
if (ROOT/'docs/governance/implementation/master-v2.5-simple-example-2026-10-20/APPROVED_SCOPE.json').exists():
    raise SystemExit('This dated review was synchronized by the approved v2.5 adoption. Preserve its current excerpts and original review baseline; do not regenerate it.')
SOURCE=ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'
PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
lock=read(ROOT/'docs/governance/reference-v2.6/SOURCE_LOCK.json')
assert sha(SOURCE)==lock['canonicalSha256']
source=SOURCE.read_text();feedback=read(PROF/'consistency-audit.json');comparison=read(PROF/'exact-feedback-comparison.json')
assert feedback['reference']['version']==comparison['activeMaster']['version']=='2.4'
assert comparison['activeMaster']['sha256']==lock['canonicalSha256']
blocks=source.split('\n\n')
def block(prefix):
    matches=[p for p in blocks if p.startswith(prefix)]
    assert len(matches)==1,(prefix,len(matches))
    return matches[0].strip()
def span(start,end):
    assert source.count(start)==source.count(end)==1
    return source[source.index(start):source.index(end)].strip()

# Use only the approved review's pure renderer; never run an adoption/build script.
renderer=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py'
nodes=[n for n in ast.parse(renderer.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}]
env={'escape':escape,'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(renderer),'exec'),env)
render=env['render']

paths=subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
paths=set(p for p in paths if p and not p.startswith(str(OUT.relative_to(ROOT))+'/'))
parallel=set(read(ROOT/'docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/PARALLEL_WORK_BASELINE.json'))
paths|=parallel
baseline_path=OUT/'preservation-baseline.json'
if not baseline_path.exists():
    dump('preservation-baseline.json',dict(recorded='2026-10-20',scope='Current non-ignored repository files and parallel-work inventory; only this separate review excluded.',files={p:sha(ROOT/p) for p in sorted(paths) if (ROOT/p).is_file()},parallelInventory=sorted(parallel)))
baseline=read(baseline_path)

rows=[
dict(number=1,title='Problem evidence',status='Still open · local evidence',tone='open',
    judgement='The problem is clear, and existing products are acknowledged. The missing part is proof that the intended buyers still face a material difficulty in their actual workflow.',
    beforeMeeting=['Bring at least one permitted, redacted real case: the tools/functions available, work done manually and a specific unresolved difficulty. Record only known timings; label recalled estimates.', 'The commencement story gives a setting. The constructed photography request and mock prices do not supply that evidence. The planned three-case/two-buyer study is not a collected baseline.'],
    later=['Complete the declared paired baseline before claiming reduced buyer work. If it finds no material gap, revise the value hypothesis; do not claim SAP lacks a feature.'],
    gate='Evidence gap to address before presenting the problem as established.',
    excerpts=[('§2 · full current problem section',span('## 2. Problem Definition','## 3. Objectives and research questions'))]),
dict(number=2,title='Connection to AI in Production',status='Wording addressed · faculty decision',tone='confirm',
    judgement='Yes: the question now connects sourcing to serving, persistent execution, workload, failures, monitoring and cost. ACC is a bounded experiment within that service.',
    beforeMeeting=['Ask Manzoor whether managing one model-serving container plus the persistent service provides the expected serving depth, and whether replay/sandbox correspondence is an acceptable semester boundary.', 'Agree the thirteen-section mapping and any required adjustments. The supplied brief allows adjusted section names/structure after discussion; it does not mandate a particular stack.'],
    later=['Measure actual model quality, latency, operating capacity and full cost. Tests of a fixed language component cannot establish model-serving performance.'],
    gate='A scope decision to discuss, not another generic paragraph to add.',
    excerpts=[('§3 · course question',block('**AI in Production question:**')),('§3 · objectives',span('For this course, I will deploy','The semester deliverable is a desktop service')),('§3 · semester boundary',block('The semester deliverable is a desktop service')),('§3 · assessed result',block('The main course result is'))]),
dict(number=3,title='“Concurrent…” and the academic split',status='Wording addressed',tone='addressed',
    judgement='The timing and contribution split are now understandable: two independently assessed Fall contributions and later capstone work.',
    beforeMeeting=['Confirm attribution/reuse rules and the actual assessment dates. No further explanation is missing from this passage.'],
    later=['Attribute inherited infrastructure, shared data and AI assistance under the agreed assessment rules.'],
    gate='Explanation addressed; faculty agreement is separate.',
    excerpts=[('§3 · academic contribution table',block('| Academic work |')),('§12 · independent NLP study',block('Use permitted fixed documents/replayed messages'))]),
dict(number=4,title='Explain the proposed method',status='Method explained · access and review pending',tone='confirm',
    judgement='The five-step method and usable-package scoring answer the explanation request. The remaining uncertainty is whether the proposed data and review work can be secured and executed.',
    beforeMeeting=['Be ready to identify the intended source of permitted cases, the two buyers and an experienced reviewer; keep unconfirmed participants explicit.', 'Discuss the workload of forty episodes, 240 controller runs and eighty second-scored outputs. These are proposed counts, not completed work.'],
    later=['Freeze actual case rubrics, evidence permissions, grouped splits, variants and configuration before held-out execution. Preserve failures, unknowns and incomplete outcomes.'],
    gate='Method description addressed. Data access and review capacity remain feasibility dependencies.',
    excerpts=[('§4 · constructed five-role walkthrough',span('### Worked sourcing method','### Recorded implementation status')),('§9 · scoring rule',block('Freeze a per-case rubric defining')),('§9 · main run count',block('The main study is')),('§9 · independent review',block('The author scores all 240 outcomes.'))]),
dict(number=5,title='Layers, harnesses and agent roles',status='Wording addressed · focus to confirm',tone='confirm',
    judgement='The proposal now names the application-facing, harness and model-facing work; §4 defines all five roles and buyer controls. The model proposes work while code enforces arithmetic and authority.',
    beforeMeeting=['Confirm that Manzoor accepts this engineering focus and his intended meaning of northbound/southbound. If he expects another level of inference or infrastructure optimization, settle that scope explicitly.', 'Use the §4 role table and §5 layer table during the discussion; adding another general architecture explanation would repeat what is already there.'],
    later=['Demonstrate the named role contracts, bounded execution, recovery and measured model interface on the target environment.'],
    gate='Same serving-depth decision as comment 2; not a separate evidence claim.',
    excerpts=[('§5 · language work versus code',block('Language models interpret requests')),('§5 · three responsibilities',block('| Layer |')),('§5 · shared role harness',block('The five agents are software roles')),('§5 · managed-serving boundary',block('The conditional managed endpoint'))]),
dict(number=6,title='Deployment, orchestrator and owners',status='Concrete plan · feasibility unverified',tone='confirm',
    judgement='The generic deployment criticism is answered by a specific API/case-worker arrangement, separate collection mode, candidate host/model and proposed owners. Those choices remain conditional.',
    beforeMeeting=['Bring a credible Stage 1 feasibility plan for the exact model/container/interface, host region, accepted owners and complete cost forecast. A small permitted development check would strengthen it; this review does not require buying or deploying before the meeting.', 'The supplied 3 October LMS calendar lists implementation v1 on 29 October, final implementation on 18 November and beta feedback on 29 November. Reconcile the Master’s conditional four-week sequence with those dates and any revised agreement. The calendar timezone and detailed later instructions remain unconfirmed.'],
    later=['Record the pinned endpoint/image/regions, measured capacity, billable initializing/idle time, actual costs, authentication and successful restore/rollback rehearsal.'],
    gate='Feasibility and scheduling decisions remain; a preliminary proposal does not require a complete commercial quotation.',
    excerpts=[('§6 · where orchestration runs',block('Docker Compose runs the FastAPI application')),('§6 · candidate infrastructure',block('The CPU candidate is')),('§6 · candidate validation',block('Both candidates are unvalidated.')),('§6 · owners',block('| Owner |')),('§11 · cost assumption',block('This uses the candidates in §6')),('§13 · schedule status',block('The following four weeks are a planning sequence'))]),
dict(number=7,title='Tailored LLMOps / MLOps',status='Tailored plan addressed · operating proof later',tone='addressed',
    judgement='The lifecycle is now tied to Saqr artifacts, a concrete quotation change, review triggers and promotion/rollback gates. It is no longer just a generic list of tools.',
    beforeMeeting=['Present the lifecycle and sample manifest as the proposed operating method. The template’s null hashes/results/approvals must not be shown as a completed run.', 'Confirm which lifecycle demonstration he expects for the semester. The supplied brief asks when retraining is appropriate; it does not say every project must train a model.'],
    later=['Populate a real versioned development/run record, review the batch and demonstrate the release/recovery decision. Later SFT/DPO requires its separately stated data, compute and evaluation scope.'],
    gate='No further generic pipeline text is needed. Execution evidence belongs to the agreed implementation milestones.',
    excerpts=[('§8 · five-step lifecycle',span('A release combines code','For example, a quotation-prompt update')),('§8 · Saqr-specific change check',block('For example, a quotation-prompt update')),('§8 · manifest status',block('Configuration moves from draft')),('§8 · triggers and owners',block('| Trigger |')),('§8 · promotion rule',block('Promotion requires every critical-control check'))]),
dict(number=8,title='Security, privacy and responsible AI',status='Tailored plan addressed · data admission later',tone='addressed',
    judgement='The sourcing-specific risks, controls and tests answer the generic-security criticism. The proposal also states who must approve data use and what needs verification.',
    beforeMeeting=['State which data class is intended for the semester. Until actual permission and provider acceptance exist, the proposal restricts work to permitted constructed or appropriately redacted inputs.', 'Treat provider documentation as a published statement, not proof of your account’s terms, custom logs or data-owner acceptance.'],
    later=['Obtain the data-owner/provider decisions and verify payload/log minimization, access denials, encrypted restore and retention/deletion before confidential use.'],
    gate='Tailoring is addressed in writing. Verified confidential-data readiness is a later admission gate.',
    excerpts=[('§10 · sourcing threats, controls and tests',block('| Sourcing risk |')),('§10 · permission boundary',block('Requests can contain employee information')),('§10 · actual data sent',block('Send only current task requirements')),('§10 · retention and deletion',block('| Proposed retention |'))]),
]

class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,s):self.parts.append(s)
def plain(value):
    p=Text();p.feed(value);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
def bullets(items):return '<ul>'+''.join('<li>'+escape(s)+'</li>' for s in items)+'</ul>'
for row in rows:
    original=comparison['comparisons'][row['number']-1]
    row.update(professorComment=feedback['comments'][row['number']-1]['quote'],beforeHtml=original['beforeHtml'],beforeText=original['beforeText'],beforeTextSha256=original['beforeTextSha256'],beforeProvenance=original['beforeProvenance'])
    row['afterExcerpts']=[]
    for label,value in row.pop('excerpts'):
        assert source.count(value)==1,label
        start=source.index(value)
        row['afterExcerpts'].append(dict(label=label,markdown=value,html=render(value),sourcePath=str(SOURCE.relative_to(ROOT)),sourceLine=source[:start].count('\n')+1,sourceSha256=lock['canonicalSha256'],excerptSha256=hashlib.sha256(value.encode()).hexdigest()))
    row['afterHtml']=''.join('<div class="excerpt"><p class="excerpt-source">'+escape(x['label'])+' · <a href="/docs/reference/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md">source line '+str(x['sourceLine'])+'</a></p>'+x['html']+'</div>' for x in row['afterExcerpts'])

dump('review.json',dict(date='2026-10-20',status='Read-only independent review; no replacement wording proposed or applied',activeMaster=dict(version='2.4',path=str(SOURCE.relative_to(ROOT)),sha256=lock['canonicalSha256']),comparisonBasis=dict(before='Original on-screen AI in Production course wording captured 19 October 2026; unchanged exact excerpts from the comprehensive review.',after='Selected exact excerpts from active Master v2.4. This is not a v2.3-versus-v2.4 editing diff.',review='New assessment outside the quoted text; not faculty approval or a new result.'),rows=rows))

titles=['Problem evidence','Course connection','Academic split','Proposed method','Layers and harness','Deployment and owners','LLMOps pipeline','Security and privacy']
rail='<aside class="rail"><p class="eyebrow">EIGHT COMMENTS</p><a href="#summary">Start with the verdict</a>'+''.join('<a href="#comment-'+str(row['number'])+'"><span>'+str(row['number']).zfill(2)+'</span>'+escape(titles[row['number']-1])+'</a>' for row in rows)+'<a href="#priorities">Before the discussion</a><a href="#sources">Sources and checks</a></aside>'
summary='<section id="summary"><p class="eyebrow">READINESS REVIEW / 20 OCTOBER 2026</p><h1>Master v2.4 → Manzoor’s comments</h1><p class="lead">Ready for a focused discussion. The main remaining gap is real buyer evidence; the main scope decision is whether the proposed serving and sandbox work meet his expectations.</p><p>Most of the explanation requests are answered in the text. That does not establish faculty agreement, a collected baseline or a validated deployment.</p><div class="key"><p><strong>His comment</strong><span>Exact feedback excerpt.</span></p><p><strong>Before</strong><span>Original course wording captured 19 October.</span></p><p><strong>After</strong><span>Exact selected passages from active Master v2.4.</span></p><p><strong>Review</strong><span>What is addressed and what still needs work.</span></p></div><p class="notice">All eight comments are open below. Before and After are always visible. Proposal, course and existing review text are unchanged; this is a separate assessment.</p><div class="table-wrap"><table class="overview"><thead><tr><th>Comment</th><th>Verdict</th><th>Remaining issue</th></tr></thead><tbody>'
short=[('Local problem not yet evidenced','One genuine case and the planned buyer baseline; no claim that SAP lacks the workflow.'),('Course question now connects','Agree managed-serving depth and replay/sandbox acceptance.'),('Academic split is clear','Confirm reuse/attribution and dates.'),('Method and scoring explained','Secure permitted data, buyers and independent review; check workload.'),('Roles and harness explicit','Confirm the same engineering-focus decision as comment 2.'),('Deployment plan is specific','Validate candidate/resource assumptions and map milestones to dates.'),('Lifecycle now tailored','Real manifests and release/recovery evidence come with implementation.'),('Security now tailored','Actual data-owner/provider decisions and control verification before confidential use.')]
for row,(verdict,missing) in zip(rows,short):
    summary+='<tr><th scope="row"><a href="#comment-'+str(row['number'])+'">'+str(row['number']).zfill(2)+' · '+escape(titles[row['number']-1])+'</a></th><td>'+escape(verdict)+'</td><td>'+escape(missing)+'</td></tr>'
summary+='</tbody></table></div></section>'
cards=''
for row in rows:
    n=row['number']
    cards+='<section class="comment" id="comment-'+str(n)+'"><div class="comment-heading"><h2>'+str(n).zfill(2)+' · '+escape(row['title'])+'</h2><span class="status '+row['tone']+'">'+escape(row['status'])+'</span></div><div class="professor"><p class="label">HIS COMMENT · EXACT EXCERPT</p><blockquote>'+escape(row['professorComment'])+'</blockquote></div><div class="pair"><article class="before"><p class="column-label">BEFORE · EXACT ORIGINAL COURSE WORDING</p><p class="source-label">Captured 19 October · preserved comparison source</p><div class="quotation">'+row['beforeHtml']+'</div></article><article class="after"><p class="column-label">AFTER · EXACT MASTER V2.4 EXCERPTS</p><p class="source-label">Active approved text · selected passages, not new wording</p><div class="quotation">'+row['afterHtml']+'</div></article></div><div class="assessment"><p class="label">MY REVIEW · NOT PART OF THE PROPOSAL</p><p class="judgement">'+escape(row['judgement'])+'</p><div class="assessment-grid"><div><h3>Before you show or discuss it</h3>'+bullets(row['beforeMeeting'])+'</div><div><h3>Later implementation / evidence</h3>'+bullets(row['later'])+'</div></div><p class="gate">'+escape(row['gate'])+'</p></div><p class="more"><a href="../2026-10-19-ai-in-production-revision/index.html#feedback-'+str(n)+'">Existing comprehensive comparison ↗</a> · <a href="../2026-10-20-master-editorial-rewrite/full-proposed.html">Full active Master v2.4 ↗</a></p></section>'

priorities='<section class="closing" id="priorities"><p class="eyebrow">THREE PRIORITIES</p><h2>What I would bring to Manzoor</h2><ol><li><strong>A real buyer example.</strong> The actual tool, manual work and unresolved difficulty, supported by a permitted redacted record. An honest example is more useful here than another explanation of what Saqr will do.</li><li><strong>The course-scope decisions.</strong> Managed model-serving depth, sandbox versus live mail, the thirteen-section mapping and independent NLP attribution. The relevant brief allows a structure change after discussion; acceptance is not recorded yet.</li><li><strong>A feasible delivery plan.</strong> Available cases/people, a reviewer, the endpoint validation gate, remaining effort, full costs and a schedule aligned to the supplied milestones or a revised agreement.</li></ol><p class="notice"><strong>Do not wait for a finished product just to have this discussion.</strong> The supplied proposal brief asks for a meaningful, evidenced problem and a credible production plan. It does not require all 240 runs, a live Outlook connection or completed paid deployment before discussing the proposal. Later milestone details and Manzoor’s expectations still need agreement.</p></section>'
sources='<section class="closing" id="sources"><h2>Sources and preservation</h2>'+bullets(['Active Master v2.4 and its source lock are the authority for the After wording.', 'Professor excerpts and original Before wording are copied exactly from the existing comprehensive comparison; no new rewrite is proposed.', 'The supplied proposal brief/rubric and 3 October calendar inform the distinction between proposal requirements and later delivery evidence. Dates are supplied LMS evidence, not live verification.', 'The v2.4 adoption checks establish exact source/archive/reader copies and software checks; they do not establish empirical outcomes, privacy readiness or faculty approval.'])+'<div class="source-links"><a href="/docs/reference/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md">Active Master source ↗</a><a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md">Supplied proposal brief ↗</a><a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-assignment-calendar-2026-10-03.md">Supplied LMS calendar ↗</a><a href="review.json">Exact excerpt/provenance data ↗</a><a href="verification.json">Unchanged-file checks ↗</a></div><p class="hash">Master source SHA-256: '+lock['canonicalSha256']+'</p></section>'
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Master v2.4 · Manzoor readiness review</title><link rel="stylesheet" href="review.css"></head><body><a class="skip" href="#content">Skip to content</a><header><p class="eyebrow">SAQR / PROFESSOR FEEDBACK / READ-ONLY REVIEW</p><p class="meta">Master v2.4 · Original course Before → current Master After · 20 October 2026</p><span class="read-only">NO PROPOSAL CHANGES</span></header><nav class="toolbar" aria-label="Review navigation"><a href="#summary">Readiness summary</a><a href="#comment-1">Comment · Before · After</a><a href="#priorities">Three priorities</a><a href="http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation">Active Master ↗</a></nav><div class="layout">'+rail+'<main id="content">'+summary+cards+priorities+sources+'</main></div><footer>Independent review only. Active Master, course bodies, existing comparison, runtime and the other chat’s reranking work remain unchanged.</footer></body></html>'
(OUT/'index.html').write_text(html)
changed=[p for p,digest in baseline['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=digest]
checks=dict(status='Read-only review generated; active text unchanged',masterSha256=sha(SOURCE),sourceLockVerified=sha(SOURCE)==lock['canonicalSha256'],comments=8,originalBeforeHtmlExact=all(r['beforeHtml']==comparison['comparisons'][i]['beforeHtml'] for i,r in enumerate(rows)),professorQuotesExact=all(r['professorComment']==feedback['comments'][i]['quote'] for i,r in enumerate(rows)),afterExcerptsVerbatim=all(x['markdown'] in source and x['excerptSha256']==hashlib.sha256(x['markdown'].encode()).hexdigest() for r in rows for x in r['afterExcerpts']),bothColumnsAlwaysVisible='<details' not in html and ' hidden' not in html,allCommentsVisible=True,existingFilesChecked=len(baseline['files']),parallelFilesChecked=len([p for p in parallel if p in baseline['files']]),changedExistingFiles=changed,proposalOrCourseOrExistingReviewChanged=False,rerankingWorkChanged=False,externalSourcesRefreshed=False,note='Reviews supplied/local evidence; no new factual or research result is asserted. Later implementation gates are distinguished from proposal discussion needs.')
assert not changed,changed
dump('verification.json',checks)
print(json.dumps({k:v for k,v in checks.items() if k not in {'masterSha256','note'}},indent=2))

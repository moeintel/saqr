"""Create an isolated editorial review; never adopt or edit product sources."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import difflib
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md'
PROPOSED = OUT / 'proposed-master-v2.4.md'
LOCK = ROOT / 'docs/governance/reference-v2.3/SOURCE_LOCK.json'
PRIOR = ROOT / 'docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20'
sha = lambda data: hashlib.sha256(data).hexdigest()
original, proposed = SOURCE.read_text(), PROPOSED.read_text()
assert sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']
assert not (OUT / 'ADOPTION.json').exists(), 'Preserve adopted review history.'

def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def word_count(value):
    return len(value.split())

def split_sections(value):
    starts = list(re.finditer(r'^## (.+)$', value, re.M))
    blocks = {'cover': value[:starts[0].start()].rstrip()}
    for i, match in enumerate(starts):
        key = re.match(r'(\d+)\.', match[1])
        key = key[1] if key else match[1]
        end = starts[i + 1].start() if i + 1 < len(starts) else len(value)
        blocks[key] = value[match.start():end].rstrip()
    return blocks

before, after = split_sections(original), split_sections(proposed)
assert [str(i) for i in range(1, 14)] == [k for k in before if k.isdigit()]
assert set(after) == set(before) | {'Technical notes'}
assert all(original.count(before[str(i)]) == 1 for i in range(1, 14))

# Capture current state, not obsolete hashes from a previous adoption.
protected = set(json.loads((PRIOR / 'PROTECTED_FILES.json').read_text()))
parallel = set(json.loads((PRIOR / 'PARALLEL_WORK_BASELINE.json').read_text()))
prior_changed = set(json.loads((PRIOR / 'APPROVED_CHANGED_FILES.json').read_text()))
listed = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT).decode().split('\0')
listed = {p for p in listed if p and not p.startswith(str(OUT.relative_to(ROOT)) + '/')}
parallel.update(p for p in listed if any(s in p.lower() for s in ('rerank', 'hybrid', 'benchmark')))
paths = listed | protected | parallel | prior_changed
baseline_file = OUT / 'preservation-baseline.json'
if not baseline_file.exists():
    dump('preservation-baseline.json', {
        'recorded': '2026-10-20',
        'scope': 'Existing non-ignored repository files plus explicit course/archive and parallel-work inventories; this new review excluded.',
        'files': {p: sha((ROOT / p).read_bytes()) for p in sorted(paths) if (ROOT / p).is_file()},
        'courseAndArchiveInventory': sorted(protected),
        'parallelInventory': sorted(parallel),
    })
baseline = json.loads(baseline_file.read_text())
(OUT / 'before').mkdir(exist_ok=True)
reader = ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS'
for path in (SOURCE, LOCK, reader / SOURCE.name, reader / SOURCE.with_suffix('.json').name):
    target = OUT / 'before' / path.name
    # The reader Markdown is byte-identical to canonical Markdown.
    if target.exists():
        assert target.read_bytes() == path.read_bytes(), f'Source changed: {path}'
    else:
        shutil.copyfile(path, target)

def inline(value):
    saved = []
    def save_code(match):
        saved.append('<code>' + escape(match[1]) + '</code>')
        return f'@@CODE{len(saved)-1}@@'
    value = re.sub(r'`([^`]+)`', save_code, value)
    value = escape(value)
    value = re.sub(r'\[(.+?)\]\(([^)]+)\)', lambda m: '<a href="' + m[2] + '">' + m[1] + '</a>', value)
    value = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', value)
    value = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', value)
    for i, item in enumerate(saved):
        value = value.replace(f'@@CODE{i}@@', item)
    return value

def render(value):
    lines, result, i = value.strip().splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith('```'):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code.append(lines[i]); i += 1
            i += 1
            result.append('<pre><code>' + escape('\n'.join(code)) + '</code></pre>')
            continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                if not re.fullmatch(r'[| :\-]+', lines[i]):
                    rows.append([inline(x.strip()) for x in lines[i].strip('|').split('|')])
                i += 1
            result.append('<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+x+'</th>' for x in rows[0]) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>')
            continue
        heading = re.match(r'^(#{1,6}) (.*)', line)
        if heading:
            level = min(6, len(heading[1]) + 1)
            result.append(f'<h{level}>' + inline(heading[2]) + f'</h{level}>')
            i += 1
            continue
        if re.match(r'^(- |\d+\. )', line):
            numbered = bool(re.match(r'^\d+\. ', line))
            pattern = r'^\d+\. (.*)' if numbered else r'^- (.*)'
            tag = 'ol' if numbered else 'ul'
            items = []
            while i < len(lines) and (match := re.match(pattern, lines[i])):
                items.append('<li>' + inline(match[1]) + '</li>'); i += 1
            result.append('<'+tag+'>'+''.join(items)+'</'+tag+'>')
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^(\||#|```|- |\d+\. )', lines[i]):
            para.append(lines[i]); i += 1
        result.append('<p>' + inline(' '.join(para)) + '</p>')
    return '\n'.join(result)

def bullets(items):
    return '<ul>' + ''.join('<li>' + inline(item) + '</li>' for item in items) + '</ul>'

# Each row explains the editorial operation and where retained detail can be found.
ledger = [
    ('1', 'Product and scope', ['Lead with the buyer’s job and the output.', 'Combine repeated limits and development-stage explanations.'], ['Whole product, five roles, direct entry and buyer authority → §1 and §4.', 'Abu Dhabi photography / English / bounded purchase / quotation readiness → §1.', 'All fourteen categories → Technical note A; author and participation limits stay in §1.'], 'A'),
    ('2', 'Problem and existing products', ['Separate external evidence, product overlap and the value hypothesis.', 'State once what the commencement example can and cannot establish.'], ['Deloitte sample and percentages; SAP/Keelvar capability sources → §2.', 'Delegation, specialist entry and inspectable decisions remain hypotheses → §2.', 'Three cases / two buyers; access-versus-function distinction; no SAP superiority or buyer-benefit result → §2 and §9.'], ''),
    ('3', 'Course and research questions', ['Put the service question before the controller experiment.', 'Replace academic timing jargon with a three-row contribution table.'], ['Serving, orchestration, storage, load, monitoring, recovery and cost → §3, §5–§11.', 'ACC and later K2 questions retained word for word; separate causal comparisons → §3.', 'Sandbox required; live Outlook later; faculty decisions and eleven-area mapping → §3 and Technical note F.'], 'F'),
    ('4', 'Five agents and buyer controls', ['Use one table for designed work, visibility and control.', 'Keep a short five-step example and one dated implementation-status statement.'], ['All five roles and direct entry → §4; no role reduced to offer review.', 'Autonomous routine exchanges within mandate; buyer exceptions/commitments; exact-approved final notice → §4.', 'Current sandbox/raw-reply review versus planned live loop stays explicit; collection details → Technical note A.'], 'A'),
    ('5', 'Harness and responsibility', ['Explain language work, code checks and orchestration before terminology.', 'Move the detailed responsibility inventory out of the main argument.'], ['Northbound, shared harness and southbound responsibilities → §5.', 'Role contracts, current versions, deterministic gates, all seven ACC responses and no authority expansion → §5.', 'Managed-container responsibilities and course serving-depth decision → §5; eight boundaries → Technical note B.'], 'B'),
    ('6', 'Deployment and ownership', ['Keep one deployment description, stage table and owner table.', 'Group candidate checks; move exact interface/recovery instructions to a note.'], ['Same-host API/worker, SQLite, finite collection/retrieval modes and separate wiring gates → §6.', 'DigitalOcean 2 vCPU / 4 GiB / 80 GiB; IFM 7B / A10G 24 GB; no silent substitution → §6.', 'Named proposed owners and permissions → §6; receipts, process proof, restore and accounting-preserving rollback → Technical note C.'], 'C'),
    ('7', 'Architecture and evidence', ['Use one flow and one saved-output/return-route table.', 'Move field-level and retrieval configuration detail into notes.'], ['Current case, evidence, Model Service, checked actions and controlled return routes → §7.', '157 fields / eight contracts; original sources, unknown dates, quote versions, exact arithmetic and data separation → §7 and Technical note B.', 'BM25 default / live disabled; hybrid limits and planned reranking off/shadow/access boundaries → §7 and Technical note A.'], 'AB'),
    ('8', 'Release lifecycle and later training', ['Describe a five-step release loop and concrete failure example.', 'Keep model-study arms; place record/judgment detail in a note.'], ['Versioned manifests, four review triggers, critical controls, no validation completion loss and failed-candidate retention → §8.', 'Reserved calls, durable unknown usage, recovery and rollback → Technical note C.', 'Four K2 arms, DPO-versus-further-SFT caveat, optional LoRA, separate approval/resources and fixed controls → §8 and Technical note E.'], 'CE'),
    ('9', 'Evaluation and validity', ['Lead with corpus, four variants, primary contrast and scoring.', 'Keep targets and worked scoring together; move secondary protocols into notes.'], ['40 = 12/8/20; 240 = 20×4×3; all attempts, case clustering, validation reference and matched ACC comparison → §9.', 'Every target/denominator, constructed Q1–Q3, three-case/two-buyer subset, twenty rubrics/eighty second scores and dated offline results → §9.', 'Grouped leakage controls, role/fault suite, 50-family hybrid, four retrieval arms, later adaptation/knowledge tests and separate resources → Technical notes D/E.'], 'DE'),
    ('10', 'Security and privacy', ['Pair each sourcing threat with its control and test.', 'Group provider admission, payload minimization and retention decisions.'], ['Supplier/case isolation, mandate enforcement, uncertain effects, public-address limits, unknown conditions and incident holds → §10.', 'Actual provider/region/log/training terms and data-owner admission; no assumed UAE/PrivateLink/Enterprise/zero logs → §10.', '90-day identifiable material / 12-month redacted records / 30-day backup expiry, deletion/reapply/hold evidence and uniform supplier standards → §10.'], ''),
    ('11', 'Resources and feasibility', ['Use one allocation table and one dated conditional scenario.', 'Keep budget gates and participation estimates in plain language.'], ['USD 200 / 100 / 60 / 40 = 400; USD 151.20 subtotal / 291.20 scenario / 108.80 headroom → §11.', '120 unmeasured instance hours; initializing/idle charges; USD 720 continuous month; extra costs and no spending authority → §11.', '110–155 inherited hours; 3–6 buyer / 12–18 reviewer hours; full-cost gate and separate later resources → §11; alternative token formula → Technical note C.'], 'C'),
    ('12', 'NLP relationship', ['Make the language tasks and measurements visible in one table.', 'Explain independent assessment and permitted reuse once.'], ['Five language feature groups, baselines, labels, grouped splits and error analysis → §12.', 'Conditional small classifier/reranker distinct from runtime promotion and later K2 training → §12.', 'This Master section is rewritten; the separate Applied NLP/course bodies remain unchanged.'], ''),
    ('13', 'Roadmap and release gates', ['Separate product stages from the conditional four-week sequence.', 'Combine repeated release and handover requirements.'], ['Initial course work, live Outlook, final notices, reusable knowledge and later capstone keep separate gates → §13.', 'Four conditional weeks, actual faculty dates/access, freezes before 240 trials and eighty second scores → §13.', 'Full handover and remaining permissions; reranking still planned with separate offline work acknowledged → §13; discussion mapping → Technical note F.'], 'F'),
]
comments = [
    ('1', 'Evidence and existing solutions', '“I don’t see the evidence of it still an existing problem? What is out there? What is still missing?”', '§2 acknowledges SAP/Keelvar overlap, states testable value and separates the illustrative commencement need from real buyer evidence.', 'Actual three-case/two-buyer observations are still missing. No unresolved SAP deficiency or measured Saqr benefit is claimed.', '2'),
    ('2', 'Course-relevant question', '“You need a better connection between the problem and course relevant solution.”', '§3 asks about operating the service under load, change and failure. §5–§11 connect it to serving, orchestration, monitoring, release, security and cost.', 'Manzoor must accept the managed-endpoint serving depth and sandbox semester boundary; the proposed mapping is not his approval.', '3'),
    ('3', 'Concurrent academic work', '“I couldn’t fully comprehend the ‘Concurrent …’ on page 3.”', '§3 plainly separates the two Fall assessments from the later individual capstone. §12 explains the NLP contribution.', 'Faculty attribution/reuse rules and actual dates must be agreed.', '3'),
    ('4', 'Explain the method', '“Proposed method needs explanation.”', '§4 follows one request through all five roles. §9 shows Q1/Q2/Q3 scoring, counts, controls and review.', 'Permitted corpus, accepted reviewer and real executions are still required. The worked example is constructed.', '4'),
    ('5', 'Layers, harnesses and roles', '“Are we optimizing the northbound? the southbound? … which harnesses? what agent personas?”', '§5 names the three interfaces, shared harness and evaluated responsibilities. §4 defines all five roles and buyer controls; Technical note B retains boundaries.', 'Confirm in-class terminology and assessed serving depth with Manzoor.', '5'),
    ('6', 'Deployment and owners', '“Will there be any orchestrator? where will it exist? who owns what?”', '§6 places orchestration in the existing case worker on the CPU host, states proposed owners and candidate endpoint checks, and separates collection/mail work.', 'No host/model account, validated endpoint, capacity, accepted owners or recovery measurements are established by this proposal.', '6'),
    ('7', 'Tailored LLMOps/MLOps', '“I was expecting a more tailored version of the pipeline for your project.”', '§8 uses Saqr artifacts, the four-hour/five-hour quotation check, trigger/owner responses, promotion gates and a sample manifest. Later training has separate arms/resources.', 'The manifest remains a template. Actual hashes, permissions, review, runtime measurements and release records are pending.', '8'),
    ('8', 'Tailored security', '“Your security section is generic as well.”', '§10 links procurement-specific threats to checks and tests, then states minimal payloads, actual provider admission and retention/deletion requirements.', 'Data-owner acceptance, actual provider/custom-log terms and control/deletion/restore verification are pending.', '10'),
]

required_scope = [
    ('Master and archive', ['Publish the approved wording as a new Master (proposed v2.4); preserve exact v2.3 Markdown, JSON and source lock in its archive.', 'Create matching canonical/reader Markdown and reader JSON plus a successor source lock and approval/archive record.']),
    ('Current authority and app pointers', ['Synchronize version/path metadata in AGENTS.md, README.md, docs/REPOSITORY_AUTHORITY.md, docs/architecture.md and the requirements checklist.', 'Update current Master bindings in the AI project catalogue, context, reader/section navigation, harness idea and current authority links; preserve existing design/assets.', 'Course-source citations may point to the successor only where needed. Course questions, paragraphs, methods, targets and assessment bodies remain byte-for-byte unchanged.']),
    ('Professor comparison', ['Update the existing comprehensive review’s current Master reading and “After · exact updated wording” projections, section/technical-note destinations and version labels.', 'Preserve its original course-tab “Before” excerpts and professor comments. This new review separately compares v2.3 to the proposed editorial successor.']),
    ('Verification and records', ['Update version/copy/exact-projection assertions and manifests; record approved scope, exclusions, snapshots and hashes.', 'Run affected source/reader/professor checks after adoption. No old reviews, old source locks or original exports are rewritten as new content.']),
]
excluded_scope = [
    'Separate Applied NLP, archived AI in Production course draft, Academic plan and Supporting appendix bodies.',
    'The other chat’s reranking/hybrid/benchmark implementation, candidates, configuration, tests, timing limits and review/governance records.',
    'Product behavior, architecture implementation, model/runtime/mail/source settings, permissions, budgets, study counts/targets and commitments.',
    'PDF/PPT exports, new evidence/results, purchasing, model calls/downloads, live collection, mailbox connection or release.',
]
required_files = {
    'newAfterApproval': ['docs/reference/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md', 'docs/governance/reference-v2.4/SOURCE_LOCK.json', 'docs/reference/archive/v2.3/', 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md', 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.json', 'docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/'],
    'authorityOrCitationOnly': ['AGENTS.md', 'README.md', 'docs/REPOSITORY_AUTHORITY.md', 'docs/architecture.md', 'docs/assessments/ai_in_production/requirements-checklist.md', 'docs/assessments/ai_in_production/proposal-draft.md'],
    'currentReaderBindingsOnly': ['web/src/ai-project/index.html', 'web/src/ai-project/project-data.js', 'web/src/ai-project/project-workspace.js', 'web/src/ai-project/project-body.js', 'web/src/ai-project/project-presentation.js', 'web/src/ai-project/sourcing-production-data.js', 'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json', 'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md', 'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json', 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'],
    'comprehensiveProfessorReview': ['docs/reviews/2026-10-19-ai-in-production-revision/' + name for name in ('index.html', 'review-manifest.json', 'consistency-audit.json', 'exact-feedback-comparison.json', 'feedback-layout.json', 'five-tab-reconciliation.json')],
    'affectedCopyAndVersionAssertionsOnly': ['web/tests/master-v2.4-adoption.test.js (new)', 'web/tests/ai-project-copy.test.js', 'web/tests/course-tab-revision.test.js', 'web/tests/master-v2.1-adoption.test.js', 'web/tests/master-v2.2-adoption.test.js', 'web/tests/master-v2.3-adoption.test.js', 'web/tests/project-body-layout.test.js', 'web/tests/project-consolidation.test.js', 'web/tests/snapshot-preservation.test.js'],
    'policy': 'Only changes necessary for the new wording/current authority are covered. If adoption reveals any additional substantive representation, report it before changing it. No regeneration of dated prior review artifacts or reranking records.',
}
dump('proposed-adoption-scope.json', dict(status='unapproved; no adoption performed', required=required_scope, exclusions=excluded_scope, files=required_files))

notes = dict((m[1], m[2]) for m in re.finditer(r'^### ([A-F])\. ([^\n]+)', after['Technical notes'], re.M))
main = '\n\n'.join(after[str(i)] for i in range(1, 14))
old_main = '\n\n'.join(before[str(i)] for i in range(1, 14))
stats = dict(before=word_count(original), after=word_count(proposed), mainBefore=word_count(old_main), mainAfter=word_count(main), technicalNotes=word_count(after['Technical notes']))
stats['reductionPercent'] = round(100*(1-stats['after']/stats['before']))
stats['mainReductionPercent'] = round(100*(1-stats['mainAfter']/stats['mainBefore']))

changes = []
for key in ['cover'] + [str(i) for i in range(1, 14)] + ['References']:
    start = original.index(before[key])
    changes.append(dict(id='cover' if key == 'cover' else 'references' if key == 'References' else 'section-'+key, sourceLine=original[:start].count('\n')+1, before=before[key], after=after[key], wordCounts=dict(before=word_count(before[key]), after=word_count(after[key]))))
changes.append(dict(id='technical-notes', before=None, after=after['Technical notes'], status='New location for retained detail from the current Master; source-to-note map in meaning-ledger.json.'))
dump('changes.json', dict(status='proposed only', canonicalBefore=str(SOURCE.relative_to(ROOT)), beforeSha256=sha(SOURCE.read_bytes()), proposedSha256=sha(PROPOSED.read_bytes()), stats=stats, changes=changes))
dump('meaning-ledger.json', [dict(section=n, title=t, editing=editing, retained=retained, technicalNotes=note) for n,t,editing,retained,note in ledger])
(OUT / 'master-v2.3-to-proposed-v2.4.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True), proposed.splitlines(True), fromfile='active Master v2.3 · unchanged', tofile='proposed editorial v2.4 · not adopted')))

def page(title, body, full=False):
    selected = 'full' if full else 'compare'
    nav = [('compare', 'index.html#comparison', 'Before and after'), ('full', 'full-proposed.html', 'Full proposed reading'), ('meaning', 'index.html#meaning', 'Meaning check'), ('comments', 'index.html#comments', 'Manzoor’s comments'), ('scope', 'index.html#approval-scope', 'Approval scope')]
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(title)+'</title><link rel="stylesheet" href="review.css"></head><body><a class="skip" href="#content">Skip to content</a><header><div class="eyebrow">SAQR / MASTER PROPOSAL / EDITORIAL REVIEW</div><h1>'+escape(title)+'</h1><p>Clearer wording. Same design, evidence limits and study commitments.</p><div class="meta"><span class="status">PROPOSED · NOT APPLIED</span><span>20 October 2026</span><span>Master v2.3 remains active</span></div></header><nav class="toolbar" aria-label="Review views">'+''.join('<a href="'+href+'"'+(' aria-current="page"' if key==selected else '')+'>'+label+'</a>' for key,href,label in nav)+'</nav>'+body+'<footer><p>Separate review only. Active proposal, course bodies and parallel implementation work are unchanged by this review.</p><p><a href="verification.json">Verification record</a> · <a href="proposed-master-v2.4.md">Proposed Markdown</a> · <a href="master-v2.3-to-proposed-v2.4.diff">Complete text diff</a> · <a href="changes.json">Exact excerpt data</a></p></footer></body></html>'

rail = '<aside class="rail"><div class="eyebrow">Exact comparison</div><a href="#comparison">Start here</a><a href="#cover">Cover metadata</a>'+''.join('<a href="#section-'+n+'"><span>'+n.zfill(2)+'</span> '+escape(title)+'</a>' for n,title,*_ in ledger)+'<a href="#technical-notes">Technical notes</a><a href="#references">References</a></aside>'
legend = '<div class="reading-key"><p><strong>Before</strong><br>Approved Master v2.3 — exact current wording.</p><p><strong>After</strong><br>Proposed editorial successor — exact wording, not approved.</p></div>'
overview = '<section id="comparison"><div class="eyebrow">REVIEW 01 / 03</div><h2>Full before and after</h2><p class="lead">The whole Master is rewritten below. Both columns stay visible; use the section rail to jump.</p><div class="stats"><p><strong>'+f'{stats["before"]:,}'+'</strong><span>current words</span></p><p><strong>'+f'{stats["after"]:,}'+'</strong><span>proposed, including notes</span></p><p><strong>'+str(stats['reductionPercent'])+'% shorter</strong><span>'+str(stats['mainReductionPercent'])+'% shorter main sections</span></p></div><p>Word counts use the same whitespace method for both Markdown files. Detailed constraints move to six technical notes <strong>inside this proposed Master</strong>; they are included in the full count and reading.</p>'+legend+'<p class="notice"><strong>No adoption has happened.</strong> The proposed cover describes the state after approval. v2.4 is not active and v2.3 has not been archived. This page’s “Before” is Master v2.3, not the older course-tab text used in the professor’s comparison.</p><div class="quick"><a href="#section-3">Start with the course question ↓</a><a href="full-proposed.html">Read only the proposed version ↗</a><a href="#approval-scope">What approval would change ↓</a></div></section>'

def pair(key, title, subtitle=''):
    cid = 'section-'+key if key.isdigit() else key.lower()
    item = next((x for x in ledger if x[0]==key), None)
    moves = ''
    if item and item[4]:
        moves = '<p class="move"><strong>Retained technical detail:</strong> '+', '.join('<a href="full-proposed.html#note-'+c+'">Note '+c+' · '+escape(notes[c])+'</a>' for c in item[4])+'. These notes form part of the proposed Master.</p>'
    count = '<span class="count">'+str(word_count(before[key]))+' → '+str(word_count(after[key]))+' words in this section</span>'
    return '<section class="comparison-section" id="'+cid+'"><div class="section-title"><h2>'+escape(title)+'</h2>'+count+'</div>'+('<p>'+escape(subtitle)+'</p>' if subtitle else '')+moves+'<div class="pair"><article class="before" aria-label="Before '+escape(title)+'"><div class="column-label">BEFORE · EXACT MASTER V2.3</div><div class="prose">'+render(before[key])+'</div></article><article class="after" aria-label="After '+escape(title)+'"><div class="column-label">AFTER · PROPOSED EXACT WORDING</div><div class="prose">'+render(after[key])+'</div></article></div></section>'

comparison = pair('cover', 'Cover metadata', 'Prospective version and archive labels only take effect after approval.')+''.join(pair(n, '§'+n+' · '+title) for n,title,*_ in ledger)
comparison += '<section class="comparison-section" id="technical-notes"><h2>Technical notes · retained detail, new location</h2><div class="pair"><article class="before"><div class="column-label">BEFORE · LOCATION IN V2.3</div><p>v2.3 has no separate technical-notes block. The detail sits throughout its main sections.</p>'+bullets(['A: categories, collection and retrieval from §1, §4, §7 and §9.', 'B/C: responsibilities, records, interface, recovery and accounting from §5–§8 and §11.', 'D/E: split integrity, fault checks, retrieval comparisons, model adaptation and knowledge growth from §8–§9.', 'F: the course discussion and its linked eleven-area mapping from §3 and §13.'])+'<p>Every original section is reproduced above. This location map is editorial commentary, not an invented original quotation.</p></article><article class="after"><div class="column-label">AFTER · PART OF THE PROPOSED MASTER</div><p>'+str(stats['technicalNotes'])+' words retained under six notes:</p>'+bullets(['<a href="full-proposed.html#note-'+c+'">'+c+'. '+escape(t)+'</a>' for c,t in notes.items()])+'<p>The Supporting appendix and course files do not receive this content.</p><div class="prose">'+render(after['Technical notes'])+'</div></article></div></section>'
# Insert HTML links in the note list directly, without treating markup as Markdown.
comparison = comparison.replace('&lt;a href=&quot;', '<a href="').replace('&quot;&gt;', '">').replace('&lt;/a&gt;', '</a>')
comparison += pair('References', 'References', 'Source links and attribution remain; repeated caveats are condensed.')

meaning = '<section class="review-section" id="meaning"><div class="eyebrow">REVIEW 02 / 03</div><h2>Meaning retained</h2><p>These are editorial changes. The design, study counts, thresholds, authority and release conditions retain their existing meaning. A shorter main section is not the deletion of its linked technical note.</p><div class="table-wrap"><table class="ledger"><thead><tr><th>Section</th><th>What changes in the writing</th><th>What stays / where to find it</th></tr></thead><tbody>'+''.join('<tr><th scope="row"><a href="#section-'+n+'">§'+n+' · '+escape(t)+'</a></th><td>'+bullets(edits)+'</td><td>'+bullets(kept)+'</td></tr>' for n,t,edits,kept,_ in ledger)+'</tbody></table></div><h3>What is cut or moved</h3>'+bullets(['Repeated descriptions of the same five-role workflow and repeated broad caveats are consolidated.', 'Detailed contracts, retrieval constants, accounting/rollback instructions and secondary study protocols are retained in Technical notes A–E.', 'The old 20 GB provisional-disk history and decorative pipeline numbers are removed; the approved 80 GiB candidate and actual stage sequence remain.', 'The eleven-area course guide is brought into Technical note F instead of making the reader depend on an older review-page anchor.'])+'</section>'
comment_html = '<section class="review-section" id="comments"><h2>Manzoor’s comments → proposed wording → still missing</h2><p>Improved writing does not complete the empirical or approval work.</p><div class="table-wrap"><table class="comments"><thead><tr><th>His comment</th><th>Where the rewrite answers it</th><th>What still needs to happen</th></tr></thead><tbody>'+''.join('<tr><th scope="row"><span class="meta">'+n.zfill(2)+' · '+escape(t)+'</span><blockquote>'+escape(q)+'</blockquote></th><td><a href="#section-'+dest+'">Read the exact before/after →</a><p>'+escape(response)+'</p></td><td>'+escape(open_)+'</td></tr>' for n,t,q,response,open_,dest in comments)+'</tbody></table></div></section>'
scope = '<section class="review-section" id="approval-scope"><div class="eyebrow">REVIEW 03 / 03</div><h2>Approval scope</h2><p class="lead">Approve this complete editorial wording and its necessary synchronization only. No active file has been replaced.</p><div class="table-wrap"><table><thead><tr><th>Required after approval</th><th>Bounded changes</th></tr></thead><tbody>'+''.join('<tr><th scope="row">'+escape(t)+'</th><td>'+bullets(items)+'</td></tr>' for t,items in required_scope)+'</tbody></table></div><h3>Keep unchanged</h3>'+bullets(excluded_scope)+'<p><a href="proposed-adoption-scope.json">Exact affected-representation inventory ↗</a> · <a href="preservation-baseline.json">Current preservation baseline ↗</a></p><p>Previous versions are preserved. The proposed cover’s adoption/archive labels become true only after approval and verification. New factual findings or substantive changes discovered during adoption require a separate decision.</p><p class="notice">The repository’s <a href="/AGENTS.md">AGENTS.md</a> requires “Show the conceptual before/after and a concrete wording, design, behavior or code diff” and “Preserve the previous version and wait for explicit approval of that bounded change.” This preview is the review step; it is not that approval.</p></section>'
(OUT / 'index.html').write_text(page('Master v2.3 · clearer full rewrite', '<div class="layout">'+rail+'<main id="content">'+overview+comparison+meaning+comment_html+scope+'</main></div>'))

# Full reading is a single document, with all notes and reference sources included.
full_rail = '<aside class="rail"><div class="eyebrow">Proposed reading</div>'+''.join('<a href="#section-'+n+'"><span>'+n.zfill(2)+'</span> '+escape(t)+'</a>' for n,t,*_ in ledger)+'<a href="#technical-notes">Technical notes</a>'+''.join('<a class="sub" href="#note-'+c+'">'+c+' · '+escape(t)+'</a>' for c,t in notes.items())+'<a href="#references">References</a></aside>'
full_content = '<p class="notice"><strong>Editorial proposal only.</strong> Master v2.3 is still active. The cover below shows the intended post-approval state; v2.4 is not adopted. Separate course text and reranking work are unchanged.</p><div class="prose full-text"><section id="cover">'+render(after['cover'])+'</section>'
for n in map(str, range(1,14)):
    full_content += '<section id="section-'+n+'">'+render(after[n])+'</section>'
note_blocks = re.split(r'(?=^### [A-F]\. )', after['Technical notes'], flags=re.M)
full_content += '<section id="technical-notes">'+render(note_blocks[0])+'</section>'
for block in note_blocks[1:]:
    c = re.match(r'^### ([A-F])\.', block)[1]
    full_content += '<section id="note-'+c+'">'+render(block)+'</section>'
full_content += '<section id="references">'+render(after['References'])+'</section></div>'
(OUT / 'full-proposed.html').write_text(page('Full proposed Master · editorial review', '<div class="layout reading">'+full_rail+'<main id="content">'+full_content+'</main></div>', full=True))

# Structural checks and explicit retained constraints are review checks, not research results.
checks = {
    'all13SectionsComparedExactly': all(x['before']==before[str(i)] and x['after']==after[str(i)] for i,x in enumerate(changes[1:14],1)),
    'sourceLockVerified': sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256'],
    'beforeSnapshotExact': (OUT/'before'/SOURCE.name).read_bytes()==SOURCE.read_bytes(),
    'mainAndAllTechnicalNotesInFullReading': all(render(after[str(i)]) in full_content for i in range(1,14)) and all(render(block) in full_content for block in note_blocks),
    'bothColumnsVisibleByDefault': '<details' not in (OUT/'index.html').read_text() and not re.search(r'<[^>]+\shidden(?:[\s=>])', (OUT/'index.html').read_text()),
    'unchangedACCAndK2Questions': all(q in proposed for q in [p for p in original.split('\n\n') if p.startswith(('Under the same model,', 'Does preference-based adaptation of K2'))]),
}
required_tokens = ['40 episodes: 12 development, 8 validation and 20 held out', '20 cases × 4 variants × 3 repeats = 240 runs', '20 × 4 = 80 existing outputs', '1, 2, 4 and 8 cases', '80% usable packages', '90% critical-condition', '95% material-claim', '20% reduction', '≤2 seconds', '≤60 seconds', '≤20 minutes', 'within 60 seconds', '99%', '30 seconds', 'two-hour', 'USD 400', 'USD 200', '120 total billable model-instance hours', '151.20', '291.20', '108.80', '110–155', '3–6', '12–18', '90 days', '12 months', '30 days', '120–200', '20–30', '50 independently judged families', '20 development and 30 held out', 'RRF60', '25 KiB', '157 preparation fields', '80 GiB', 'A10G 24 GB', '19.2 million input + 2.4 million output', 'zero runtime model calls', '90 focused offline integration tests', 'Reranking remains planned']
checks['retainedCriticalNumbersAndStatus'] = all(token in proposed for token in required_tokens)
checks['criticalTokensMissing'] = [token for token in required_tokens if token not in proposed]
links_before = set(re.findall(r'\]\(([^)]+)\)', original))
links_after = set(re.findall(r'\]\(([^)]+)\)', proposed))
relocated = '/docs/reviews/2026-10-20-master-evidence-feasibility/index.html#course-mapping'
checks['retainedSources'] = (links_before-links_after) <= {relocated}
checks['relocatedMapping'] = 'Old review-page course mapping → Technical note F in proposed Master; all other linked targets retained.'
changed = [p for p,digest in baseline['files'].items() if not (ROOT/p).is_file() or sha((ROOT/p).read_bytes()) != digest]
checks['existingFilesUnchangedSinceReviewBaseline'] = not changed
checks['externalChangesSinceBaseline'] = changed
checks['courseAndArchiveFilesChecked'] = len([p for p in protected if p in baseline['files']])
checks['parallelWorkFilesChecked'] = len([p for p in parallel if p in baseline['files']])
checks['baselineFilesChecked'] = len(baseline['files'])
checks['status'] = 'proposed only; active v2.3 unchanged; no adoption'
checks['stats'] = stats
dump('verification.json', checks)
for name in ['all13SectionsComparedExactly', 'sourceLockVerified', 'beforeSnapshotExact', 'mainAndAllTechnicalNotesInFullReading', 'bothColumnsVisibleByDefault', 'unchangedACCAndK2Questions', 'retainedCriticalNumbersAndStatus', 'retainedSources']:
    assert checks[name], (name, checks.get('criticalTokensMissing'))
print(json.dumps(dict(status=checks['status'], stats=stats, existingFilesChecked=len(baseline['files']), changesSinceBaseline=changed), indent=2))

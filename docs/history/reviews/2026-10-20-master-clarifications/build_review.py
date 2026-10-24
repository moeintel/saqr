"""Create an isolated approval preview; never write active proposal or application files."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast
import csv
import difflib
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md'
LOCK = ROOT / 'docs/governance/reference-v2.1/SOURCE_LOCK.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
original = SOURCE.read_text()
assert not (OUT / 'ADOPTION.json').exists(), 'This review is adopted; preserve its approved record.'
assert sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']
if (OUT / 'changes.json').exists():
    prior = json.loads((OUT / 'changes.json').read_text())
    assert prior['status'] == 'Review only; not applied'
    assert prior['sourceSha256'] == sha(SOURCE.read_bytes()), 'Active authority changed; re-review the source.'

# Import only the two pure renderer definitions, never execute the old builder.
old_builder = ROOT / 'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/build_preview.py'
tree = ast.parse(old_builder.read_text())
functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {'inline', 'render'}]
assert len(functions) == 2
env = {'escape': escape, 're': re}
exec(compile(ast.Module(body=functions, type_ignores=[]), str(old_builder), 'exec'), env)
render = env['render']

def paragraph(start):
    matches = [p for p in original.split('\n\n') if p.startswith(start)]
    assert len(matches) == 1, start
    return matches[0]

groups = [
    {'id': 'reranking', 'number': '01', 'title': 'Separate proposal status from implementation approval',
     'conceptBefore': 'Two passages still say implementation approval is outstanding.',
     'conceptAfter': 'Keep reranking planned in the Master while acknowledging separately approved offline work. This wording does not promote it.',
     'boundary': 'BM25 default, disabled live controls, runtime configuration and the other chat’s code and evidence are untouched.'},
    {'id': 'acc', 'number': '02', 'title': 'Name the comparison that tests ACC’s contribution',
     'conceptBefore': 'The strongest non-ACC baseline is called the primary ACC contrast, although it may differ in more than ACC.',
     'conceptAfter': 'Keep the validation-selected overall reference. Use the existing same-agent comparison with and without ACC for ACC attribution.',
     'boundary': 'Keep all four variants, 40 episodes, 240 held-out runs, the same limits and all failed attempts.'},
    {'id': 'buyer', 'number': '03', 'title': 'Make the three-case buyer check interpretable',
     'conceptBefore': 'A five-percentage-point completion margin implies precision this small subset cannot support.',
     'conceptAfter': 'Keep 20% as an exploratory time target. Report each matched outcome and actual completed/attempted counts; inspect any lost usable package or material error.',
     'boundary': 'Keep three development cases and two proposed buyers. No population saving, statistical non-inferiority or completed result is claimed.'},
    {'id': 'heldout', 'number': '04', 'title': 'Distinguish reviewer access from system access',
     'conceptBefore': 'The reviewer must check the held-out rubrics, while the milestone broadly says labels cannot be opened.',
     'conceptAfter': 'Allow rubric preparation/review and scoring; exclude hidden labels and future replies from the evaluated agents. Freeze the protocol before held-out execution and forbid test-driven tuning.',
     'boundary': 'Disclose the author’s overlapping roles. Preserve the independent review plan and 80 second-scored outcomes; no extra runs.'},
]
changes = []

def add(group, name, section, title, before, after):
    assert original.count(before) == 1, name
    changes.append(dict(group=group, id=name, section=section, title=title,
                        sourceLine=original[:original.index(before)].count('\n') + 1,
                        before=before, after=after))

add('reranking', 'reranking-status', 7, 'Current status paragraph',
    paragraph('As of this draft, the plan is awaiting implementation approval.'),
    'Reranking remains planned in this approved Master. Separately approved offline implementation and candidate-evaluation work is tracked in its own dated records; this proposal status does not mean that implementation approval is still pending. This Master does not promote a reranker, change the default or authorize a live release. The existing Model Service boundary, finite work/usage records, source dates and case authority remain in place. The detailed plan and implementation records own their candidate, token, timing and test limits; those values are not measured product guarantees.')
add('reranking', 'reranking-roadmap', 13, 'Matching roadmap paragraph',
    paragraph('The parallel reranking plan is the next proposed retrieval engineering stage.'),
    'Reranking remains a planned retrieval stage in this Master. Its separately approved offline implementation and candidate-evaluation work is tracked outside this proposal; promotion to the active retrieval path requires a separate decision supported by its release evidence. BM25 stays default and live controls stay disabled. This is distinct from the later live-communication and model-training stages below.')

add('acc', 'acc-attribution', 9, 'Overall reference and ACC-specific comparison',
    paragraph('For the primary ACC contrast,'),
    'For the primary overall service comparison, select the strongest non-ACC variant on the eight validation cases by usable-package completion, then lower full variable operating cost to break a tie; freeze that reference before held-out execution. To assess ACC’s contribution, use the existing matched comparison between the general tool agent with state/retrieval and the same agent with ACC, holding the model, tools, starting evidence, assessment interface, action-revision capability, role allocation, execution gates, total allowance and communication opportunities common. The comparison against full refresh tests ACC against that alternative context strategy. Report all four variants, paired case-level differences, mandatory-condition errors and material unsupported conclusions even if ACC is not better. These comparisons use the existing 240 runs; choosing them implies no result or superiority claim.')

add('buyer', 'buyer-metric', 9, 'Replace the full buyer-effort table row',
    next(line for line in original.splitlines() if line.startswith('| Buyer effort |')),
    '| Buyer effort | Explore a 20% reduction in median paired active buyer minutes on the three development usability cases in §2. Report paired minutes, completed/attempted counts and outcomes for each buyer and case in both workflows. Include correction work and assisted steps; reduced time is not a successful effort reduction if Saqr loses a usable package or adds a material error on the matched task. | Treat this small, order-sensitive comparison as exploratory. Inspect and report each completion loss or material error alongside time differences; it cannot establish representative savings or formal non-inferiority. |')

add('heldout', 'heldout-inputs', 9, 'Data access and split integrity',
    paragraph('The 40 episodes provisionally span'),
    'The 40 episodes provisionally span about 120–200 documents/messages and 20–30 supplier entities; these are acquisition targets, not collected samples or a power calculation. A participating organization, authentic case permission and independent reviewer are not yet confirmed. Keep scoring labels, reference answers and future replies hidden from the evaluated agents; expose only the evidence permitted at each point in the frozen case event schedule. Group related requests, supplier identities where practicable, templates, conversations, revisions, near duplicates and alternate branches into one split. Report remaining overlap and unknowable public-model pretraining exposure. The 40 system-evaluation episodes are not an assumed model-training set.')
add('heldout', 'heldout-reviewers', 9, 'Human review, blinding and frozen configuration',
    paragraph('The author is the proposed domain/rubric lead and scores all 240'),
    'The author is the proposed domain/rubric lead and scores all 240 run outcomes against the frozen case rubrics. The rubric lead and second experienced procurement reviewer may inspect held-out labels and reference answers to prepare, check and apply those rubrics; that access does not permit using held-out material to develop or tune the evaluated components. Before held-out execution, the second reviewer independently checks all 20 held-out case rubrics, including valid alternatives, missing evidence, calculations and expected holds. Freeze the evaluation protocol and evaluated configuration before held-out execution; do not tune prompts, retrieval, ACC, thresholds or variant selection using held-out labels or results. Disclose the author’s overlapping development, rubric and scoring roles; independent review does not make the study fully blinded. The proposed second-scored output subset is repeat 1 for every held-out case and variant: 20 cases × 4 variants = 80 existing outcomes, with variant identity hidden where feasible. This adds review work, not model runs or sourcing episodes.')
add('heldout', 'heldout-milestone', 13, 'Matching Week 3 exit condition',
    next(line for line in original.splitlines() if line.startswith('| Week 3 · Validate and freeze |')),
    '| Week 3 · Validate and freeze | Measure the declared arrival loads, provider failures, health/recovery and all-in cost; review validation cases and confirm independent held-out rubrics. Freeze versions, splits, both comparison definitions in §9, thresholds and budget. | A feasible versioned acceptance protocol and evaluated configuration approved and frozen before held-out execution. Rubric access is limited to preparation/review and scoring as specified in §9; hidden answers and future replies remain excluded from evaluated-agent inputs, and held-out labels/results are not used for tuning. |')

proposed_body = original
for change in changes:
    proposed_body = proposed_body.replace(change['before'], change['after'], 1)
reversed_body = proposed_body
for change in reversed(changes):
    assert reversed_body.count(change['after']) == 1
    reversed_body = reversed_body.replace(change['after'], change['before'], 1)
assert reversed_body == original
assert len(changes) == 7 and len(groups) == 4

metadata = [
    {'before': '**Reference version:** 2.1 · 19 October 2026.', 'after': '**Reference version:** 2.2 · 20 October 2026.'},
    {'before': '**Reference control:** Active Master approved by the user; v2.0 archived with its original bytes. Master v1.10 remains archived.',
     'after': '**Reference control:** Active Master approved by the user; v2.1 and v2.0 archived with their original bytes. Master v1.10 remains archived.'},
]
proposed = proposed_body
for edit in metadata:
    assert proposed.count(edit['before']) == 1
    proposed = proposed.replace(edit['before'], edit['after'], 1)
assert re.findall(r'^## (\d+)\.', original, re.M) == re.findall(r'^## (\d+)\.', proposed, re.M)
assert original.split('## References\n', 1)[1] == proposed.split('## References\n', 1)[1]

def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

# New files only. Snapshot active authority without changing it.
before_dir = OUT / 'before'
before_dir.mkdir(exist_ok=True)
for path, name in [(SOURCE, SOURCE.name), (LOCK, 'SOURCE_LOCK.json')]:
    destination = before_dir / name
    if destination.exists():
        assert destination.read_bytes() == path.read_bytes(), 'Never overwrite a changed source snapshot.'
    else:
        shutil.copyfile(path, destination)
(OUT / 'proposed-master-v2.2.txt').write_text(proposed)
(OUT / 'master-v2.1-to-v2.2.diff').write_text(''.join(difflib.unified_diff(
    original.splitlines(True), proposed.splitlines(True),
    fromfile='ACTIVE Master v2.1 (unchanged)', tofile='PROPOSED Master v2.2 (after approval only)')))
write_json('changes.json', dict(status='Review only; not applied', source=str(SOURCE.relative_to(ROOT)),
    sourceSha256=sha(SOURCE.read_bytes()), groups=groups, changes=changes, administrativeMetadata=metadata,
    proposedPostApprovalSha256=sha(proposed.encode())))

required = [
    ('New reference and preservation', [
        'Create docs/reference/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md and matching reader .md/.json in web/src/ai-project/PROJECTS/REQUIREMENTS/.',
        'Create docs/governance/reference-v2.2/SOURCE_LOCK.json and an approved-scope / verification record.',
        'Archive exact v2.1 source, reader and lock bytes in docs/reference/archive/v2.1/. Keep all existing versioned sources and locks intact.'
    ]),
    ('Active Master reader and current labels', [
        'Synchronize only completeProposal in web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json and its projection in project-data.js.',
        'Update Master version/source labels in project-workspace.js, archive links in project-presentation.js and cache binding in index.html. Preserve fixed header, elegant rail, layout, assets and three primary tabs.',
        'Update active Master links in the idea Markdown and PROJECTS/REQUIREMENTS/project-context.json; do not rewrite academic plan or Applied NLP bodies.'
    ]),
    ('Authority links and metadata only', [
        'Update current Master pointers in AGENTS.md, README.md, docs/REPOSITORY_AUTHORITY.md, the proposal-authority line in docs/architecture.md and source/hash in web/src/settings-definition.js.',
        'Update the leading current-submission reference in docs/assessments/ai_in_production/requirements-checklist.md.',
        'Synchronize current Master reference metadata in sourcing-production-data.js and SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json; preserve all historical course sections, questions and protocols.'
    ]),
    ('Comparison review and verification', [
        'Preserve then update the comprehensive review at docs/reviews/2026-10-19-ai-in-production-revision/: current Master excerpts, professor responses, pending-status labels and associated JSON manifests.',
        'Keep the original Before excerpts and fourteen dated v2.0→v2.1 pairs as history. Label this seven-replacement proposal as adopted only after approval.',
        'Update focused reference/copy assertions and add exact approved-successor manifests owned by this change. Preserve old baselines and the other chat’s records; run relevant web checks/tests/build and browser verification.'
    ]),
]
excluded = [
    'No change to Applied NLP, Academic plan, Supporting Appendix or archived course body wording; no new PDF/PPT.',
    'No runtime, backend, model, reranking configuration, defaults, live controls, permissions or other chat’s code / governance edits.',
    'No invented buyer observations, reviewer participation, faculty agreement, benchmark measurements, results or SAP limitations.',
    'No new roles, episodes, controller variants, model runs, spending allowance or expanded scope.'
]
write_json('scope.json', dict(status='Awaiting approval of exact changes and required synchronization', required=required,
    excluded=excluded, optional=['Save completed buyer observations or confirmed faculty decisions only after they actually exist and their content is authorized.'],
    versioning='On approval only: publish v2.2 and archive v2.1; keep originals and prior locks immutable.'))

def bullets(values):
    return '<ul>' + ''.join('<li>' + escape(v) + '</li>' for v in values) + '</ul>'

def table(heads, rows):
    return '<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+escape(x)+'</th>' for x in heads) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows) + '</tbody></table></div>'

def page(title, body):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(title)+'</title><link rel="stylesheet" href="reference.css"><link rel="stylesheet" href="review.css"></head><body><a class="skip" href="#content">Skip to content</a><header><div class="eyebrow">SAQR / MASTER V2.1 / FOUR REMAINING CLARIFICATIONS</div><h1>'+escape(title)+'</h1><p>Exact proposed wording. Active Master v2.1 is unchanged. Proposed v2.2 takes effect only after approval.</p><div class="meta">20 October 2026 · 4 issues · 7 body replacements · 2 cover metadata edits · source lock verified</div><span class="status">REVIEW ONLY · NOT APPLIED</span></header><nav class="toolbar" aria-label="Review navigation"><a href="index.html#fixes">Exact before / after</a><a href="full-proposed.html">Full proposed reading</a><a href="index.html#real-evidence">Evidence still needed</a><a href="index.html#scope">Approval scope</a><a href="master-v2.1-to-v2.2.diff">Text diff ↗</a></nav><main id="content">'+body+'</main><footer>Separate review artifact. No active proposal, application, course body, export or other chat’s work has been changed.</footer></body></html>'

body = '<section id="overview"><h2>Four fixes, with the study kept intact</h2><p>The replacements below close the wording contradictions. They do not turn pending evidence or faculty decisions into completed work. Both columns are visible by default.</p><div class="summary-grid">'+''.join('<a href="#'+g['id']+'"><span>'+g['number']+'</span><strong>'+escape(g['title'])+'</strong></a>' for g in groups)+'</div></section><section id="fixes">'
for group in groups:
    body += '<section class="fix" id="'+group['id']+'"><div class="eyebrow">'+group['number']+' / FOUR FIXES</div><h2>'+escape(group['title'])+'</h2><div class="concept"><p><strong>Before:</strong> '+escape(group['conceptBefore'])+'</p><p><strong>After:</strong> '+escape(group['conceptAfter'])+'</p></div><p class="boundary">'+escape(group['boundary'])+'</p>'
    for change in [c for c in changes if c['group'] == group['id']]:
        body += '<article class="replacement" id="'+change['id']+'"><h3>§'+str(change['section'])+' · '+escape(change['title'])+'</h3><p class="meta">Active source line '+str(change['sourceLine'])+'</p><div class="comparison"><div class="before"><div class="label">BEFORE · EXACT ACTIVE WORDING</div><div class="exact">'+escape(change['before'])+'</div></div><div class="after"><div class="label">AFTER · EXACT PROPOSED WORDING</div><div class="exact">'+escape(change['after'])+'</div></div></div></article>'
    body += '</section>'
body += '</section><section id="real-evidence"><div class="eyebrow">WHAT WORDING CANNOT COMPLETE</div><h2>Two real inputs still needed before calling the proposal evidence-complete</h2>'
body += table(['Open item', 'Prepared next step', 'What would count as evidence'], [
    ('Buyer problem and value', bullets(['Obtain permission for the three planned development cases and participation from two buyers.', 'Record actual workflow/tools and observed difficulties, rather than assuming a missing SAP feature.', 'Use the blank observation sheet; keep recalled estimates separate from observed timings.']), 'Actual permitted observations and matched task records. If no meaningful remaining difficulty is found, revise the value hypothesis. A blank form is not evidence.'),
    ('Manzoor’s course-scope agreement', bullets(['Use the draft eleven-area mapping below.', 'Confirm whether the external model API plus persistent service is enough serving depth.', 'Confirm the replay/sandbox semester boundary, the 13-section Master format and independent NLP contribution.']), 'His actual response or course decision. This review sends no message and assumes no agreement.')])
body += '<p><a href="buyer-baseline-blank.csv">Download blank buyer observation sheet ↗</a> · No personal or supplier data has been entered.</p><h3>Draft course mapping for discussion</h3><p class="muted">Mapped from the locally supplied eleven-area checklist to the current Master. This is a proposed reading guide, not faculty acceptance or an official reissue of the rubric.</p>'
mapping = [
    ('1. Title and team', '§1; §6; §11', 'Product/research title and proposed ownership/resources; actual participants remain unconfirmed.'),
    ('2. Problem definition', '§2', 'Industry evidence, SAP/Keelvar overlap, proposed buyer value and three-case baseline; local evidence still pending.'),
    ('3. Objectives / outcomes', '§3; §9; §13', 'Production reliability question, bounded semester result, proposed targets and gated delivery.'),
    ('4. Users / use case', '§1; §4', 'All five roles, direct specialist entry, buyer controls, worked sourcing sequence and communication boundaries.'),
    ('5. Why AI / harnesses', '§5; §8; §12', 'Language/model tasks, deterministic controls, shared harness, Model Service and separate NLP emphasis.'),
    ('6. Deployment / governance', '§6; §10; §13', 'API and durable worker location, collection separation, ownership and release/recovery gates.'),
    ('7. Architecture', '§5; §6; §7', 'Layer responsibilities, durable state/evidence, controlled action path and planned reranking boundary.'),
    ('8. MLOps / LLMOps', '§8', 'Versioned evidence/prompts/models, tailored review triggers, validation, promotion and rollback; training remains later.'),
    ('9. Monitoring / evaluation', '§9; §13', 'Operating measures, four variants, 240 runs, matched ACC contrast, buyer subset and independent review.'),
    ('10. Security / privacy', '§10', 'Procurement-specific risks, provider payloads, access/authority controls, storage, retention and deletion checks.'),
    ('11. Cost / resources', '§11; §13', 'Full operating costs, existing allowance, people/review effort, selection and feasibility gates.')
]
body += table(['Course area', 'Master sections', 'What to review'], [[escape(x) for x in row] for row in mapping])
body += '<p><a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md">Locally supplied proposal brief ↗</a></p></section><section id="scope"><div class="eyebrow">BOUNDED ADOPTION SCOPE</div><h2>What approval would change</h2><p>Publish Master v2.2 with exactly the seven body replacements above and the two cover edits below; archive v2.1 unchanged. Preserve the existing adoption-status sentence and all remaining source wording.</p>'
body += table(['Cover metadata before', 'Cover metadata after approval'], [[escape(x['before']), escape(x['after'])] for x in metadata])
for title, items in required:
    body += '<h3>'+escape(title)+'</h3>'+bullets(items)
body += '<h3>Excluded from this approval</h3>'+bullets(excluded)+'<p class="notice"><strong>Decision needed:</strong> approve these exact four fixes and their required synchronization. The active Master remains v2.1 until that approval is given.</p><p><a href="changes.json">Exact replacements JSON ↗</a> · <a href="scope.json">Affected representations ↗</a> · <a href="verification.json">Preservation checks ↗</a></p></section>'
(OUT / 'index.html').write_text(page('Close the four Master wording gaps', body))

# Annotate complete-source headings for in-page navigation; do not change visible source wording.
full = render(proposed).replace('href="/src/', 'href="http://127.0.0.1:4310/src/')
for number in range(1, 14):
    full = full.replace('<h3>'+str(number)+'. ', '<h3 id="master-section-'+str(number)+'">'+str(number)+'. ', 1)
(OUT / 'full-proposed.html').write_text(page('Full proposed Master v2.2', '<p class="notice"><strong>Unapproved candidate.</strong> The approved/archived wording in this complete reading is the proposed state after adoption. No new source is active and no archive has been made.</p><article class="full-proposal">'+full+'</article>'))
shutil.copyfile('/Users/moe/.codex/themes/commercial-centre/reference.css', OUT / 'reference.css')

with (OUT / 'buyer-baseline-blank.csv').open('w', newline='') as file:
    fields = ['case_id', 'buyer_code', 'data_permission_record', 'workflow_current_or_saqr', 'task_order', 'actual_tools_and_available_functions', 'specific_remaining_difficulty', 'difficulty_access_configuration_integration_process_or_function', 'timing_observed_or_recalled', 'active_buyer_minutes', 'correction_minutes_included_in_active', 'manual_handoffs', 'assistance_and_familiarity', 'usable_package_yes_no', 'mandatory_condition_errors', 'material_unsupported_conclusions', 'completed_attempted_denominator', 'supplier_wait_minutes_separate', 'processing_minutes_separate', 'full_cost_and_unknowns', 'source_record_links', 'notes_and_limitations']
    writer = csv.writer(file); writer.writerow(fields)
    for _ in range(6): writer.writerow([''] * len(fields))

class Check(HTMLParser):
    def __init__(self): super().__init__(); self.ids = []; self.links = []; self.exact = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs: self.ids.append(attrs['id'])
        if tag == 'a': self.links.append(attrs.get('href', ''))

for name in ['index.html', 'full-proposed.html']:
    p = Check(); p.feed((OUT / name).read_text())
    assert len(p.ids) == len(set(p.ids)), name
    for link in p.links:
        if link.startswith('#'): assert link[1:] in p.ids, (name, link)
        elif not link.startswith(('/', 'http:','https:')):
            filename, _, fragment = link.partition('#')
            assert (OUT / filename).exists() or filename == 'verification.json', (name, link)
            if fragment:
                q = Check(); q.feed((OUT / filename).read_text()); assert fragment in q.ids
assert sha(SOURCE.read_bytes()) == sha((before_dir / SOURCE.name).read_bytes())
assert LOCK.read_bytes() == (before_dir / 'SOURCE_LOCK.json').read_bytes()
write_json('verification.json', dict(status='Static review checks passed; active files unchanged', bodyReplacements=7,
    semanticGroups=4, metadataEdits=2, exactBeforeSpansMatchedOnce=True, reversibleSourceDiff=True,
    all13SectionsPreserved=True, referencesUnchanged=True, localLinksValid=True, duplicateHtmlIds=False,
    activeSourceSha256=sha(SOURCE.read_bytes()), activeLockSha256=sha(LOCK.read_bytes()),
    activeSourceAndLockUnchanged=True, writesRestrictedTo=str(OUT.relative_to(ROOT)),
    courseAndRuntimeFilesWritten=[], buyerEvidenceCollected=False, facultyAgreementObtained=False,
    baselineSheet='Blank template only; six empty observation rows are not collected data.',
    rerankingApprovalEvidence=['docs/governance/implementation/reranking-performance-2026-10-20/APPROVED_SCOPE.json', 'docs/governance/implementation/reranking-tinybert-2026-10-20/APPROVED_SCOPE.json'],
    proposedSourceSha256=sha(proposed.encode()), browser='Not yet checked'))
print(json.dumps({'preview': str(OUT / 'index.html'), 'changes': len(changes), 'sourceUnchanged': True}))

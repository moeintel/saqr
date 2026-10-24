"""Prepare a separate approval draft. Never write active proposal or product files."""
from pathlib import Path
from collections import Counter
import difflib
import hashlib
import html
import json
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
if (OUT/'ADOPTION.json').exists():
    raise SystemExit('This approved review is frozen. Use the current adoption record; do not regenerate it.')
MASTER = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md'
BASE_HASH = 'a8ccf2469690c60206814d897312b0a284d5a856f06ebda7863d8ddad77332e0'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
source = MASTER.read_text()
assert sha(MASTER) == BASE_HASH
changes = []


def paragraph(prefix):
    matches = [part for part in source.split('\n\n') if part.startswith(prefix)]
    assert len(matches) == 1, prefix
    return matches[0]


def change(key, group, section, title, before, after, concepts):
    assert source.count(before) == 1, key
    changes.append(dict(id=key, group=group, section=section, title=title,
                        before=before, after=after, concepts=concepts))


change('M1', 'Version control', 'Cover', 'Preserve the approved version',
       paragraph('**Reference version:**'),
       '**Reference version:** Proposed 2.6 · 23 October 2026. Based on approved Master v2.5.', [])
change('M2', 'Version control', 'Cover', 'Keep the draft separate from authority',
       paragraph('**Reference control:**'),
       '**Reference control:** Review draft only. Master v2.5 remains the active approved reference. On approval, preserve its source, reader and lock bytes in the v2.5 archive before activating this successor.', [])
change('M3', 'Version control', 'Cover', 'Describe implementation and promotion separately',
       paragraph('**Adoption status:**'),
       '**Adoption status:** Awaiting Moe’s approval. Faculty approval, empirical outcomes and live release are separate. Local hybrid retrieval and TinyBERT reranking are implemented and enabled for the separately approved local trial; independent quality promotion remains pending.', ['03.05', '08.07'])

before = paragraph('The main course result is')
change('G1', 'Test on GPUs first', '3', 'Add the confirmed class work without enlarging the main study',
       before, before + '\n\nThe planned two-GPU class exercise in §6 will test model serving, request batching and memory handling before any corresponding product-hosting decision. Its runs and resources remain separate from the 240-run controller study.',
       ['01.05', '02.02', '02.03', '08.01'])
change('G2', 'Test on GPUs first', '5', 'Separate serving responsibility from ownership of a GPU fleet',
       paragraph('The conditional managed endpoint in §6'),
       'The planned class exercise in §6 adds responsibility for selecting, pinning and validating model-serving software, checking the Model Service interface, controlling running time and measuring useful capacity and full cost. A managed endpoint remains a conditional hosting alternative. The service comparison and its course suitability need faculty agreement. Running a GPU process on Saqr’s CPU host, custom kernels and multi-model routing remain outside the initial product scope. Technical note B retains the eight responsibility boundaries and detailed record contracts.',
       ['02.05', '04.01', '08.01'])
before = paragraph('Collection runs separately in finite')
change('R1', 'Recorded implementation status', '6', 'Distinguish example defaults from the local trial',
       before, before.replace('BM25 remains default.', 'Checked-in examples retain BM25 with reranking off; the separately approved local trial uses hybrid retrieval and applied TinyBERT as described in §7.'),
       ['03.05', '08.07'])
change('G3', 'Test on GPUs first', '6', 'Keep the existing hosting quote as an alternative',
       paragraph('The CPU candidate is a **DigitalOcean'),
       'The CPU candidate remains a **DigitalOcean Basic Regular Linux Droplet: 2 vCPU, 4 GiB RAM and 80 GiB SSD**, with daily disk backups. The current university IFM K2 API is the local reference connection. The earlier **IFM/K2-Horizon-7B on one Hugging Face Inference Endpoint using one AWS A10G 24 GB instance** remains an unvalidated alternative in the dated §11 cost scenario. It uses token-authenticated HTTPS over the public network; private-link access is not assumed. The class results and the existing acceptance gates must justify any hosting change.',
       ['01.05', '02.02', '02.03', '08.01'])
before = paragraph('Both candidates are unvalidated.')
change('G4', 'Test on GPUs first', '6', 'Require the same acceptance gates for a class or managed setup',
       before, before.replace('Both candidates are unvalidated.', 'The target CPU host and managed endpoint remain unvalidated; a class setup must also pass the relevant acceptance checks.'),
       ['08.01'])
before = paragraph('At Stage 1, record the host,')
class_plan = '''### Planned class serving comparison

Moe and Manzoor plan to test Saqr on two GPUs. The GPU models and memory, connection between them, model, engine, schedule and experiment allowance are not selected. Confirm these with Manzoor before freezing the comparison. Keep one replaceable runtime model behind Model Service and use permitted development tasks; class access does not authorize confidential processing.

| Class check | What to compare and record | Product decision |
| --- | --- | --- |
| Serving baseline | Connect one supported model through Model Service. Record exact model/engine versions, document fit, source-linked answer checks, cold/warm waiting, failures, memory and useful completions. | Keep the current API as the reference until a validated alternative justifies a change. |
| Continuous batching | Compare the engine’s supported request-grouping settings on the same mixture of short and long tasks. Record individual waits, correct completions and memory failures. | Adopt a measured useful setting only if quality, response and resource limits still pass; build no custom scheduler. |
| PagedAttention and working memory | Check what the selected engine actually supports, then compare supported memory settings under long inputs and overlapping requests. Retain configurations that cannot run. If the memory mechanism cannot be varied independently, do not claim an isolated PagedAttention effect. | Use the engine’s supported mechanism only after the memory and workload checks; build no custom memory allocator. |
| Use of the second GPU | If a complete model fits on each GPU, compare separate copies; if it needs a supported split, measure that arrangement and its transfer cost. Otherwise report the limitation. | Two available GPUs do not establish a need for multi-GPU production hosting. |

Keep task inputs, quality checks and model identity matched where feasible. A changed model, precision or engine is a changed configuration, so its results cannot be attributed solely to the second GPU. Freeze the class run count, time and full-cost allowance separately; do not add runs to the main controller comparison or use held-out labels for tuning. Production adoption still needs measured benefit, accepted processing terms, a feasible cost forecast and a recorded release decision.

Deeper transformer work and a new prefix-caching experiment remain deferred under Moe’s saved Later choices. Existing input limits, source checks and required class assignments remain in force.'''
change('G5', 'Test on GPUs first', '6', 'Make the class test and adoption conditions concrete',
       before, before + '\n\n' + class_plan,
       ['01.02', '01.04', '01.05', '02.02', '02.03', '08.01'])

before = paragraph('For later Outlook integration,')
operations = '''### Before shared use

Retain the existing per-case budgets and saved worker queue. Before a shared pilot, record maximum pending jobs, active model requests and spend for each buyer/team, plus the shared service limit. Start with the oldest eligible due work within those limits and keep long jobs bounded, so one buyer cannot consume the whole allowance. Freeze the order and limits in the release manifest and test two permitted users with short and long jobs. These admission and fairness checks remain work to complete; a cluster scheduler or GPU-sharing service is not required.

Treat readiness separately from a running process. Before admitting model work, verify the case store, current configuration, ownership, usage recording and required model connection. During shutdown or update, stop new dispatch, save pending work, settle or retain uncertain in-flight usage and verify that the previous owner exited. A local Stop prevents new authorized work; it does not prove that an accepted remote request has stopped or that its charge disappeared. Reuse the existing release and recovery path rather than adding a second queue or ledger.'''
change('O1', 'Shared service controls', '6', 'Clarify capacity, readiness and stopping',
       before, operations + '\n\n' + before,
       ['04.06', '05.05', '07.01', '07.03', '07.04', '08.02', '08.04'])

change('R2', 'Recorded implementation status', '7', 'Record local retrieval without claiming proven benefit',
       paragraph('**Reranking remains planned in the Master.**'),
       '**Local retrieval implementation:** the separately approved local Market Research trial has hybrid retrieval and applied TinyBERT reranking enabled. The scorer runs locally through ONNX on CPU behind Model Service. This records implementation and local activation, not independent sourcing-quality promotion or target-host acceptance. A score can reorder retrieved leads, but cannot verify a supplier, supply missing market coverage or authorize contact. Checked-in examples remain BM25 with reranking off. Source collection and live supplier communication have separate controls. Technical note A preserves retrieval, permission and fallback boundaries. The [local activation record](/docs/reviews/2026-10-21-market-research-activation/index.html) and the other chat’s dated repair/evaluation records govern their implementation.',
       ['03.05', '08.06', '08.07'])

before = paragraph('The 6 October replay processed')
recorded = '''A recorded Saved-only request/candidate test on 23 October failed to establish a complete current research review; its [measured result](/docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json) retains zero of four material review items settled and no handover. This is a different investigation from the earlier partial review, whose progress remains historical. The subsequent [declared-record draft repair](/docs/reviews/2026-10-23-draft-records/index.html) is implemented, with its real-model outcome still pending at this proposal cut-off. Engineering checks, one valid draft or a partly reviewed report do not establish a completed research task, independent relevance gains or production readiness.'''
change('R3', 'Recorded implementation status', '9', 'Retain the failed real test and pending repair outcome',
       before, before + '\n\n' + recorded, ['01.01', '01.06', '08.07'])

before = paragraph('This uses the candidates in §6')
cost = '''The following figures preserve the 20 October managed-endpoint scenario; they are not a quote for the current university API or the class GPUs. Moe reports free university/API quota. Record its actual limits and duration separately from the priced production alternative. For class and later hosting comparisons, also record startup, idle/occupied GPU time, storage, energy or hosting charges where applicable, and human operating effort; missing prices remain unknown. Free class access is not evidence of a cheaper production service. Confirm a separate class allowance and retain the existing USD 400 ceiling, USD 200 model allocation and unchanged main-study counts.'''
change('C1', 'Cost and operating evidence', '11', 'Separate free class access from sustainable product cost',
       before, before + '\n\n' + cost, ['01.06', '02.07', '08.01'])
before = paragraph('Pause the endpoint outside')
change('C2', 'Cost and operating evidence', '11', 'Make the dated hourly scenario conditional',
       before, before.replace('Pause the endpoint outside planned sessions and count cold starts, readiness errors and idle/initializing time.', 'If the dedicated hourly endpoint is selected, pause it outside planned sessions and count cold starts, readiness errors and idle/initializing time.'), ['08.01'])

before = '| Initial system / concurrent Fall studies | Five-role workspace/workflow, evidence/commercial controls, NLP corpus/pipeline, controller evaluation and operating evidence. | Permitted cases/review, reproducible results, validated model, full accounting and target persistence/restore/authority checks. |'
class_row = '| Two-GPU class comparison | Supported serving, batching and memory comparisons under §6, with separately frozen runs and resources. | Confirmed hardware/model/engine, matched quality checks, retained failures and full-cost evidence; product adoption remains conditional. |'
change('G6', 'Test on GPUs first', '13', 'Give the planned class work a separate deliverable',
       before, before + '\n' + class_row, ['01.05', '02.02', '02.03', '08.01'])
change('R4', 'Recorded implementation status', '13', 'Keep independent promotion and live release pending',
       paragraph('Reranking’s separately approved offline work remains'),
       'Hybrid retrieval and TinyBERT reranking are implemented and enabled for the approved local trial. Independent quality promotion, target deployment and full cost evidence remain pending. Checked-in examples remain BM25/off; class experiments, live communication and later training retain their separate resources and release gates.',
       ['03.05', '08.07'])
change('R5', 'Recorded implementation status', 'Technical note A', 'Retain safe defaults while recording the approved local exception',
       paragraph('**Optional hybrid:**'),
       '**Hybrid retrieval:** use one reviewed local encoder, separate public/private caches and explicit finite builds. No query/startup downloads, hosted vector service or new discovery provider is introduced by the hybrid baseline. Checked-in examples retain BM25/off. The separately approved local trial enables recorded-data hybrid retrieval and applied TinyBERT; that bounded activation does not establish independent quality promotion. Offline vector-only, matched lexical and hybrid comparisons remain diagnostics.',
       ['08.06', '08.07'])
change('R6', 'Recorded implementation status', 'Technical note A', 'Name the implemented scorer and preserve its limits',
       paragraph('**Planned reranking:**'),
       '**Local reranking:** the implemented optional scorer sits after permitted retrieval and before the eight-record cutoff. Retain exact lexical/semantic passages and the unchanged off path and shadow output. Recheck permission, scope, versions, lease and deadline before scoring/publishing. Keep Model Service, finite work/usage records, source dates and case authority. Candidate/token/timing/test limits belong to the separately approved implementation records, not product guarantees. The existing local trial is separately authorized; this revision grants no wider activation.',
       ['03.05', '08.07'])
change('T1', 'Cost and operating evidence', 'Technical note C', 'Measure the waiting phases that can actually be observed',
       paragraph('Usage Analyst exposes only authorized totals/attempts.'),
       'Usage Analyst exposes only authorized totals/attempts. Separate local, replay, live and not-sent work; preserve unknown usage and count reasoning/cache subsets only once. Join existing records by case and task to distinguish queueing, source handling, model calls and external buyer/supplier waiting. Record first delivered output only when real stream timestamps are available. Provider-internal reading/generation timing remains unknown unless the provider exposes it; elapsed call time or a progress indicator is not that measurement. Keep failures and incomplete work in the accounting and report cost per supported useful outcome.',
       ['01.03', '01.06', '02.07', '06.05'])

candidate = source
for item in changes:
    assert candidate.count(item['before']) == 1, item['id']
    candidate = candidate.replace(item['before'], item['after'], 1)

priorities = ROOT / 'docs/reviews/2026-10-22-course-priorities'
saved_path = ROOT / 'docs/reviews/2026-10-22-combined-course-plan/saved-decision-check-2026-10-23.json'
saved = json.loads(saved_path.read_text())
impact = json.loads((priorities / 'saved-choices-master-impact.json').read_text())
impact_by_id = {row['id']: row for row in impact['rows']}
course = json.loads((priorities / 'review.json').read_text())
concepts = {row['id']: row for week in course['weeks'] for row in week['concepts']}
reconciliation = []
for decision in saved['choices']:
    cid = decision['id']
    selected = bool(decision['value'])
    mapped = [item['id'] for item in changes if cid in item['concepts']]
    treatment = impact_by_id[cid]['meaningForRevision'] if selected else 'Unselected. Retain existing approved Master commitments; propose no new feature from this row.'
    if cid in ['02.02', '02.03', '08.01']:
        treatment = 'User clarified: test on the class GPUs first; product adoption depends on useful results. Preserve the saved Use in Saqr selection.'
    elif cid == '01.05':
        treatment = 'Preserve Test first. The draft proposes interpreting this as a bounded two-GPU serving/layout comparison; this interpretation awaits approval with the draft.'
    elif cid in ['01.02', '01.04']:
        treatment = 'Keep the saved Later decision. No deeper transformer project or new prefix-caching experiment is added; existing basic input and evidence checks remain.'
    elif selected and not mapped:
        treatment = 'Retain the existing Master commitment without another feature or platform. ' + treatment
    elif selected:
        treatment = re.sub(r'Whether class-first.*$', '', treatment).strip()
    reconciliation.append(dict(id=cid, courseConcept=concepts[cid]['courseName'],
        savedValue=decision['value'], savedLabel=decision['label'], selected=selected,
        proposedTreatment=treatment, changes=mapped,
        source='/ai-production-course-plan.html#concept-' + cid.replace('.', '-')))

sync = [
    {'kind':'Required after approval', 'purpose':'Create the new canonical Master and reader; preserve v2.5 bytes and its old lock.', 'paths':[
        'docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md',
        'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md',
        'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.json',
        'docs/reference/archive/v2.5/ARCHIVE.json',
        'docs/reference/archive/v2.5/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md',
        'docs/reference/archive/v2.5/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json',
        'docs/reference/archive/v2.5/SOURCE_LOCK.json',
        'docs/governance/reference-v2.6/SOURCE_LOCK.json']},
    {'kind':'Required after approval', 'purpose':'Synchronize the active Master body, version, hash and archive labels only; preserve the surrounding UI and other course bodies.', 'paths':[
        'web/src/ai-project/project-data.js', 'web/src/ai-project/project-presentation.js',
        'web/src/ai-project/project-workspace.js', 'web/src/ai-project/project-body.js',
        'web/src/ai-project/index.html', 'web/src/ai-project/sourcing-production-data.js',
        'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md',
        'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json',
        'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json',
        'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',
        'web/src/settings-definition.js']},
    {'kind':'Required after approval', 'purpose':'Update current authority citations and reference metadata only. Preserve the other chat’s implementation sections and existing course body text.', 'paths':[
        'AGENTS.md', 'README.md', 'docs/REPOSITORY_AUTHORITY.md', 'docs/architecture.md',
        'docs/assessments/ai_in_production/requirements-checklist.md']},
    {'kind':'Required after approval', 'purpose':'Refresh projections labelled as the active Master After text. Preserve original feedback, Before excerpts, dated judgments and review history.', 'paths':[
        'docs/reviews/2026-10-19-ai-in-production-revision/index.html',
        'docs/reviews/2026-10-19-ai-in-production-revision/exact-feedback-comparison.json',
        'docs/reviews/2026-10-19-ai-in-production-revision/feedback-layout.json',
        'docs/reviews/2026-10-19-ai-in-production-revision/five-tab-reconciliation.json',
        'docs/reviews/2026-10-19-ai-in-production-revision/review-manifest.json',
        'docs/reviews/2026-10-19-ai-in-production-revision/consistency-audit.json',
        'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/build_review.py',
        'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/review.json',
        'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/index.html',
        'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/verification.json']},
    {'kind':'Required after approval', 'purpose':'Add bounded approval, before/after hashes, synchronized-file evidence and focused adoption tests. Synchronize only assertions that identify the active reader; preserve prior version locks and historical contracts without weakening their coverage.', 'paths':[
        'docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/',
        'web/tests/master-v2.6-adoption.test.js',
        'web/tests/ai-project-copy.test.js', 'web/tests/project-consolidation.test.js',
        'web/tests/project-body-layout.test.js', 'web/tests/course-tab-revision.test.js',
        'web/tests/settings-experience.test.js', 'web/tests/command-refinement.test.js',
        'web/tests/integration-repairs.test.js', 'web/tests/master-v2.1-adoption.test.js',
        'web/tests/master-v2.4-adoption.test.js', 'web/tests/master-v2.5-adoption.test.js']},
    {'kind':'Excluded from this approval', 'purpose':'No runtime feature, model call, class run, purchase, supplier communication or ranking promotion. No change to saved decisions or the accepted 98-topic table.', 'paths':[
        'backend/src/', 'web/src/agents/', 'config/', 'deploy/',
        'evaluations/', 'tests/', 'five-agents-concepts.html',
        'ai-production-course-plan.html',
        'docs/reviews/2026-10-22-combined-course-plan/',
        'docs/reviews/2026-10-22-course-priorities/']},
    {'kind':'Optional separate work', 'purpose':'New or refreshed PDFs/PPT, figures, or standalone assessment rewrites need their own explicit request and settled design. Existing export bytes retain their version labels.', 'paths':['docs/exports/', 'web/src/ai-project/ASSETS/', 'docs/assessments/ai_in_production/proposal-draft.md']},
]

protected_paths = [MASTER, ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json', saved_path,
    ROOT/'ai-production-course-plan.html']
protected_paths += [ROOT/'docs/reviews/2026-10-22-combined-course-plan'/name for name in [
    'index.html','build.py','review.css','column-resize.js','view.js','combined-map.json','coverage.json']]
protected_paths += [ROOT/path for group in sync if group['kind']=='Required after approval'
                    for path in group['paths'] if (ROOT/path).is_file()]
protected = {str(path.relative_to(ROOT)): sha(path) for path in protected_paths}
evidence_paths = [
    'docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json',
    'docs/governance/implementation/draft-records-2026-10-23/DESIGN_AUDIT.json',
    'docs/governance/implementation/draft-records-2026-10-23/TRIAL_SCOPE.json',
]
evidence = {path: sha(ROOT/path) for path in evidence_paths}

OUT.mkdir(exist_ok=True)
(OUT/'baseline').mkdir(exist_ok=True)
(OUT/'baseline/master-v2.5.md').write_text(source)
(OUT/'proposed-master-v2.6.md').write_text(candidate)
(OUT/'master-v2.5-to-proposed-v2.6.diff').write_text(''.join(difflib.unified_diff(
    source.splitlines(True),candidate.splitlines(True),fromfile=str(MASTER.relative_to(ROOT)),
    tofile='REVIEW ONLY/proposed-master-v2.6.md')))
(OUT/'changes.json').write_text(json.dumps(dict(sourcePath=str(MASTER.relative_to(ROOT)),
    sourceSha256=BASE_HASH, proposedSha256=sha(OUT/'proposed-master-v2.6.md'), changes=changes,
    activationMetadata=[
        {'before': changes[0]['after'], 'after':'**Reference version:** 2.6 · 23 October 2026.'},
        {'before': changes[1]['after'], 'after':'**Reference control:** Active Master approved by Moe; v2.5 and all earlier archived references retain their original source, reader and lock bytes.'},
        {'before': changes[2]['after'], 'after':changes[2]['after'].replace('Awaiting Moe’s approval.', 'Product reference approved by Moe.')},
    ]),indent=2)+'\n')
(OUT/'decision-reconciliation.json').write_text(json.dumps(dict(
    savedSource=str(saved_path.relative_to(ROOT)), savedSourceSha256=sha(saved_path),
    savedCounts=dict(Counter(row['savedValue'] for row in reconciliation)),
    clarification=dict(concepts=['02.02','02.03','08.01'], answer='Test on GPUs first',
        status='Confirmed user answer; saved selections untouched'),
    unselectedPolicy='No blank or Not required label is an approved skip, addition or deletion.',
    rows=reconciliation),indent=2)+'\n')
(OUT/'scope.json').write_text(json.dumps(dict(status='Proposal review only; approval pending',
    sourceSha256=BASE_HASH, proposedVersion='2.6', approval=None,
    requiredSynchronization=sync, protectedHashes=protected, evidenceHashes=evidence,
    notChanged=['Research questions','40 episodes / 12 development / 8 validation / 20 held out',
      'Four controller arms and 240 runs','Five roles and buyer authority','Later K2 SFT/DPO study',
      'Current saved choices, course tables and widths','Runtime and other-chat implementation'],
    verificationAfterApproval=['Exact approved patch and activation metadata only',
      'v2.5 source/reader/lock archive bytes','Full active reader and current-source references',
      'Protected course bodies, saved decisions and other-chat work',
      'Focused adoption tests; web check/test/build for changed reader metadata']),indent=2)+'\n')
print(json.dumps({'changes':len(changes),'savedChoices':24,'unselected':56,
    'protectedFiles':len(protected),'draft':str(OUT/'proposed-master-v2.6.md')},indent=2))

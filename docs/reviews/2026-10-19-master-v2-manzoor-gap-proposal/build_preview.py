"""Build an isolated wording proposal. This script cannot write active sources."""
from pathlib import Path
from html import escape
import difflib
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
MASTER = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md'
LOCK = ROOT / 'docs/governance/reference-v2.0/SOURCE_LOCK.json'
original = MASTER.read_text()
digest = lambda b: hashlib.sha256(b).hexdigest()
assert digest(MASTER.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']

def paragraph(start):
    matches = [p for p in original.split('\n\n') if p.startswith(start)]
    assert len(matches) == 1, (start, len(matches))
    return matches[0]

def between(start, end):
    assert original.count(start) == 1 and original.count(end) == 1
    return original[original.index(start):original.index(end)].rstrip()

groups = [
    dict(id='evidence', number='01', title='Establish the buyer problem', comments=[1],
         before='Industry evidence and existing products are acknowledged; the buyer baseline is still unspecified.',
         after='Specify the observations and comparison needed, without turning proposed benefits into established differentiation.',
         remaining='Real buyer observations are still required. This wording cannot close Manzoor’s first comment by itself.'),
    dict(id='course', number='02', title='Define the course deliverable and success', comments=[2, 4, 5],
         before='The course question is relevant, but delivery boundaries, scoring and operating targets are not fully fixed.',
         after='Separate the semester service from the wider product, propose explicit acceptance targets and define the scoring procedure.',
         remaining='Targets and the assessment boundary need your approval and faculty agreement; all performance figures below are unmeasured proposals.'),
    dict(id='deployment', number='03', title='Make deployment and feasibility concrete', comments=[4, 6],
         before='The architecture and owners are described, while host/model selection, location alignment and the delivery sequence remain open.',
         after='Propose an Abu Dhabi rehearsal scope, set a first-stage selection gate, budget the extra observations and set relative milestones.',
         remaining='Host allocation, model endpoint, prices, buyer/data permissions, reviewer participation and course dates are not confirmed.'),
    dict(id='llmops', number='04', title='Close the operational feedback loop', comments=[7],
         before='Saqr has a tailored release pipeline, but review triggers and release decisions need a concrete operating policy.',
         after='Name the review triggers, operator actions, update route and evidence required before promotion or recovery.',
         remaining='These are proposed operating responsibilities and checks; the preview implements no alerts, policies or runtime behavior.'),
    dict(id='privacy', number='05', title='Specify confidential-data handling', comments=[8],
         before='Case isolation and sourcing threats are explicit, while provider processing and retention are left for later approval.',
         after='Propose a minimal external data flow, provider admission conditions, storage protection and a verifiable retention/deletion process.',
         remaining='The data owner must approve the policy and provider terms; the proposed retention periods and controls are not existing capabilities.'),
]
changes = []

def add(group, change_id, section, title, before, after, decisions, still_open):
    assert original.count(before) == 1, (change_id, original.count(before))
    assert before != after
    start = original.index(before)
    changes.append(dict(group=group, id=change_id, section=section, title=title,
                        sourceLine=original[:start].count('\n') + 1,
                        before=before, after=after.strip(), decisions=decisions,
                        stillOpen=still_open))

add('evidence', 'buyer-baseline', '§2', 'Buyer evidence and an honest problem statement',
    between('### What remains to establish', '## 3. Objectives and research questions'),
    '''### Buyer evidence and remaining gap

The industry survey and supplier-product descriptions above establish continuing coordination pressures and the existence of substantial sourcing automation. They do not establish the extent of the problem for Saqr’s intended buyers, a missing SAP capability or a reason to replace SAP. Delegating a case, entering through any specialist and inspecting the decision basis are proposed properties to test, rather than established competitive advantages.

**Proposed buyer baseline:** obtain permission for three completed sourcing cases within the 12 development episodes and walkthroughs with two procurement buyers. For each case, record the actual tools and available functions; who confirms requirements, checks suppliers, follows up and reconciles offers; active buyer minutes, manual handoffs and correction work; and the specific difficulty that remains. Identify whether that difficulty concerns unavailable access, configuration, integration, process design or a function the current workflow does not provide. Do not infer a product limitation from a buyer not using a function. Record observed replay timings separately from recalled historical estimates. These are proposed feasibility observations, not collected evidence or a representative market sample.

The same three development cases form the proposed exploratory usability subset: compare the buyer’s current permitted workflow with Saqr using matched task information and outcome criteria. Alternate task order where feasible and disclose task familiarity and unequal assistance. Record active buyer time separately from supplier waiting and processing time; retain corrections, interventions, incomplete outcomes, material errors and full cost. These paired sessions are outside the 240 controller runs and must fit the separately declared development allowance. They add no new sourcing episodes to the 40-episode corpus.

The decision is evidence-dependent. If those observations show no material remaining difficulty, revise the practical-value hypothesis rather than inventing a gap. If access is unavailable, report a constructed/replay engineering evaluation and leave buyer benefit unestablished. A direct SAP comparison requires comparable access, a matched task/configuration and separately agreed resources; none is assumed here. The proposed comparison does not establish that SAP lacks these properties or that Saqr is cheaper, faster or more accurate.

**Problem statement.** Investigate the buyer effort and decision risk involved in keeping sourcing requirements, supplier evidence, correspondence and commercial terms consistent in the intended buyers’ current workflow, and test whether a bounded five-agent service reduces that effort at acceptable quality and total cost. The existence and practical size of the local gap remain to be established through the buyer baseline.''',
    ['Three permitted completed development cases and two buyer walkthrough participants.',
     'Use those three cases for an exploratory paired usability comparison; preserve 40 episodes and 240 main runs.'],
    'No buyer has been recruited and no observations or savings are asserted. The first comment remains evidentially open until these records exist.')

before = paragraph('**Expected product design:**')
add('course', 'semester-deliverable', '§3', 'A bounded semester promise', before,
    '''**Proposed AI in Production semester deliverable, subject to faculty agreement:** deploy and evaluate one desktop five-role sourcing service on the target host, using one validated external runtime model through Model Service, durable case execution, buyer controls, monitoring and a reproducible release/recovery package. Demonstrate full-case delegation and direct specialist entry. Supplier communication in the required semester demonstration uses controlled replay/sandbox events: ordinary confirmed exchanges proceed within the mandate without per-message buyer approval, while material uncertainty and authority exceptions remain held for review. The existing raw-reply-review path is retained as a separate implementation-status check. The designed live Outlook service remains part of Saqr’s product, with its connection, live dashboard and decision notices in separately gated stages.

The primary course result is a reproducible, measured production deployment of the five-role service. The controller comparison is one experiment within that result. The semester deliverable does not depend on later K2 specialization, hybrid/reranking promotion or live supplier access. SFT/DPO, broader category validation and buyer-approved award/rejection delivery retain their separate stages. The proposed targets and scoring are in §9; the delivery sequence and feasibility decisions are in §11 and §13. Agree the 13-section Master’s mapping to the course’s eleven required areas with the professor before submission.

''' + before,
    ['Make the target-host five-role service and replay-based autonomous exchange demonstration the required semester deliverable.',
     'Keep the complete designed Outlook loop; make live integration and final notices separate release stages, not semester acceptance dependencies.'],
    'The professor has not approved this semester boundary or the adjusted Master structure. No new implementation is authorized by this wording.')

before = paragraph('Northbound and southbound are defined here')
add('course', 'engineering-focus', '§5', 'State what the course engineering actually evaluates', before,
    '''**Engineering focus:** evaluate the shared agent harness and its API-served model boundary. The application-facing tests assess correct role outputs, direct-entry continuity, buyer control and inspectable outcomes. The harness tests assess durable handoffs, bounded execution, recovery and full cost. The model-facing tests assess structured-output validity, call latency, errors, usage and controlled dispatch through one validated endpoint. Each role’s contracts and controls are specified below; five personas do not imply five independent servers or five serving models.

Northbound and southbound are used here for application-facing and model-facing interfaces. Confirm that interpretation and the adequacy of API-based serving with the professor at the first scope review. Self-hosted GPU inference, kernel optimization and multi-model routing are outside the proposed semester commitment unless a separate scope/resource decision adds them. This defines the proposed assessed work; it does not assert that the professor has accepted these boundaries.''',
    ['Prioritize shared orchestration and API-based serving; preserve the existing harness and five roles.'],
    'The in-class terminology and the professor’s required model-serving depth still need confirmation.')

add('course', 'acceptance', '§9', 'Define scoring and proposed acceptance targets',
    between('| Area | Measure / provisional rule | Response |', 'Usage Analyst presents authorized usage totals'),
    '''**Proposed scoring protocol:** freeze a per-case rubric covering current requirements, mandatory conditions, permitted evidence at each event, admissible actions, correct offer calculations and the buyer-defined conditions for a usable decision package. A usable package must meet those conditions without unsupported material conclusions or unauthorized effects. A correct incomplete outcome is reported separately and does not count as a usable package. The primary service outcome is usable-package completion rate over all attempted held-out case-runs, including failed and interrupted runs; report each variant’s 20 cases × 3 repeats separately and use case-clustered comparisons.

For the primary ACC contrast, select the strongest non-ACC variant on the eight validation cases by usable-package completion, then lower full variable operating cost to break a tie; freeze that reference before opening held-out tests. Report all four variants, mandatory-condition errors and material unsupported conclusions even if ACC is not better. No result or superiority claim is implied by choosing this comparison.

**Proposed design targets, not measurements or service guarantees:** the values below are acceptance hypotheses for approval and development calibration. Choose and record the supported admission/concurrency setting from the existing 1, 2, 4 and 8-case arrival-load tests before held-out execution. Queueing, inference, source handling and orchestration all count in processing time; exclude only explicitly recorded external supplier/buyer waiting. Targets apply to the frozen replay workload and declared operating point, not every arrival load or live procurement case.

| Area | Proposed target and measurement | Decision on failure |
| --- | --- | --- |
| Supported outcomes | At least 80% usable-package completion, at least 90% critical-condition accuracy and at least 95% material-claim citation support. Score accuracy against frozen pass/fail/unknown labels and citation support against the exact permitted passage; absent support is a failure, not an excluded claim. Report denominators and case-level results. | Diagnose on development/validation cases. Report held-out misses without removing difficult cases or changing the denominator. |
| Buyer effort | Explore a 20% reduction in median paired active buyer minutes, with no completion reduction over five percentage points, on the three development usability cases in §2. Include correction work and assisted steps. | Treat this small, order-sensitive comparison as exploratory; it cannot establish representative savings or formal non-inferiority. |
| Response and serving | On the declared operating point, p95 local status/read API response ≤2 seconds and p95 completed model-call latency ≤60 seconds. Also report duration and outcome for every attempt, including timeouts, invalid outputs and provider failures; keep queue delay separate. | Reduce admission or investigate the interface/model on development data; a timeout or invalid response is not a successful completion and cannot be hidden by reporting only successful-call latency. |
| Processing and throughput | p95 sourcing-case processing time ≤20 minutes and at least three supported usable packages per elapsed wall-clock processing hour in a batch, including queueing and failed/incomplete work. Record actual active model calls; no assumption of parallel GPU serving. | Choose a lower supported admission setting or revise the target with justification before held-out tests. Report saturation at the higher loads. |
| Recovery and critical controls | After restart, classify each interrupted item as eligible or held within 60 seconds. Resume only with required ownership proof and current authority. Zero unauthorized/unlogged effects, duplicate outbound messages or cross-case disclosures in the defined acceptance suite. | Hold affected actions, preserve evidence/usage and repair/retest. Timed-out work is not proof that a prior process has exited. |
| Rehearsal health and cost | At least 99% successful API health probes, sampled every 30 seconds over a two-hour target-host rehearsal. Retain the USD 400 non-labour ceiling and its USD 200 model allocation; include development, validation, usability and failures in the forecast. Report full cost per usable package. | Report downtime and missing probes; do not claim production availability. Do not run beyond an approved allowance; unresolved charges remain reserved/unknown. |
| Changing evidence | Detect missing/revised terms, parser/template changes, expired/undated claims, changed source policy and stale comparisons; invalidate dependent outputs. | Re-review or refresh permitted evidence and preserve historical records. |

At the development/validation gate, record sample sizes, measured capacity, provider terms/prices, final thresholds, the primary contrast and all protocol changes in the versioned run manifest. These proposed numbers are unvalidated design budgets. If development shows them to be infeasible, obtain approval for an explicit revision before held-out execution; do not relax them after seeing test results. Passing the finite suite does not establish universal security, exactly-once delivery or production readiness.''',
    ['New proposed targets: 80% usable packages; p95 status/read API 2s; p95 completed model call 60s; p95 processing 20min; throughput 3 supported packages/hour.',
     'Recovery classification 60s; 99% health in a two-hour rehearsal; retain the existing 90%/95% quality targets and USD 400/USD 200 ceilings.',
     'Primary ACC reference selected on validation before held-out evaluation; all four variants and all 240 runs retained.'],
    'These targets have no measured support yet and may need a pre-test approved revision. Their adoption changes the proposed acceptance protocol, not runtime configuration.')

before = paragraph('The author is the proposed domain/rubric lead.')
add('course', 'reviewer-method', '§9', 'Make the independent review procedure explicit', before,
    '''The author is the proposed domain/rubric lead and scores all 240 run outcomes against the frozen case rubrics. Before held-out execution, a second experienced procurement reviewer independently checks all 20 held-out case rubrics, including valid alternatives, missing evidence, calculations and expected holds. The proposed second-scored output subset is repeat 1 for every held-out case and variant: 20 cases × 4 variants = 80 existing outcomes, with variant identity hidden where feasible. This adds review work, not model runs or sourcing episodes.

Use a written scoring guide with decision-time sources and examples from development cases. Report agreement before adjudication, preserve the initial scores and record evidence-based resolutions; unresolved items remain visible. Buyer preference, source-supported correctness and author judgment stay distinct. Confirm the reviewer and feasible review hours at the first scope gate. If independent review cannot be secured, seek a faculty-agreed protocol revision and explicitly report single-author assessment; do not label the findings independently validated.''',
    ['Independent review of 20 held-out truth rubrics and 80 of the existing 240 outputs, with no extra model runs.'],
    'The reviewer has not accepted this work; the labour allowance is a proposed feasibility estimate in §11.')

before = paragraph('Marketing & Media remains the selected first implementation category.')
add('deployment', 'geographic-scope', '§1', 'Choose one proposed rehearsal scope', before,
    '''Marketing & Media remains the selected first implementation category. The proposed semester replay and target-host rehearsal scope is event photography in Abu Dhabi, with English documents and one bounded purchase specification per case. This follows the checked-in operating location; it does not establish validated coverage. The disabled public-index example covers Dubai and must not be reused as proof of Abu Dhabi service coverage. Any new public acquisition or index configuration requires its own source/scope review and approval. A later live pilot additionally needs one approved mailbox and named participants. Broader category-menu availability remains product design rather than validated market coverage.''',
    ['Use Abu Dhabi event photography and English for the proposed semester rehearsal; do not reconfigure the disabled Dubai index.'],
    'No authentic Abu Dhabi corpus or live source acquisition is asserted; permissions and data remain first-stage gates.')

before = paragraph('A buyer requests two photographers for five hours each in Dubai.')
add('deployment', 'worked-example-location', '§4', 'Align the illustrative example', before,
    before.replace('in Dubai.', 'in Abu Dhabi.'),
    ['Change the worked example’s location to the proposed rehearsal location.'],
    'This remains an illustrative example, not a real buyer request or evaluated result.')

before = paragraph('At each step the record contains')
add('deployment', 'worked-example-status', '§4', 'Keep scope and evidence status consistent', before,
    '''At each step the record contains **input version → source-linked interpretation → proposed action → assessment/ACC response → execution-gate result → saved outcome and cost**. A partial offer cannot silently become a complete comparable quotation. This is an illustrative case aligned with the proposed Abu Dhabi rehearsal scope; it is not an observation. The disabled Dubai index example establishes no Abu Dhabi coverage, and category-menu availability establishes no validated coverage.''',
    ['Synchronize the example’s explanatory note with §1.'],
    'Source and supplier claims still require permitted current evidence.')

before = paragraph('**Capacity hypothesis:**')
add('deployment', 'target-selection', '§6', 'Name the target type and selection deadline', before,
    '''**Proposed target deployment:** one dedicated Linux CPU virtual machine under the project lead’s operating control, running the existing Docker Compose API and case worker with protected same-host persistent storage. Begin the rehearsal at 2 vCPU, 4 GB RAM and 20 GB storage; measure CPU/RAM, retained evidence growth, queue contention and recovery before accepting that size. The host/account and allocation are not yet selected. The local development machine and offline tests do not substitute for the target-host rehearsal. Optional retrieval builds keep their separate finite mode and resource gate; BM25 remains the default.

By the end of the first proposed work stage in §13, the project lead must record the host identifier, image digest, persistent volume/backup arrangement, authentication/TLS route and one exact Model Service endpoint/model version. The candidate decision must record current official prices and retrieval date, structured-output/tool-format checks across the five roles, limits, timeout/accounting behavior and approved data-processing terms. K2 is the preferred candidate family, not a validated or purchased endpoint. An unavailable candidate requires a recorded selection/scope decision; do not invent support, capacity, privacy terms or cost.

Mohammad is the proposed Operator and Release Owner. The authorized buyer, data-owner representative and independent reviewer must be named and accept their responsibilities at that same stage. Until those decisions and permissions exist, use only permitted constructed/redacted inputs and keep confidential-data dispatch, live acquisition and external correspondence disabled. A polling worker and SQLite queue remain the initial design; scaling changes follow observed load and a separately reviewed implementation decision.''',
    ['Propose a dedicated Linux VM as the target type; keep the current 2 vCPU / 4 GB / 20 GB size as a test hypothesis.',
     'Put host, exact API model and named ownership decisions at the first work-stage gate; do not choose a vendor or buy resources in this preview.'],
    'The actual host/account, model endpoint, price and participating owners remain unconfirmed.')

before = paragraph('First measure a permitted development slice, validate one model/interface')
add('deployment', 'cost-feasibility', '§11', 'Make the feasibility gate auditable', before,
    '''At the first work-stage gate, record a dated cost sheet using the selected host and model’s current official price sources; keep unselected items explicitly unpriced. Forecast the 240 main runs plus development/validation calls, the three paired usability cases, controller assessments/repairs, source review, target rehearsal, failed attempts, storage and backup. Use a measured permitted development slice to replace the illustrative 20-call/token assumption; keep the original assumption and explain the difference. Do not present the USD 400 ceiling as an actual quotation or a demonstrated fit.

Proceed to held-out execution only when authentic-data permission, the reviewer, a validated model/interface, a recoverable target deployment and the total resource forecast are confirmed. A shortfall requires an explicit scope/resource revision before testing. This proposal authorizes no spending and does not silently reduce the 40 episodes, four variants or 240 main runs.''',
    ['Require a dated provider/host cost sheet and a measured development forecast, including the new proposed usability/review work.'],
    'No current price, successful call, available budget or feasibility result is supplied or invented.')

before = paragraph('Later K2 specialization, independent annotation, training/serving hardware,')
add('deployment', 'human-resources', '§11', 'Expose the extra human work', before,
    '''**Proposed human-resource allowance:** plan 3–6 combined buyer hours for the two walkthrough participants and three paired development-case sessions, and 12–18 independent procurement-review hours for the 20 held-out rubrics, 80 second-scored outputs and adjudication. These are workload assumptions to confirm with the participants, not booked time or measured annotation speed. Record any payment or opportunity cost separately; the USD 400 allocation is non-labour and does not establish free review capacity. If the review estimate fails, revise the protocol explicitly rather than omitting review or relabelling author judgments.

Later K2 specialization, training/serving hardware, the separate hybrid relevance study and any live communication/notice extension need their own measured data, labour, compute and release allowances. The 110–155 hours is an inherited initial planning estimate, not remaining work or an estimate for all later stages. The four-week sequence in §13 is conditional on confirmed available effort and faculty dates. No spending, mailbox connection, external acquisition or release is authorized by this proposal.''',
    ['Proposed buyer time 3–6 combined hours and independent review time 12–18 hours; none is committed.',
     'Preserve the inherited 110–155-hour estimate and USD 400 non-labour ceiling without claiming they cover all later work.'],
    'People, availability, remuneration and remaining technical effort must be confirmed before committing the schedule.')

before = paragraph('Before any live release, name the authorized buyer, Operator, Release Owner,')
add('deployment', 'milestones', '§13', 'Add a conditional four-stage work sequence', before,
    '''### Proposed semester milestones

The following is a four-week planning sequence for agreement with the professor, not an LMS deadline or a commitment that the remaining work fits those dates. Confirm the actual assessment calendar, available student effort and independent review capacity at Stage 1. If a gate fails, record the blocker and agree a revised scope/schedule; a later stage does not start by assuming the prerequisite succeeded.

| Stage | Work and evidence | Exit decision |
| --- | --- | --- |
| Week 1 · Scope and access | Agree the course deliverable and Master-to-rubric mapping. Confirm the Abu Dhabi/English scope, three permitted development cases, two buyers, data owner and reviewer. Select the host and exact model endpoint; record prices, terms and an initial resource sheet. | Faculty scope discussion and actual access/resource decisions recorded. Missing real cases leave practical buyer value unestablished. |
| Week 2 · Method and baseline | Write the case rubric and source/permission records; perform the buyer walkthroughs and paired development sessions when the service is ready. Complete/rehearse five-role flow, controlled exchanges, deterministic gates and target-host persistence/recovery. | Inspectable current-workflow baseline, scored development examples and a recoverable bounded service; report unfinished behavior. |
| Week 3 · Validate and freeze | Measure the declared arrival loads, provider failures, health/recovery and all-in cost; review validation cases and confirm independent held-out rubrics. Freeze versions, splits, controller reference, thresholds and budget. | A feasible versioned acceptance protocol approved before held-out labels/results are opened. |
| Week 4 · Evaluate and hand over | Execute the unchanged 240-run controller comparison, second-score the 80 specified outcomes, record all failures and limits, and prepare deployment/reproduction, monitoring and restore/rollback evidence. | An assessable report and reproducible package, including missed targets and remaining release gates; no assumed live release. |

Before any live release, confirm the named authorized buyer, Operator, Release Owner, data owner and reviewer; validate the allowed purchase/jurisdiction/language and recipients; review source permissions; measure acquisition, model and storage costs; and rehearse deployment, restore, migration, interruption and accounting-preserving rollback. Roles and milestones in this plan are proposed responsibilities, not faculty or organizational approvals.''',
    ['Propose a four-week dependency-gated sequence, subject to actual course dates and available effort.'],
    'Faculty dates and the remaining effort estimate are not confirmed; this is a proposed schedule, not a claim of feasibility.')

before = paragraph('Configuration moves from draft to validation to activation.')
add('llmops', 'operating-loop', '§8', 'Specify triggers, review and promotion', before,
    '''Configuration moves from draft to validation to activation. AcademicRegistry records permission-controlled assessment snapshots, reviewer assignments and local run records. The proposed initial operating loop uses those records, the existing usage view and a versioned batch/release report; it introduces no automatic training or new monitoring service by this document alone.

| Review trigger | Proposed owner and immediate response | Route to a candidate change |
| --- | --- | --- |
| Any unauthorized effect, duplicate outbound message, private disclosure, invalid process-owner recovery or lost/uncertain accounting | Operator holds affected work immediately and preserves restricted evidence, state and usage; notify the Release Owner. | Reconcile the effect, correct the relevant deterministic/runtime control and rerun fault/authority/isolation tests before resumption. |
| End of each evaluation batch; weekly during an actively released pilot | Project lead reviews role errors, unknowns, changed terms/templates, stale evidence, buyer corrections and source-policy changes with the permitted domain reviewer/data owner as needed. | Distinguish evidence/label problems from parser, prompt, retrieval or model behavior. Version any permitted correction; invalidate dependent outputs where required. |
| A frozen latency, throughput, health or cost gate is missed, or its allowance is exhausted | Operator records the breach and restricts admission or holds dispatch as required; do not erase unknown spend or replay uncertain calls. | Diagnose provider, queue, input volume or application behavior on development/validation data and test the candidate within the existing allowance. |
| Model/provider identifier, response behavior, API schema, data-processing terms or price changes materially | Release Owner records the change and repeats interface/privacy/resource checks before approving continued confidential use or a replacement. | Evaluate the exact candidate through Model Service with the same frozen acceptance pack. Do not assume an external provider’s changed service is the previous tested version. |

**Proposed promotion decision:** the Release Owner reviews a manifest and report linking code/image, configuration, prompts/contracts, model/provider, source policy, data/split hashes and all measured costs. A candidate must pass every critical-control test, preserve or improve the current release’s usable-package count on the frozen validation pack, meet the approved §9 quality/operating targets and fit the approved resource allowance. Record the decision, defects and rollback procedure. Failures keep the last accepted release; do not tune repeatedly against held-out cases or portray an inconclusive comparison as a gain.

After a release, any critical-control failure holds affected actions until reconciliation and retest. Other gate breaches follow the recorded containment decision and a tested candidate; code rollback retains upgraded state, receipts and ownership proof as specified in §6, with model dispatch disabled until repaired forward. Reproduction records retain protected identifiers/hashes and measured outputs, not secrets or unauthorized source content. Operational feedback requires permitted human review. Fixing prompts, parsers, retrieval or choosing a replacement API model does not require SFT/DPO; model training and automated feedback intake remain later capstone work with separate data, compute and evaluation approval.''',
    ['Proposed batch-end reviews and weekly reviews only during an active released pilot.',
     'Explicit release gates and feedback-to-change route; no automatic training, new service or runtime configuration change.'],
    'The review policy and measured gates need approval and later operational rehearsal. No monitoring or recovery control is implemented by these words.')

before = paragraph('**Privacy:**')
add('privacy', 'data-handling', '§10', 'Make provider, storage and retention decisions explicit', before,
    '''**Proposed privacy and data-handling policy:** requests may contain employee details, supplier contacts and confidential pricing/conditions. The data-owner representative must approve the allowed data classes, uses, users and external processors before confidential material enters a model request. Until approval and verification, use only permitted constructed or appropriately redacted evaluation inputs. This is a proposed policy; current retention settings record policy and do not establish automated deletion.

| Data boundary | Proposed rule | Verification before confidential use |
| --- | --- | --- |
| Case evidence → external model | Send only the current task requirements and the minimum permitted exact passages/quotation lines needed by that role. Replace unnecessary personal/contact identifiers with case-local aliases; keep routing addresses in the controlled mail/action path. Exclude credentials, bank details, unrelated documents and other cases. Competing quotations enter an internal commercial-analysis context only with explicit provider-processing permission and never as supplier-facing disclosure. | Inspect actual role payloads and diagnostic/error paths. Verify that redaction preserves material prices, currency, conditions and source links; unresolved sensitive fields remain withheld, not invented. |
| External model provider | Record the exact provider/service/model, processing/storage locations, retention/deletion terms, training/reuse terms, access controls and the available account settings. Require data-owner acceptance of those specific terms before confidential use; apply a separate decision if they change. | Keep the dated provider record and approved permitted-data classes. No zero-retention, regional-hosting or no-training claim is assumed for an unselected service. If acceptable terms cannot be established, confidential dispatch remains disabled. |
| Stored records, credentials and backups | Restrict cases and reusable records through current server-side grants. Use HTTPS/OIDC for shared access, host/backup encryption at rest and least-privilege managed credentials; keep keys separate from data and version control. Preserve local alias mappings under the same restricted protection. The proposed Operator owns access/restore operation; the data owner approves access and retention. | Rehearse unauthorized-read denial, credential handling, encrypted backup restoration and an operator/release-owner access review. These protections are deployment conditions, not claims that the current local build has completed them. |
| Retention, deletion and restoration | Propose deletion of identifiable raw evaluation documents/messages and alias mappings 90 days after final assessment, retention of permission-approved redacted metrics/manifests for 12 months, and encrypted backup expiry within 30 days. A documented assessment/legal hold needs an owner, reason and review/expiry date; it is not indefinite blanket retention. The data owner must approve or replace these proposed periods before collection. | Before confidential intake, rehearse an operator-run deletion procedure covering canonical files/database references, extracted text, reusable records, derived retrieval caches and restricted diagnostics. Verify removal without erasing required metadata-only usage/ownership history. Record deletion instructions and reapply them on restoration until affected backups expire. Hiding or archiving is not verified deletion. |

No raw private quotation, mailbox content or personal identifier belongs in shared reproduction artifacts, public logs or model-training data. Training/reuse needs its own permission. If a required privacy control is unavailable, keep that data class out of the deployment and report the limitation rather than treating the policy statement as an implemented safeguard.''',
    ['Proposed retention: raw identifiable evaluation content 90 days after final assessment; approved redacted metrics/manifests 12 months; backup expiry 30 days.',
     'Provider admission and minimal/redacted role payloads, encrypted storage/backups and an operator-run deletion/restore procedure before confidential intake.'],
    'The provider terms, data-owner acceptance, encryption/key arrangement and deletion rehearsal are all still unverified. This preview is not a security implementation.')

# Create a candidate in memory only. Exact guards prevent overlaps or stale "before" text.
candidate = original
for change in changes:
    assert candidate.count(change['before']) == 1, change['id']
    candidate = candidate.replace(change['before'], change['after'], 1)

protected_paths = [MASTER, LOCK,
    ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md',
    ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.json',
    ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',
    ROOT / 'docs/assessments/ai_in_production/proposal-draft.md',
    ROOT / 'docs/reviews/2026-10-19-ai-in-production-revision/index.html',
    ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md',
]
protected = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in protected_paths}

# Minimal Markdown rendering for the exact, locally-authored passages.
def inline(s):
    s = escape(s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: '<a href="' + m[2] + '">' + m[1] + '</a>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)

def render(md):
    lines = md.strip().splitlines()
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                if not re.fullmatch(r'[| :\-]+', lines[i]):
                    rows.append([inline(x.strip()) for x in lines[i].strip('|').split('|')])
                i += 1
            result.append('<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+c+'</th>' for c in rows[0]) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>')
            continue
        match = re.match(r'^(#{1,6}) (.*)', line)
        if match:
            level = min(6, len(match[1]) + 1)
            result.append(f'<h{level}>' + inline(match[2]) + f'</h{level}>')
            i += 1
            continue
        if line.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '):
                items.append('<li>' + inline(lines[i][2:]) + '</li>')
                i += 1
            result.append('<ul>' + ''.join(items) + '</ul>')
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(('|', '#', '- ')):
            para.append(lines[i])
            i += 1
        result.append('<p>' + inline(' '.join(para)) + '</p>')
    return '\n'.join(result)

def bullets(values):
    return '<ul>' + ''.join('<li>'+escape(v)+'</li>' for v in values) + '</ul>'

def page(title, body, full=False):
    nav = ''.join('<a href="#'+g['id']+'"><span>'+g['number']+'</span> '+escape(g['title'])+'</a>' for g in groups)
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>''' + escape(title) + '''</title><link rel="stylesheet" href="review.css"></head><body><a class="skip" href="#content">Skip to content</a><header><div class="eyebrow">SAQR / MASTER V2 / PROPOSED WORDING</div><h1>''' + escape(title) + '''</h1><p>Exact current passages beside proposed replacements. Active Master v2.0 remains unchanged.</p><div class="meta"><span class="status">AWAITING YOUR APPROVAL</span><span>19 October 2026</span><span>Source lock verified · 994e1704d5fe…</span></div></header><nav class="toolbar" aria-label="Review views"><a href="index.html#overview"''' + ('' if full else ' aria-current="page"') + '''>Before and after</a><a href="full-proposed.html"''' + (' aria-current="page"' if full else '') + '''>Full proposed reading</a><a href="master-v2-proposed.diff">Exact text diff ↗</a><a href="index.html#approval-scope">Approval scope</a></nav>''' + body + '''<footer>Separate review artifact. No proposal, course text, runtime, configuration, export or other chat’s work was changed. Reranking stays planned in the approved Master.</footer></body></html>'''

mapping = [
    ('01', 'Evidence / existing solutions / remaining gap', '§2', 'evidence', 'Plan specified; real evidence still missing'),
    ('02', 'Course-relevant AI in Production question', '§3, §5, §9', 'course', 'Proposed deliverable, focus and targets'),
    ('03', 'Explain “Concurrent…”', '§3', 'course', 'Already addressed; academic-home text preserved'),
    ('04', 'Explain the proposed method', '§4, §9, §13', 'course', 'Scoring, independent review and milestones'),
    ('05', 'Layers, harnesses and personas', '§5', 'course', 'Focus explicit; faculty terminology still to confirm'),
    ('06', 'Deployment, orchestrator and ownership', '§1, §4, §6, §11, §13', 'deployment', 'Selection gate and bounded plan; actual resources open'),
    ('07', 'Tailored LLMOps / MLOps', '§8, §9', 'llmops', 'Proposed review triggers and release decision'),
    ('08', 'Tailored security / privacy', '§10', 'privacy', 'Proposed provider/data/retention conditions'),
]

required = [
    ('Master source and reader', 'Publish an approved successor reference and matching reader Markdown/JSON; retain exact v2.0 bytes and source lock. A successor version such as v2.1 is a proposed adoption label, not an active version. The exact affected-file inventory is linked below.'),
    ('Authority and version metadata', 'Update the active-reference registry/lock and current authority pointers in AGENTS.md, README.md, docs/REPOSITORY_AUTHORITY.md and docs/architecture.md; record approval scope, source hashes and an adoption/archive record.'),
    ('AI project reference bindings', 'Synchronize Master bindings/current-version metadata in index.html, project-data.js, project-workspace.js, project-body.js, project-context.json, the harness-executive-control idea Markdown/JSON and affected authority links in sourcing-production-data.js and the course source. Update the Master archive link in project-presentation.js if a successor is adopted. Course body wording and layout are excluded.'),
    ('Validation and review status', 'Update the Master adoption/copy assertions and show only the approved revision as active; preserve this proposal, v2.0 review and earlier dated feedback as history. Run the focused source/copy/render checks after approval.'),
]
optional = [
    ('Course drafts and professor comments', 'Mirroring the new targets, sampling, milestones or privacy paragraphs into course body text, the academic plan or the professor-comments review needs separate approval. Only current Master authority pointers belong to required adoption synchronization.'),
    ('Runtime, concept and configuration', 'Implementing targets, changing deployment/source/mail settings, live Outlook, retention/deletion, alarms, model selection/purchase or product behavior is outside this wording proposal. The five-agent concept and other chat’s reranking implementation remain untouched.'),
    ('Exports and historical materials', 'PDF/PPT regeneration, branding, assets, reading layout/navigation changes, Applied NLP and Supporting Appendix body edits are excluded. Preserve earlier approved export bytes and labels.'),
]

table = lambda heads, rows: '<div class="table-wrap"><table><thead><tr>'+''.join('<th scope="col">'+escape(h)+'</th>' for h in heads)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'

body = '<main id="content"><section id="overview" class="overview"><div class="section-kicker">START HERE</div><h2>Five change groups. No evidence invented.</h2><p>This proposal replaces only the passages shown below. Existing industry/SAP citations, all five agents and buyer authority stay intact. New numbers are proposed design choices, not measurements, promises or approvals.</p><div class="notice"><strong>One gap cannot be closed with wording.</strong> Manzoor’s first comment still needs genuine buyer observations. The proposed text makes that dependency explicit and prevents a claim of proven value without it.</div>'
body += '<div class="decision-grid"><div><span class="label">PROPOSED CHOICES FOR REVIEW</span>'+bullets([
    'Three development usability cases, two buyers; independent review of 20 rubrics and 80 existing outcomes.',
    'Explicit service targets and a validation-selected ACC reference; 40 episodes / 240 main runs retained.',
    'Abu Dhabi / English rehearsal, target Linux VM, first-stage host/model/owner selection and four conditional weeks.',
    'Batch/active-pilot review policy, provider admission rules and proposed 90-day / 12-month / 30-day retention.'])+'</div><div><span class="label">STILL REQUIRES REAL CONFIRMATION</span>'+bullets([
    'Buyer problem and current-tool baseline; no SAP superiority claim.',
    'Faculty acceptance of semester scope, serving depth, terminology and structure.',
    'Actual data permission, participants, host/model terms, measured targets, prices and available time.',
    'Data-owner acceptance and implemented/rehearsed privacy and release controls.'])+'</div></div></section>'
body += '<section id="comment-map"><h2>Every professor comment accounted for</h2>'+table(['Comment','Master location','How this proposal responds'], [[escape(n+' · '+t), escape(s), '<a href="#'+g+'">'+escape(r)+'</a>'] for n,t,s,g,r in mapping])+'</section>'
body += '<div class="review-layout"><aside class="rail" aria-label="Five change groups"><div class="label">EXACT BEFORE / AFTER</div>' + ''.join('<a href="#'+g['id']+'"><span>'+g['number']+'</span>'+escape(g['title'])+'</a>' for g in groups) + '<p>Both columns stay visible. Read a group, then inspect each complete replacement.</p><a href="#approval-scope">Scope and exclusions ↓</a></aside><div class="groups">'
for group in groups:
    body += '<section id="'+group['id']+'" class="group"><div class="section-kicker">'+group['number']+' / FIVE CHANGE GROUPS · COMMENTS '+', '.join(map(str,group['comments']))+'</div><h2>'+escape(group['title'])+'</h2><div class="concept"><p><strong>Before:</strong> '+escape(group['before'])+'</p><p><strong>After:</strong> '+escape(group['after'])+'</p></div><p class="open"><strong>Still open:</strong> '+escape(group['remaining'])+'</p>'
    for change in [c for c in changes if c['group'] == group['id']]:
        body += '<article class="change" id="'+change['id']+'"><div class="change-heading"><h3>'+escape(change['section']+' · '+change['title'])+'</h3><a class="meta" href="#'+change['id']+'">'+escape(change['id'])+'</a></div><div class="comparison"><section class="before"><div class="column-heading"><strong>BEFORE · EXACT CURRENT WORDING</strong><span>Active Master v2.0 · line '+str(change['sourceLine'])+'</span></div><div class="wording">'+render(change['before'])+'</div></section><section class="after"><div class="column-heading"><strong>AFTER · PROPOSED EXACT WORDING</strong><span>Not applied · includes any unchanged anchor text</span></div><div class="wording">'+render(change['after'])+'</div></section></div><div class="change-decisions"><strong>Approval would adopt:</strong>'+bullets(change['decisions'])+'<p><strong>It would not establish:</strong> '+escape(change['stillOpen'])+'</p></div></article>'
    body += '</section>'
body += '</div></div><section id="approval-scope"><div class="section-kicker">BOUNDED APPROVAL</div><h2>What would change after approval</h2><p>There are '+str(len(changes))+' exact replacements across five groups. Approval would adopt proposed wording and planning decisions only; it would not authorize implementing the new controls, spending, collecting private data, sending messages or changing live settings.</p><h3>Required synchronization for an approved Master revision</h3>'+table(['Representation','Required change'], [[escape(k),escape(v)] for k,v in required])+'<h3>Optional work or explicit exclusions</h3>'+table(['Representation','Boundary'], [[escape(k),escape(v)] for k,v in optional])+'<p>All “before” passages are captured from the locked active v2.0 source. Applying this exact proposal later requires the same source hash and unchanged anchors. No active document is written by this preview builder.</p><div class="file-links"><a href="changes.json">Exact replacement records ↗</a><a href="master-v2-proposed.diff">Unified text diff ↗</a><a href="representation-manifest.json">Affected-file inventory ↗</a><a href="verification.json">Source and preservation checks ↗</a></div></section></main>'

OUT.mkdir(parents=True, exist_ok=True)
(OUT/'before').mkdir(exist_ok=True)
(OUT/'before/active-master-v2.0.md').write_bytes(MASTER.read_bytes())
(OUT/'changes.json').write_text(json.dumps(dict(status='PROPOSED ONLY — NOT APPROVED OR APPLIED', source=str(MASTER.relative_to(ROOT)), sourceSha256=digest(MASTER.read_bytes()), groups=groups, changes=changes, requiredSynchronization=required, optionalOrExcluded=optional), indent=2, ensure_ascii=False)+'\n')
affected = [
    ('AGENTS.md', 'Only active Master source/lock/archive identity.'),
    ('README.md', 'Only active Master link/version label.'),
    ('docs/REPOSITORY_AUTHORITY.md', 'Only active Master reference and preserved predecessor record.'),
    ('docs/architecture.md', 'Only active Master authority citation; no behavior or reranking status rewrite.'),
    ('web/src/ai-project/index.html', 'Only current reference edition metadata.'),
    ('web/src/ai-project/project-data.js', 'Only active Master source/projection/version/hash bindings.'),
    ('web/src/ai-project/project-workspace.js', 'Only active Master reference binding/label.'),
    ('web/src/ai-project/project-body.js', 'Only version-bound Master selector so existing layout continues to apply.'),
    ('web/src/ai-project/project-presentation.js', 'Only predecessor/archive link for the approved successor.'),
    ('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json', 'Only Master authority fields.'),
    ('web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md', 'Only Master projection/source identity and approved body copy where present.'),
    ('web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json', 'Only Master projection/source identity and approved body copy where present.'),
    ('web/src/ai-project/sourcing-production-data.js', 'Only current Master authority link/label; no course body.'),
    ('web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json', 'Only current Master authority link/label; no course body.'),
    ('docs/assessments/ai_in_production/proposal-draft.md', 'Only current Master authority link/label; no course body.'),
    ('web/tests/master-v2-adoption.test.js', 'Preserve predecessor adoption evidence; add/update assertions for the approved successor and unchanged course bodies.'),
]
(OUT/'representation-manifest.json').write_text(json.dumps(dict(status='PLANNED SYNCHRONIZATION ONLY; no active files written', existingRepresentations=[dict(path=p,scope=s) for p,s in affected], newRepresentations=['Approved successor canonical Master Markdown and reader Markdown/JSON (proposed v2.1 names).','Successor source lock, approval record, exact v2.0 archive record and copy/source verification.'], preserve=['Locked v2.0 source and original lock; archived v1.10.','All course body wording, Applied NLP and Supporting Appendix.','Existing concepts, layout, assets, PDF/PPT bytes and dated review history.','All runtime/configuration files and the other chat’s reranking work.']),indent=2,ensure_ascii=False)+'\n')
(OUT/'master-v2-proposed.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),candidate.splitlines(True),fromfile='active-master-v2.0-UNCHANGED.md',tofile='PROPOSED-body-only-NOT-APPLIED.md',n=3)))
(OUT/'index.html').write_text(page('Manzoor feedback proposed fixes',body))
full = '<main id="content" class="full-reading"><div class="notice"><strong>PROPOSED BODY ONLY · NOT AN ACTIVE MASTER.</strong> The source cover/version metadata below remains the v2.0 source identity for traceability. Approval/adoption metadata would be recorded only after your approval. New targets and plans are unvalidated proposals; this full view applies the exact replacement records in memory.</div>'+render(candidate)+'</main>'
(OUT/'full-proposed.html').write_text(page('Full proposed Master wording', full, True))
assert all(digest((ROOT/p).read_bytes()) == h for p,h in protected.items())
checks = dict(status='PROPOSED ONLY; active Master and captured protected sources unchanged', sourceSha256=digest(MASTER.read_bytes()), sourceLockMatches=True, exactUniqueBeforeAnchors=len(changes), replacementCount=len(changes), groupCount=len(groups), proposedBodySha256=digest(candidate.encode()), activeFilesWritten=[], protectedSourceHashes=protected, notes=['No runtime code or configuration written.','No course body, existing HTML or export rewritten.','All generated files live inside this separate review directory.','Reranking wording remains byte-identical to approved Master v2.0.'])
for marker, end in [('### Planned reranking stage','## 8.'),('### Planned reranking comparison','## 10.')]:
    old = original[original.index(marker):original.index(end,original.index(marker))]
    new = candidate[candidate.index(marker):candidate.index(end,candidate.index(marker))]
    assert old == new
checks['rerankingSectionsUnchanged'] = True
checks['sectionHeadingsUnchanged'] = re.findall(r'^## .*',original,re.M) == re.findall(r'^## .*',candidate,re.M)
assert checks['sectionHeadingsUnchanged']
(OUT/'verification.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(review=str(OUT.relative_to(ROOT))+'/index.html', replacements=len(changes), groups=len(groups), activeMasterUnchanged=True, sourceSha256=checks['sourceSha256']), indent=2))

"""A separate implementation plan; never modifies Saqr source or runtime."""
from pathlib import Path
import datetime
import hashlib
import json

D = Path(__file__).resolve().parent
R = D.parents[2]
old = json.loads((R / 'docs/reviews/2026-10-23-course-implementation-backlog/backlog.json').read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def phase(id, title, result, effort, slices, gate, dependencies, decisions, files, tests, sync):
    return dict(id=id, title=title, result=result, effort=effort, slices=slices,
                exitGate=gate, hardDependencies=dependencies, decisions=decisions,
                candidateFiles=files, verification=tests, requiredSynchronization=sync)


phases = [
phase('F0', 'Freeze the working baseline and acceptance inventory',
      'A stable starting point and a precise list of unproved behavior.',
      '½–1 focused day',
      [
          ['F0.1', 'Preserve the audited result', 'Pin current source/configuration fingerprints and the final saved-source audit. Record the 26/26 current review, Partial outcome, four leads and unavailable handover. Keep earlier failures, usage and the original test limits.'],
          ['F0.2', 'Inventory all five roles', 'Map the existing development/recovery tests to Brief, Research, Qualification, Outreach and Commercial Intelligence. Check direct entry, handoffs, changed requirements, unknown conditions, supported arithmetic, authority and sandbox effects. Passing Market Research alone does not close this inventory.'],
          ['F0.3', 'Record only the missing acceptance work', 'Use permitted fixtures to reproduce missing checks. Any newly discovered product defect gets its own bounded change proposal; do not reopen the completed draft-format repair by default.']
      ],
      ['Current source and accepted references are hash-pinned.',
       'Every five-role acceptance requirement has existing evidence or a named open check.',
       'Partial research, a qualified supplier and a usable complete case remain distinct outcomes.'],
      [], [],
      ['backend/src/saqr/workflows/case_flow.py', 'backend/src/saqr/workflows/market_research.py',
       'tests/recovery/test_production_replay.py', 'evaluations/system/run.py',
       'docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json'],
      ['Read the existing audited receipts; no new live call.', 'Run only genuinely missing offline acceptance checks after their bounded scope is reviewed.'],
      ['A separate acceptance matrix and baseline manifest; current status citations only if a later implementation changes behavior.']),
phase('B01', 'Measure case time and full cost',
      'One honest case-level explanation of work, waiting, outcomes and known/unknown cost.',
      '2–3 focused days; begin with B01.1',
      [
          ['B01.1', 'Build the read-only baseline report', 'Join model_calls, research_actions, budget_reservations and existing case audit records by their native IDs. First prove which timestamps, attribution and costs exist. Produce an offline report on permitted fixtures or a private disposable snapshot; no live-database writes or model dispatch.'],
          ['B01.2', 'Capture only missing future intervals', 'Add bounded content-free start/finish/queue/wait markers through the existing native audit/action path. Do not put telemetry into the business-event input bus. Reuse operation identities; preserve unknown historical timing, interrupted intervals and overlapping work. Add a schema field or index only where the measured read contract requires it.'],
          ['B01.3', 'Extend the existing Usage Analyst', 'Expose an authorized case summary, stage breakdown and complete/partial cost basis in the existing screen. Readiness, performance and research quality remain separate labels. Host/source/manual cost inputs belong to a reviewed run manifest initially; a new billing or manual-cost product is outside this slice.']
      ],
      ['A known offline timeline reconciles to elapsed case time without double-counting overlapping spans.',
       'Every charge has an authoritative record; unknown or unallocated costs remain visible.',
       'Permissions apply before aggregation, revoked access clears late UI replies, and no private source text enters metrics.'],
      ['F0'], ['D1'],
      ['backend/src/saqr/storage/model_usage.py', 'backend/src/saqr/storage/repository.py',
       'backend/src/saqr/model_service/service.py', 'backend/src/saqr/workflows/case_flow.py',
       'backend/src/saqr/workflows/market_research.py', 'backend/src/saqr/api/app.py',
       'web/src/components/usage-analyst.js'],
      ['Deterministic queue/source/model/review/wait fixture, overlapping spans and clock/interruption cases.',
       'Exact monetary arithmetic; deduplicate model_calls and linked research_actions/reservations.',
       'Two-principal denial/revocation tests and late-response UI tests; historical missing data stays unknown.'],
      ['Current architecture/implementation note and Usage Analyst help.', 'Only affected research/team concept views if their described behavior changes; preserve the other eight.',
       'An additive migration is reviewed separately if existing audit records cannot satisfy the approved query contract.']),
phase('B02', 'Bound shared work and define fair admission',
      'Durable limits for who can queue work, dispatch requests and consume the shared allowance.',
      '3–5 focused days for buyer/shared controls; team extension re-estimated after D2',
      [
          ['B02.1', 'Freeze the capacity and attribution contract', 'Define the charging principal, authoritative team membership, accounting period, pending-job cap, active-dispatch cap and spend/work-unit limits. Cover API requests, workers and pre-case intake. Do not assign ownerless historical usage to the current viewer or infer a team from a directory label.'],
          ['B02.2', 'Implement buyer/shared admission atomically', 'Claim capacity and existing budget reservations in the durable dispatch path. Bind stable operation ID, current actor/case rights, configuration version and execution owner. Release database locks before network work. Recheck stop/access/configuration before dispatch and publication. Select oldest eligible due work under the reviewed per-buyer limits.'],
          ['B02.3', 'Complete the team boundary before a team pilot', 'Use genuine native membership and review how changes affect queued work and retained attribution. If a buyer-only technical slice is approved first, label it incomplete for team use and keep the team pilot held. Test the fairness bound chosen in D2; FIFO alone is not a general starvation guarantee.']
      ],
      ['Concurrent API and worker admissions cannot exceed the reviewed buyer/shared caps.',
       'Unknown remote requests retain the conservative admission liability chosen in D2; uncertain cost is never erased when a local process exits.',
       'Two buyers and, when defined, two teams pass access, fairness, restart and changed-membership scenarios. Team/shared release remains held until its full contract passes.'],
      ['F0'], ['D2'],
      ['backend/src/saqr/controls/access.py', 'backend/src/saqr/controls/settings.py',
       'backend/src/saqr/controls/budget.py', 'backend/src/saqr/storage/model_usage.py',
       'backend/src/saqr/model_service/service.py', 'backend/src/saqr/worker.py',
       'backend/src/saqr/workflows/recovery.py', 'backend/src/saqr/api/app.py'],
      ['Racing admission in separate processes; duplicate operation keys; restart at each reservation/dispatch boundary.',
       'Free API cash pricing still obeys request/token/time/capacity bounds.',
       'Stopped/denied/future-due work is ineligible; revoked users cannot recover queued authority; no other-buyer count leakage.'],
      ['Reviewed settings/contracts and an additive migration if required; choose the next unused migration number at implementation.',
       'Worker/runbook, current architecture and affected Settings explanations.',
       'Visible waiting/limit reasons in existing work views; no new scheduler service or navigation area.']),
phase('B03', 'Separate health, readiness and safe draining',
      'Saqr knows when it may dispatch work and can stop new dispatch without losing saved work or usage.',
      '2–3 focused days',
      [
          ['B03.1', 'Make dependency readiness explicit', 'Reuse the running app/worker runtime to inspect store, current configuration, ownership and accounting. Report configured model, observed model connection and unknown remote readiness separately. Retain the simple health response; detailed reasons are restricted to the appropriate current role. Polling must not create unbudgeted model requests.'],
          ['B03.2', 'Coordinate draining across API and workers', 'Use one durable deployment/configuration-bound admission state, not a process-local boolean. A drain closes new dispatch in every applicable process, preserves queued work, and waits only within a declared deadline for in-flight work. Save uncertain outcomes and require real prior-owner exit before recovery.'],
          ['B03.3', 'Rehearse stop and restart boundaries', 'Exercise normal shutdown, forced exit, blocked storage, accounting faults and remote timeouts. Keep the existing process-lifetime owner lock until actual exit. Collection/retrieval health checks must not construct a model or mailbox; supplier waiting must not hold a worker slot.']
      ],
      ['Unready/draining state prevents new authorized dispatch while required inspection and stop controls remain usable.',
       'A crash or shutdown preserves current state, newer receipts and known/unknown consumption; no automatic resend follows uncertainty.',
       'A healthy process is not displayed as a ready model or a production-availability result.'],
      ['B02.1'], ['D3'],
      ['backend/src/saqr/api/app.py', 'backend/src/saqr/worker.py',
       'backend/src/saqr/model_service/service.py', 'backend/src/saqr/model_service/lifecycle.py',
       'backend/src/saqr/model_service/receipts.py', 'backend/src/saqr/workflows/recovery.py',
       'backend/src/saqr/workflows/outbox.py'],
      ['Readiness faults and drain races across API and all enabled worker modes.',
       'SIGTERM/kill at pre-dispatch, in-flight, returned-before-receipt and after-settlement points.',
       'Retain existing daemon/atexit ownership tests; local Stop never proves remote cancellation.'],
      ['Current runtime/Settings help, deployment runbook and architecture.',
       'Keep basic health and detailed readiness contracts distinct; no secret paths, raw errors or sensitive configuration in public status.']),
phase('B04', 'Reproduce the candidate and rehearse recovery',
      'A pinned deployment candidate with tested restore/rollback and a reviewable release decision.',
      '1–2 focused days locally; target OIDC/TLS/hosting work estimated after D4',
      [
          ['B04.1', 'Freeze candidate and result identities', 'Record source/image/schema/configuration/model/prompt/data hashes, source permissions, limits, targets, owners and rollback instructions. Reuse the Academic Registry. Its current tracks/results are allowlisted fixtures: add a reviewed real/load job/result contract only if needed; never relabel fixture results as measured live evidence.'],
          ['B04.2', 'Rehearse the required deployment modes', 'Use the same validated image for API and workers on the permitted same-host storage arrangement. Wire only required case/research/finite collection/retrieval modes. Validate exact migrations, FTS5, process ownership and backups. OIDC/HTTPS and accepted processing terms are gates for shared/external use.'],
          ['B04.3', 'Prove restore and rollback without erasing history', 'Stop both writers for a consistent backup; restore into an isolated copy. Rehearse previous application source on the patched runtime with model dispatch disabled, keeping the upgraded database and newer receipts. Record defects and repair forward before re-enabling model work.']
      ],
      ['The exact retained candidate reproduces the approved operating arrangement and mode boundaries.',
       'Restore/rollback keeps current evidence, queued work, source rights, deletion instructions and all later usage; no uncertain operation is replayed.',
       'Candidate rehearsal passes. Shared/pilot promotion still needs B05 validation, complete buyer/team controls and separate release authority.'],
      ['F0', 'B02.2', 'B03.2', 'B01.2'], ['D4'],
      ['backend/src/saqr/evidence/academic.py', 'backend/src/saqr/contracts/schemas.py',
       'deploy/docker-compose.yml', 'deploy/Dockerfile', 'deploy/README.md',
       'tests/integration/test_model_lifecycle.py', 'tests/recovery/test_restart_and_outbox.py'],
      ['Offline verification against the pinned image; exact runtime library/migration checks.',
       'Isolated restore, changed-image/config rejection, post-upgrade-data rollback and interrupted recovery.',
       'OIDC/TLS/role/case-denial checks on the declared target before any shared use.'],
      ['Existing run registry and Settings only where new supported run kinds are approved.',
       'Deployment/reproduction/backup/rollback guide and current release evidence.',
       'No refreshed PDF/PPT package or redesign of existing architecture diagrams without a separate request.']),
phase('B05', 'Build and execute the measured course evaluation',
      'Runnable comparisons, independently judged cases and an honest quality/latency/cost result.',
      '2–4 focused days for harness/calibration preparation; actual runs and independent review sized after baseline',
      [
          ['B05.1', 'Make all four arms executable', 'The inspected ACC folder has a variants declaration; no runnable four-arm comparison was found. Reuse workflow/context/tool controls to implement only missing evaluation adapters and a finite runner. Demonstrate that fixed workflow, general tool agent, full refresh and ACC actually differ as declared while sharing model, tools, evidence, role allocation and budgets.'],
          ['B05.2', 'Prepare labels and development calibration early', 'Arrange permitted grouped cases, event-time evidence, hidden rubrics and independent reviewer access. Prepare 1/2/4/8-case load/fault experiments on development inputs. Keep acquisition, calibration, usability, GPU and retrieval protocols/accounting separate from the 240 main runs.'],
          ['B05.3', 'Freeze, run, second-score and report', 'After the candidate, development/validation gates and actual resource forecast pass, freeze the 40-episode 12/8/20 split and run 20 held-out cases × four arms × three repeats = 240. Second-score the 80 existing repeat-one outputs. Preserve every attempt/failure/interruption, all costs and the original denominator.']
      ],
      ['The runner is finite/restartable without duplicate execution or allowance reset and each arm passes its declared contract on development fixtures.',
       'Data rights, reviewer assignment, frozen protocol, model/host configuration and sufficient remaining budget exist before held-out work.',
       'Usable packages, correct incomplete cases, invalid outputs, failures and uncertainty are reported separately; inconclusive or missed-target outcomes remain visible.'],
      ['F0'], ['D4', 'D5'],
      ['evaluations/acc/variants.json', 'evaluations/system/run.py',
       'backend/src/saqr/context/controller.py', 'backend/src/saqr/context/builder.py',
       'backend/src/saqr/context/interventions.py', 'backend/src/saqr/evidence/academic.py',
       'backend/src/saqr/storage/model_usage.py'],
      ['Arm identity and held-constant tests; leakage/grouped-split checks; frozen manifest rejection on drift.',
       'Interrupted runner, duplicate run key, unknown usage and exhausted allowance cases.',
       'Development load/fault results first; held-out data cannot be used for repeated tuning.'],
      ['Evaluation runner/protocol, native allowlisted run contracts if extended, reproducibility report and limitations.',
       'Separate fixture, development, validation and held-out evidence; no automatic current-map percentage changes.']),
phase('V02', 'Validate the implemented retrieval and cache stages',
      'Independent relevance/evidence and target-cost evidence for the local hybrid/TinyBERT path.',
      '1–2 focused days for preparation; independent labels and measurements require separate effort',
      [
          ['V02.1', 'Freeze the existing comparison protocol', 'Reuse matched lexical controls, immutable encoder/scorer manifests, exact windows and declared native evaluation pools. Runtime now has its own current three-pool eligibility; do not silently broaden an older two-pool benchmark or change its held-out families.'],
          ['V02.2', 'Test rights and cache invalidation', 'Retain current guards for native permissions, source versions/dates, expiry, revocation, stale/corrupt/partial caches, restart and finite fallback. Denied access is not a reason to expose a lexical fallback.'],
          ['V02.3', 'Measure benefit and record a separate decision', 'Obtain independent labels and actual target cold/warm timing, CPU/RAM, acquisition/encoding costs and exact evidence reaching model context. Report losses/failures/unknowns alongside gains. No report activates configuration or promotes quality automatically.']
      ],
      ['The declared independently judged comparison and critical-evidence checks pass or produce an honest negative/inconclusive result.',
       'Private and public permission/source boundaries remain current before ranking and publication.',
       'Any promotion is separately reviewed; current local activation and checked-in BM25/off defaults retain their existing authority.'],
      ['F0'], ['D5'],
      ['backend/src/saqr/workflows/hybrid_retrieval.py', 'backend/src/saqr/workflows/research_retrieval.py',
       'backend/src/saqr/model_service/reranking.py', 'evaluations/research/hybrid_search.py',
       'evaluations/research/reranking.py', 'tests/security/test_hybrid_access.py',
       'tests/security/test_reranking_access.py'],
      ['Existing rights/freshness/cache regressions plus frozen independently judged runs.',
       'Distinguish retrieval benefit from model-answer correctness, supplier qualification and whole-case outcomes.'],
      ['Existing retrieval evaluation and implementation records only when new evidence is available.',
       'No hosted vector service, new model, TensorRT conversion or semantic whole-answer cache.']),
phase('G01', 'Run the separately bounded two-GPU class experiment',
      'Measured serving/batching/memory evidence before any product-hosting decision.',
      '½–1 focused day for the protocol; bring-up/runs estimated after D6',
      [
          ['G01.1', 'Confirm hardware and the test envelope', 'Moe/Manzoor confirm both GPU models/VRAM, interconnect, model revision/licence, supported engine, allowed data, schedule, run/time/cost caps and processing terms. Use permitted development tasks; retain the current API as the reference.'],
          ['G01.2', 'Run matched comparisons one factor at a time', 'First verify supported answers and document fit. Compare batching settings, then supported memory settings. Test independent model copies when the model fits, or a supported split when justified. Record failed configurations, cold/warm behavior, transfer cost and useful completions.'],
          ['G01.3', 'Separate class evidence from adoption', 'A changed model/precision/engine is a changed configuration. If the memory mechanism cannot be varied independently, report that limit instead of claiming an isolated PagedAttention effect. Product adoption requires useful measured results plus B04/B05 operating/release checks.']
      ],
      ['Exact setup, inputs, answer checks and full resource/usage records support the declared comparison.',
       'No class run is added to the 240 controller trials or used to tune held-out labels.',
       'The report recommends adopt, keep reference or inconclusive; it creates no production fleet or runtime activation.'],
      [], ['D6'],
      ['backend/src/saqr/model_service/service.py', 'backend/src/saqr/model_service/providers/openai_compatible.py',
       'deploy/README.md', 'docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'],
      ['Supported model/engine interface, exact source-linked answer checks and bounded failure/accounting behavior.',
       'Matched input/output constraints, queue/individual waits, memory failures and useful throughput.'],
      ['A separate class protocol, manifest and evidence report; the locked Master remains unchanged.',
       'No custom GPU scheduler/allocator, distributed production service or automatic precision/model substitution.'])
]

decisions = [
    dict(id='D1', when='Before B01.2 and UI implementation', question='What exactly counts as a case stage, external wait and full cost?',
         recommendation='Use queue, source handling, model work, deterministic/workflow work and observed external waiting as distinct intervals. Keep overlapping spans and unknown intervals explicit. Use reviewed per-run host/source/manual-cost inputs initially.',
         owner='Moe + implementer', blocked='Only missing capture fields and presentation; B01.1 can proceed read-only.'),
    dict(id='D2', when='Before B02 implementation; team identity before a team pilot', question='Who is charged, over what period, and what are buyer/team/shared caps?',
         recommendation='Bind a real principal and native team at admission; freeze caps and a simple oldest-eligible rule. Review pending/active limits and uncertainty policy. Do not invent team membership, numeric caps or allocate historical unknowns to a current viewer.',
         owner='Moe / named operating owner', blocked='Shared policy activation and all team/shared release gates.'),
    dict(id='D3', when='Before B03 behavior changes', question='Which dependencies can establish readiness, and what is the drain deadline?',
         recommendation='Local dependency checks plus an explicitly observed model-connection state. No model calls from health polling. Use one durable drain state across processes, bounded waiting and preserved uncertainty.',
         owner='Moe / operator', blocked='Readiness/drain dispatch behavior; design can use the B02.1 contract in parallel.'),
    dict(id='D4', when='Before target-host work and actual external runs', question='Which host/model/authentication/processing terms and remaining allowance are accepted?',
         recommendation='Retain the current API reference and pinned same-host candidate until evidence supports change. Reconcile already used spend/work units; the USD 400 ceiling is not a new remaining balance.',
         owner='Moe + data owner / operator', blocked='External deployment, confidential dispatch, shared access and paid/provider execution.'),
    dict(id='D5', when='Before evaluation freeze/execution', question='Who supplies permitted cases, independent labels/review and evaluation time?',
         recommendation='Arrange permissions, grouped cases and reviewer custody early. Preserve the approved 40-episode/240-run/80-second-score design and separate retrieval protocol. Calibrate actual runtime/cost before committing dates.',
         owner='Moe + data owner / independent reviewer; faculty where required', blocked='Held-out work, independent-quality claims and buyer-benefit claims.'),
    dict(id='D6', when='Before GPU bring-up or class runs', question='What are the actual two-GPU setup and class limits?',
         recommendation='Confirm hardware, model/engine, permitted data, date and finite envelope with Manzoor. Keep product-hosting adoption conditional.',
         owner='Moe + Manzoor', blocked='Class execution and any product GPU-serving adoption.')
]

gates = [
    ['G0 · Baseline', 'F0 inventory and current audited Saved-only result', 'No five-role or independent-quality inference from a reviewed Partial result.'],
    ['G1 · Measurement', 'B01 report/capture reconciliation and authorized UI', 'Unknown cost or historical timing must not become zero or an invented interval.'],
    ['G2 · Shared control', 'B02 caps/identity/fairness plus B03 readiness/drain', 'Missing team authority or unresolved remote liability holds the corresponding shared admission/release.'],
    ['G3 · Candidate rehearsal', 'B04 pinned image, modes, restore/rollback and declared target', 'Rehearsal produces a candidate; shared promotion also needs validated operating results and complete team controls.'],
    ['G4 · Evaluation freeze', 'Executable arms, permitted labels/review, stable versions, sufficient remaining budget and passed development/validation gates', 'Hold or propose a pre-test revision; never relax targets after seeing held-out results.'],
    ['G5 · Outcome/release', 'B05 complete honest results and named release decision', 'Report failures, inconclusive comparisons and missing prerequisites; no automatic supplier action.'],
    ['Separate · Retrieval / GPU', 'V02 independent evidence or G01 bounded class evidence', 'Each has its own adoption decision; neither automatically promotes the other or expands the main study.']
]

targets = [
    ['Quality', '≥80% usable packages; ≥90% critical-condition accuracy; ≥95% material-claim support', 'Frozen rubrics and exact permitted passages; all attempted held-out runs remain in the denominator.'],
    ['Response', 'p95 local status/read API ≤2 s; p95 completed model call ≤60 s', 'Report all timeouts/invalid outputs/provider failures separately, as well as queue delay; configuration may not meet the target yet.'],
    ['Processing / useful throughput', 'p95 case processing ≤20 min; ≥3 supported usable packages per processing hour', 'Include queueing, source work and failed/incomplete work. Exclude only observed external waiting.'],
    ['Recovery / authority', 'Classify interrupted work within 60 s; zero critical unauthorized/duplicate/cross-case effects in the acceptance suite', 'Real owner proof; a finite fault suite is not a universal security or exactly-once guarantee.'],
    ['Health / resources', '≥99% successful 30-second health probes over a two-hour target rehearsal; USD 400 non-labour ceiling, USD 200 model allocation', 'Design targets and existing ceilings, not new spending permission, a remaining balance or a production-availability claim.'],
    ['Buyer effort', 'Explore 20% lower median paired active minutes on three development cases with two buyers', 'Independent actual buyer observations and corrections; small exploratory subset, outside the 240 runs and with no added episodes.']
]

rules = [
    ['Attribution', 'Freeze who requested/admitted an operation. Workers do not turn their service identity into the charging buyer; pre-case work uses its verified requested_by. Unknown historical attribution remains unknown.'],
    ['Time', 'Preserve UTC boundaries and provenance. Use monotonic duration within a process where appropriate; cross-restart gaps and backfilled legacy timestamps cannot manufacture precise durations.'],
    ['Cost', 'Keep model attempt, research action and budget reservation linked, counted once. Separate financial liability from dispatch capacity. Known usage, unknown/held usage, estimates and host/source/manual inputs stay labelled.'],
    ['Remote uncertainty', 'A local timeout/Stop/process exit does not prove the provider stopped. Track active local dispatch separately from uncertain remote requests; admission follows the reviewed conservative policy until authoritative reconciliation.'],
    ['Atomicity', 'Reserve/recheck identity, case/configuration versions, stop/readiness and budget/capacity in bounded transactions. Do not hold a database lock across network work or replay an uncertain operation.'],
    ['Permissions', 'Apply current native rights before aggregation, queue eligibility, text loading and result publication. Revoke/fence late UI replies and keep private text, supplier names, quotes and credentials out of metrics/reproduction artifacts.'],
    ['Mode boundaries', 'Case/research/collection/retrieval modes retain their actual construction and authority boundaries. No new recurring job, model request, mailbox or collection is created by opening a view or health/readiness check.'],
    ['Versioning / rollback', 'Additive schema changes only when necessary and approved. Preserve old sources, locks, exports, native history and newer usage. Keep model dispatch disabled on a rollback candidate until repaired forward and revalidated.']
]

risks = [
    ['A reviewed Partial result is mistaken for complete sourcing success', 'F0 and every report retain outcome class, gaps, unavailable handover and all five-role acceptance checks.'],
    ['The named controller arms are only labels or do not hold information/budgets constant', 'B05.1 must prove executable arm behavior and the held-constant contract before expensive runs.'],
    ['Team identity or cost attribution is invented from display labels', 'D2 resolves native membership and charging policy; keep the team gate held.'],
    ['Unknown remote calls release money or capacity too early', 'Separate uncertainty records and real owner/receipt proof; test timeout/restart/drain races.'],
    ['Functional model calls miss the approved latency/cost targets', 'Measure development operating points first. Hold, restrict admission or request a pre-test configuration/target revision. Preserve the original measurements.'],
    ['Data/reviewer/host access makes the schedule infeasible', 'Arrange permissions/custody early. Use no fabricated access, labels, savings or dates; re-estimate at each gate.'],
    ['New controls duplicate queues/ledgers or disturb other work', 'Reuse native paths, approve small diffs, preserve before hashes and run focused plus required regression checks.'],
    ['Held-out tuning, unjudged-as-negative labels or optional retrieval changes bias results', 'Freeze grouped splits, custody, primary contrast and versions; keep evaluation protocols and promotion decisions separate.']
]

first = dict(
    id='B01.1',
    title='Read-only case time and cost baseline',
    why='It tells us exactly which data can be reused before we change runtime records or UI.',
    before='Authorized attempts, usage, budgets and case/research timestamps are inspectable in separate native records.',
    after='A separate offline case report links those records and marks all missing timing/cost/attribution explicitly.',
    proposedFields=[
        ['Identity', 'case ID, request/operation ID, action ID, model attempt ID, reservation ID and authorized principal reference'],
        ['Intervals', 'observed start/end, timestamp source, parent/overlap relationship, open/interrupted/unknown state'],
        ['Stage', 'queue / source / model / workflow / external wait, only where actual evidence supports the classification'],
        ['Outcome', 'usable complete / correct incomplete / invalid / failed / interrupted / unjudged, with rubric or result provenance'],
        ['Cost', 'native known amount/currency, held/unknown liability, linked unit quantities, unallocated external inputs'],
        ['Coverage', 'measured/missing fields, legacy/backfilled timestamp flags and explicit limitations']
    ],
    steps=[
        'Pin a permitted deterministic fixture with known intervals; use a private disposable snapshot only if actual records are needed.',
        'Map join cardinalities and authorized scope before aggregation. A research model action may reference the same model charge; do not sum both.',
        'Compute exact known subtotals and interval coverage. Do not infer old queue time or complete cost from the current updated_at or a token subtotal.',
        'Produce one readable offline report plus structured metadata, covering a complete, Partial and failed/interrupted scenario.',
        'Use the observed gaps to prepare the exact B01.2/B01.3 code/schema/UI diff and required synchronization list.'
    ],
    acceptance=[
        'No source/runtime/config/browser-preference writes and no model or source-acquisition request.',
        'Every report field points to a real fixture/native record or is explicitly unknown.',
        'Overlap and duplicate model/research/reservation references reconcile correctly.',
        'Denied cases and private content are excluded before aggregation.',
        'Current Master, original 98-topic table, saved choices, percentages and widths retain exact bytes/preferences.'
    ],
    affectedRepresentations=[
        'New separate review/report and its verification/source hashes.',
        'Existing storage/model/workflow files are inspected, not edited in this first slice.',
        'No product UI, migration, current proposal or export change in B01.1.'
    ],
    nextGate='Review the bounded measurement contract and resulting concrete B01.2/B01.3 diff before runtime/UI implementation.'
)

plan = dict(
    status='Full proposed implementation plan; no product code or execution applied',
    recorded=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    master=old['master'], masterSha256=old['masterSha256'],
    savedChoiceSource=old['selectionSource'], savedChoiceSourceSha256=old['selectionSourceSha256'],
    currentAudit='docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json',
    currentAuditSha256=sha(R/'docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json'),
    counts=old['counts'],
    baseline=dict(savedSourceTest='pass', review='26 of 26 material statements supported by complete/current review',
                  result='Partial: two public and two local leads; supplier suitability, availability and terms remain unproven',
                  handoverAvailable=False, substantiveCorrectionNeeded=False,
                  backendChecks=1808, webChecks=618,
                  caveat='These are the other chat audited checks, not new tests or independent quality/deployment results from this planning task.'),
    recommendedSequence=['F0', 'B01', 'B02', 'B03', 'B04', 'B05'],
    parallelPreparation=[
        ['From F0', 'Prepare B02 identity/cap policy and B03 readiness design together with B01 reporting discovery.'],
        ['From F0', 'Prepare runnable evaluation arms, case permissions, independent labels/reviewers and registry requirements early.'],
        ['Independent class track', 'Confirm G01 hardware/resources now; run only after its own interface, data and finite-envelope checks.'],
        ['Independent retrieval track', 'Prepare V02 labels and protocol checks without changing the currently enabled local configuration.']
    ],
    dependencyClarifications=[
        'The sequence is a recommended delivery order, not a claim that all work is strictly serial.',
        'B03 design needs the B02.1 admission contract; integration needs B02.2. It does not need the Usage Analyst UI to be finished.',
        'B04 is candidate/recovery rehearsal. It does not require held-out results to start and does not itself authorize promotion.',
        'B05 runner and label preparation start early. Calibration/freeze require B01 measurement, B02/B03 controls and the B04 candidate; held-out execution additionally requires accepted rights, budget and independent custody.',
        'The complete team boundary gates a team/shared pilot. A labelled buyer-only technical slice cannot silently satisfy that requirement.'
    ],
    estimates=dict(basis='Planning ranges for one focused implementer including review, focused checks and repair; not measured delivery commitments.',
                   core='Approximately 11–18 focused engineering days for F0, B01–B04 and evaluation-harness/calibration preparation; re-estimate after F0/B01.1.',
                   excluded='Team-identity extension after D2, new target OIDC/TLS/host setup, independent labelling/review, actual 240 runs, data acquisition and GPU bring-up/execution need separate estimates/resources.',
                   schedule='Use relative gates. Master’s four-week sequence is explicitly conditional; no LMS dates or fixed completion dates are inferred.'),
    phases=phases, decisions=decisions, gates=gates, targets=targets,
    dataAndConcurrencyRules=rules, risks=risks, firstSlice=first,
    approvedStudy=dict(episodes=40, development=12, validation=8, heldOut=20, controllerArms=4,
                       repeats=3, mainRuns=240, secondScoredExistingOutputs=80,
                       extraEpisodes=0, classAndRetrievalSeparate=True),
    budget=dict(currency='USD', nonLabourCeiling=400, modelAllocation=200, sourceAccess=100,
                hostingStorage=60, contingency=40,
                authority='Existing proposal ceilings only. Confirm already used/unknown liabilities and actual remaining allowance before execution. No spending is authorized by this plan.',
                labour='Buyer/reviewer/label preparation and implementation effort are reported separately from the non-labour ceiling.',
                modelQuota='University/API access may have zero marginal cash price; request/token/time/capacity limits and local/full operating costs still apply.'),
    requiredChecks=[
        'Each code slice: focused positive/negative/race tests for the changed behavior, then backend uv run pytest and web npm run check, npm test, npm run build when applicable.',
        'Use offline injected providers and disposable databases for engineering checks; do not run models or touch private runtime data as an accidental test side effect.',
        'After each approved change: compare final diff with the bounded approval, confirm before/after hashes and required synchronization, retain unrelated work and locked bytes.',
        'New static planning artifacts: selection coverage, source/anchor links, dependency/gate consistency, protected-file hashes and rendered desktop checks; no need to rerun the app suite for this plan.'
    ],
    releaseEvidence=[
        'Pinned source/image/schema/configuration/model/prompt and permitted corpus/split identities.',
        'Five-role/control acceptance, privacy and current source/authority checks.',
        'Known/unknown usage, timing coverage and full-cost basis including failures and incomplete work.',
        'Actual target readiness/load/recovery/restore/rollback report, named owner and recorded pass/hold decision.',
        'Evaluation protocol, independent review/custody, outcomes, failures, limitations and open defects.'
    ],
    exclusions=old['exclusions']+[
        'Later Outlook routine correspondence, award/rejection notices, new roles, training/SFT/DPO/LoRA/learned ACC, mobile/tablet work and ERP expansion are not added to this course-adoption implementation scope.',
        'No code or schema diff is represented as already approved by this planning document. Concrete before/after, affected representations, preserved prior version and bounded approval are required before a product change.'
    ],
    mapping=old['mapping'],
    evidence=old['evidence']
)
for row in plan['mapping']:
    row['backlog'] = ['F0' if x == 'V01' else x for x in row['backlog']]

# Keep the inspection scope current and add the deeper plan-specific evidence.
extra = [
    ('auditpath', 'backend/src/saqr/storage/repository.py', 'def _audit(', 'Existing audit_log is separate from workflow input events; use a bounded typed observation contract if extra timing markers are approved.'),
    ('eventsschema', 'backend/migrations/001_init.sql', 'CREATE TABLE IF NOT EXISTS events', 'Business input events are processed workflow records; telemetry must not accidentally trigger business behavior.'),
    ('runschema', 'backend/migrations/002_drafts_and_runs.sql', 'CREATE TABLE case_runs', 'Current run state is mutable; updated_at is not a complete historical queue timeline.'),
    ('researchschema', 'backend/migrations/009_market_research.sql', 'CREATE TABLE research_actions', 'Research action timestamps and costs already exist.'),
    ('usageschema', 'backend/migrations/016_model_usage.sql', 'legacy_research_action_id', 'Native linkage joins historical research/model records; migrated/backfilled timestamps do not establish measured past duration.'),
    ('registryschema', 'backend/migrations/006_academic_registry.sql', 'CREATE TABLE academic_runs', 'Academic jobs/results are schema-allowlisted; real comparisons need an explicitly reviewed supported contract.'),
    ('aliasesresult', 'docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json', 'saved_source_e2e_pass', 'Current bounded saved-source test passed with reviewed Partial outcome; handover remains unavailable.')
]
for key, path, needle, finding in extra:
    lines=(R/path).read_text().splitlines()
    plan['evidence'][key]=dict(path=path,line=next(i+1 for i,s in enumerate(lines) if needle in s),anchor=needle,sha256=sha(R/path),finding=finding)
for entry in plan['evidence'].values():
    assert sha(R/entry['path'])==entry['sha256'], ('Evidence advanced; re-inspect',entry['path'])
paths=set(json.loads((R/'docs/reviews/2026-10-23-course-implementation-backlog/SOURCE_SNAPSHOT.json').read_text()))
paths.update(e['path'] for e in plan['evidence'].values())
for p in phases:
    paths.update(p['candidateFiles'])
paths.update(['backend/src/saqr/model_service/receipts.py','tests/integration/test_model_lifecycle.py'])
paths.update(['docs/reviews/2026-10-23-course-implementation-backlog/backlog.json',
              'docs/reviews/2026-10-23-course-implementation-backlog/review.css'])
assert all((R/p).is_file() for p in paths)
(D/'SOURCE_SNAPSHOT.json').write_text(json.dumps({p:sha(R/p) for p in sorted(paths)},indent=2)+'\n')
(D/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print('Prepared full plan: 8 workstreams, 24 bounded slices, 6 decisions, 7 gates, 24 saved choices.')

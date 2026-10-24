"""Prepare a reviewable cleanup without changing active Saqr files."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PROPOSED = OUT / 'proposed-files'
BEFORE = OUT / 'before'
def digest(data): return hashlib.sha256(data).hexdigest()
def read(path): return (ROOT/path).read_text()
def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
def candidate(path, text):
    target=PROPOSED/path; target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(text.strip()+'\n')

MASTER='docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'
RESULT='docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json'
PLAN='docs/reviews/2026-10-23-course-plan-self-audit/audited-plan.json'
ARCHIVE='docs/archive/2026-10-23-before-whole-system-cleanup'
CURRENT='docs/implementation-status.md'
DOCS=['README.md','backend/README.md','docs/architecture.md','docs/REPOSITORY_AUTHORITY.md','docs/runbook.md','docs/implementation-status.md','docs/assessments/ai_in_production/methods-and-results.md','docs/assessments/ai_in_production/README.md','docs/assessments/ai_in_production/demo-script.md','docs/assessments/applied_nlp/methods-and-results.md','docs/exports/README.md']

findings=[]
def finding(id,priority,title,problem,result,evidence,action,scope='cleanup'):
    findings.append(dict(id=id,priority=priority,title=title,problem=problem,result=result,evidence=evidence,action=action,scope=scope))
finding('A01','high','Current authority points at old versions',
 'The runbook names Master v1.10; implementation status names v1.6 and says updated 10 October; README still has a v2.5 unchanged claim. Market Research help and its test also name v2.5. Master v2.6 is active.',
 'A reader can follow the wrong requirements even though the approved source is available.',
 ['docs/runbook.md:3','docs/implementation-status.md:5','README.md:33','web/src/agents/market-research-explanation.js:36','web/tests/settings-experience.test.js:115','docs/governance/reference-v2.6/SOURCE_LOCK.json'],
 'Name v2.6 once in each current guide; preserve the prior guides byte-for-byte as dated history.')
finding('A02','high','The documentation mixes current instructions with a repair diary',
 'Seven primary guides total more than 600 KB. Several start with eight trial outcomes before the actual title. Old passages still call themselves current.',
 'Finding the current operating rule requires reconstructing the conversation.',
 ['README.md:1','backend/README.md:1','docs/architecture.md:1','docs/REPOSITORY_AUTHORITY.md:85'],
 'Replace repeated primary guides with concise purpose-specific accounts and synchronize academic/export entry guides. Preserve every original byte and existing evidence.')
finding('A03','high','Health is described as full readiness',
 'The launch script prints Saqr is ready after HTTP success from /api/health. The route reports process health and identity configuration, not queue, research-worker, model, storage, drain or capacity readiness.',
 'A healthy API can be presented as a usable complete service.',
 ['justfile:94','backend/src/saqr/api/app.py:408','deploy/docker-compose.yml:1'],
 'Change only the launch message and runbook wording now. Keep actual readiness, admission and drain implementation in approved workstreams B02/B03.', 'cleanup_and_planned_build')
finding('A04','high','Local launcher and deployment do not cover all worker modes',
 'just dev and Docker Compose start the API and ordinary case worker. worker.py also has research, collection and retrieval modes. Compose has no separate research service.',
 'The checked-in deployment cannot be cited as a rehearsed complete research deployment.',
 ['deploy/docker-compose.yml','justfile','backend/src/saqr/worker.py'],
 'Document the exact launcher coverage. Review target worker supervision and resource limits under B03/B04; do not start extra workers during this audit.', 'planned_build')
finding('A05','high','Published implementation status understates and overstates different capabilities',
 'The table says Runtime model not configured, embedding model missing and latest backend checks 70. Later exact evidence establishes local IFM, hybrid and TinyBERT execution, but not independent sourcing quality.',
 'The status sheet is no longer a usable account of what exists.',
 ['docs/implementation-status.md:118','docs/implementation-status.md:130','docs/implementation-status.md:144',RESULT],
 'Replace the table with per-capability built / measured / still missing evidence, and exact source links.')
finding('A06','high','My last proposal alignment left contradictory metadata',
 'methodsReference.courseBodyStatus says current Master targets are not applied, although fourteen approved wording edits applied them to the companion. The body is correct; metadata is stale.',
 'Code consuming the metadata can describe the wrong revision.',
 ['web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json','web/src/ai-project/sourcing-production-data.js','docs/governance/implementation/production-v2.6-alignment-2026-10-23/APPROVAL.json'],
 'Correct only two metadata strings, regenerate the same data bundle and its exact source hash. Preserve all eleven sections, references, question and Master bytes.')
finding('A07','medium','One old PPT is labelled current on other tabs',
 'The same preserved PPT file is called PREVIOUS PPT on Master but DOWNLOAD PPT on other routes. The exports README still calls v1.4 the current Master export.',
 'The label can imply the older presentation contains v2.6 updates.',
 ['web/src/ai-project/project-workspace.js:966','web/src/ai-project/project-workspace.js:1002'],
 'Use PREVIOUS PPT consistently and correct the export guide. Keep every export byte and download behavior unchanged.')
finding('A08','medium','Three backend modules have no internal caller',
 'agents/market_research.py, evidence/service.py and observability/events.py are not imported from any runtime entry point or referenced by tests/evaluations. Active research, reuse and audit have other owners.',
 'The unused EvidenceService also describes freshness differently from the current native reuse path and could mislead future edits.',
 ['python-reachability.json','backend/src/saqr/agents/market_research.py','backend/src/saqr/evidence/service.py','backend/src/saqr/observability/events.py'],
 'Preserve exact copies, then remove these three internal modules after approval. No package initializer or used evaluation baseline is removed.')
finding('A09','medium','The active proposal reader carries a bypassed legacy renderer',
 'The current bundle always supplies full-revised-draft, so the old A4 fallback, artwork rebalancing helpers and pagination branch are bypassed. The historical design preview has its own copy.',
 'About 380 lines of obsolete rendering logic obscure the current route.',
 ['web/src/ai-project/project-workspace.js:486','web/src/ai-project/project-workspace.js:523','web/src/ai-project/project-workspace.js:657','frontend-functions.json'],
 'Remove only the inactive Production renderer path. Keep the current eleven-section HTML, all other document readers, old preview, artwork and PDF/PPT files.')
finding('A10','high','A protocol declaration is not a runnable experiment',
 'evaluations/acc/variants.json lists four arms. The Academic registry permits three fixture/protocol jobs and loads allowlisted artifacts; it does not execute the 240-run four-arm study.',
 'A project plan that calls the registry or JSON file a complete experimental runner would be false.',
 ['evaluations/acc/variants.json','backend/src/saqr/evidence/academic.py:15',PLAN],
 'Keep B05 explicit: implement four runnable arms, common inputs/caps, calibration freeze, held-out custody, repeat identity and recorded failures.', 'planned_build')
finding('A11','high','NLP fixture results are not the independent NLP study',
 'evaluations/nlp/run.py uses small authored examples and a transparent concept-overlap proxy. Real encoder/reranker engineering exists elsewhere, but independent grouped labels and sourcing quality remain missing.',
 'A passing fixture runner cannot establish extraction, retrieval or summary quality.',
 ['evaluations/nlp/run.py','backend/src/saqr/language/retrieval/baselines.py','docs/assessments/applied_nlp/proposal-draft.md',PLAN],
 'Retain the used fixture baseline. Deliver N01/N02 and V02 with permitted grouped documents, independent review, exact spans, baseline comparisons and error analysis.', 'planned_build')
finding('A12','high','The entire five-role product is not validated by one research test',
 'The latest Saved-only functional trial reviewed 26/26 material statements. It ended Partial with two public and two local leads and no available handover.',
 'It proves one bounded research path, not five suitable suppliers, qualifications, supplier replies, usable complete cases or buyer benefit.',
 [RESULT,'tests/recovery/test_production_replay.py','backend/src/saqr/workflows/case_flow.py'],
 'Keep the result precise and build F0 acceptance coverage for all five roles before adding another feature.', 'cleanup_and_planned_build')
finding('A13','high','Per-case accounting is not buyer/team-wide capacity control',
 'Principal has identity and roles but no team identifier. Native case budgets and action leases do not provide the proposed buyer/team/global admission policy.',
 'Concurrent cases could satisfy local limits without demonstrating the future shared-service cap.',
 ['backend/src/saqr/controls/access.py:73','backend/src/saqr/controls/budget.py',PLAN],
 'Decide the owner/team model and implement B02 on the existing native boundary. Do not invent a new service or imply it already exists.', 'planned_build')
finding('A14','high','Time and cost records exist but full-case measurements remain incomplete',
 'Native actions/model receipts/Usage Analyst record work and uncertain charges. Joined queue, local work, provider, supplier wait and full host/reviewer cost evidence is not the completed B01 deliverable.',
 'Provider latency or a free API quota cannot stand in for end-to-end time and total cost.',
 ['backend/src/saqr/storage/model_usage.py','backend/src/saqr/workflows/actions.py','web/src/components/usage-analyst.js',PLAN],
 'Join existing records rather than build a second ledger. Preserve unknown token/cost values and report measured versus missing stages.', 'planned_build')
finding('A15','medium','The default scope file is not the local trial result',
 'config/current-scope.json still declares Abu Dhabi, sandbox, external_actions false and runtime_model not configured. The API uses category/jurisdiction defaults; current Settings and recorded local trial have separately approved runtime configuration.',
 'Changing the academic scope to Dubai or treating the static runtime_model string as live status would both be wrong.',
 ['config/current-scope.json','backend/src/saqr/api/app.py:132','backend/src/saqr/api/app.py:1005',MASTER,RESULT],
 'Document three separate facts: academic/default scope, local Dubai research pilot and actual configured runtime. Preserve defaults and permissions.', 'cleanup')
finding('A16','medium','The current methods/results page stops at old evidence',
 'The page records the 6 October fixture replay and 19 October plan, while the live companion includes the later Saved-only result.',
 'Two current academic surfaces give different impressions of what has been observed.',
 ['docs/assessments/ai_in_production/methods-and-results.md',RESULT],
 'Add current dated result, retained old fixture evidence, exact provenance and missing studies. Do not relabel model-reviewed statements as independent human judgments.')
finding('A17','medium','Test preservation has become difficult to maintain',
 'Historical assertions and exact hashes are chained through successive before-copies. A new cleanup legitimately changes protected current files while older approval evidence must remain exact.',
 'Changing expected hashes blindly would erase approval history; leaving the tests untouched would reject legitimate successors.',
 ['web/tests/helpers/local-login-successor.js','web/tests/production-v2.6-alignment.test.js'],
 'At adoption, record exact before/after hashes and scope, bind historical assertions to their preserved version, then add current semantic checks. Do not rewrite an old lock or weaken assertions.', 'adoption_verification')
finding('A18','medium','Agent working rules contain expired one-run permissions',
 'AGENTS.md includes many finished deadlines, remaining action counts and superseded protocol descriptions beside durable rules. The latest result supersedes pending labels but does not authorize a new run.',
 'An agent could mistake a historical continuation allowance for current authority.',
 ['AGENTS.md:698','AGENTS.md:724','AGENTS.md:756'],
 'Prepare a short current precedence notice and archive link; preserve the detailed rules. Full rule consolidation requires a clause-by-clause obligation map, not deletion by date.', 'cleanup')
finding('A19','medium','Large workflow files are maintenance risks, not proof of dead code',
 'market_research.py is about 1,992 lines, case_flow.py 1,326 and API app.py 1,491. Their runtime import graph is connected.',
 'A broad rewrite during evidence repair would increase risk and destroy a stable comparison baseline.',
 ['python-reachability.json','backend/src/saqr/workflows/market_research.py','backend/src/saqr/workflows/case_flow.py'],
 'Keep working flows. Add acceptance contracts before any future extraction of responsibilities. No framework migration or architecture replacement is proposed.', 'retain')
finding('A20','high','Research targets, local evidence and release claims need separate labels',
 'Master targets are planned acceptance criteria. Engineering checks, a current model-reviewed Partial and independent held-out quality are different evidence levels.',
 'A single applied percentage or implemented label can conceal an unrun study or an unavailable deployment gate.',
 [MASTER,RESULT,PLAN,'docs/reviews/2026-10-22-combined-course-plan/combined-map.json'],
 'Use Built / Measured / Pending in current docs. Keep all saved choices, percentages and mapping intact; do not manufacture progress numbers.', 'cleanup_and_planned_build')
finding('A21','medium','RFQ narrative generation uses the wrong role identity',
 'CaseFlow labels a new RFQ prose prompt as the Sourcing Brief Agent, but records its ModelRequest.agent as outreach. The dedicated RFQ module and Master assign correspondence to Outreach & Negotiation.',
 'The model receives a role instruction that disagrees with the recorded owner. Native sending authority remains separate and is not bypassed.',
 ['backend/src/saqr/workflows/case_flow.py:70','backend/src/saqr/workflows/case_flow.py:163','backend/src/saqr/agents/outreach_negotiation.py:8','docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md:93','rfq-role-correction/correction.diff'],
 'Change the RFQ prompt identity to Outreach and give only new RFQ prose requests a new prompt version. The offline regression fails before and passes after; Brief/clarification versions and no-send behavior stay checked.', 'minimal_runtime_correction')
finding('A22','high','Research privacy does not cover every AI task',
 'Market Research keeps private case/directory context local. Generic draft and specialist-chat builders can include case-only evidence in a model request. An offline non-fixture provider probe received a constructed case-only marker for both RFQ drafting and Outreach chat on a recorded-labelled test case, without a recorded check of which data that provider is allowed to receive.',
 'The local Research guarantee must not be advertised for every AI path. Case access and a free API quota do not establish external processing permission. This probe used only constructed text and sent no real network request; it does not show an actual private-data disclosure.',
 ['backend/src/saqr/workflows/agent_conversation.py:77','backend/src/saqr/workflows/case_flow.py:83','backend/src/saqr/context/builder.py:10','docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md:334','provider-context-probe.log'],
 'Keep the Master restriction to permitted constructed/redacted inputs until Data Owner admission. Prioritize one shared check of the data each model provider may receive, and send only the fields needed for the task. Map it to F0/N01/B04; do not infer authority from case grants or silently build a new policy in this cleanup.', 'release_gate_requires_separate_design')

roles=[
 dict(role='Sourcing Brief',code=['backend/src/saqr/workflows/case_flow.py','backend/src/saqr/agents/sourcing_brief.py','backend/src/saqr/language/extraction/requirements.py'],built='Request interpretation, buyer confirmation, versioned requirements and source-aware drafts.',tests=['tests/integration/test_upgrade_workflow.py','tests/unit/test_commercial_controls.py'],missing='Independent field and condition accuracy on permitted varied requests; current-source summary acceptance under N01/N02.'),
 dict(role='Market Research',code=['backend/src/saqr/workflows/market_research.py','backend/src/saqr/workflows/unified_research.py','backend/src/saqr/workflows/unified_retrieval.py'],built='Permitted local sources, public-only model context, finite actions, retrieval, source-linked reports and complete review.',tests=['tests/integration/test_draft_records_flow.py','tests/security/test_recorded_retrieval_activation.py','tests/integration/test_unified_research_v2.py'],missing='Independent relevance/coverage, five suitable suppliers and qualification. Last real result is Partial, not handover-ready.'),
 dict(role='Qualification',code=['backend/src/saqr/agents/qualification.py','backend/src/saqr/workflows/case_flow.py','backend/src/saqr/language/matching/gates.py'],built='Mandatory pass/fail/unknown checks tied to current supported evidence before commercial comparison.',tests=['tests/unit/test_commercial_controls.py','tests/integration/test_decision_hardening.py'],missing='Independent accuracy and real supplier availability, terms and current confirmations; local leads remain unqualified.'),
 dict(role='Outreach & Negotiation',code=['backend/src/saqr/agents/outreach_negotiation.py','backend/src/saqr/workflows/outbox.py','backend/src/saqr/workflows/actions.py'],built='Draft RFQ/clarification, sandbox delivery, authority limits, follow-up bounds and uncertain-send reconciliation.',tests=['tests/recovery/test_restart_and_outbox.py','tests/integration/test_upgrade_workflow.py'],missing='Live Outlook adapter, explicit live authority and recipient/mandate rehearsal. Live correspondence is outside the initial semester endpoint.'),
 dict(role='Commercial Intelligence',code=['backend/src/saqr/agents/commercial_comparison.py','backend/src/saqr/agents/commercial_ranking.py','backend/src/saqr/agents/commercial_analysis.py'],built='Supported same-currency arithmetic, mandatory gates before preferences, lifecycle costs, unknowns and decision package.',tests=['tests/unit/test_commercial_ranking.py','tests/integration/test_decision_hardening.py','tests/recovery/test_production_replay.py'],missing='Independent usable-package and material-support results; buyer-effort comparison and target-host measurements.')
]
for item in roles:
    item['tests']=[p for p in item['tests'] if (ROOT/p).exists()]

candidate('README.md',f'''# Saqr

**A buyer-controlled sourcing workspace.** Saqr turns a purchasing request into a versioned brief, supplier evidence, checked offers and a decision package. The buyer controls commitments. Five specialist roles share one durable case and one Model Service.

## Start here

| Need | Current source |
|---|---|
| What is built, measured and still missing? | [Implementation status](docs/implementation-status.md) |
| How does the system work? | [Architecture](docs/architecture.md) |
| How do I operate and recover it? | [Runbook](docs/runbook.md) |
| Which proposal and copies are authoritative? | [Repository authority](docs/REPOSITORY_AUTHORITY.md) |
| What exactly remains from the courses? | [Audited plan](docs/reviews/2026-10-23-course-plan-self-audit/plan.html) — 98 topics, 10 workstreams, 30 slices |

## Current position · 23 October 2026

- **Built:** local case workflow, five roles, access controls, evidence/offer versions, deterministic commercial checks, controlled sandbox actions, recovery and replaceable model access. Local research also uses hybrid retrieval and TinyBERT under its separate trial approval.
- **Measured:** one bounded Saved-only research test passed complete current review of 26/26 material statements. It returned **Partial**, with two public proposals and two local leads. Handover was unavailable. [Exact result]({RESULT}). This is functional evidence, not independent supplier-quality evidence.
- **Still missing:** independent language/retrieval labels, complete five-role acceptance coverage, joined full-case time/cost reporting, buyer/team capacity controls, service readiness/drain, target-host recovery and the executable four-arm study. The course plan names the concrete work and exit checks.

The active [Master v2.6]({MASTER}) is the intended AI in Production submission, not submitted or faculty approved. The eleven-section course companion is supporting material. Applied NLP has its own dataset and evaluation. Earlier PDFs and PPT keep their previous approved content.

## Local development

```sh
just setup
just dev
```

Open `http://127.0.0.1:4310`. `just dev` starts the API and ordinary case worker; it does **not** supervise research, collection or retrieval worker modes. API health is not complete service readiness. Use the [runbook](docs/runbook.md) for modes, identity and recovery. Do not restart an existing approved local trial to apply documentation.

The checked-in default scope is event photography in Abu Dhabi, English and sandbox correspondence. The separately approved Dubai research pilot is not a change to the academic study scope. Runtime state/configuration is private and is not determined by an old static status string.

## Verify

```sh
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Fixture evaluation tools are described in the runbook. Tests do not establish independent sourcing quality or production readiness. No training, supplier messaging, purchasing or new paid trial follows from a passing check.

## Code owners

`web/src/` owns the buyer interface; `workflows/` owns actions and recovery; `storage/` owns durable records; `controls/` owns access, authority and budgets; `model_service/` owns external/local model interfaces; `agents/` and `language/` own commercial and language operations; `context/` owns context assessment and ACC choices. [Detailed boundaries](docs/architecture.md).

The previous README is preserved [byte-for-byte]({ARCHIVE}/README.md). Dated reviews and governance receipts remain historical evidence; their old “current” labels are not new operating instructions.
''')

candidate('docs/architecture.md',f'''# Saqr architecture

Current account · 23 October 2026. Proposal: [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md). Implementation evidence: [current status](implementation-status.md). This describes existing behavior and explicitly marks planned work.

## One case, five roles, buyer authority

1. **Understand the request.** The buyer confirms the purchasing need, requirements, limits and authority. Saqr saves their versions in one case.
2. **Find and check evidence.** Research searches permitted saved, private-directory and public sources. Private source text stays local. Public collection, when separately admitted, is finite and accounted for.
3. **Qualify and request missing terms.** Current evidence supports each condition or leaves it unknown. Controlled drafts and sandbox messages ask for missing supplier facts; live correspondence is not currently enabled.
4. **Compare supported offers.** Deterministic code checks mandatory conditions before price/preferences and produces a supported or explicitly incomplete decision package. Changed requirements, sources or rights invalidate dependent results.
5. **Return control to the buyer.** The buyer decides. The workflow records what happened, unresolved work and any safe recovery. It cannot award, sign, pay or purchase on the buyer's behalf.

Evidence gaps return to research or controlled questions. Buyer ambiguity returns to the buyer. A changed source or authority stops affected work. Recovery rechecks current state; it does not replay uncertain effects blindly.

## Execution ownership

| Owner | Responsibility | Main source |
|---|---|---|
| API | Authenticated reads and commands; native permission/version checks | `backend/src/saqr/api/app.py` |
| Case workflow | Five-role sequence, drafts, conditions, comparison, durable waits and recovery | `workflows/case_flow.py`, `actions.py`, `recovery.py`, `outbox.py` |
| Research workflow | Confirmed request, permitted sources, finite work, report, complete current review and controlled handover | `workflows/market_research.py`, `unified_research.py`, `research_*` |
| Worker | Separate case, research, collection and retrieval modes; collection/retrieval branch before case/model/mailbox construction | `backend/src/saqr/worker.py` |
| SQLite and source files | Cases, versions, evidence, actions, usage, access, directory and source/vector records | `storage/`, migrations, private `var/` |
| Model Service | K2/IFM adapter, exact typed outputs, local encoders/scorers and model accounting | `model_service/` |
| Commercial controls | Mandatory conditions, exact decimal arithmetic, comparable terms, authority and budgets | `agents/`, `controls/`, `language/` |
| ACC | Assess current context, select the smallest justified response, record the intervention | `context/` |

Qualification, commercial comparison and ACC choices are deterministic native code. Outreach dispatch uses authoritative requirement templates; generated prose is not silently sent. Research and language interpretation call Model Service where their contracts permit it.

The five roles are logical responsibilities, not five independently deployed model servers. Current workers do not prove simultaneous five-agent execution. The checked-in Compose file starts the API and case worker only; complete target-host research supervision remains planned.

## Source and privacy boundary

Native actor, case, record, source and current-viewer permissions are checked before bounded retrieval or scoring. Search similarity cannot establish service area, capability, availability or qualification. Unknown dates stay unknown; historical records remain inspectable and do not become fresh because they were indexed again.

The local trial uses saved-case, directory and public pools, local hybrid retrieval and TinyBERT under explicit recorded-data approval. Checked-in examples remain BM25/off. In Market Research, private records and their derived names, notes and histories stay local; only the typed request and permitted public passages enter the external model. This is a Research-specific boundary. Generic AI writing and specialist chat can construct broader case context. There is no established shared code check of which data each model provider may receive. Being allowed to open a case does not itself approve sending its contents to a provider. Follow Master §10: use only permitted constructed or appropriately redacted inputs until the data owner approves the data, use and receiving provider. No hosted vector service, new model download or training is implied.

Drafts use the declared strict records-v2 wire. Reviews use exact short aliases mapped back to native identifiers. Model Service validates complete canonical contracts; native evidence checks determine support and completion. The model does not grant access, authorize spending, invent missing facts or choose native readiness. These protocol details belong in the current implementation code and its [exact review](reviews/2026-10-23-draft-records/index.html), not repeated trial narratives in every guide.

## Actions, accounting and failure

Actions and model calls retain original identity, version, allowance, deadline and known/uncertain usage. Proven-unsent work is distinct from an unknown remote outcome. No automatic allowance reset or blind retry is permitted. Outbox reconciliation precedes another send. A process health response is not a readiness guarantee or remote cancellation proof.

## What the current evidence proves

The last Saved-only test completed review of 26/26 material statements and returned Partial: two public proposals, two local leads and no available handover. Existing offline tests cover commercial gates, versions, access, recovery and sandbox behavior. Neither result establishes independent sourcing quality, five suitable suppliers, a live complete buyer journey or production availability.

## Planned additions to this architecture

The [audited course plan](reviews/2026-10-23-course-plan-self-audit/plan.html) keeps existing interfaces and adds specific missing behavior: language/source acceptance checks and independent data; joined full-case timing/cost; shared admission limits; readiness and drain; versioned target-host restore/recovery; runnable matched experimental arms; independent retrieval evaluation; and a separately bounded two-GPU class comparison. A plan or proposal is not implementation permission for every future slice.

Do not add a new role, router, service, ledger or framework unless a reviewed requirement cannot be met in the existing owner. Learned ACC and model tuning remain later work. Live supplier communication and wider deployment have separate gates.

## Preserved detail

The [previous architecture source](archive/2026-10-23-before-whole-system-cleanup/docs/architecture.md) is preserved exactly. Its dated trials and superseded limits are history. The [governance records](governance/implementation/) retain the original approvals, failures and native evidence. All new diagrams follow the [locked presentation style](design/architecture-style/index.html).
''')

candidate('docs/implementation-status.md',f'''# Saqr implementation status

Current account · 23 October 2026. [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md) defines the approved proposal; this page reports implementation evidence. Targets are not measured results.

## Current evidence

The [last bounded Saved-only research test](governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) passed functional validation: **26/26 material statements supported by complete, current model review**. It returned **Partial** with two public proposals and two local leads. Handover was unavailable. This does not establish independent human agreement, five suitable suppliers, qualification, availability, commercial terms or a complete live case.

That trial recorded 1,808 backend and 618 web checks. The later [Production alignment](governance/implementation/production-v2.6-alignment-2026-10-23/FINAL_AUDIT.json) records 623 web checks plus syntax/build. These are dated code checks. The whole-system audit records any fresh checks separately; counts do not establish product quality.

## Capability and evidence

| Area | Built and locally checked | Still missing |
|---|---|---|
| Brief | Request interpretation, confirmed requirements, source-aware drafts and revisions | Independent varied-document accuracy and source-linked summary acceptance |
| Research | Local saved/private/public checkpoint, finite public collection capability, hybrid/TinyBERT local trial, evidence-linked report and complete review | Independent relevance/coverage; five suitable suppliers; qualification/handover in the final trial |
| Qualification | Mandatory pass/fail/unknown conditions tied to current evidence | Real supplier confirmations and independent condition accuracy |
| Outreach | RFQ/clarification drafting, sandbox delivery, follow-up limits, reconciliation | Live Outlook integration, approved recipients and a bounded live rehearsal; later stage |
| Commercial Intelligence | Same-currency decimal totals, preference/lifecycle controls and current-source decision package | Independent usable-package/support results and measured buyer benefit |
| Access and settings | Native roles/case grants, local username login, OIDC path, versioned configuration | Target-host identity/TLS/secret operation and team ownership policy |
| Data sent to model providers | Research keeps private records local; case access is checked | One shared check of which data each provider may receive, including general AI writing/chat, before confidential use |
| Usage and recovery | Durable actions, model receipts, known/uncertain charges, stop and recovery tests | Joined queue/local/provider/supplier timing and full host/reviewer cost evidence |
| Deployment | Local API/case-worker launcher, pinned-image Compose, backup/recovery procedures | Complete research worker supervision, readiness/drain, load/restore/rollback rehearsal |
| Academic | Permission/reviewer/run registry and fixture/protocol artifacts | Executable four-arm study, permitted grouped cases, independent labels, calibration/freeze and held-out runs |

The [five-role acceptance matrix](reviews/2026-10-23-whole-system-audit/index.html#roles) names source paths, current tests and open proof. Test selection is evidence, not a claim that every behavior is exhaustively covered.

## Authority and scope

- Master: **v2.6**. It is the intended AI in Production submission, not a faculty-approved submission.
- Production companion: eleven sections aligned to v2.6. Applied NLP remains an independent language/data study sharing Saqr infrastructure.
- Academic/default scope: event photography in Abu Dhabi, English. The separate local research pilot serves Dubai; this does not silently alter the academic study.
- Local retrieval: hybrid and TinyBERT were enabled by separate trial approval. Checked-in examples remain BM25/off. Independent promotion is pending.
- The 616 private Needs review suppliers and 2,414 imported records/grants were unchanged in the last trial. No new crawling, messages, purchases or executed handover occurred in it.

## Concrete remaining course work

Use the existing [10-workstream, 30-slice plan](reviews/2026-10-23-course-plan-self-audit/plan.html), not another competing backlog. F0 establishes all-five-role acceptance; N01/N02 complete language contracts and independent data; B01–B05 cover measurement, shared limits, readiness, recovery and executable study; V02 evaluates retrieval independently; G01 tests on two class GPUs before any adoption.

The 40-episode split and 240 main runs remain unchanged. The separate GPU test is not part of those runs. Hardware, source permissions, reviewer availability, target host and finite budget require explicit decisions before dependent execution. Unspent capacity in an old trial is not new trial authority.

## Historical evidence

The [old status page](archive/2026-10-23-before-whole-system-cleanup/docs/implementation-status.md) retains its earlier tables and exact hashes as history. The [methods/results page](assessments/ai_in_production/methods-and-results.md) separates old zero-model replay from the later real-model functional result. No locked proposal or prior export is rewritten by this status cleanup.
''')

candidate('docs/REPOSITORY_AUTHORITY.md',f'''# Repository authority

This repository is the active source for Saqr code, configuration, tests, current editable documentation and controlled proposal copies. The academic StudyBook repository retains historical/course material; it is not the active Saqr codebase.

## Which source answers which question?

| Question | Authority |
|---|---|
| What is the approved product/research proposal? | [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md), [exact source lock](governance/reference-v2.6/SOURCE_LOCK.json) |
| What does the current implementation do? | `backend/src/`, `web/src/`, migrations and active configuration; [architecture](architecture.md) explains them |
| What has actually been measured? | [Implementation status](implementation-status.md), linked immutable/datable result records and test logs |
| What remains from the courses? | [Audited course plan](reviews/2026-10-23-course-plan-self-audit/plan.html), original saved choices and 98-row map |
| What may be executed now? | Latest explicit bounded user approval, current native permissions/configuration and `AGENTS.md`; an old receipt or a plan grants no new authority |

## Proposal and AI Project copies

Master v2.6 is the main intended AI in Production submission. The AI Project reader uses its exact JSON/Markdown projections. The eleven-section Production companion is supporting material, aligned on 23 October; its previous revision is preserved. Applied NLP has a separate assessed language/data question. Supporting academic and appendix material retain their dated purpose.

The active Master bytes, source lock, prior versions, brand and architecture-style locks stay preserved. A later implementation result does not rewrite an approved proposal silently. State the dated result beside it or prepare an exact new revision for approval. Current measured results belong in the status and methods/results pages.

PDF/PPT exports keep their previous approved content. Their labels must make that age clear. Export generation requires settled-design approval. No submission or faculty approval is implied by an editable reader.

## Current runtime facts

The separately approved local research trial enabled hybrid retrieval and applied TinyBERT. Checked-in examples remain BM25/off. Supplier communication, purchasing, private external sharing and wider deployment remain excluded. The latest Saved-only functional result was Partial with 26/26 complete current statement review; independent quality and qualification remain unproven. [Exact record](governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json).

Market Research privacy controls do not cover every AI writing/chat task. Until the data owner approves what can be sent and a shared code check enforces that decision, use only permitted constructed or appropriately redacted inputs. See Master §10 and the concrete A22 finding.

The static Abu Dhabi scope is distinct from the approved local Dubai research pilot and private runtime configuration. Read native runtime status for a current operating instance; do not infer it from an old doc or a static `runtime_model` label.

## Required synchronization after an approved change

1. Change only the approved source/behavior and preserve its predecessor.
2. Synchronize affected code/UI, current architecture/status/runbook/Settings and the affected research/team concepts when behavior changes. Preserve unrelated views and saved user state.
3. Update proposal projections only when their canonical proposal change was separately approved. Keep historical locks exact and record a new successor, not a replacement old hash.
4. Verify focused behavior and applicable repository checks; record exact before/after files, exclusions and remaining limits.

Current diagrams follow [STYLE_LOCK](design/architecture-style/STYLE_LOCK.json); brand follows `brand/BRAND_LOCK.json`. Never commit private runtime data or secrets.

The [previous authority page](archive/2026-10-23-before-whole-system-cleanup/docs/REPOSITORY_AUTHORITY.md) and all existing governance evidence remain preserved. A dated page calling itself “current” describes its own snapshot, not a new active instruction.
''')

candidate('backend/README.md','''# Saqr backend

The backend owns durable sourcing cases, native access/authority, evidence, commercial checks, controlled actions and model accounting. The API and worker share SQLite state and the same validated application version.

## Entry points

| Entry point | What it runs |
|---|---|
| `saqr-api` | Authenticated API and local web assets |
| `saqr-worker` | Ordinary case recovery and sandbox outbox processing |
| `saqr-worker --mode research --queued` | Previously authorized queued research; not a new Start or new allowance |
| `saqr-worker --mode collection` | Explicit finite public collection; no case model/mailbox construction |
| `saqr-worker --mode retrieval` | Explicit finite local embedding build; no case model/mailbox construction |
| `saqr-account` | OS-owner local account/configuration operations; not a blanket role or case-grant bootstrap |

Do not start these commands against a real instance merely to follow a documentation example. Inspect current services and the exact reviewed job/configuration first. `just dev` and the checked-in Compose file supervise only API and ordinary case worker.

## Current implementation and limits

See the [architecture](../docs/architecture.md), [current status](../docs/implementation-status.md) and [operating runbook](../docs/runbook.md). The latest Saved-only real-model test reviewed 26/26 material statements and returned Partial; it did not qualify suppliers or enable handover. Hybrid/TinyBERT are enabled only under the separate local trial approval. Example defaults stay BM25/off.

Market Research keeps private case/directory context local. Generic AI writing and specialist chat can include broader case material. A shared check of what may be sent to each provider is still required before confidential use. Use permitted constructed/redacted inputs until the data owner approves the data, use and receiving service. Model Service is the only provider/model boundary. Commercial arithmetic, permissions, budgets, source validity and buyer authority stay in native code. Missing facts remain unknown and uncertain effects cannot be retried blindly.

## Tests

```sh
uv run pytest
```

These checks use controlled test state. They are not independent sourcing-quality or production-availability evidence. See `pyproject.toml` for installed commands and pinned dependency declarations; do not provision a model during startup or a query.

The [previous backend guide](../docs/archive/2026-10-23-before-whole-system-cleanup/backend/README.md) preserves earlier protocol and trial details byte-for-byte. Current implementations and exact dated review receipts take precedence over historical pending labels.
''')

candidate('docs/runbook.md','''# Saqr operating and recovery runbook

Current account · 23 October 2026. [Status](implementation-status.md) reports measured evidence; [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md) defines the approved proposal. This guide does not authorize a new live action or trial.

## Inspect before starting

1. Check existing API/worker services and the approved instance/configuration. Do not restart a working trial or create duplicate workers.
2. Use `just status` for the development launcher. It reports only its API/case-worker processes and API health; it is not a complete research-service monitor.
3. Inspect protected runtime status through an authenticated session for configured identity, model and action state. Do not print secrets or private records.

## Development launcher

From the repository root, `just setup` prepares the environment and `just dev` starts API plus ordinary case worker. It loads the ignored root `.env`; direct backend commands do not. Open `http://127.0.0.1:4310`.

`GET /api/health` reports API health and identity configuration. It does not prove model availability, research-worker capacity, source readiness, durable drain or production readiness. The launcher must say API health passed, not that the whole system is ready.

`Ctrl+C` in that launcher or `just stop` stops its two managed services. It does not supervise other separately launched worker modes or prove cancellation of an already dispatched remote request.

## Worker modes

| Mode | Responsibility | Operating boundary |
|---|---|---|
| Default case worker | Durable case recovery and sandbox outbox | Reconcile uncertain effects before another delivery |
| Research `--mode research --queued` | Resume saved authorized research | Existing parent/version/rights/deadline/allowance; no new recurring job |
| Collection `--mode collection` | Explicit finite permitted public acquisition | No model/private case/mailbox; original finite job bounds |
| Retrieval `--mode retrieval` | Explicit finite encoder/cache work | Reviewed local artifacts, native rights, sealed publication and cumulative usage |

The CLI's explicit-job and queue flags determine admission; review `worker.py` before changing service wiring. The checked-in Compose file currently starts only API and case worker. Complete target-host supervision, readiness/drain and resource rehearsal are planned B03/B04 work, not established deployment behavior.

## Identity and configuration

- **Local username mode:** loopback-only, single process, existing personal account/session. OS-owner TTY setup/reset only; never enter passwords in command arguments, environment, chat or logs. No copied case/Operator grants.
- **Development mode:** clearly labelled loopback identity for development fixtures. It is not the local personal-login mode and cannot be used for shared hosting.
- **Production/OIDC path:** configured issuer/client/redirect/secret, secure cookie and target HTTPS are required. Native role and case grants remain separate. Target-host operation is unproven.
- **Configuration:** use reviewed versioned activation. Do not copy a private config into Git, widen access, or infer live state from `config/current-scope.json`.

## Confidential data and model services

Permission to open a case does not approve sending its contents to an external model service. Market Research has a local-only private-context boundary; generic AI writing/chat can include case evidence in provider requests. Until the data owner approves and code checks which data may be sent, for what use and to which service, use only permitted constructed or appropriately redacted inputs, as Master §10 requires. The common check before a provider call, including limiting the fields sent, is still missing.

## Backup and recovery

1. Coordinate all writers for the affected instance: API, case/research/collection/retrieval workers and any authorized job. Record active/uncertain work before stopping. A graceful drain is still planned; stopping a process does not cancel remote work.
2. Use SQLite's backup API for a consistent database snapshot including WAL state. Preserve documents, receipts, sandbox mailbox/outbox and the exact code/configuration in a restricted coordinated backup. Do not copy only the main database while WAL writers are active.
3. Restore into an isolated target with external effects disabled. Verify integrity/foreign keys, versions, evidence, access, usage and known/uncertain actions. Forward-only migrations require the coordinated backup for data rollback.
4. Reconcile any uncertain provider effect before retry. Recheck current source, access, scope, model/configuration, parent deadline and allowance before resuming. Failed/unknown work retains its original accounting.

Target-host restore and rollback rehearsal is still pending; existing local fixture checks do not establish it.

## Failure handling

| Symptom | Meaning and next action |
|---|---|
| Unsupported document | Original stays saved; use an approved parser path. Do not invent text. |
| Malformed/incomplete model reply | Preserve exact error/usage; only the current explicitly eligible bounded correction may run. No JSON patching or hidden retry. |
| Uncertain remote outcome | Keep full allowance and reconcile actual outcome before another dispatch. |
| Changed source, permission, brief or configuration | Stop affected work and require a current reviewed action. |
| Partial research or incomplete comparison | Report missing conditions/coverage; do not infer suitability or missing cost as zero. |

## Offline verification

```sh
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

The small authored NLP runner is `evaluations/nlp/run.py`; the structured zero-model replay is `evaluations/system/run.py`. Their results are fixtures, not independent quality or target-host evidence. `evaluations/acc/variants.json` declares a study; it is not the executable four-arm runner.

No supplier messaging, purchases, new collection or real-model/GPU experiment follows from this guide. Completed trial allowances and deadlines are historical authority. The [previous runbook](archive/2026-10-23-before-whole-system-cleanup/docs/runbook.md) and original approvals remain exact and inspectable.
''')

candidate('docs/assessments/ai_in_production/README.md','''# AI in Production package

**Main intended submission:** approved [Master v2.6](../../reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md), thirteen sections and technical notes. Submission and faculty acceptance remain unconfirmed.

**Supporting course companion:** `proposal-draft.md`, eleven sections aligned to Master v2.6 on 23 October. It keeps the course question and rubric structure. The initial semester endpoint is quotation readiness and a buyer decision package; live supplier communication is a later stage.

## Use these files

- `requirements-checklist.md` maps the Master and companion to the supplied requirements.
- `methods-and-results.md` separates the old zero-model replay from the later real-model functional result.
- `demo-script.md` and `presentation-outline.md` support a controlled demonstration, not permission to restart a personal instance or run a new real-model trial.

## Current evidence and missing work

The Saved-only functional test reviewed 26/26 material statements and returned Partial, with no available handover. Local IFM, hybrid retrieval and TinyBERT execution are established within their approved trial scope. Independent sourcing/language quality, five suitable suppliers, target-host reliability, full time/cost evidence, buyer benefit and the runnable four-arm study remain unproven or unfinished.

Use the [audited course plan](../../reviews/2026-10-23-course-plan-self-audit/plan.html) for the concrete additions. Earlier PDF/PPT files keep prior approved content. This package is not a completed study or production-readiness certificate.
''')
demo=read('docs/assessments/ai_in_production/demo-script.md')
demo=demo.replace('# AI in Production demonstration — 10 minutes','# AI in Production demonstration — 10 minutes\n\nUse an isolated labelled fixture instance. Do not restart the current personal API or run a new real-model, acquisition or supplier action for this demonstration.')
demo=demo.replace('no live supplier, deployment, runtime model or controller superiority claim; state exact next evidence gates.','show the separate 26/26 Saved-only real-model result as Partial. Do not claim supplier qualification, independent quality, target deployment or ACC superiority; name the next evidence gates.')
candidate('docs/assessments/ai_in_production/demo-script.md',demo)
nlp=read('docs/assessments/applied_nlp/methods-and-results.md')
nlp=nlp.replace('# Methods, development results and error analysis','# NLP development fixtures: methods, results and error analysis\n\nThese are the small authored fixture methods, not the current application retrieval implementation. Saqr separately implements a pinned local encoder, hybrid retrieval and local reranking. Their engineering/trial execution does not provide independent NLP ground truth. See the [current implementation status](../../implementation-status.md) and [independent-data workstream](../../reviews/2026-10-23-course-plan-self-audit/plan.html).')
nlp=nlp.replace('| Comparison | Current implementation | Final credible study requirement |','| Comparison | Fixture implementation | Final credible study requirement |')
candidate('docs/assessments/applied_nlp/methods-and-results.md',nlp)
exports=read('docs/exports/README.md')
start=exports.index('- `autonomous_sourcing_master_proposal_')
tail=exports.index('\nThe controlled Markdown proposal',start)
listing=exports[start:tail].replace('— complete Master Proposal','— previous approved Master export').replace('— current presentation export','— previous approved presentation export')
candidate('docs/exports/README.md','''# Preserved approved exports

Master v2.6 is the active editable proposal, controlled by [its source lock](../governance/reference-v2.6/SOURCE_LOCK.json). The PDF/PPT files below retain earlier approved content; they have not been regenerated for v2.6 or the aligned 23 October course companion. Do not label an older export as the current proposal.

'''+listing+'''

Use the current AI Project reader or canonical Markdown for current wording. Previous history remains in the existing version folders. No export byte changes are included in this documentation cleanup. PDF regeneration requires approval that the current design is settled; an earlier PDF deliverable request is not that approval.
''')

oldresults=read('docs/assessments/ai_in_production/methods-and-results.md')
candidate('docs/assessments/ai_in_production/methods-and-results.md','''# AI in Production: methods and measured results

Current evidence summary · 23 October 2026. The approved Master targets are planned acceptance criteria, not achieved results. The eleven-section course companion is supporting material.

## Latest bounded real-model functional result

The [Saved-only result](../../governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) passed functional validation with complete, current review of **26/26 material statements**. The result remained **Partial**: two public proposals, two local leads and no available handover. No substantive correction was needed in its final accepted review. This review was part of the model/native pipeline, not independent human ground truth.

The trial preserved all 616 private Needs review suppliers and 2,414 imported records/grants. It made no new collection request, supplier message, purchase or executed handover. It retained known/uncertain usage and prior failures. Its free API charge does not price hosting, reviewer work or GPU operation.

This establishes one bounded Saved-only functional path. Independent relevance, supplier suitability/availability/terms, five-supplier coverage, the full five-role live journey, target-host performance and buyer benefit remain unproven.

## Earlier zero-model fixture result

The following measurements are retained as dated fixture evidence. They are not a current real-model throughput claim.

'''+oldresults[oldresults.index('## Actual structured-replay result'):oldresults.index('## Controlled replay and beta procedure')]+'''
## Evaluation work still to deliver

The [audited plan](../../reviews/2026-10-23-course-plan-self-audit/plan.html) specifies acceptance coverage, joined time/full-cost records, shared admission, readiness/drain, target-host recovery, the executable matched four-arm runner and independent labelled evaluations. The existing Academic registry permits fixture/protocol artifact registration; it is not that runner.

The main Master design remains 40 episodes (12 development, 8 validation, 20 held-out), with 20 held-out × 4 arms × 3 repeats = 240 main runs. The second scorer checks 80 existing first-repeat outputs. No extra episodes or held-out tuning is authorized. Two-GPU class tests are a separate bounded comparison and are not results already achieved.

## Reproduce code checks

```sh
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Running an old evaluation script writes its fixture result file; do not overwrite a published result merely to verify the source. Preserve a new run under a distinct reviewed output and compare its identity. A new real-model/GPU/acquisition run needs its own approved inputs, resources and finite limits.

The [previous methods/results page](../../archive/2026-10-23-before-whole-system-cleanup/docs/assessments/ai_in_production/methods-and-results.md) is preserved byte-for-byte. No independent results or production-readiness claim has been added.
''')

# Short current precedence note; preserve all detailed obligations below it.
agents=read('AGENTS.md')
notice='''## Current precedence · whole-system documentation cleanup, 23 October 2026

- Master v2.6 is active. Current implementation/status/runbook are the present account; dated repair entries below preserve their original approval scope and failures.
- The last Saved-only functional trial passed 26/26 complete current statement review and returned Partial. It did not establish independent quality, supplier qualification or available handover.
- Completed trial-specific Start/Continue allowances, action counts and deadlines below are historical and grant no new execution authority. Durable privacy, access, source, accounting and buyer-authority invariants still apply; later explicit bounded approvals supersede earlier defaults only within their scope.
- Do not append another full trial narrative to every current guide. Update the current status once and link exact dated governance evidence. Preserve old references and original locks.

'''
candidate('AGENTS.md',agents.replace('## Architecture diagram style',notice+'## Architecture diagram style',1))

# Same canonical companion body, corrected provenance metadata only.
canon='web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json'
j=json.loads(read(canon))
j['methodsReference']['status']='Master v2.6 governs the approved research design. Local hybrid/TinyBERT and the 26/26 Saved-only Partial result are implemented/measured separately; independent sourcing quality and target deployment remain pending.'
j['methodsReference']['courseBodyStatus']='The fourteen approved 23 October wording edits align this companion with Master v2.6, including targets and the course plan. The course question, eleven-section structure and assessment protocol are preserved.'
canonical=json.dumps(j,ensure_ascii=False,indent=2)+'\n'
candidate(canon,canonical)
bundle=dict(source='PROJECTS/REQUIREMENTS/'+Path(canon).name,sourceHash=digest(canonical.encode()),**j)
candidate('web/src/ai-project/sourcing-production-data.js','// Course companion aligned to Master v2.6; previous source retained byte-exact.\nwindow.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(bundle,ensure_ascii=False,indent=2)+';\n')

# Remove the bypassed renderer while retaining the current function and ready hook.
workspace='web/src/ai-project/project-workspace.js'
ws=read(workspace)
start=ws.index('  function productionBlock(');end=ws.index('  function nlpProposalSection(',start)
current=ws[ws.index('  function productionDocument()',start):ws.index('  function productionRebalanceNode(',start)]
fallback=current.index('    const i=project();')
current=current[:fallback]+"    return '<p>The AI in Production proposal format is unavailable. Use the current course companion.</p>';\n  }\n"
ready="  function paginateProduction(root) {\n    const documentNode=root.querySelector('[data-production-proposal-document]');\n    if(documentNode&&root.dataset.documentContext==='production-proposal')documentNode.dataset.productionPagesReady='true';\n  }\n"
ws=ws[:start]+current+ready+ws[end:]
ws=ws.replace("(implementationActive?'PREVIOUS PPT':'DOWNLOAD PPT')","'PREVIOUS PPT'")
ws=ws.replace("if(ppt)ppt.textContent=baseline?'PREVIOUS PPT':'DOWNLOAD PPT';","if(ppt)ppt.textContent='PREVIOUS PPT';")
candidate(workspace,ws)
candidate('justfile',read('justfile').replace('Saqr is ready: http://127.0.0.1:4310/?view=desk','API health passed: http://127.0.0.1:4310/?view=desk').replace("echo \"Press Ctrl+C here, or run 'just stop' elsewhere.\"","echo \"API + case worker started; research readiness is not checked.\"\n            echo \"Press Ctrl+C here, or run 'just stop' elsewhere.\""))
explanation=read('web/src/agents/market-research-explanation.js')
explanation=explanation.replace('Master Proposal v2.5 is the current locked reference','Master Proposal v2.6 is the current locked reference')
explanation=explanation.replace('The owned-index implementation is tested with offline fixtures. Independent supplier quality and live coverage still need evaluation; Connections shows what can run.','The local implementation has passed bounded Saved-only functional validation; that result is separate from independent supplier quality and target deployment. Connections shows the current configuration.')
explanation=explanation.replace('Built locally · live evaluation pending','Built locally · independent quality pending')
explanation=explanation.replace('Validate one runtime model through the shared Model Service, including structured output, review failures and usage accounting.','Finish independent quality and target-host validation of the configured runtime model through Model Service, including structured output, review failures and usage accounting.')
candidate('web/src/agents/market-research-explanation.js',explanation)

# Disclosed separately in A21: a role/attribution repair, not a new capability.
rfq=OUT/'rfq-role-correction'
assert json.loads((rfq/'scope.json').read_text())['afterExit']==0
for path in ['backend/src/saqr/workflows/case_flow.py','tests/integration/test_narrative_role_alignment.py']:
    candidate(path,(rfq/'proposed-files'/path).read_text())

removed=['backend/src/saqr/agents/market_research.py','backend/src/saqr/evidence/service.py','backend/src/saqr/observability/events.py']
archive_manifest={}
for path in DOCS+['AGENTS.md']+removed+['web/src/ai-project/project-workspace.js','web/src/ai-project/sourcing-production-data.js','web/src/agents/market-research-explanation.js','backend/src/saqr/workflows/case_flow.py',canon,'justfile']:
    data=(ROOT/path).read_bytes()
    dest=BEFORE/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    archive_manifest[path]=dict(sha256=digest(data),bytes=len(data),archivedPath=f'{ARCHIVE}/{path}')
    dest=PROPOSED/ARCHIVE/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
save_json(PROPOSED/ARCHIVE/'MANIFEST.json',archive_manifest)
candidate(ARCHIVE+'/README.txt','Preserved source snapshot before the proposed whole-system cleanup. Original relative links retain their original source context, recorded in MANIFEST.json. These files are historical source, not active run instructions. No original bytes were edited.')

changes=[];patch=[]
for path in sorted(str(p.relative_to(PROPOSED)) for p in PROPOSED.rglob('*') if p.is_file()):
    p=ROOT/path;before=p.read_bytes() if p.exists() else b'';after=(PROPOSED/path).read_bytes()
    changes.append(dict(path=path,operation='update' if p.exists() else 'add',before=digest(before) if p.exists() else None,after=digest(after),beforeBytes=len(before),afterBytes=len(after)))
    if not path.startswith(ARCHIVE+'/'):
        patch.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+path if p.exists() else '/dev/null',tofile='b/'+path))
for path in removed:
    before=(ROOT/path).read_bytes();changes.append(dict(path=path,operation='remove',before=digest(before),after=None,beforeBytes=len(before),afterBytes=0))
    patch.extend(difflib.unified_diff(before.decode().splitlines(True),[],fromfile='a/'+path,tofile='/dev/null'))
(OUT/'cleanup.diff').write_text(''.join(patch))
save_json(OUT/'changes.json',changes)
save_json(OUT/'findings.json',findings)
save_json(OUT/'five-role-acceptance.json',roles)
save_json(OUT/'scope.json',dict(status='prepared_for_explicit_approval_not_applied',requiredSynchronization=[x['path'] for x in changes if not x['path'].startswith(ARCHIVE+'/')],preservation=archive_manifest,excluded=['Locked Master v2.6 and its projections/locks','Approved proposal section bodies, questions, protocol, targets and budget','Applied NLP proposal and Supporting document bodies','Saved course decisions, 98 rows, status percentages, layout and width controllers','Private runtime records/configuration/grants and all live operations','PDF/PPT/artwork bytes and historical reviews','New readiness, capacity, study runner or other runtime features','Broad workflow refactor or automatic CSS/asset deletion'],adoptionChecks=['Reject changed baseline files; preserve concurrent work.','Record an exact approved successor and before-copy before replacing current protected source.','Bind historical tests to preserved approved bytes; add exact current semantic checks without changing old locks.','Run focused checks, full backend pytest, web check/test/build and inspect live reader after adoption.','Full AGENTS obligation consolidation and unused CSS/asset deletion are not included; they need more reachability proof.']))

protected={}
for folder in ['docs/reference','docs/governance/reference-v2.6','brand','docs/design/architecture-style','docs/reviews/2026-10-22-combined-course-plan','docs/reviews/2026-10-20-ai-hub-course-fit','docs/exports']:
 for p in (ROOT/folder).rglob('*'):
  if p.is_file() and not ('__pycache__' in p.parts and p.suffix=='.pyc'):protected[str(p.relative_to(ROOT))]=digest(p.read_bytes())
for p in (ROOT/'web/src/ai-project').rglob('*'):
 if p.is_file() and p.suffix.lower() in ['.pdf','.pptx']:protected[str(p.relative_to(ROOT))]=digest(p.read_bytes())
save_json(OUT/'PROTECTED.json',protected)

def link(p,label=None):
    href=p if (OUT/p).exists() else '../../../'+p
    return f'<a href="{html.escape(href)}">{html.escape(label or p)}</a>'
def refs(paths):return '<ul class="sources">'+''.join('<li>'+link(p.split(':')[0],p)+'</li>' for p in paths)+'</ul>'
cards=''.join(f'<article class="finding" id="{f["id"]}"><header><code>{f["id"]} · {f["priority"]}</code><h3>{html.escape(f["title"])}</h3></header><p>{html.escape(f["problem"])}</p><p><strong>Why it matters.</strong> {html.escape(f["result"])}</p><p><strong>Action.</strong> {html.escape(f["action"])}</p>{refs(f["evidence"])}</article>' for f in findings)
rolecards=''.join(f'<article><h3>{html.escape(r["role"])}</h3><p><b>Built.</b> {html.escape(r["built"])}</p><p><b>Missing proof.</b> {html.escape(r["missing"])}</p>{refs(r["code"]+r["tests"])}</article>' for r in roles)
plan=json.loads(read(PLAN))
work=''.join(f'<tr><th>{html.escape(p["id"])}</th><td>{html.escape(p["title"])}</td><td>{html.escape(p["result"])}</td></tr>' for p in plan['phases'])
filetable=''.join(f'<tr><td><code>{html.escape(c["operation"])}</code></td><td>{html.escape(c["path"])}</td><td>{c["beforeBytes"]:,} → {c["afterBytes"]:,}</td></tr>' for c in changes if not c['path'].startswith(ARCHIVE+'/'))
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Whole-system audit</title><link rel="stylesheet" href="audit.css"><body>
<header class="mast"><p class="eyebrow">SAQR / WHOLE-SYSTEM AUDIT · 23 OCTOBER 2026</p><h1>The core works locally.<br>The whole system is not yet aligned.</h1><p class="lead">The working code has outgrown its documentation. Some planned controls are still missing, and some current guides contradict the approved proposal or latest evidence.</p><p class="state">Read-only audit complete · cleanup and RFQ role correction prepared · active files unchanged</p><nav><a href="#verdict">Verdict</a><a href="#system">Architecture</a><a href="#roles">Five roles</a><a href="#findings">22 findings</a><a href="#work">Build plan</a><a href="#diff">Exact cleanup</a><a href="#verification">Verification</a></nav></header>
<main><section id="verdict"><h2>What I would do as the owner</h2><div class="three"><article><span class="kicker">01 / MAKE THE TRUTH USABLE</span><h3>One current account</h3><p>Use the Master for the approved design, the status page for evidence and the runbook for operation. Move repair narratives behind them without deleting the evidence.</p></article><article><span class="kicker">02 / KEEP THE WORKING CORE</span><h3>Prune only what is proven unused</h3><p>Remove three uncalled backend modules and the bypassed Production renderer. Keep used fixture baselines, native safeguards and historical assets.</p></article><article><span class="kicker">03 / BUILD THE ACTUAL GAPS</span><h3>Complete the existing plan</h3><p>Acceptance contracts, independent data, full timing/cost, shared capacity, readiness/recovery and the runnable study. No new competing roadmap.</p></article></div>
<aside><b>The last real result:</b> 26/26 statements passed complete current model/native review. Outcome <b>Partial</b>: two public proposals, two local leads, no available handover. This is not independent quality, five suitable suppliers, qualification or production readiness.</aside></section>
<section id="system"><h2>The architecture in plain language</h2><p>One durable sourcing case. Five specialist responsibilities. One replaceable Model Service. Native code owns permissions, money, source checks and external-action authority.</p><div class="flow">
<article><code>01</code><div><h3>Buyer confirms the need</h3><p>Save the brief, requirements, limits and current authority.</p></div></article><div class="arrow">↓</div>
<article><code>02</code><div><h3>Research permitted evidence</h3><p>Search saved, private and public sources. Private records stay local. Finite public work needs its own admitted job.</p></div></article><div class="arrow">↓</div>
<article><code>03</code><div><h3>Check conditions and missing terms</h3><p>Keep unknowns explicit. Return buyer ambiguity to the buyer; supplier facts require current support or controlled questions. Evidence gaps return to research.</p></div></article><div class="arrow">↓</div>
<article><code>04</code><div><h3>Compare supported offers</h3><p>Mandatory conditions first, exact arithmetic second. Changed sources, requirements or rights stop dependent output. No silent repair.</p></div></article><div class="arrow">↓</div>
<article class="result"><code>05</code><div><h3>Give the buyer a supported or incomplete result</h3><p>The buyer decides. The workflow records unresolved work and safe recovery. Uncertain external effects are reconciled before retry.</p></div></article></div>
<p class="small">This is the existing logical flow, not a claim of five concurrent model servers. API health, source readiness, qualified suppliers and service deployment are separate facts.</p></section>
<section id="roles"><h2>All five roles: source, evidence and missing proof</h2><div class="roles">{rolecards}</div></section>
<section id="findings"><h2>22 concrete findings</h2><p>Each finding names the mismatch, its consequence and a bounded action. A21 is a proved RFQ role-instruction defect with a minimal separate diff. A22 is a missing shared data-permission check, verified with constructed offline markers. “Planned” features are not silently implemented by this cleanup.</p><div class="findings">{cards}</div></section>
<section id="work"><h2>What we actually need to add or finish</h2><p>The existing audited plan already covers all 98 course rows. Its 10 workstreams and 30 slices remain the single implementation plan. This audit corrects the current-state account; it does not reset decisions.</p><table><thead><tr><th>ID</th><th>Workstream</th><th>Concrete result</th></tr></thead><tbody>{work}</tbody></table><p>{link('docs/reviews/2026-10-23-course-plan-self-audit/plan.html','Open the full plan and acceptance checks')} · {link('docs/reviews/2026-10-23-course-plan-self-audit/traceability.html','All 98 course rows')}</p>
<aside><b>Preserved:</b> 40 episodes, 240 main runs, 80 existing first-repeat second scores, the approved targets and USD 400 ceiling. Independent NLP/retrieval evaluation and two-GPU class tests stay separate. Live supplier contact, production GPU hosting, model tuning and learned ACC remain outside this cleanup.</aside></section>
<section id="diff"><h2>Concrete cleanup prepared for approval</h2><p>Before: repeated repair diaries, stale authority/status, contradictory companion metadata and an unused rendering path. After: short current guides, exact historical copies, consistent provenance and leaner current reader code.</p><p><a class="button" href="cleanup.diff">Read the exact source diff</a> <a href="changes.json">Before/after hashes</a> · <a href="scope.json">Scope and exclusions</a></p>
<table><thead><tr><th>Action</th><th>Affected active representation</th><th>Bytes</th></tr></thead><tbody>{filetable}</tbody></table>
<p>Every predecessor is prepared as an exact archive copy. The locked Master, all proposal section bodies, saved choices, percentages, column widths, course layout and exports are excluded. The companion changes only two metadata strings plus its bundle hash. A21 changes the new RFQ prose prompt's role identity and its RFQ-only version; sending authority and historical drafts remain unchanged. <a href="rfq-role-correction/correction.diff">Inspect that runtime correction separately</a>. No new runtime feature, server, job, real-model call, crawling, mail or purchase is included. A22 is disclosed as an open release gate; this cleanup corrects its documentation but does not invent or silently activate a new data-processing policy.</p>
<p><b>Still deliberately retained:</b> connected large workflow files, used evaluation baselines, old previews/artwork/exports and detailed AGENTS obligations. The short precedence notice fences expired trial permissions; deeper instruction consolidation and unused CSS/asset removal require more proof.</p></section>
<section id="verification"><h2>Verification and honest limits</h2><p id="check-summary">See verification.json for the latest frozen check results.</p><ul><li>108 Python modules inspected from three installed CLI roots; unreachable files checked against tests/evaluations before removal candidates were selected.</li><li>Current reader branches and historical preview copies inspected. Candidate output is compared against current output on all supported document routes.</li><li>All eleven companion sections, references, course question, Master bytes and protected course/exports are checked unchanged.</li><li>No private runtime data or credentials were read. No new research/model/GPU/acquisition action was run.</li><li>This audit does not establish absence of every possible bug or unused CSS rule. It establishes a concrete source-backed cleanup and names the unresolved product/evidence work.</li></ul>
<p><a href="verification.json">Verification</a> · <a href="python-reachability.json">Import graph</a> · <a href="five-role-acceptance.json">Five-role evidence</a> · <a href="findings.json">Finding ledger</a></p></section>
<footer>Separate review artifact. Application changes require the bounded approval in AGENTS.md §§23–35. No approved scope or locked proposal is revised by preparing this page.</footer></main></body></html>'''
(OUT/'index.html').write_text(page)
(OUT/'audit.css').write_text('''*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:20px}body{margin:0;background:#f3f0e8;color:#2b2d2f;font:15px/1.55 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}a{color:#742d3e;text-underline-offset:3px}code,.eyebrow,.kicker{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}code{font-size:12px}h1,h2,h3{color:#173b57;line-height:1.2}h1{font-size:44px;letter-spacing:-1.3px;margin:12px 0 20px}h2{font-size:28px;letter-spacing:-.5px;margin:0 0 18px}h3{font-size:18px;margin:7px 0 10px}p{margin:9px 0 14px}.mast,main{max-width:1240px;margin:auto;padding:36px 38px}.mast{padding-top:40px;padding-bottom:24px}.eyebrow{font-size:11px;letter-spacing:1.5px;color:#173b57}.lead{font-size:18px;max-width:850px}.state{font-size:12px;color:#742d3e;border-left:3px solid #742d3e;padding-left:10px}nav{display:flex;gap:20px;flex-wrap:wrap;border-top:1px solid #d6d8d5;margin-top:24px;padding-top:15px;font-size:13px}main{padding-top:0}section{margin:38px 0 54px}article{background:#fbf9f4;border:1px solid #d6d8d5;padding:20px}.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}.kicker{font-size:10px;color:#6d6b67}.three p{font-size:14px}aside{border-left:3px solid #89651f;padding:16px 20px;background:#fbf9f4;margin:20px 0}.flow{width:min(760px,100%);margin:28px auto}.flow article{display:grid;grid-template-columns:40px minmax(0,1fr);gap:16px;padding:22px 26px}.flow code{color:#742d3e;margin-top:7px}.flow p{margin:0}.flow .result{border-top:3px solid #173b57}.arrow{text-align:center;color:#173b57;font-size:23px;height:36px}.small{font-size:12px;color:#6d6b67}.roles{display:grid;gap:12px}.sources{font-size:11px;overflow-wrap:anywhere;margin:12px 0 0;padding-left:16px}.sources li{margin:3px 0}.findings{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.finding p{font-size:14px}.finding header{border-bottom:1px solid #d6d8d5;margin-bottom:14px;padding-bottom:6px}.finding header code{color:#742d3e}table{border-collapse:collapse;width:100%;font-size:12px;table-layout:fixed;background:#fbf9f4}th,td{text-align:left;vertical-align:top;padding:12px;border:1px solid #d6d8d5;overflow-wrap:anywhere}th{color:#173b57}th:first-child{width:11%}td:last-child{width:23%}.button{display:inline-block;background:#742d3e;color:#fbf9f4;padding:10px 17px;margin-right:12px;text-decoration:none}footer{font-size:12px;color:#6d6b67;border-top:1px solid #d6d8d5;padding:20px 0}@media(max-width:900px){.three,.findings{grid-template-columns:1fr}.mast,main{padding-left:22px;padding-right:22px}h1{font-size:36px}}''')
print(json.dumps(dict(findings=len(findings),activeChanges=len([c for c in changes if not c['path'].startswith(ARCHIVE+'/')]),preserved=len(archive_manifest),proposedBytes=sum(c['afterBytes'] for c in changes),protected=len(protected)),indent=2))

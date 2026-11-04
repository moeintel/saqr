"""Proposed editorial compression only. The approved full papers remain immutable."""
from lxml import html
import re
PARAGRAPHS={
'p01:7':"Saqr researches suppliers, checks mandatory conditions, interprets quotations and compares supported offers. Four roles share one durable case. Buyers use specialists independently or explicitly delegate a finite case to the Sourcing Lead. The result is quotation readiness and a supported decision package with visible unresolved evidence.",
'p01:10':"The service links orchestration, persistent state, serving, evaluation, recovery, security and cost. ACC is a secondary test against strong baselines.",
'p01:11':"Initial scope: desktop, English, Abu Dhabi event photography, one specification per case and replay/sandbox exchanges. Required route: MoVA on two A100 80 GB GPUs; integrated acceptance remains pending.",
'p02:3':"Users are procurement and operations buyers. Requesters define needs; finance checks costs; suppliers answer questions. Operators, Data Owners and an independent procurement reviewer have separate, still-unconfirmed duties.",
'p02:7':"The local evidence gap is testable: can buyers obtain supported usable packages with less effort while revisions and failures preserve authority and accounting? Vendor descriptions establish neither this outcome nor missing vendor controls. A head-to-head commercial trial is outside the protocol.",
'p02:8':"Observe three permitted, completed development cases with two buyers: tools, handoffs, active minutes, corrections, unresolved conditions and quality. Separate missing functionality from configuration, integration and process difficulty. Revise an immaterial value hypothesis; without authentic access, report engineering evidence only.",
'p03:6':"In scope: desktop; English; Abu Dhabi event photography; one specification per case; persistent state and visible evidence; one replaceable model on the required MoVA route; replay/sandbox exchanges. The fourteen-category menu supports navigation; coverage remains unvalidated.",
'p03:8':"Later: bounded Outlook correspondence, approved decision notices, tested knowledge reuse and separately resourced K2 SFT/DPO or learned ACC. Autonomous award, signing, purchasing, payment, broad ERP integration and unrestricted negotiation remain excluded.",
'p05:3':"Primary contribution: a reproducible sourcing service and evidence of its production behavior. ACC is a secondary rule-based context-repair experiment, not learned authority or established novelty. All arms retain native permission, freshness, arithmetic and execution checks. ACC must improve usable outcomes or full cost beyond those controls; rejecting stale work alone does not establish benefit.",
'p05:5':"ACC observes case state, source support and proposed work. It may continue, retrieve/re-ground, reconstruct context, revise, clarify, escalate or stop. It cannot invent facts, waive mandatory conditions, expand a mandate or inspect hidden reasoning. Reconcile uncertain delivery before an explicitly admitted retry; ACC cannot authorize resending.",
'p06:2':"Retain requirements, supplier identities, exact passages, source dates, quotations, messages, revisions and usage. Separate observation, model interpretation, reviewer correction and outcome. Unknown dates/costs stay unknown; quoted, accepted and paid prices remain distinct.",
'p06:6':"Default retrieval: local FTS5/BM25; reranking off. Reviewed MiniLM/TinyBERT stay behind Model Service. Permissions precede vectors/ranking: 20 candidates/channel, RRF60, eight records/pool, six tool sources and five default model passages. Public collection needs separate finite source/scope approval; it opens no model/private case/mailbox and returns to explicit re-search.",
'p07:6':"Four personas share one custom harness and Model Service; they are responsibilities, not four servers. Separate semester assessments do not imply simultaneous execution.",
'p08:3':"The CPU worker owns orchestration, queues, waiting and recovery. Dynamo/vLLM serve inference through the private gateway and ingress. No LangGraph migration, Kubernetes, new broker or learned scheduler is required.",
'p08:4':"Proposed duties, still unconfirmed: Abu Jafar—application Operator/Release Owner; university administrator—GPU access, isolation and driver allocation; Buyer—requirements and commercial decisions; Data Owner—exact processing/retention approval.",
'p08:5':"Acceptance pending: the historical one-sequence/2,048-token check does not establish 16,384-token integration. Validate token/output fit, structured output, tool continuation, both ranks and container connectivity; missing integration, access or quality evidence holds deployment.",
'p09:4':"Update triggers: incorrect conditions/citations → source/label/parser/prompt review on development data; format changes → parser tests; model/tokenizer/engine/privacy-term changes → interface, quality and resource acceptance. Re-review expired evidence or mark it unknown. Hold or restrict admission at cost/latency limits.",
'p09:5':"AcademicRegistry, Git manifests and Usage Analyst retain experiment identity, immutable measurements and accounting; MLflow is not required. Current updates cover prompts, parsing, retrieval and serving. SFT/DPO or learned ACC require later approved data, compute, protocol and evaluation. Saving cases does not train models.",
'p09:6':"No repeated held-out tuning, automatic feedback ingestion or silent fallback. Rollback preserves newer case state, receipts and unknown usage; reconcile uncertainty before any explicit retry.",
'p10:2':"Keep 40 Production episodes: 12 development, eight validation, twenty held out. Group related requests, supplier identities where practicable, templates, conversations, revisions and near duplicates. Use only evidence available at the decision time.",
'p10:5':"Apply the frozen rubric: no material unsupported conclusion or unauthorized effect. Count every attempted held-out run, including failure/interruption. Report correct incomplete outcomes separately; they score zero for completion. Report paired differences, intervals and failures; cluster repeats by case [5].",
'p10:7':"The author scores all 240 outputs. A second experienced procurement reviewer checks twenty held-out rubrics and repeat 1 of every case/policy: eighty existing outputs. Retain initial scores, pre-adjudication agreement, unresolved disagreements and overlapping-role disclosure.",
'p10:8':"Freeze the current Research-conversation adapter’s mapping before attributing results to production Lead coordination, support review or coordination ACC. Executable paths are not completed runs.",
'p11:3':"Processing includes queueing, inference and source handling; exclude only recorded external buyer/supplier waiting. Report successful-call latency with all attempts, timeouts and invalid output. Full cost per usable outcome includes failures, incomplete attempts, sources, host time and human effort.",
'p11:5':"Buyer subset: three development cases, two buyers, outside the 240 runs. Match information and usable-outcome criteria; alternate order where feasible. Record assistance, corrections, handoffs, active minutes, familiarity and unequal help. This is exploratory: no population-savings or formal non-inferiority claim.",
'p11:7':"Saved-only trial: 26/26 material statements reviewed; Partial, with two public proposals and two local leads, no qualification or handover. Later software/local trials remain in Implementation status. Independent sourcing quality, ACC benefit, buyer savings and 240-run results remain unestablished.",
'p12:3':"External dispatch needs Data Owner permission for the exact current source digest, receiving service, task, finite expiry and accepted terms. Access or redaction is insufficient. Public collection receives no private case data; competing offers remain internal.",
'p12:4':"Shared use needs accepted OIDC/HTTPS, least privilege and protected files/backups. Proposed retention: ninety days for raw identifiable evaluation material after assessment; twelve months for permitted redacted metrics/manifests; backup expiry within thirty days. Data Owner acceptance and deletion/restore tests remain required. Incidents hold work and preserve restricted evidence/accounting pending repair and retest.",
'p13:6':"The four-week sequence is conditional on agreed dates/capacity. The inherited 110–155 initial technical hours are not remaining work. Confirm 3–6 combined buyer hours, 12–18 independent-review hours and opportunity cost. Serving comparisons need separate finite allowances; main-study funds do not silently cover training.",
'p14:2':"Full Master source retains roles, evidence/directory contracts, retrieval limits, recovery/accounting, scoring, split custody and release gates. Assignment #2 specifies MoVA. This proposal states the argument and measurable commitments; supporting details do not become separate projects.",
'p14:3':"Phase 2 may test live bounded correspondence, fresh reuse of dated supplier/pricing evidence and separately resourced K2 adaptation. Preserve the later arms: prompted base, SFT, SFT+DPO and SFT+further-SFT. Knowledge reuse differs from learning; saved cases trigger neither automatically.",
'p14:8':"Codex assisted source inspection, editorial revision and preview verification. The author retains responsibility for technical review and final submission. Faculty acceptance remains unconfirmed.",
'a01:4':"This architecture preserves one sourcing case across independent specialist tasks, evidence review, commercial checks and interrupted execution. Initial scope: desktop, English, Abu Dhabi event photography. Four roles deliver five independent capabilities; the buyer retains commercial commitment authority.",
'a01:5':"Duties, still unconfirmed: Buyer—requirements/mandate; Operator—service/recovery; Release Owner—deployment acceptance; Data Owner—processing permission; independent procurement reviewer—study checks. Named participation and acceptance remain pending.",
'a03:5':"Accept one CPU-host failure domain. SQLite writers use short same-host transactions, never network filesystems. Separately permitted finite collection/retrieval opens no case model or mailbox; those workers default off.",
'a03:6':"Source pins: baseline contracts 36136a17 and preserved original bundle; six control checks repeated at 0f317736. This does not re-attest every infrastructure pin. See the supplied source/lock artifacts.",
'a06:2':"One shared checkpoint: IFM/K2-Horizon-MoVA-36B-A4B, BF16; revision/tokenizer e9ce717642b2074082875be233c02c729ba47960. ADR 03 preserves the prior 375B scenario. Sparse activation does not remove expert-weight storage.",
'a06:4':"Integration remains pending: byte-based bounds and up-to-32,768-output limits do not prove fit with the 2,048-token serving baseline. Qualify larger context, complete source review, structured output and tool continuation through the adapter. Retain the unresolved ordinary-continuation upstream 400 limitation.",
'a06:6':"Index-first receipts bind permitted case, directory and public-index evidence. Default: FTS5/BM25, reranking off. Optional MiniLM: 384 dimensions; 220-token chunks/32 overlap. TinyBERT: ≤512 tokens. Keep twenty candidates/channel, RRF60 and eight records/pool; tool/model-source bounds remain separate. Rights precede vectors/cache/ranking. Corrupt optional caches trigger whole-pool lexical fallback with a reason.",
'a06:7':"Brief preparation: eight documents/512 working facts maximum. Small proposals retain forty facts/64,000 bytes; large preparation requires all ≤64 packets/256,000 source bytes within 600 seconds. Review original files and every selected segment. Token fit is an additional gate.",
'a08:3':"Tools bind case, requirement/authority/input versions, evidence and operation key. The Lead selects eligible opaque options; it cannot invent executable arguments. ACC may continue, re-ground, reconstruct, revise, clarify, escalate or stop. Native tools independently recheck authority, versions, evidence and allowance before atomic publication.",
'a08:4':"Pause, restart and recovery retain work, usage and the original deadline. Buyer decisions, incomplete review, stale evidence, exhausted limits or failed accounting stop or hold dependent work visibly. Continuation cannot silently reset money or time.",
'a09:4':"Retained metadata: 37.445B BF16 parameters; approximately 69.746 GiB of weights before runtime overhead, activations and KV cache. Historical serving: 35.12 GiB loaded/rank and roughly 48 GiB/card at driver level. Long-context peak memory and integrated throughput remain unproven.",
'a09:5':"Nominal 375B BF16 weights alone need about 699 GiB and exceed this pair. That motivates MoVA; it does not establish sourcing quality.",
'a09:7':"Use two eligible devices from the shared inventory on one node-local serving project. Isolate caches, secrets and discovery. Allocation conflict, failed rank or absent P2P proof blocks the group. Never stop unrelated users’ services. Figure 1 records placement.",
'a10:2':"Required MoVA route: same-node A100 80 GB pair, BF16, TP2/DP1/PP1/context1/EP off. Begin with one sequence. Measure actual P2P, tokens, resident/KV memory, readiness and timeouts. Four personas do not imply four replicas.",
'a10:5':"The unchanged Production study uses forty episodes: 12 development, eight validation, twenty held out; four policies × three repeats × twenty held-out cases = 240 main runs. Serving qualification needs permitted development inputs and its own finite allowance. No held-out tuning or independent-quality credit.",
'a12:3':"Persistence: SQLite WAL, foreign keys, synchronous=FULL; indexes on case/version, supplier identity, unfinished operations and FTS5. Qualification/Comparison use one snapshot, recheck rights/expiry and atomically publish packages, conditions and assessments. Exact decimals and supported currency/unit/condition reconciliation govern money; unknown values stay null.",
'a14:4':"Tracking uses existing local records and versioned JSON/JSONL; no required MLflow service. Freeze Research-adapter mapping before attributing results to production Lead coordination. Hidden labels stay outside runtime; held-out outcomes cannot tune the system.",
'a14:5':"Retraining is deferred. SFT/DPO or learned ACC need separate permitted examples, compute, protocol and evaluation. Current updates cover prompts, parsing, retrieval and serving; saved cases never become automatic training data.",
'a15:4':"External processing needs Data Owner approval for exact current digest, service, task, finite expiry and terms. Secrets stay outside source/images. Shared operation requires OIDC/HTTPS, least privilege, protected files/backups and agreed retention.",
'a15:5':"Measure target-host application-consistent backup and isolated restore. Keep ≤60-second recovery classification subject to owner proof. No extra 24-hour RPO or 60-minute RTO is claimed without agreed requirements and measurements. A timer proves neither owner exit nor remote cancellation.",
'a16:2':"Two experiments repeated on 3 November 2026 at 0f317736: temporary synthetic SQLite, injected providers, network blocked. Each is one local repetition, not a performance distribution. No private SOW, credential, external provider, GPU or supplier action.",
'a16:6':"These experiments support software-control claims only. MoVA context/tool integration, peak GPU memory, target capacity, independent sourcing quality and the 240 main runs remain pending. Test duration is not a latency SLO.",
'a17:5':"Optional query bounds: 5,000 ms; eight windows; 100,000 vector windows/536,870,912 bytes. Rights/scope precede index/cache access. No query/startup downloads. Default retrieval stays lexical/off; local applied settings need current separate approval.",
'a17:7':"Gateway: text/function-tool messages, explicit canonical model, integer max_tokens 1–2,048 (default 512), boolean stream, combined-context bound. Conflicting selectors →400; busy →429; unavailable →503. Usage/model version may be unknown. High-reasoning tool replay and ordinary continuation have different retained outcomes; one endpoint success does not prove full dialogue.",
'a17:8':"No training, model routing, GPU study, source collection or supplier operation is added by this architecture.",
}
# Targeted table edits retain the actual technical decision while removing repetition.
TABLES={
'p08:2':{
  (0,2):'Reuse the existing Python 3.14.3 API; no second orchestrator.',
  (1,2):'Own typed proposals, handoffs, waiting, admission, receipts and recovery.',
  (2,2):'One replaceable target; identity, licence and quality need acceptance.',
  (3,2):'Same-node A100 80 GB pair; initially one sequence. No multi-node/custom scheduler.',
  (4,2):'Preserve case, evidence, versions and usage; no new vector database.',
  (5,2):'Separate CPU control from serving; validate route, container access and ownership.'},
'p09:2':{
  (0,1):'Approve exact sources; preserve passages, dates, versions and grouped splits. Keep hidden answers outside inputs.',
  (1,1):'Pin prompt/schema, parser, retrieval, ACC, model/tokenizer, serving, code/image and data/splits.',
  (2,1):'Check code, admission/recovery, MoVA context/tools, declared load, quality and full cost on development/validation cases.',
  (3,1):'Freeze the strongest non-ACC reference and unchanged 240-run protocol. Require independent rubrics, terms, load, restore and control gates.',
  (4,1):'Hold at unsupported/stale results, schema errors, timeouts, changed model/terms or limits. Diagnose, version the smallest fix and retest.',
  (2,2):'Study runner + AcademicRegistry + Usage Analyst: run/case/arm/repeat, timings, failures and receipts.',
  (3,2):'Signed, versioned release; no held-out tuning or automatic promotion.',
  (4,2):'Usage/audit/health records. Reconcile owners/unknown usage before retry; retain accepted release.'},
'p10:3':{
  (0,1):'Fixed workflow; tool agent with state/retrieval; same agent with full refresh; same agent with selective ACC.',
  (1,1):'20 held-out cases × four policies × three repeats = 240 main runs. Extra diagnostics, serving studies and training are separately counted/resourced.',
  (2,1):'Match model, tools, initial evidence/access, assessment interface, roles, action-revision opportunities, execution gates and total allowance.',
  (3,1):'Select on validation usable-package completion; break ties by lower full variable cost. Freeze before held-out runs.',
  (4,1):'State/retrieval versus the same agent with ACC; full refresh is the alternative. Count assessment, repair, verification, retries and uncertain use.'},
'p11:2':{
 (0,2):'Diagnose on development/validation; retain difficult cases and failures.',
 (1,2):'Restrict admission or revise the target before tests; report saturation/timeouts.',
 (2,2):'Hold, preserve state/usage, reconcile and retest. This is a finite rehearsal.',
 (3,2):'Speed cannot compensate for poorer usable outcomes.',
 (4,2):'Invalidate/re-review permitted evidence or return an explained hold.',
 (5,2):'Hold at limits; retain unknown charges; approve changes before continuing.'},
'a03:2':{
 (0,1):'Goal/files/decisions → same-origin JSON commands and versioned case views.',
 (0,2):'Desktop; API dependency. Show auth, conflicts, stale and HOLD states.',
 (1,1):'Validate typed input, actor/case/source rights and CSRF → native records/results.',
 (1,2):'CPU host; storage/controls. Explicit 4xx/503; never fabricated success.',
 (2,1):'Saved intent → admitted tools, checkpoints and waiting/held outcomes; two-second polling.',
 (2,2):'CPU host; queue, owner and allowance. Stop/drain; reconcile uncertain work.',
 (3,1):'Permitted prompt/schema, model and operation key → validated output, time and usage receipt.',
 (3,2):'CPU → private gateway. Reserve before dispatch; retain unknown usage; no silent fallback.',
 (4,1):'Explicit model route → tokenizer-counted MoVA inference and streaming.',
 (4,2):'GPU host; missing rank/readiness rejects group. Integrated acceptance remains pending.',
 (5,1):'Versioned case/evidence, queue, usage and audit → atomic current/history views.',
 (5,2):'Same-host volume. Fail closed on storage/accounting errors; isolated restore.'},
'a06:3':{
 (0,1):'Resolve rights, exact requirements and finite allowance. Bind prompt/schema, capability, sources and current fingerprint.',
 (1,1):'Baseline: 2,048 combined tokens/one sequence. Target: 16,384 combined/≤2,048 output. Count prompt, tool schema and evidence with the pinned tokenizer.',
 (2,1):'ModelRequest binds operation/case/actor, prompt/schema and limits. JSON/SSE retains provider/model/version, content, latency and known/unknown usage.',
 (3,1):'Validate schema, exact source/version bindings and native outcome. Complete Research/Lead support review remains a separate gate; advisory citation checks are not equivalent.',
 (4,1):'Reject overflow or use complete bounded packets. Hold invalid/unsupported output or unknown accounting. No truncation, implicit retry or fallback.'},
'a09:2':{
 (0,2):'Replicas duplicate weights/KV and need more GPUs. No automatic scaling.',
 (1,2):'Frequent local collectives. Reject unsupported/contended placement; no cross-node TP.',
 (2,2):'Layer transfers and bubbles add latency; no demonstrated need.',
 (3,2):'No separate expert ranks, expert all-to-all or balancing service. Measure routing imbalance/rank time first.',
 (4,2):'Extra collectives/support need a justified long-context experiment.',
 (5,2):'Inter-host links carry requests/responses, not tensor collectives; transport/availability remain dependencies.'},
'a10:3':{
 (0,1):'Test permitted development fixtures through the real adapter: identity, complete role prompt/schema/tools, structured output, continuation and 16,384 combined/≤2,048 output tokens. Retain the narrower historical 2,048-token result.',
 (1,1):'Declare the operating point; test offered loads 1, 2, 4, 8. Report queueing, fairness, timeouts, invalid output, usable packages and full cost. Queue load is not simultaneous sequences.',
 (2,1):'After baseline fit, compare one supported batching or GPU-memory setting on matched short/long development inputs. Freeze settings, repeats and finite allowance; retain failures.',
 (3,1):'Adopt only with preserved critical controls/quality and measured latency, memory or cost benefit. No required kernels, scheduler, multi-node cluster or prefix-cache study.'},
'a17:2':{
 (0,1):'Nineteen baseline request schemas plus ModelRequest/Response fields. Examples do not enforce response_model.',
 (1,1):'Baseline routes/requests. Pin implementation source before a breaking-interface review.',
 (2,1):'Existing API/worker/optional profiles; absent resource, OIDC and private-injection limits remain acceptance work.',
 (3,1):'One preserved synthetic case: replay, changed-key conflict and validation errors; zero model calls/actions. Not exhaustive schemas.',
 (4,1):'Fresh three-test admission experiment at 0f317736; temporary fixtures, no external call.',
 (5,1):'Fresh three-test recovery experiment; predecessor-source compatibility retained.',
 (6,1):'Source, environment, test IDs, warnings, logs and both timing definitions.',
 (7,1):'2 November source 4186abe5; final baseline 36136a17. Historical observations remain historical.'}
}

def apply(source):
 changes=[]
 sections={s.get('id'):s for s in source.xpath('./section')}
 def block(key):
  sid,index=key.split(':');return sections[sid][int(index)]
 def replace(node,text,key,location):
  assert not node.xpath('.//a'),('Do not silently remove source links',key,location)
  before=node.text_content();assert before!=text
  for child in list(node):node.remove(child)
  node.text=text
  changes.append({'block':key,'location':location,'before':before,'after':text,'purpose':'Tighten repeated explanation; preserve approved controls, commitments and full source.'})
 for key,value in PARAGRAPHS.items():
  if key.split(':')[0] in sections:replace(block(key),value,key,'paragraph')
 for key,values in TABLES.items():
  if key.split(':')[0] in sections:
   rows=block(key).xpath('.//tbody/tr')
   for (row,col),value in values.items():replace(rows[row][col],value,key,f'row {row+1}, column {col+1}')
 for sid,section in sections.items():
  for index,node in enumerate(section):
   if node.get('class')=='eyebrow':
    text=node.text_content();revised=re.sub(r'^\d{2}\s*/\s*','',text)
    if sid=='p14':revised='Supporting technical record'
    if revised!=text:replace(node,revised,f'{sid}:{index}','editorial section label; current page folios replace legacy ordering')
 return changes

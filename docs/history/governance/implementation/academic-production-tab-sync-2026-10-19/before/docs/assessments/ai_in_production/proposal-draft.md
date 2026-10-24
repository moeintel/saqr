# Reliable Autonomous Sourcing with Persistent Agent State

## Section 1 — Project Title and Team Information

**Product:** Saqr — Autonomous Sourcing Intelligence<br>
**Formal project:** Autonomous Supply Market Research and Commercial Sourcing<br>
**Student/project lead:** Mohammad Abu Jafar, CPA, CFE<br>
**Team/collaborators:** to be confirmed and disclosed before submission.<br>
**AI assistance:** coding and drafting assistance must be disclosed under course policy.

## Section 2 — Problem Definition

Commercial sourcing spans requests, documents, supplier research, delayed messages, revisions, missing terms and authorization boundaries. A system that treats this as one chat can lose state, repeat outreach, compare non-equivalent offers, or turn a missing delivery charge into a false total. Buyers need traceable progress over days or weeks and must retain award, purchase and exception authority.

Current work is commonly distributed across email, spreadsheets and memory. The limitation is weak linkage between current requirements, supplier claims, quote revisions and the action taken. Scalability makes this worse because more cases create more delayed events and stale context.

**Problem statement:** procurement buyers need a reliable sourcing service that preserves evidence and case state across delayed and failed operations, advances routine work inside an explicit mandate, and returns a supported recommendation or honest incomplete result without taking commercial authority.

## Section 3 — Objectives and Expected Outcomes

**Main objective:** operate a complete request-to-decision sourcing workflow with durable state, controlled autonomy and traceable recovery.

Specific objectives:

1. Preserve requirements, evidence, quotations, messages, actions and decisions across restart.
2. Prevent duplicate events/sends and reconcile uncertain delivery before retry.
3. Enforce mandatory commercial gates and buyer authority deterministically.
4. Detect stale, missing, conflicting or unsupported context and select one of seven bounded ACC responses.
5. Measure local processing latency, throughput, queue behavior, recovery and resource use under declared replay load.

The expected product is a buyer workspace, API, worker, SQLite record, document store, sandbox mailbox, controlled adapters and reproducible evaluation package.

## Section 4 — Target Users and Use Case

Primary users are procurement buyers and sourcing specialists. Secondary users are authorized reviewers, operations staff and technical maintainers. A buyer creates a request, corrects structured requirements, supervises discovery/qualification/outreach, inspects quotations and source evidence, resolves genuine escalations and receives a decision-ready or incomplete package. Inference occurs during language extraction, evidence retrieval, clarification and recommendation; deterministic code controls totals, mandatory gates, permissions and limits.

```text
Request → brief → suppliers/evidence → controlled outreach → revised quotes
→ context and authority checks → comparison → buyer decision
```

## Section 5 — Why AI in production solution?

Language models or NLP are appropriate where varied documents and messages require interpretation, grounded extraction, matching and wording. Fixed rules remain stronger for arithmetic, versions, permissions, mandatory conditions and authority. Productionization is central because the workflow waits, resumes, retries, changes state and interacts with external systems. A model demo without durable workflow controls would not solve the operating problem.

## Section 6 — Deployment Strategy

The initial controlled deployment uses one API, one recovery worker, SQLite, filesystem document storage and sandbox integrations. Containers provide a repeatable local environment. Release proceeds from development fixtures to controlled replay, shadow/beta only after authorization, then a limited pilot. Governance requires access labels, audit records, source traceability, buyer stop, destination/action limits and no automatic purchase/award/payment. External text is evidence and cannot change authority or system instructions.

## Section 7 — Production Architecture

```text
Buyer browser
    ↓
FastAPI application ── deterministic controls
    ↓                         ↓
durable case workflow ── SQLite + documents + audit
    ↓
five sourcing roles ── context builder/assessment/ACC
    ↓
Model Service + search/mailbox/document adapters
```

The five roles share the same runtime foundation and durable case. Provider code stays behind Model Service. Outbound intent is written transactionally before delivery; uncertain sends are reconciled. The architecture is implemented locally, while real providers remain unverified.

## Section 8 — MLOps / LLMOps/ Lifecycle Management

Git versions code; migrations version schema; requirement/evidence/quote records carry business versions; model calls record provider/model/prompt metadata when available. Reproducibility uses locked source records, fixture manifests, commands and machine-readable results. The configured runtime model must pass structured-output, grounding, authority and regression checks before release. Rollback returns code to a tested revision and restores a coordinated database/document/mailbox backup. Operational records never trigger training. K2 SFT/DPO is later capstone work.

## Section 9 — Monitoring and Evaluation

Monitor API health, case/action failures, waiting/needs-buyer state, outbox depth, uncertain sends, duplicate events, processing latency, throughput, memory, database size, model latency/usage/cost when configured, evidence freshness, missing values, mandatory-gate errors and unsupported recommendations. Separate system processing time from supplier waiting time. Thresholds for an external pilot must be frozen before held-out testing; current fixture results are local baselines only.

The four controller variants remain: strong fixed workflow, general tool agent with state/retrieval, full context refresh and the same general agent with ACC. Hold model, tools, evidence, cases and budget constant. Do not run or claim superiority until authentic cases, protocol, model access and budget are ready.

## Section 10 — Security, Privacy and Responsible AI

Controls include case/supplier isolation, restricted quotation/evidence access, no secrets in code, destination/action checks, hard blocks on purchase/award/payment, prompt-injection separation, audit logs, original evidence retention and buyer stop. Missing web evidence or one unanswered email is not a negative supplier judgment. Fairness review checks whether the same buyer-defined requirements and source standards are applied across suppliers. Incidents pause actions, preserve restricted diagnostics, restore or repair state and require retesting before resumption.

## Section 11 — Cost and Resource Estimation

The initial local implementation uses CPU, SQLite and filesystem storage; the measured structured replay made zero model calls. Future costs include model/API tokens, permitted search, document/OCR, mailbox and hosting. The Master Proposal records a proposed non-labour ceiling of USD 400: USD 200 model/API, USD 100 search/documents, USD 60 hosting/storage and USD 40 contingency. This is a planning ceiling, not authorization, a vendor quotation or proof the study will fit. Human resources include the student/project lead, faculty review and independent data-label reviewers.

# Saqr architecture in plain language

## Mental model

```text
Buyer request
  → five specialist sourcing roles
  → one durable sourcing case
  → evidence and current state
  → language/model capabilities when needed
  → ACC when context needs intervention
  → deterministic authority and commercial controls
  → controlled actions
  → decision-ready or explicitly incomplete package
  → buyer makes the commercial decision
```

## Important modules

### Durable workflow

- **Input:** requests, supplier events, quotations, corrections and authorized actions.
- **Output:** current case state, stable event/action records, decisions and recoverable waiting work.
- **Failure:** process exit, duplicate event or uncertain send.
- **Handling:** SQLite persistence, idempotency keys, transactional outbox and reconcile-before-retry.
- **Demo:** load the replay, restart the API, reopen the same case, then run `saqr-worker --once`.

### Evidence record

- **Input:** a claim, original passage, source, supplier, scope, time, validity and version.
- **Output:** an inspectable claim that stays distinct as supplier-stated, supported, contradicted, superseded or unresolved.
- **Failure:** stale, conflicting or missing support.
- **Handling:** preserve the record, show its status, block silent confirmation, and ask for retrieval or clarification.
- **Demo:** open Supplier A's lead-time claim and compare its first statement with the later MOQ condition.

### Adaptive Context Controller

The ACC is a bounded traffic controller. It does not perform sourcing or grant authority. The builder assembles current evidence, assessment detects a specific context defect, and the controller chooses exactly one response: continue, retrieve/re-ground, reconstruct, revise, clarify, escalate or stop. The workflow still checks versions, mandate and limits before acting.

### Model Service

Agents call one replaceable interface when language reasoning is needed. Provider credentials and protocol code stay under `model_service/`. The default fails honestly when no runtime model is configured. Commercial arithmetic, mandatory gates and permissions remain deterministic. K2 is a preferred candidate family; it is not claimed as the active runtime model.

## Five role handoffs

| Role | Receives | Produces | Authority limit |
|---|---|---|---|
| Sourcing Brief Agent | Buyer request and documents | Structured requirements and unknowns | Cannot change the buyer request. |
| Market Research Agent | Brief and permitted sources | Candidate suppliers and source records | Cannot treat discovery as qualification. |
| Qualification Agent | Requirements and evidence | Gate results and qualified/unknown state | Cannot turn unknown into pass. |
| Outreach & Negotiation Agent | Authorized mandate and supplier thread | RFQs, clarifications and bounded revisions | Cannot commit, purchase or exceed limits. |
| Commercial Comparison Agent | Current requirements, quotes and evidence | Comparable table and recommendation/incomplete package | Cannot let price override a mandatory gate or make the award. |

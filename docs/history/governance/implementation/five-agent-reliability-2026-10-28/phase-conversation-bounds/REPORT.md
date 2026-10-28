# Finite conversation profile implementation

The IFM/K2 provider now advertises a finite conversation envelope of 32,768 output tokens, 120 seconds and low reasoning effort through the existing AccountedModelService. The conversation builder applies the profile to the final request after optional title metadata and before readiness. Current prompt versions are goal-first Brief advisory v5 and generic advisory v6, including their exact title derivatives.

## What changed

Three application sources changed. Provider-family selection remains private to the provider; the shared service returns a defensive capability copy for live supported providers only. Workflows use that profile without inspecting model IDs. Readiness, provider-data permission, deterministic request pricing, atomic money reservation and shared runtime capacity receive the same complete request. Other providers and replay retain their original generic 1,024/35 and goal-first Brief 4,096/120 limits. Preparation v6, Research intake v3, research draft/review and other task construction remain unchanged.

Exact prior Brief advisory v4 JSON, Brief v3 records and generic v5 JSON routes remain supported with their original envelopes. Strict substantive schema, exact citation IDs, duplicate/unknown-ID rejection, native Brief patch provenance, buyer confirmation, current permissions and late-publication guards remain intact. Optional generic display-title fallback remains separate from substantive validation.

## Audit and tests

The new focused module exercises all four advisory roles in legacy and goal-first cases, exact readiness/permission/budget/capacity envelopes, provider and replay isolation, retained predecessor syntax, preflight denials and the real atomic admission race after message creation. Responses with 5,000 reported output units pass the newly bounded path. Output-limit, malformed and invalid-citation failures retain their immutable usage receipt and saved failed message; a repeated request key returns the saved result without dispatch.

Known length and validation-failure usage settles once using the configured exact input/output rates. Missing usage remains unknown and conservatively held. This verifies the existing accounting path; no settlement or recovery code changed. Configured-rate accounting does not assert an observed provider invoice or actual bill. No historical hold, reservation, cost or usage was reclassified.

The first combined focused run had one test-fixture error: a spy tried to start a second SQLite write transaction while the conversation creation transaction held BEGIN IMMEDIATE. The corrected test changes capacity at AccountedModelService.complete after the first transaction commits, which is the real admission race. It proves the atomic budget reservation rolls back and no transport occurs. Application source did not change to address that test error. Exact final results are recorded in CHECKS.json and the preserved logs; the parent owns full-suite and local activation evidence.

## Custody and remaining work

Nine predecessors are preserved byte-for-byte under before/. BEFORE.json, AFTER.json and CHANGE.patch bind ten final paths (three application files, six adjusted tests and one new 55-case test module). Active scoped whitespace and Python parsing checks pass. The source and test ownership is released to the parent.

No native state, provider request, allowance, approval, restart, acquisition, message, purchase, sharing, deployment, canonical proposal, brand or lock changed in this phase. No automatic retry was added. The larger finite envelope is not a completion guarantee. The parent must integrate synchronized current guides, run the final full repository checks, then perform any separately controlled local activation and explicit native walkthrough within its recorded finite authorization. Historical failures remain visible and exact.

# Saqr working rules

## Product authority

This repository is the active source for **Saqr — Autonomous Sourcing Intelligence**.

The formal research title remains **Autonomous Supply Market Research and Commercial Sourcing**. Saqr is the whole product. The five specialist roles remain. Their current names are Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent.

The current locked proposal is `docs/reference/SAQR_MASTER_PROPOSAL_V1_8_2026-10-18.md`. Its SHA-256 is recorded in `docs/governance/reference-v1.8/SOURCE_LOCK.json`. The brand authority is `brand/BRAND_LOCK.json`.

## Explicit approval before change

Obtain the user's explicit approval before changing the Saqr idea, proposal, scope, research questions, methods, assessments, product behavior, architecture, code, design, branding, navigation, exports or governance.

Before applying a change:

1. Show the conceptual before/after and a concrete wording, design, behavior or code diff.
2. List every affected representation and distinguish required synchronization from optional work.
3. Preserve the previous version and wait for explicit approval of that bounded change.
4. Apply only the approved change. Report any newly discovered change instead of silently bundling it.
5. Verify the final diff against the approval and record the approved scope and exclusions.

Read-only inspection and separate review artifacts may proceed without changing the product.

## Coding behavior

Keep implementation lean, explicit and boring.

1. Solve only the approved current requirement and reuse existing code first.
2. Make the smallest safe change. Do not add layers, services, routers, factories or frameworks unless required, baring in mind to keep it scalable without naive hardcoding.
3. Keep business logic deterministic where possible. Use a model only for language or reasoning work.
4. Keep K2 behind `model_service`; do not spread provider-specific logic through the application.
5. Do not build future-phase features. Leave a clean interface instead of unused infrastructure.
6. Add focused tests for changed behavior. Do not refactor unrelated working code.
7. Keep code and labels readable for a non-specialist without weakening the implementation.
8. List future improvements separately and do not implement them without approval.
9. Save important context wisely

Before coding, inspect the relevant files and state what exists and the smallest planned change.

## Interface copy

Put routine explanations in subtle contextual help available on hover and keyboard focus. Keep the main screen concise. Errors, required decisions and current state remain visible.

## Product boundaries

- Preserve one durable sourcing case, evidence and current state, five specialist roles, the shared Model Service, ACC interventions when needed, deterministic commercial controls, controlled actions and buyer authority.
- K2 is the preferred candidate model family behind the replaceable Model Service. One validated runtime model is the initial implementation. More complex model routing is future work only when measured need justifies it.
- SFT, DPO, LoRA, model specialization and learned ACC remain later capstone work.
- Phone and tablet layout work is deferred until the user explicitly reopens it. The current product target is desktop.
- Never commit `.env`, API keys, SQLite databases, mailbox contents or other runtime data.

## Required verification

Run the focused changed tests plus these repository checks when applicable:

```bash
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Passing checks do not establish production readiness, research results, live supplier authority or faculty approval.

# Saqr Settings and technical studio — review proposal

**Status:** Superseded exploratory design sketch. The [authority surfacing audit](AUTHORITY_SURFACING_AUDIT.md) and [proposed change set](AUTHORITY_UI_CHANGESET.md) now lead this work. No product change is approved or implemented by this file.
**Prepared:** 7 October 2026
**Reviewed product baseline:** `b556242` (`codex/saqr-approved-capabilities`).
**Source authority:** `docs/reference/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md`, `docs/implementation-status.md`, `config/current-scope.json`, `brand/BRAND_LOCK.json`, and the current web/API code.
**Review companion:** `preview.html` is an interactive, illustrative desktop preview. It never reads or changes the runtime database or browser preferences.

## Decision in one sentence

Add **Settings** for the person using Saqr and a separate, **read-only Technical studio** for an authorized operator/professor walkthrough. Keep technical inspection distinct from privilege: the current app has no account or role enforcement, so the studio must not contain operational admin actions or secrets.

## Conceptual before → after

| Area | Current product | Proposed product behavior |
|---|---|---|
| Navigation | Sourcing desk, new request, saved cases, and a small Appearance disclosure. | Keep those routes; add first-class **Settings** and **Technical studio** destinations in the desktop sidebar. Case links, browser Back, and unsaved-edit protection still work. |
| Personal preferences | Visual grammar and Light/Dark are saved; reduced motion and Mira/Rami are saved but sit inside a case. | One Settings page gathers these existing preferences, adds readable text scale and startup destination, explains where each preference is saved, and offers a scoped reset of browser preferences only. |
| Connection understanding | Footer and health response expose a brief model/mailbox state. | Settings presents plain-language live capability status from existing health/config data: model available or unavailable, sandbox mailbox, external actions disabled, local case storage. No credential inputs. |
| Technical explanation | Implementation records, traces, source files and evaluations are scattered. | Technical studio presents architecture, five role responsibilities, a selected recorded case trace, model/control boundaries, evaluation ledger, operations and limits, and links to controlled source artifacts. Every claim carries a status and source. |
| Admin authority | No login, account roles, or protected admin API. The recovery endpoint is currently unauthenticated. | Technical studio is **inspection only** in this release. It is described as a technical view, not a protected admin console. Actual operator controls, authentication and role/case access require a separately reviewed change. |

## Proposed user Settings: exact controls and behavior

1. **Appearance.** Existing `Precision / Editorial / Command` and `Light / Dark` controls move from the sidebar disclosure into Settings. They keep the existing `saqr.visualProfile` key and immediate application. The sidebar can show a compact Settings entry rather than duplicate controls.
2. **Comfort and presence.** Existing `Reduce motion` and `Mira / Rami` choices become reachable without opening a case. Keep `saqr.reducedMotion` and `saqr.assistantAppearance`; a case may retain a contextual shortcut that opens the corresponding Settings section. Add a three-step text size choice (`Standard / Large / Larger`) with one new browser-local key. This adjusts user-facing reading text, not evidence values or table arithmetic.
3. **Start here.** Choose `Recorded cases` (default) or `Last opened case` (only if that case still exists). Store the mode and last opened case ID together under one new browser-local key. An absent or deleted case falls back to Recorded cases. The labelled regional scenario remains a deliberate action, never an automatic substitute for recorded data.
4. **Data and authority.** Read-only explanation of local case storage, browser-local preferences, buyer approval boundaries, and what reset actually removes. A `Reset my display preferences` button clears only the five preference keys above, after a confirmation naming them. It does **not** delete cases, quotations, evidence, audit history, or supplier messages.
5. **Connections.** Read-only status from the existing health endpoint and current scope. Show `Unavailable` rather than a fabricated connection when health fails. No search-provider, mailbox, model, or secrets editor in user Settings.

No account/profile, password, billing, notification, supplier-send, model-routing or training toggle is proposed: the corresponding identity, delivery or authorization systems do not exist. This is a complete settings experience for the currently implemented desktop product, not decorative controls for future features.

## Proposed Technical studio: exact structure

The studio is visible as a desktop destination titled **Technical studio** with a persistent **Local prototype / read-only** label. It has four panels:

| Panel | What a professor can inspect | Data/source and truth label |
|---|---|---|
| **System map** | One durable sourcing case; five specialist roles; evidence/current state; Model Service (K2 candidate behind the boundary); ACC assessment and interventions; deterministic gates; sandboxed actions; buyer authority. | Controlled proposal plus implementation map. Mark each node `Implemented locally`, `Limited/replay`, or `Planned` as appropriate. Five roles are logical responsibilities, not five independent models or servers. |
| **Case trace** | Select a recorded case; follow requirement version → evidence/quotation passage → role/action/event → ACC intervention where present → comparison and buyer decision. Include IDs/timestamps, source drawer links, and empty states. | Existing case API, persisted records and source links. Never infer an ACC intervention or model call when the selected case has none. Development fixtures retain their explicit label. No cross-case data dump. |
| **Research ledger** | Four ACC variants, held-constant factors, evidence required before execution; NLP fixture results and limitations; chronological knowledge reuse protocol; system replay evidence. Distinguish the three assessed contributions and later capstone. | Evaluation manifests/results, implementation status and Master Proposal. `Protocol prepared`, `Fixture run`, `Authentic evaluation pending`, and `Later capstone` are separate states. No invented scores or faculty approval. |
| **Operations and limits** | Runtime health, local SQLite/sandbox boundary, action/outbox/recovery explanation, model-call provenance where available, error/recovery records, release gates and unresolved dependencies. | Existing health/case records and runbook. Links to artifacts; no secrets, raw confidential exports, recovery trigger, deployment switch or sender configuration. |

**Professor walkthrough:** a five-step guided reading route inside these panels: (1) business request and buyer authority, (2) role and state architecture, (3) one real recorded trace or explicitly labelled replay, (4) controller and baselines, (5) operational evidence and gaps. It changes presentation only; it does not run an experiment or trigger an external action.

## Access boundary and implementation decision

The word *admin* normally means privileged control. Saqr has no authentication or role/case access today, and `/api/recovery/run` is a mutation endpoint. A hidden link or client-side `isAdmin` flag would not protect it. This proposal therefore implements the requested technical experience as a **read-only local studio** and does not claim it is secure for multi-user deployment. A real admin console would need identity, server-enforced roles and case permissions, endpoint authorization (including recovery), audit of access, secret management, and controlled deployment; that is a distinct, reviewable phase.

The local studio should avoid a new unrestricted technical-data endpoint. Reuse current read APIs and controlled static metadata first. If a read-only projection is genuinely needed for a selected case, it must return only that case's authorized trace and redact secrets/sensitive payloads; it cannot be exposed as `admin` security until server-side access control exists.

## Required synchronization if approved

| Representation | Required change |
|---|---|
| `web/src/index.html`, `web/src/app.js`, `web/src/styles.css` and focused web modules | Navigation, route/history behavior, Settings controls, Technical studio panels, empty/error states and desktop layout. Preserve Saqr visual tokens and brand lock. |
| `web/src/api.js` and backend API **only if existing read models cannot provide the selected-case trace** | Narrow, read-only projection with no secrets and no cross-case list of technical payloads. No mutation or privileged admin claim. |
| `web` tests and, only if API changes, `backend` tests | Preference persistence/fallback/reset, navigation, no fabricated technical states, case trace scope, read-only behavior. |
| `docs/implementation-status.md`, `docs/runbook.md` if UI or operations wording changes | Describe actual implementation and limits. |
| Governance implementation record | Save approval text, exclusions, baseline commit, final diff and checks. |

**No required change:** locked Master Proposal, research question, role names, K2 boundary, supplier workflows, commercial rules, evaluation protocols/results, brand assets, assessment PDFs, or the archived StudyBook source. A professor presentation/export is optional later work, not part of this change.

## Acceptance checks

1. Existing appearance, motion and Mira/Rami choices survive upgrade under their existing storage keys; Settings displays their current values and works without a case.
2. New text scale and startup choice persist; missing/deleted last case falls back; regional scenario is always explicitly labelled and never auto-opens as live work.
3. Browser Back, direct settings/studio links, case navigation, and unsaved-edit warning remain correct. Keyboard focus and labels are usable on desktop. No phone/tablet redesign is bundled.
4. Every Technical studio claim maps to a source and an accurate current status. A case without intervention/model data shows `None recorded`; health failure shows `Unavailable`. No secret, mailbox content or cross-case confidential payload is exposed through the studio.
5. The studio has no write operations. Run focused tests, `backend: uv run pytest` if touched, and `web: npm run check && npm test && npm run build`; inspect desktop states in a browser. Verify the final diff against approved scope and the locked proposal/brand hashes.

## Exclusions requiring a new approval

Account creation, sign-in, user management, real role-based admin powers, recovery execution, live source/mailbox configuration, supplier dispatch, production monitoring, training controls, faculty submission claims, new evaluation results, mobile/tablet work, and any change to the locked project idea or official proposal.

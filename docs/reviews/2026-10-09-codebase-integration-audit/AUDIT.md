# Saqr integration audit — 9 October 2026

**Result: the app is not fully connected.** The existing tests pass, but the audit found 13 defects or misleading integrations. Several can affect decisions or expose information; the different Settings appearance is only one part of the problem.

This is a separate review artifact. No product code, settings, user cases, source of truth, branding or exports were changed for this audit. The checkout already contained substantial earlier work; the audit baseline preserves its state rather than treating every existing Git change as an audit edit.

## 1. What needs attention

P1 means fix before relying on the affected behavior in a real pilot. P2 means a material integration or experience defect. These priorities describe demonstrated failure paths, not incidents known to have happened to real users.

| ID | Priority | What the user expects | What actually happens | Evidence |
|---|---|---|---|---|
| A | P1 | Case permissions apply wherever evidence appears. | The reusable-knowledge endpoint returns evidence from a case the same user cannot open. | Authenticated API probe |
| B | P1 | A saved answer becomes information the agents can use. | The question closes, but its answer stays only in the audit log and is absent from agent context. | API + context probe |
| C | P1 | Different companies remain different companies. | Distinct Arabic names collapse into one supplier. Same-name companies with different websites also merge silently. | Two storage probes |
| D | P1 | Correct commercial arithmetic is accepted. | A correct VAT-inclusive grand total is compared with the before-tax amount and flagged inconsistent. | Commercial calculation probe |
| E | P1 | An “active” configuration describes the rules actually running. | Activation changes a stored record; the runtime still uses environment/file configuration, including after restart. | Activation + restart probe |
| F | P2 | Command shows work started directly from an agent screen. | Independent research can be running while Command reports “not started” and the research filter excludes it. | Research + portfolio probe; UI/source inspection |
| G | P1 | “Qualified” means qualified against the current brief. | The supplier portfolio keeps the previous qualification after the brief changes, without a stale warning. | Changed-brief probe |
| H | P2 | Appearance shortcuts and Settings share the same saved choice. | Companion and motion shortcuts write only local state; the server preference can overwrite them on reload. | Event-handler and hydration trace |
| I | P2 | Settings follows the selected app appearance. | Settings owns a separate visual style instead of inheriting the Precision/Editorial/Command profile. | CSS trace + desktop screenshots |
| J | P2 | Qualification can do its own job independently. | “Check supplier conditions” invokes commercial comparison, requiring comparison authority and producing a decision package. | UI/API trace + authority probe |
| K | P2 | Settings shows the case’s model activity completely. | Its Model calls ledger omits research model calls, which live in a separate activity table. | Research + system-record probe |
| L | P2 | Writing assistance uses a controlled amount of context. | Narrative generation includes all retained evidence and quotation history, with no aggregate input ceiling. | 226,652-character fixture prompt accepted |
| M | P2 | Source library identifies the current locked proposal accurately. | The heading is hardcoded to v1.1 while the current definition points to v1.3. The browser also showed older v1.2 metadata. | Source trace + browser screenshot |

## 2. Findings and smallest repair directions

### A. Reused evidence bypasses source-case permissions

**Trigger:** a buyer can access one case, but another case has reusable evidence in the same category and jurisdiction. Reading that second case returns 403. Reading the first case’s knowledge endpoint returns the second case’s supplier name, source case ID, passage and value. The knowledge portfolio correctly excludes it, so two surfaces enforce different rules.

**Cause:** [reuse.py](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/evidence/reuse.py:16>) queries the database directly and never checks the scoped repository’s permitted source cases. [The API route](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/api/app.py:1211>) passes a scoped repository, but that scope is bypassed inside the query.

**Before → after:** a reusable label alone exposes a source observation → reusable candidates also satisfy the approved access boundary. If organizational sharing beyond case grants is intended, it needs an explicit permission rule; it should not be inferred from this bypass.

**Acceptance:** the demonstrated principal receives no ungranted source evidence; permitted reuse still works; case knowledge, portfolio knowledge and research reuse agree. Receipt: `ungranted_reusable_evidence`.

### B. Saving an answer closes the question without conveying the answer

**Trigger:** answer “14 May 2027” to a saved delivery-date question. The API returns 200 and the question is resolved. The answer remains in the audit event, but it does not appear in `build_current_context` and does not update the requirement version.

**Cause:** [resolve_question](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:1639>) saves the answer only in the audit log. [Context construction](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/context/builder.py:10>) includes requirements and open questions, excluding resolved answers. Closing a blocker can therefore resume work without the fact needed to resolve it.

**Before → after:** closed question with an answer hidden from working context → a durable answer linked to its question, available to the relevant agent. When the answer changes a purchasing requirement, present the concrete requirement change for buyer confirmation and version it. Do not silently convert arbitrary prose into approved criteria.

**Acceptance:** answering the date question supplies that date to the next relevant action; approved requirement changes invalidate dependent results; an audit trail remains. Receipt: `buyer_answer_context`.

### C. Supplier identity can collapse distinct companies

**Trigger:** add `شركة النور` and `شركة الأمل`, each with a different website. Both return the same supplier ID. Add two “Atlas Events” records with different websites: the second again returns the first ID and its website is discarded.

**Cause:** [normalize_identity](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:46>) removes everything except ASCII letters and digits. [add_supplier](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:1061>) treats a normalized-name collision as an established match. Offers and evidence can consequently attach to the wrong company.

**Before → after:** automatic merge on name key → Unicode-safe identity and explicit handling of ambiguous matches. Reuse an established identity when justified; preserve distinct companies when the supporting details conflict. Existing IDs and evidence need preservation, not a blind bulk re-key.

**Acceptance:** the two Arabic companies remain separate; conflicting same-name websites are not silently discarded; genuine repeated additions remain idempotent. Receipts: `distinct_arabic_suppliers`, `ambiguous_same_name_suppliers`.

### D. The commercial check assumes every grand total is before tax

**Trigger:** an AED offer states subtotal 100, VAT 5%, grand total including VAT 105. Saqr calculates payable 105.00 correctly, but also reports `grand_total_mismatch` because it compares 105 with 100. That adds an incorrect reason for HOLD; the probe does not establish that every other commercial condition is complete.

**Cause:** [analyse_offer](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/agents/commercial_analysis.py:98>) reconciles the grand total before calculating tax. [CommercialOffer](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/contracts/commercial.py:124>) has no explicit total-basis field. [Portfolio wording](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/portfolio.js:83>) also labels every commercial quoted total “before tax.”

**Before → after:** universal before-tax interpretation → retain whether the source total includes tax, excludes it, or leaves the basis unknown; reconcile against the matching amount. Unknown bases should stay unresolved.

**Acceptance:** both before-tax offers such as the supplied HPP benchmark and explicitly VAT-inclusive offers reconcile correctly. Extraction, contract, arithmetic, portfolio wording and tests must agree. Receipt: `tax_inclusive_grand_total`.

### E. Activated configuration is recorded policy, not effective runtime configuration

**Trigger:** activate a configuration with a 15-minute session and a changed category. Settings records both. The fixture runtime still uses 60-minute sessions and its original category, even when the app is recreated against the same database.

**Cause:** [configuration activation](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/controls/settings.py:209>) updates database statuses. Session settings come from [AuthSettings](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/controls/identity.py:59>); operating scope comes from a separate runtime file. The validation warning suggests a restart will apply session changes, but there is no code connecting the recorded version to runtime configuration. [Settings overview](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/settings-center.js:64>) nevertheless calls it an “Effective operating boundary.”

**Before → after:** one ambiguous “active” state → show the actual running values and distinguish approved policy from applied runtime configuration. Wiring policy fields into runtime requires a bounded, explicit design decision for each supported field. Simply broadening the locked category or enabling providers would exceed this repair.

**Acceptance:** a user can tell exactly which values apply now; unsupported changes cannot appear applied; session changes have verified semantics; release gates remain intact. Retention is already described as recorded policy and should not be turned into automatic deletion as part of this fix. Receipt: `active_config_runtime`.

### F. Command misses independent specialist activity

**Trigger:** start research directly. The research record says running; the case portfolio says not started and the research-stage filter matches zero cases.

**Cause:** [recordedAgentStep](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/cases/desk.js:305>) reads only the end-to-end case run. [Portfolio stage filtering](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:419>) also uses that run, while standalone research and commercial analysis have separate durable records.

**Before → after:** Command reports only flow activity → Command includes actual independent specialist activity, with honest running/waiting/completed states based on existing records and worker leases. A completed analysis must not be represented as a currently running agent.

**Acceptance:** independently started research is visible and filterable; completed work remains distinguishable from active work; stopped, expired and changed-input states agree across screens. Receipt: `standalone_research_command`.

### G. The supplier portfolio can show an obsolete qualification

**Trigger:** qualify a supplier with five-day delivery against a ten-day maximum, then change the maximum to three days. The decision package is correctly marked stale. The portfolio still says “qualified” and supplies no stale marker.

**Cause:** [portfolio_suppliers](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:517>) returns the persisted status without comparing its basis to the current brief; [the card](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/portfolio.js:82>) presents it as case qualification. The dedicated agent screen already handles stale results more carefully.

**Before → after:** previous qualification presented as current → show that it needs checking again, preserving the historical assessment and its basis.

**Acceptance:** brief or relevant evidence changes remove any implication of current qualification across all surfaces; refreshing the deterministic assessment restores a current result. Receipt: `stale_portfolio_qualification`.

### H. Shortcut preferences and Settings use different save paths

**Cause:** [the companion shortcut](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/app.js:1053>) writes local state/storage; [the motion shortcut](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/app.js:1092>) does likewise. [Settings saving](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/app.js:160>) calls the preferences API, and hydration re-applies the server’s choices. A shortcut change can therefore disappear on reload or disagree with Settings.

**Before → after:** separate local and server choices → one shared saved-preference operation, reused by both entry points. The existing Settings function assumes Settings-specific DOM, so it needs a small shared save operation rather than being called blindly from other screens.

**Acceptance:** both entry points agree immediately and after reload; failed saves clearly retain the previous choice; focus and unfinished edits are preserved. Verified by code trace; no personal preference was changed during this audit.

### I. Settings has its own visual style

**Cause:** [settings-v2 styles](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/styles.css:6941>) define separate colors, typography and spacing. [Its main heading](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/styles.css:7009>) stays a fixed serif style. There are no visual-profile selectors connecting this screen to the Precision/Editorial/Command choice. Dark mode and reduced motion are connected; text scale affects the main content through zoom but not all fixed-size sidebar text.

**Before → after:** disconnected visual defaults → inherit the shared appearance, typography, reading and spacing tokens, with settings-specific navigation where useful. This does not require a new navigation concept or identical page layouts.

**Acceptance:** all three desktop profiles, light/dark mode, reading sizes and motion choices work consistently; controls stay compact and legible; long settings content does not stretch unnecessarily. Evidence: [Settings screenshot](settings-appearance.png), [Command screenshot](command-appearance.png).

### J. Standalone Qualification calls commercial comparison

**Cause:** [the qualify handler](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/app.js:791>) calls `api.compare`. [compare_case](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/workflows/case_flow.py:587>) requires `compare_offers` authority and creates a decision package. A buyer trying to check supplier fit can be rejected because commercial comparison is outside the mandate, even though the advertised task is qualification.

**Before → after:** the qualification button invokes another specialist’s complete operation → reuse the existing deterministic gates for a focused qualification action. Keep commercial comparison’s separate mandate checks intact.

**Acceptance:** qualification works from current requirements and permitted supplier evidence without granting comparison authority; it does not create a commercial recommendation as a side effect. Receipt: `standalone_qualification`.

### K. Settings omits research model calls

**Trigger:** execute one research planning call. The research action ledger contains the model action; Settings’ system-record `model_calls` list is empty.

**Cause:** [research actions](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/workflows/market_research.py:232>) retain their usage separately. [system_record](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/storage/repository.py:950>) queries only the general `model_calls` table. Research’s own allowance accounting exists; the defect is incomplete central visibility, not proof that research usage is unrecorded.

**Before → after:** apparently complete ledger containing only some calls → a combined read-only view with origin/status/usage clearly identified, or an explicitly limited view linking to the missing research trace. Avoid duplicate accounting.

**Acceptance:** the same call is visible once in the central view and agrees with research usage; estimates and provider-reported usage remain distinct. Receipt: `settings_model_trace`.

### L. Narrative assistance has no aggregate input bound

**Trigger:** a brief-writing request with 20 long synthetic evidence passages produced a 226,652-character prompt, accepted into the model request. This used a replay model, so it incurred no live model charge. Characters are not a token or cost measurement.

**Cause:** [generate_draft](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/workflows/case_flow.py:50>) serializes all retained evidence and quotation history. Individual documents are clipped, but document count and the aggregate context are not bounded. The provider receives the prompt unchanged. The output cap of 2,048 tokens does not bound input size.

**Before → after:** growing case history repeatedly sent for wording → bounded current, task-relevant context with an explicit input ceiling and clear handling when the useful material cannot fit. Preserve sources and unknowns. Reuse the existing Model Service; do not introduce model routing or a new retrieval framework without demonstrated need.

**Acceptance:** large/history-heavy cases stay inside the declared input bound; required facts are not silently lost; usage is attributable; an oversized request is handled before a paid call. Receipt: `narrative_input_allowance`.

### M. Source-library authority labels are inconsistent

**Cause:** [the heading](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/settings-center.js:119>) says “Locked Master Proposal v1.1”; [current metadata](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/settings-definition.js:83>) points to v1.3 and its matching hash. During this audit the browser displayed a v1.2 path/hash even after reload, while direct current asset inspection returned v1.3. The browser/module-delivery discrepancy is observed; its exact cache cause was not isolated. Several manually versioned module URLs remain reused across edits.

**Before → after:** version text duplicated in presentation code → derive the title from the same authority metadata, and verify that the delivered module chain reflects the current version. Do not rewrite historical references to make them appear current.

**Acceptance:** source heading, path, hash, approved lock and browser-delivered metadata agree; a normal reload after release does not retain an older authority definition. Evidence: [Source library screenshot](settings-source-library.png).

## 3. Repair order and synchronization boundaries

These are proposed repair groups, not approved changes or implementation promises. A concrete bounded diff is still required under `AGENTS.md` before applying a product change.

| Order | Bounded repair group | Required representations to synchronize | Excluded / optional work |
|---|---|---|---|
| 1 | A: close the case-access bypass | Reuse query, all reuse callers, scoped-access tests, any inaccurate access documentation | New cross-organization sharing model; expanding access |
| 2 | B/C/D/G: preserve correct facts and decisions | Answer persistence/context and brief review; supplier identity storage/callers; commercial schema/extraction/calculation/labels; qualification basis/portfolio; focused migrations and tests where required | Bulk merging/re-keying real suppliers; invented buyer requirements; awarding suppliers |
| 3 | F/J/K: connect specialist work to the shared case | Backend projections, Command activity/filtering, qualification action, Settings trace, API/UI contracts and focused tests | New orchestration service; treating recorded work as currently executing |
| 4 | E/H/I/M: make Settings truthful and consistent | Supported runtime-policy semantics, preference save paths, shared appearance tokens, authority metadata, desktop browser tests; active specifications only where actual behavior changes | Global navigation redesign; live provider enablement; automatic retention deletion; historical source rewriting |
| 5 | L: bound writing context | Context selection, Model Service request preflight, usage visibility, concise user feedback and focused large-case tests | Model specialization/routing; new retrieval infrastructure; changing research allowances without a separate decision |

The locked proposal already calls for durable facts, independent specialists, access boundaries and controlled cost. Most repairs implement those commitments. Any actual change in product behavior or configuration semantics must be reconciled with the active specification and approval record; this audit does not unlock or amend them.

## 4. Verification and limits

1. **Existing checks passed:** backend `uv run pytest`: 194 tests; frontend `npm run check`, `npm test`: 55 tests; `npm run build`: passed. One backend Starlette/httpx deprecation warning remains. These results show the existing assertions pass; they do not cover the defects above.
2. **Additional scan:** inventory/hash baseline for 163 source, configuration and test files; 64 Python files parsed; all 29 JavaScript/MJS sources syntax-checked. API/UI handler paths and the active specification were traced across settings, case storage, all five specialist surfaces, research, commercial controls, access, model calls, document processing and supporting project UI. This is not a claim that every line was manually audited.
3. **Reproductions:** [11 probe receipts](PROBE_RESULTS.json), generated by [audit_probes.py](audit_probes.py). These deliberately assert the current broken behavior so the findings can be reproduced. They are not desired-behavior regression tests and must not be added unchanged to the normal suite.
4. **Isolation:** probes used temporary fixture databases, replay models and replay search. No user case, mailbox, credentials or live supplier/model service was used. Browser inspection used a temporary tab, now closed; no appearance preferences were changed. Source-byte and lock verification is recorded in [VERIFICATION.json](VERIFICATION.json).
5. **Limits:** no live search/mailbox billing or delivery test, penetration test, load test, exhaustive browser-state matrix, or re-rendering of every binary academic export was performed. A broad scan cannot establish an absence of further bugs.

### Deliberate limits that should not be disguised as defects

- Search has an adapter and an explicit provider/release gate; status display is not a completed self-service connection flow. Live search setup remains unfinished.
- Mailbox delivery is a filesystem sandbox. A typed email address does not connect an account.
- Academic run registration attaches allowlisted existing artifacts; it does not execute experiments. The UI states this boundary.
- SFT, DPO, LoRA, learned ACC and complex model routing remain later work. ACC records intervention decisions; downstream workflow code must perform the relevant action. Neither constitutes measured research success.

**Release judgment:** do not describe the whole app as solid or fully connected yet. Repair the access and decision-integrity failures first, then align activity, Settings and cost controls. The foundation contains useful deterministic controls and recovery checks, but passing 249 tests is insufficient evidence of an integrated product.

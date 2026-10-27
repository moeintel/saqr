# Brief chat and AI setup repair — 27 October 2026

## Result

**Chat creation is implemented and verified. AI end-to-end execution remains incomplete at a provider-recovery boundary.** The first chat message, sent through the normal UI inside Codex, created PR-031 and remained in the Brief conversation. There is no separate Create sourcing brief action or launch form. Optional attachments, example messages, native idempotent case creation, upload settlement and buyer controls remain.

## Completed repairs

1. Traced the original fallback to missing exact case/service/task permission. Used native Moe Data Owner controls for the reviewed synthetic example snapshots only, with one-hour expiry. No blanket, real-case or future-case approval was added.
2. The first accounted attempt returned HTTP 400 / request_format_rejected. Goal-first Brief preparation and advisory conversation now use the existing bounded streamed IFM transport with complete strict local JSON/schema validation. Legacy/generic wire shapes remain unchanged. The shared Model Service still owns permissions, capacity, usage and costs.
3. A subsequent HTTP 200 returned a proposal, but the native confirmation guard refused two invalid case-as-evidence references. The model-facing Brief rule now requires source_evidence_id=null; exact goal/document/statement provenance stays in Fact.sources. Unknown date/budget instructions remain action-specific. The rejected proposal and failed confirmation were preserved, not silently repaired or confirmed.
4. Corrected the user-rejected entry design: first-message chat composer with Send, optional Attach and concrete message examples. Enter sends; Shift+Enter adds a newline, retaining the shared IME, repeat, busy and validity guards. Saved cases keep the conversation and docked composer, with grouped brief/control cards alongside. Fixed a stylesheet comment and compact-desktop overflow found during rendered review. Prior entry sources are preserved under before-chat-entry/.
5. Completed two controlled local source reloads, with restricted SQLite/runtime backups, all three real prior-owner exit proofs, reviewed source pins and unchanged operating configuration 12. API, research and retrieval services remain running on loopback. No migration or live-action activation occurred.

## Actual provider trial

| Attempt | Observed outcome | Disposition |
|---|---|---|
| model_73f2c50ea37345ec · PR-029 | Terminal HTTP 400 / request_format_rejected; no usage totals | Retained exact receipt. Following actual owner exit, same-case supported completion evidence released execution capacity only. Unknown usage and the budget row were preserved. Obsolete permission was revoked. |
| model_a65f4f4ae6a24fc4 · PR-030 | HTTP 200 / stop; 1,787 input and 2,843 output units | Proposal saved for review; buyer confirmation refused invalid evidence pointers. Earlier output/history remain. Known usage is retained, including the owner-exit lifecycle status. |
| model_b4d3d2a3ee74436b · PR-030 | HTTP 200, timed out while generating reasoning at 35.014 seconds; no final answer or usage totals | No proposal accepted. Exact receipt, unknown usage, budget hold and uncertain execution capacity remain. No retry or another model request followed. |

The second source contract is verified offline but has not yet completed a successful actual-provider run. No Brief advisory conversation reply has been validated in this run. PR-031 verifies chat-based creation and persistence; its preparation was blocked locally while dispatch was held, so it added no model attempt. No requirement set was confirmed and no sourcing action was executed.

## Current operating state and blocker

Native dispatch is **draining, version 68**, deliberately held for the uncertain third attempt. Configuration **12** is unchanged. All collection/public-read/discovery, supplier mailbox/external-action, purchase, private-sharing and deployment exclusions remain. The original budget rows remain byte-for-byte equal to the pre-task snapshot; unknown totals were never replaced with zero.

IFM completion request `c1dc8c15-3b10-4ac5-b6f3-9ac35baad767` / response `chatcmpl-c1dc8c15-3b10-4ac5-b6f3-9ac35baad767` needs exact completion evidence. Three authenticated GET status/usage routes returned 404. The user completed sign-in to the existing IFM account inside Codex. Read-only inspection of the authenticated Dashboard, Settings and API Keys views found aggregate usage and credential-management controls, with no request-level completion or usage record exposed. No key, account setting, credential or permission was changed. Aggregate totals cannot be assigned to this exact request. Time passing, stopping a local process or an expired lease cannot prove remote completion.

The 15:54 UAE follow-up audit confirmed draining version 68, unchanged operating configuration 12, the same three actual repair requests and one uncertain operation, all live gates disabled, three original services alive, and all 231 original budget rows exact. No completion evidence was fabricated, capacity released, service restarted or new model request dispatched. The authenticated dashboard proof stays in the restricted private recovery folder; the corrected Brief entry remains open inside Codex.

After provider evidence is available, use the existing owner-exit/native recovery path without clearing unknown usage, review the current source/task permission, then resume the bounded PR-031 preparation → exact buyer confirmation → advisory conversation walkthrough. At most three further actual requests remain in this task’s six-request envelope. Do not replay the uncertain request or reopen dispatch without the required evidence and native checks.

Provider follow-up draft (not sent): “Please confirm whether request c1dc8c15-3b10-4ac5-b6f3-9ac35baad767, response chatcmpl-c1dc8c15-3b10-4ac5-b6f3-9ac35baad767, has terminated. Our client received HTTP 200 and timed out during reasoning at 2026-10-27 11:15:10 UTC without final output or usage. Please provide its final state and any recorded token/cost totals, explicitly distinguishing unavailable totals from zero.”

## Verification

- **2,046 backend tests passed** (full run exit 0; collection count recorded), with three existing dependency/runtime warnings. The earlier full run also passed; 101 initial focused and 85 contract/workflow focused checks passed.
- **747 web tests passed**, syntax checks and build passed. Eighteen focused entry/workspace checks passed; the final documentation publication checks passed all 23 cases. Historical audit tests use the exact preserved pre-repair provider bytes; current behavior tests still read the current source. Original locks were not rewritten.
- All **nine protected authority files** remain exact. No Master/proposal/brand/style lock, PDF/export or course-map source was changed.
- Native UI creation was exercised through **Send**, with the actual first message retained in PR-031. Entry and saved chat have no open dialog, no horizontal overflow, and the composer remains inside the Codex desktop viewport. The routine case tools remain inline and buyer confirmation remains explicit.
- `VERIFICATION.json`, `SOURCE-SHA256.json`, `APPROVED-SCOPE.diff`, before/ and logs/ provide the review trail. Private database, environment and runtime backups remain outside the repository.

These are software/functional checks. They do not establish independent extraction/relevance quality, supplier qualification, research completion, production readiness or faculty approval. The user’s real external-auditor case was not edited by this work.

## Provider material reviewed

[IFM API quickstart](https://docs.ifm.ai/docs/quickstart.md), [limits](https://docs.ifm.ai/docs/limits.md), [structured output](https://docs.ifm.ai/docs/structured-output.md), and the [privacy policy linked by IFM](https://mbzuai.ac.ae/privacy-policy). No confidential-data suitability or DPA was inferred. Only authored synthetic request/context reached the model service; recovery evidence remained local.

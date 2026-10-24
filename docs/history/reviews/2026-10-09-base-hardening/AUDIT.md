# Saqr base audit and fixes — 9 October 2026

**Verdict: a materially stronger local prototype. Real purchasing readiness is still unproven.** The earlier “all okay” conclusion was too strong. Passing tests missed failures that could select the wrong supplier, rely on outdated evidence, or erase a buyer’s edits. Those defects were reproduced and repaired. Adding more agents or changing models would not have repaired them.

## What the buyer should understand

Saqr keeps one purchasing case. The five agents work on that case; they do not each need a document-upload screen. Language models propose interpretations and wording. Explicit rules check amounts, requirements, sources and buyer authority. The buyer decides whether to proceed.

| Agent | Its job | How it currently works | What is actually proven |
| --- | --- | --- | --- |
| Sourcing Brief | Establish what the buyer needs | Proposes requirements from the purchasing description; buyer confirms a saved requirement version and answers missing questions | Versioning and correction work. Open buyer questions now block a ready recommendation. The saved original narrative can predate corrected requirements; the confirmed requirement version governs checks. |
| Market Research | Find and retain possible suppliers | Saves the query, source status and candidate records for the case; candidates still need evidence | The UI honestly reports that the search source is disconnected. It does not prove live supplier discovery. |
| Qualification | Check mandatory requirements | Reads current supplier evidence and quotation facts; evaluates each condition as pass, fail or unknown | False and uncertain answers cannot become confirmation. Earlier results disappear from the current assessment until rechecked. |
| Outreach & Negotiation | Ask for missing information and manage replies | Uses saved case authority, drafts, local mailbox records and controlled sends | Local sandbox controls and recovery are tested. No external supplier connection was exercised. An unread reply now blocks reliance on that supplier’s quotation. |
| Commercial Intelligence | Understand the offer and support a commercial decision | Extracts a proposed structured offer with sources; buyer reviews it; deterministic calculations and completeness checks govern comparison | Synthetic model responses, table extraction, source validation, arithmetic and HOLD behavior are tested. Live configured K2 extraction accuracy remains unmeasured. |

## Repaired backend defects

| Severity | Before | After and buyer value | Evidence |
| --- | --- | --- | --- |
| High | Nonempty text such as `false` or `unconfirmed` counted as a required yes | Only an explicit boolean or yes/no answer establishes confirmation; uncertainty remains unknown | `test_commercial_controls.py` |
| High | Evidence inserted within the same second could be read in the wrong order and an older yes override a newer no | Deterministic timestamp plus insertion-order reads retain the latest evidence | `test_decision_hardening.py`; `ADDITIONAL_REPRODUCTION.json` |
| High | A case could be ready despite an open buyer question or an unread supplier withdrawal | Buyer questions block readiness; unread replies block the affected quotation; reviewing a reply invalidates the earlier package | `test_decision_hardening.py`; `ADDITIONAL_REPRODUCTION.json` |
| High | A quotation could rely on superseded, contradicted or expired source evidence | Source ownership, status and expiry are checked; invalid quote facts cannot produce current passed gates | `test_decision_hardening.py` |
| High | Removing comparison from the buyer’s mandate did not stop direct comparison | Comparison checks the saved authority. Recording a reviewed offer can still succeed without running an unauthorized comparison | `test_decision_hardening.py`; commercial integration tests |
| High | A source document belonging to one supplier could be attached to another supplier’s evidence | Document-owner checks prevent that attribution | `test_decision_hardening.py` |
| High | Earlier saved packages could remain current after these rule fixes | A controls revision enters the existing context fingerprint; old packages, proposals and drafts require current checks | Historical-package regression and local reload verification |
| Medium | A zero total sorted after a paid offer; equivalent quantities such as 1 and 1.0 differed | Numeric ranking includes zero correctly; quantities compare numerically | `test_commercial_controls.py` |
| Medium | Nonnumeric gate values crashed comparison; floating-point rounding could pass a value above a limit | Finite Decimal comparisons preserve precision; unsupported numeric values remain unknown | `test_commercial_controls.py` |
| Medium | Text `false` could establish benchmark equivalence | Benchmark scope equivalence requires explicit true, alongside the existing source, date, currency and scope checks | `test_commercial_intelligence.py` |
| Medium | Malformed currency codes could be saved and crash the UI | New records require three ASCII letters and normalize case; old malformed records render as unknown | Backend validation and frontend handler tests |
| Medium | Missing structured-commercial data decoded as an empty object; supplier qualification depended on complete commercial terms | Missing data remains null. Mandatory qualification and quotation completeness retain their separate meanings | `test_decision_hardening.py` |
| Medium | Commercial extraction was absent from the existing model-call ledger | Observed successful, fallback and failed extraction attempts are recorded; known usage is retained without inventing missing measurements | `test_commercial_intelligence.py` |
| Medium | Failed migrations could leave partial schema changes; ordinary reads did not explicitly close connections | Each migration and its completion marker are atomic; reads close their connections | Three storage tests failed before the repair and pass afterward |
| Medium | Broken Office archives could raise unhandled errors; compressed files could bypass the read-size boundary | Broken files remain unreadable records; DOCX/XLSX archive expansion is capped before members are read | Document integration and storage tests |

## Repaired frontend defects

| Before | After and buyer value | Evidence |
| --- | --- | --- |
| Expanding workflow details rebuilt the case and erased unsaved requirements | Only the workflow section updates; the editor, edits and open state survive | Handler regression and real browser reproduction |
| An unrelated action or companion change could overwrite another unsaved editor | Other edits must be saved first; no silent overwrite | Handler regression and real browser check |
| Editing during a pending save or delayed case load could lose work or replace the wrong case | Pending saves lock case-editor controls; values are captured before locking; delayed navigation and refresh responses are discarded when no longer relevant | Handler regressions; browser offer and authority saves |
| Checkboxes, selects, file changes and requirement additions were not consistently treated as unsaved work | Input and change events plus add/remove actions mark the relevant editor | Handler checks and browser interactions |
| The qualification view showed old passed results under a changed brief; research suggested the original title | Current qualification hides stale results; the suggested search reflects current requirements | Workspace regressions and browser current-state check |

One meaningful implementation mistake was caught during this audit: disabling controls before constructing reviewed-offer or authority payloads would drop edits. Both payloads are now captured before the lock. Browser saves proved the selected charging basis and amended follow-up limit persisted.

## Verification and preservation

1. **Backend:** `UV_CACHE_DIR=/private/tmp/saqr-uv-cache uv run --no-sync pytest` — **123 passed**, one upstream FastAPI/TestClient deprecation warning.
2. **Frontend:** `npm run check && npm test && npm run build` — **49 passed**, syntax checks and build succeeded. The new edit tests execute real application handlers with small DOM doubles; they are not a full automated browser suite.
3. **Commercial benchmark:** the supplied private PDF still produces 67 priced lines, 30 included components and 11 categories. Subtotal, management-fee and conditional-tax checks pass. Missing currency and unresolved scope remain visible; the result stays **HOLD**. This is a local structural benchmark using table extraction, not a live K2 accuracy result. No supplier prices were added to synthetic fixtures.
4. **Browser:** an isolated database verified edit retention, changed requirement saving, honest search status, synthetic PDF upload/analysis, reviewed quotation saving, authority saving, stale-result suppression and fresh qualification. All five agent workspaces were visible. The test tab was closed and the isolated preview stopped.
5. **Actual app:** API and worker were reloaded. Before/after source-record hashes match for all four cases, six requirement versions, three suppliers, eight evidence records and five quotations. Messages and documents remain empty. SQLite integrity is OK with no foreign-key errors. One older saved decision package requires a fresh check. No user case was changed by the tests.

The locked v1.2 source, historical v1.1 source, five-role boundaries, branding and exports were preserved. Repository-wide `git diff --check` retains one pre-existing warning for an intentional Markdown hard line break in the locked copied proposal; changing its bytes would break the source lock. The implementation delta has no such warning.

## Harsh assessment: where the base is still weak

| Area | Assessment | Practical next proof |
| --- | --- | --- |
| AI offer understanding | **Unproven across real offers.** Showing the K2 model name and passing a replay do not establish extraction quality. Source text and number checks do not prove that a number was assigned to the right field or that every condition was captured. | Run the configured model against varied offers with human-labelled expected lines, amounts, conditions and required questions. Measure wrong fields, missed terms, unsafe readiness and cost. |
| Commercial completeness | **Conservative but incomplete.** The current contract cannot settle every tax-inclusive interpretation, cross-page total citation or ambiguous bundle. Scanned PDFs lack OCR; workbooks use saved values. HOLD is safer than guessing, but it is still unfinished buyer work. | Add only document patterns shown to fail in the labelled evaluation, with explicit source and calculation rules. |
| Actual sourcing | **The local loop is not a proven live sourcing service.** Search is disconnected and supplier communication stays in a sandbox. | Validate one approved real search/mailbox integration after extraction quality is measured. |
| Test quality | **Previously too optimistic.** Existing green tests missed serious business failures. This audit adds adverse-condition regressions and manual browser proof, but not multiuser or full browser automation. | Keep regression cases for every discovered failure; later validate concurrency and full buyer journeys against an isolated environment. |
| Maintainability and operations | **Large central files are becoming harder to reason about.** Adding abstractions now would not establish reliability. Analysis retries identify role/document/supplier, but do not yet bind every instruction/context detail; concurrent identical requests may still make more than one actual model call. No public deployment or production operations were validated. | Fix measured failures in small changes. Treat production deployment, load behavior and retry semantics as separate bounded work. |

**Next product priority:** a labelled live-model offer evaluation. More agent names, training, routing or decorative UI would add complexity before proving the core commercial reading job.

## Authorized scope and audit trail

The user’s authorization was: “fix crititze the whole base harshy backend front end , we need to enaure all solid”. It followed the concrete two-defect review and proposed patch. This pass repaired reproducible defects inside existing behavior. Required synchronization covered code, tests, cache tokens, review evidence and local reload. It did not change product scope, locked proposal, brand, research methods, external connections, mobile target or architecture, and did not commit or push.

`APPROVAL_AND_BASELINE.json` and `before/` preserve 98 implementation/test files from the start of this pass. `IMPLEMENTATION_DELTA.patch` distinguishes this pass from earlier uncommitted commercial-agent work and passes a reverse-application check. `CACHE_ENTRYPOINT_DIFF.patch` records the cache-only HTML token synchronization; its preceding text is reconstructed because the full HTML was outside the initial snapshot. `VERIFICATION.json`, `BROWSER_VERIFICATION.json`, `PRIVATE_BENCHMARK_RESULT.json` and `LOCAL_RELOAD_VERIFICATION.json` retain the final evidence. The earlier reviews remain historical; this audit supersedes their “all okay” conclusion.

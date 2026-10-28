# Retry preparation returns to the existing Brief chat

Authority: the user has explicitly authorized autonomous Brief UI fixes, one compact chat, no expanders or popouts, and disabled live actions. Root delegated this observed native defect and reviewed the bounded diagnosis.

Before: Review another attempt opens the existing same-canvas AI review. With valid approval, Prepare another proposal dispatches one request while leaving the fixed review visible and the normal chat progress hidden. Inline consent continuation has the same dispatch handoff. On timeout, the existing result keeps the exact technical error and usage but has no concise human explanation.

After: restore the retained chat immediately before a preparation dispatch. Existing approval takes the normal prepare path; newly reviewed approval invokes an explicit dispatch callback only after the existing complete approval/current-case/source/provider/task/readiness checks. Approval failures and changed snapshots retain the review. Request identity, API calls, finite bounds, native authority, unknown usage and original history remain unchanged. A precise timeout explanation appears above the preserved technical details.

Affected representations: goal-first.js controller, brief-chat.js approval continuation/result presentation, and focused actual-controller tests in brief-chat.test.js. Root owns guide/status/outcome synchronization and browser/native evidence. No style/layout/theme, backend, permission, source data, model profile, history or native mutation is in this phase.

Verification: deferred controller preparation must expose the same mounted thread/composer and progress before the request completes; preserve draft/files and one request. Inline consent must stay in review until validation succeeds, reject changed snapshots without dispatch, and preserve error/usage. Run focused web checks, then applicable combined web check/test/build after source freeze. No browser/provider/native operation by this agent.

Self-audit refinement before freeze: after restoring chat, a thrown preparation API error would otherwise still target the hidden approval form. The controller now also displays that same error in the existing visible chat error region for the same case, then rethrows it through unchanged mutation failure handling. Approval/source failures before the handoff stay in their review; no native retry or extra API read occurs. A deferred rejection test covers this path.

Independent review refinement: a direct Prepare button in the retained thread could dispatch while an inline fact edit was active. An actual-controller regression reproduced the call before correction. The direct prepare handler now refuses only while the mounted editor owns a form; the distinct saved-approval continuation and read-only preparation review still use the unchanged handoff. Prior source/proof bytes remain under active-editor-guard/before.

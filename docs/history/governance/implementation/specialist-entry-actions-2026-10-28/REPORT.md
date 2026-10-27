# Phase 1 · specialist entry correction · 28 October 2026

This records the initial specialist-entry phase. The later autonomous parallel refactor and controlled local activation are owned by the [core execution report](../core-truthfulness-2026-10-28/REPORT.md).

Only Sourcing Brief advertises **New sourcing case**. Each other specialist now starts its own task chat in the same agent panel, or continues an existing case without changing its identity. This preserves Master v2.9's direct-entry use case rather than forcing every task through Brief.

| Specialist | Primary action | First-message route |
|---|---|---|
| Sourcing Brief | New sourcing case | Existing goal-first Brief contract when activated; legacy path otherwise |
| Market Research | New research task | Existing direct-agent contract with `entry_agent=research` |
| Qualification | New supplier review | Existing direct-agent contract with `entry_agent=qualification` |
| Outreach & Negotiation | New outreach task | Existing direct-agent contract with `entry_agent=outreach` |
| Commercial Intelligence | New offer review | Existing direct-agent contract with `entry_agent=comparison` |

## Scope and implementation

The user's specialist correction and autonomous core/proposal audit authorize this bounded change. [SCOPE.md](SCOPE.md) records the final before/after, required synchronization and exclusions. The initial chooser-only concept remains in [CONCEPT-v1.md](CONCEPT-v1.md), but was not applied: the locked Master explicitly permits direct entry through any specialist. Exact predecessors of fourteen relevant files are retained in `before/` and verified by [BEFORE-SHA256.json](BEFORE-SHA256.json). Twelve differ in the final successor; two are preserved unchanged. [CHANGE.patch](CHANGE.patch) isolates this task from the larger pre-existing worktree.

1. `web/src/agents/workspace.js` renders the selected specialist's action, prompt, Send label and empty state. Non-Brief task composers remain available with goal-first active. Case-backed task storage is explained in contextual help.
2. `web/src/app.js` restricts the goal-first redirect to Brief in both the header click and first-message submit path. The existing direct-agent handler was extracted into `startAgentTask` for behavioral verification; its creation, permission, accounting, draft retention and error paths remain intact. Missing AI permission saves the record and wording without dispatching a model call. Existing-case switching retains the case ID and selected role.
3. Architecture, status, runbook and the shared native guide now describe role-specific entry and the same inline canvas. The core audit also corrects ACC and maturity descriptions; [the core report](../core-truthfulness-2026-10-28/REPORT.md) owns that trace and remaining evidence.

No backend source, database schema, permission, allowance, source setting, worker mode or service changed in this successor. A specialist task does not grant collection, delivery or purchase authority. Native first-message dispatch remains subject to the existing exact provider-data, setup and allowance checks. Requirements and later actions retain their independent native gates.

## Verification and native preservation

- **Frontend:** 794 tests passed; syntax and build passed. Added behavioral tests exercise all four non-Brief first-message routes with goal-first active and AI permission absent; Brief alone takes goal-first creation. Existing draft, selected-file, same-panel navigation, late result, formatting and usage tests remain passing.
- **Codex browser:** all five primary actions checked in the existing tab. The four task composers retain their role and focus; the same saved case was opened/switched across Research, Qualification, Outreach and Commercial. Brief opens its existing chat. Two tabs remain, no new tab/window was created, one composer is visible, no dialog or horizontal overflow. No first message was submitted to the native instance. See [BROWSER-AUDIT.json](BROWSER-AUDIT.json).
- **Native state:** all 104 database tables match the private before-snapshot exactly; all 179 original receipt files match. There are still 40 cases, 218 model-call rows, 251 budget rows and 18 provider-data approvals. Configuration 12/runtime 116 remain accepting with zero active operations/leases and every live-action gate disabled. All 160 backend runtime source pins and nine protected sources/locks/artifacts remain exact, including canonical Master and its reader. See [NATIVE-AUDIT.json](NATIVE-AUDIT.json). No private database, receipt body, credentials or mailbox content was copied into this checkpoint.
- **Backend/core:** the fresh initial baseline passed 2,146 tests before the parallel successor. The final expanded suite is recorded in the core execution report. No paid model trial or independent evaluation ran.

Screenshot proof remains local at `/Users/moe/.codex/visualizations/2026/10/28/saqr-specialist-actions/outreach-task.png` and `brief-chat.png`. The updated Outreach chat is left visible inside Codex. Test/build metadata and final source hashes are retained in this checkpoint.

## Exclusions and limits

No live collection, supplier message, purchase, private external sharing, deployment, model request, new native case, service restart, study/GPU execution, PDF/export, commit or push occurred. Existing history, unknown usage/reservations, permissions and approvals remain exact. Canonical proposal/projections, research questions/methods, course-map choices, branding/style locks and immutable earlier reports were not rewritten. These checks establish source/software/navigation behavior; they do not prove independent usability, sourcing quality, five-role acceptance or production readiness.

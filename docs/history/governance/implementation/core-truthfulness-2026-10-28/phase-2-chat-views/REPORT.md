# Phase 2 · fixed chat views and visible review

The Brief UI now uses a fixed case-details/editing view in the same agent canvas. It hides the actual existing thread and main composer in place, then restores those same nodes, unsent wording, file objects and reading position on **Back to chat**. Opening case tools no longer adds an expanding region above the conversation. The details destination uses current-page semantics, not an expanded/collapsed toggle.

Required data approval, confirmation reasons, diagnostics, question rationale, team/history and source metadata now use visible sections. Manual matching controls remain visible after the role choice. The application work trail displays observed steps and elapsed time in a static compact section; it does not simulate model reasoning or require expansion. All five Method views name active Master v2.9 instead of frozen v1.7 / Market Research v1.2 labels.

## Bounded changes

The user's explicit no-expander and autonomous phase/audit instructions govern this correction. [SCOPE.md](SCOPE.md) records the before/after and ownership. Eight exact predecessors are retained under `before/`, with [BEFORE-SHA256.json](BEFORE-SHA256.json), [CHANGE.patch](CHANGE.patch) and final [SOURCE-SHA256.json](SOURCE-SHA256.json).

Changed sources: `brief-chat.js`, `goal-first.js`, `goal-first.css`, `brief-work.js`, `agents/conversation.js`. Changed tests: `brief-chat.test.js`, `brief-work.test.js`, `agent-workspaces.test.js`. Root coordinates agent/header/case-selection navigation, native browser verification and current-guide synchronization separately.

The source diff preserves every native API request payload, authority/permission/allowance check, strict requirement diff/confirmation, source reference, paused/stopped behavior, input settlement and recovery condition. Only UI view switching, visible presentation and stale attribution changed. There is no new backend service, operation, decision or automatic retry.

## Phase self-audit

1. All owned Brief renderers contain no `<details>` / `<summary>` controls. Required approval terms, reasons, exact version checks, errors and uncertainty remain visible and unchanged in meaning.
2. Fixed-view behavioral tests invoke the actual bound controller. They prove the chat and composer hide while details are visible; Back restores the same input/file identities and reading position. A separate editable-limits test proves the existing form hold remains until returning to chat. View-only navigation throws if it tries to dispatch a native API action.
3. Existing permission, request-custody, input/provider change, no-retry, recovery, requirement comparison, safe formatting, native budget and passive-timestamp tests remain passing. A new Method-label test covers all five roles.
4. **62 focused tests passed**, zero failures, plus syntax checks of all four changed JavaScript sources. [CHECKS.json](CHECKS.json) records the exact focused set. Root owns the final complete frontend suite, build and rendered integration audit.

No native case/message/model call, permission/allowance change, browser interaction, restart, external sharing or live sourcing action occurred in this phase. The source/UI checks do not establish independent usability or sourcing quality.

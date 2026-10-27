# Phase 2 · fixed chat views and visible review

The user explicitly authorizes autonomous phased refactoring of clear goal conflicts and UI/UX bugs, and says no expanders. The root assigned this bounded implementation after source inspection and the independent UI audit.

Before: Brief details insert into the conversation, growing its content and toggling expanded state. Required data/notes, diagnostics, question rationale, team/history and application work steps use details/summary accordions. Per-agent Method views still name frozen Master v1.7 / research core v1.2.

After: the existing case editor is a fixed same-canvas view replacing (hiding in place) the chat thread/composer. Back to chat restores the actual same DOM, draft/file/form state and scroll. Required reviews/decisions/diagnostics and exact provenance remain visible; the work trail is a static compact record of observed application steps. Method attribution names active Master v2.9. No new dialog, drawer, window, authority, model call or automatic operation.

Owned sources: brief-chat.js, goal-first.js, goal-first.css, brief-work.js, conversation.js. Focused tests: brief-chat.test.js, brief-work.test.js, agent-workspaces.test.js (and goal-first-sourcing only if needed). Root owns app/workspace/badge navigation and current document synchronization. Existing requirement diffs, explicit AI approval, exact versions/provenance, recovery and buyer controls remain binding. Preserve predecessors and test changed behavior before root integration.

# Independent frontend audit · 28 October 2026

Audited current source and tests under the user's autonomous phase/refactor instruction, including the explicit requirement for no expanders. The primary agent owns browser/native checks; this auditor made no browser interaction or native request.

## Confirmed findings

| Finding in the inspected predecessor | Evidence | Resolution owner |
|---|---|---|
| Per-agent Method tabs cited frozen Master v1.7 / Market Research v1.2 as authority. | `web/src/agents/conversation.js`, `renderAgentMethod` source footer | Corrected to active Master v2.9 in Phase 2; all-five-role attribution test. |
| Brief details inserted a region into the chat and toggled expanded state, violating the no-expander requirement. | `web/src/cases/goal-first.js`, predecessor `showEditor` inserted after `.goal-intro`; `details` handler toggled close | Replaced with a fixed same-canvas view, retained actual hidden thread/composer nodes and explicit Back to chat. |
| Required approval data/notes and errors, rationale, source metadata, team/history and work steps used details/summary accordions. | `brief-chat.js`, `goal-first.js`, `brief-work.js` predecessor markup | Converted to readable visible sections/static work trail; native controls and exact diagnostics preserved. |
| Existing-case picker from Brief `entry=new` changed agentEntry to lobby without syncing the persistent entry host or URL. Both new chat and picker could remain visible, and the entry view omitted the saved-work list even though the picker excluded linked cases. | `app.js`, predecessor `toggleAgentPicker`; mocked controller reproduction returned `afterState:lobby`, entryHostHidden:false, pickerHidden:false, documentEntryMode:true | Sent to root for fixed selection-view/navigation correction. No duplicate independent implementation. |
| Role badges/navigation advertised expand/collapse behavior. | `agents/badges.js`, `app.js` sync/activate workspace semantics | Sent to root; use stable navigation/current-page semantics while preserving legitimate popup/native-menu accessibility. |

## Executed owned phase

[Phase 2 report](phase-2-chat-views/REPORT.md) owns exact scope, predecessors, isolated diff, source hashes and the 62 passing focused tests. Root receives these changes for final integration, full frontend checks/build and Codex browser rendering. Root also synchronizes current documents/shared guide and audits final native preservation. This report does not claim those integration steps have already passed.

No additional concrete defect was established in the inspected one-chat permission/confirmation/formatting paths beyond these findings. That statement is bounded to this audit; it is not proof of exhaustive correctness or independent usability.

## Follow-up: all four other specialist flows

The audit also inspected `research.js`, `research-report.js`, `workspace.js`, `conversation.js`, `working-sheet.js`, AI setup and their source-view integration. The other four agents' normal chat/work/report flows contain no actual `<details>` / `<summary>` accordion controls. Their Work / How it works / Setup / Saved controls switch retained fixed views through `openWorkSection`; `data-record-section` is static content, not a hidden accordion. Required source, permission, stopped/partial and comparison states remain explicit.

One historical `agents/guide.js` file still contains a details element. It is an exact protected symlink into the frozen 24 October predecessor, not the current app import (`guide-view.js`); the original must remain exact. Legitimate avatar/profile/connection/metric/working-limit menus are distinct popup controls and retain their accessibility semantics.

Two follow-up findings were sent to root for coordinated correction: the full-roster Work inspector still uses `data-agent-info` to append/toggle `command-agent-details`, and replacing badge `aria-expanded` with current-page navigation must also migrate `orbit.js`'s selection observer and CSS `.badge-launch[aria-expanded=true]` selectors. The condensed workspace rail hides the legacy inspector button, but the full roster retains it. This auditor made no second source change while root owned those files.

## Final integration review closure

The final source review confirms root replaced normal roster/context Work disclosure triggers with guarded existing-case navigation or the fixed case-selection destination. Popup menus retain their legitimate dialog/expanded semantics. JavaScript selection observation and all active badge/orbit CSS now use `aria-current`; no old `.badge-launch[aria-expanded=true]` selector or normal `data-agent-info` trigger remains in the active agent renderers.

The review caught one additional fallback bug: an illustrative/scenario Work entry opened native case selection while retaining scenario mode, leaving that destination hidden by the canvas mode. Root narrowly corrected explicit `entry:'cases'` navigation to select recorded mode; unrelated scenario views retain their original behavior. The behavioral test starts in scenario mode and proves recorded-mode, specialist and selection route plus retained draft.

Polling now defers replacing a changed goal-first snapshot while its retained case-details view is open, without inventing a dirty edit. The changed-state notice explicitly says the current view is preserved; native action admission remains authoritative. This branch is bounded to current goal-first case details and existing unsaved-edit handling; ordinary polling remains active.

An independent final run of `agent-navigation.test.js`, `agent-badges.test.js` and `agent-orbit.test.js` passed **53/53**, zero failures. No further actionable source regression was established in this bounded review. Root owns the final complete suite/build, native preservation, activation and actual Codex rendered checks; this closure does not claim those independent integration steps are complete.

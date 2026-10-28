# Brief editor click custody · bounded correction

Root reproduced this in a clean Codex browser tab using semantic controls: open Review another attempt, fill Approval note, press Space on the consent checkbox; the checkbox checked and the editor unexpectedly navigated away without submission. No second approval or model request was created by that interaction.

Source cause: `showEditor` uses `.goal-main[data-goal-view=details]` to mark its displayed presentation. Both editor and delegated click lookups accepted any ancestor with `data-goal-view`; checkbox, label and note clicks therefore matched that presentation container as if it were an actual navigation control. Its unsupported `details` value reached the existing navigation guard/fallback, explaining the leave-edits confirmation and standalone `view=desk`.

Before: arbitrary ancestors with goal action/view metadata can be treated as controls. After: only actual `button` controls carrying those action attributes participate in the two goal-editor/delegated click lookups. The presentation attribute remains intact. Nested text/icon targets inside real buttons still work. No fallback-route normalization is included.

Exact production scope: `web/src/cases/goal-first.js`. Behavioral harness/regression scope: `web/tests/brief-chat.test.js`. Preserve exact predecessors and verify checkbox, note and label clicks retain form values without navigation; intended real navigation must still route to its exact saved case and specialist. Run focused checks followed by full frontend syntax/tests/build.

No backend or native state change, model/provider request, retry, restart, browser action, permission/allowance change, chat layout/theme, new control, deployment, live collection, supplier messaging, purchases, private sharing, export or protected-source edit. Root's ongoing native v6 request remains untouched. User's existing autonomous UI repair authorization and root's explicit bounded delegation authorize this correction.

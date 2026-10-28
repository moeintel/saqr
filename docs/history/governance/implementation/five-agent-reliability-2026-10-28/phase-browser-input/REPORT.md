# Brief review input custody · executed 28 October 2026

Fixed the reproduced native UI defect in the two goal-editor click lookups. The editor’s presentation state `data-goal-view=details` was also accepted as a navigation action. A consent checkbox click—including a Space-generated click—or an approval-note/label click could match that ancestor and attempt an unsupported `details` route, trigger the leave-edits confirmation and remove the review form.

Both lookups now require an actual `button` carrying the goal action attribute. Ordinary inputs, labels and their presentation ancestors cannot become navigation controls. Text/icons nested inside intended action buttons still select the actual button. The presentation attribute, consent behavior, form submission, native request keys, dirty guard, current chat layout and existing controls are unchanged. No fallback-route normalization or backend change is included.

## Verification and self-audit

The four new behavioral regressions were run against the exact preserved predecessor through an offline temporary module harness: the three ordinary checkbox/note/label interaction cases **failed as expected**, while intended actual-button navigation passed. Against the corrected source, the focused Brief/navigation edition passed **69 tests**. The complete frontend suite passed **900 tests**; repository syntax checks and build passed. Scoped `git diff --check` and both predecessor hashes pass.

The regressions verify the exact retained checkbox/note values and open form, zero navigation from ordinary clicks, and exact case/specialist routing from a nested label inside a real navigation button. Log hashes and commands are in [CHECKS.json](CHECKS.json); exact predecessor files, final source hashes and bounded diff remain in this phase.

The built frontend includes the fix. Root owns browser reload/retest after its ongoing native v6 request settles. This agent did not use the browser, submit a model request, modify native state, restart the API or touch the backend/full backend suite. No permission, allowance, live collection, supplier message, purchase, private sharing, deployment, export or protected-source change occurred. Software checks do not establish successful native preparation or the full five-agent walkthrough.

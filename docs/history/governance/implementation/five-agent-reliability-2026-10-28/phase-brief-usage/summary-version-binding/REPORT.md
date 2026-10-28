# Preparation-summary attribution successor

Independent review reproduced that a caption prefix alone did not bind preparation usage to the current summary. That predecessor UI and its prior proof files remain exact under `before/`.

The final renderer attaches successful preparation metadata to the summary only when `preparation.result.draft_version === goal_first.draft_version`. A differing or missing version retains the attempt as one compact `Earlier preparation · Proposal saved` line. The current summary has no model usage caption in that case. Counts, timestamps, latest-ten history and existing controls remain unchanged.

The coordinated focused frontend edition passed **66 tests**, including three new adversarial render cases with a current manual v5 quantity of 25 and an earlier v2, missing version, or missing result. Existing exact-match, failure, partial/unknown/unsent, count precision and Brief flow cases pass. Syntax, scoped diff and all six predecessor/proof hashes pass. Backend source/tests were not changed, and root’s running full backend suite remained untouched.

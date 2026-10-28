# Exact summary/preparation version binding

Independent review reproduced a real attribution gap: a successful preparation for draft v2 still placed its token metadata inside the current v5 brief summary after manual changes. The caption prefix alone did not bind that attribution.

Before: latest successful preparation metadata always appears under the current brief summary. After: it appears there only when `preparation.result.draft_version === goal_first.draft_version`. A differing or missing version keeps the preparation as one compact `Earlier preparation · Proposal saved` line, preserving exact time/counts while leaving the current summary unattributed. No guessed version or rewritten history.

Source/test scope: `web/src/cases/brief-chat.js`, `web/tests/brief-usage.test.js`. Parent phase REPORT/CHECKS/final source hashes and patch will be updated after exact predecessor proof is saved here. Backend/native data, root's running backend suite, layout/theme/controls, provider requests, permissions, limits and live-action gates remain unchanged. Root explicitly delegated this correction under the existing autonomous user authorization.

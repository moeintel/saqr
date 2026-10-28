# Runtime sidebar recovery · executed 28 October 2026

The reproduced stale outage caption is fixed in source. Failed polling marks a dedicated runtime-status recheck as pending. The next eligible poll reads the existing `/api/runtime-status` through `api.health()` and publishes a recovered sidebar configuration label only from a valid current response. Successful case creation, permission approval, case reads or other APIs cannot substitute for that check. Ordinary healthy polling makes no added status requests.

Boot and explicit connection refresh use the same sequenced native-status publication. A malformed/failed status stays unavailable. Superseded success/failure responses cannot overwrite newer status; authentication teardown prevents late publication and further poll reads. Successful unchanged current-case reads now clear old polling failure/backoff counters before returning. Existing busy/hidden/backoff holds, dirty-view custody, selected-record holds and case render behavior remain intact.

Labels report configured model identity or `Model not configured`; they do not claim provider reachability, inference readiness, source-processing permission or an operating allowance. The correction changes no chat layout, theme, control, draft persistence or native action.

## Checks and self-review

**44 focused frontend tests passed**, including 15 new cases for outage → unchanged-case recovery, continued status failure, no ordinary extra health polling, explicit refresh, exact configuration copy, superseded responses, authentication teardown, malformed native responses and existing polling holds. The run includes navigation, selected-record and edit-custody regressions. Both changed JavaScript files pass `node --check`; scoped `git diff --check` passes. Exact predecessor hash, final source hashes and checkpoint-to-final patch are retained alongside [CHECKS.json](CHECKS.json).

No provider/native call, browser action or restart was performed. Root owns the final frontend build/browser refresh and native observation after the ongoing model attempt settles. Automatic rechecking occurs only during existing eligible polling; static About/unavailable pages retain their existing no-poll behavior.

# Runtime status recovery · bounded scope

Root reproduced the stale sidebar outage label after a controlled local restart: fresh case creation and approval succeeded, while the earlier `Server unavailable · saved data is retained` caption remained. Read-only source review confirms successful polls never restore that caption; boot alone originally renders the normal sidebar label. Even a fresh explicit connection-status check originally updates badges without updating the sidebar.

Before: `poll()` writes the outage caption on failure; later current-case reads may return unchanged, clear no caption and leave prior failure counters intact. Boot and badge status reads have separate publication paths.

After: a failed poll marks a pending dedicated runtime-status recheck. The next eligible poll reads existing `api.health()` (`/api/runtime-status`) before publishing a recovered configuration label. Boot and explicit connection refresh share that same validated native-response publication. Current response/counter custody prevents late or post-authentication output overwriting newer status. A successful unchanged current-case read resets polling failure/backoff counters before its early return.

Concrete diff:

```diff
+ state.healthRecoveryPending = false
+ refreshRuntimeHealth reads the existing dedicated runtime-status API, rejects malformed responses and respects the existing status-request sequence
+ successful native health publication updates health metadata and the sidebar configuration caption; it never claims provider inference readiness
+ poll failure marks health recheck pending; subsequent eligible poll performs it
+ unchanged successful current-case polls clear their old failure/backoff counters
- boot-only sidebar restoration and duplicated health-success assignment
```

Affected representations: `web/src/app.js` only for production code; new focused `web/tests/runtime-health-recovery.test.js` (absent before this phase). Root owns current explanatory synchronization, final full frontend checks and browser refresh. Exact predecessor bytes are retained here.

No new endpoint, provider request, readiness inference, ordinary periodic health polling, hidden retry of model work, draft storage, chat layout, theme, case mutation, permission/allowance change, native action, restart, live collection, supplier messaging, purchases, private sharing, deployment or protected-source change. Existing eligibility checks, dirty-view holds, authentication teardown and poll backoff remain binding. Successful unrelated case/approval APIs cannot clear a health warning.

The user's standing autonomous UI repair authorization and root's explicit bounded delegation cover this necessary correction; no additional user approval was requested.

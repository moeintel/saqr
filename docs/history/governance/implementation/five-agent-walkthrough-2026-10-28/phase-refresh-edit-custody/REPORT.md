# Final asynchronous refresh/edit custody · executed 28 October 2026

refreshCurrent now binds publication to the existing edit epoch as well as case/open epoch. If a new draft is typed or a fact editor opens while the native reads are pending, the result is not published into that newer editing DOM. Current case/checked AI context remains intact, and a truthful visible notice asks the user to refresh after finishing the new edits. No fresh permission snapshot is mixed into an older editing context. Normal unchanged-custody refresh still applies the complete current native case/AI state and restores the captured draft.

A deferred or stale-route refresh returns false. AI setup honors that result, so its later dirty-state recomputation cannot clear the hold of a newly opened fact editor. Other callers retain their existing behavior; actual native access, data approval, expected-version and dispatch checks remain authoritative. No request is automatically retried.

**Self-audit:** app syntax and 45 related frontend checks passed. Four new focused tests cover draft typing during pending reads, fact editor opening during AI setup refresh, unchanged-custody native AI publication, and retained case/route late-read guards. Exact source predecessor/hash, isolated diff and final hashes are retained. Root owns final whole-web tests/build and browser proof.

No native call/write, provider/model request, source acquisition, supplier message, purchase, permission/allowance change, service restart, sharing, deployment, commit, export or protected proposal/lock/history edit was performed by this agent.

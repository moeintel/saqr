# Saqr hardening double-check — 9 October 2026

**Result: one additional defect found and fixed.** A legacy quotation with no retained source link could still be eligible and produce a ready recommendation. The current quotation API requires a source, but the comparison rule incorrectly exempted older records with a missing link.

The new integration test reproduced the failure before the repair: the unlinked quotation remained eligible. After the repair, that quotation stays **HOLD**, its quotation-derived requirements remain unknown, and it cannot support a supplier recommendation. A genuine zero-price offer with current source evidence still ranks correctly.

The bounded implementation change removes the missing-link exemption in `commercial_comparison.py` and increments the existing controls revision to `2026-10-09-hardening-2`. Earlier saved results require a fresh check. Two regression fixtures now include proper synthetic source links; the new integration regression covers legacy data. No architecture, frontend behavior, locked proposal or brand changed in this pass.

1. **Tests:** 36 focused tests passed; the full backend suite passed **124 tests**. Frontend syntax checks, **49 tests** and the build passed. One upstream TestClient deprecation warning remains.
2. **Commercial PDF:** the private structural benchmark passed again with 67 priced lines, 30 included components and 11 categories. Missing currency and unresolved scope still produce HOLD. The run explicitly used an unavailable replay model and local table extraction, with no external model call.
3. **Running app:** API and worker were reloaded and are healthy. Source-record hashes match before/after for four cases, six requirement versions, three suppliers, eight evidence records and five quotations. SQLite integrity is OK, with no foreign-key errors. No user case was changed by the tests.
4. **Consistency:** 101 implementation/test files were checked against the preceding audit plus this four-file repair. No unexpected drift was found. Both locked proposal versions and all 14 active-copy manifest entries match their recorded hashes.
5. **Limits:** live K2 extraction accuracy is still unmeasured, search is disconnected and supplier messages remain in the local sandbox. These checks establish stronger local controls, not production purchasing readiness. Repository diff checking retains only the previously documented intentional Markdown line-break warning in the locked copied source.

`APPROVAL_AND_BASELINE.json` and `before/` preserve this pass's starting files. `PROPOSED_FIX.patch` shows the concrete rule change. `FINAL_DELTA.patch`, `VERIFICATION.json`, `PRIVATE_BENCHMARK_RESULT.json` and `LOCAL_RELOAD_VERIFICATION.json` retain the repair and verification evidence. The wider critique remains in the preceding base audit; this report adds the newly discovered source-link defect and its repair.

# Complete-source accounting test compatibility

The complete-source malformed-scan fixture has an exact applied terminal receipt with 100 input and 50 output units. Its old expectation of a full estimated reservation is incompatible with the separately authorized known-failure accounting correction.

The test now requires exactly 150 charged units and reported usage while retaining the original reservation bound. It keeps and strengthens the native model evidence: exact100/50 counts, applied receipt/fingerprint and terminal stop/response. Its malformed source-scan diagnostic, failed state, original deadline/limits, unready review/handover and no-retry checks remain intact.

The exact prior test and reproduced failing log are preserved. All46 complete-source/long-source tests pass after this test-only change; syntax and scoped whitespace checks pass. No application code or native state changed. Adjacent full-reservation tests concern missing/unknown usage or timeouts and remain unchanged. Parent owns the combined full-suite outcome and any rerun decision.

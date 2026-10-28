# Historical constructor test instrumentation

The first combined v15 run passed 368 cases with two skips and found six failures in one parametrized historical tool test. The v14 constructor executed correctly, but its readiness spy patched the current workflow module instead of that preserved constructor’s own globals.

The parent explicitly assigned this test-only correction and stopped the superseded full-suite edition. The spy now wraps the exact preserved constructor’s require_assistance and calls its original function. All bound, authority, usage, fingerprint and idempotency assertions remain unchanged. No product source or validation changes. Exact test/log/freeze predecessors are retained here.

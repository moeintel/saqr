# Correct rejection-stage expectations

The first combined v11 run passed 291 tests with two inapplicable skips and failed three new assertions: invalid text/numeric values and missing linked questions are rejected during the final native transaction as stale, rather than during model decoding as fallback. Retain the original assertions and failure log, then expect that existing rejection stage and require the complete earlier fact set and draft version to remain exact. Product acceptance behavior is unchanged.

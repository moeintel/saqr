# One result refresh after approved preparation

Root authorized this bounded repair after a read-only trace found duplicate refreshes. Before: prepare() already refreshes the current case after its one model request; the approved direct Prepare branch then falls through to another full case/knowledge/list refresh.

After: return from that approved branch after prepare() completes. Preserve its own refresh because the first-message preparation path also uses it. Extend the existing deferred retry controller test with a single final refresh-count assertion. Keep approval snapshot reads, native confirmation transactions, request identities, progress, unsaved-edit guards, citations, history, usage and all live-action boundaries unchanged.

Touched sources are goal-first.js and brief-chat.test.js only; exact originals remain under ../before with relative repository paths. No global documentation, backend, provider, native/browser action or shared checkpoint cleanup. This removes an avoidable read round trip, not the observed model reasoning latency.

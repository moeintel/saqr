# Approved integrity remediation · 1 November 2026

All five approved decisions and all five work packages are implemented. The ten confirmed findings are closed at the engineering level; F08 and F09 were already corrected in the baseline. This candidate preserves Master v3.0 and its four-role design. It does not establish the Master's remaining research, real-workflow or deployment acceptance criteria.

The exact approval is in [APPROVAL.json](APPROVAL.json). The original planning artifact is retained unchanged in [approved-plan.json](approved-plan.json), including its historical “not authorized” wording; the later approval governs this implementation. Baseline: `8d02a8940ffa1bb5ad0ad3761cb70001d11dc384`. Candidate branch: `codex/integrity-remediation`, in the isolated current-main worktree. The older Desktop checkout was not used as the implementation baseline.

## What changed

1. **One consistent decision basis.** Qualification and comparison capture every input and its fingerprint in one read snapshot at one evaluation time. Publication borrows the writer connection for current native reads, rechecks authority, stop/drain, goal controls and material inputs, and commits package, conditions, supplier state and success audit together. A revoked account cannot receive protected results after commit.
2. **Facts keep their meaning.** One unambiguous source-backed purchase line supplies quantity; bundles and multiple quantities are not summed. Contradictory new flat/structured input is rejected; existing contradictory records remain readable and unresolved. Exact subject/context, units and requirement versions govern facts. All current incompatible claims remain Unknown until explicit authorized supersession. Preferences and lifecycle costs retain all relevant source references.
3. **Validity and completion are explicit.** Retained source validity blocks expired or unresolved offers. Date-only source terms cover the stated day only with a confirmed timezone. Native timestamp equality/normalization stays compatible. Requirement, evidence and offer expiry invalidate current use without rewriting history. Qualified suppliers and comparable offers have independent minima, defaults 2/2, and separate shortfalls.
4. **Current views agree.** Gate reasons and every conflict source appear in comparison, qualification and supplier views. Read-only statuses become historical during an open edit without replacing forms. A saved offer with blocked automatic comparison is acknowledged as saved once and asks for a fresh comparison. Reader metadata follows Master v3.0; the supporting overview is explicitly dated 1 November, with four-role wording and five corrected artwork routes.
5. **History and operating guidance remain reviewable.** Architecture, status, runbook and shared About/Settings/AI Project help are synchronized. Prior source bytes are retained and hashed. Historical tests read their actual pinned predecessors rather than changing historical expectations to bless current code.

## Finding closure and Master-core comparison

[closure.json](closure.json) maps each finding to the concrete result and regression tests. [master-core.json](master-core.json) maps eleven core areas to the approved Master, implementation evidence and remaining limitations.

| Finding | Closed deviation | Evidence |
| --- | --- | --- |
| F01 | Mixed-version qualification and split comparison publication | Snapshot interleavings, writer binding, forced condition-write rollback; persisted rows inspected. |
| F02 | Competing flat and structured quantities | Structured-only upload/record, four-unit positive case, new contradiction rejection, retained old contradiction and multi-line hold. |
| F03 | Lost applicability and newest-claim selection | Wrong scope, typed 20/80 conflict, equivalent facts, explicit supersession, offer/native conflict, preferences and TCO. |
| F04 | Expired source clause still eligible | Expired, future, relative, conflicting and timezone-ambiguous validity; omission rejected. |
| F05 | Time-only expiry and stale display | Controlled no-write expiry, expiry at publication, Lead currentness, native polling with unsaved draft and historical header. |
| F06 | Numbers accepted with unsupported units | Person/month versus Day, correct neighboring case, unrelated-table bypass, day/week and unit/kg mismatch. |
| F07 | Qualified minimum collapsed into offer minimum | 2/1, 1/2, 2/2 and 3/1 threshold cases; persisted counts, Lead projection and UI. |
| F10 | Publication after access revocation | Grant, role and identity changes; legacy, goal-first and coordinated execution; post-commit response withholding. |
| F11 | Hybrid old/current reader edition | Canonical metadata, dated current supporting text and preserved historic exports. |
| F12 | Missing academic backgrounds | Five native HTTP 200 image responses, original byte matches, CSS/build/packaged-reader tests and rendered supporting view. |

The role contract is unchanged: **Sourcing Lead; Supplier Intelligence; Commercial Intelligence; Supplier Engagement & Negotiation**. Brief, Research, Qualification, Comparison and Outreach remain five independent capabilities. Qualification is inside Supplier Intelligence. A historical Python module named `qualification.py` does not create a fifth current role.

No new Master-core deviation was identified in the bounded remediation diff. This statement covers the approved repairs and preservation review, not a claim that the complete system now satisfies every Master acceptance gate.

## Verification actually performed

| Check | Result |
| --- | --- |
| Complete backend inventory | **3,139 tests** across 191 files, allocated once across four isolated pytest processes. |
| Backend outcomes | **3,137 passed, 2 skipped, 0 failed, 0 errors.** Unique test identities and totals match the independent full collection. |
| Existing skips | Two `test_provider_effort.py:67` preparation parameter cases: preparation has no display-title derivative. |
| Web | **1,081 passed, 0 failed/skipped**; syntax and production asset build pass. |
| Protected source/export checks | **89/89**: Master v3.0 (8), preserved v2.9 (20), architecture style (2), brand (59). |
| Restore rehearsal | **107 tables / 178 rows** preserved exactly; integrity OK, no foreign-key violation; both uncertain reservations retained. |
| Native UI and assets | Separate counts, conflict hold/all sources, exact source drawer, stale header and preserved draft, supporting edition/artwork; five image routes return original bytes. |

The final backend run uses the pinned development/retrieval environment: Python 3.14.3, pytest 9.1.1 and the candidate's own import root. Outbound network is blocked by the existing test fixture. Backend source was unchanged after that run; the later native display correction was followed by another complete web check/test/build. The current packaged documentation routes are checked after the final build.

Earlier attempts remain in the local validation artifact: the initial environment lacked the pinned optional retrieval dependencies; packaged-reader checks ran before a build; stricter source/unit/version behavior required positive fixtures to name units, reviewed versions and explicitly reduced minima. Those causes were corrected, and the complete final run passed. No failed case was silently excluded. Existing dependency deprecation warnings are retained.

Exact totals, environment, per-group XML, collection and final logs are indexed by [VERIFICATION.json](VERIFICATION.json). [CHANGES.json](CHANGES.json) records the candidate file hashes, required synchronization and exclusions.

## Compatibility, recovery and synchronization

The control revision is `2026-11-01-source-bound-current-results`. Older saved verdicts become historical until explicitly reevaluated. Original evidence, quotations, supersession history, IDs and stored verdicts are not backfilled or rewritten. New gate and completion metadata is additive JSON; the primary `evidence_id` remains for older consumers. **No SQL migration** was added.

The disposable restore used SQLite's consistent backup API, then reopened through the current database/repository code. Every table's content hash matched before and after reads and denied publication. Exact held reservations of AED 1.2500 and AED 2.7500 remained uncertain, with no settlement or loss of later accounting. Drain blocked both qualification and comparison. The source database was never overwritten by an older backup. This is single-process synthetic restore evidence; it does not establish real owner-exit proof, production RTO or target-host readiness.

An older binary is not safe merely because the SQL schema is compatible. Keep operational verdict use closed when diagnosing old code; prefer a forward repair. The minimum safe candidate includes this control revision and the complete approved publication/semantic changes. Any later private upgrade must preserve current records, documents, configuration and receipts after verified drain/owner exit, rehearse an isolated restore, and retain all newer usage and uncertain effects.

Required synchronization covers backend producers/consumers, direct and coordinated workflows, current native results, shared guide text, reader metadata/artwork, architecture/status/runbook and meaningful regression tests. Necessary companions discovered during testing were the initial demo-owner grant before guarded comparison, the evidence form's explicit `case` default, readable conflict-source wrapping, and stale status updates during editing. These preserve the approved behavior rather than introducing a new product feature.

Settings, About and the native team guide consume the shared guide; they need no duplicate copy. Research screening, study methods, model/provider routing, protocols, course choices, locks, exports, brand assets, directory contracts and navigation architecture remain unchanged. Optional refactors, universal quantity aggregation and a broader commercial editor were not implemented.

## Master requirements that remain open

These repairs close software defects, not the existing acceptance gap:

- Independent permitted corpus, frozen rubric/label custody and reviewer work; the **40 episodes / 240 runs** and **80% usable / 90% critical-condition / 95% claim-support** targets remain unchanged and unproved.
- Real-model full-document and end-to-end sourcing reliability, measured ACC/NLP benefit, buyer-effort study and full variable-cost evidence.
- Target-host model attestation, latency/throughput, real interruption/recovery and the two-hour health rehearsal.
- Faculty submission/acceptance, separate resource/permission gates for class GPUs, later training and live supplier operations.

No live collection, external inference, supplier message, purchase, private-instance restart/upgrade, deployment, push or merge was performed by this remediation. The private runtime and its previous closed allowances remain outside this candidate's implementation authority.

# Full approved-plan recheck · 1 November 2026

The complete approved remediation plan was checked again against Master v3.0, current source, fresh regressions and the selected private SOW installation. Two additional P1 date-interpretation defects were reproduced and repaired within existing D3/F04 approval and dependent F05 currentness. Earlier closure statements were too broad; their evidence and the pre-fix counterexamples remain preserved.

## Corrections

1. **RC1 — date role.** Start dates and relative validity could be mistaken for expiry, producing false decision-ready results or an incorrectly early expiry. Only an explicit, directly bound expiry relation can establish expiry. Start/issue dates, unsupported relative terms and ambiguous bindings require clarification. Original clauses remain retained.
2. **RC2 — whole timestamp.** A basic +0400 timestamp suffix could be dropped before a separate UTC label was applied. Complete tokens are validated, equivalent +0400/+04:00 offsets retain their meaning, conflicting declarations stay unresolved, and unsupported suffixes cannot fall back to a prefix.
3. **Currentness.** Controls revision r3 makes pre-correction saved verdicts historical without rewriting their evidence, results, permissions or financial records. Architecture, runbook and shared native role help explain the corrected behavior.

## Complete approved finding matrix

| Finding | Recheck result | Regression evidence |
|---|---|---|
| F01 — Snapshot and atomic publication | Verified; no new deviation found | test_input_amendment_cannot_certify_an_old_requirement; test_package_and_condition_failure_roll_back_together; test_writer_binding_sees_fresh_inputs_and_does_not_own_transaction |
| F02 — Offer quantity authority | Verified; no new deviation found | test_structured_quantity_is_used_and_conflicting_flat_quantity_is_rejected; test_structured_upload_record_path_does_not_need_duplicate_flat_quantity; test_legacy_contradictory_quantity_is_retained_but_cannot_qualify |
| F03 — Applicability and conflicting facts | Verified; no new deviation found | test_scope_conflict_equivalence_and_explicit_supersession; test_current_offer_fact_cannot_overrule_source_quantity; tests/unit/test_integrity_semantics.py::test_tco_conflict_is_not_silently_selected |
| F04 — Source-stated validity | Repaired in r3; new API counterexamples and temporal tests pass | test_expired_or_ambiguous_source_validity_cannot_create_ready; test_omitting_explicit_validity_clause_fails_source_validation |
| F05 — Time-only freshness and open edits | Repaired in r3; new API counterexamples and temporal tests pass | test_requirement_expiry_invalidates_stored_results_without_writes; test_material_change_after_capture_cannot_publish; web/tests/integrity-remediation.test.js; native polling screenshots |
| F06 — Plain-text units | Verified; no new deviation found | test_plain_text_duration_unit_is_grounded; test_multi_line_quantity_is_not_summed_and_duration_unit_is_not_quantity_unit; test_native_flat_units_cannot_satisfy_a_different_measure |
| F07 — Independent completion minima | Verified; no new deviation found | test_independent_completion_minima; tests/unit/test_integrity_semantics.py::test_omitted_qualified_minimum_keeps_two_supplier_default; tests/integration/test_comparison_activity_projection.py |
| F10 — Late identity and access revocation | Verified; no new deviation found | test_late_revocation_blocks_legacy_result; test_goal_first_result_rechecks_current_authority; test_coordinated_late_revocation_cannot_publish; test_revocation_after_commit_withholds_response_content |
| F11 — Reader authority and role wording | Verified; no new deviation found | current reader metadata follows the loaded Master and supporting roles are consistent; supporting-reader.jpg |
| F12 — Academic artwork routes | Verified; no new deviation found | all five academic background URLs address the existing native source mount; native-artwork-http.json; documentation navigation integration tests |

F08 (Lead readiness wording) and F09 (active Master search visibility) remain corrected. Historical five-role sources remain preserved; no standalone Qualification Agent is present in the current four-role contract.

## Decisions and packages

| Decision | Result |
|---|---|
| D1 — Offer quantity and applicability | Preserved and checked |
| D2 — Conflicting evidence and legacy facts | Preserved and checked |
| D3 — Validity dates and temporal boundaries | RC1/RC2 corrected; explicit source expiry and whole offset required |
| D4 — Separate completion minima | Preserved and checked |
| D5 — Supporting academic reader edition | Preserved and checked |

| Package | Result |
|---|---|
| WP1 — Consistent inputs and authorized atomic publication | Verified with the acceptance limits below |
| WP2 — Source-bound commercial and qualification facts | Verified with the acceptance limits below |
| WP3 — Validity, currentness and distinct completion controls | Validity gaps corrected and regression checked |
| WP4 — Reader authority labels and artwork paths | Verified with the acceptance limits below |
| WP5 — Integrated acceptance, documentation and release review | Verified with the acceptance limits below |

## Software and preservation evidence

All 3,202 backend cases were collected and executed exactly once across four isolated groups: **3,200 passed, two existing inapplicable parameter cases skipped, zero failures/errors**. All **1,082 frontend tests**, syntax checks and build passed. Runtime/test source hashes stayed fixed during this full run. The focused set passed 111 checks, including 26 new cases. Eight isolated source-backed API probes reproduce the old behavior and confirm the correction, with zero provider calls. All **89** protected Master/export/brand/style hashes match. XML results, exact source hashes and before/after API evidence are retained in this checkpoint.

The user-approved private SOW instance on **127.0.0.1:4363** now runs immutable commit `bdefb48958e4f76d35855df4b1ddb795c66940be`. Its 640 runtime/configuration files match the tested source, and the release itself passed 51 focused/navigation tests plus syntax/build. The old process received its native bounded SIGTERM shutdown; actual owner exit and closed ports were verified before a fresh coordinated 15-database backup. A separate restore on this host passed eight native read routes and exact preservation checks across 110 tables and 483 original rows. Native maintenance drain remained closed at version 20, with a second consistent backup before startup.

The running app passed 13 read routes, six served-file hashes, all five artwork routes and all 89 protected hashes. Case/evidence/source/permission/usage/financial tables are identical; all 14 companion/archived databases are identical. Only expected native control/history, development-login timestamp, navigation preference and append-only inspection-audit metadata changed, with field-level checks. Original documents, mailbox, receipts and owner proof files remain exact. All 37 native operations remain completed, no writer lease is active, original/shared allowances remain stopped and the preserved wrapper reports session_closed. No new provider/model call, allowance attempt, permission, collection or message occurred.

Browser inspection confirmed the exact Master v3.0 citation, four roles with Qualification inside Supplier Intelligence, buyer authority and the corrected Commercial Intelligence date explanation. The private case contains no supplier verdicts: the new edge cases were exercised on isolated source-backed API cases, not fabricated into the user's live case. The prior `f32b1035` release remains available; the older original-source directory is absent, so original-binary rollback is still unproven. No rollback or accounting replacement was attempted. OPERATION.json and VERIFICATION.json retain sanitized results; raw private snapshots remain outside Git.

## Master acceptance and operating limits

Master v3.0 and its lock remain exact. One durable case, four roles with five independent capabilities, shared Model Service, conditional ACC interventions, deterministic commercial controls, controlled actions and buyer authority are preserved. Qualification is the independent tool within Supplier Intelligence. The approved 40 episodes (12/8/20 split), four variants/240 runs and independent 80/90/95 quality targets remain unevaluated acceptance work. Complete original-SOW outcome, independent labels/reviewer custody, full cost/billing evidence, capacity, two-hour health and faculty acceptance are not established by these software tests.

This correction adds no migration, automatic inference, retry, new allowance, source acquisition, supplier message, purchase, wider deployment, proposal revision, export regeneration, push or merge. The authorized private upgrade on port 4363 must preserve the stopped allowances and closed native dispatch. See APPROVAL.json for persistent authority, exact affected representations and exclusions.

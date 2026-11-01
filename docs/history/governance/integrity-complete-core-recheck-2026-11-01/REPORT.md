# Complete plan, Master core and running-app recheck · 1 November 2026

This audit checks all ten approved findings, both already-fixed baseline findings, all five decisions, all five work packages, and eleven Master-core areas. It found three further failure modes within the approved source-grounding repairs. Earlier passing tests were insufficient; original counterexamples and intermediate failed checks remain preserved. This report distinguishes software verification, the closed private installation and outstanding acceptance evidence. It does not guarantee arbitrary natural-language interpretation or exhaustive defect absence.

## Confirmed gaps and bounded corrections

1. **R4-1 — discarded validity meaning (F04/D3).** “Not valid until” and conditional expiry such as “only if the deposit is received” previously became ordinary future expiry and could produce decision-ready. Unknown zone suffixes and a separately delimited time could also be discarded. The parser now requires the whole supported unconditional expiry sentence. Negation, conditions and unparsed text remain unresolved with the original source unchanged. Safe explicit expiry, offsets and reviewed date-only timezones remain supported.
2. **R4-2 — omitted source negation (F04 completeness).** A source “Terms | Not valid until …” could be retained only as “valid until …”. Completeness checks now include the prefix and retain pipe-delimited validity terms. Dropping the prefix is rejected before recording.
3. **R4-3 — lost price fields (F06/WP2/D1).** Source “4 units 100 rate 400 total” plus “Grand total 400 including tax” could become fixed 100 by omitting quantity and source total. Explicit ordered price sentences must retain quantity, duration, rate and line total; priced extractions must retain labelled totals. Quantity-based lines need source-matched units. Source fields are not inferred from a bag of numbers.

Controls revision **r4** marks earlier verdicts historical without rewriting them. Existing buyer review can still change a charging interpretation while retaining source fields: disagreement with source totals remains HOLD. A failed model extraction may still return an explicitly incomplete no-line fallback and preserve both accounting records; it cannot become a comparable offer. These controls cover explicit supported source patterns, not a claim that every possible linguistic ambiguity is deterministically solved.

Architecture, runbook, implementation status and the shared native Commercial Intelligence guide are synchronized. No role, Master, protocol, artwork, export or business-policy revision is introduced. APPROVAL.json records persistent user authority and exact scope. Original r3 source and evidence are preserved. NEW_FINDINGS.json contains exact implementation references; PLAN_COVERAGE.json retains every approved observable acceptance criterion.

## Complete approved finding matrix

| Finding | Recheck result | Regression evidence |
|---|---|---|
| F01 — Snapshot and atomic publication | Verified; no new deviation found | test_input_amendment_cannot_certify_an_old_requirement; test_package_and_condition_failure_roll_back_together; test_writer_binding_sees_fresh_inputs_and_does_not_own_transaction |
| F02 — Offer quantity authority | Verified; no new deviation found | test_structured_quantity_is_used_and_conflicting_flat_quantity_is_rejected; test_structured_upload_record_path_does_not_need_duplicate_flat_quantity; test_legacy_contradictory_quantity_is_retained_but_cannot_qualify |
| F03 — Applicability and conflicting facts | Verified; no new deviation found | test_scope_conflict_equivalence_and_explicit_supersession; test_current_offer_fact_cannot_overrule_source_quantity; tests/unit/test_integrity_semantics.py::test_tco_conflict_is_not_silently_selected |
| F04 — Source-stated validity | Further corrected in r4; whole-clause and currentness regressions | test_expired_or_ambiguous_source_validity_cannot_create_ready; test_omitting_explicit_validity_clause_fails_source_validation; test_integrity_whole_terms.py |
| F05 — Time-only freshness and open edits | Further corrected in r4; whole-clause and currentness regressions | test_requirement_expiry_invalidates_stored_results_without_writes; test_material_change_after_capture_cannot_publish; web/tests/integrity-remediation.test.js; prior preserved native polling evidence and fresh web tests |
| F06 — Plain-text units and price fields | Further corrected in r4; omitted/reassigned fields rejected | test_plain_text_duration_unit_is_grounded; test_multi_line_quantity_is_not_summed_and_duration_unit_is_not_quantity_unit; test_native_flat_units_cannot_satisfy_a_different_measure; test_plain_source_fields_cannot_be_dropped_or_reassigned |
| F07 — Independent completion minima | Verified; no new deviation found | test_independent_completion_minima; tests/unit/test_integrity_semantics.py::test_omitted_qualified_minimum_keeps_two_supplier_default; tests/integration/test_comparison_activity_projection.py |
| F10 — Late identity and access revocation | Verified; no new deviation found | test_late_revocation_blocks_legacy_result; test_goal_first_result_rechecks_current_authority; test_coordinated_late_revocation_cannot_publish; test_revocation_after_commit_withholds_response_content |
| F11 — Reader authority and role wording | Verified; no new deviation found | current reader metadata follows the loaded Master and supporting roles are consistent; current live browser check |
| F12 — Academic artwork routes | Verified; no new deviation found | all five academic background URLs address the existing native source mount; native artwork HTTP checks; documentation navigation integration tests |

F08 (Lead readiness wording) and F09 (active Master search visibility) remain corrected. Historical five-role sources remain preserved; no standalone Qualification Agent is present in the current four-role contract.

## Decisions and packages

| Decision | Result |
|---|---|
| D1 — Offer quantity and applicability | Explicit price-field retention corrected; original quantity policy preserved |
| D2 — Conflicting evidence and legacy facts | Preserved and checked |
| D3 — Validity dates and temporal boundaries | Whole expiry sentence required; negation and conditions remain unresolved |
| D4 — Separate completion minima | Preserved and checked |
| D5 — Supporting academic reader edition | Preserved and checked |

| Package | Result |
|---|---|
| WP1 — Consistent inputs and authorized atomic publication | Verified with the acceptance limits below |
| WP2 — Source-bound commercial and qualification facts | Verified with the acceptance limits below |
| WP3 — Validity, currentness and distinct completion controls | Whole-clause validity gaps corrected and regression checked |
| WP4 — Reader authority labels and artwork paths | Verified with the acceptance limits below |
| WP5 — Integrated acceptance, documentation and release review | Verified with the acceptance limits below |

## Verification status

All **3,228 collected backend cases** are accounted for across 194 files: **3,226 passed, two existing inapplicable parameter cases skipped, zero failures/errors**. Each test file ran once in four isolated processes; collected test-name counts match each assigned file group. The two skips are preparation protocols that have no display-title derivative. All **1,082 web tests**, syntax checks and build passed. The 148-check focused run, 26 new cases and 16 before/after isolated source-backed API scenarios cover the new repairs and valid neighbors. Network access is disabled for these fixtures; no provider call occurred. All 997 runtime/test/configuration hashes stayed unchanged after capture, and all 89 protected hashes match. Intermediate validation failures remain preserved externally; buyer-review and empty-extraction compatibility were repaired, not suppressed.

The selected private instance at **127.0.0.1:4363** now runs immutable **`d91eaf6ffdfc0405542649e03badb87469a078be`**. Its 640 runtime/configuration files and 997 source/test files match the tested checkout. Packaging separately passed 51 checks plus syntax/build. The old r3 process completed its bounded native shutdown; its owner exited and ports/file handles were closed before consistent backups of all 15 databases. The actual-host isolated restore passed eight read routes and verified 110 tables / 486 original rows. Native maintenance drain remains closed at version 22. A second consistent backup preceded startup.

Running verification passed **13 native read routes**, six served application-asset hashes, the exact served Master Markdown and JSON, four locked current Master figures and all five academic artwork routes. All business/evidence/source/permission/financial/usage records remain exact, and all 14 companion/archived databases match the backup. Documents, mailbox, receipts and original owner proof remain intact. Only native drain/history, the existing development-login timestamp, ordinary navigation preferences and append-only inspection audit may differ; field-level checks constrain these changes. All 37 native operations remain completed, all four writer lease counts are zero, both finite allowances remain stopped, and the wrapper reports session_closed. No new model call, allowance attempt, message, permission or schema change occurred.

Fresh browser inspection confirmed Master v3.0, the four-role guide, separate Research/Qualification tools, buyer authority, the corrected whole-clause/price-field help, current supporting overview and historical export labels. The app was left on Settings → Reference library. This later evidence checkpoint records activation of the pinned runtime commit; raw private snapshots/API responses stay outside Git. OPERATION.json and VERIFICATION.json contain sanitized evidence. The previous r3 binary remains available; the older original historical-source directory is absent, so original-binary rollback remains unproven. No rollback or accounting replacement was attempted.

## Master-core coverage and honest limits

| Area | Source and observed scope | Remaining acceptance evidence |
|---|---|---|
| Purpose and durable case | Master §§1–4, Appendix A; native case/repository and independent/Lead workflows | Original private SOW remains incomplete; no new model run authorized |
| Four roles / five capabilities | Master §§3,5; single agent_roles.json; current reader and shared guide | Qualification is a tool within Supplier Intelligence; old five-role documents/illustrations remain historical |
| Source meaning and current state | Master §§3.2,6; Appendices A,B; snapshot, source validation, exact terms and r4 freshness | Supported source-pattern checks are not universal semantic proof |
| Commercial and buyer controls | Master §§3,5; Appendix A; decimal arithmetic, mandatory gates, separate minima, preferences/TCO, HOLD | No award, signature, purchase or payment authority |
| Shared Model Service and ACC | Master §5; Appendices B,C; shared service, finite coordination and unchanged ACC paths | ACC benefit and served-model suitability remain unmeasured |
| Privacy and action authority | Master §9, Appendix F; native rights and late-publication/read guards, private Lead filtering, disabled external actions | Shared OIDC/HTTPS, provider terms, retention/deletion and live releases retain their separate gates |
| Accounting and recovery | Master §7.2, Appendix C; no DDL; native drain, owner proof, consistent backup and isolated restore | Two-hour target rehearsal and original historical binary rollback remain unproven; newer accounting never replaced |
| Production study | Master §8, Appendix D; unchanged 40 episodes (12/8/20), four variants/240 planned runs | Independent labels, second reviewer/80 outputs, ≥80/90/95 targets and 2-buyer/3-case usability evidence outstanding |
| Applied NLP and course boundaries | Master §6.3, Appendices E,J; adopted NLP protocol, 50 families (20/30), 98-topic map | Independent historical files/labels, model attestation, faculty conditions and submission unconfirmed |
| Budget, serving and deployment | Master §§7,10, Appendices C,G,I; USD400 total/USD200 model ceilings preserved; selected local app only | Full cost/bills, host capacity at 1/2/4/8 arrivals, throughput and 2-hour health not established |
| Later work and locked sources | Master §10, Appendices H,I,J; 89 protected hash checks; original exports and study files | SFT/DPO/LoRA, learned ACC, class GPUs and live correspondence remain separately gated |

The Master’s static Abu Dhabi/IFM reference scenario remains distinct from separately approved local Dubai/temporary OpenAI prototype settings. Those local exceptions do not revise the Master or prove served-model suitability. This inspection instance has no configured provider.

The supporting academic overview is a dated current four-role projection. The supplementary illustrative appendix still contains older five-role artwork, separate from the active Master and operative contract; it is not evidence of a restored standalone Qualification Agent. Original approved figures/exports are preserved, not silently redrawn or reissued. No current v3.0 PDF/PPT has been generated.

The running private case has no supplier verdicts. New failure scenarios are exercised in disposable source-backed API cases, not fabricated into the user's case. Browser/native API verification proves deployed source, controls, navigation and preserved records; it is not a rerun of the original SOW or an independent assessment. No provider call, live collection, message, purchase, new permission/allowance, worker, push or merge is performed.

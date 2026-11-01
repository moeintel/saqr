# Integrity remediation second pass · 1 November 2026

The requested double-check found four missed issues in the first remediation. They are repaired within the existing approval for source applicability, validity and current results. The earlier engineering closure was too broad: the original tests passed but did not cover these counterexamples. This record supplements, rather than replaces, the [first audit](../integrity-remediation-2026-11-01/REPORT.md).

Baseline: `e8fcbfd481b44db1dcd2984debbdb10ae9ffb652`. Branch: `codex/integrity-remediation`. Authority: the user's approval of all five recommendations and the full plan, followed by “double check”; see the preserved [approval](../integrity-remediation-2026-11-01/APPROVAL.json). No new product scope, proposal change or operating permission is inferred.

## Findings and corrections

| Finding | Before | After | Approved scope |
| --- | --- | --- | --- |
| R1 · Offer-bound facts | A supported capacity or other non-price fact explicitly attached to an expired or unresolved quotation could still pass Qualification and preference scoring. Invalid quotation source fields also failed to invalidate that fact. | Every offer-bound fact requires a current quotation and supported source fields. The result becomes Unknown with the original evidence reference; independent company facts retain their own validity. | D2/D3, F03–F05 |
| R2 · Malformed units | A numeric unit could raise an AttributeError; false/empty containers could masquerade as an absent unit. | Non-text units remain readable but yield Unknown with an explicit reason. No old record is rewritten. | D1/D2, F03/F06 |
| R3 · Timezone interpretation | UTC+4 could become plain UTC; Etc/GMT+4 lost its offset; a second conflicting timezone or ambiguous local clock time could be silently accepted. | Whole UTC/GMT offsets require ±HH:MM. Exact IANA names retain their meaning. Conflicting declarations, timestamp/zone disagreement and ambiguous or nonexistent daylight-saving times need clarification. Valid neighboring examples retain exact boundaries and timestamp equality. | D3, F04/F05 |
| R4 · Settings authority | Settings → Sources still presented Master v2.9 as the approved project authority; its source definition retained the old five-role list. | The citation and hash point to the exact locked Master v3.0; Settings role metadata derives from the existing single role contract. | D5/F11 and required current-view synchronization |

The controls revision is now `2026-11-01-source-bound-current-results-r2`. Saved results from the first implementation become historical until explicitly reevaluated. Source rows, saved verdicts, identities, original usage and uncertain effects remain unchanged. No SQL migration is added.

Required synchronization includes the shared fact evaluator, validity parser, fingerprint revision, architecture/runbook/status, shared Qualification and Commercial help (also used by Settings/About), the current Settings authority citation and role metadata, and regression coverage. The original commit preserves every prior byte. Other views, reader design/artwork, roles, methods, locked sources and operational settings are outside this correction.

## Verification

The focused remediation checks pass: **85 backend tests**, including **37 second-pass cases** and the existing snapshot, publication, independent-minimum and semantic checks. Final checks:

| Check | Result |
| --- | --- |
| Complete backend inventory | 3,176 unique tests across 192 files; all files allocated once and matched to independent collection. |
| Backend | **3,174 passed, 2 existing skips, 0 failures/errors** across four isolated pytest processes. |
| Web | **1,082 passed**, no failures/skips; syntax and production build pass. |
| Protected sources and exports | **89/89 hashes match**: current Master, preserved v2.9, brand and architecture style. |
| Recovery and native display | 178 rows / 107 tables preserved, exact uncertain holds retained; Master v3.0 citation/hash visible in the native Settings card. |

The existing skips are the two preparation cases in `tests/unit/test_provider_effort.py:67` with no display-title derivative. All backend source and the 37-case recheck file remained unchanged through the final run. The final web run followed the Settings synchronization. A separate post-build packaged-document navigation check passed all 25 cases; those are already included in the complete suite, not additional unique tests. [VERIFICATION.json](VERIFICATION.json) identifies final results, source hashes and retained attempt logs. [CHANGES.json](CHANGES.json) and [source.patch](source.patch) identify the exact scope; all eleven changed predecessors are preserved in the hashed archive.

The original result record was also inspected independently: its 3,139 distinct backend cases comprise 3,137 passes and two existing skips, and all 24 retained verification artifact hashes match. All 36 original committed source hashes also match their first-remediation manifest. The new regression cases establish software behavior only. Settings checks verify the rendered source card against the active lock and exact file hash, and role metadata against the single role contract. Two older current-view expectations were updated from five roles/v2.9 to the already approved four-role/v3.0 authority; immutable historical expectations and source locks remain unchanged.

The first full backend attempt was deliberately interrupted to preserve date-only whole-day semantics across midnight daylight-saving changes; its partial outputs and interruption are retained and excluded from final counts. That attempt also encountered an older built guide before the web build; the completed build, final full backend suite and post-build navigation checks resolve that mismatch. Initial test development exposed two fixture mistakes (a quotation helper returns a tuple, and an empty commercial model is schema-valid); the retained attempt logs identify those corrections. The new Settings test was corrected to use the existing section route and Researcher role. The first web recheck found a documentation link before this successor report had been written. It is resolved by completing the linked report, without weakening the link test.

## Comparison with the Master core

Master v3.0 remains byte-identical. The four roles remain Sourcing Lead, Supplier Intelligence, Commercial Intelligence, and Supplier Engagement & Negotiation. Qualification is a separate capability inside Supplier Intelligence, not a fifth role. Brief, Research, Qualification, Comparison and Outreach remain independently usable. Coordination remains part of the Lead role.

The changes implement the existing evidence/currentness requirements in Master §§3.2 and 6 and Appendices A, B and F. They add no award, purchase, payment, supplier-message or sharing authority. The role contract, Model Service, controls, migrations, evaluations, separate NLP proposal/protocol, course map and protected source/export/brand/style files remain unchanged. The original [eleven-area Master comparison](../integrity-remediation-2026-11-01/master-core.json) retains its scope and acceptance limitations; R1–R4 qualify its first engineering-closure statement.

Independent research quality, the 40-episode/240-run study, reviewer custody, 80/90/95% quality targets, real-model reliability, full costs, faculty acceptance and target-host/recovery evidence remain outstanding. The disposable restore was repeated: all 178 rows across 107 tables match, and both uncertain reservations retain the exact AED 4.0000 hold. A fresh native browser check displays Master v3.0 with its exact path and hash in Settings Reference library; its screenshot is retained. The disposable app recorded zero model calls and zero outbound messages, then shut down and removed its temporary data. Earlier browser checks remain attributed to the first run. No private-instance upgrade, restart, live collection, external inference, message, purchase, deployment, push or merge was performed.

![Verified native Settings citation](verification/settings-master.jpg)

Source and documentation whitespace checks pass. Exact raw pytest logs/XML and the saved patch retain their original whitespace and are excluded from that formatting check; their byte hashes remain verified.

# Saqr integration repairs — 9 October 2026

**All 13 findings in the approved audit have been repaired and checked locally.** This closes audit A–M; it does not claim that every possible defect is eliminated or that live supplier operations are ready.

## What changed

| Audit | Repair | Verification |
|---|---|---|
| A · evidence access | Reuse checks permission to the source case before exposing a supplier or passage. | Scoped repository and authenticated API regressions. |
| B · saved answers | Answers persist with their questions, reach writing and Market Research context, and remain visible after resolution. Historical requirement versions stay unchanged. | Save/reopen, context invalidation, research prompt, migration backfill and desktop checks. |
| C · supplier identity | Unicode names survive matching. Conflicting websites preserve distinct companies; repeated identities remain idempotent. | Arabic and same-name company regressions. |
| D · tax totals | Reconciliation follows the explicitly cited before-tax or including-tax basis. An ambiguous basis remains a question. | Both tax bases, incorrect totals, invented-basis rejection and the original offer benchmark. |
| E · running settings | Settings separates running scope/session values from recorded policy. Supported session duration applies to new sign-ins and survives restart; incompatible scope changes fail validation. | Activation, new sign-in, restart and scope-boundary regressions. |
| F · independent work | Command, filters, case actions and journey summaries read independent specialist records. Only a valid worker lease means running research. | Queued/running/stopped checks plus desktop navigation and summary checks. |
| G · current qualification | Checks retain their input fingerprint, gates and time. Changed or expired inputs make earlier results historical. Empty mandatory checks cannot establish qualification. | Changed brief, expired evidence, empty checks, supplier portfolio and desktop regressions. |
| H · preference shortcuts | Case shortcuts and Settings save the same server preference. | Companion and motion changes survive reload and appear in Settings. |
| I · appearance | Settings inherits the selected workspace typography, surfaces, spacing and corners. | Six profile/canvas combinations and three text scales; no horizontal overflow. Light and dark screenshots inspected. |
| J · Qualification action | Qualification assesses supplier fit independently, without requiring comparison authority or generating a commercial decision package. | API and desktop checks, including stale-result refresh and journey synchronization. |
| K · model activity | Central trace includes saved research model requests with reported or estimated usage clearly distinguished. The original charge ledger remains authoritative. | Independent research trace regression; no duplicate charging path added. |
| L · writing allowance | Writing selects current relevant records, marks shortened excerpts and rejects input above 48,000 UTF-8 bytes before a model call. Paid failed responses retain their usage attribution. | Oversized-input/no-call and failed-response usage regressions. |
| M · current source | Source library derives its title from current source metadata; development assets require browser revalidation. | Source metadata regression, desktop inspection and running asset response headers. |

## Results

1. **211 backend tests passed.** The existing Starlette/httpx deprecation warning remains.
2. **62 frontend tests passed.** Syntax checks and the production build passed.
3. **20 desktop checks recorded.** Testing used an isolated temporary database and replay providers. The user's original tab, preferences and sourcing cases were not used as test data. Browser errors and warnings: zero.
4. **16/16 original-offer checks passed locally.** The three-page PDF retains 67 priced entries, 30 included components and 12 non-tax conditions. Source locations and arithmetic reconcile. AED and 14 May 2027 remain buyer planning assumptions, with supplier confirmation and the tax-base question preserved. This benchmark used zero model calls or external messages; private prices and passages are absent from the receipt.
5. **Runtime restart passed.** API and worker are healthy at port 4310. Migration 010 applied, and every previous value in the checked case, requirement, authority, supplier, evidence, quotation, message, document, run, question, configuration and preference tables survived. An ignored local database backup is retained under `var/run/`.

## Scope and preservation

The user approved “fix all” against [the 13-finding audit](../2026-10-09-codebase-integration-audit/AUDIT.md). [The approval record](APPROVAL_AND_BASELINE.json) preserves 170 baseline files with hashes. This repair changes 31 source, documentation and test files, including three new implementation/test files. Backend contracts, storage, workflows, API, frontend actions and projections, focused tests and implementation documentation were synchronized.

The locked v1.3 proposal, its source lock and brand lock remain byte-identical to the repair baseline. Exports and research claims require no change for these integration corrections. Live provider activation, mailbox delivery, model training/routing, retention deletion, supplier bulk merging, navigation redesign and phone/tablet layouts remain outside this approval.

Separate approved Market Research work was being implemented in the same checkout. Its method modules, supplier-question actions and explanatory UI were preserved and excluded from the repair patch. [REPAIR_DELTA.patch](REPAIR_DELTA.patch) records only this repair's changes. [CONCURRENT_WORKSPACE_DELTA.patch](CONCURRENT_WORKSPACE_DELTA.patch) records the observed differences from that projection in overlapping baseline files; it is not a complete change record for the other task. Applying both patches to the preserved baseline reconstructed the current checked files exactly. Both patches passed whitespace checks. Neither patch should be applied to this already modified working tree.

## Remaining live-work requirements

The live supplier-search service and Saqr mailbox connection still need their separate configuration and release gates. Supplier confirmation is still needed for assumptions and unresolved offer conditions. These checks establish local software behavior, not live search quality, supplier authority, faculty approval or production readiness. Existing assessments may require a fresh check because the corrected control basis invalidates earlier results; their history remains retained.

Evidence: [verification receipt](VERIFICATION.json), [offer benchmark](OFFER_BENCHMARK.json), [desktop checks](BROWSER_CHECKS.json), [runtime preservation](RUNTIME_PRESERVATION.json), [backend test log](backend-tests.log).

![Settings follows the shared Precision appearance](settings-after.png)

![Settings follows the shared Command dark appearance](settings-command-dark.png)

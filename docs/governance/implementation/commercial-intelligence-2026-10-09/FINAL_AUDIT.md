# Saqr: current context and implementation audit

Recorded 9 October 2026. The approved implementation is complete locally. Live market search and external supplier delivery remain unconnected or disabled.

## The user's intent to preserve

Saqr has one saved sourcing case and five specialists. Each specialist needs usable controls for its intended job. Commercial offer upload belongs to Commercial Intelligence; a shared upload box does not make the other specialists useful. Explain the product in plain language and keep its claims tied to actual code and evidence.

Latest correction, retained verbatim:

> not every agent needxs upload dudem i meant each agent can do their indeted job, brief can help do bla bla ,, market research can show me how it searches and what it can searchs.....etc make sure we are doing this properly dundemtlaly i dont want jargon

Latest audit instruction:

> ensure you dont lose context and keep auditng yourself

The commercial intelligence proposal supplies approved improvements, not independent product authority. The supplied commercial offer is a structural benchmark. Lecture 7 provides learning context; it does not dictate the architecture or establish a benchmark. Model training remains later work.

## Which document means what

| Representation | Current meaning |
|---|---|
| Master Proposal v1.2 | Current approved product specification, including the five agent workspaces and commercial offer review. |
| Master Proposal v1.1 | Preserved earlier authority. Its original bytes and lock remain unchanged. |
| Pasted Commercial Intelligence proposal | Ideas adopted within the approved scope: structured offers, costs, conditions, supported comparisons and useful questions. Unsupported scores, invented savings and broader rollout were excluded. |
| Current code and local UI | Implements the work described below. Actual source connections and test limits are stated separately from the proposal's intended capabilities. |

The current canonical source is `docs/reference/SAQR_MASTER_PROPOSAL_V1_2_2026-10-09.md`, SHA-256 `5121ed8283a7283a5fb4e1929c04048ad0e5fb2001b47a46b34b772962e97a68`. The previous source remains SHA-256 `60db9f3c802be73ececc0089ff2c5b404ad3e1ce73fcc0bdc6521ab1e9eeef2a`.

## What each agent does now

Open a saved case, select **Agents**, then choose a specialist. The sourcing desk also lets the buyer select a specialist and case directly.

| Agent | Its job | How it works | Buyer control and current limit |
|---|---|---|---|
| Sourcing Brief Agent | Make the purchasing need clear. | Propose requirements and missing questions from the buyer's description. Keep the draft separate from the saved brief. | Review and explicitly save a new requirement version. Drafting alone does not save it. |
| Market Research Agent | Find candidates and explain the search. | Show editable search terms, the actual connected source, saved attempts and candidate passages. | Add a candidate with its source. Live web search is not connected; the UI says so and returns no web results. |
| Qualification Agent | Check mandatory conditions. | Compare the current brief against supplier evidence and quoted facts, showing meets / does not meet / evidence needed. | Inspect sources and correct missing evidence. A low price cannot overcome a failed condition. |
| Outreach & Negotiation Agent | Prepare supplier requests and resolve missing terms. | Use the current brief and that supplier's unresolved terms to prepare requests, clarifications and revision messages; retain replies. | Edit drafts and use the existing controlled local mailbox. External supplier delivery remains disabled. |
| Commercial Intelligence Agent | Understand an offer's costs and open questions. | Read source-linked lines and conditions, calculate costs in code, inspect overlaps and compare genuinely equivalent supported observations. | Upload, review source passages, correct charging interpretations and record a quotation revision. Recording does not approve or send the offer. |

Internal route and database identifiers still use `comparison` for compatibility. The active user-facing fifth-agent name is **Commercial Intelligence Agent**.

## Commercial handling verified

1. The supplied event-production offer yielded **67 priced lines, 30 included components and 11 categories**. Subtotal, management fee and conditional tax calculations reconciled. Currency was unstated and remained unknown. Unclear package coverage remained a question. The result stayed **HOLD** and was ineligible for an automatic comparable recommendation.
2. A synthetic offer was uploaded, analysed, inspected through a cited passage and recorded as a new quotation revision through the browser. This ran in an isolated local database without external model credentials. No saved user case was used for test mutations.
3. Source checks reject unsupported passages and numbers. Package components cannot receive invented allocated prices. Benchmark observations need supported evidence, dates and equivalent scope, quantity, duration, unit and currency. Calculated opportunities are conditional, not realized savings.
4. Reviewed changes now update the saved assessment while preserving the original extraction. Repeated recording is idempotent; changing an already-recorded payload is rejected. Wrong supplier ownership, stopped work and changed case inputs are blocked.

The offer benchmark validates this document's structure and calculations. It does not establish accuracy across all offers, a live event-production category rollout or production readiness. The configured live K2 extraction path was not benchmark-validated in this change; deterministic table extraction and replay-model paths were checked.

## Synchronization and preservation

The current source, active project catalogue, copied proposal, Settings reference, current exports, brand role-name list and application labels use the approved naming. Previous exports were preserved under their adjacent `history/reference-v1.1/` directories. The current master PDF is a complete v1.2 text edition; the prior illustrated edition remains available in history.

The audit checked the previous source and lock, brand asset history, assessment files, research sections and 17 historical project decisions. Those boundaries remain unchanged. The earlier project audit was preserved and a new entry appended. No credentials, SQLite database or mailbox contents were added to tracked project files. No commit or push was performed.

The local API and worker were reloaded. A private SQLite backup was saved outside the repository. A before/after comparison confirmed that the four saved cases and all existing brief, supplier, evidence, quotation, message and document records remained unchanged.

## Checks and limits

| Check | Result |
|---|---|
| Backend test suite | 88 passed. One existing library deprecation warning. |
| Web syntax, tests and build | Passed; 42 tests. |
| Source and copied project hashes | Passed, including unchanged v1.1 and current v1.2 equality. |
| Current presentation | Six slides rendered and visually reviewed; package and layout checks passed. |
| Browser checks | Brief draft without automatic save, then explicit save as version 2 with open questions retained; honest retained research attempt; qualification; outreach controls; commercial upload, source inspection and quotation recording. |

Text-bearing PDFs, DOCX, XLSX, CSV and text are accepted up to 25 MB. Scanned pages need OCR outside this implementation. Workbooks use stored values and cached formula results; formulas are not executed. Table extraction is a labelled proposal and still needs review. The deterministic brief fallback is partial and can miss facts; its warning, editable fields and open questions remain visible until the buyer explicitly confirms them. Model extraction is not a completeness certificate.

One copied Markdown metadata line uses the canonical source's intentional hard line break; `git diff --check` reports its two trailing spaces. This is formatting, not a code defect.

## Self-audit corrections made

The initial universal-upload interpretation was superseded by the user's correction. The audit also caught and corrected stale reviewed assessments, the empty-brief recording error, changed-payload repeat recording, duplicated fallback attribution, obsolete export labels, accidental edits to historical wording, and unit-price labels on structured service offers. Historical exports outside the current naming scope were restored to their original bytes.

Resume from this record and the current v1.2 lock. For later changes, inspect the current code, show the bounded proposed change, preserve the previous version and follow the repository's approval rule. Do not treat passing checks, a configured model or a supplier-stated claim as evidence of production readiness or achieved research results.

Machine-readable evidence is retained beside this file in `APPROVAL_AND_BASELINE.json`, `FINAL_DIFF_AND_VERIFICATION.json`, `PRIVATE_BENCHMARK_RESULT.json` and `LOCAL_RELOAD_VERIFICATION.json`. Copy and export hashes are under `docs/governance/reference-v1.2/`.

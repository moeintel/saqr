# Commercial Comparison Agent Reconciled Draft

**Direct answer: your pasted text is more advanced in detailed commercial analysis. The locked source is stronger in decision methods, evidence rules and buyer control. The current code is a basic implementation of only part of either design.**

## Which version is more advanced

| Area | Your pasted text | Locked source | Current code | Which is more advanced? |
|---|---|---|---|---|
| Reading and analyzing the full offer | Detailed line items, five analysis dimensions and checks for overlapping charges. | Requires normalized, comparable offers, with less detail about individual commercial checks. | One quantity, unit price and delivery charge per supplier quotation; no full line-item analysis. | **Your pasted text** — deeper and more specific commercial analysis. |
| Calculations and commercial risks | Detailed tax, discount, fee, subtotal and payment/cancellation checks. | Requires deterministic arithmetic, commercial terms and documented costs. | Calculates unit price × quantity + delivery and checks basic eligibility/unknowns. | **Your pasted text** — a more complete proposed calculation and risk workflow. |
| Price benchmarking and savings opportunities | Explicit benchmark sources, comparison outputs and negotiation/saving opportunities. | Requires relevant, fresh pricing observations and supported outcomes. | Can retrieve permitted past evidence; no actual benchmark comparison or saving calculation. | **Your pasted text** — more detailed benchmarking features. Keep the locked source's evidence rules. |
| Choosing an offer using the buyer's priorities | Need, quantity, rate, structure and terms, plus a proposed health score. | Explicit mandatory gates, Total Cost of Ownership and buyer-defined evaluation criteria. | Applies mandatory gates, then recommends the lowest eligible comparable total; does not score preferences. | **Locked source** — stronger stated decision methods. A health score alone is not an improvement. |
| Evidence, current state and authority | Source/page links, confidence, audit trail and human approval. | Adds evidence status, freshness, versions, permissions, case consistency and a precise buyer mandate. | Implements parts of those controls, with quote-level sources and sandbox actions. | **Locked source** — stronger controls for reliable, authorized recommendations. |

**What I recommend:** use your pasted text for the detailed commercial-analysis features and the locked source for decision methods and control rules. That combination is the reconciled draft below. It is a proposed design; those features have not been built merely because they appear here.

The detailed reconciliation has the same **Which is more advanced?** column for every requirement. Agent naming is a wording choice. The proposed 0–100 score and APPROVE / NEGOTIATE / HOLD / REJECT labels add presentation features; they do not establish better reasoning until their rules are defined and evaluated.

This agent turns supplier offers into a transparent commercial recommendation for the buyer. Its detailed workflow implements the commercial reasoning role already described in Saqr's locked proposal. The approved name remains Commercial Comparison Agent. Commercial Intelligence Agent is an optional proposed rename.

This is proposed agent wording for review. Current code does not yet implement the complete pipeline below. The accompanying reconciliation records each implementation gap.

## 1 Purpose and authority

The Commercial Comparison Agent evaluates offers against the confirmed sourcing brief or specification, using mandatory conditions, documented cost scope and buyer-defined evaluation criteria. It normalizes supported terms, validates arithmetic, identifies non-equivalent offers and unresolved conditions, considers relevant documented lifecycle costs and explains supported options and commercial next steps.

It is one of Saqr's five existing specialist roles and uses the same durable sourcing case, evidence, current state, shared Model Service and ACC boundary. It does not create a separate commercial case or invent the buyer's requirements, priorities or risk tolerance.

The agent proposes clarification questions and negotiation opportunities. The Outreach & Negotiation Agent owns supplier communication and bounded negotiation under the mandate. Routine authorized messages do not require per-message approval; request changes, commercial commitments, exceptions and purchase decisions remain with the buyer. The current application permits local sandbox delivery only; this draft grants no live supplier authority.

## 2 Inputs and extraction

The analysis begins with a current case and confirmed requirements. Inputs may include permitted supplier quotations, proposals, reply content, revised offers and the SOW or specification. Text-bearing PDF, DOCX, text and CSV already have extraction support. Excel workbook support is a proposed adapter, not current functionality. Scanned or image-only offers need an approved readable-text path.

Optional historical POs, earlier quotations, tenders, frameworks, comparable institutional purchases, catalogues and external market records are usable only when access and intended use are permitted. Their availability is not assumed. Confirmed purchase observations remain distinct from quotations and recommendations.

Extract the supplied supplier identity, currency, categories, line descriptions, quantities, duration, units, rate basis, unit rates, quoted subtotals/totals, discounts, taxes, percentage or fixed fees, payment terms, exclusions, assumptions, validity, cancellation conditions and other material commercial terms. Service offers also need scope, deliverables, staffing, hours/days, milestones and exclusions where applicable. Do not infer missing facts or silently turn them into zero.

Every extracted value retains its original text, document or message ID, page or available source location, observation date, offer revision and evidence state. Extraction/model uncertainty is recorded separately from supplier-stated, supported, contradicted, superseded or unresolved evidence status. Where a source location or required fact is unavailable, state that explicitly.

## 3 Normalization and calculations

Normalize different supplier formats into a common commercial representation while retaining the original offer. A proposed line table contains category, item, description/scope, quantity, duration, unit, charging basis, unit rate, quoted total, recalculated total, currency, tax/fee treatment, source reference, evidence state, extraction uncertainty and unknowns. Comparable totals use a declared scope and documented adjustments.

The charging basis determines the calculation. For example, 170 people × 2 days × AED 180 per person per day equals AED 61,200 before any separately declared tax or fees. A per-person total must not be multiplied by duration again. Inconsistent or unclear units trigger clarification.

Deterministic Python rules calculate and validate multiplication, subtotals, declared discounts, percentage/fixed fees, declared tax treatment, category totals and per-unit measures. Compare supplier-stated totals with recalculated values and flag differences. Declare rounding rules. Never apply an unstated tax rate or assume a missing charge is included.

Currency comparisons retain original amounts and use a permitted documented conversion rate, date and basis when available. Without that basis, cross-currency totals remain unranked. Unit conversions likewise require a supported conversion basis and equivalent scope.

## 4 Commercial reasoning and methods

Apply mandatory conditions before evaluating preferences. Unsupported mandatory conditions remain unresolved; a low price or a strong average score cannot cancel a failed mandatory condition.

Assess each material line and the offer as a whole:

1. **Need and scope:** Does the line support the confirmed requirement? Are deliverables and exclusions equivalent across offers? Ask the buyer before changing the requested scope.
2. **Quantity and basis:** Are quantities, staffing, hours, days and allowances supported by the brief and internally consistent? Distinguish a factual mismatch from a judgment that needs buyer input.
3. **Rate and total:** Are the rate and comparable total supported by valid, comparable evidence? Being lowest among received offers does not establish market competitiveness.
4. **Structure and overlap:** Do separate lines, allowances and percentage fees appear to charge for the same work? A management fee alongside management staff is a potential overlap requiring explanation, not automatic proof of double charging.
5. **Terms and risk:** Are payment, advance, cancellation, escalation, validity, recurring costs, exclusions and other material terms compatible with the confirmed commercial requirements?

Use Total Cost of Ownership for the declared acquisition and relevant documented lifecycle cost scope. Use multi-criteria decision analysis for buyer-defined criteria only after mandatory gates. Record criteria, weights or ordering, normalization assumptions and missing information. Do not invent default preferences or claim lifecycle coverage beyond available evidence.

Potential flags include excessive or unusually low prices, vague lot pricing, unsupported allowances, duplicated scope, unclear fee bases, high advances, cancellation exposure, missing specifications, inconsistent units, material exclusions, recurring costs and escalation. Each flag links to its evidence and explains whether it is a confirmed discrepancy, supported risk or unresolved question. Critical/High/Medium/Low severity labels are proposed report detail and need an approved rubric.

## 5 Benchmark evidence

Select benchmark observations by permission, comparability, relevance, freshness and source quality. Prefer suitable verified institutional purchase history when available; also consider earlier comparable quotations/tenders, relevant frameworks, comparable institutions, supplier/catalogue prices and relevant UAE market evidence. A fixed source hierarchy must not override mismatched specifications, obsolete conditions or restricted use.

Every usable benchmark identifies source, observation date, quoted or purchased status, specification/scope, quantity or tier, unit, currency, tax/delivery/fee treatment, value or range, comparison basis, documented adjustments and uncertainty. Historical amounts are observations, not current supplier commitments.

A language-model estimate is an exploratory assumption, not a verified market benchmark. It cannot establish competitiveness, approval or a saving claim. If verified comparable pricing evidence is absent, benchmark support remains UNKNOWN and the recommendation explains the limitation.

## 6 Output and recommendation

Return an evidence-backed package with an executive summary, normalized offer lines, mandatory-gate results, declared comparable cost/TCO basis, material flags, supported benchmark comparison where available, buyer-criteria evaluation, assumptions, unresolved questions, proposed clarification/negotiation actions, recommendation and source links.

Report decision readiness separately from commercial next action. A supported package can be ready for buyer judgment while recommending negotiation; a package with material missing evidence remains incomplete. Do not map the current incomplete status to a supplier rejection.

APPROVE / NEGOTIATE / HOLD / REJECT are optional proposed recommendation labels requiring an approved rubric. If adopted, APPROVE means recommend buyer approval; it grants no award, purchase or payment authority. HOLD describes material unresolved conditions, and REJECT needs a supported buyer-rule or noncompliance basis. Retain the buyer's final decision separately.

Provide a saving opportunity range only when the baseline, equivalent scope, adjustments and arithmetic are supported. Label it conditional and show the calculation. Negotiated, accepted and realized savings are distinct outcomes requiring their own evidence. Missing supported savings remain UNKNOWN.

A 0–100 Commercial Health Score is excluded from the core draft. If separately approved, it requires explicit dimensions, weights, missing-data treatment, thresholds and validation. It must remain subordinate to mandatory gates, evidence and the detailed analysis.

## 7 Technical boundary and reusable knowledge

Use the shared Model Service for language understanding and proposed commercial reasoning. Use deterministic code for arithmetic, mandatory rules, permission/mandate checks and controlled execution. A model explanation must not rewrite authoritative quote fields, evidence, totals or buyer criteria. One validated runtime model is the initial boundary; additional model routing and specialization remain later work.

Extend existing JSON contracts, evidence records, quotation revisions, decision packages, audit events and context fingerprints rather than adding a parallel architecture. Preserve raw sources, extraction versions, normalized values, calculations, benchmark inputs, reasoning outputs, buyer corrections and authorized outcomes. New evidence or requirements invalidate earlier analysis until refreshed. Apply access and supplier confidentiality rules to any retrieval or proposed communication.

Retain permitted supplier discoveries, commercial observations, initial and revised offers and verified outcomes for later rechecking. Storage alone does not prove improving decisions. Final purchased prices and supplier performance require an authorized downstream source. Model adaptation, SFT/DPO/LoRA and learned ACC remain separate later capstone work.

## 8 Comparison agent subworkflow

Confirmed sourcing case and requirements → ingest supplier offer → extract with provenance → normalize equivalent scope → deterministically validate → assess commercial conditions and supported benchmarks → prepare recommendation and questions → hand permitted communication to Outreach → incorporate revised evidence → refresh analysis → buyer review.

An uploaded commercial proposal can start this agent's analysis when its case, requirements and authority are established. This entry path does not replace Saqr's full sourcing workflow or bypass qualification, evidence, ACC or buyer controls.

# Commercial Comparison Agent Reconciled Draft

**The strongest product choice is the locked decision and evidence foundation, strengthened by selected commercial-analysis features from your pasted text, built on the existing code. Neither written version should be adopted wholesale.**

“More advanced” here means more solid and more valuable for Saqr: it helps the buyer make a correct decision, makes that decision checkable, reduces avoidable buyer effort, and is feasible with the available data and current category. A longer feature list, a new name or an extra score does not earn a higher rating by itself. These are product judgments about expected value; authentic buyer results must establish the benefit.

## Which approach adds the most solid product value

| Area | Stronger choice for Saqr | Why it is more solid | Value added for the buyer | Priority |
|---|---|---|---|---|
| Correct and comparable offer amounts | **Combine your line-item analysis with the locked service scope and current deterministic code.** | Preserve the source, staffing, hours/days, deliverables, units and declared charges before calculating. Extend the existing calculation boundary. | Helps prevent a one-day service appearing cheaper than a two-day service, omitted fees and incorrect totals. | **Build first.** |
| Defensible supplier recommendation | **Use the locked gates, cost scope and buyer criteria; add your concrete commercial checks.** | Mandatory failures and material unknowns remain visible. Price, quality and delivery are assessed using the buyer's actual criteria. | Helps avoid choosing an unsuitable supplier or a superficially cheap offer; explains the trade-offs the buyer must decide. | **Build first.** |
| Useful risks and next actions | **Use your need/quantity/rate/structure/terms analysis within the locked evidence and Outreach rules.** | A suspected duplicate fee or risky term needs a cited reason and targeted question. Supplier responses can correct the finding. | Gives the buyer specific clarifications and negotiation actions, while limiting distracting false alarms. | **Build next**, once fields and calculations are reliable. |
| Credible benchmarks and savings opportunities | **Combine your benchmark outputs with the locked comparability, freshness and permission checks.** | Begin with authorized, comparable records. Missing benchmarks stay unknown; saving opportunities retain their baseline and conditions. | Supports defensible negotiation when evidence exists. Avoids treating stale prices or model guesses as achievable savings. | **Build next when suitable data exists.** |
| Scores, labels, renaming and broad integrations | **Defer the health score, rename and broad connectors. Add action labels only when they clarify the buyer's next step.** | These do not repair incomplete offers, weak evidence or incorrect calculations. A score needs tested weights and missing-data rules. | Keeps attention and implementation effort on accurate comparisons and actionable findings. Later additions must demonstrate extra benefit. | **Defer or validate first.** |

**The current code is a useful foundation, not a complete commercial analyst.** Its deterministic arithmetic, mandatory gates, explicit unknowns, quotation versions and source records should be retained and extended. Its simple price calculation and lowest-eligible-total recommendation are insufficient for the richer service analysis above.

**The product to aim for:** a buyer can see what each offer actually includes, verify the numbers and source, understand material risks, and take a justified next action. The reconciled draft below describes that target. The detailed reconciliation now gives every requirement a **Stronger for Saqr and value added** judgment, including where to retain existing code, combine approaches, defer a feature or reject weak evidence.

This agent turns supplier offers into a transparent commercial recommendation for the buyer. Its proposed workflow develops the commercial reasoning role already described in Saqr's locked proposal. The approved name remains Commercial Comparison Agent. Commercial Intelligence Agent is an optional proposed rename.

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

Support the formats present in authorized offers for the current category first. An additional file adapter is valuable when it removes real manual work and preserves reliable extraction. A model-supplied confidence number alone must not establish a field's correctness; show the source, unresolved ambiguity and review state.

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

Lead the buyer report with the recommended next action, the comparable amount and scope, and the few material reasons. Let the buyer inspect detailed lines and sources as needed. A longer report is useful only when its additional content helps a decision or resolves uncertainty.

## 7 Technical boundary and reusable knowledge

Use the shared Model Service for language understanding and proposed commercial reasoning. Use deterministic code for arithmetic, mandatory rules, permission/mandate checks and controlled execution. A model explanation must not rewrite authoritative quote fields, evidence, totals or buyer criteria. One validated runtime model is the initial boundary; additional model routing and specialization remain later work.

Extend existing JSON contracts, evidence records, quotation revisions, decision packages, audit events and context fingerprints rather than adding a parallel architecture. Preserve raw sources, extraction versions, normalized values, calculations, benchmark inputs, reasoning outputs, buyer corrections and authorized outcomes. New evidence or requirements invalidate earlier analysis until refreshed. Apply access and supplier confidentiality rules to any retrieval or proposed communication.

Retain permitted supplier discoveries, commercial observations, initial and revised offers and verified outcomes for later rechecking. Storage alone does not prove improving decisions. Final purchased prices and supplier performance require an authorized downstream source. Model adaptation, SFT/DPO/LoRA and learned ACC remain separate later capstone work.

## 8 Comparison agent subworkflow

Confirmed sourcing case and requirements → ingest supplier offer → extract with provenance → normalize equivalent scope → deterministically validate → assess commercial conditions and supported benchmarks → prepare recommendation and questions → hand permitted communication to Outreach → incorporate revised evidence → refresh analysis → buyer review.

An uploaded commercial proposal can start this agent's analysis when its case, requirements and authority are established. This entry path does not replace Saqr's full sourcing workflow or bypass qualification, evidence, ACC or buyer controls.

## 9 How added product value should be checked

The following are proposed product acceptance checks for this commercial-agent work. They do not replace Saqr's controlled research protocol or establish measured benefits.

| Intended benefit | Evidence that would support it |
|---|---|
| Less manual offer review | Compare buyer review and correction time on the same permitted offers against the existing workflow; include time spent fixing extraction errors. |
| More accurate comparable amounts | Check normalized scope, units, inclusions and deterministic totals against reviewed reference values, including missing charges and inconsistent supplier arithmetic. |
| Useful commercial flags | Have a procurement reviewer assess whether each material flag is supported and actionable. Count false alarms and missed material issues as well as accepted findings. |
| Better justified recommendations | Check that mandatory failures cannot be overridden, unknowns remain visible, buyer criteria are followed and material conclusions lead back to the correct source/version. Buyer agreement alone is not factual proof. |
| Credible commercial value | Track clarifications resolved and supported changes between initial and revised comparable offers. Distinguish conditional saving opportunities, negotiated reductions and authorized purchase outcomes. |

# Commercial Agent Reconciliation

**For detailed commercial analysis, your pasted specification is more advanced. For decision methods, evidence quality and buyer authority, the locked source is stronger. The current code implements a basic subset of both.**

The final column in every requirement table now names the stronger version and explains why. “More advanced” compares the written designs; it does not mean their proposed features are implemented or have proven better results. The reconciled specification combines the detailed commercial checks from your text with the locked source's decision and control rules.

The Commercial Comparison Agent already has an approved commercial reasoning role: normalize offers, consider documented lifecycle costs, apply the buyer's criteria and explain an evidence-backed recommendation. The supplied text makes that role more concrete. Current code implements a much smaller part: mandatory gates, a simple price calculation and the lowest eligible comparable total.

The reconciled draft keeps the approved agent name, the durable sourcing case, the five existing roles, shared Model Service, ACC boundary and buyer authority. It treats detailed offer analysis as this agent's subworkflow. The rename, numerical health score and four recommendation labels remain optional changes requiring a separate bounded decision. This review does not apply any product change.

## 1 Authority and evidence

| Authority | Exact reference | Meaning for this agent |
|---|---|---|
| Locked proposal v1.1 | Sections 2–5; SHA-256 60db9f3c802be73ececc0089ff2c5b404ad3e1ce73fcc0bdc6521ab1e9eeef2a | Controls the role, sourcing scope, methods, authority and evidence rules. The hash matches the source lock. |
| Supplied text | Preserved as ORIGINAL_PASTED_TEXT.txt | A proposed detailed agent specification; it does not establish implemented capabilities or approved renaming. |
| Current implementation | Comparison agent, quotation contract, parser, workflow, evidence reuse and buyer UI | Establishes the available local behavior. Generic JSON storage and model-written explanations do not establish commercial analysis. |

Source references used below:

- [Locked scope and workflow](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/docs/reference/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md:129>), [knowledge and commercial evidence](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/docs/reference/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md:207>) and [agent methods and authority](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/docs/reference/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md:401>).
- [Comparison implementation](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/agents/commercial_comparison.py:27>) and [total calculation](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/domain/models.py:71>).
- [Quotation contract](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/contracts/schemas.py:264>), [document parser](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/integrations/documents/parser.py:19>) and [upload behavior](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/api/app.py:946>).
- [Decision explanation through Model Service](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/workflows/case_flow.py:42>), [comparison persistence](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/workflows/case_flow.py:567>) and [permitted knowledge reuse](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/backend/src/saqr/evidence/reuse.py:16>).
- [Buyer comparison UI](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/web/src/comparisons/table.js:10>) and [current implementation status](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/docs/implementation-status.md:109>).

## 2 Requirement comparison

“Compatible detail” means a proposed way to fulfill the approved responsibility. It does not mean the detail is already locked, implemented or authorized for application. “Source gap” means current code does not yet fulfill a responsibility already present in the locked proposal.

### Role and inputs

| Pasted requirement | Locked proposal | Current code | Reconciliation | Which is more advanced? |
|---|---|---|---|---|
| Rename to Commercial Intelligence Agent | Explicitly names Commercial Comparison Agent. | Name appears in role module, workflow, repository and UI. | Keep the current name in the reconciled draft. Present the rename separately. | Neither — a different name adds no capability. |
| Read, normalize, validate, analyze and recommend | Includes normalization, TCO, buyer-defined MCDA, assumptions, uncertainty and decision support. | Mostly deterministic gating and lowest eligible comparable amount; optional model narrative explains existing results. | Expand the detailed specification of the existing role; do not describe the role as arithmetic alone. | Your text — a more detailed commercial-analysis workflow. |
| PDF, Word, email, multiple offers and SOW | Requests, attachments, replies, quotations and service scope are within the design. | Text-bearing PDF and DOCX extraction, stored supplier replies, multiple supplier quotations and versioned requirements exist. Upload extracts text; it does not populate commercial quotation fields automatically. | Compatible inputs. Supply a confirmed brief or SOW, reviewed extraction and a current case as the analysis basis. | Similar intended coverage — current code supports only part of the extraction workflow. |
| Excel commercial offers | Primary document format is not locked to Excel. | CSV text is accepted; XLS and XLSX parsing are absent. | Compatible adapter work, explicitly missing. CSV is not Excel workbook support. | Your text — explicitly adds workbook support; it is not implemented. |
| Internal POs, old tenders, frameworks and external benchmarks | Historical quote observations and relevant source retrieval are planned; confirmed purchases require an authorized downstream source. | Permitted reusable evidence is retrieved by category and jurisdiction. No PO/framework connector or benchmark comparison is implemented. | Treat these as optional permitted sources. Do not assume MBZUAI access or add broad ERP integration. | Your text — names a wider set of benchmark inputs; access and integrations are still missing. |
| Procurement rules and thresholds | Mandatory conditions, mandate, limits and buyer criteria are central. | Requirement gates, mandate and completion thresholds exist. Broad procurement policy ingestion and commercial scoring thresholds do not. | Use explicit buyer-supplied rules. Add new rules only within approved scope. | Locked source — clearer mandatory conditions, buyer criteria and authority limits. |

### Extraction and normalization

| Pasted requirement | Locked proposal | Current code | Reconciliation | Which is more advanced? |
|---|---|---|---|---|
| Supplier, currency, categories and line descriptions | Source-linked offers, supplier identity and specifications required. | Supplier and currency fields exist; no structured commercial line-item collection exists. | Compatible detail; introduce a line schema rather than treating one aggregate quotation row as a complete offer. | Your text — explicitly defines detailed offer lines. |
| Quantity, duration, units, rates and totals | Quantity/tier, units and comparability required. Services need scope, staffing, hours, milestones and exclusions. | One integer quantity, unit price and delivery charge. No duration, fractional quantity, staffing or unit-rate basis in the typed quotation contract. | Source gap for service comparison. Declare the charging basis before calculating or comparing. | Locked source — fuller service-scope requirements; your text adds the detailed line table. |
| Discounts, taxes and management fees | Quoted tax treatment and documented relevant costs are required; specific fee schema is not locked. | These can be stored in arbitrary terms JSON, but the comparison does not evaluate them. | Preserve quoted treatment and add explicit commercial fields. Stored text is not a validated cost. | Your text — more explicit fee, discount and tax analysis. |
| Payment terms, assumptions, exclusions, cancellation and other conditions | Payment terms, exclusions and offer conditions are explicitly part of quote records. | Arbitrary terms JSON exists; no specialized assessment is performed. | Payment/exclusion assessment is a source gap; cancellation/fee analysis is compatible detail. | Your text — more specific commercial-term and cancellation checks. |
| Exact source text and page for every field | Claim-specific passage/page, source, time, scope and version are required. Evidence state is separate from extraction/model uncertainty. | Evidence has passage and optional page; quotations carry one source evidence ID. PDF parser joins pages into text without retaining a structured page map. | Source gap. Retain field-level references, not just one link for the whole quotation. Record unavailable locations explicitly. | Your text — explicitly requires a source for each extracted field; retain locked status/version controls. |
| Standard commercial schema with confidence | Offers must be normalized without deleting originals. Separate uncertainty is part of the evidence design. | A small supplier-level quotation schema exists. No per-field uncertainty or full normalized line table. | Add evidence state, unknowns, charging basis and quoted/recomputed/comparable totals. Confidence never replaces evidence. | Your text — a more explicit normalized line schema; retain locked evidence-state rules. |

### Calculations and commercial reasoning

| Pasted requirement | Locked proposal | Current code | Reconciliation | Which is more advanced? |
|---|---|---|---|---|
| Deterministic arithmetic | Explicit arithmetic and units belong in conventional code. | Decimal unit price × integer quantity + delivery. Unknown delivery stays unknown. | Retain the boundary. Add quantity/duration/subtotal/tax/discount/fee checks from declared rules, never inferred assumptions. | Your text — a wider proposed calculation set; both designs agree code must calculate. |
| Flag arithmetic inconsistencies | Accurate, traceable comparisons required. | No typed supplier subtotal/total to check against computed values. | Compatible detail and implementation gap: preserve quoted totals separately from recalculated totals. | Your text — explicitly checks supplier-stated arithmetic against recalculated values. |
| Currency normalization | Original amount plus conversion date/rate required. | Different currencies block final ranking; no FX conversion is performed. | Existing blocker is appropriate until documented conversions are available. Do not silently compare mixed currencies. | Locked source — explicitly requires original amount and conversion rate/date. |
| Need and quantity reasonableness | Request and mandatory conditions control the comparison. Buyer priorities cannot be invented. | Requested quantity and MOQ checked; no line necessity or service-volume reasoning. | Compare against confirmed need. Challenge inconsistent amounts; ask the buyer before changing scope or quantities. | Your text — deeper line-by-line need and volume analysis; locked buyer scope still controls it. |
| Rate competitiveness | Relevant, fresh, comparable history can support decisions. | Eligible totals sorted; no unit-rate benchmarking. | Separate cheapest received offer from competitive market pricing. Attach comparable evidence to any rate judgment. | Your text — a more explicit competitiveness assessment; current code only ranks received totals. |
| Cross-line overlap and management fee duplication | Service scope and documented lifecycle costs matter; exact overlap heuristic is not locked. | No cross-line commercial model or overlap detection. | Compatible detail. Flag potential overlap and request clarification; do not declare a percentage fee a duplicate automatically. | Your text — adds explicit reasoning across lines and fee structures. |
| Commercial terms and lifecycle costs | TCO includes relevant documented lifecycle costs; MCDA follows mandatory gates and uses buyer-defined criteria. | Calculation is acquisition amount plus delivery. Nonmandatory preferences are skipped. | Source gaps. Declare TCO scope and buyer criteria; do not describe the existing price sorter as full TCO or MCDA. | Locked source — stronger stated methods: TCO and buyer-defined criteria after gates. |

### Benchmarks and risks

| Pasted requirement | Locked proposal | Current code | Reconciliation | Which is more advanced? |
|---|---|---|---|---|
| Fixed seven-level benchmark hierarchy | Relevance, freshness, comparability and permissions control reuse; no exact seven-level ranking. | Reusable evidence candidates require rechecking; compare() does not consume a benchmark dataset. | Prefer relevant verified institutional history when available. Do not rank incomparable or stale data above a current comparable source merely because it is internal. | Locked source — comparability and freshness are stronger rules than a rigid source ranking. |
| Source, date, value/range, basis and confidence | Provenance, time, scope, conditions and uncertainty are already required. | Generic evidence supports some metadata, but no benchmark record/comparison workflow. | Compatible benchmark detail. Record quoted versus purchased prices separately and preserve comparison adjustments. | Your text — a more explicit benchmark record; retain locked provenance and freshness rules. |
| LLM estimate as fallback benchmark | Model memory is not an authoritative supplier or price database. Missing evidence must stay explicit. | No LLM benchmarking exists. | Keep an estimate only as a clearly labeled exploratory assumption, if later approved. It cannot establish competitiveness, savings or approval; absent verified benchmark remains UNKNOWN. | Locked source — stronger evidence standard; model memory cannot establish a current market price. |
| Expensive/low prices, lot pricing, duplicated scope and fees | Non-equivalent offers, relevant risk and uncertainty belong in the role. | Eligibility, missing terms, quantity, MOQ and expiry checks; no detailed price/overlap risk classifier. | Compatible detail. Tie flags to stated scope and comparable evidence; distinguish suspicion from confirmed error. | Your text — more explicit commercial risk checks. |
| Advances, cancellation, allowances, exclusions, recurring costs and escalation | Payment/exclusion and documented lifecycle conditions already in scope. | No specialized terms or lifecycle risk evaluation. | Source gaps plus compatible detail. Record material unknowns and escalation questions. | Your text — more specific terms and hidden-cost checks; TCO remains the locked method. |
| Critical/High/Medium/Low flags | Exact severity taxonomy is not locked. | Gate states pass/fail/unknown and unknown lists exist. | Proposed report detail. Severity rules need a declared buyer/category basis; mandatory failures and unresolved facts stay separate. | Neither yet — extra labels improve organization only after a severity rubric is defined. |

### Recommendations and learning

| Pasted requirement | Locked proposal | Current code | Reconciliation | Which is more advanced? |
|---|---|---|---|---|
| APPROVE / NEGOTIATE / HOLD / REJECT | Evidence-backed recommendation or incomplete package; buyer retains decisions. | decision_ready/incomplete with a selected supplier or missing-evidence reason. | Keep readiness separate from commercial advice. Four action labels are optional. If adopted, APPROVE must mean recommend buyer approval, never actual authorization. | Neither yet — more labels do not establish better decisions; keep readiness and buyer authority separate. |
| Rationale, issues, questions and negotiation actions | Supported options, assumptions, unresolved questions and recommendation required. Outreach owns supplier exchanges. | Reason, mandatory gates, unknowns, source links and templated clarification from failed/unknown conditions exist. | Extend structured analysis. Comparison identifies questions and opportunities; Outreach handles sending and negotiating under the mandate. | Your text — a more explicit action-oriented analysis package; locked Outreach ownership remains. |
| Saving range | Intended savings must be measured, not assumed. | No supported saving calculation. | Only provide a conditional, reproducible opportunity range against a declared comparable baseline. No generic AED 60k–100k claim or realized saving before an observed outcome. | Your text — adds a useful conditional opportunity calculation; locked evidence rules are essential. |
| 0–100 Commercial Health Score | Buyer-defined MCDA is present; no health score, weights or score thresholds are locked. | No score. | Defer from the core reconciliation. A future score needs approved weights, missing-data treatment and validation, and must not conceal a failed gate. | Neither yet — a score is an extra feature, not proven better analysis; weights and validation are missing. |
| Executive summary, full table, flags, benchmarks and clarification package | A decision-ready package is approved; exact sections are implementation details. | Supplier-level table, recommendation, unknowns and evidence drawer; optional model explanation. | Compatible richer report structure. Clearly mark unavailable benchmarks/analyses; avoid claiming every displayed section has been implemented. | Your text — more specific buyer-facing commercial outputs. |
| JSON, audit trail, source links and explicit unknowns | Versioned evidence, actions, decision packages, permissions and corrections required. | JSON APIs, evidence/documents, quote revisions, audit events, drafts and fingerprints exist. No field-level commercial extraction/benchmark audit. | Reuse existing storage/control boundaries; extend them only for approved behavior. Source UNKNOWN corresponds to null/unknown in existing contracts. | Locked source — fuller versioning, permissions, durable records and decision provenance. |
| Human approval before any communication | Routine outreach and bounded negotiation need no per-message approval inside the mandate; changes, commitments and exceptions remain with the buyer. | Only sandbox delivery enabled; templates are controlled by mandate and current state. | Comparison cannot send. Preserve Outreach mandate authority and buyer commitments; do not introduce blanket per-message approval. | Locked source — more precise autonomy and buyer authority; blanket approval adds friction. |
| Institutional learning and supplier performance | Reuse is distinct from training. Confirmed purchases/performance require an authorized downstream source; capstone adaptation is later work. | Saved observations and permitted reuse; no outcome integration or automatic model training. | Retain factual history and corrections. Do not claim automatic learning, observed savings, final purchase prices or supplier performance. | Locked source — clearer separation of saved observations, verified outcomes and later training. |
| Upload-first V1 journey | Comparison is part of one durable sourcing case. | Case already holds requirements, suppliers, offers, evidence and decision packages. | Valid as this agent's internal entry path. Use confirmed case requirements, then ingest, analyze, clarify and review; do not replace the full product journey. | Similar — your flow is a useful commercial-agent subworkflow within the locked case. |

## 3 Concrete reconciliation choices

| Supplied wording | Proposed replacement | Reason |
|---|---|---|
| Rename the existing Commercial Comparison Agent to Commercial Intelligence Agent | Keep Commercial Comparison Agent; its remit includes evidence-based commercial intelligence. Rename remains an optional separate proposal. | Preserves the locked role while capturing the intended richer capability. |
| It should not simply compare supplier quotations | Normalize offers, apply mandatory conditions, assess documented costs and buyer criteria, identify non-equivalence and uncertainty, and recommend supported commercial next steps. | Gives positive, concrete responsibilities already supported by the locked role. |
| Use evidence in the following priority | Use permitted evidence according to comparability, relevance, freshness and source quality; prefer suitable verified institutional purchase history where available. | A stale internal PO does not outrank a current comparable market quote by default. |
| LLM estimate only as the lowest-confidence fallback | An LLM estimate is an exploratory assumption, not a verified benchmark. Missing verified pricing evidence stays UNKNOWN. | Keeps model memory separate from commercial evidence. |
| Output one clear decision: APPROVE / NEGOTIATE / HOLD / REJECT | Report readiness and supported commercial next action separately; optional action labels remain subject to an approved rubric. | Avoids collapsing incomplete evidence, noncompliance, buyer approval and agent recommendation into one label. |
| Human approval is mandatory before supplier communication | The comparison agent proposes questions and actions. Outreach handles permitted routine communication and bounded negotiation under the mandate; changes, commitments and exceptions require buyer authority. | Preserves both specialist ownership and the locked authority boundary. |
| Primary V1 User Journey: Upload commercial proposal … | Comparison-agent subworkflow: confirmed case requirements → ingest offer → extract → normalize → validate → assess/benchmark when supported → propose clarification or negotiation → update evidence → buyer review. | The user's clarification limits this flow to the commercial agent. |
| Over time Saqr should learn normal pricing and performance | Retain permitted, source-linked observations and authorized outcomes; reuse after freshness/comparability checks. Reviewed training remains separate later work. | Keeps observation, reuse, evaluation and model training distinct. |

The complete reconciled wording is in [RECONCILED_AGENT_SPEC.md](</Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr/docs/reviews/2026-10-08-commercial-agent-reconciliation/RECONCILED_AGENT_SPEC.md>). PASTED_TO_RECONCILED.diff preserves the exact textual before/after. Neither changes the canonical source.

## 4 Code priorities and affected representations

The proposed implementation order is bounded to this agent. These are review priorities, not authorization to implement them.

1. **Make the current category comparable.** For event photography in Abu Dhabi, declare scope/deliverables, hours or days, staffing, units, add-ons, rights, tax treatment and exclusions as applicable. Add normalized line items and field provenance through the existing parser, contract, repository and comparison boundary. Preserve the current aggregate fields for compatibility until an approved migration defines their transition.
2. **Validate the declared costs.** Extend Decimal arithmetic for rate bases, supplier totals, discounts, fees and taxes. Keep unknown charges explicit. Assess supported material terms and report comparable versus conditional amounts. FX remains blocked without an approved documented rate/date input.
3. **Complete the approved recommendation methods.** Add declared TCO scope and buyer-defined criteria after mandatory gates. Preserve readiness separately from preference ranking. Extend structured questions through the existing Outreach handoff. Recheck fingerprints before saving or actioning updated analysis.
4. **Add permitted benchmark comparison.** Reuse the existing permission/freshness boundary; begin with supplied authorized records. Add comparability and source/date/basis adjustments. Do not assume institutional data access or introduce broad procurement integrations.
5. **Decide optional features separately.** Rename, four action labels, health score, broad data connectors and automated downstream performance feedback need their own exact scope and validation. They are excluded from the core draft.

### Required synchronization if agent behavior is approved

| Representation | Relevant paths | Required synchronization |
|---|---|---|
| Agent semantics and deterministic calculations | backend/src/saqr/agents/commercial_comparison.py; domain/models.py; language/matching/gates.py | Implement only approved fields, calculation rules, gates, criteria and outputs. Keep provider access behind model_service. |
| Typed inputs and durable records | contracts/schemas.py; storage/repository.py; new additive migration if needed; existing 001_init.sql for reference | Persist original quoted values, normalized lines, field provenance, versions and approved analysis. Do not rewrite applied historical migrations. |
| Document ingestion and evidence | integrations/documents/parser.py; api/app.py; evidence/service.py; evidence/reuse.py | Add only approved adapters/source-location extraction and benchmark metadata. Reuse permission, case/supplier isolation and freshness rules. |
| Workflow and context | workflows/case_flow.py; context/builder.py; existing assessment/controller interfaces | Feed current versions and approved evidence to the commercial agent. Preserve ACC, controlled actions, mandate and Outreach ownership. |
| Buyer views and API client | web/src/comparisons/table.js; cases/workspace.js; cases/presentation.js; api.js; styles.css as needed | Show actual available analyses, unknowns, sources and readiness. Any rich output or score changes the UI and needs matching approved scope. |
| Validation and honest implementation record | tests/unit/test_commercial_controls.py; tests/integration/test_case_api.py; test_upgrade_workflow.py; tests/security/test_knowledge_reuse.py; relevant web tests; docs/architecture.md; docs/implementation-status.md | Focused failure cases plus applicable backend/web checks. Report local behavior separately from authentic evaluation and live permission. |

### Conditional synchronization for wording or naming changes

If the approved change alters the locked description or name, preserve v1.1 and publish a separately controlled successor; do not simply replace its hash. Synchronize the canonical proposal, its governance record, architecture description and all live UI labels. Naming locations include the comparison role module, workflow and repository mappings, web/src/cases/desk.js, components/workflow-view.js, secondary-views.js, settings-definition.js and settings-center.js. Renaming the Python filename and import path is optional; a label change does not require it.

The AI project copy must remain coherent when its source semantics change: web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md, the maintained project record and decision description, project-data.js, sourcing-production-data.js, sourcing-slides.js, the production information architecture/visual/compression records and the matching generated views. Refresh affected current PDFs, PowerPoint, download manifests and the AI project snapshot registry if their content changes. Inspect each assessment representation against its own approved requirements before modifying it. Historical v1.0, historical archives, immutable prior approval records and original faculty requirements remain preserved.

No optional cleanup, other agent rename, new agent/service, model routing, capstone training, mobile/tablet work, global navigation redesign, live supplier activation or institutional connector is included. A concrete application changeset must enumerate its actual files and preserve its predecessor before application.

## 5 Verification and practical conclusion

The locked source hash matches. The 13 existing focused tests for commercial controls, case API and knowledge reuse passed. They establish the existing baseline; they do not verify detailed commercial intelligence.

Three isolated deterministic probes make the gap concrete:

| Probe | Current result | Implication |
|---|---|---|
| AED 10 × 10 units, zero delivery; terms JSON declares quoted total 999, tax rate 5 and 100 percent advance | Total 100, decision_ready, no unknowns | Arbitrary terms are stored but not checked for arithmetic, tax treatment or payment risk. |
| Cheap offer with one-year warranty versus a more expensive offer with five-year warranty; five years is a nonmandatory buyer preference | Cheap offer recommended | The current implementation does not score nonmandatory buyer preferences. |
| Eligible AED and USD offers | incomplete; currency comparability must be resolved | The code blocks cross-currency ranking but does not convert currencies. |

These probes used synthetic in-memory inputs and did not alter sourcing cases. Raw verification facts are in VERIFICATION.json. The source copies and 487-file tracked baseline preserve the review inputs.

The correct reconciliation is a richer Commercial Comparison Agent under the existing authority and evidence design. Much of the intended reasoning is already part of the approved direction; the working comparison code remains an early, narrower implementation. Optional branding, scoring and action labels should not obscure the missing service schema, provenance, TCO, terms and buyer-criteria behavior.

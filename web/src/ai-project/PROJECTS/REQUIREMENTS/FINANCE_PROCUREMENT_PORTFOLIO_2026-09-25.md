# Finance and procurement operations portfolio

Reviewed 25 September 2026. New proposals, not deployments or selected assessments.

## Scope and preservation

Student instruction: “iwant better projects (dont touch the sourcing one) that is finacne and procurement opersions”. Replace eleven candidates with distinct operational applications. Preserve sourcing’s maintained record, complete original proposal and all four PDFs byte-for-byte. The previous eleven records and their PDFs are frozen in [the archive](/PROJECTS/ARCHIVE/BEFORE_FINANCE_PROCUREMENT_REBUILD_2026-09-25/README.md); saved decisions retain their original IDs.

An optional grouping question was asked. Pending an answer, prioritize the newly requested domains and retain twelve options in four business groups. Keep the four AI topics as honest supporting labels, with no dedicated inference contribution. This is a stated implementation assumption, not invented explicit authorization for a new topic quota.

## Personal basis and practical priorities

Use the previously reviewed chat evidence in [the background audit](APPLIED_USE_CASE_EVIDENCE_2026-09-24.md): housing periods, funding and deductions; insurance tender service coverage; negotiation savings and added scope; framework agreements and SOW clarification; supplier-source authority. No private records, employer identity or unverified work responsibilities are imported.

Closest documented practical connections: cost allocation, service-bid comparability, contract-charge assurance, service acceptance and savings assurance. AP, formal close, treasury and master-data ownership are inferred application extensions and are labelled as such.

## Research standard and novelty screen

The vLLM analogy is a thinking standard: name the bottleneck, propose a structural mechanism and isolate its effect in a fair experiment. These are not claims of PagedAttention-scale innovation. All eleven new options have a provisional screen of 5/10 because each proposes a moderately differentiated, falsifiable mechanism beyond its commodity application. That score is conditional: a remaining failure against a well-configured ordinary solution has not been demonstrated. Do not increase scores to keep a weak idea; withdraw the method claim if its stated baseline wins.

Vendor sources demonstrate substantial existing capability, not an underserved market or an independently measured benefit. The focused review is not exhaustive and no system was reproduced. Public benchmarks are starting routes, not permission to claim access to organizational data. No pilot has been run.

## The eleven replacements

### Invoice exception investigation

**Practical purpose:** I want blocked invoices to reach the right resolution faster, with the missing document or decision made explicit instead of repeated email chasing.

**What is built:** An accounts-payable case desk that joins invoices, orders, receipts and correspondence, investigates the mismatch and prepares an evidence-backed resolution for approval.

**Connection to experience:** Your SOW clarification and executive-approval work makes the distinction between agreed scope, delivered work and support for payment familiar. Direct AP ownership was not established in our chats.

**Bottleneck:** A numerical match cannot establish whether an ambiguous service was accepted; repeated investigation can reuse an obsolete explanation.

**Supporting hypothesis:** Represent each invoice line as a set of unresolved obligations and evidence dependencies. Learn which lookup or clarification is most likely to change a resolution, then invalidate only affected conclusions when a receipt or acceptance changes.

**Already tackled:** Oracle already supports invoice matching and a Payables Agent. FinBalance studies document-linked accounting and ledger feedback. The candidate difference is selecting evidence acquisition and recovering a live exception case, not matching or document extraction.

**Fair comparison:** PO/receipt tolerance rules plus a fixed exception checklist; a strong retrieval agent with identical documents; full case replay after every update.

**Attribution test:** Replace evidence-value selection with a fixed checklist while preserving the same line-state representation; separately remove selective invalidation.

**Reject if:** Drop the research claim if the checklist plus full replay resolves the same cases with comparable analyst time, or if the agent clears unsupported amounts more often.

**Data and access:** Use DocILE for extraction checks and the public APEX-Accounting development material for task design. Neither supplies a full disputed AP inbox. Obtain permission for anonymized invoice/PO/acceptance sequences and independent resolution labels; otherwise limit claims to a public-data demonstrator. Hold out complete suppliers and case histories, keeping every revision and generated variant of a case in one split.

**Sources:** [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [APEX-Accounting: accounting workflow benchmark](https://arxiv.org/abs/2607.27189), [Oracle: matching invoice lines](https://docs.oracle.com/en/cloud/saas/financials/25d/fappp/matching-invoice-lines.html), [Oracle 26c: Payables Agent](https://docs.oracle.com/en/cloud/saas/financials/26c/fappp/overview-of-payables-agent.html), [DocILE: document and line-item extraction](https://github.com/rossumai/docile).

### Month-end accrual and cutoff workspace

**Practical purpose:** I want month-end expense estimates to reflect what was actually delivered in the period, with a clear explanation of what changed when late evidence arrives.

**What is built:** A close workspace that reconciles service delivery, invoices and prior estimates into accrual working papers, proposed entries and a review queue.

**Connection to experience:** Your housing expense review concerned service periods, deductions and estimated amounts. This is a direct extension of that reasoning, without assuming you owned a formal month-end close.

**Bottleneck:** The latest document is not always evidence for the latest period, and overwriting an estimate can destroy the audit trail of the earlier close.

**Supporting hypothesis:** Separate when a document became known from the service period it describes. Link proposed entries to supporting claims and use learned temporal entailment to decide whether a late document changes recognition, measurement or only supporting detail.

**Already tackled:** SAP already automates PO accruals; BlackLine describes an accrual agent and auditable draft entries. FinBalance already links documents and ledger outputs. The open question is semantic treatment of late evidence across preserved close snapshots.

**Fair comparison:** Configured accrual rules with an as-of database and accountant checklist; latest-document RAG; full re-computation with the same documents.

**Attribution test:** Remove the known-at versus effective-period distinction, then remove learned revision-effect classification while keeping deterministic accounting calculations.

**Reject if:** Drop the additional memory method if explicit dates, a bitemporal database and full replay match its period accuracy and correction cost.

**Data and access:** Use public APEX-Accounting development tasks and FinBalance to reproduce document-linked accounting checks. A close-sequence study needs separately permitted service and late-invoice histories plus accountant labels; synthetic timing changes are diagnostic, not proof of close readiness. Split by organization scenario and full accounting period sequence; never train on a later revision of a held-out case.

**Sources:** [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [APEX-Accounting: accounting workflow benchmark](https://arxiv.org/abs/2607.27189), [SAP: purchase order accruals](https://help.sap.com/docs/SAP_S4HANA_CLOUD/0fa84c9d9c634132b7c4abb9ffdd8f06/92328b3f8d0141f3a3ad4df8e3fc2ca2.html), [BlackLine: agentic financial operations](https://www.blackline.com/agentic-financial-operations/).

### Bank and ledger reconciliation investigator

**Practical purpose:** I want reconciliation breaks explained and resolved with supporting records, including partial settlements, fees and credits that a simple amount match cannot explain.

**What is built:** A reconciliation workbench that proposes competing settlement explanations, verifies the arithmetic and asks for evidence when several explanations still fit.

**Connection to experience:** This uses your finance perspective on reconciling amounts to evidence. The particular settlement workflow is a proposed application, not a claim about duties documented in your chats.

**Bottleneck:** Multiple explanations can balance numerically; confident matching can hide semantic ambiguity rather than resolve it.

**Supporting hypothesis:** Generate candidate settlement graphs with deterministic amount constraints, then spend language-model effort on evidence that discriminates between remaining graphs. Return an unresolved set when the documents do not identify a unique explanation.

**Already tackled:** BlackLine already offers predictive matching and exception handling. FinBalance demonstrates document-grounding and aggregation failures. The candidate contribution is cost-bounded discrimination between competing valid match hypotheses.

**Fair comparison:** Exact and tolerance matching, a constrained matching solver with fixed narrative scoring, and a strong agent with executable ledger tools.

**Attribution test:** Keep candidate graphs fixed and replace evidence-directed search with random or fixed-order inspection; separately remove the explicit ambiguity set.

**Reject if:** Drop the search policy if a deterministic solver plus fixed text scoring yields equal false-match risk at lower total review cost.

**Data and access:** Inspect the public APEX-Accounting development cases and FinBalance document bundles. Neither establishes production bank-data coverage. Obtain permitted anonymized remittance and ledger groups for a real workflow pilot; keep generated ambiguity cases separate. Hold out payers and full settlement groups; keep repeated invoice references and all variants in the same split.

**Sources:** [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [APEX-Accounting: accounting workflow benchmark](https://arxiv.org/abs/2607.27189), [BlackLine: agentic financial operations](https://www.blackline.com/agentic-financial-operations/).

### Purchase commitments and cash visibility

**Practical purpose:** I want finance and procurement to see what has already been committed, what is likely to become payable and which changes affect the cash outlook without counting the same obligation twice.

**What is built:** A commitment workspace that links requisitions, orders, contract milestones, receipts and invoices into one evidence-backed obligation timeline and cash scenario.

**Connection to experience:** Your expense-period and funding-allocation questions support this application. Treasury forecasting ownership and access to ERP commitment data are not established.

**Bottleneck:** A changed document can refer to the same obligation under a new identifier, or to a genuinely additional commitment.

**Supporting hypothesis:** Learn links between partial, renamed and split obligations in documents, then enforce conservation constraints over their lifecycle. Propagate only supported timing or amount changes into the cash scenario and retain uncertain links for review.

**Already tackled:** SAP already updates commitments when a requisition becomes an order. The proposed work concerns ambiguous cross-document obligation identity under splits and amendments, not a new commitment ledger.

**Fair comparison:** ERP commitment transitions and explicit identifier joins, fuzzy matching plus lifecycle rules, and full-document agent replay.

**Attribution test:** Remove semantic identity links while keeping conservation checks, then remove the checks while holding extracted links fixed.

**Reject if:** Drop the learned identity layer if explicit joins and fuzzy matching with conservation rules handle held-out cases equally well, or if it increases missing commitments.

**Data and access:** Public contract notices show some awards and amendments, not a complete PR-to-payment history. Start with manually verified public contract episodes for language checks; a production claim needs permitted linked ERP exports and independent obligation labels. Hold out complete contracts and all their lifecycle events, with a time-based final evaluation.

**Sources:** [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [SAP: commitments from purchase requisitions and orders](https://help.sap.com/docs/SAP_S4HANA_CLOUD/bd39d476d1e34b48afed98759286efd6/a01315ea9245454aa85a2ec3389400b9.html), [UK Government: Contracts Finder](https://www.gov.uk/contracts-finder).

### Operating cost allocation and recovery

**Practical purpose:** I want shared operating costs allocated to the right period, funding source and beneficiary, with transparent deductions and a calculation that can be challenged and reproduced.

**What is built:** A cost-allocation workbench that converts approved allocation instructions into executable calculations and rebuilds affected schedules when occupancy, eligibility or funding rules change.

**Connection to experience:** This directly reflects your housing expense work on periods, deductions, allocation and estimates. All examples are generalized; no private amounts or employer records are reused.

**Bottleneck:** The hard error is often interpreting which cost, person or period a rule applies to, even when the spreadsheet arithmetic is correct.

**Supporting hypothesis:** Compile each textual allocation rule into a typed calculation node with evidence and scope. Use counterexample tests to distinguish plausible interpretations, then patch only the nodes affected by a revised instruction and verify conservation of total cost.

**Already tackled:** FinQA already uses executable programs for numerical reasoning and FinBalance uses ledger checks. The proposed difference is selective semantic program repair under changing allocation scope.

**Fair comparison:** An audited spreadsheet with explicit rules, deterministic allocation code and a strong code-generating agent with the same test suite.

**Attribution test:** Replace local program repair with complete regeneration under the same tests; separately remove counterexample selection.

**Reject if:** Drop selective synthesis if full program regeneration plus an ordinary test suite matches correctness and review effort, or if hidden manual rule coding explains the benefit.

**Data and access:** Use FinQA for program-execution foundations, not as a housing-allocation benchmark. Build an independently labelled rule-and-revision corpus from permitted public policies and practitioner-authored cases; a real operating pilot requires anonymized schedules and reviewer access. Hold out policy families and complete revision chains; keep counterfactual variants with their source case.

**Sources:** [FinQA: numerical reasoning in financial data](https://github.com/czyssrs/FinQA), [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [BlackLine: agentic financial operations](https://www.blackline.com/agentic-financial-operations/).

### Management variance investigation

**Practical purpose:** I want a management report to explain what changed in spend and what action is justified, without turning a plausible story into an unsupported cause.

**What is built:** A reporting workspace that reconciles budget and actuals, decomposes the variance and investigates documentary support for each proposed explanation.

**Connection to experience:** Your reporting and executive-approval work requires explaining cost changes and the value of added services. This proposal extends those documented tasks into recurring performance analysis.

**Bottleneck:** A correct variance total can still support a misleading explanation, especially after management assumptions or source files change.

**Supporting hypothesis:** Bind each narrative claim to a reproducible decomposition and explicit supporting evidence. Choose additional checks by materiality and uncertainty, distinguishing arithmetic attribution from a causal explanation that the documents cannot establish.

**Already tackled:** BlackLine already drafts variance commentary; FinQA and BigFinanceBench address financial reasoning and workflow evidence. The candidate is claim-level verification allocation with explicit unsupported-cause labels, not automatic commentary.

**Fair comparison:** A deterministic variance bridge with a reporting checklist, standard retrieval-augmented commentary and an agent with a fixed verification budget.

**Attribution test:** Replace materiality-aware check allocation with equal checks per claim; separately remove the numerical-versus-causal distinction.

**Reject if:** Drop adaptive verification if a fixed checklist reaches the same supported-claim coverage and material error rate at lower cost.

**Data and access:** Use FinQA and the published BigFinanceBench task structure for public financial evidence checks. Internal budget-versus-actual operations need separately permitted data and independent driver labels; public filings alone do not supply those labels. Hold out complete organizations and reporting periods; keep related tables, documents and revisions together.

**Sources:** [FinQA: numerical reasoning in financial data](https://github.com/czyssrs/FinQA), [BigFinanceBench: workflow-grounded financial research](https://arxiv.org/abs/2606.03829), [BlackLine: agentic financial operations](https://www.blackline.com/agentic-financial-operations/).

### Contract-to-invoice charge assurance

**Practical purpose:** I want billed charges checked against the terms that actually applied at the time, including amendments, thresholds and credits that are easy to miss across documents.

**What is built:** A commercial assurance workspace that turns contract terms into traceable charge rules, checks invoices and prepares a supported discrepancy pack.

**Connection to experience:** Your framework-agreement and multiple-SOW review is a direct match: authority, scope and precise wording determine which commercial term applies.

**Bottleneck:** Retrieving the latest rate is insufficient when an amendment applies only to one SOW, location or period.

**Supporting hypothesis:** Build a graph of clause authority, scope and effective dates. Learn entailment over competing clauses and their exceptions, then compile the selected terms into deterministic charge checks while preserving ambiguous applicability for review.

**Already tackled:** ContractNLI already identifies contract entailment and evidence; contract-management products already track obligations. The candidate difference is line-level applicability under partially overriding amendments with executable charge verification.

**Fair comparison:** A manually approved rate table and date rules, version-aware RAG, and full-contract review with identical calculation tools.

**Attribution test:** Remove scope edges while keeping dates, then remove temporal precedence while keeping scope; compare with full document replay.

**Reject if:** Drop the semantic memory claim if approved rate tables plus version-aware retrieval resolve the same cases, or if clause selection errors outweigh avoided overcharges.

**Data and access:** ContractNLI provides licensed NDA entailment data, not service-pricing amendments. Curate permitted public service agreements and amendments for clause labels; invoice/usage evaluation needs licensed examples or an approved anonymized contract-to-charge pilot. Hold out whole contract families and drafting templates; amendments of one agreement must never cross splits.

**Sources:** [ContractNLI: contract entailment and evidence](https://stanfordnlp.github.io/contract-nli/), [ContractBench: preserving observation contracts](https://arxiv.org/abs/2605.17281), [Oracle: how contract fulfillment works](https://docs.oracle.com/en/cloud/saas/sales/fasca/how-contract-fulfillment-works.html), [UK Government: Contracts Finder](https://www.gov.uk/contracts-finder).

### Service delivery and acceptance assurance

**Practical purpose:** I want to know whether contracted services were actually delivered to the agreed standard before accepting the milestone or recommending payment.

**What is built:** A service-assurance desk that compares contractual commitments with delivery evidence, identifies missing support and prepares a milestone acceptance pack.

**Connection to experience:** Your tender/SOW work on services, staffing and coverage makes this a close fit. The important judgment is whether evidence demonstrates the purchased service, not merely whether a document exists.

**Bottleneck:** Many reports can repeat the same claim while leaving a required service condition unproven.

**Supporting hypothesis:** Represent acceptance criteria as observable claims and track which independent evidence covers each claim. Allocate follow-up checks to uncovered material criteria and invalidate coverage when supporting reports change.

**Already tackled:** Oracle tracks contractual fulfillment and commercial systems manage service performance. ContractNLI supplies claim/evidence methods. The candidate is coverage-aware control under redundant and revised delivery evidence, not electronic acceptance itself.

**Fair comparison:** A contractual checklist with manual evidence links, a strong document-review agent and fixed sampling of delivery evidence.

**Attribution test:** Ignore evidence dependence while retaining claim extraction, then replace adaptive follow-up with fixed sampling.

**Reject if:** Drop adaptive coverage control if a well-designed checklist and fixed evidence sampling match its false-acceptance rate and reviewer effort.

**Data and access:** Public procurement SOWs can supply requirements after access and reuse checks. Public tenders rarely include delivery records or owner acceptance. Secure permitted reports and independent service-owner labels; controlled report changes remain diagnostic only. Hold out complete contracts, service providers and milestone sequences; duplicate reports stay with their source case.

**Sources:** [ContractNLI: contract entailment and evidence](https://stanfordnlp.github.io/contract-nli/), [ContractBench: preserving observation contracts](https://arxiv.org/abs/2605.17281), [Oracle: how contract fulfillment works](https://docs.oracle.com/en/cloud/saas/sales/fasca/how-contract-fulfillment-works.html), [UK Government: Contracts Finder](https://www.gov.uk/contracts-finder).

### Spend data and supplier identity reconciliation

**Practical purpose:** I want a dependable view of spend across supplier aliases, inconsistent descriptions and changing categories, so procurement decisions use a reconciled picture rather than a misleading dashboard.

**What is built:** A spend-data workbench that resolves ambiguous supplier and item identities, proposes classifications and updates affected reports when a mapping is corrected.

**Connection to experience:** Your supplier-screening and reporting questions motivate careful identity and comparable categories. Enterprise master-data ownership is not established; that is a proposed extension.

**Bottleneck:** One convenient merge can contaminate supplier history and category totals long after the original decision is forgotten.

**Supporting hypothesis:** Store evidence-backed identity links and category decisions with their scope. Enforce must-not-merge constraints, detect contradictory corrections and selectively re-evaluate dependent classifications when the taxonomy or identity evidence changes.

**Already tackled:** SAP and Ivalua already consolidate, classify and cleanse spend with AI. The candidate is error containment and reversible correction propagation across evolving mappings, not spend classification or entity resolution alone.

**Fair comparison:** Exact identifiers, fuzzy entity matching and supervised classification with a human review queue; full reclassification after taxonomy changes.

**Attribution test:** Remove scoped negative links while preserving matching scores, then replace selective repair with complete reclassification.

**Reject if:** Drop the persistent-memory method if conventional master-data rules and full reclassification match correction accuracy and operational cost.

**Data and access:** Use permitted public award records to test identity and description handling. These are not a complete spend ledger. A deployment study needs anonymized transaction and master-data exports, known identity decisions and reviewed taxonomy revisions. Hold out supplier groups and taxonomy revision periods; aliases of a held-out legal entity stay out of training.

**Sources:** [ContractBench: preserving observation contracts](https://arxiv.org/abs/2605.17281), [SAP: enterprise spend analysis](https://news.sap.com/2024/10/sap-spend-control-tower-enterprise-wide-spend-analysis/), [Ivalua: spend analysis](https://www.ivalua.com/solutions/process/strategic-sourcing/spend-analysis/), [UK Government: Contracts Finder](https://www.gov.uk/contracts-finder).

### Complex service bid comparison

**Practical purpose:** I want decision-makers to compare what each service bid actually buys, including coverage, staffing, exclusions and multi-year cost, instead of choosing the lowest headline price.

**What is built:** A tender-evaluation workspace that translates received service bids into a common requirement and cost model, exposes non-comparable terms and prepares targeted clarifications.

**Connection to experience:** This directly follows your insurance tender, service-resource and executive approval work. It begins with received bids and does not replace or alter the separate sourcing system.

**Bottleneck:** A single price ranking hides different service bundles; normalizing them can introduce assumptions that were never offered or approved.

**Supporting hypothesis:** Compile bid commitments into a shared requirement graph with units, coverage and explicit assumptions. Use constrained scenario calculations and targeted contradiction checks to identify when two bids are comparable and when clarification is necessary.

**Already tackled:** Commercial sourcing platforms already analyze bids. ProcureBench covers procurement reasoning on one tender. The candidate contribution is preserving assumption boundaries across heterogeneous service bids and later clarifications.

**Fair comparison:** An expert-designed evaluation spreadsheet, rule-based unit normalization and a strong retrieval agent using the same approved assumptions.

**Attribution test:** Remove explicit assumption boundaries while retaining extracted facts; separately replace contradiction-directed checks with a fixed checklist.

**Reject if:** Drop constrained reasoning if a structured spreadsheet and standard document extraction produce equally correct comparisons with less review effort.

**Data and access:** Inspect ProcureBench as a narrow public procurement reference and obtain permitted tender packs. It contains one school-renovation tender, not broad service-bid evidence. A substantial evaluation needs independently reviewed received bids and clarifications; confidentiality and access remain gates. Hold out whole tenders and suppliers; revisions and clarification answers for one bid remain together.

**Sources:** [ContractNLI: contract entailment and evidence](https://stanfordnlp.github.io/contract-nli/), [FinQA: numerical reasoning in financial data](https://github.com/czyssrs/FinQA), [ProcureBench: procurement task benchmark](https://tendergate.ai/benchmark), [Oracle: procurement platform](https://www.oracle.com/erp/procurement/).

### Procurement savings realization assurance

**Practical purpose:** I want to show which negotiated savings actually reached spending, and separate price reductions from lower demand, added services, cost avoidance and benefits that remain unproven.

**What is built:** A finance-procurement assurance workspace that reconciles approved savings claims to contracts, invoices and delivered scope, producing a transparent value bridge.

**Connection to experience:** Your executive-approval and negotiation work already distinguishes monetary savings from added scope and services. This is one of the closest applications to your documented commercial judgment.

**Bottleneck:** An apparent saving can come from a changed baseline, reduced demand or a different service bundle rather than better commercial terms.

**Supporting hypothesis:** Represent each savings claim as an executable comparison with versioned baseline, scope and benefit definition. Detect unsupported baseline substitutions, decompose realized changes and require evidence before attributing a component to procurement action.

**Already tackled:** Ivalua already tracks realized savings against paid invoices. FinQA provides executable financial reasoning. The candidate is detecting semantic baseline drift and unsupported attribution, not savings tracking itself.

**Fair comparison:** An approved savings spreadsheet with price-volume-mix formulas and a fixed finance review checklist; standard retrieval over negotiation and contract documents.

**Attribution test:** Remove baseline version constraints while keeping bridge arithmetic, then replace claim-directed checks with a fixed checklist.

**Reject if:** Drop the baseline-control method if explicit saved assumptions and a conventional bridge catch the same material errors at comparable review cost.

**Data and access:** Public award notices do not establish internal approved savings baselines or realized invoice spend. Use practitioner-reviewed public examples for an initial language screen; a credible operating pilot needs permitted baseline, negotiation and invoice histories plus independent finance labels. Hold out complete savings initiatives and category families, including all baseline versions and realized-spend records.

**Sources:** [FinQA: numerical reasoning in financial data](https://github.com/czyssrs/FinQA), [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949), [Ivalua: savings tracking and action plans](https://info.ivalua.com/plan-dactions-suivi-des-gains-uk).

## Source review and limits

- [FinBalance: document-linked accounting benchmark](https://arxiv.org/abs/2606.15949). Reviewed 2026-09-25; Abstract. Provides generated source-document accounting tasks and ledger-feedback baselines. Generated cases and published model results do not validate any proposed operational workflow.
- [APEX-Accounting: accounting workflow benchmark](https://arxiv.org/abs/2607.27189). Reviewed 2026-09-25; Abstract and public-development-set link. Evaluates expert-authored accounting tasks with files and an accounting system. The evaluation set is private; a public development set exists, and neither was reproduced here.
- [Oracle: matching invoice lines](https://docs.oracle.com/en/cloud/saas/financials/25d/fappp/matching-invoice-lines.html). Reviewed 2026-09-25; Invoice matching documentation. Supports invoice matching to purchase orders and receipts. Product documentation establishes a baseline capability, not comparative accuracy.
- [Oracle 26c: Payables Agent](https://docs.oracle.com/en/cloud/saas/financials/26c/fappp/overview-of-payables-agent.html). Reviewed 2026-09-25; Overview. Describes invoice capture, extraction and exception handling. This is a vendor capability description; detailed residual exception failures remain untested.
- [DocILE: document and line-item extraction](https://github.com/rossumai/docile). Reviewed 2026-09-25; Official repository README. Provides a document information and line-item extraction benchmark. Extraction data do not supply complete invoice, order, receipt and acceptance case histories.
- [SAP: purchase order accruals](https://help.sap.com/docs/SAP_S4HANA_CLOUD/0fa84c9d9c634132b7c4abb9ffdd8f06/92328b3f8d0141f3a3ad4df8e3fc2ca2.html). Reviewed 2026-09-25; Purchase order accruals overview. Supports configured accrual calculation, review and posting from purchase-order data. Existing accrual automation is a baseline; this source does not establish an unsolved late-evidence problem.
- [BlackLine: agentic financial operations](https://www.blackline.com/agentic-financial-operations/). Reviewed 2026-09-25; Meet Your New Verity Agents. Describes agents for reconciliation, accruals, transaction matching and variance commentary. Vendor descriptions do not establish measured efficacy or validate the proposed differences. Cost allocation is an adjacent application, not a documented capability here.
- [SAP: commitments from purchase requisitions and orders](https://help.sap.com/docs/SAP_S4HANA_CLOUD/bd39d476d1e34b48afed98759286efd6/a01315ea9245454aa85a2ec3389400b9.html). Reviewed 2026-09-25; Commitment lifecycle documentation. Describes commitment changes as requisitions become purchase orders. Ordinary lifecycle transitions are already handled; ambiguous document identity is an untested proposed extension.
- [UK Government: Contracts Finder](https://www.gov.uk/contracts-finder). Reviewed 2026-09-25; Service description. Provides public contract opportunity and award information. Public notices do not imply access to internal bids, invoices, delivery records, savings baselines or acceptance decisions.
- [FinQA: numerical reasoning in financial data](https://github.com/czyssrs/FinQA). Reviewed 2026-09-25; Official repository and dataset description. Provides financial text/table questions with executable reasoning programs. Public financial-report questions do not substitute for internal cost allocation or savings-realization labels.
- [BigFinanceBench: workflow-grounded financial research](https://arxiv.org/abs/2606.03829). Reviewed 2026-09-25; Abstract. Studies financial research workflows and evidence-grounded answers. Financial research is adjacent to management variance analysis; internal driver labels and operating data remain required.
- [ContractNLI: contract entailment and evidence](https://stanfordnlp.github.io/contract-nli/). Reviewed 2026-09-25; Dataset specification and licence. Provides contract entailment and evidence-span labels on non-disclosure agreements. The CC BY 4.0 NDA corpus does not supply service pricing, acceptance or amendment histories.
- [ContractBench: preserving observation contracts](https://arxiv.org/abs/2605.17281). Reviewed 2026-09-25; Abstract. Tests temporal validity and integrity of observations used by agents. These are tool-observation contracts, not legal agreements; this is adjacent state-validity evidence only.
- [Oracle: how contract fulfillment works](https://docs.oracle.com/en/cloud/saas/sales/fasca/how-contract-fulfillment-works.html). Reviewed 2026-09-25; Contract fulfillment overview. Tracks contractual goods, services and other fulfillment items. Tracking fulfillment does not independently establish delivery quality or the correctness of a charge dispute.
- [SAP: enterprise spend analysis](https://news.sap.com/2024/10/sap-spend-control-tower-enterprise-wide-spend-analysis/). Reviewed 2026-09-25; Product announcement. Describes supplier consolidation and spend classification using AI and matching. Vendor product description; it does not establish an error-containment gap or prove a new method is needed.
- [Ivalua: spend analysis](https://www.ivalua.com/solutions/process/strategic-sourcing/spend-analysis/). Reviewed 2026-09-25; Product capabilities. Describes aggregation, cleansing and classification of spend across systems. Existing capability is substantial; comparative performance and correction behavior have not been tested.
- [ProcureBench: procurement task benchmark](https://tendergate.ai/benchmark). Reviewed 2026-09-25; Benchmark task and corpus description. Tests procurement tasks on a single school-renovation tender with two lots. Small creator-run benchmark; it does not establish broad service-bid performance or independent market demand.
- [Oracle: procurement platform](https://www.oracle.com/erp/procurement/). Reviewed 2026-09-25; Sourcing and AI capabilities. Describes supplier, sourcing and commercial-document workflow capabilities. Vendor descriptions establish substantial overlap, not a measured remaining opportunity.
- [Ivalua: savings tracking and action plans](https://info.ivalua.com/plan-dactions-suivi-des-gains-uk). Reviewed 2026-09-25; Savings tracking capabilities. Describes tracking realized savings against paid invoices and validating reported benefits. Existing savings tracking must be credited; no advertised benefit percentage is adopted here.

## Self-audit and unresolved gates

1. Twelve distinct applications, with one unchanged sourcing system. Received-bid comparison starts after bids exist; savings assurance follows actual spending; neither is a renamed sourcing agent.
2. Financial arithmetic, matching, version databases, accrual rules and checklists remain explicit baselines. The proposed research concerns semantic evidence and controlled reasoning, not replacing tested calculations with generated text.
3. NLP has an independent labelled language component; Production has a deployed workflow and operational evaluation; the later capstone has a new method and fresh data. No assessment is selected and reuse conditions remain unconfirmed.
4. Public APEX development data is available under its stated terms, but its final evaluation is private. FinBalance is generated, ContractNLI concerns NDAs, and ProcureBench has one tender. None establishes live procurement readiness. One Contracts Finder attachment returned HTTP 403; no detailed service-credit claim from that file is used.
5. Every proposal requires a baseline failure screen and independent domain labels. No automatic savings, low competition, verified novelty, faculty approval or production impact is claimed.

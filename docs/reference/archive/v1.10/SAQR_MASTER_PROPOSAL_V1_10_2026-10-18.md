# Saqr

**Autonomous Sourcing Intelligence**

**Formal research title:** Autonomous Supply Market Research and Commercial Sourcing

**Subtitle:** AI that researches markets, engages suppliers autonomously, gathers and compares commercial offers, and builds reusable supplier and pricing knowledge, with the aim of reducing sourcing costs, shortening purchasing cycles, improving negotiation leverage, and strengthening commercial decisions.  
**Author:** Mohammad Abu Jafar  
**Document:** Master Proposal · complete project reference  
**Reference version:** 1.10 · 18 October 2026  
**Reference control:** Locked project reference; changes require explicit approval.  
**Original proposal date:** 24 September 2026  
**Status:** Development programme with the owned-index software implemented and verified on offline fixtures. Empirical market evaluation and live release remain pending. Data access, resources, team arrangements, supervision and assessment approval remain to be confirmed.

### The proposal in plain language

An internal buyer gives the system a purchasing request and receives evidence-backed options. Within the buyer's written limits, the proposed service researches beyond known suppliers, checks material claims, contacts suitable suppliers, manages routine replies and follow-ups, compares offers fairly and identifies what is still unknown. The buyer retains purchase and exception decisions.

Each case also leaves dated, source-linked supplier and price records that later cases may reuse after freshness and relevance checks. The first build tests an Adaptive Context Controller (ACC): a proposed control that uses evidence checks to decide how an agent should respond to missing, outdated, conflicting or unrelated information. A later individual study tests whether reviewed examples improve the model's sourcing decisions. The system, controller and trained model are evaluated separately so any benefit can be attributed.

**Core model:** Saqr → five specialist sourcing agents → one durable sourcing case → evidence and current state → NLP/model capabilities → ACC when context needs intervention → deterministic business controls → controlled sourcing actions → decision-ready package → buyer retains commercial authority. A durable case saves progress across delays and restarts. This is a summary of responsibilities; the detailed action cycle in Section 5 retains assessment, workflow validation and rechecking.

The complete workflow is the project. The first implementation is limited to one purchasing category, one jurisdiction, one primary document language and one configured mailbox. Savings, decision quality and technical advantage are measured questions, not achieved results.

Applied Natural Language Processing and Artificial Intelligence in Production are concurrent Fall studies with independent deliverables. The complete integrated system, including model specialization, is the intended later individual capstone. Sections 7 and 11 define those boundaries and official requirements.

### Reading guide

| Part | Focus |
|---|---|
| Business case · Sections 1–4 | Purpose, scope, sourcing workflow, market research, commercial evidence and reusable knowledge. |
| Build and test · Sections 5–6 | Architecture, specialist agents, ACC, later model specialization, data and fair evaluation. |
| Academic contributions · Section 7 | Independent Applied NLP and AI in Production work, followed by the later individual capstone. |
| Delivery and authority · Sections 8–11 | Operations, resources, deliverables, requirements, sources and the learning plan. |

### Project reference and change control

This Master Proposal defines the business purpose, full system scope, architecture, research questions, evaluation and academic boundaries of the project. The structured project record, five project tabs, diagrams and exported documents must express the same meaning. Official faculty instructions control assessment requirements and dates. Earlier proposals remain historical records.

A change to the project must identify the affected passage, its reason and its consequences before it is adopted. The project author must explicitly approve the bounded change before it is applied. The revised reference and all affected representations are then updated together, with the previous version preserved. A wording or display change must not silently change the idea.

### Terms used in the design

| Term | Meaning here |
|---|---|
| Agentic sourcing | Software that chooses and carries out permitted sourcing steps over time. |
| Buyer mandate | The buyer's written limits on requirements, contacts, messages, negotiation and escalation. |
| Sourcing package | The shortlist, quotations, comparable terms, source evidence, unresolved questions and recommendation returned to the buyer. |
| Natural language processing (NLP) | Methods for reading, extracting and comparing information in text. |
| Large language model (LLM) | The language model used to interpret text, draft messages and propose actions. |
| RFQ and SOW | A request for quotation asks a supplier for an offer; a statement of work describes the scope of a service request. |
| Retrieval and RAG | Retrieval finds relevant evidence in documents and records. Retrieval-augmented generation (RAG) gives that evidence to a model when it produces a response. |
| Case state and working context | Case state is the saved record of current requirements, evidence and actions. Working context is the selected information given to the model for a particular decision. |
| Agent harness / runtime | The software that coordinates agent roles, tool calls, saved case state and execution limits around the language model. |
| Adaptive Context Controller (ACC) | The component that selects a response when an agent needs better evidence, corrected context, a revised action, clarification, escalation or a stop. It cannot authorize a purchase. |
| Inference and Model Service | Inference means using an existing model on a case. The Model Service is the shared interface through which the sourcing software calls that model. |
| K2 | In this project, K2 means the Institute of Foundation Models' K2 Horizon family. It is the preferred candidate family behind the replaceable Model Service. |
| SFT and DPO | Supervised fine-tuning (SFT) trains on reviewed correct answers. Direct Preference Optimization (DPO) trains on pairs of preferred and rejected answers to the same input. Both are reserved here for the later sourcing-model study. |
| Model checkpoint and adapter | A checkpoint is a saved model version. An adapter is an additional set of learned parameters used with a compatible starting model. A workflow checkpoint instead saves the progress of a case. |
| Schema and deterministic rules | A schema specifies the fields a record must contain. Deterministic rules apply explicit calculations or conditions without relying on a model's judgment. |
| Embeddings and reranking | Embeddings represent text numerically for semantic search. Reranking reorders retrieved items according to their relevance. |
| Outbox and idempotency | An outbox saves an intended message. A unique action key helps detect whether it has already been sent before another attempt. |
| Held-out tests and data leakage | Held-out cases are reserved for evaluation after design choices are fixed. Leakage occurs when test information influences training or those choices. |
| Precision and recall | Precision measures how many reported findings are correct. Recall measures how many of the relevant findings in the labelled reference set were found. |
| Ablation and regression checks | An ablation removes or replaces one component to test its contribution. Regression checks look for new errors caused by a change. |
| Calibration | Checking whether a reported confidence score agrees with observed correctness across many examples. |
| Source history | The evidence, versions and transformations behind a conclusion, also called provenance. |

## 1. Project overview and motivation

### Project summary

Build an agentic sourcing system that takes an internal purchasing request and independently manages the sourcing process through to a decision-ready recommendation. Within an agreed mandate, it researches the market, engages suppliers and gathers and compares commercial offers, while enriching a supplier and pricing database that informs subsequent sourcing decisions. External research includes company websites, industry resources, public procurement information, and relevant government or regulatory sources where accessible. The internal database is one input and a growing record of prior work, not the boundary of discovery.

The main output is a decision-ready sourcing package: an evidence-backed shortlist, usable quotations, a comparison with its assumptions shown, outstanding questions and a request-specific recommendation. It may instead conclude that evidence is insufficient. Internal requesters and procurement/operations buyers are the primary users; finance can use documented price observations and sourcing outcomes.

The gathered data is intended to compound in value: each request adds supplier discoveries, quotation history and commercial observations for later requests, subject to freshness, relevance and access checks. A later training process may separately adapt an existing language model using reviewed decisions. Neither reuse nor model improvement follows automatically from storing records or using the system more often.

The development path has three parts:

1. **Build and evaluate the complete sourcing system:** use an existing API-served language model, persistent workflow and an Adaptive Context Controller (ACC) as an inference-time agentic control component within the AI and context core.
2. **Accumulate usable evidence and reviewed experience:** retain supplier discoveries, commercial observations, corrections and decision outcomes with provenance and access controls.
3. **Investigate later model specialization:** use supervised fine-tuning (SFT) and preference training (DPO) as post-training work on a trainable language model, and test whether it improves decisions beyond the established system. This final part is proposed for the later individual capstone and remains separate from the inference-time ACC.

These product stages do not make either concurrent Fall assessment dependent on later model training.

### Business motive

> I want to delegate sourcing work to an agentic system that can turn an internal purchasing request into credible purchasing options with less manual research, coordination and follow-up. The system should explore beyond familiar suppliers, investigate suitability, gather and compare commercial offers, and autonomously manage routine supplier communication. Strategically, each sourcing exercise should expand the organization's supplier network and enrich its database of suppliers, prices and commercial conditions, strengthening future purchasing decisions. The intended value is broader market access, more meaningful competition and better purchasing preparation, with improvements in time and cost measured rather than assumed. I want this growing body of source-linked data to compound in value across requests, making prior discoveries and commercial observations more useful to later sourcing decisions.

The longer-term aim is an organizational capability that joins reusable market evidence with a model that may improve at interpreting requirements, detecting unsupported assumptions and proposing useful actions. Broader qualified coverage and more complete offers may improve decisions, but quotation count alone does not prove savings or a better purchase; price, time and quality effects require a documented comparison.

### Research motive

> I want to understand how an AI agent autonomously manages an open-ended sourcing task over time. It has to decide what information is missing, which source or supplier could resolve it, whether to search more or follow up, and when there is enough evidence to stop. It also has to keep the request, sources, quotations, and conversations consistent when information changes. Within this system, I want to build and evaluate an Adaptive Context Controller that identifies when the agent's working context needs correction and selects an appropriate intervention, testing whether this improves reliability over strong simpler approaches.

Context management selects and maintains evidence for the current decision. Executive control means choosing the next useful action, revisiting an affected decision or pausing when evidence is insufficient. NLP and retrieval construct current state, an explicit assessment produces observable signals, and the ACC selects an intervention before the durable workflow validates execution. The ACC is not NLP, the inference engine or the runtime, and it does not require hidden model reasoning.

**Working research question:** Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?

The working ACC/controller study title is **Adaptive Executive Control for LLM Agents Under Context Interference**. It tests whether outdated, conflicting or unrelated information misdirects the agent and whether adaptive intervention helps beyond ordinary version tracking. A quotation revision is not interference unless it actually misdirects the agent, and a sourcing result would not establish effectiveness across all LLM agents.

The later capstone model-specialization study has the working title **Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing**. It extends the research from context control to learned decision behavior.

**Proposed capstone research question:** Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?

The controller study holds the model fixed. The later model study holds the controller, tools and evidence access fixed. A separate chronological study tests accumulated evidence and reviewed experience, keeping each claimed benefit attributable.

### Project ownership and assessment boundary

Mohammad Abu Jafar is the author and proposed project lead, responsible for formulation, implementation, the practical decision rubric and evaluation. Collaborators, a second procurement reviewer, operational support and academic supervision remain unconfirmed; no team or faculty approval is implied. Applied NLP and AI in Production are concurrent, independent Fall assessments. The later individual capstone would integrate the system with new individual work, reviewed training data and fresh evaluation, subject to faculty conditions for attribution and reuse.

## 2. Problem, objectives and scope

### Problem statement

The workflow to investigate spans requests, web research, supplier records, quotation attachments and email threads. A buyer must determine which suppliers are suitable, what has actually been confirmed, which offers are comparable, and what still requires action. The proposed problem is the effort and inconsistency in coordinating that work across sources and over time. Interviews and sample cases must establish its prevalence and cost in the selected setting; no organization-specific inefficiency has been measured yet.

**Concise problem statement:** How can an agentic sourcing system transform an internal purchasing request into evidence-backed, comparable supplier offers while controlling sourcing effort and keeping decisions consistent with the latest valid information?

### Five measurable objectives for the initial system

1. Convert a natural-language request into a structured requirement record, preserving mandatory conditions and identifying missing information.
2. Discover relevant suppliers beyond the stored database and attach claim-specific evidence to suitability assessments.
3. Obtain and interpret quotations through a persistent communication workflow, measuring quotation completeness and buyer intervention.
4. Produce accurate, traceable comparisons and update them when relevant evidence changes.
5. Evaluate whether adaptive context interventions improve sourcing reliability, completion quality or effort over strong simpler alternatives.

### Scope of the first implementation

Saqr’s purchasing menu comprises End-User IT; Research & Labs; IT Infrastructure & Cloud; Library & Academic Content; Events & Hospitality; Marketing & Media; Travel & Logistics; Furniture & Physical Assets; Recruitment & Development; Legal & Compliance; Consulting Services; Facilities & Maintenance; Health, Safety & Security; Capital Projects. One Market Research Agent uses relevant category guidance to adapt initial questions, source choices and evidence checks to the specific purchase. The buyer can correct the grouping. Guidance does not change confirmed requirements, force a tool sequence or confer access or external-action permissions. Combined requests retain one case with explicit requirements for each part.

Marketing & Media is the selected first category. Build the first complete sourcing workflow in that category, stating explicitly which purchase types and conditions have been evaluated. Keep one jurisdiction, one supported mailbox and one primary document language for the first pilot. Authentic permitted requests, quotations and source evidence define the evaluated scope. Record the full product menu and tested live coverage separately; menu selection does not expand permissions or prove quality across the group. Preserve earlier operating scope and case labels through a recorded next version. Services may be evaluated as the first category: capture scope, deliverables, responsibilities, timing, applicable rights, acceptance conditions, exclusions, staffing, hours and milestones where relevant, and retain material unknowns. The previous services-second sequence is replaced only through this specifically approved next version.

The first implementation includes public external discovery, claim verification, supplier records, RFQs (requests for quotation), email replies/follow-ups, attached quotation extraction, comparison, and historical price observations. It delivers decision support through quotation readiness. Autonomous contract signing, purchase awards, payments, broad ERP integration and unrestricted negotiation are outside this semester build. Within an agreed mandate, the system autonomously progresses the sourcing case and manages routine supplier communication without requiring the requester to direct each step. Commercial commitments remain separate decisions.

This boundary limits data and integration while preserving the full workflow. A scripted demonstration or entirely generated market would not substantiate applied value.

### Additional objective: model specialization

Develop and evaluate a sourcing-specialized model using reviewed demonstrations and preference pairs. The study will test improvements in current-evidence use, mandatory-condition handling and next-action selection against prompting and supervised-training baselines, while reporting annotation, training and operating costs.

The target is a customized version or adapter of an existing model; foundation-model pretraining is outside scope. Training covers bounded decisions without replacing every language component. Testing on a new category and measuring gains from more training data are separate experiments that depend on available resources; competence cannot be assumed across categories, jurisdictions or languages.

### Why AI is proposed, and where fixed rules are better

| Use AI where language varies | Use fixed software where the rule is exact |
|---|---|
| Extract requirements and qualifications from requests, catalogues, quotations and replies; link conclusions to sources; propose a useful search or clarification when the next step is not fixed. Compare this with direct extraction, keyword search, forms, fixed rules and buyer-assisted work. | Calculate totals, convert units, enforce mandatory conditions, permissions, deadlines and budgets, and block unauthorized messages. The model is not the supplier or price database. |

One model response cannot demonstrate a case that waits for replies, resumes after failure and remains consistent as evidence changes. The initial service may call an existing model through an application programming interface (API); provider, version, hosting terms and later training resources remain unconfirmed. Extra AI is justified only by measured quality or effort.

## 3. Sourcing workflow and worked example

The five workflow stages below are delivered through the Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent. Section 5 explains their responsibilities and established methods. Evidence retention and context control support every stage.

| Stage | Input and action | Output and limitation |
|---|---|---|
| Understand the request | Read the request and attachments; extract specification, quantity, destination, deadline, buyer criteria and authority limits; ask about material omissions; turn the request into a buyer-facing sourcing brief and the content for a market-facing request package. | Versioned sourcing brief with mandatory conditions, preferences, unresolved questions and a draft RFQ/specification or, for services, SOW. The system cannot invent the buyer's priorities or authorize release. |
| Discover and qualify | Search internal records and multiple public source types; resolve company identities; investigate specific claims through appropriate authoritative sources. | A shortlist with evidence and explicit unknowns. Registration does not prove quality, capacity or suitability. |
| Request and communicate | Use the confirmed request package to contact eligible suppliers through the configured mailbox, process replies and attachments, answer from confirmed facts, follow up when useful and negotiate revised offers only within the buyer's mandate. | Traceable threads, quote status, clarification history and bounded-negotiation history. Silence is not evidence that a supplier is incapable. |
| Compare and recommend | Normalize supported terms; apply mandatory conditions before preferences; identify non-equivalent offers; explain options and uncertainty. | A decision-ready package, or an incomplete outcome explaining why. The cheapest headline price is not automatically the best offer. |
| Retain and refresh | Store supplier facts, time-stamped quote observations and verified interaction outcomes; link conclusions to sources and versions. | Reusable purchasing knowledge with freshness and access boundaries. Historical observations are not guaranteed current prices. |

### Illustrative case — not a real purchase or result

A department requests 200 items meeting a specified product standard within ten days. The database has two suppliers; external research finds more, then checks catalogues and suitable registration or accreditation sources. Some claims remain open.

The system sends the same requirement to eligible suppliers in an authorized pilot. One replies without delivery cost; another quotes a substitute; a third offers a low price but later clarifies that fast delivery requires a minimum order of 500 units.

Useful next actions differ: ask the first supplier about delivery cost, establish whether the substitute meets the request, and withdraw the unsupported delivery conclusion for the third. Search can continue if too few viable offers remain. The report preserves original quotations, shows comparable totals only where the necessary terms are known, and explains unresolved conditions. A later request can reuse the discovered suppliers while rechecking time-sensitive facts.

Quote revision is one stress case within the wider discovery and communication process.

### Illustrative training example

After the example case, a reviewer can inspect the decision about the supplier whose fast delivery requires 500 units. At that decision point, the buyer requested 200 units and the qualifying reply was already available.

| Training record element | Illustrative content |
|---|---|
| Input | The current 200-unit request, relevant original quotation and later qualifying reply, with source versions. |
| Preferred response/action | Mark ten-day delivery for 200 units as unconfirmed; ask whether that quantity can meet the deadline, and keep alternative suppliers under consideration. |
| Rejected response/action | Recommend the supplier as meeting the deadline by repeating the earlier delivery claim and ignoring the 500-unit condition. |
| Review basis | The later evidence qualifies the earlier claim. Increasing the requested quantity would require a buyer decision; the agent cannot assume it. |
| Evaluation boundary | Keep the entire case and related variants within one data split. Test transfer on different requests and evidence, not a paraphrase of the same training case. |

After review, this may become a training example; it is not a project result. Record ties or multiple acceptable actions when evidence supports them. Training use remains separate from ordinary sourcing work.

### Who owns each conversation and decision

The requester supplies the need and resolves material omissions. The procurement or operations buyer sets the mandate, reviews evidence and retains commercial authority. Finance uses documented quoted or purchased-price observations only when they exist. The operator handles incidents; the domain reviewer challenges unsupported conclusions. Suppliers are counterparties, not sources of software instructions.

Five specialist roles may share one model and case record, but one workflow owns each supplier thread. Routine RFQs, replies, clarifications, follow-ups and bounded negotiation can proceed within a confirmed mandate. Changed requirements, offer acceptance, awards, payments and exceptions require the buyer. Competing offers are not disclosed; the buyer can inspect or stop external actions.

Completion requires the predeclared evidence for a usable decision or an explained incomplete result. Reply count, budget exhaustion or an attractive price alone is insufficient; buyer preference, a supported recommendation and a completed purchase are distinct outcomes.

## 4. Market research and evidence

### Market research sources

Search company and manufacturer websites, catalogues, industry directories, trade-association resources and relevant public procurement records using request specifications, synonyms, category terms, geographic variants and manufacturer/distributor relationships. Stored suppliers and prior observations seed discovery but never define total market coverage.

Government and regulator sources answer specific questions such as registration, listed activity or a recorded credential. For a possible UAE pilot, the [official UAE business-licence guide](https://u.ae/en/information-and-services/business/important-digital-services/inquire-about-licences-names-and-activities) identifies national and emirate lookup channels. This shows availability in principle, not API or bulk permission; pilot sources still require checking.

Search snippets guide discovery; material claims link to underlying sources. Resolve identity through legal name, jurisdiction, registration identifier, address and domain as appropriate. A name match is insufficient; an unavailable lookup is not an adverse finding, and a register search is not legal advice or full due diligence.

### Evidence record

Each material fact retains the supplier/entity, claim, source URL or document, supporting passage/page, source type, retrieval time, effective or expiry date where available, scope and version. Its evidence state is supplier-stated, independently supported, contradicted, superseded or unresolved; these are not model confidence scores.

Authority is claim-specific: a registry supports registration, a certificate only its stated scope, and a quotation its stated terms. Copied claims are not independent corroboration. Unclear identities or conflicts require investigation or an explicit unknown.

### Supplier and pricing knowledge

A quote record needs specification, quantity or tier, unit, currency, date, validity, location, delivery/installation charges, quoted tax treatment, lead time, minimum order, payment terms and exclusions. Deterministic code handles arithmetic and units. Currency comparison records its conversion date/rate and original amount; missing charges remain unknown, not zero. Retain the exact incoterm, the named trade term defining delivery responsibilities, and its offer conditions.

Group product observations only when specifications and commercial conditions are comparable; service comparisons must cover scope and deliverables. Response history uses observed timestamps and outcomes, never one unanswered message as a general quality judgment. Confirmed purchase prices remain separate from requested or quoted prices.

Each case can enrich the supplier and pricing database with what was offered, under which conditions and when. Later work may gain broader coverage, comparable history and less repeated discovery, but only by applying relevant records after freshness checks. Record count alone does not prove better decisions, and historical prices are not current commitments.

### What is remembered, reviewed and learned

| Information | Where it belongs | How it can help later |
|---|---|---|
| Current request and unresolved conditions | Versioned case state | Keeps each active decision tied to the buyer's current mandate. |
| Supplier facts, quotation terms and observations | Source-linked knowledge store | Supports relevant retrieval, comparison and fresh verification. |
| Corrected interpretations and preferred actions | Reviewed experience dataset | Supplies permitted examples for model adaptation. |
| General patterns acquired through training | A versioned model or adapter | May improve behavior on new evidence; it is not an authoritative supplier database. |

Operational observations include reply times, clarification completeness and revisions. Delivery performance, accepted prices and contract outcomes require an authorized downstream source; a quotation or recommendation does not prove a purchase or performance. Feedback separates reviewer preference, supported correction and observed outcome because buyer agreement alone is not factual correctness.

### Records that make a later decision checkable

| Record | Required content | Integrity rule |
|---|---|---|
| Case | Original request, normalized requirements, versions, authority, owner, status and budgets. | A change creates a new version; it never rewrites the source request. |
| Requirement | Condition, type, mandatory/preference status, value, unit, tolerance, provenance and validity. | Mandatory conditions cannot be silently relaxed. |
| Supplier | Legal/operating identity, locations, category, contacts, aliases and verification state. | Merge only with evidence; preserve aliases and merge history. |
| Evidence/claim | Claim, source link or document passage, collected time, valid time, evidence status, separate extraction/model uncertainty and extractor version. | Every recommendation-level claim must point to reviewable evidence. |
| Quotation | Supplier, items, price/currency, incoterm, lead time, validity, exclusions and source. | Normalize for comparison without deleting the original quotation. |
| Message/action | Intent, content hash, recipient, approval, idempotency key, attempt and confirmed outcome. | An uncertain outcome is reconciled before retry. |
| Decision package | Compared offers, mandatory-gate results, assumptions, unresolved fields, recommendation and evidence links. | Incomplete evidence must remain visible to the buyer. |

### Knowledge and freshness rules

- Store observations before interpretations; keep both so an extraction can be re-run and audited.
- Tag facts by case, supplier, source, time, category and permission scope; retrieval alone never makes a fact valid.
- Apply expiry and contradiction checks to volatile facts such as price, capacity and lead time.
- Keep buyer corrections separate from model output and use them for training only with explicit permission.
- Record prompt, model, retrieval snapshot, controller decision and code version for any evaluated output.

## 5. System architecture and proposed contributions

### System layers and model access

The system has the following logical layers. They describe responsibilities, not separate servers or a sequence in which every request must pass through every layer.

The eight layers answer eight different questions about the system. Layers 1–6 describe how sourcing work is organized and supported. Layers 7–8 provide controls and operating support across the system; the training part of Layer 8 belongs to the later capstone.

| Layer | The question it answers |
|---|---|
| 1. Product and specialist-agent layer | What sourcing work does the system do for the buyer? |
| 2. Durable workflow layer | How does the work continue across replies, delays and failures? |
| 3. Evidence and state layer | What do we know, where did it come from, and what is current? |
| 4. AI capability layer | How does the system understand evidence and propose useful actions? |
| 5. Context-control layer | Is the information suitable for this decision, and what needs correction? |
| 6. Model Service layer | How does the software call the selected language model? |
| 7. Business controls and authority | Which actions are allowed, and who can approve exceptions or purchases? |
| 8. Operations and later learning | How is the service monitored, maintained and eventually improved? |

#### Layer 1 — Product and specialist-agent layer

**Purpose:** Turn an internal purchasing request into a usable sourcing package for the buyer.

**Responsibilities:** The Sourcing Brief Agent prepares the requirements; the Market Research Agent finds and investigates suppliers; the Qualification Agent checks suitability; the Outreach & Negotiation Agent handles authorized supplier exchanges; and the Commercial Intelligence Agent compares offers and prepares the recommendation.

**Result and boundary:** The buyer receives supported options, comparable terms and unresolved questions. These are five software roles that can share a language model. Routine supplier communication can proceed within the buyer's mandate; purchase decisions and exceptions remain with the buyer.

#### Layer 2 — Durable workflow layer

**Purpose:** Keep each sourcing case moving, including when a supplier replies later or a process is interrupted.

**Responsibilities:** Coordinate handoffs, supplier conversations, waiting, deadlines, budgets, retries and recovery. Save progress so work can resume. Validate a proposed action against the permitted workflow before executing it, and reconcile uncertain message delivery before retrying.

**Result and boundary:** Every case has a recorded next step, waiting condition or completion outcome. Specialist agents and the ACC propose what should happen; the workflow controls execution. One workflow owns each supplier thread.

#### Layer 3 — Evidence and state layer

**Purpose:** Maintain a reliable record of the request, supplier evidence and progress of the case.

**Responsibilities:** Preserve requests, supplier claims, quotations, conditions, messages and decisions with their sources, dates, versions and access limits. Keep earlier versions, identify changes and make unresolved conditions explicit. Supplier and pricing records can support later requests after freshness and relevance checks.

**Result and boundary:** The saved case record supplies traceable facts for a decision. The model's working context is a selected view of that record. Retrieval or storage alone does not establish that a claim is current, correct or applicable.

#### Layer 4 — AI capability layer

**Purpose:** Understand language and evidence well enough to support the next sourcing decision.

**Responsibilities:** Retrieve relevant material, interpret requests and replies, extract commercial conditions, match evidence to requirements, identify uncertainty, draft communication and propose actions. Use language models, search, embeddings, classifiers or rerankers where their task and measured value justify them.

**Result and boundary:** This layer produces source-linked interpretations and proposed actions, including explicit unknowns. Conventional code handles arithmetic and exact business rules. This is the main contribution of Applied NLP; the complete production system uses its outputs.

#### Layer 5 — Context-control layer

**Purpose:** Check whether the information being used is suitable for the current decision and choose a response when it is not.

**Responsibilities:** Context/state assessment flags missing, conflicting, stale, ambiguous or unsupported information. The Adaptive Context Controller uses those signals to select a bounded response: continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop.

**Result and boundary:** The ACC passes its selected response to the workflow for validation and execution. It does not create missing evidence, authorize a purchase or execute the action itself. The controller study keeps model weights fixed.

#### Layer 6 — Model Service layer

**Purpose:** Give the sourcing software one shared way to call a language model.

**Responsibilities:** Send the selected input, receive the model's interpretation or proposed action, and record the model version, response format, latency and cost. K2 Horizon is the preferred model family to evaluate behind this replaceable interface, subject to feasibility checks.

**Result and boundary:** The service returns a model response for the surrounding system to check. It does not own the sourcing workflow or grant action permissions. The five specialist roles share one validated runtime model where practical. Model routing is a future option only if measured need justifies it.

#### Layer 7 — Business controls and authority

**Purpose:** Enforce the buyer's limits and keep commercial decisions accountable throughout the workflow.

**Responsibilities:** Apply explicit arithmetic, mandatory conditions, recipient permissions, spending and operating limits, and action validation. Preserve the difference between an authorized routine supplier message, a change to the request, a commercial commitment and a purchase decision.

**Result and boundary:** Permitted routine actions proceed within the mandate; exceptions and purchasing decisions go to the authorized buyer. A fluent model response or an ACC recommendation cannot override these controls.

#### Layer 8 — Operations and later learning

**Purpose:** Keep the service dependable and test proposed improvements before releasing them.

**Responsibilities now:** Monitor quality, cost, failures and recovery; retain traceable versions of data, prompts, models and code; and support controlled releases and rollback.

**Responsibilities later:** Use permitted case records, corrections and reviewed examples to prepare training data. Compare the selected K2 starting model, SFT, SFT plus DPO, and further SFT on the preferred answers without DPO. The two final alternatives branch from the same SFT checkpoint.

**Result and boundary:** Training produces a candidate model that must pass independent evaluation and a release decision. Completing a sourcing case does not automatically change model parameters. AI in Production covers the dependable service; the later individual capstone includes model specialization within the full integrated system.

#### How the layers work together

NLP and retrieval construct the current state. A separate assessment flags missing, conflicting, stale, ambiguous or unsupported information. The ACC uses those signals to choose what happens next; the durable workflow validates and executes permitted actions. The ACC study keeps model weights fixed. The later model study changes the sourcing model while keeping the controller and other system controls fixed.

#### Model access and K2 feasibility

The intended initial path is **five specialist agents → shared Model Service → one validated runtime model where practical**. An application programming interface (API) defines how the software calls a model, regardless of who trained or hosts it.

**K2 Horizon is the preferred model family to evaluate.** The [Institute of Foundation Models release](https://ifm.ai/blog/k2/) identifies the family and its open model release. Its published benchmarks do not establish performance on this sourcing task. The system keeps K2 replaceable through the Model Service, and an existing hosted model can support the initial build while K2 feasibility is checked.

Start with one validated language model where practical. Arithmetic and exact rules use conventional code; semantic retrieval uses an embedding model; a classifier or reranker is used only when it improves the relevant task. Routing among models, including K2 variants, is a future option only if measured quality or cost justifies it; it is not part of the intended initial implementation. No K2 size is permanently assigned to an agent, and a large model is not assumed necessary for every decision.

The capstone comparison must select and record one feasible K2 starting checkpoint, its licence, response/tool format, training method and serving requirements. Here **base K2** means that selected version before this project's sourcing-specific training; it may already have received general instruction or reasoning training. All four comparison arms start from that same version. If K2 cannot meet the agreed resource and quality requirements, a different model requires an explicit revision to the study.

The project does not develop a new inference engine or KV-cache manager, which reuses computation for earlier text. Serving tools such as vLLM or Dynamo are optional infrastructure if the selected model, available hardware and measured workload justify them.

#### How a case moves through the system

```text
Internal request / buyer workspace
                |
        Request and case service
                |
      NLP + retrieval understand evidence
          and construct current state
                |
      Specialist proposes an action
                |
 Context/state assessment produces signals
                |
 Adaptive Context Controller decides:
 continue; retrieve/re-ground; reconstruct;
 revise; clarify; escalate; or stop
                |
 Durable workflow validates and executes
                |
  Search + source / email + document adapters
                |
 versioned case state + supplier/claim/quote store
                |
 Comparison + evidence-backed recommendation

Model inference is a called service. The ACC is neither that service nor the agent runtime.
All actions produce observable events, costs and source references.
```

Learning is separate from live execution: permitted traces and corrections form a versioned dataset; training produces a candidate; offline evaluation and a release decision determine whether it enters service. Completing a case never changes model parameters automatically.

### Components and responsibilities

| Component | Build responsibility |
|---|---|
| Buyer workspace and API | Request intake, clarification, visible progress, evidence inspection, quote comparison and export. |
| Language pipeline and retrieval | Understand requests, messages and quotations; extract and match evidence; retrieve relevant passages; and construct current state with source references and explicit unknowns. |
| Model Service | Give specialist roles a shared interface to the selected language model. Record model versions, response format, latency and cost; validate a K2 candidate before adopting it. Keep model routing as a future option only if measured need justifies it. |
| Specialist agents and durable workflow | Coordinate the Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent. Specialists propose actions; the workflow enforces budgets/deadlines and authority, shares versioned case state, persists handoffs, waits for replies and validates execution and retries. |
| Context/state assessment | Compare the constructed state and proposed action with current requirements and evidence; produce source-linked signals for missing, conflicting, stale, ambiguous or unsupported information. |
| Adaptive Context Controller | Use those signals at inference time to decide whether to continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop. It does not execute the action. |
| Tools and persistence | Search/source adapters, document parsing, mailbox integration, relational records and source-file storage. Maintain original evidence and normalized views. |
| Operations and evaluation | Traces, cost accounting, fault/replay harness, versioned configurations, regression checks, deployment and recovery documentation. |
| Experience review — later phase | Build review interfaces and dataset exports; preserve the decision-time evidence, alternatives, reviewer judgment, corrections and permissible uses. |
| Model adaptation and release — later phase | Reproducible training, model/adapter registry, independent evaluation, serving integration, release checks and rollback. |

A practical build can use Python, relational and file storage, a persistent workflow library and an API-served model. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) already offers checkpointed thread state and longer-term stores; persistence is not the invention. Five bounded specialist roles may share one model and durable workflow. A single-agent reference tests whether handoff and coordination costs are justified.

### Specialist agents and established methods

An agent is a bounded AI worker with a defined task, permitted tools, structured inputs and outputs, and explicit authority limits. Specialist roles can use the same language model.

| Specialist agent | Responsibility | Technique explained |
|---|---|---|
| Sourcing Brief Agent | Turn the internal request into a buyer-facing sourcing brief and the content for a supplier-facing request package. | Requirements decomposition: preserve specifications, quantities, deadlines, mandatory conditions, preferences, authority limits and unresolved questions; prepare RFQ/specification content or, for services, an SOW without inventing buyer priorities. |
| Market Research Agent | Search beyond familiar suppliers and verify relevant claims. | Market mapping and evidence triangulation: search broadly and check each important claim against suitable sources; copied claims are not independent evidence. |
| Qualification Agent | Check eligibility, suitability and relevant risks. | Stage-gate qualification and risk-based due diligence: check mandatory conditions before scoring preferences and investigate higher-risk claims more deeply. |
| Outreach & Negotiation Agent | Use the confirmed request package; coordinate authorized outreach, correspondence, clarification, follow-ups and bounded negotiation of revised offers. | Durable workflow: record each conversation, wait for replies, resume safely and reconcile uncertain sends. Routine messages stay within the buyer mandate. |
| Commercial Intelligence Agent | Read and structure offers, check costs and conditions, question unsupported scope or overlaps, use comparable price evidence when available, and prepare the commercial recommendation. | Total Cost of Ownership (TCO) considers acquisition and relevant documented lifecycle costs. Multi-criteria decision analysis (MCDA) compares cost, delivery and other buyer-defined criteria. |

Decision tables preserve qualification and escalation rules; provenance links conclusions to source and version; the ACC checks for outdated, conflicting or unrelated information. The model interprets evidence and proposes actions, while deterministic code controls arithmetic, mandatory rules, permissions and authority. Each handoff carries case/requirement versions, evidence IDs, unresolved conditions, permitted actions and cost; one workflow owns each supplier thread. Outreach and bounded negotiation do not require per-message approval inside the mandate, but request changes, commitments and exceptions remain with the buyer. Missing cost stays unknown. TCO uses a declared evidence-backed scope, and MCDA uses buyer-defined criteria after mandatory gates.

The design references [BPMN](https://www.omg.org/spec/BPMN/2.0.2/) for processes, messages, waiting and exceptions; [DMN](https://www.omg.org/spec/DMN/1.5/) for decision rules; and [W3C PROV](https://www.w3.org/TR/prov-primer/) for evidence origins and derivations. [World Bank procurement guidance](https://www.worldbank.org/en/about/rated-criteria) and [MCDA guidance](https://analysisfunction.civilservice.gov.uk/policy-store/an-introductory-guide-to-mcda/) inform transparent comparison; [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) informs risk, testing and monitoring. These references imply no certification, conformance or measured advantage.

### Agent workspaces and commercial offer review

Each specialist has controls for its own sourcing work within the same saved case. The buyer can open a specialist directly without directing the whole workflow step by step. Uploads are available where a document supports the job; an upload box is not the definition of an agent.

| Agent | Its job for the buyer | How it does the work | What the buyer sees and can do |
|---|---|---|---|
| Sourcing Brief Agent | Make the purchasing need clear. | Read the buyer's description, propose known requirements and ask about missing quantities, dates, scope and acceptance conditions. Keep proposed wording separate from confirmed requirements. | Describe the need, review the proposed brief, answer questions and explicitly save a requirement version. |
| Market Research Agent | Find supplier candidates and market options. | Use the shared Model Service to adapt search, page inspection and known-site exploration to gaps; retain source passages, candidate identities, coverage and a durable usage ledger. Discovery does not establish suitability. | Set the goal, area, depth and finite allowance; inspect actual actions, evidence and gaps; pause, resume or explicitly increase work; select candidates for Qualification. An unconnected source reports that no web search ran. |
| Qualification Agent | Check whether suppliers meet the mandatory conditions. | Compare current source-linked evidence and quotation facts against each mandatory requirement. Keep failed conditions and missing evidence separate. | Run the check, inspect each condition and its source, and supply or correct missing evidence. |
| Outreach & Negotiation Agent | Obtain and clarify supplier commitments. | Prepare supplier-specific requests and questions using the current brief and that supplier's unresolved terms; retain replies and revisions; apply the existing mandate before communication. | Prepare or edit a request, clarification or revision message; inspect replies and the conversation record. Initial delivery remains within the configured sandbox. |
| Commercial Intelligence Agent | Understand the real cost and commercial questions in an offer. | Extract source-linked service lines and conditions; calculate amounts in code; inspect need, quantity, rates, structure and terms using the brief and available comparable evidence. | Upload an offer, review its lines and cited pages, record a quotation version, inspect questions and the proposed commercial action. |

The commercial offer record retains supplier identity, explicit currency, categories, descriptions, quantities, durations, units, charging bases, rates, quoted totals, fees, discounts, taxes and conditions. PDF page references, worksheet labels or retained original passages remain inspectable. Packages have one priced parent and unpriced included components. An unpriced component is not a zero-cost independent item. Distinct rows with similar descriptions retain their original context.

Code checks quantity times rate, quantity times duration times rate, fixed amounts, category totals, subtotals, fees, discounts and tax. A derived fee percentage is labelled as derived. An assumed percentage base remains a question. Missing currency remains unknown; location never establishes it. Conditional totals stay separate from amounts that can support a commercial decision. An arithmetic mismatch, unsupported charging basis or material missing condition blocks readiness.

Commercial questions cover whether an item is needed, whether its quantity fits the request, whether a rate has comparable support, whether scope overlaps, and whether conditions fit buyer requirements. Separately priced management roles plus a management fee trigger a question about overlap; they do not prove double billing. Allowances, exclusions, advance payments, rental or ownership exceptions, start triggers and cancellation exposure retain their stated conditions. A source-bearing question is more useful than an unsupported allegation of excessive pricing.

Benchmark comparisons require permitted, dated, supported price observations with an explicit basis for equivalent scope, quantity, duration, unit and currency. Internal purchase observations and prior quotations remain distinct. Expired or incomparable observations are excluded. When no suitable observation exists, the result says that no verified comparable benchmark is available. The model never supplies a market price as a fallback fact. A calculated opportunity against a comparable observation is conditional, not an agreed or realized saving. Historical purchase integrations and external benchmark services require separately authorized sources before use.

The commercial action is APPROVE, NEGOTIATE, HOLD or REJECT with reasons and targeted questions. A failed mandatory condition supports REJECT; unresolved material facts support HOLD; supported negotiable concerns support NEGOTIATE. APPROVE is a recommendation for the buyer, not an award or payment. Readiness still requires the case's mandatory conditions and completion criteria. Arbitrary health scores, uncalibrated confidence percentages, invented saving ranges, broad live-category expansion and later model training are excluded from this change.

Language understanding and proposed questions use the shared Model Service. An explicit table reader can provide a labelled proposal when the model is unavailable. Neither extraction path certifies factual completeness: source checks, arithmetic checks and buyer review remain necessary. The event-production offer supplied for development is a structural stress test; it does not establish live event-production deployment, production readiness or achieved research results.

### Direct specialist experience and shared appearance

The buyer may start a new task with any of the five specialists, or continue an existing case. Starting a task creates one durable sourcing case with an exploratory description, an optional delivery area, no invented requirements and no purchase authority. Each specialist asks only for information material to its own job. Research and qualification do not have to run before a supplied offer can be reviewed or supplier wording prepared. Qualification and a final purchasing recommendation still need confirmed requirements and appropriate evidence. Opening a screen does not complete a stage.

The same workspace is used when the coordinated flow reaches that specialist. An optional handoff keeps the same case, current requirement version, source references, questions and buyer limits. There is no second case or separate agent memory to reconcile.

Desktop workspaces use the existing Precision, Editorial or Command profile, light/dark canvas and reading size. They share a compact case header, specialist navigation, brief context and consistent controls. Detail panels keep source text and usage available without stretching every result into a large row. Phone and tablet design remains deferred. Appearance changes never change case facts, supplier evidence or authority.

### Market Research: approved component core and implementation boundary

The approved component design is locked in [Market Research Agent · component core](SAQR_MARKET_RESEARCH_CORE_V1_5_2026-10-18.md). It governs standalone and coordinated research, the five user-facing stages and their logical/technical method, the search and evidence approach, the full purchasing menu and the Marketing & Media first pilot. It preserves the five specialists, same case, Model Service, assessment, ACC and deterministic controls. Local implementation and hypothetical workflow verification are recorded below; live quality and coverage remain unvalidated.

The Market Research Agent investigates how the market could meet the buyer’s current request. It discovers suppliers beyond familiar names when the goal needs discovery, explains relevant supply arrangements, investigates candidate claims using suitable sources, and returns useful findings with evidence, important unknowns and a next action. The activities may repeat or be skipped according to the question; no fixed search sequence is required.

| Step | How it works logically | How it works technically | What the buyer sees |
|---|---|---|---|
| 1. Describe the goal | Say what you want to learn: understand a market, find suppliers or investigate a company. Starting directly creates the same saved case used by the full workflow. | K2 interprets the request through the shared Model Service. Code saves the original wording and proposed fields; assumptions remain visible and do not become confirmed requirements. | An editable summary of the research goal, specific purchase, category and important gaps. |
| 2. Review the starting point | Check the investigation, relevant area, depth and allowance. Use only guidance relevant to this purchase and records you may reuse. | Code selects permitted case context and checks limits. K2 proposes useful questions; code validates allowed actions. Category guidance does not create requirements or widen permissions. | A reviewed goal, area, purpose and visible allowance. A short conversation clarifies only material gaps. Local supplier discovery requires an area; a general overview may omit it. |
| 3. Investigate and adapt | Revisit saved evidence, find new websites, read promising sources and investigate material gaps. Change direction when the evidence warrants it. | K2 proposes the next action. Code checks access and case version, reserves usage, executes a permitted request and saves a checkpoint. Relevant passages are selected with SQLite FTS5/BM25. Selected public pages use the controlled HTTPX/Trafilatura reader. | Actual searches and inspected sources, progress, evidence and gaps; pause or stop. No pretend activity or automatic unlimited retries. |
| 4. Review findings | Answer the question with evidence. A broader search explains market options and candidate fit; a focused question gets a concise supported answer. | Code reuses the accumulated finish draft. A separate fresh context through the same Model Service checks every material final statement against exact evidence before readiness or handoff. Text support does not establish independent truth or supplier qualification. | Findings ready for review, waiting for a necessary answer, or a partial result with an explained limit. Unknowns and supplier statements remain clear. |
| 5. Continue or hand over | Ask a follow-up, return later or send selected findings to the appropriate existing specialist. The full sourcing flow is optional. | Code keeps the same case, evidence, versions and cumulative usage. Changed requirements trigger reassessment. Supplier questions and sourced answers use the existing explicit Outreach handoff. | Saved work and a clear next action. No automatic email, supplier commitment or purchase. |

Market Research uses Saqr’s focused public supplier index. Reviewed trusted hubs, bounded observed-link exploration and automatically selected Common Crawl captures supply dated leads. Software finds the catalogue blocks and saved-page ranges from the approved recipe; operators do not choose archive files. SQLite FTS5/BM25 searches retained passages; the controlled reader inspects admitted current sources. Source-purpose, subject, dates, conditions and complete final review gate readiness. The executable Tavily/Brave clients are retired; credentials and legacy settings cannot activate them. Semantic/hybrid retrieval and bounded reranking remain measured, separately promoted options; no extra production model or vector service is selected.

Plans may change within the current brief and allowance, with the revision and reason retained. The return is a supported market view and candidate-to-requirement evidence where relevant, questions with owners, sources/actions/usage and an honest ready, waiting or partial outcome. A focused question receives a concise supported answer. Publicly answerable material gaps require proportionate investigation; an arbitrary supplier count or next-action list does not establish completion.

The approved 18 October 2026 refactor adds atomic candidate handoff and answer linking, provider-independent discovery/reading, finite collection jobs, canonical public snapshots and a rebuildable supplier index, question-specific source/date policy, permission-mapped operator controls and current-review release binding. The selected index pilot is event photography serving Dubai; the prior Abu Dhabi operating record and existing cases remain unchanged. Local fixture evidence does not establish independent quality or live market coverage. Live source access, maintenance prices/budgets, independent labels and release remain separate gates.

Existing PDFs and presentation exports retain their prior approved content and version. They are historical exports until an editable revised design is approved for export; the active editable source is v1.10.

### Market Research: adaptive investigation within a finite allowance

The buyer can start with a short request, review a proposed goal, confirm an area when local supplier discovery needs one, choose Quick, Standard or Deep, and see a finite allowance before work begins. Depth guides how the model investigates; it does not grant unlimited calls or guarantee a quality level. The research goal can be exploratory and remains separate from confirmed purchasing requirements. A material missing detail is returned to the buyer instead of guessed.

| Step | What happens logically | Technical boundary | What the buyer sees |
|---|---|---|---|
| 1. Prepare | Read the current brief, saved case evidence and known suppliers; identify what still needs investigation. | Save the goal against the case and requirement version. Select a bounded context; unrelated cases, mailbox contents and full offers are excluded. | Editable goal, delivery area, depth, connection status and allowance. |
| 2. Choose | Decide the next useful query, page inspection, website-path lookup, clarification or stopping outcome. | The existing shared Model Service returns a structured decision. Code validates the allowed action and retains a short investigation plan with dated, reasoned revisions. Mandatory requirements remain independently checked. | Actual saved reasoning summaries, coverage areas and unresolved questions. |
| 3. Investigate | Search for leads, inspect promising source pages and follow relevant observed paths when useful. | Owned supplier-index search and separately released source reading; bounded request size, response size, time, URL access and depth. Search answers are disabled. Page inspection uses URLs discovered in the investigation. | Actual queries, inspected source addresses, retrieval dates and retained text. |
| 4. Assess | Interpret supplier capabilities and revisit gaps, including gaps for suppliers already known. | Candidate identity must agree with its source website and its supporting passage must occur in retained text. Source claims and interpretation remain distinct. | Potential options or partial evidence, exact supporting passages, supplier-statement labels and missing capacity, availability or terms. |
| 5. Return | Stop when the investigated scope supports qualification, useful searches are exhausted, no suitable candidate is found, a buyer detail is missing or an allowance is reached. | Supplier-research readiness requires evidence-linked findings, coverage of every plan area and mandatory requirement, and supported candidates. Overviews and company investigations have a separate answer-ready outcome: supported findings and plan coverage, without implying supplier suitability or completed qualification. Publicly answerable material gaps prevent either ready outcome; unresolved questions retain owners and next actions. Company count alone is insufficient. | An explained outcome, saved findings and an optional selection for Qualification. No automatic purchase or supplier commitment. |

Research is a saved loop rather than one large prompt or an unrestricted crawler. Each checkpoint executes at most one counted model or source request. Model context contains a limited selection of source passages and structured case fields. Original retrieved text remains inspectable separately. Invalid source claims or actions trigger the existing ACC review path; deterministic controls still decide execution permission.

### Market Research: five procurement activities and evidence handoffs

The approved research concept uses five activities within the existing saved investigation loop. They may repeat as evidence changes and do not add five services or five compulsory tool calls.

| Research activity | Method and implementation boundary | Saved result |
|---|---|---|
| 1. Review the request and relevant history | Read the current brief and case evidence. Select earlier records by category, jurisdiction, source-case access and reuse permission. Keep original dates; prior conditions require rechecking. | Current requirements, starting leads and material gaps. |
| 2. Discover additional suppliers | Search by request, service/product alternatives, location and useful supplier relationships. Use available supplier, manufacturer, directory, association, procurement and official sources for the question they can answer. | New discovery leads and original source material. |
| 3. Investigate promising candidates | Bind the candidate to its own domain or a named saved supplier record. Keep exact supporting passages per claim, including distinct claim sources. A page or register result does not automatically establish independent support. | Candidate relevance, claim evidence, dates and unresolved identity or suitability conditions. |
| 4. Investigate important gaps | Inspect appropriate sources where accessible. Prepare specific supplier questions for current availability, capacity or other supplier-only facts. Save these for Outreach in the same case. Explicitly link a recorded, current evidence passage for the same supplier before treating a reply as sourced. | Open questions, source-linked answers and updated findings when research explicitly continues. |
| 5. Return the findings | Report potential suppliers, relevance, supporting evidence and remaining questions. Stop when the plan is adequately covered, useful searches are exhausted, clarification is needed or an allowance is reached. | Supported findings or an explicitly incomplete result, with a recommended next action. |

Prior-case retrieval uses category and jurisdiction together with source-case access and reusable evidence permission. Earlier records retain their original dates and remain leads requiring freshness and request-condition checks. Volatile facts such as availability and capacity need current evidence. Superseded, contradicted, expired or inaccessible material cannot establish current coverage. The local implementation selects a bounded record set; it does not perform semantic retrieval across a complete supplier database.

Each candidate can retain distinct sources for its material claims. Exact source passages remain separate from the model's interpretation. Official registers, issuing bodies and manufacturers are appropriate only for the facts within their authority; finding or reading such a page does not automatically make a claim independently verified. The current build uses the released discovery connection, controlled selected-source reading and saved documents, without dedicated registry connectors.

Supplier-only questions are saved with the candidate and current brief version, then shown to Outreach for that supplier. No message is dispatched by this handoff. The buyer can explicitly link current supported or supplier-stated evidence for the same case and supplier to a saved question, then continue research within the remaining allowance. Unlinked recorded answers stay unverified. Answers and their evidence links survive restart; a changed brief requires review. This implementation does not add automatic mailbox-triggered research resumption.

When external search is unavailable, research returns dated current-case records and permitted historical starting leads labelled internal-only, without paid discovery requests or a claim of wider market coverage. Optional request interpretation still counts as a model request. Suitable supplied candidates may proceed to the existing qualification checks, with that limitation visible. Adaptive planning still requires the shared Model Service and a released source connection.

The architecture UI retains prior concept snapshots as historical material and explains the current owned-index method separately. The approved 18 October 2026 refactor adds atomic candidate handoff and answer linking, provider-independent discovery/reading, finite collection jobs, canonical public snapshots and a rebuildable supplier index, question-specific source/date policy, permission-mapped operator controls and current-review release binding. The selected index pilot is event photography serving Dubai; the prior Abu Dhabi operating record and existing cases remain unchanged. Local fixture evidence does not establish independent quality or live market coverage. Live source access, maintenance prices/budgets, independent labels and release remain separate gates.

### Research usage, interruption and evidence controls

Every paid action reserves its request count, model input/output allowance, source credits and configured AED cost before dispatch. Reservations and actual or uncertain usage are stored in a case-level ledger. Starting a fresh plan, retrying, changing the brief or restarting the service does not reset earlier usage. Missing usage retains a conservative estimate. A lost response is not automatically repeated. Reported usage exceeding its reservation pauses work for review and retains the actual charge.

The buyer can pause, continue, stop or explicitly increase the allowance with a reason. Increasing it does not itself restart a paused investigation. No new paid action starts after a pause, stop, changed brief or exhausted allowance; an already submitted request may finish. Saved state, source records and usage survive restart. A changed brief marks earlier findings as requiring reassessment and prevents a current handoff from that earlier investigation.

Trial defaults are twelve total requests, five minutes, 216,000 model input/output units and twenty-four source credits per case. These are finite development limits requiring calibration, not validated budgets or promised coverage. A new case can start with at most forty requests; an explicit buyer increase can extend the case limit to two hundred. Money limits are available only with configured model and source prices. Unknown cost is displayed as unavailable, never as zero. Research allowance and the buyer's purchasing budget are separate.

Source records retain address, retrieval time, original text, content hash and material type. Search excerpts are discovery leads. An inspected supplier page remains supplier-stated evidence rather than independent verification. Saving a candidate attaches discovery evidence with unresolved status; it does not establish qualification. Candidate-linked sources remain retained when older working context is trimmed. Missing availability, capacity, full responsibility, currency, commercial terms and prices stay open for the relevant specialist.

### Connection and implementation status

Market Research uses Saqr’s focused public supplier index. Reviewed trusted hubs, bounded observed-link exploration and automatically selected Common Crawl captures supply dated leads. Software finds the catalogue blocks and saved-page ranges from the approved recipe; operators do not choose archive files. SQLite FTS5/BM25 searches retained passages; the controlled reader inspects admitted current sources. Source-purpose, subject, dates, conditions and complete final review gate readiness. The executable Tavily/Brave clients are retired; credentials and legacy settings cannot activate them. Semantic/hybrid retrieval and bounded reranking remain measured, separately promoted options; no extra production model or vector service is selected.

The local implementation supports durable research controls, replay-tested decisions and job-specific screens for all five specialists. Without a released search connection, the workspace saves the goal and clearly reports that no web search ran. It can still accept known suppliers and inspect existing evidence. Without the Model Service, adaptive planning is unavailable. Local tests and an authentic offer used as a structural stress test do not establish live research quality, supplier authority, production readiness, economic benefit or academic approval.

The five roles, one durable case, shared Model Service, ACC, deterministic commercial controls, controlled actions and buyer authority remain the core. Research questions, study comparisons, course boundaries, brand assets and later model-training plans are unchanged.

### Choosing the next sourcing action

For each supplier and request, a requirement–evidence table records every mandatory condition as supported, contradicted or unknown, its source, pending replies and conclusions made stale by change.

After an incoming event, perform five operations:

1. Update the affected facts and their scope; preserve earlier versions.
2. Mark dependent eligibility/comparison conclusions for reconsideration.
3. Generate permitted actions: targeted search, authoritative lookup, supplier clarification, follow-up, broader discovery, recomparison or completion.
4. Prioritize actions by the importance of the unresolved issue, estimated chance of resolving it, time remaining and expected effort/cost. Log a short auditable rationale and the targeted issue.
5. After the action-specific uncertainty assessment, controller decision and deterministic workflow validation, execute, record the observation and reconsider the next action. Stop only when predeclared completion conditions are met, or return an explicitly incomplete result when limits are reached.

The initial priority policy uses explicit rules of thumb (heuristics) developed on development cases; its scores are not calibrated probabilities. Numeric checks stay deterministic, and a missing fact is distinct from uncertainty about an available fact. Baselines retain this business-action logic. Predeclared completion requires adequate comparable offers where available, resolved or escalated evidence and a traceable recommendation; budget exhaustion or three replies alone is not success, and the system cannot claim to exhaust the open market.

### Adaptive Context Controller

**Control loop:** Incoming information updates the versioned case. NLP and retrieval construct the permitted state; a specialist proposes an action; and an explicit assessment produces source-linked signals for missing, conflicting, stale, ambiguous or unsupported information. The workflow validates the controller's result before execution, then returns observations and outcomes to the case and audit history.

**Context problem or action problem:** Refresh or reconstruct context when relevant evidence is absent, outdated or conflicting. Request action revision when sufficient evidence is present but the proposal is unsupported. Both problems may coexist and diagnosis can be wrong, so the study evaluates it. If a fact does not exist in permitted evidence, clarify or escalate instead of rebuilding context repeatedly.

**Action-specific gate:** Judge sufficiency for the proposed action. An unknown delivery date may block a recommendation while allowing a clarification email. A controller pass only permits workflow validation; deterministic checks still enforce current versions, mandatory rules, authority, recipients and budgets. The ACC cannot authorize a purchase, award or payment. Routine messages and bounded negotiation remain autonomous only within the buyer mandate.

**Bounded assessment:** Keep evidence status, extraction/model uncertainty and action-priority heuristics separate. Use observable records and outputs rather than hidden model reasoning. Fix diagnostic rules, action thresholds and retry/time/cost limits on development cases; call scores calibrated only after validation. Recheck every repaired or revised proposal. Unresolved uncertainty or exhausted limits lead to clarification, escalation, stop or an explicitly incomplete outcome. This is a proposed interface, not a validated algorithm.

The Adaptive Context Controller is the inference-time agentic control component between context/state assessment and execution. From the current requirements, source-linked evidence and versions, supplied context and proposed action, it selects one of seven bounded responses: continue; retrieve or re-ground; reconstruct context; revise; clarify; escalate; or stop. It records the trigger, affected work, result and full cost. Adaptive means timing and response depend on the case; it does not require a learned controller. An intervention cannot invent a missing fact.

For diagnosis, test an offer revised from ten-day to twenty-day delivery when the buyer requires twelve days. If the agent relies on the earlier promise, compare targeted refresh and reconsideration with ordinary version filtering and full refresh. Normal cases reveal unnecessary interventions and their costs.

### Later post-training model specialization: supervised fine-tuning and DPO

The later capstone tests SFT and DPO on one selected K2 starting model. The ACC, its assessment settings and any model used for assessment remain unchanged during this comparison.

**SFT** uses reviewed demonstrations, such as current request and quotation evidence paired with a correct, supported structured interpretation or action. [Hugging Face SFT documentation](https://huggingface.co/docs/trl/en/sft_trainer).

**DPO** uses preferred and rejected responses to the same input; its standard form does not require a separate reward model. Labels reflect current evidence, mandatory requirements and useful action rather than fluent wording. DPO is a candidate method, not a guarantee of correctness or improvement. [Rafailov et al., DPO](https://arxiv.org/abs/2305.18290).

The bounded target is evidence interpretation and the proposed next action, recorded with the affected requirement, source IDs, explicit unknowns and a short auditable reason. This observable record does not claim to reveal hidden reasoning. Workflow permissions, budgets, execution constraints, arithmetic and mandatory rules remain deterministic. Training a controller policy would be a separate experiment, not part of sourcing-model DPO.

### Model training, evaluation and release

1. **Establish the trainable-model baseline.** Select one K2 checkpoint that can perform the scoped tasks and fit the available training and serving resources. Check its licence and supported tool/response format. Record its exact version and prior training stage. Develop a strong prompt on development cases and record weaknesses.
2. **Train with correct demonstrations.** Fine-tune on reviewed examples of grounded interpretations and actions. Preserve a reproducible supervised checkpoint and an untouched base checkpoint.
3. **Add preference training.** Starting from that same supervised checkpoint, use separately identified preference examples to test whether DPO improves decisions. For the standard DPO comparison, retain a frozen copy of the supervised checkpoint as the reference model. Record pair construction, training settings and the selection rule. [Hugging Face DPO documentation](https://huggingface.co/docs/trl/en/dpo_trainer).
4. **Evaluate before integration.** Compare the prompted K2 base, K2 after SFT, K2 after SFT plus DPO, and the same SFT checkpoint trained further on the preferred answers without DPO. Use reserved unseen cases, including ordinary cases, changing or conflicting terms, missing evidence and legitimate uncertainty. Report new errors as well as gains and full training cost.
5. **Release only when justified.** Integrate the selected version through the model service after the agreed quality and resource checks. Preserve rollback to the earlier system. A negative or inconclusive training result remains a valid research finding.

**Low-rank adaptation (LoRA)** learns added parameters while the base model’s weights remain frozen, which may make training more feasible. An adapter still needs its compatible base model and configuration; measured model size, sequence length and memory determine whether training and inference fit the budget. [Hu et al., LoRA](https://arxiv.org/abs/2106.09685).

The result is a task-adapted existing model, subject to its terms, not a newly pretrained or automatically self-improving foundation model. Supplier facts and changing prices remain in the retrievable knowledge store.

### Existing work and proposed contributions

Autonomous sourcing is established. [Keelvar](https://www.keelvar.com/sourcing-automation) describes automated sourcing workflows; [Fairmarkit](https://www.fairmarkit.com/platform/execution-agent) describes RFx execution and bid comparison. These vendor descriptions are not independent performance evidence. The project does not claim to invent sourcing automation, email automation or supplier databases, or to outperform products without access and fair comparison.

The [ReAct paper](https://arxiv.org/abs/2210.03629) establishes prior work on model reasoning with tool actions, so a strong tool-using agent is a required baseline. This review is not an exhaustive novelty search.

The initial contribution combines a working sourcing system with source-linked evidence and accumulating supplier/pricing database, an ACC that selects bounded interventions, and reproducible comparison with strong simpler systems. Retrieval, context shortening, context correction and saved workflow state already exist; the proposed controller must justify its added cost. Substantial applied engineering does not require a new foundation model.

The final phase adds a reviewed decision dataset, reproducible adaptation pipeline, a model or adapter if feasible, and evidence of value beyond the existing system. SFT, DPO and LoRA are established; possible contribution lies in the defined failure, review protocol, integrated artifact and fair test. Originality and commercial advantage remain unestablished pending a focused review of close adaptation and agent preference-training work.

The proposed failure is that agent actions may rely on misleading working context. The ACC selects an intervention according to the affected evidence and decision. The study then tests whether sourcing outcomes improve against strong baselines within the same total budget. This is a research hypothesis, not an established contribution.

### Technical architecture: one controlled action cycle

The controlled cycle is **request → evidence and current state → specialist proposal → context/state assessment → ACC response → deterministic workflow checks → execution → recorded outcome**. The buyer workspace and case API receive the request and show progress; NLP, extraction and retrieval construct state; search, mailbox and document adapters connect outside systems; and the case database, original documents and action record preserve what happened. The model is a called service. The controller is neither that service nor the runtime.

The workflow versions the request, gathers permitted evidence, records and interprets observations, assesses the proposed action, applies any context intervention, rechecks, validates and executes, reconciles the result, then continues, clarifies, compares or stops. Unknown delivery may block a recommendation while allowing a clarification. Missing facts require a targeted question, escalation or incomplete result. Every intervention records its trigger, evidence, result, time and cost; development cases fix rules and limits before final testing.

The five named specialists in the responsibility table are logical roles, not necessarily separate models or servers. Their handoffs use one case record and durable workflow.

### Architecture records and interfaces

The shared record schema requires the following fields.

| Record | Required fields |
|---|---|
| Input | Case and version, task, permitted evidence, authority limits, token/time/cost budget, record format version and model version. |
| Output | Result type, cited evidence and status, uncertainty in extraction or model output, missing fields, proposed next action, validation result, processing time and cost. |
| Failure | What failed, whether retrying is safe, any usable partial result, last saved workflow state and required human action. |

**Uncertainty boundary:** Keep source-evidence status separate from extraction/model uncertainty and action-priority heuristics. Call a score calibrated only after validation.

[W3C PROV](https://www.w3.org/TR/prov-primer/) guides **provenance and lineage**: the source, versions, transformations and responsible actor behind each conclusion. Handoffs carry case/version, evidence, unresolved conditions, permitted actions and cost; one workflow owns each supplier thread.

The initial deployment may use a small application service, worker, relational database and document storage. The diagram is logical, not an existing deployment or a vendor, cloud, queue, framework or vector-store commitment. Search, permitted web crawling, mailbox and parsing remain behind separate interfaces so failures can be contained. BPMN, DMN and W3C PROV are design references. TCO uses documented costs in a declared scope; MCDA applies buyer-defined criteria after mandatory checks, so low price never offsets a failed condition.

## 6. Data and evaluation plan

### Data acquisition and access

| Material | Planned use | Current limitation |
|---|---|---|
| Authentic internal requests and quotation/email histories | Establish realistic wording, ambiguity, commercial terms and change events. | A participating organization, permission and access are not confirmed. De-identification and separation of confidential commercial information are required. |
| Public supplier/catalog and applicable official pages | Real external discovery, identity matching, claim grounding and freshness checks. | Public visibility does not guarantee automated or redistributable access. Record permissions, source availability and allowed snapshots. |
| Annotated request-to-decision cases | Labels for requirements, suitability, quotation fields, interpretation of conditions, changes and expected final state. | Annotation budget and independent reviewer are not confirmed. |
| Controlled replay and sandbox mailboxes | Reproduce delayed replies, revisions, conflicting terms, outages and interrupted execution. | Diagnostic evidence; not proof of actual response rates, live savings or production adoption. |
| Small authorized live pilot | Measure genuine usability, buyer time, supplier responses and quotation readiness. | Proposed, not arranged. Absence of this pilot limits the applied claims. |

Planning scale is 40 sourcing episodes, about 120–200 documents/messages and 20–30 supplier entities: 12 episodes for development, 8 for validation and 20 for final tests, with related requests and revisions grouped to prevent leakage. These are feasibility targets, not collected data or a sample shown large enough to support a stated statistical claim. A proposed 5–10 request live pilot is separate.

Where feasible, two annotators label material decisions; disagreements are adjudicated and agreement reported. Test labels and future replies remain hidden. Hold out supplier identities and templates where possible, report residual sharing and public-web pretraining exposure, and label authentic, redacted and constructed cases.

Controller comparisons keep specialist-role allocation fixed and retain a single-agent reference. Role-allocation diagnostics use a separate allowance. The 240 main runs exclude the separately budgeted ablation and conditional live pilot.

### Initial controller comparisons

Across the four systems, keep the assessment interface, action-revision capability and deterministic execution checks common. The systems differ in planning and context intervention as described below. Count assessment, repair, reconsideration and verification in the total budget. The separate comparison using the same agent and evidence store tests the effect of the intervention policy itself. Additional tests of uncertainty handling or action revision use a separate declared allowance outside the 240 main runs.

Use four automated variants on the same held-out cases, with the same base model, tools, usable evidence, time/query/token budgets and communication opportunities:

| Variant | Purpose |
|---|---|
| Strong fixed workflow | Explicit requirement schema, normal document versions, configured search strategies, source checks, standard follow-ups and deterministic comparisons. Tests whether good engineering already solves the problem. |
| General tool-using agent | A well-prompted ReAct-style agent with retrieval, case separation, version tracking and the same tools/state access. Tests whether ordinary agent planning and state management are sufficient. |
| Full-refresh system | Use the same general sourcing agent, but on relevant change reconstruct its working context and rebuild the comparison from all current evidence. Tests whether targeted interventions add value beyond a full refresh. |
| Adaptive Context Controller | The same general sourcing agent augmented with the Adaptive Context Controller, using the same tools, evidence access and total operating limits. |

A manual-assisted subset supplies buyer-time context, not a randomized savings estimate. Replay freezes source versions and event schedules; live runs are separate because search and supplier behaviour cannot be matched. Inspect final state and decisions, following the state-based approach in [tau-bench](https://arxiv.org/abs/2406.12045), rather than fluency alone. Tau-bench is precedent, not a procurement dataset.

Matched runs start from the same supplier/pricing snapshot and cannot share outputs. Compounding-value tests run separately in chronological order, using only evidence available before each request.

### Metrics and decision rules

| Area | Measurements |
|---|---|
| Language and evidence | Requirement/condition extraction precision and recall; quotation-field accuracy; source-passage support; false verification; unsupported eligibility conclusions. |
| Sourcing outcome | Qualified suppliers discovered outside the starting database; usable comparable quotations; correctly resolved mandatory conditions; completed decision packages and explicitly incomplete outcomes. |
| Time and cost | Buyer active minutes; elapsed time to readiness; system processing time separated from supplier waiting time; queries, tokens, communication count and cost per successful package. |
| Continuity and operation | Stale conclusions after revisions; missed updates; duplicate RFQs; restart recovery; failed/unknown sends; queue delay and event-to-visible-update latency. |
| Purchasing knowledge | Duplicate/incorrect entity merges; factual freshness; correctness of reused supplier/price observations; traceability of stored facts. |
| Context intervention | Incorrect actions associated with interfering context; missed errors; unnecessary interventions; recovery success; additional latency, tokens and processing cost. |

There is no complete list of all relevant suppliers against which to measure open-market recall. Report qualified discovery yield and coverage against a pooled reference set, not all suppliers. Response rate accounts for elapsed time and approved follow-ups; quote readiness uses a defined completeness checklist.

Primary rule: improve evidence-supported package completion over the strongest automated baseline at matched budgets, or reduce effort at comparable quality. Before final testing, fix one primary outcome measure and its tolerance from development evidence and domain review. Illustrative targets are at least 90% accuracy on critical conditions, 95% citation support for material claims and 20% lower buyer effort without more than a five-percentage-point completion drop. These are proposed engineering targets, not faculty criteria, forecasts or evidence that 20 cases establish statistical **non-inferiority** (not worse by more than a predeclared margin).

Run three repeats per automated variant on the 20 held-out episodes: 240 evaluation runs. Report paired case-level differences, uncertainty intervals and all important failures; cluster repeated runs by case rather than treating every run as independent. The small evaluation is exploratory. A larger sample would be needed for strong statistical non-inferiority or commercial claims. In the controlled retry/restart tests, any duplicate outbound message or unlogged action is an engineering defect to investigate; zero observed failures does not guarantee universal exactly-once delivery.

The mechanism test compares adaptive intervention with fixed intervention and full refresh while holding the agent and evidence store constant. Count all controller calls, monitoring/recovery cost, missed errors and unnecessary interventions. The fixed-policy ablation requires a separate run count and resource allowance. If the controller does not beat simpler alternatives, retain the simpler system; names, tokens or messages alone are not success.

Correctness comes from independently labelled decisions and final state, not the controller's explanation. Compare ordinary cases with paired superseded, conflicting or unrelated context while keeping current authoritative evidence available. Separate failures that occur naturally, constructed interference, missing data and extraction errors; never weaken baselines to create an advantage.

### Additional data for model training

The 40 episodes support bounded system evaluation, not an assumed training set. The later phase sizes a separate dataset after annotation and training-feasibility pilots. Decisions from one episode are correlated, not independent cases.

Each learning record includes case/decision IDs, category, current requirements, evidence and versions then available, permissible actions, candidate outputs, preferred/rejected or tied judgment, source-supported reason, reviewer/adjudication data and use permission. Later observations may assess an earlier action but cannot enter its input or demand an unjustifiable action.

Review prioritizes mandatory conditions, current evidence, unknowns/conflicts, useful next action and unnecessary cost. Pairs must differ materially, not merely in length, and include valid completion and sensible continuation so training does not reward endless clarification or refusal.

Ties and unresolved judgments stay as metadata and outside standard DPO pairs until supported; difficult cases remain in independent evaluation. Candidate responses may come from operation, replay or permitted model-assisted generation, but generated alternatives require source review. Track authentic and constructed examples separately; models do not certify their labels or replace independent review.

### Domain supervision and independent evaluation

Mohammad Abu Jafar is the proposed lead domain reviewer and preference-design lead. He defines the rubric, reviews demonstrations and candidate actions, explains supported preferences and analyzes errors using mandatory requirements, quotation qualifications, commercial comparability, appropriate clarification and current evidence.

Because the author also designs and trains the system, a second experienced procurement reviewer should assess a predeclared held-out subset without knowing which variant produced each result, where feasible. Record agreement, adjudicate against evidence and retain valid alternatives. Participation and hours remain unconfirmed; category-specific claims need suitable expertise or authoritative evidence. If no reviewer is secured, report a study reviewed by one domain expert with limited external validation. Author preference, buyer requirements and independently supported correctness remain distinct; review never overrides evidence or workflow controls.

### Separating training, development and test data

Keep related requests, supplier identities where practicable, templates, conversations, revisions, near-duplicate pairs and alternate branches in one split. New capstone tests remain separate from Fall development/evaluation; inherited assessed cases are not fresh evidence. Training data updates parameters, development/validation selects prompts and models, and final tests open only after choices are fixed and never train the same claimed experiment. Report residual overlap and untestable public-model pretraining exposure. Evaluate performance in a new category without training on that category separately from adaptation using labelled examples from it.

### Comparing base and adapted models

The model study compares four versions built from one selected K2 starting checkpoint:

| Variant | Purpose |
|---|---|
| Base K2 with a strong prompt | Establish performance before sourcing-specific training. |
| The same K2 base after SFT | Measure the value of reviewed correct demonstrations. |
| The same K2 SFT checkpoint plus DPO | Measure the additional value of training on preferred and rejected answers. |
| The same K2 SFT checkpoint trained further on the preferred answers, without DPO | Test whether DPO improves on further supervised training using the same preferred answers. |

Both final variants start from the same SFT checkpoint. They are alternative branches, not successive steps applied to one model.

The first three variants compare successive training stages. The fourth checks whether DPO adds value beyond further supervised training on its preferred answers. DPO also uses rejected answers and preference relationships, so this comparison does not isolate the training objective from every difference in training information. Report data exposure, training/tuning effort and differences in compute. Conclusions apply to the tested DPO setup and cases, not to every preference-training method.

**Individual decision tests:** give every model the same request, decision-time evidence and permitted action choices. Record the proposed interpretation and action before controller intervention, then record the final validated outcome. Keep retrieval settings, tools, response/action format, ACC policy, assessment thresholds and any model used for assessment fixed. This reveals whether the model itself improved and whether the surrounding controls corrected or masked its mistakes.

**Complete workflow tests:** use the same starting records, permitted sources, replayed event schedules, communication opportunities and operating limits. Model choices may lead to different searches or follow-ups; record the resulting evidence differences rather than claiming every model saw identical passages. Evaluate these system outcomes separately from the fixed-evidence decision test. Live supplier interactions remain a separate pilot.

Select prompts and training settings using development and validation cases under declared, comparable effort. Use the same case-level time, tool and inference budgets, including retries and ACC calls, and report tokens and money. A different Fall API model is a separate practical reference; comparing different model families cannot establish the added value of DPO.

Report conditional, revised, conflicting and incomplete supplier terms as defined groups of unseen test cases, alongside ordinary cases. Cases can carry more than one label; report their counts and avoid treating overlapping groups as independent evidence. Test transfer to a new category or setting only when authentic data and a separate resource allowance permit it.

**Primary decision measures:** unsupported conclusions and mandatory-condition errors. Define the scoring unit and denominator before testing. An unsupported conclusion asserts a material fact or suitability judgment without sufficient current evidence. A mandatory-condition error treats an unmet or unresolved mandatory requirement as satisfied, or proposes an action that breaches it.

**Clarification and escalation:** reviewers judge whether the missing information requires a supplier question, a buyer decision or neither. Count appropriate responses, missed necessary responses and unnecessary requests. More questions or more escalation alone is not an improvement. Also measure valid completion, sourcing-package quality, stale evidence, missed updates, human effort, response time, full cost and new errors on ordinary cases.

Choose the primary outcome measure and practical acceptance threshold before opening final tests. Reviewers should be unaware of the model variant where feasible; resolve disagreements against the evidence and report uncertainty in differences across cases. Models may assist scoring but do not establish their own correctness.

Define long-running work by event count, turns, waiting periods, revisions and context size. Report natural failures separately from constructed interference. Extra training, tuning, repeated runs or controller interactions require declared samples and budgets.

### Testing whether value compounds

**Knowledge accumulation:** with model and controller fixed, evaluate requests chronologically and compare verified knowledge available before each request with the starting store while retaining the same current source channels. Count freshness and collection/curation cost; later replies and prices cannot enter earlier cases.

**Learned behavior:** train candidates on increasing earlier reviewed experience and test them on one untouched later set with the same evidence and controller. Record each cutoff, quality and category mix. More examples support a compounding claim only when future-case quality improves without unacceptable regression or cost.

These tests are outside the four-variant controller study. Changing memory and training together measures only the combined system; interaction comes later as a separately funded extension.

### Model acceptance criteria

Proceed to wider pilot only when the adapted model meets predeclared quality, improves the primary outcome measure enough to justify full cost and avoids unacceptable new errors on ordinary cases. Development evidence and domain review set thresholds; initial illustrative targets are not capstone criteria. Retain the prompted or supervised baseline when DPO adds no value and report worse, inconclusive or category-specific results. A well-supported negative result can still be a substantial individual contribution under committee expectations.

### What the pilot must reveal about operating reliability

| Layer | Measures and signals | Response |
|---|---|---|
| Model and decision quality | Critical-condition accuracy, source support, unsupported eligibility, stale actions, completed decisions and explicit unresolved outcomes and reviewer corrections; sample recent outcomes for performance degradation. | Compare with labelled reference cases and investigate before prompt/model promotion. Output confidence alone is not quality evidence. |
| Data and evidence | Missing fields, parsing failures, expired facts, false merges, new templates, category/source distribution changes and retrieval coverage. | Refresh or re-review affected evidence; examine distribution changes before calling them harmful drift. |
| System and resources | p95 processing latency, throughput, queue age, availability, errors/rate limits, restart recovery, duplicate/unknown sends, CPU/memory and storage; GPU utilization if self-hosted later. | Alert the operator with affected cases; throttle, reconcile, pause or roll back. Measure time to first token only where streamed interaction makes it relevant. |
| Business and responsible operation | Usable comparable quotes, buyer active minutes, qualified coverage, fairness-related exclusion patterns and cost per successful package. | Domain review of failure patterns and supplier exclusions; compare quality alongside effort, not quotation count alone. |

Separate supplier waiting from processing latency. Test multi-turn thread matching, clarification, revision accuracy, negotiation limits, escalation and unnecessary follow-ups; email volume or a lower price with worse terms is not success. Set alerts from declared-load pilots, not untested service levels. Unauthorized/unlogged actions, duplicate sends and cross-case disclosure require containment and investigation; zero observed defects is not a guarantee.

Here **p95 processing latency** is the time within which 95% of processing observations finish. **Time to first token** is the delay before streamed model output begins.

The first engineering slice uses 8–12 realistic requests from one category to test case records, extraction, a fixed evidence pack, comparison and incomplete outcomes, then adds permitted search and replayed mailbox flow. It tests the data model and buyer output before autonomy; it is outside the 20 held-out cases.

The controller study keeps five-role handoffs, source access, model, tools, revision and execution gates constant and counts all checks, repairs and retries. Fixed-policy ablation, uncertainty or role diagnostics, chronological knowledge, later training and the conditional live pilot each need separate counts and resources. Duplicate outbound messages or unauthorized/unlogged actions remain defects regardless of aggregate scores.

## 7. Course contributions and capstone

| Academic contribution | Main question in plain language | Place in the project |
|---|---|---|
| Applied NLP — Fall | Can the system understand sourcing documents while preserving conditions and evidence? | Evidence-grounded understanding, evaluated on fixed documents and replayed messages. |
| AI in Production — Fall, running concurrently | Can the sourcing service operate reliably over time? | The complete workflow, five agents, persistent state, ACC, recovery, monitoring and cost. |
| Individual capstone — later semester | Does the integrated system work on fresh cases, and does preference-based K2 adaptation improve decisions beyond SFT? | Full-system integration plus new individual data, model specialization and evaluation. |

Applied NLP and AI in Production run in parallel. Their outputs can support the later capstone under applicable faculty conditions; neither Fall assessment depends on the other succeeding. K2 sourcing-model SFT and DPO belong to the capstone. A small NLP classifier or reranker remains a separate, conditional course method.

### Applied Natural Language Processing — Professor Artem Shelmanov

**Proposed course title:** Evidence-Grounded Supplier Discovery and Quotation Understanding.

**Purpose and deliverables:** Interpret varied request, supplier and quotation language while preserving conditions, uncertainty and evidence. Deliver a labelled document collection, labelling guide, extraction/matching/retrieval pipeline, comparison with simpler methods and error analysis. Prompt and record-format design come first; a small supervised classifier or reranker is conditional on suitable labels, compute and measured value.

**Evaluation and independence:** Compare lexical with semantic/hybrid retrieval, direct with evidence-constrained structured extraction, and relation/condition interpretation against independent labels. Fixed documents and replayed messages keep the language study viable without live email. Its contribution is measured understanding and grounding, not tool count.

The [NLP syllabus](../../COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf) covers corpus/annotation, retrieval, adaptation, integrated applications and evaluation. The work connects to [Artem's published research interests](https://mbzuai.ac.ae/academics/faculty-directory/artem-shelmanov) without implying supervision. The [latest supplied proposal notice](OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md) requires one PDF with 1–2 main pages, an optional references page, and these sections in order: Motivation and objectives; Expected impact; Proposed approach and data; Evaluation; Expected deliverables. Preliminary results are not required. It records 30 September 2026, 15:59 LMS time without restating timezone; group membership remains unconfirmed.

### Artificial Intelligence in Production — Professor Manzoor Khan

**Proposed course title:** Reliable Autonomous Sourcing with Persistent Agent State.

**Purpose and deliverables:** Run sourcing across delayed events, retries, concurrent cases and changing information with measured cost and quality. Deliver the service, mailbox/document integration, saved case state, monitoring, repeatable evaluation tools, release and recovery procedures, and an operating report.

**Evaluation and independence:** Start with known structured updates and a fixed language component so runtime completion, recovery and resource use are independent of NLP progress. Add language variability separately; this is not another NLP accuracy experiment.

This matches the [Production syllabus](../../COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf) and [proposal brief](OFFICIAL/ai-production-project-proposal-deliverable-lms.md), and connects to [Manzoor's stated interests](https://mbzuai.ac.ae/academics/faculty-directory/manzoor-ahmed-khan/) without implying supervision. The brief has eleven sections; Production Strategy and MLOps/LLMOps Strategy each carry 20%. The latest LMS calendar displays 30 September 2026, 00:00 with unspecified timezone.

### Later individual capstone — complete sourcing system with model specialization

**Working model-specialization study title:** Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing.

**Applied contribution:** The intended individual capstone integrates market research, autonomous routine supplier communication, offer comparison, accumulated supplier/pricing knowledge, the ACC and model specialization, with Fall work attributed and new individual work evaluated freshly.

**Focused model-training question:** Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?

**Hypothesis:** Preference-based adaptation will reduce unsupported conclusions and mandatory-condition errors while improving appropriate clarification and escalation behavior.

The intended model family is K2 Horizon. The experiment begins only after a suitable starting checkpoint and training/serving resources are confirmed. K2 remains replaceable in the product architecture; changing the model family in this named research question requires a reviewed study revision.

**New work and evaluation:** Full-system integration, a new adaptation protocol, independently reviewed demonstration/preference data, reproducible SFT/DPO and a feasible model/adapter release. Compare complete sourcing outcomes separately from model training, hold the ACC fixed, and test transfer in a new category or setting when authentic data permits. A learned controller policy is a separate extension.

The complete integrated system is the capstone deliverable; model training is one contribution within it. Scope review must confirm category, trainable model, review capacity, compute, fresh tests and minimum contribution. If specialization is infeasible, a revised scope requires explicit agreement; the Fall application alone does not complete the capstone.

The [programme rules](OFFICIAL/maai-final-project-rules-2026.docx) allow applied AI research, engineering and system-development under committee expectations. The direction relates to [Manzoor's public research interests](https://mbzuai.ac.ae/academics/faculty-directory/manzoor-ahmed-khan/) and supplied [supervision guidance](OFFICIAL/manzoor-final-project-supervision-message.md) without establishing supervision, approval or novelty.

### Project lead and domain expertise

**Mohammad Abu Jafar, CPA, CFE**, is the author and an MAAI student with more than a decade of finance, procurement, governance and enterprise-systems experience across government, higher education and corporate settings. Relevant evidence follows.

| Area of experience | Concrete work and scale | Relevance to sourcing and preference supervision |
|---|---|---|
| Institutional policies and governance | Worked across **500+ institutional policies, procedures and governance frameworks**, alongside financial controls, procurement governance and Delegation of Authority structures. | Translate mandatory requirements, authority limits and permitted exceptions into explicit criteria for judging an agent's proposed actions. |
| Federal process reform | Managed work under the UAE Ministry of Finance's **Government Accelerators** initiative involving the redesign of **200+ processes** across finance, procurement, HR and institutional operations. | Represent complete workflows, dependencies and cross-department decisions; judge whether the next action resolves the actual operational need. |
| Public-sector accounting transformation | Project leadership in a UAE federal initiative to transition to accrual accounting under **International Public Sector Accounting Standards (IPSAS)**, including financial-system reform, staff training and change management. | Apply evidence reconciliation, traceability and consistent interpretation when records, requirements or assumptions change. |
| Institutional operating foundations | Helped establish finance and administrative functions from inception in **two organizations**, including work on the finance, procurement and administrative operating backbone of an AI-focused university. | Ground the system's requirements and exception handling in practical experience of establishing and operating institutional processes. |
| Major ERP implementations and integration | Contributed to enterprise ERP implementations and integrations, including a **$70 million+ deployment** in a multinational environment spanning **30,000+ employees and 36 subsidiaries**. | Understand how records, controls and workflows interact across systems, and distinguish a proposed decision from a completed operational action. |

Systems experience includes Oracle JD Edwards, Banner Finance, Oracle E-Business Suite, government ERP systems and Oracle Fusion Cloud, coordinating finance, procurement, HR, IT, legal, operations and leadership. This supports defining decision quality, reviewing SFT/DPO examples, explaining supported preferences and diagnosing stale evidence, conflicts, incomplete quotations, poor follow-up or premature completion. He would also implement and evaluate adaptation as individual technical work. Prior DPO implementation expertise, employer-data access and training permission are not claimed; independent review, model comparisons and fresh tests remain required.

### Assessment independence and attribution

| Assessment | Main artifact and evidence | Independent path |
|---|---|---|
| Applied NLP — Fall | Labelled corpus, grounded extraction/retrieval pipeline, language comparisons and error analysis. | Fixed documents and replayed messages; no live mailbox or capstone training required. |
| AI in Production — Fall | Complete operating workflow, persistent state, monitoring, controller comparisons, recovery and cost evidence. | Known structured updates and a fixed language component allow runtime evaluation independently of NLP progress. |
| Individual capstone — later final semester | Complete integrated sourcing system, new reviewed adaptation data, training pipeline, specialized model/adapter where feasible, and fresh system and model evaluations. | Attribute inherited course work under applicable faculty conditions. A bounded replay environment and permitted new cases support fresh individual integration and evaluation; inherited infrastructure alone is not a new contribution. |

Both Fall projects run concurrently. Reuse follows faculty conditions and records inherited code/data, new work, collaborators and AI-tool assistance. Capstone rules establish individual ownership and committee authority but no universal cross-course procedure. The integrated capstone is intended discussion scope, not a confirmed selection, approved topic or submission.

## 8. Deployment and system operations

Deploy a small containerized API and worker with persistent database and document storage. Begin with one mailbox, one category and bounded concurrency. Keep development, controlled replay and any authorized pilot separate. GPU (training/serving hardware) access is unconfirmed, so use API-served models initially and report their latency and token cost.

Events carry stable event and case IDs. Save outbound messages in an outbox before sending, record provider IDs and reconcile uncertain results before retry. Detect duplicates and out-of-order events, and recheck request/evidence versions before publishing. A workflow checkpoint cannot by itself guarantee exactly-once external email.

Monitor model and extraction errors, evidence age, unresolved conditions, stale recommendations, delayed or duplicate messages, per-case tokens/cost, queue delay and availability. Separate processing from supplier waiting; alerts name the affected case and recovery path.

Version code, schemas, data, annotation guidance, prompts, model IDs, retrieval and controller settings. Within retention rules, keep source snapshots or hashes. Releases pass regression, resource and fault tests, then replay and a limited pilot before wider use. **Rollback** restores a prior working version. Retraining or prompt changes follow observed errors, not a calendar.

Protect requester details, quotations and comparisons with role and case access. Keep credentials outside prompts; treat web/email text as evidence, never permission to change tools or disclose data. Record permitted access and manual verification. The buyer mandate controls recipients, content and follow-ups; competing offers are not disclosed.

### Controlled training and model releases

Cases enter a learning review queue only with permitted use, sufficient evidence, supported labels and a recorded split. Operational access does not authorize training on confidential quotations; distributed artifacts exclude identifiers and sensitive details unless explicitly permitted.

Each training release records the exact data, starting model and licence, prompt and response format, any adapter and reference model, software environment, selection rule, reviewer guidance and label changes. Record the tokenizer version, which determines how text becomes model input, and random seed values that allow the same random process to be repeated where supported. Test disclosure of protected information, memorization of training examples, valid outputs and tool calls, uncertainty handling and new errors on reserved test cases.

Candidates run in replay or shadow mode that proposes actions without sending messages or changing external systems before a bounded pilot. External actions retain workflow controls. Promotion follows independent checks and retains a baseline and rollback. Permitted feedback may accumulate continuously; retraining remains an evidence-based release, never automatic after each conversation.

### Operating at greater scale

Scaling requires acceptable quality and full cost as concurrent cases, stored evidence, documents and model calls increase. Measure queue delay, throughput, response times for the slowest cases, rate limits, retrieval quality and cost per usable package while testing case isolation, freshness and recovery. Compare specialized and API models using serving utilization, idle capacity, retraining, annotation and maintenance. Adaptation may not reduce inference cost, and more capacity does not establish expertise in another category or language.

### Release stages, accountability and recovery

| Operating area | Control, authority and recovery |
|---|---|
| Release stages | Local test and replay; shadow evaluation without external actions; small authorized pilot; wider use only after declared quality, cost, security and recovery checks. Environments have separate credentials, data and recipients. A technical test does not authorize supplier contact. |
| Human authority | Buyer: scope and commercial decisions. Data owner: access, retention, deletion and training permission. Operator: incident pause and repair. Release owner: promotion record. Assign all roles before a pilot. |
| Message recovery | Save outbound messages before sending; reconcile provider ID and message key before retry. After interruption, resume durable state, recheck requirements/evidence and stop external action when authority or outcome is unclear. Demonstrate backup restoration and rollback. |
| Change control | Link versions to event schedules, budgets, outputs, failures and costs. Promote only after regression, action-format, resource, security and failure tests plus replay/shadow and an authorized pilot. Retain a working release and diagnose retrieval, extraction and process rules before retraining. |

Security checks cover case access, protected quotations, isolated and rotated credentials, access/denial logs, malicious web/email instructions, destination/action limits, cross-case or cross-supplier leakage, duplicate sends and unsupported recommendations. Track source coverage under the same buyer criteria; missing web evidence or one unanswered email is not a negative judgment. Incidents pause affected actions, preserve restricted diagnostics, repair or roll back, and retest before resumption. Later training has separate permissions, review, evaluation and release; a completed case never trains or releases a model automatically.

### Reproducibility and information protection

MLOps/LLMOps means controlling the data, model and application changes needed to keep an AI service dependable after deployment. Keep versions of the code, record formats and database changes, source inventories, datasets and their training, development, validation and test groups, labelling guidance, prompts, model identifiers, compatible tokenizer and adapter settings, retrieval settings, controller rules and operating configuration. Each experiment links those versions to its budget, random seeds, event schedule, hardware or hosted-service settings, outputs, failures and costs.

Provide the exact software versions, runnable commands, permitted test inputs and recorded event schedules so another authorized person can reproduce the experiment. Hosted-model changes and nondeterminism may prevent byte-identical outputs; record exact available identifiers and repeat results. Protected data and secrets are excluded from public reproducibility packages.

| Risk | Prevent or limit | Detect and respond |
|---|---|---|
| Unauthorized data/action | Limit user and service access to authorized cases and the minimum necessary permissions. Keep secrets separate and enforce approved actions and recipients. | Record access and denied actions, replace credentials when needed and review incidents. |
| Malicious or misleading content | Treat external text as evidence rather than instructions; remove or neutralize unsafe document content before processing; isolate web-crawling and browser activity; validate tool inputs. | Flag attempts to redirect the agent through documents or messages, inspect source history and review conflicting claims. |
| Duplicate or uncertain communication | Save the message intent and case update together so both are saved or neither is. Use a unique action key, validate recipient/content before sending, and limit retries. | Reconcile delivery evidence; hold uncertain outcomes for review before release or cancellation. |
| Stale or cross-case knowledge | Scope tags, freshness policy, case isolation, merge evidence and mandatory-condition revalidation. | Staleness/contradiction alerts, retrieval trace and reversible merge history. |
| Unsupported recommendation | Mandatory gates, evidence citations, separately labelled model uncertainty and explicit incomplete outcome; claim calibration only when validated. | Reviewer sampling, unsupported-claim metric and buyer override record. |
| Uncontrolled model change | Versioned datasets/prompts/models, offline gates, staged release and rollback. | Release comparison, regression alerts and trace replay. |

Agree recovery objectives and demonstrate backup restoration and rollback before a live release.

## 9. Resources, milestones and feasibility

### Initial resources and cost

Baseline resources are a local machine or small hosted service, relational storage, search/source access, a test mailbox, document parsing including OCR (reading text from images), and model API access. GPU allocation and funding remain unconfirmed.

Illustrative initial evaluation: 240 runs × 20 calls × 4,000 input tokens = **19.2 million input tokens**; 240 × 20 × 500 = **2.4 million output tokens**; five searches per run = 1,200 queries. Pilot measurements replace these sizing assumptions. They exclude development, review, live pilot and later specialization.

Cost formula: `19.2 × input price per million + 2.4 × output price per million`, plus search, document/OCR, mailbox and hosting. Current rates and spend are unapproved. A **proposed USD 400 non-labour cap** allocates 200 to model/API, 100 to search/documents, 60 to hosting/storage and 40 to contingency. This spending ceiling does not establish that the planned work will fit within it; reduce evaluation transparently if necessary.

The provisional build is 110–155 technical hours plus learning, review and data acquisition, mainly for access, annotation, integration and debugging. Team capacity is unknown; a funded API alone does not establish feasibility.

### Phased plan: effort estimates, not deadlines

The 110–155 hours, USD 400 cap and 240 runs cover only the initial system. Capstone data, annotation, training, serving, extra comparisons and longitudinal studies need a separate budget; no GPU, capstone budget or duration is confirmed.

| Phase | Completion evidence | Effort or resource decision |
|---|---|---|
| Scope and evidence access | One category, access check, authentic sample request/quotes, annotation and evaluation protocol. | 15–20 hours. |
| NLP baseline | Labelled development data, extraction/matching baseline and inspectable comparison. | 25–35 hours. |
| Operating workflow | Intake, search, mailbox, persistence, comparison and history working in sandbox. | 25–35 hours. |
| Adaptive Context Controller | Context checks, intervention selection, change handling and traceable recovery. | 20–30 hours. |
| Initial evaluation and delivery | Held-out comparisons, fault tests, limitations and pilot observations if access permits. | 25–35 hours. |
| Define capstone study | Bounded decision target, scope, inherited-work disclosure, fresh tests and candidate model checkpoints. | Confirm committee process, cases and trainable-model terms. |
| Test training feasibility | Reviewed demonstrations/pairs, agreement, prompt baseline and measured pilot memory/time. | Set coverage, label budget, model size, sequence length and compute. |
| Build adaptation pipeline | Reproducible SFT/DPO candidates and compatible model/adapter packages. | Separately budget generation, review, GPU/service trials and storage. |
| Evaluate independently | Frozen tests, same-example supervised control, failure analysis and feasible transfer/learning curves. | Predeclare samples, repeats and uncertainty analysis. |
| Integrate and hand over | Serving interface, release/rollback, reproducibility package and individual report/defense materials. | Measure operating cost; retain the baseline if adaptation does not justify release. |

Course timing depends on the remaining concurrent calendar, team capacity and confirmed dates; the estimates do not assume fourteen weeks remain. Preliminary results are not required for the NLP proposal. Final budgeting separately prices data/review, candidate generation, failed trials, repeated evaluation, hosting/storage and contingency using measured pilot throughput and current rates. A memory-feasibility run does not establish scientific adequacy. The minimum model-specialization study within the complete integrated capstone is one bounded decision target, one feasible K2 starting checkpoint, the four declared training comparisons and a fresh test set. Extra categories, repeated retraining over time and controller-policy learning are optional expansions.

### Feasibility conditions

Resolve five dependencies early: authentic data/user, permitted sources, mailbox/test contacts, technical/annotation capacity and approved model/search resources. Without live RFQs, use real-document replay and call the result a prototype, not field validation. If a fixed workflow performs well, prioritize delivery quality over an unsupported controller.

Final-phase gates are permitted training cases, reliable preference review, a capable trainable model, sufficient compute/serving and fresh tests that distinguish learning from memorization. A failed gate narrows or delays specialization through an explicit scope decision; it never justifies fabricated access, inflated claims or assumed completion.

### Delivery sequence and handover

Start with one shareable request and quotations/correspondence to confirm category, permission, sources and evaluation. Build a traceable intake-to-comparison slice; add discovery and persistent communication; integrate the ACC; then compare quality, failure and cost. Test missing charges, unit/quantity tiers, malformed outputs, delayed/duplicate events, outages and restart recovery.

Handover includes code/environments, schemas and migrations, permitted data/source inventories, replay cases/schedules, annotation guidance, prompts and ACC settings, experiment/error/cost records, buyer instructions, deployment and recovery runbooks. A model release adds training settings, base-model/adapter compatibility, model card, serving checks and rollback. A decision register links each change to owner, evidence and tests. Demonstrate the purchasing need and supported options for nontechnical readers, then replay the same case, a changed fact and recovery for technical review.

## 10. Deliverables and intended benefits

### Staged deliverables

| Stage | Deliverable |
|---|---|
| Initial system | Working application moving a bounded request through market discovery, evidence review, RFQs, communication and comparison. |
| Initial system | Supplier/evidence/quotation store with source, scope, version and validity, forming the data foundation for knowledge reuse. |
| Initial system | NLP dataset and evaluated language pipeline with annotation guidance, splits and error analysis. |
| Initial system | Evaluated ACC with reproducible baselines, monitoring, recovery tests and cost report. |
| Initial system | Documented demonstration and, if access is secured, a separately reported real-user pilot measuring buyer effort and usable quotation outcomes. |
| New capstone work | Reviewed sourcing-decision dataset with demonstrations, preference pairs, provenance, label guide, permissions and protected test splits. |
| New capstone work | Reproducible baseline, SFT and DPO pipeline with compute records and individual-contribution statement. |
| New capstone work | Compatible model checkpoint or adapter if feasible, with base-model requirements, intended uses, limitations and model card. |
| New capstone work | Independent evaluation of factual and decision correctness, context interference, errors on ordinary cases, transfer where feasible and full cost, retaining negative results. |
| New capstone work | Serving integration, regression checks, rollback and report/demonstration distinguishing new work from Fall assessments. |

The capstone includes the complete system, explicitly attributed inherited components and the new individual work above.

### Intended benefits and required evidence

| Intended benefit | Evidence required |
|---|---|
| Less manual research and coordination | Buyer active-time measurements on comparable requests, alongside completion quality. |
| Better market coverage and usable offers | Relevant qualified discovery and complete comparable quotations; quotation count alone is insufficient. |
| More useful accumulated market knowledge | Chronological tests showing correct reuse, freshness and less repeated effort without future-information leakage. |
| Improved learned sourcing behavior | Held-out gains attributable to adaptation, with current evidence held constant and regressions/cost reported. |
| Economical growth | Measured capacity and full lifecycle cost at declared workloads, plus fresh quality checks for new categories. |

Together these outputs may support a dedicated sourcing capability combining reusable evidence with task-adapted behavior. Compounding value remains a research and operating question; reliable evidence and reproducible negative findings remain useful even when the trained model is not preferred. Potential value includes better-informed sourcing, less coordination, broader qualified coverage and reusable market intelligence. Lower prices, adoption, novelty and cross-category generalization remain hypotheses. A reliable workflow and credible evidence about where adaptive control helps or fails are meaningful outcomes.

## 11. Requirements, sources and learning

| Official Production proposal heading | Coverage in this proposal |
|---|---|
| 1. Title and team information | Title block; team unconfirmed. |
| 2. Problem definition | Section 2. |
| 3. Objectives and expected outcomes | Sections 2 and 10. |
| 4. Target users and use case | Sections 1 and 3. |
| 5. Why an AI-in-production solution | Sections 4–5: language interpretation/action selection, deterministic arithmetic and state handling. |
| 6. Deployment strategy and governance | Section 8. |
| 7. Production architecture | Section 5. |
| 8. MLOps/LLMOps and lifecycle | Section 8. |
| 9. Monitoring and evaluation | Sections 6 and 8. |
| 10. Security, privacy and responsible AI | Section 8. |
| 11. Cost and resource estimates | Section 9. |

The separate NLP submission draws from Sections 1–2, 4–7 and 10 but follows its own 1–2 main-page limit plus optional references page; later specialization must not become an unachievable Fall promise. Production follows the instructor's required structure or discusses adjustments as the brief directs. This master document does not change faculty requirements.

### Capstone proposal coverage

The [supplied programme rules](OFFICIAL/maai-final-project-rules-2026.docx) let the committee refine scope and evidence. This proposal supplies the following material for a later individual capstone proposal:

| Capstone proposal topic | Location |
|---|---|
| Title and project identity | Title block and Section 7. |
| Problem and motivation | Sections 1–2. |
| Objectives and outcomes | Sections 2, 6 and 10. |
| Stakeholders and context | Sections 1–4. |
| Background and related work | Section 5 and the linked primary sources. |
| AI method and architecture | Section 5. |
| Data | Sections 4 and 6. |
| Evaluation and validation | Section 6. |
| Deployment and scaling | Sections 8–9. |
| Implementation, milestones and deliverables | Sections 9–10. |
| Risks and feasibility | Sections 6, 8–9 and the status below. |
| Expected impact and demonstration | Sections 7 and 10. |

The final report and defense follow committee requirements, including individual-contribution and AI-tool-use disclosures. No capstone deadline or supervisor is established here.

### Official assessment sources and timing

| Assessment | Controlling material | Timing recorded in the supplied sources |
|---|---|---|
| Applied NLP | [Latest supplied proposal notice](OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md) and [syllabus](../../COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf). Single PDF, 1–2 main pages and at most one references page; preliminary results are not required. | 30 September 2026, 15:59 LMS time; the announcement does not restate the LMS timezone. |
| AI in Production | [Latest supplied LMS calendar](OFFICIAL/ai-production-assignment-calendar-2026-10-03.md), [proposal brief](OFFICIAL/ai-production-project-proposal-deliverable-lms.md) and [syllabus](../../COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf). Eleven-section brief; proposal page limit, file format and project team size are not specified in the supplied notice. | 30 September 2026, 00:00 as displayed; display timezone is unspecified. |
| Later individual capstone | [Programme rules](OFFICIAL/maai-final-project-rules-2026.docx) and [supervision guidance](OFFICIAL/manzoor-final-project-supervision-message.md). Committee approval controls the individual project scope and expectations. | No exact outreach or capstone submission date is supplied. |

Both Fall courses have 14-week concurrent teaching plans; this does not mean fourteen weeks remain. Faculty requirements govern assessment; broader learning and product goals remain project choices.

**Research status and limitations:** Scope includes public/official research, genuine quotations in an authorized pilot, autonomous routine communication and retained supplier/price records. Source authority differs from suitability; quotation volume from economic value; accumulated records from demonstrated compounding; replay from live evidence. Established products and agent infrastructure are foundations. The ACC must beat rules/versioning, a strong general agent and full refresh at justified cost. Fall artifacts and evaluations are independent; a later capstone adds reviewed data, model training and fresh system/model tests with inherited work attributed. Compute, review capacity, trainable-model access and sample size remain unresolved. Retrieval, stored evidence and trained behavior are separate hypotheses, and DPO guarantees none of factuality, expertise or transfer. Implementation and empirical validation are planned; no faculty approval, confirmed supervision, submission or demonstrated advantage is implied. Prior-work review is preliminary and novelty unestablished.

**Initial feasibility milestone:** Review one authentic, shareable purchasing request together with its available quotations or correspondence to select the first category and establish whether the data and scope are feasible.

### Primary technical sources

The linked papers and documentation establish existing methods and infrastructure. They do not provide results for this sourcing project. Public documentation and model/service availability should be rechecked at implementation time.

| Source | Role in this proposal |
|---|---|
| [Institute of Foundation Models, K2 Horizon](https://ifm.ai/blog/k2/) | Candidate model family behind the replaceable Model Service. Select and verify a specific checkpoint; published benchmarks are not sourcing results. |
| [Yao et al., ReAct](https://arxiv.org/abs/2210.03629) | Prior work for interleaving language-model decisions and tool actions; motivates a strong ordinary-agent baseline. |
| [Yao et al., tau-bench](https://arxiv.org/abs/2406.12045) | Precedent for evaluating tool-agent interactions and final state; not a procurement dataset. |
| [Rafailov et al., Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | Established preference-training method considered for the final phase. |
| [Hu et al., LoRA](https://arxiv.org/abs/2106.09685) | Established parameter-efficient adaptation method; feasibility requires measurement for the selected model. |
| [Hugging Face SFT Trainer](https://huggingface.co/docs/trl/en/sft_trainer) and [DPO Trainer](https://huggingface.co/docs/trl/en/dpo_trainer) | Candidate implementation documentation, subject to version and model compatibility. |
| [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Existing workflow checkpoint/state infrastructure; not the proposed invention. |

Public sourcing-product and official-source references are linked where their specific claims appear in Sections 4–5. Official academic sources are listed above; a public faculty profile supplies research context rather than an assessment requirement or approval.

### How this project develops my AI knowledge

The three development parts connect business work to specific AI knowledge and inspectable evidence. Data preparation, annotation and evaluation begin in the initial build; reviewed experience supports later specialization.

| Phase / component | AI knowledge applied | Evidence produced |
|---|---|---|
| **1.1 Understand requests and replies** | Text processing and extraction; classification and generation; LLM prompting and structured outputs; conditional supervised classification. | Requirements and offer records with numbers, units, conditions, source passages and unresolved questions. |
| **1.2 Discover suppliers and verify claims** | Keyword, embedding and hybrid search; ranking; retrieval-augmented generation (RAG); entity matching; conditional supervised reranking. | Evidence-backed shortlist with explicit unknowns and measured retrieval/extraction errors. |
| **1.3 Run sourcing and communication** | Agentic AI, reasoning and tool use; workflow reliability and persistence; rule-based reasoning and numerical validation. | Traceable conversations and recommendation or explained incomplete result, with retry and duplicate-send tests. |
| **1.4 Keep decisions current** | Context and executive control: NLP/retrieval construct state, assessment produces signals, ACC selects a bounded response, runtime validates and executes. | Intervention records tying changed evidence to rechecked decisions. |
| **1.5 Deploy and protect** | System architecture and containers; model/mailbox/storage APIs; security, privacy and governance; human–AI interaction. | Working service with case access, tool limits, buyer clarification and inspectable evidence. |
| **1.6 Monitor and maintain** | Monitoring and observability; MLOps/LLMOps version, release, reproduction and rollback controls. | Actionable alerts, experiment records and tested releases with recovery. |
| **1.7 Test quality, capacity and cost** | Evaluation and robustness; hallucination/unsupported-claim checks; scaling and inference economics; controlled experiments. | Matched baseline results for accuracy, completion, recovery, response time, token use and full cost. |
| **2.1 Maintain supplier and pricing knowledge** | Data engineering, source-linked knowledge stores, memory retrieval and freshness checks. | Reusable supplier and price history with dates, versions, access limits and original sources. |
| **2.2 Prepare reviewed examples** | Dataset design and annotation; human feedback and preference data; reviewer agreement and basic bias checks. | Permitted demonstrations and preference pairs with reasons, corrections, alternatives and reviewer judgments. |
| **2.3 Keep evaluation independent** | Grouped train/development/test splits, time cutoffs and leakage prevention. | Reserved cases with documented separation and overlap checks. |
| **2.4 Test accumulated knowledge — conditional** | Chronological knowledge-growth evaluation with fixed model/controller and collection/freshness cost. | Evidence of whether prior verified records improve later requests. |
| **3.1 Train candidate models** | Transfer learning and SFT; DPO; conditional LoRA; reproducible training experiments and compute measurement. | Versioned base, supervised and preference-trained candidates/adapters with settings, checkpoints, memory, time and cost. |
| **3.2 Evaluate learned decisions** | Controlled base/SFT/DPO comparison; same-example control; uncertainty; performance in new settings and gains from additional training data, where feasible. | Held-out gains or regressions, plus separately feasible transfer and data-growth results. |
| **3.3 Release a tested model** | Model serving, privacy/regression gates, limited pilot and rollback. | Versioned service or a documented decision to retain the baseline. |

Reusing stored facts and training model weights are separate processes. Conditional items depend on the data, compute or separately funded evaluation described above.

Sources: [NLP syllabus, pp. 4–9](../../COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf#page=4), [Production syllabus, pp. 4–9](../../COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf#page=4) and the [AI Brain concept map](../../STUDYBOOK/APP/ai-brain/mind-map-data.js).

### How the cited material is used

This Master Proposal states the project's business purpose and complete scope. The Production proposal brief controls its eleven assessment headings; the Applied NLP notice controls its separate five-heading, short proposal. Neither course format becomes a universal capstone rubric. Public papers and documentation on tool-using agents, persistent workflow state, supervised training, preference training and efficient adapters describe existing methods; they do not prove this project's novelty or results. Public faculty interests and supplied supervision guidance provide context only. The selected category's authentic records, permissions and a fair baseline comparison remain necessary before making a practical or research claim.

### Approved lean research method · 12 October 2026

**One model: Research → draft → check → release.** The same case, five specialist roles, shared Model Service, ACC and commercial controls remain. This is a bounded Market Research implementation update, not a change to academic questions, assessment methods or live operating scope.

| Stage | Implementation | Quality boundary |
|---|---|---|
| Research | Focus each existing planner call on the active question, all mandatory conditions, coverage, material unknowns/conflicts, remaining allowance and relevant saved findings. Reuse permitted FTS5/BM25 passages; pin active evidence and recorded resolutions. | Keep original evidence. No model summarizer; essential context that cannot fit the existing 25 kB input bound produces a partial result. |
| Draft | Validate explicit finding and coverage updates. Hydrate stable evidence references to exact passages in code; empty updates retain saved work. Reuse candidate identity. The existing finish decision supplies the accumulated structured draft. | No additional synthesis call. Replacements retain history. Removing a saved finding or unknown requires an explicit reason and current evidence; mandatory coverage cannot silently disappear. |
| Check | Review all final findings, supplier identities, summaries, nested claims, coverage conclusions, material open points and sourced resolutions in a fresh same-model context. Pack at most six items per batch, shrinking batches to fit. Share source context within each batch. | Every item receives supported, unsupported, contradicted or unclear text support. Unsupported, contradicted, unclear, missing or stale results block readiness. Review is not independent truth or qualification. |
| Release | Require current complete review plus existing source, coverage, version, access, freshness, authority and allowance gates before ready status, saving or handoff. | Reserve room for closing work before more discovery. At most one substantive repair using existing ACC, then review the entire final set again. Insufficient allowance remains partial/limited. Interrupted requests retain usage and require explicit continuation. Reading saved work starts no paid work. |

The review fingerprint binds final wording, conditions, evidence text and metadata, the full saved evidence snapshot, requirement version, recorded answers, runtime model and prompt version. New evidence or changed wording requires a fresh complete review. There is no cross-run review cache or risky-only sampling. K2 remains behind the replaceable Model Service; model routing and new orchestration infrastructure are excluded.

**Evidence for improvement:** compare baseline and lean on the same permitted frozen evidence, task, model, tools and total operating allowance using the existing 8–12-case development slice and independent reviewed labels. Track claim support, mandatory-condition coverage, identity, false readiness, clarity, reported tokens/cost and elapsed time. Fixture runs prove the harness and control paths only. Token savings and quality parity remain unmeasured until that comparison is run. The formal held-out 20-case × 4-variant × 3-repeat study remains unchanged at 240 runs. No paid comparison, supplier messages, model training or regenerated PDF/PPT exports are authorized by this method update.

## Approved Market Research refactor · 18 October 2026

The buyer approved the full five-wave plan in `docs/reviews/2026-10-18-market-research-refactor-plan/PLAN.json`. The approval and preserved baseline are in `docs/governance/implementation/market-research-refactor-2026-10-18/APPROVED_SCOPE.json`.

The approved 18 October 2026 refactor adds atomic candidate handoff and answer linking, provider-independent discovery/reading, finite collection jobs, canonical public snapshots and a rebuildable supplier index, question-specific source/date policy, permission-mapped operator controls and current-review release binding. The selected index pilot is event photography serving Dubai; the prior Abu Dhabi operating record and existing cases remain unchanged. Local fixture evidence does not establish independent quality or live market coverage. Live source access, maintenance prices/budgets, independent labels and release remain separate gates.

Market Research uses Saqr’s focused public supplier index. Reviewed trusted hubs, bounded observed-link exploration and automatically selected Common Crawl captures supply dated leads. Software finds the catalogue blocks and saved-page ranges from the approved recipe; operators do not choose archive files. SQLite FTS5/BM25 searches retained passages; the controlled reader inspects admitted current sources. Source-purpose, subject, dates, conditions and complete final review gate readiness. The executable Tavily/Brave clients are retired; credentials and legacy settings cannot activate them. Semantic/hybrid retrieval and bounded reranking remain measured, separately promoted options; no extra production model or vector service is selected.

Collection and sourcing investigations have separate finite resource ledgers. Public records retain original capture dates, current-check dates, exact text, source roles and versions. Private case material is never automatically published into the shared index. Source authority is specific to a claim; supplier statements, discovery leads, independent support and unresolved questions remain distinct. Registration, issuer and membership questions require suitable sources for the correct entity and scope. The same case, five roles, Model Service, selective ACC, deterministic commercial checks and buyer authority remain.

Lecture 7 informs collection/normalization/deduplication, BM25, evidence-preserving passages, hybrid retrieval, reranking and RAG. The isolated CPU comparison uses author-labelled synthetic fixtures and pinned local models; its results establish a harness and technical measurements, not independent supplier quality. No embedding or reranking model is promoted by this refactor. K2 specialization, model routing, the formal ACC study and academic questions are unchanged.

Release requires focused and complete repository checks, independent pilot labels, suitable permitted sources, finite monetary/resource allowances and reviewed live operating approval. Prior exports remain dated historical files. PDF/PPT regeneration waits for editable design approval. Earlier locked references and their source hashes are preserved.

### Approved repair audit and current technical flow · 18 October 2026

The 18 October follow-up repairs the ten confirmed review findings: fixture network fallback, fixture/live robots-cache mixing, collapsed archive ranges, candidate-level readiness, stale recorded answers, passage-starved distinct results, metadata storage admission, durable source-withdrawal status, authority aliases and collection-role consistency. Related semantic repairs cover canonical company host identity, expired research leases, archive truncation reporting and invalid-JSON feedback. Retired discovery clients are removed; old credentials cannot activate discovery. Historical references and recorded usage remain preserved.

The desktop UI calls the authenticated FastAPI application. SQLite stores private cases and a separate shared public index. An Operator queues a finite job for a permitted versioned source profile and active configuration. The explicit collection worker processes approved recipe-driven jobs: reviewed hub links and automatically discovered Common Crawl catalogue blocks and captures. It saves the selected file/range/date/digest internally. Queue mode claims saved jobs without a separate per-job launch. URL identity includes the archive range. It reserves cumulative request/byte/cost allowances before transport, obeys separate live robots caches and host spacing, checks storage before metadata/document writes, and checkpoints results under a short lease. Public snapshots retain original text, capture/check dates, source role and content hashes; exact facts and conservative site-bound identities feed rebuildable FTS5 passages. No model or mailbox is opened by collection mode.

The separate case worker invokes Market Research through the shared Model Service. Its allowed actions are local index search, separately released public read/map, clarify and finish. BM25 ranks matching passages before selecting distinct documents. Code checks every candidate identity and claim, finding, recorded answer and sourced resolution for date and source-purpose eligibility; human requirement labels and licence/authorization aliases use the same policy. A fresh same-model context reviews every material final statement against exact retained evidence and conditions. Saving a selected candidate rechecks the current review and source policy inside one transaction that writes the case supplier, unresolved evidence, owned questions and handoff audit; the worker wake follows commit. Qualification checks formal eligibility; Outreach handles authorized questions and offers; Commercial Intelligence applies deterministic comparisons and prepares the buyer decision. Research never establishes an award or purchase authority.

### Remaining live-operation acceptance

Before live operation, the source owner must review real source permissions, source-change markers, trusted hub seeds, the automatic recipe, reusable public-origin rules and deny exceptions; the operator must price actual request/byte/storage maintenance and set finite job/window/time/storage/monetary limits. Independent reviewers must assemble the reference supplier pool and review the 8–12-case development slice, then measure precision, recall, useful non-hub novelty, evidence/authority/freshness failures and full operating cost against the recorded provisional targets. The model owner must validate one runtime model through the shared Model Service, including structured output, text review, failures and usage accounting. The deployment owner must rehearse backup restore, additive migrations, interruption, roles, monitoring and recovery on the deployment target. An Operator validates the permitted pilot configuration; a Release Owner activates it after reviewing the acceptance evidence. The Operator then supervises a small collection and sourcing run. Supplier correspondence requires its own mailbox permission and controlled release; awards, payments and signatures remain buyer decisions. Wider categories, learned ACC, model specialization and extra retrieval models require separate evidence and approval.

Approval and repair evidence: `docs/governance/implementation/market-research-fixes-2026-10-18/APPROVED_SCOPE.json`. Expanded technical architecture and live-operation acceptance checklist: `docs/reviews/2026-10-18-market-research-refactor-implementation/index.html`. The original ten-finding report is a preserved pre-fix review, not a current acceptance result.

### Automatic wider-web discovery · approved implementation, 18 October 2026

**Status:** Engineering implemented against injected offline inputs; live acquisition feasibility, independent supplier quality and full operating cost remain unmeasured. Live controls stay disabled. This successor records the approved implementation; prior locked references and exports remain intact.

1. **Review and start:** An Operator chooses the existing event-photography / Dubai / English recipe, a permitted versioned source and finite known-price limits. No archive filename, offset, range or manifest is entered. Starting a buyer investigation never silently starts collection. A Release Owner must separately activate a validated configuration before any real traffic.
2. **Find leads through two routes:** The same finite worker follows admitted observed links from reviewed hubs and venues, and fetches the Common Crawl release catalogue. It freezes a bounded recent candidate list, probes supported catalogues and seeks small byte windows in the sorted CDXJ jump index. An unavailable announced catalogue falls back only within that frozen list. Bounded stratified suffix sampling includes 20% keyword-free candidate capacity for neutral brands; a domain ending, language or configured scope is only a hint.
3. **Inspect and check:** Bounded compressed catalogue blocks produce internal immutable capture records. Selected WARC ranges are decoded in supervised child processes with byte, record, time and monitored memory cutoffs. Target, date and available payload-digest headers must match; archive SHA-1 metadata and our compressed SHA-256 are distinct. Archive text keeps its capture date and remains a lead. Admitted current originals receive robots checks, public-address validation and their own check dates. Exact retained passages may support later service-area interpretation; scope hints do not prove coverage.
4. **Save and account:** Additive migration 023 retains the existing database, queue and index. Every actual metadata, robots, archive and current-page attempt receives a durable reservation and receipt under the same job and maintenance window. Uncertain requests keep reservations. Known received usage settles even after cancellation. Publication, descendants and checkpoint commit atomically only under current source/configuration/lease controls. A capped immutable range cache never re-dates current pages; historical and current snapshots stay separate. Read-only selection details, failures and cutoffs are inspectable. Queue mode creates no recurring jobs and opens no case model or mailbox.
5. **Use and hand over:** Local FTS5/BM25 searches permitted public passages; source-policy v5 fences older pending research. Collection provenance and admission bindings enter the existing review fingerprint. Market Research supplies potential suppliers, exact dated passages, limitations and unresolved questions under the same complete final-review and atomic handoff checks. It grants no qualification, contact, price or purchase authority.

**Efficient class techniques:** focused collection, deterministic stratified exploration, conservative deduplication, lexical retrieval, source-linked context and restart checkpoints are used. No extra embedding model, vector service, model router or training is promoted without measured benefit.

**Release work still required:** Run the separately permitted catalogue/content acquisition proof on real endpoints; measure useful non-hub current suppliers and complete request/byte/storage/infrastructure cost. Compare hubs-only, archive-only and combined routes against an independently labelled real supplier pool under equal limits. Review robots/source access, unresolved service areas, freshness, identity errors and coverage. Validate one runtime model, target backup restore/migrations, roles, monitoring and operating ownership. Then separately approve a small supervised pilot. Offline comparisons prove engineering paths only; they cannot establish precision, recall or market completeness. Supplier correspondence and commitments retain separate controlled-action gates and buyer authority.

**Approval and evidence:** `docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/APPROVED_SCOPE.json`; current verification and remaining gates are recorded alongside it. Formal research questions, ACC interventions, the 240-run study, five roles, brand and prior operating scope are preserved.

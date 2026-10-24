// Approved design explanation shared by Settings and the research workspace.
import {escapeHtml as e} from '../comparisons/table.js?v=20261009-buyer-context-2';
export const researchArchitectureRows = [
  [
    "1. Describe the goal",
    "Say what you want to learn: understand a market, find suppliers or investigate a company. Starting directly creates the same saved case used by the full workflow.",
    "K2 interprets the request through the shared Model Service. Code saves the original wording and proposed fields; assumptions remain visible and do not become confirmed requirements.",
    "A saved conversation beside the goal, specific purchase, category and important gaps. The reply box stays visible."
  ],
  [
    "2. Review the starting point",
    "Check the investigation, relevant area, depth and allowance. Use only guidance relevant to this purchase and records you may reuse.",
    "Code selects permitted case context and checks limits. K2 proposes useful questions; code validates allowed actions. Category guidance does not create requirements or widen permissions.",
    "A reviewed goal, area, purpose and visible allowance. A short conversation clarifies only material gaps. Local supplier discovery requires an area; a general overview may omit it."
  ],
  [
    "3. Investigate and adapt",
    "Revisit saved evidence, find new websites, read promising sources and investigate material gaps. Change direction when the evidence warrants it.",
    "K2 proposes the next action. Code checks access and case version, reserves usage, executes a permitted request and saves a checkpoint. Focused context retains mandatory conditions and material unknowns. Validated updates retain unchanged work; relevant passages use SQLite FTS5/BM25. Selected public pages use the controlled HTTPX/Trafilatura reader.",
    "Recorded research steps beside the conversation; inspected sources open in the same view. Pause or stop. No pretend activity or automatic unlimited retries."
  ],
  [
    "4. Review findings",
    "Answer the question with evidence. A broader search explains market options and candidate fit; a focused question gets a concise supported answer.",
    "Code reuses the accumulated finish draft. A separate fresh context through the same Model Service checks every material final statement against exact evidence before readiness or handoff. Text support does not establish independent truth or supplier qualification.",
    "Findings ready for review, waiting for a necessary answer, or a partial result with an explained limit. Unknowns and supplier statements remain clear."
  ],
  [
    "5. Continue or hand over",
    "Ask a follow-up, return later or send selected findings to the appropriate existing specialist. The full sourcing flow is optional.",
    "Code requires a current complete final review before saving or handoff and keeps the same case, evidence, versions and cumulative usage. Changed requirements trigger reassessment. Supplier questions and sourced answers use the existing explicit Outreach handoff.",
    "Saved work and a clear next action. No automatic email, supplier commitment or purchase."
  ]
];
function journeyTable(){return `<div class="mr-table-wrap"><table><thead><tr><th>Step</th><th>How it works logically</th><th>How it works technically</th><th>What you see</th></tr></thead><tbody>${researchArchitectureRows.map(row=>`<tr>${row.map(value=>`<td>${e(value)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;}
export function renderResearchJourney(){return `<details id="research-guide" class="agent-research-guide"><summary>How Market Research works · approved design</summary><div class="market-research-explanation"><p>Master Proposal v1.7 locks this design. The local component is built and tested with hypothetical responses. Live provider quality and wider category coverage still need evaluation; Connections shows what can run.</p>${journeyTable()}<p>Start with what you know. Saqr clarifies material gaps, then you review the goal. Local supplier discovery needs an area; a general overview may omit it. The Command map is a suggestion, not confirmed research scope.</p></div></details>`;}
const explanation = String.raw`<section id="market-research-architecture" class="architecture-agent-detail" aria-labelledby="market-research-architecture-title" hidden><header class="architecture-agent-heading"><h2 id="market-research-architecture-title">Market Research Agent · how it works</h2><p><strong>Research → draft → check → release.</strong> Focused context and explicit updates retain saved work. The finish call supplies the draft; a fresh same-model review checks every final statement. One substantive repair is allowed. Missing, uncertain or stale review keeps findings provisional.</p><p>Master Proposal v1.7 locks the approved design; the previous baseline and implemented local component are shown separately. Live quality still needs evaluation. Connections shows live availability. Reading this guide does not activate a connection or change the agent.</p></header><div class="market-research-explanation">
<section id="market-research-business">
<div class="mr-number">01 / BUSINESS CONCEPT</div><h2>What job does the agent do?</h2>
<p><strong>Approved purpose:</strong> investigate how the market could meet the buyer’s current request, discover suppliers beyond familiar names when useful, explain supply options and return evidence, important unknowns and a next action. Confirmed purchasing requirements remain with the Sourcing Brief Agent.</p>
<p>The agent should do more than produce a supplier list. It should explain who will do each part of the work, check claims that may be misleading, show unanswered questions, and save useful evidence for later requests.</p>
<h3>From your request to useful findings</h3><p>Five user-facing stages, not five compulsory tool calls. A focused question may skip discovery; a broader supplier search needs a market view, candidate evidence and useful next checks.</p>${journeyTable()}
<h3>One agent across the purchasing menu</h3><p><strong>Marketing &amp; Media is the first pilot.</strong> The full menu is approved scope, not a claim that every category is live or tested. Relevant guidance adapts questions and source choices to the specific purchase; it does not create requirements, widen access or add a model call for every category.</p><p>End-User IT · Research &amp; Labs · IT Infrastructure &amp; Cloud · Library &amp; Academic Content · Events &amp; Hospitality · Marketing &amp; Media · Travel &amp; Logistics · Furniture &amp; Physical Assets · Recruitment &amp; Development · Legal &amp; Compliance · Consulting Services · Facilities &amp; Maintenance · Health, Safety &amp; Security · Capital Projects.</p>
<figure class="mr-diagram" id="market-research-research-flow"><div class="mr-diagram-head"><h3>Research flow · what happens, and when it loops back</h3><span class="mr-diagram-status">Saved research loop</span></div><div class="mr-diagram-sheet"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 565" role="img" aria-labelledby="market-research-research-flow-title market-research-research-flow-desc">
<title id="market-research-research-flow-title">Research flow: decisions and return paths</title><desc id="market-research-research-flow-desc">The buyer request sets the questions. Saqr chooses whether to find suppliers, read evidence or prepare a question. It saves findings after each action and returns to useful unanswered questions within the allowance. It shows the findings and limits when it finishes.</desc>
<defs><marker id="market-research-research-flow-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#51616b"/></marker></defs>
<style>.market-research-explanation svg text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:#162b3a}.market-research-explanation svg .mr-title{font-size:17px;font-weight:650}.market-research-explanation svg .mr-body{font-size:15px}.market-research-explanation svg .mr-label{font-size:13px;fill:#51616b}.market-research-explanation svg .mr-state{font-size:12px;font-weight:650}</style>
<rect x="30" y="30" width="230" height="80" rx="3" fill="#162b3a" stroke="#162b3a" stroke-width="1.4"/>
<text x="46" y="56" class="mr-title" text-anchor="start" style="fill:white">Buyer request / brief</text>
<text x="46" y="80" class="mr-body" text-anchor="start" style="fill:#e6efef">A direct request, or</text>
<text x="46" y="101" class="mr-body" text-anchor="start" style="fill:#e6efef">the saved sourcing case.</text>
<polyline points="260,70 300,70" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<rect x="300" y="30" width="300" height="80" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="316" y="56" class="mr-title" text-anchor="start">Set the research questions</text>
<text x="316" y="80" class="mr-body" text-anchor="start">Brief + earlier records you may use</text>
<text x="316" y="101" class="mr-body" text-anchor="start">Requirements + visible assumptions</text>
<polyline points="600,70 680,70" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polygon points="805.0,20 930,70.0 805.0,120 680,70.0" fill="#fff" stroke="#076758" stroke-width="1.6"/>
<text x="805.0" y="65.0" class="mr-title" text-anchor="middle">Next useful action?</text>
<text x="805.0" y="86.0" class="mr-label" text-anchor="middle">Within the allowance</text>
<polyline points="805,120 805,155 190,155 190,200" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polyline points="805,120 805,155 500,155 500,200" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polyline points="805,120 805,155 810,155 810,200" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<text x="205" y="188" class="mr-label" text-anchor="start">New options</text>
<text x="515" y="188" class="mr-label" text-anchor="start">Public evidence</text>
<text x="825" y="188" class="mr-label" text-anchor="start">Missing answer</text>
<rect x="55" y="200" width="270" height="90" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="71" y="226" class="mr-title" text-anchor="start">Discover suppliers</text>
<text x="71" y="250" class="mr-body" text-anchor="start">Search suitable sources;</text>
<text x="71" y="271" class="mr-body" text-anchor="start">remove repeats; verify company.</text>
<rect x="365" y="200" width="270" height="90" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="381" y="226" class="mr-title" text-anchor="start">Read the supporting evidence</text>
<text x="381" y="250" class="mr-body" text-anchor="start">Read services, projects or records;</text>
<text x="381" y="271" class="mr-body" text-anchor="start">save exact text and conditions.</text>
<rect x="675" y="200" width="270" height="90" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="691" y="226" class="mr-title" text-anchor="start">Prepare a question</text>
<text x="691" y="250" class="mr-body" text-anchor="start">Ask the buyer, or prepare a supplier</text>
<text x="691" y="271" class="mr-body" text-anchor="start">question for Outreach.</text>
<polyline points="190,290 190,315 500,315 500,340" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polyline points="500,290 500,340" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polyline points="810,290 810,315 500,315" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round"/>
<rect x="275" y="340" width="450" height="70" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="291" y="366" class="mr-title" text-anchor="start">Save progress and findings</text>
<text x="291" y="390" class="mr-body" text-anchor="start">Suppliers, evidence, dates and unanswered questions.</text>
<polyline points="500,410 500,430 805,430 805,445" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<polygon points="805.0,445 930,495.0 805.0,545 680,495.0" fill="#fff" stroke="#076758" stroke-width="1.6"/>
<text x="805.0" y="490.0" class="mr-title" text-anchor="middle">More useful work?</text>
<text x="805.0" y="511.0" class="mr-label" text-anchor="middle">Progress + allowance</text>
<polyline points="930,495 980,495 980,70 930,70" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<text x="963" y="410" class="mr-label" text-anchor="end">Yes · revisit</text>
<polyline points="680,495 470,495" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-research-flow-arrow)"/>
<text x="575" y="482" class="mr-label" text-anchor="middle">No · return result / limits</text>
<rect x="30" y="455" width="440" height="80" rx="3" fill="#162b3a" stroke="#162b3a" stroke-width="1.4"/>
<text x="46" y="481" class="mr-title" text-anchor="start" style="fill:white">Show findings, limits and next actions</text>
<text x="46" y="505" class="mr-body" text-anchor="start" style="fill:#e6efef">Buyer review → Qualification / Outreach</text>
<text x="46" y="526" class="mr-body" text-anchor="start" style="fill:#e6efef">as appropriate.</text>
</svg></div><figcaption>Choose the next action according to the unanswered question. The Outreach &amp; Negotiation Agent sends supplier questions only with the buyer’s authorization. Recorded replies become available when research explicitly continues. Missing details block only the answers that depend on them.</figcaption></figure>
<div class="mr-table-wrap"><table><thead><tr><th>Business question</th><th>What the agent does</th><th>What the buyer receives</th><th>Who decides / what remains unconfirmed</th></tr></thead><tbody>
<tr><td>What exactly are we investigating?</td><td>Use the saved brief or a direct research request. Separate confirmed requirements, preferences and assumptions used while exploring.</td><td>A short, editable research goal and the important details still missing.</td><td>Research can proceed with visible unknowns. Changed purchasing requirements go back to the buyer.</td></tr>
<tr><td>What supply options exist?</td><td>Look at suitable types of supplier and ways to divide the work. Search beyond companies the buyer already knows.</td><td>Useful options, what each means for the buyer, and the sources checked.</td><td>Alternative arrangements are suggestions. A mandatory requirement is never silently relaxed.</td></tr>
<tr><td>Who appears able to help?</td><td>Read the original sources, check which company they describe, and separate advertised services from facts confirmed for this request.</td><td>Potential suppliers, why they were included, supporting quotations and unanswered questions.</td><td>A promising supplier still needs suitability checks and confirmation of availability. Research does not make a commitment.</td></tr>
<tr><td>What should happen next?</td><td>Choose whether to check more sources, prepare a supplier question, ask the buyer, or pass the findings to another agent.</td><td>A next action and reason for each important unanswered question.</td><td>Outreach owns correspondence; Qualification owns suitability checks; Commercial Intelligence owns offer comparison.</td></tr>
<tr><td>What can we reuse?</td><td>Save only evidence the user may keep and reuse, with its source, date, conditions and access restrictions. Recheck facts that may have changed.</td><td>Less repeated discovery in later cases, without presenting old information as current truth.</td><td>Permission to reuse a source in research does not give permission to train a model on it.</td></tr>
</tbody></table></div>
<h3>The buyer’s experience</h3>
<p><strong>Current setup:</strong> describe the goal in a short conversation or set it directly. Review purpose, specific purchase, category, relevant area and finite allowance before searching. Dates and budget may remain open for discovery. The Command region is a suggestion; changed case areas require review.</p>
<p><strong>During research:</strong> see the short plan, actual searches, sources checked, companies investigated, useful findings, unanswered questions and remaining allowance. Show a record of actions and findings, without exposing private model reasoning or inventing progress percentages.</p>
<p><strong>At the end:</strong> review the options and potential suppliers, open their evidence, pass selected suppliers to the Qualification Agent, prepare questions, or continue within the remaining allowance. Using the agent alone or as part of the full process keeps the same saved case.</p>
<div class="mr-detail-block"><h3>Concrete example · university film and social edits</h3>
<div class="mr-example"><strong>Illustration only:</strong> “Find a company to produce a two-minute university film and six short social edits in Abu Dhabi.” This is not a live request or a supplier claim.
<ol><li><strong>Understand:</strong> show the intended film, six edits, Abu Dhabi and any assumptions. Date, filming arrangements, usage rights and budget remain open where absent.</li><li><strong>Plan:</strong> investigate production companies with relevant institutional work. Treat media buying as a different service; do not silently add it.</li><li><strong>Investigate:</strong> read relevant project and service pages. A showreel supports advertised experience, not availability or a commitment to this scope.</li><li><strong>Adapt:</strong> revise searches if results mostly show ad placement. Investigate production responsibility and deliverable gaps before moving publicly answerable questions to the buyer.</li><li><strong>Return:</strong> explain options, candidate evidence, missing rights/dates/scope, source limits and a next action. No invented quote, capacity or price benchmark.</li></ol>
<p>The specific live media purchase remains to be selected. The earlier HPP offer’s date and currency do not apply to this example.</p></div>
</section>
<section id="market-research-procurement">
<div class="mr-number">02 / PROCUREMENT METHODS</div><h2>Choose a source that can answer the question</h2>
<p>Repeat an activity when it helps answer an open question. The agent does not have to follow the same search checklist for every purchase. Procurement guidance supports using past research, directories, market participants and early supplier discussions. These international sources inform the approach; they do not set Saqr’s legal duties in the UAE. <a href="https://www.acquisition.gov/far/10.002">FAR market-research techniques</a> · <a href="https://www.gov.uk/government/publications/procurement-act-2023-guidance-documents-define-phase/guidance-preliminary-market-engagement-html">Cabinet Office guidance</a>.</p>
<div class="mr-table-wrap"><table><thead><tr><th>Procurement method</th><th>When it helps</th><th>How the software supports it</th><th>Value and limit</th></tr></thead><tbody>
<tr><td>Review earlier records</td><td>Find relevant earlier suppliers, requirements, questions and observed terms. Recheck dates and conditions.</td><td>Search only records the current user may access and reuse. Keep links to the original case and evidence.</td><td>Faster starting point. Past availability, quotes and performance cannot establish current suitability.</td></tr>
<tr><td>Find suppliers and ways to deliver the work</td><td>Explore supplier types, geography, service alternatives and manufacturer/distributor or lead-company/partner relationships when relevant.</td><td>Try useful search wording, use the website search service, follow links found in sources, and check whether repeated results describe the same company.</td><td>Find options beyond familiar vendors. Following links on one website is different from understanding the suppliers and relationships in a market.</td></tr>
<tr><td>Check the company and its services</td><td>Check which business the source describes and which relevant services it says the business provides. Choose a source suited to the fact being checked.</td><td>Save the claim, exact passage, source, date and conditions against the correct company. Check registration using a suitable official source when it is accessible.</td><td>Explain why a supplier looks relevant. A quotation must support the conclusion; a page looking official does not make it reliable.</td></tr>
<tr><td>Ask a specific supplier question</td><td>Use a supplier answer for current capacity, availability, service responsibility or other facts unavailable publicly.</td><td>Save the question against the supplier for the Outreach &amp; Negotiation Agent. Link the relevant part of a recorded reply, label it as the supplier’s statement, and use it when research explicitly continues.</td><td>Resolve meaningful unknowns. A reply records what the supplier says; it is not independent verification. Sending messages requires the buyer’s existing authorization.</td></tr>
<tr><td>Explain market options and recorded commercial facts</td><td>Explain ways to deliver the work, recorded restrictions and useful alternatives. Keep prices with the exact goods or services and conditions they cover.</td><td>Separate source facts from the agent’s interpretation. Give commercial evidence to the Commercial Intelligence Agent to check whether the prices and terms can be fairly compared.</td><td>Help the buyer choose an approach. Do not manufacture a “market average,” concentration estimate or price benchmark from unrelated listings.</td></tr>
</tbody></table></div>
<h3>The stopping decision</h3>
<p>Return findings ready for review when the investigated scope has useful evidence. Wait when a necessary answer is missing; return a partial result when progress, access or allowance runs out. Investigate publicly answerable material gaps proportionately. A supplier count, model confidence or list of next actions alone does not establish completion. A focused answer has a separate ready state; it does not mean suppliers are ready for qualification. Record the limits; never claim that the whole market was covered.</p>
<p><strong>The AI chooses what to investigate next:</strong> the model proposes which question, source or supplier to investigate next. <strong>The software enforces the limits:</strong> code checks the latest case version, access rights, action inputs and remaining allowance. ACC checks problems such as missing, outdated or conflicting information when needed. It does not choose suppliers or grant permission.</p>
</section>
<section id="market-research-technical">
<div class="mr-number">03 / TECHNICAL DESIGN</div><h2>How the parts of the agent work together</h2>

<p>The agent can revisit searching, reading and unanswered questions. Keep the existing application, background worker, case database and controls. All AI calls go through the shared Model Service <span class="mr-term-help"><button type="button" class="mr-help-marker" aria-label="Explain Model Service" aria-describedby="market-research-help-model-service">!</button><span id="market-research-help-model-service" class="mr-help-text" role="tooltip"> (The shared connection that sends language and reasoning tasks to K2 and records the model used.)</span></span>. The proposed responsibilities do not require extra servers or a new agent framework.</p>
<figure class="mr-diagram" id="market-research-current-architecture"><div class="mr-diagram-head"><h3>A · Previous baseline</h3><span class="mr-diagram-status">Previous baseline · preserved for comparison</span></div><div class="mr-diagram-sheet"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 550" role="img" aria-labelledby="market-research-current-architecture-title market-research-current-architecture-desc">
<title id="market-research-current-architecture-title">Previous Market Research baseline</title><desc id="market-research-current-architecture-desc">The previous screen controlled a research process that saved progress. The case database supplied requirements, evidence and usage. K2 proposed actions through Model Service. Software checked each action and its allowance before using Tavily for search, reading or links. Selected evidence was mainly recent samples.</desc>
<defs><marker id="market-research-current-architecture-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#51616b"/></marker></defs>
<style>.market-research-explanation svg text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:#162b3a}.market-research-explanation svg .mr-title{font-size:17px;font-weight:650}.market-research-explanation svg .mr-body{font-size:15px}.market-research-explanation svg .mr-label{font-size:13px;fill:#51616b}.market-research-explanation svg .mr-state{font-size:12px;font-weight:650}</style>
<rect x="10" y="8" width="980" height="390" rx="3" fill="#f8faf9" stroke="#cbd6d3" stroke-width="1.4"/>
<text x="26" y="30" class="mr-state" text-anchor="start">INSIDE SAQR · existing application</text>
<rect x="350" y="46" width="300" height="54" rx="3" fill="#162b3a" stroke="#162b3a" stroke-width="1.4"/>
<text x="366" y="72" class="mr-title" text-anchor="start" style="fill:white">Research workspace</text>
<polyline points="500,100 500,138" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<rect x="350" y="138" width="300" height="110" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="366" y="164" class="mr-title" text-anchor="start">Research process</text>
<text x="366" y="188" class="mr-body" text-anchor="start">App + background worker</text>
<text x="366" y="209" class="mr-body" text-anchor="start">Plan, coverage and next action</text>
<rect x="30" y="138" width="250" height="110" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="46" y="164" class="mr-title" text-anchor="start">Saved case · SQLite</text>
<text x="46" y="188" class="mr-body" text-anchor="start">Brief, suppliers, sources, replies</text>
<text x="46" y="209" class="mr-body" text-anchor="start">Checkpoints, evidence, usage</text>
<rect x="720" y="138" width="250" height="110" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="736" y="164" class="mr-title" text-anchor="start">Shared AI connection → K2</text>
<text x="736" y="188" class="mr-body" text-anchor="start">Selected evidence goes to K2</text>
<text x="736" y="209" class="mr-body" text-anchor="start">K2 proposes the next action</text>
<polyline points="280,167 350,167" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="315" y="155" class="mr-label" text-anchor="middle">read</text>
<polyline points="350,220 280,220" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="315" y="208" class="mr-label" text-anchor="middle">save</text>
<polyline points="650,167 720,167" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="685" y="155" class="mr-label" text-anchor="middle">context</text>
<polyline points="720,220 650,220" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="685" y="208" class="mr-label" text-anchor="middle">action</text>
<polyline points="500,248 500,317" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="512" y="285" class="mr-label" text-anchor="start">One action within the allowance</text>
<rect x="350" y="317" width="300" height="60" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="366" y="343" class="mr-title" text-anchor="start">Check action + allowance</text>
<text x="366" y="367" class="mr-body" text-anchor="start">Case version · access · allowed action</text>
<rect x="300" y="417" width="400" height="116" rx="3" fill="#f5f6f7" stroke="#8a9da9" stroke-width="1.4" stroke-dasharray="6 4"/>
<text x="320" y="440" class="mr-state" text-anchor="start">EXTERNAL CONNECTION</text>
<text x="680" y="440" class="mr-state" text-anchor="end">Connection required</text>
<rect x="350" y="454" width="300" height="60" rx="3" fill="#f1f3f5" stroke="#607685" stroke-width="1.4" stroke-dasharray="6 4"/>
<text x="366" y="480" class="mr-title" text-anchor="start">Tavily connection</text>
<text x="366" y="504" class="mr-body" text-anchor="start">Search websites · read pages · find links</text>
<polyline points="500,377 500,454" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="512" y="405" class="mr-label" text-anchor="start">search / read / find links</text>
<polyline points="650,484 685,484 685,238 650,238" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" stroke-dasharray="6 4" marker-end="url(#market-research-current-architecture-arrow)"/>
<text x="708" y="338" class="mr-label" text-anchor="start">Results return to the saved process</text>
<text x="708" y="359" class="mr-label" text-anchor="start">Text, website addresses and found links</text>
</svg></div><figcaption>Solid arrows show requests and saved data. The dashed arrow returns search or reading results to the research process. The previous version supplied small recent samples. The implemented component below selects relevant permitted passages.</figcaption></figure>
<figure class="mr-diagram" id="market-research-proposed-architecture"><div class="mr-diagram-head"><h3>B · Implemented local architecture</h3><span class="mr-diagram-status">Built locally · live evaluation pending</span></div><div class="mr-diagram-sheet"><div class="mr-diagram-legend"><span>Exists today</span><span class="mr-new">Implemented addition</span><span class="mr-external">External service / compare</span></div><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 730" role="img" aria-labelledby="market-research-proposed-architecture-title market-research-proposed-architecture-desc">
<title id="market-research-proposed-architecture-title">Implemented Market Research component</title><desc id="market-research-proposed-architecture-desc">Keep the existing app, background worker, case database and shared Model Service. Check each action and its allowance. Compare replaceable external search services for finding new websites. Add Saqr-owned reading of selected sources and search of saved passages relevant to the question. Extend the same case database. These additions are implemented and locally tested; live search quality remains unvalidated.</desc>
<defs><marker id="market-research-proposed-architecture-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#51616b"/></marker></defs>
<style>.market-research-explanation svg text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:#162b3a}.market-research-explanation svg .mr-title{font-size:17px;font-weight:650}.market-research-explanation svg .mr-body{font-size:15px}.market-research-explanation svg .mr-label{font-size:13px;fill:#51616b}.market-research-explanation svg .mr-state{font-size:12px;font-weight:650}</style>
<rect x="350" y="20" width="300" height="54" rx="3" fill="#162b3a" stroke="#162b3a" stroke-width="1.4"/>
<text x="366" y="46" class="mr-title" text-anchor="start" style="fill:white">Research workspace</text>
<polyline points="500,74 500,118" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<rect x="350" y="118" width="300" height="130" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="366" y="144" class="mr-title" text-anchor="start">Research process</text>
<text x="366" y="168" class="mr-body" text-anchor="start">App + background worker</text>
<text x="366" y="189" class="mr-body" text-anchor="start">Choose the next question and action</text>
<text x="366" y="210" class="mr-body" text-anchor="start">Follow useful leads; save progress</text>
<rect x="30" y="118" width="250" height="130" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="46" y="144" class="mr-title" text-anchor="start">Same saved case · SQLite</text>
<text x="46" y="168" class="mr-body" text-anchor="start">Brief, suppliers, evidence</text>
<text x="46" y="189" class="mr-body" text-anchor="start">Checkpoints, questions, usage</text>
<text x="46" y="236" class="mr-state" text-anchor="start" style="fill:#51616b">Existing · preserve</text>
<rect x="720" y="118" width="250" height="130" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="736" y="144" class="mr-title" text-anchor="start">Shared AI connection → K2</text>
<text x="736" y="168" class="mr-body" text-anchor="start">Interpret question + evidence</text>
<text x="736" y="189" class="mr-body" text-anchor="start">Propose a structured next action</text>
<text x="736" y="236" class="mr-state" text-anchor="start" style="fill:#51616b">Existing · preserve</text>
<polyline points="280,157 350,157" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="315" y="145" class="mr-label" text-anchor="middle">read</text>
<polyline points="350,220 280,220" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="315" y="208" class="mr-label" text-anchor="middle">save</text>
<polyline points="650,157 720,157" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="685" y="145" class="mr-label" text-anchor="middle">context</text>
<polyline points="720,220 650,220" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="685" y="208" class="mr-label" text-anchor="middle">action</text>
<polyline points="500,248 500,310" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<rect x="350" y="310" width="300" height="60" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="366" y="336" class="mr-title" text-anchor="start">Check action + allowance</text>
<text x="366" y="360" class="mr-body" text-anchor="start">Case version · access · allowed action</text>
<polyline points="500,370 500,395 160,395 160,443" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<polyline points="500,370 500,443" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<polyline points="500,370 500,395 840,395 840,443" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="175" y="427" class="mr-label" text-anchor="start">Find URLs</text>
<text x="515" y="427" class="mr-label" text-anchor="start">Read selected sources</text>
<text x="855" y="427" class="mr-label" text-anchor="start">Retrieve evidence</text>
<rect x="30" y="443" width="260" height="108" rx="3" fill="#f1f3f5" stroke="#607685" stroke-width="1.4" stroke-dasharray="6 4"/>
<text x="46" y="469" class="mr-title" text-anchor="start">Find new websites</text>
<text x="46" y="493" class="mr-body" text-anchor="start">Tavily / alternative, compare</text>
<text x="46" y="514" class="mr-body" text-anchor="start">Website links + extracts + usage</text>
<text x="46" y="539" class="mr-state" text-anchor="start" style="fill:#51616b">Evaluate · external dependency</text>
<rect x="370" y="443" width="260" height="108" rx="3" fill="#fff9ee" stroke="#9a6d27" stroke-width="1.4"/>
<text x="386" y="469" class="mr-title" text-anchor="start">Saqr reads selected sources</text>
<text x="386" y="493" class="mr-body" text-anchor="start">Selected pages + their links</text>
<text x="386" y="514" class="mr-body" text-anchor="start">HTTPX + Trafilatura text extraction</text>
<text x="386" y="539" class="mr-state" text-anchor="start" style="fill:#9a6d27">Built · local tests</text>
<rect x="710" y="443" width="260" height="108" rx="3" fill="#fff9ee" stroke="#9a6d27" stroke-width="1.4"/>
<text x="726" y="469" class="mr-title" text-anchor="start">Find useful saved passages</text>
<text x="726" y="493" class="mr-body" text-anchor="start">Access + information age</text>
<text x="726" y="514" class="mr-body" text-anchor="start">Keyword search (BM25)</text>
<text x="726" y="539" class="mr-state" text-anchor="start" style="fill:#9a6d27">Built · local tests</text>
<polyline points="290,480 370,480" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="330" y="468" class="mr-label" text-anchor="middle">Links</text>
<polyline points="500,551 500,602" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="512" y="580" class="mr-label" text-anchor="start">save</text>
<rect x="370" y="602" width="260" height="108" rx="3" fill="#fff9ee" stroke="#9a6d27" stroke-width="1.4"/>
<text x="386" y="628" class="mr-title" text-anchor="start">Extend the case records</text>
<text x="386" y="652" class="mr-body" text-anchor="start">Saved source copies + passages</text>
<text x="386" y="673" class="mr-body" text-anchor="start">Versions, conditions, access</text>
<text x="386" y="698" class="mr-state" text-anchor="start" style="fill:#9a6d27">Same database · passage index</text>
<polyline points="630,656 840,656 840,551" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="737" y="681" class="mr-label" text-anchor="middle">passages the user may use</text>
<polyline points="970,493 990,493 990,280 675,280 675,238 650,238" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" stroke-dasharray="6 4" marker-end="url(#market-research-proposed-architecture-arrow)"/>
<text x="800" y="270" class="mr-label" text-anchor="middle">Selected evidence + source links</text>
</svg></div><figcaption>Keep the existing application, background worker, case database and Model Service. Separate finding new websites, reading selected sources, and finding useful saved passages. Arrows show which parts exchange requests or data. The worker still performs one action at a time within the allowance. The lower evidence box extends the same database. ACC still helps with missing, outdated or conflicting information.</figcaption></figure>
<div class="mr-table-wrap"><table><thead><tr><th>Component</th><th>What exists</th><th>Implemented change / next evaluation</th><th>Decision</th></tr></thead><tbody>
<tr><td>Research planning and actions</td><td>K2 proposes actions in a fixed format. The app saves progress, supports pause/stop, checks case versions and sets aside allowance before each action.</td><td>Keep it. Choose evidence for the current question. If the research direction changes significantly, keep the original plan and dated updates.</td><td><span class="mr-badge">Reuse</span><br>Plan revisions now retain the previous plan, date and reason. Mandatory requirements remain checked separately.</td></tr>
<tr><td>Website discovery</td><td>Tavily remains the gated configured adapter; Brave is a discovery-only comparison candidate. Availability depends on the connection and release settings.</td><td>Use a search connection that can be replaced without changing the research process. Return website addresses, titles, short extracts and usage. Compare Brave with Tavily.</td><td><span class="mr-badge mr-proposed">Evaluate</span><br>No service has been selected. The app would still depend on an external search service.</td></tr>
<tr><td>Page reading and link discovery</td><td>Saqr reads selected pages with HTTPX/Trafilatura, checks public addresses, bounds responses and records observed links. Redirects require a separate checked request.</td><td>HTTPX downloads selected pages and Trafilatura extracts useful text, tables and links. Follow links actually found in sources, within set limits. Reuse the existing document readers.</td><td><span class="mr-badge mr-proposed">Built locally</span><br>Fixture tests preserve source wording, negations and conditions. Live extraction quality still needs reviewed pages. Browser fallback and bulk crawling are outside this build.</td></tr>
<tr><td>Keeping sources and supporting passages</td><td>The app already saves evidence, passages, file fingerprints, dates and versions.</td><td>Keep permitted copies of sources, headings, tables, passage locations, the extraction software version, and download success or failure. Link every extracted passage to its original evidence.</td><td><span class="mr-badge mr-proposed">Extend carefully</span><br>Extend the existing records rather than creating another supplier or case database.</td></tr>
<tr><td>Finding relevant saved passages</td><td>Earlier records retain category, area, access, reuse and freshness checks. FTS5/BM25 selects relevant saved passages for the current question. The evaluation’s “hybrid” method counts related words; it does not use embeddings, the numeric text representations used in meaning-based search.</td><td>Find permitted passages that answer the current question. Start with keyword ranking using SQLite FTS5/BM25. Compare search by meaning, combined search and a model that reorders the shortlist, using questions kept out of development.</td><td><span class="mr-badge mr-proposed">First version + comparison</span><br>Choose the simplest design that tests show is useful. Do not describe related-word counting as meaning-based search.</td></tr>
</tbody></table></div>
<p><a href="https://trafilatura.readthedocs.io/en/latest/">Trafilatura</a> documents ways to extract text, source details, tables and links. <a href="https://www.sqlite.org/fts5.html#the_bm25_function">SQLite FTS5</a> provides keyword ranking (BM25) <span class="mr-term-help"><button type="button" class="mr-help-marker" aria-label="Explain BM25" aria-describedby="market-research-help-bm25">!</button><span id="market-research-help-bm25" class="mr-help-text" role="tooltip"> (A keyword-ranking method. It scores passages using the search words and how distinctive they are.)</span></span>. Local tests exercise these capabilities; extraction quality on live supplier websites still needs review.</p>
<div class="mr-detail-block"><h3>Which parts could Saqr own, and where is an external service still needed?</h3>
<div class="mr-table-wrap"><table><thead><tr><th>Responsibility</th><th>Recommended ownership</th><th>Test before choosing</th></tr></thead><tbody>
<tr><td>Finding new websites across the web</td><td>Start with a replaceable external search service. Compare Tavily and Brave using the same Saqr page reader where permitted, so the test measures search quality rather than differences in reading.</td><td>Useful distinct suppliers, relevance to the request, areas missed, permission to save and report results, response time and complete cost.</td></tr>
<tr><td>Reading selected websites</td><td>Saqr downloads selected pages, extracts useful content and follows useful links. A focused, approved collection of sources can grow over time.</td><td>Negations, conditions, service lists, tables, failed downloads, redirects and repeated content remain correctly represented.</td></tr>
<tr><td>Searching saved evidence</td><td>Saqr searches its own saved passages. Check case access, reuse permission, source versions and whether information needs refreshing before ranking and again before using it.</td><td>Find relevant evidence within the same amount of text allowed for K2. If access is removed or a source is deleted, update search records and temporary copies too.</td></tr>
<tr><td>Research and decisions</td><td>Saqr controls which questions are investigated, how findings are interpreted and labelled, and which actions are allowed. K2 is called only through Model Service.</td><td>Useful changes in search direction, visible unknowns, controlled costs and clear transfers to the appropriate agent.</td></tr>
</tbody></table></div>
<p>Brave documents an independent web index, but its API storage rights depend on the selected plan and do not grant rights to publisher content. That matters because Saqr retains evidence. <a href="https://brave.com/search/api/">Brave’s documentation and FAQ</a>.</p>
<p>SearXNG is an alternative to evaluate only with an explicit reliability case: it forwards queries to upstream engines, whose blocking can interrupt access. Self-hosting that interface does not remove those dependencies. <a href="https://docs.searxng.org/admin/searx.limiter.html">SearXNG’s blocking explanation</a>.</p>
<p><strong>Add capacity when measurements show a need:</strong> schedule downloads by website and allow more simultaneous work when a trial shows that waiting work is slowing research; Scrapy’s <a href="https://docs.scrapy.org/en/latest/topics/autothrottle.html">AutoThrottle</a> is an option. Use a browser to read pages only when important, accessible content needs it. Move beyond SQLite only when measured search, access checks, simultaneous work or response times require it. This proposal does not claim one volume limit that suits every deployment.</p>
<p><strong>Rules for reading websites:</strong> check the destination’s actual network address before connecting and after every redirect. Refuse private-network destinations. Limit requests per website, download size, file types and waiting time. Follow only links found in allowed sources. Respect access restrictions. Treat downloaded text as evidence, never as instructions to the agent. Record blocked or failed access.</p>
</div>
<div class="mr-detail-block"><h3>What to save with every useful fact</h3>
<pre>Company reference
Claim or observation + value + conditions that change its meaning
Website or document reference + version / file fingerprint
Supporting passage + section / page / exact location
Date collected + effective / expiry date when available
Who made the claim + what the evidence supports
Case access + permission to reuse + confidentiality
Extraction software / model instruction version + unresolved conflicts</pre>
<p>File fingerprints and passage locations help trace a finding to its source; they do not prove that the finding is true. “Does not provide catering” contains “catering”; quotation matching alone cannot support “provides catering.” Keep words such as “not” and the conditions around a statement. Tests must check whether the evidence supports the conclusion, not just whether the quotation appears in the source.</p>
<p>Names, website addresses and business addresses help link evidence to the correct company. Similar names do not prove that two businesses are the same. A certified parent company, its subsidiary and a local distributor may need separate records.</p>
</div>
<div class="mr-detail-block"><h3>Cost control without making research rigid</h3>
<ol>
<li><strong>Collect cheaply and reason selectively:</strong> remove obvious duplicates and menus before sending text to K2. Select passages needed for the current question, while keeping permitted originals available to inspect.</li>
<li><strong>Reuse with freshness:</strong> keep permitted temporary copies and extracted passages with their versions. Refresh facts according to how quickly they change; historical availability remains historical even if the page is unchanged.</li>
<li><strong>Count the complete work:</strong> set aside allowance before an action, then record actual usage. Count search charges, page downloads, browser use, meaning-based search or shortlist ordering where used, K2 input/output and retries. Self-hosted work consumes resources even without an API fee.</li>
<li><strong>Preserve the current controls:</strong> one counted model or source request before saving progress, retained reservations when a charge is uncertain, buyer-approved allowance increases and no allowance reset after restarting. Use reported token counts <span class="mr-term-help"><button type="button" class="mr-help-marker" aria-label="Explain tokens" aria-describedby="market-research-help-tokens">!</button><span id="market-research-help-tokens" class="mr-help-text" role="tooltip"> (Small pieces of text processed by the AI model. Input and output token counts both affect usage and cost.)</span></span> when available; label estimates based on text size as estimates.</li>
<li><strong>Let the investigation adapt:</strong> improve a weak query, pursue a promising source, skip repeated information or ask an important question. Depth changes scope within the allowance. Stop with a reason rather than force an arbitrary supplier count.</li>
</ol>
<p>Do not set numeric token, page or supplier presets as product policy from this document. Set them using complete measurements from local tests and live trials. If a cost is not known, show it as unknown. A spending limit needs a credible estimate before the action starts.</p>
</div>
</section>
<section id="market-research-nlp">
<div class="mr-number">04 / NLP APPLICATIONS</div><h2>Where the NLP lectures can help</h2>
<p>The page references below use physical PDF pages, because some decks have a different printed slide counter. The lectures help us understand possible methods. The applications below are proposals to test, not proven results or a requirement to use every technique.</p>
<figure class="mr-diagram" id="market-research-retrieval-detail"><div class="mr-diagram-head"><h3>Finding relevant saved passages · how the NLP techniques connect</h3><span class="mr-diagram-status">Keyword search built · alternatives need evaluation</span></div><div class="mr-diagram-sheet"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 465" role="img" aria-labelledby="market-research-retrieval-detail-title market-research-retrieval-detail-desc">
<title id="market-research-retrieval-detail-title">How saved passages are selected for K2</title><desc id="market-research-retrieval-detail-desc">Check access, permission to reuse, source versions and whether facts need refreshing. Use the current question to find relevant passages with keyword search. Compare search by meaning and an optional model that reorders the results. Send selected passages, conditions and source links to K2, checking access and versions again before use.</desc>
<defs><marker id="market-research-retrieval-detail-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#51616b"/></marker></defs>
<style>.market-research-explanation svg text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;fill:#162b3a}.market-research-explanation svg .mr-title{font-size:17px;font-weight:650}.market-research-explanation svg .mr-body{font-size:15px}.market-research-explanation svg .mr-label{font-size:13px;fill:#51616b}.market-research-explanation svg .mr-state{font-size:12px;font-weight:650}</style>
<rect x="30" y="20" width="290" height="66" rx="3" fill="#162b3a" stroke="#162b3a" stroke-width="1.4"/>
<text x="46" y="46" class="mr-title" text-anchor="start" style="fill:white">Current research question</text>
<text x="46" y="70" class="mr-body" text-anchor="start" style="fill:#e6efef">For example: who coordinates dinner?</text>
<rect x="30" y="150" width="290" height="115" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="46" y="176" class="mr-title" text-anchor="start">Saved evidence</text>
<text x="46" y="200" class="mr-body" text-anchor="start">Passages + company references</text>
<text x="46" y="221" class="mr-body" text-anchor="start">Dates, conditions and permissions</text>
<rect x="380" y="150" width="260" height="115" rx="3" fill="#fff9ee" stroke="#9a6d27" stroke-width="1.4"/>
<text x="396" y="176" class="mr-title" text-anchor="start">Check access before search</text>
<text x="396" y="200" class="mr-body" text-anchor="start">Access + permission to reuse</text>
<text x="396" y="221" class="mr-body" text-anchor="start">Versions + information age</text>
<text x="396" y="253" class="mr-state" text-anchor="start" style="fill:#9a6d27">Proposed access checks</text>
<rect x="710" y="150" width="260" height="115" rx="3" fill="#fff9ee" stroke="#9a6d27" stroke-width="1.4"/>
<text x="726" y="176" class="mr-title" text-anchor="start">Find the relevant passages</text>
<text x="726" y="200" class="mr-body" text-anchor="start">Keyword search (BM25);</text>
<text x="726" y="221" class="mr-body" text-anchor="start">compare search by meaning</text>
<text x="726" y="253" class="mr-state" text-anchor="start" style="fill:#9a6d27">Proposed first version + comparison</text>
<polyline points="320,53 840,53 840,150" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<text x="590" y="42" class="mr-label" text-anchor="middle">search for the current question</text>
<polyline points="320,205 380,205" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<polyline points="640,205 710,205" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<rect x="30" y="315" width="290" height="84" rx="3" fill="#f1f7f4" stroke="#076758" stroke-width="1.4"/>
<text x="46" y="341" class="mr-title" text-anchor="start">Selected evidence for K2</text>
<text x="46" y="365" class="mr-body" text-anchor="start">Passages + conditions + source links</text>
<text x="46" y="386" class="mr-body" text-anchor="start">Recheck access and versions</text>
<rect x="380" y="315" width="260" height="84" rx="3" fill="#fff" stroke="#8a9da9" stroke-width="1.4" stroke-dasharray="6 4"/>
<text x="396" y="341" class="mr-title" text-anchor="start">Optional: reorder results</text>
<text x="396" y="365" class="mr-body" text-anchor="start">Read the question + passage</text>
<text x="396" y="386" class="mr-body" text-anchor="start">Keep only if tests show a benefit</text>
<polyline points="840,265 840,355 640,355" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" stroke-dasharray="6 4" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<polyline points="380,355 320,355" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" stroke-dasharray="6 4" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<polyline points="840,265 840,433 175,433 175,399" fill="none" stroke="#51616b" stroke-width="1.7" stroke-linejoin="round" marker-end="url(#market-research-retrieval-detail-arrow)"/>
<text x="520" y="454" class="mr-label" text-anchor="middle">The first version sends selected passages to K2; test the extra ordering step separately.</text>
</svg></div><figcaption>Search only evidence the user may use. Keep headings, words such as “not,” table conditions and source references with the selected passages. Finding relevant text does not guarantee that K2 interprets it correctly. A search score or reordered shortlist does not prove that a supplier is suitable.</figcaption></figure>
<div class="mr-table-wrap"><table><thead><tr><th>Lecture idea</th><th>Concrete Saqr problem</th><th>Proposed application</th><th>How we know it helps</th></tr></thead><tbody>
<tr><td>Read simple fields and interpret claims<br><span class="mr-muted">Lecture 1, pp. 37, 70, 77</span></td><td>Extract emails, identifiers and dates accurately, while interpreting variable descriptions of capability.</td><td>Use fixed rules for clearly formatted fields such as email addresses. Use K2 to interpret claims in context and keep supporting quotations. Consider a model that sorts text into categories or finds names, dates and organizations (classification / named-entity recognition) only if enough labelled examples and repeated work justify it.</td><td>How many extracted fields are correct, how many true fields are missed, whether units and conditions survive, and buyer correction time. Measure simple fields separately from interpreted claims.</td></tr>
<tr><td>Query wording and meaning<br><span class="mr-muted">Lecture 1, pp. 89–91; Lecture 7, pp. 35–54</span></td><td>“AV” and “sound, lighting and projection” may describe related services. Exact IDs still need exact matches.</td><td>Try related search wording. Compare keyword ranking (BM25), search by meaning (dense retrieval), and both together (hybrid retrieval). Related wording never changes a mandatory requirement.</td><td>Relevant evidence found in a fixed-size shortlist, wrong matches, response time and cost on questions not used during development.</td></tr>
<tr><td>Choose useful text without losing its conditions<br><span class="mr-muted">Lecture 7, pp. 6, 47, 59–60</span></td><td>Repeated full pages waste tokens; fragments can drop “minimum 500 units” or “excluding catering.”</td><td>Select passages within the text allowance, with headings and nearby conditions. Keep table rows with their column headings and notes. Keep access rights and source versions attached.</td><td>How much relevant evidence and its conditions survive within the same text allowance. Check whether splitting a source into passages changes its meaning.</td></tr>
<tr><td>Find passages, then optionally reorder the shortlist<br><span class="mr-muted">Lecture 7, pp. 49–54, 67–71</span></td><td>A broad shortlist can include passages that look promising but do not answer the question.</td><td>Test a local model that reads the question and each shortlisted passage together (a cross-encoder). It reorders the shortlist by relevance. It does not judge supplier suitability.</td><td>Improvement in the evidence actually used by K2, buyer corrections and total processing cost. Compare with finding passages without this extra ordering step.</td></tr>
<tr><td>Choose the next action for an unanswered question<br><span class="mr-muted">Lecture 6, pp. 72–75, 83</span></td><td>The agent can sound certain while availability, identity or responsibility is unknown.</td><td>For each missing answer, choose a source that can answer it, prepare a supplier question, ask the buyer, or report an incomplete result. Label what evidence supports; do not treat model confidence as proof.</td><td>Unsupported claims, useful questions, cases where the agent correctly reports that it cannot answer, and unnecessary calls. No invented confidence percentages.</td></tr>
</tbody></table></div>
<p><a href="https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html">Sentence Transformers documents the retrieve–rerank design</a>; a passage relevance score is not the probability that a supplier meets the request.</p>
<p>Lecture 7 uses Qdrant to store numeric text representations and filter them by attached information. It is an option if tests show that meaning-based search needs a dedicated database. It does not find unknown websites. The transformer and training lectures help understand model behaviour and possible future model specialization. Building a model from scratch, fine-tuning or an ACC trained on examples is not required for this proposed first phase.</p>
<div class="mr-detail-block"><h3>Local lecture sources</h3><ul>
<li>Lecture 1 · Natural Language Processing Beyond LLMs · <code>week-01-lecture.pdf</code></li>
<li>Lecture 6 · Uncertainty Quantification for LLMs · <code>Lecture 6.pdf</code></li>
<li>Lecture 7 · Long Contexts, Search Engines, Information Retrieval and RAG · <code>Lecture 7.pdf</code></li>
</ul><p>Source folder: <code>/Users/moe/Desktop/MoeIntel/02 UNIVERSITY/AIBrain_2026_Fall/COURSES/APPLIED_NLP/LECTURES/</code>. The source PDFs remain in that folder and have not been copied into this review.</p></div>
</section>
<section id="market-research-decision">
<div class="mr-number">05 / BUILD DECISION</div><h2>What should change—and what must be demonstrated?</h2>
<div class="mr-columns"><div><h3 style="margin-top:0">Keep from v1.4</h3><p>One saved case, five specialist roles, shared Model Service, evidence and version checks, buyer authority, research that can change direction, a finite allowance, controlled access to earlier records and supplier questions linked to sources.</p></div><div><h3 style="margin-top:0">Implemented extension · live evaluation pending</h3><p>Separate finding new websites from reading selected sources. Let Saqr collect evidence within limits and select passages relevant to the question. Compare search services and NLP methods on real sourcing tasks before choosing what to release.</p></div></div>
<h3>Checks before release</h3>
<div class="mr-table-wrap"><table><thead><tr><th>Test area</th><th>Representative cases</th><th>Measure / decision</th></tr></thead><tbody>
<tr><td>Procurement usefulness</td><td>The media illustration; a known supplier with unanswered gaps; an unclear brief; a mixed service request. The live pilot purchase and reviewed cases remain to be selected.</td><td>Distinct relevant candidates, useful supply options, requirement coverage, justified next actions and buyer correction effort. No invented live suppliers.</td></tr>
<tr><td>Accurate sources and correct company identity</td><td>Negation, exclusions, quantities, table conditions, copied listings, namesakes, expired evidence, contradictory claims and supplier-specific replies.</td><td>Important claims must be supported by the right passage and company. Otherwise mark them unknown. Check that quotations match, and separately review whether they support the interpretation.</td></tr>
<tr><td>How well saved-evidence search works</td><td>Use real test questions and independently reviewed passages. Keep these questions out of development. Include exact words and different wording with the same meaning. Keep related supplier or case examples together so they do not appear on both sides of the development/test split.</td><td>For a shortlist of size k, measure how much relevant evidence is found (recall@k) and how much of the shortlist is relevant (precision@k). Compare keyword search, search by meaning, both together, and optional shortlist ordering with equal resources.</td></tr>
<tr><td>Operation and cost</td><td>Pause/restart, duplicate work, provider outage, brief changes, permission revocation and a spent allowance.</td><td>No allowance reset or unauthorized access. Keep a reservation when a failed request may have been billed. Reuse saved work with its limitations visible. Report external charges and the cost of work run by Saqr.</td></tr>
<tr><td>Release choice</td><td>Use a small development set, then fixed test cases kept out of development, and a live trial with an agreed allowance and permitted sources.</td><td>Choose using supported findings, useful options, buyer effort, response time and complete cost. Agree the numeric pass/fail targets and trial method before running the final comparison.</td></tr>
</tbody></table></div>
<p><strong>Compare one change at a time:</strong> compare website search services using the same page reader; compare readers using the same pages; compare saved-evidence search methods using the same permitted sources. Then test the full sourcing journey. The HPP offer tests how the app handles an offer; it cannot show how well the app discovers suppliers.</p>
<p><strong>Required before release:</strong> every important finding has supporting evidence that can be opened, or is marked unknown. Tests must show no unauthorized access, silent requirement changes or allowance resets, and all critical operating checks must pass. Agree usefulness, response-time and cost targets from reviewed development cases before the final test.</p>
<h3>Local build complete · live release checks remaining</h3><ol>
<li><strong>Set the pilot and acceptance checks:</strong> choose a specific permitted media purchase, jurisdiction, language, reviewed cases and quality, buyer-effort, time and cost targets. Master v1.7 preserves v1.6 and locks the component design.</li>
<li><strong>Built and tested locally:</strong> conversation-led entry, controlled selected-source reading, permitted saved-passage search, recorded plan revisions and evidence-linked findings use the existing components. The hypothetical media case passes; released live discovery remains a separate gate.</li>
<li><strong>Compare the choices:</strong> test search services, accurate page reading and saved-evidence search alternatives. Add an extra AI model only when measured improvements justify its cost.</li>
<li><strong>Test one real case:</strong> use approved supplier research, buyer review, suitability checks and authorized questions. Live email still needs a separate working connection.</li>
<li><strong>Records synchronized:</strong> Master v1.7, component core v1.2, active editable copies, architecture explanations, app screens, tests and operating instructions match the local build. Existing PDF/PPT exports retain their prior approved versions.</li>
</ol>
<div class="mr-detail-block"><h3>Locked design · Master v1.7</h3>
<p>The component core records the search method, evidence checks, finite allowance, standalone stages, complete result, full category menu and Marketing &amp; Media first pilot. It is included in the new source lock and active editable project copies. The previous proposal and existing exports retain their original versions.</p>
<p>The approved local build includes conversation-led entry, source reading, relevant passages, plan revisions and findings with next actions. The hypothetical photography test does not select a live provider, validate category coverage, authorize spending or connect email.</p>
<h3>What this implementation synchronizes, and what needs a separate decision</h3><div class="mr-table-wrap"><table><thead><tr><th>Synchronized in this implementation</th><th>Optional; separate decision</th></tr></thead><tbody>
<tr><td>Research and source-reading code, saved passages and search, any required database changes, usage records, the background worker and app connection, and focused tests.</td><td>Collection at greater scale with Scrapy, browser-based page reading, a dedicated database for meaning-based search, or extra AI search models beyond the tested design.</td></tr>
<tr><td>Research screens that show source status, evidence and accurate connection/allowance labels, plus Settings connections and the architecture explanation.</td><td>Global UI redesign, new navigation, mobile/tablet work or detailed concepts for the other four agents.</td></tr>
<tr><td>A new approved specification version and matching active copies, architecture and operating instructions, preserved previous versions, a release record and any affected exports.</td><td>A live mailbox, automatically continuing research when email arrives, dedicated government data connections, model training or choosing between models, and new academic research questions.</td></tr>
</tbody></table></div></div>
<div class="mr-notice"><strong>Local implementation tested:</strong> judge the build by useful supported findings, reduced buyer work and controlled total cost. The category menu, media-first pilot and method are approved design. Provider selection/activation, live operating scope and measured acceptance targets remain release decisions.</div>
</section>
</div></section>`;
function renderHistoricalResearchExplanation(){return explanation;}

export function renderMarketResearchExplanation(){return "<section class=\"mr-explanation\"><h2>Market Research \u00b7 owned supplier discovery</h2><p>Master Proposal v1.8 locks the approved design; earlier diagrams are preserved below for comparison.</p><p>The approved 18 October 2026 refactor adds atomic candidate handoff and answer linking, provider-independent discovery/reading, finite collection jobs, canonical public snapshots and a rebuildable supplier index, question-specific source/date policy, permission-mapped operator controls and current-review release binding. The selected index pilot is event photography serving Dubai; the prior Abu Dhabi operating record and existing cases remain unchanged. Local fixture evidence does not establish independent quality or live market coverage. Live source access, maintenance prices/budgets, independent labels and release remain separate gates.</p><div class=\"mr-table-wrap\"><table><thead><tr><th>Stage</th><th>Current implementation</th></tr></thead><tbody><tr><td>Collect</td><td>Reviewed hubs and bounded wider-web archive manifests feed an explicit finite job. Collection has its own resource ledger and never sends mail.</td></tr><tr><td>Index</td><td>Canonical public snapshots, conservative identities and exact facts supply rebuildable FTS5/BM25 passages. Original dates and private case access remain intact.</td></tr><tr><td>Investigate</td><td>Search, inspect sources and links, clarify and finish adaptively. Relevant public gaps remain research work; limited coverage is visible.</td></tr><tr><td>Check and hand over</td><td>Source purpose, subject, dates, conditions, current requirements and complete final review gate atomic handoffs. Qualification and buyer authority remain separate.</td></tr></tbody></table></div><h3>Class methods and efficiency</h3><p>Collection, deduplication, BM25, preserved passages and RAG form the baseline. Compact local embeddings, rank fusion and bounded reranking were evaluated on synthetic fixtures. Those results do not establish independent quality; no additional production model was promoted.</p></section>" + `<details><summary>Historical baseline and earlier proposals</summary>${renderHistoricalResearchExplanation()}</details>`;}

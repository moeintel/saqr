import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

// Approved conversation snapshots. Preserve their original proposal-time wording.
export const researchProposal = String.raw`Proposed concept: Market Research investigates one purchasing request, finds plausible suppliers, and explains their apparent fit using traceable evidence. It combines relevant saved knowledge with new research and returns clear questions wherever evidence is missing.

This extends your current v1.3 concept using the existing research loop.

The starting information is the research goal, delivery area, confirmed requirements where available, required timing and research allowance. An exploratory request can proceed, with its assumptions visible. A missing detail that materially changes the search goes back to the buyer.

| Step | Research technique | Proposed behavior | Saved output |
|---|---|---|---|
| 1. Review the request and relevant history | Internal records review | Identify what the investigation must establish. Review current-case evidence and permitted records from similar earlier requests. Check relevance, dates and conditions. Historical information supplies leads and context; it does not automatically establish current capability. | A short investigation plan, relevant existing suppliers and facts requiring rechecking. |
| 2. Discover additional suppliers | Desk research and supplier mapping | Search relevant supplier websites, specialist directories, associations, manufacturer networks and public records. Explore useful supplier types and geographic alternatives. Adapt searches when initial results are weak or repetitive. | Potential suppliers, discovery sources and a record of which parts of the market were investigated. |
| 3. Investigate promising candidates | Desk appraisal | Inspect underlying pages and documents. Establish the supplier’s identity, stated offering, geographic coverage and apparent relevance to the request. Separate individual facts from the agent’s interpretation of fit. Consolidate duplicate listings only when identity evidence supports it. | Candidate profiles containing reasons for inclusion, exact supporting passages and outstanding questions. |
| 4. Investigate material gaps | Targeted verification and supplier enquiries | For each important unknown, choose the source capable of answering it. Inspect an appropriate public or saved source where possible. When only the supplier can answer, save a targeted question for Outreach. Continue other useful research while that question remains open. | New evidence, unresolved facts and supplier questions linked to the relevant candidate and requirement. |
| 5. Return findings and the next action | Evidence-based synthesis | Present the plausible suppliers, explain their apparent fit and show limitations. Recommend qualification, a supplier enquiry, further research or buyer clarification. Preserve reusable observations with their sources and dates. | An evidence-backed supplier longlist and an explained research outcome. |

These steps form a loop. A new finding or supplier answer can change which candidate deserves investigation or which source should be consulted next.

Source selection should follow the question:

| Question | Appropriate research approach |
|---|---|
| Who might supply this requirement? | Relevant history, directories, industry sources and supplier discovery. |
| Does this business advertise the required capability? | Its underlying service pages, catalogue or technical documents. |
| Is this business registered, certified or an authorized distributor? | The relevant register, issuing body or manufacturer. |
| Can it provide the required quantity or service on the required date? | A current supplier answer, unless reliable current evidence already establishes it. |

An official source supports the particular claim it records. A supplier website or reply remains a supplier statement unless independently supported.

Step 4 includes a communication handoff. Market Research saves the supplier, exact question, reason for asking and requirement concerned. Outreach handles correspondence through its existing controls. Once a reply is recorded in the same case, Market Research can use the relevant passage when the investigation continues.

For the first implementation, this covers question preparation and consumption of recorded answers. Automatic message dispatch and mailbox-driven resumption would remain separate work.

Each returned candidate should show five things:
1. Identity: business name, website and any relevant identity references.
2. Apparent fit: which parts of this request it appears able to address.
3. Evidence: supporting passages, sources, dates and evidence status.
4. Unknowns: missing facts, contradictions and supplier questions.
5. Next action: what should happen next and why.

Research is ready to hand over when candidate identity and apparent fit have underlying evidence, the agreed investigation areas have been addressed, and unresolved questions are visible. Qualification can receive candidates with outstanding supplier confirmations.

Exhausted time, unavailable sources or diminishing returns produce an explicitly incomplete outcome. A fixed supplier count does not establish completion. If external search is unavailable, relevant internal findings can still be returned with the investigation clearly labelled as limited to saved records.

The concrete change from today would be:

| Current behavior | Proposed behavior |
|---|---|
| Current-case context guides web research. | Relevant, permitted historical evidence also guides research. |
| Gaps are mainly recorded as text. | Material gaps identify the candidate, question, appropriate source and next action. |
| Candidate support centres on a website excerpt. | Candidate profiles retain separate evidence for individual claims, including appropriate third-party sources. |
| Supplier confirmation is flagged. | A saved question can be handed to Outreach, and a recorded answer can inform continued research. |

The proposed source-of-truth wording is:
The Market Research Agent investigates a request through relevant internal records, external supplier discovery, examination of underlying sources and targeted checks. It selects sources according to the information needed, preserves claim-specific evidence and prepares supplier questions where direct confirmation is required. It returns plausible suppliers, unresolved facts and recommended next actions within the buyer’s research allowance.

Implementation should extend the existing components. Required changes would cover the research workflow and contracts, controlled history retrieval, shared case questions and evidence, the research screen and handoff, and focused tests. Required synchronization would cover the controlled proposal and active presentation copy, architecture and implementation documentation, affected diagrams and exports, and the approval/version records.

The existing Model Service, ACC, case versions, evidence records, pause/resume behavior and lifetime usage controls remain the foundation. New search providers, vector databases, general crawling, pricing benchmark collection, Qualification changes and live supplier delivery are excluded from this bounded proposal.

Verification must demonstrate that historical evidence respects access and freshness, claims retain appropriate source labels, questions and replies remain linked, limited research is reported honestly, and restart or brief changes preserve the existing controls.

Proposal-time approval note: No changes have been applied. AGENTS.md requires explicit approval before changing product behavior, architecture or code; this proposal is the scope to review before implementation.`;

export const researchVisual = String.raw`PURCHASING REQUEST
What is needed • Where • When • Known requirements
Research allowance
        │
        ▼
┌────────────────────────────────────────────────────┐
│ 1. REVIEW WHAT WE ALREADY KNOW                      │
│                                                    │
│ Current case + relevant, permitted earlier records  │
│ Check dates, relevance and information gaps         │
│                                                    │
│ Result: starting suppliers + research questions     │
└─────────────────────────┬──────────────────────────┘
                          ▼
┌────────────────────────────────────────────────────┐
│ 2. DISCOVER ADDITIONAL SUPPLIERS                    │
│                                                    │
│ Supplier websites • Specialist directories         │
│ Industry associations • Manufacturer networks      │
│ Relevant public records                            │
│                                                    │
│ Result: potential suppliers beyond the known list  │
└─────────────────────────┬──────────────────────────┘
                          ▼
┌────────────────────────────────────────────────────┐
│ 3. INVESTIGATE PROMISING CANDIDATES                 │
│                                                    │
│ Who are they? What do they offer? Where do they work?│
│ What evidence suggests they fit this request?      │
│                                                    │
│ Result: candidate profiles + supporting passages   │
└─────────────────────────┬──────────────────────────┘
                          ▼
┌────────────────────────────────────────────────────┐
│ 4. INVESTIGATE IMPORTANT UNKNOWNS                   │
│                                                    │
│ Choose the source that can answer the question     │
└─────────────────────────┬──────────────────────────┘
                          │
        ┌─────────────────┼──────────────────┐
        ▼                 ▼                  ▼
 PUBLIC / SAVED      SUPPLIER ANSWER      NO USABLE
 SOURCE AVAILABLE       NEEDED             ANSWER
        │                 │                  │
 Inspect the right   Save a targeted     Keep the fact
 source              question for        UNKNOWN
        │             Outreach               │
        │                 │                  │
        │          Recorded reply            │
        │                 │                  │
        └─────────────────┼──────────────────┘
                          ▼
                  UPDATE FINDINGS
                          │
           Revisit steps 2–4 when useful
                          │
                          ▼
┌────────────────────────────────────────────────────┐
│ 5. RETURN THE RESEARCH FINDINGS                    │
│                                                    │
│ Potential suppliers                               │
│ + Why each appears relevant                       │
│ + Supporting evidence and dates                   │
│ + Unresolved questions                            │
│ + Recommended next action                         │
└─────────────────────────┬──────────────────────────┘
                          ▼
       QUALIFICATION / FURTHER ENQUIRY / BUYER REVIEW

Example of choosing the right source:
“Who offers event photography?” → Supplier discovery
“Do they cover Abu Dhabi?”      → Relevant service evidence
“Are they registered?”         → Official register
“Are they available that day?”  → Supplier enquiry

Finish with supported findings or an explicitly incomplete result. Supplier questions can remain open at handoff; research does not automatically establish qualification.

Original snapshot note: This is the proposed concept, not a claim that every connection is already implemented.`;

export const agentConcepts = [
  {stage:'brief',status:'explanation_pending'},
  {stage:'research',status:'approved',written:researchProposal,visual:researchVisual},
  {stage:'qualification',status:'explanation_pending'},
  {stage:'outreach',status:'explanation_pending'},
  {stage:'comparison',status:'explanation_pending'},
];

export function renderAgentConcept(index) {
  const concept=agentConcepts[index];
  if(!concept)return '';
  if(concept.status!=='approved')return '<section class="editor-section"><h3>Concept and system explanation</h3><p>A space is reserved for this specialist’s detailed concept and text visual. No additional method has been approved here yet. Its existing responsibility remains in effect.</p></section>';
  return `<section class="editor-section"><h3>Market Research concept and system explanation</h3><p>Approved on 9 October 2026. These two conversation snapshots preserve the concept that authorized the implementation; proposal-time notes remain historical.</p><ol><li>Review the request and relevant history.</li><li>Discover additional suppliers.</li><li>Investigate promising candidates.</li><li>Investigate material gaps and prepare supplier questions.</li><li>Return supported findings and recommended next actions.</li></ol><p>The local workflow uses permitted history, claim-specific retained passages, saved questions and explicitly linked answer evidence. External sources require a released connection. Live delivery and automatic mailbox-driven resumption remain outside this implementation.</p><details><summary>Written concept proposal · full saved response</summary><pre class="source-code" style="white-space:pre-wrap">${e(concept.written)}</pre></details><details><summary>Text visual · full saved response</summary><pre class="source-code" style="white-space:pre;overflow:auto">${e(concept.visual)}</pre></details><p class="small-note">One saved case · shared Model Service · ACC when needed · existing allowance and version controls · buyer authority.</p></section>`;
}

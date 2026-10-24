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
export function renderResearchJourney(){return `<details id="research-guide" class="agent-research-guide"><summary>How Market Research works · approved design</summary><div class="market-research-explanation"><p>Master Proposal v1.10 locks this design. The owned-index implementation is tested with offline fixtures. Independent supplier quality and live coverage still need evaluation; Connections shows what can run.</p>${journeyTable()}<p>Start with what you know. Saqr clarifies material gaps, then you review the goal. Local supplier discovery needs an area; a general overview may omit it. The Command map is a suggestion, not confirmed research scope.</p></div></details>`;}
export function renderMarketResearchExplanation(){return `<section id="market-research-architecture" class="architecture-agent-detail" aria-labelledby="market-research-architecture-title" hidden>
<header class="architecture-agent-heading"><h2 id="market-research-architecture-title">Market Research Agent · how it works</h2><p><strong>Research → draft → check → release.</strong> Master Proposal v1.10 locks the approved design. One saved case holds the investigation, evidence, questions and cumulative usage.</p></header>
<div class="market-research-explanation"><h3>Built locally · live evaluation pending</h3><p><strong>Marketing &amp; Media is the first pilot.</strong> The index covers event photography serving Dubai in English. Existing cases and the prior Abu Dhabi operating record retain their scope. Local supplier discovery requires an area. Missing coverage stays visible.</p>
${journeyTable()}
<h3>Two separate processes</h3><div class="mr-table-wrap"><table><thead><tr><th>Process</th><th>Technical path</th><th>Saved result</th></tr></thead><tbody>
<tr><td>Build the public index</td><td>Operator queues a finite collection job against the active configuration and a permitted, versioned source profile. The separate collection worker follows trusted hub links and automatically selects Common Crawl catalogue blocks and saved pages from the approved recipe. Operators enter no archive files. Admitted current originals are checked separately; old pages keep their original dates. Queue mode processes saved jobs without a per-job launch. Every archive range has its own queue identity. Controlled HTTPX/Trafilatura reading enforces public addresses, robots rules, host spacing and byte limits.</td><td>Original public text, capture/check dates, source role, content hash and exact facts. Conservative company identities remain separate from private cases.</td></tr>
<tr><td>Investigate a buyer request</td><td>The case worker uses the shared Model Service to propose search, read, map, clarify or finish. Code admits each action, reserves its allowance and saves a checkpoint. FTS5/BM25 ranks passages and limits distinct documents. Selected pages are read only when released.</td><td>A market explanation, potential suppliers, dated evidence, coverage, unknowns and owned next actions.</td></tr>
<tr><td>Review and hand over</td><td>Code checks each candidate identity, claim, answer and resolution for current evidence and applicable authority. Source save time cannot supply a missing observation date. Fresh reads keep their permission binding and only matching structured company identities can retain a canonical index ID. A fresh same-model context checks every material final statement. The selected candidate is checked again inside the atomic save transaction, against the current brief, source access, model/configuration and review fingerprint.</td><td>One case supplier, unresolved evidence, questions and a recorded handoff to Qualification or Outreach. A worker wake happens after commit.</td></tr>
</tbody></table></div>
<h3>Controls that stay enforced</h3><p>Fixture work needs an injected offline loader; it cannot fall back to network access. Fixture robots caches and live caches are isolated. Every catalogue, robots, archive and current-page attempt has a receipt. Job, maintenance-window, request, byte, storage, monetary and time limits remain cumulative. Generated selection is read-only. Explicit job limits can only narrow the recipe. Waiting work does not block another ready job. Old live manual-archive jobs are fenced; retained offline parser fixtures remain historical. Scope and domain endings are hints, not service-area proof. Live operations remain disabled. Interrupted or uncertain work retains its reservation. Completion requires every admitted item to be inspected, even when the last request reaches the allowance. Failed or discarded work stays partial. Pause, stop, changed permissions, configuration or expired leases block late publication. Withdrawn work records a durable partial result and reason.</p>
<h3>Class methods used efficiently</h3><p>Focused collection, deduplication, keyword retrieval and evidence-linked model context are the baseline. Compact embeddings, rank fusion and reranking were compared on synthetic data. Those experiments do not establish live quality; no additional production model was promoted.</p>
<h3>Before live operations</h3><ol><li>Review source permissions, hub seeds, automatic recipe, public-site permission rules, useful content markers and actual collection costs for the Dubai pilot.</li><li>Label independent real cases and a supplier pool. Measure coverage, evidence quality, duplicate identities, freshness, authority errors and total operating cost.</li><li>Validate one runtime model through the shared Model Service, including structured output, review failures and usage accounting.</li><li>Restore a database backup, rehearse migrations and worker interruption, and verify authenticated roles, monitoring, budgets and operating ownership.</li><li>A Release Owner activates the reviewed configuration. Run a small supervised collection and sourcing pilot before widening coverage. Older automatically dated private evidence needs source-date confirmation. Supplier correspondence, commitments and purchases retain their separate gates and buyer authority.</li></ol>
<p>Historical proposals remain in versioned reference files and preserved review artifacts. The active implementation uses our owned index and controlled reader.</p></div></section>`;}

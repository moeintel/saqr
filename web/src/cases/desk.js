import { escapeHtml as escape } from "../comparisons/table.js";
import {
  caseBucket,
  currentTitle,
  date,
  decisionState,
  importantRequirements,
  label,
  nextAction,
  requirementText,
  statusBadge,
  workState,
} from "./presentation.js";

const FILTERS = ["All", "Needs you", "In progress", "Ready", "Waiting"];
const ORDER = ["Needs you", "Ready", "In progress", "Waiting", "Not started", "Stopped"];

export function orderedCases(cases, filter = "All") {
  return [...cases]
    .filter((item) => filter === "All" || caseBucket(item) === filter)
    .sort((a, b) => {
      const bucket = ORDER.indexOf(caseBucket(a)) - ORDER.indexOf(caseBucket(b));
      return bucket || new Date(b.updated_at) - new Date(a.updated_at);
    });
}

export function renderSourcingDesk(cases, filter = "All", loadError = null) {
  const rows = orderedCases(cases, filter);
  const counts = Object.fromEntries(
    FILTERS.map((name) => [
      name,
      name === "All" ? cases.length : cases.filter((item) => caseBucket(item) === name).length,
    ]),
  );
  const focus = counts["Needs you"]
    ? `${counts["Needs you"]} ${counts["Needs you"] === 1 ? "case needs" : "cases need"} your judgment`
    : counts.Ready
      ? `${counts.Ready} ${counts.Ready === 1 ? "case is" : "cases are"} ready for decision review`
      : cases.length
        ? "No buyer intervention is currently recorded"
        : "Start with a purchasing requirement";
  return `<header class="portfolio-cover">
      <div class="portfolio-masthead"><span class="portfolio-wordmark">Saqr</span><span>Autonomous sourcing intelligence</span><span>Buyer operating portfolio · current state only</span></div>
      <div class="portfolio-cover-copy"><div><span class="eyebrow">BUYER WORKSPACE / 01</span><h1>Sourcing portfolio.</h1><div class="portfolio-cover-actions"><button class="button portfolio-action" data-action="new-request" type="button">New sourcing request <span aria-hidden="true">↗</span></button><a class="button portfolio-action" href="#portfolio-register">Review attention queue <span aria-hidden="true">↓</span></a></div></div><div class="portfolio-cover-summary"><span>Current commercial position</span><strong>${escape(focus)}</strong><p>One durable case keeps the request, supplier evidence, revised terms and buyer decision together.</p></div></div>
      <span class="portfolio-edge-copy" aria-hidden="true">Evidence · supplier state · unresolved conditions · next permitted action</span>
    </header>
    <section class="portfolio-publication" aria-label="Current sourcing portfolio">
      <div class="portfolio-sheet-underlay" aria-hidden="true"></div>
      <div class="portfolio-sheet">
        <header class="portfolio-index"><div><span class="eyebrow">CURRENT POSITION</span><strong>${escape(focus)}</strong><p>Ordered by required buyer judgment, then recorded commercial state.</p></div><dl><div><dt>Open</dt><dd>${cases.filter((item) => item.status !== "stopped").length}</dd></div><div><dt>Needs you</dt><dd>${counts["Needs you"]}</dd></div><div><dt>Decision ready</dt><dd>${counts.Ready}</dd></div><div><dt>Waiting</dt><dd>${counts.Waiting}</dd></div></dl></header>
        <nav class="desk-filters portfolio-filters" aria-label="Case filters">${FILTERS.map((name) => `<button type="button" data-filter="${name}" aria-pressed="${String(filter === name)}">${name}<span>${counts[name]}</span></button>`).join("")}</nav>
        ${loadError ? `<div class="desk-load-error" role="alert"><strong>Cases could not be refreshed.</strong><p>${escape(loadError)}</p><button class="text-button" data-action="retry-cases" type="button">Retry loading</button></div>` : ""}
        ${rows.length ? `<div id="portfolio-register" class="desk-list portfolio-register" aria-live="polite"><div class="desk-list-head" aria-hidden="true"><span>No.</span><span>Case / current request</span><span>Recorded state</span><span>Unresolved condition / next action</span><span>Open</span></div>${rows.map(renderCaseRow).join("")}</div>` : `<div class="desk-empty"><h2>${cases.length ? "No cases match this filter." : "Start with the purchasing need."}</h2><p>${cases.length ? "Choose another working state." : "One durable case will hold the brief, supplier evidence, quotations and commercial decision."}</p>${cases.length ? "" : '<button class="button button-secondary" data-action="load-demo" type="button">Explore a labelled development replay</button>'}</div>`}
        <footer class="portfolio-foot"><span>SAQR / SOURCING PORTFOLIO</span><p>Order comes from recorded buyer needs and case state. Saqr does not invent a savings score, confidence score or unread count.</p><span>Commercial authority remains with the buyer.</span></footer>
      </div>
    </section>`;
}

function renderCaseRow(item, index) {
  const bucket = caseBucket(item);
  const work = workState(item);
  const decision = decisionState(item);
  const action = nextAction(item);
  const requirements = importantRequirements(item, 3);
  const latest = item.latest_activity;
  const route = action.view || "desk";
  return `<article class="desk-row portfolio-row" data-bucket="${escape(bucket)}"><span class="portfolio-row-number">${String(index + 1).padStart(2, "0")}</span><div class="desk-case"><div class="desk-case-meta"><span>${escape(label(item.category))}</span><span>${escape(item.jurisdiction)}</span><span>REQ v${item.active_requirement_version}</span></div><button type="button" data-case="${item.id}" data-view="desk"><strong>${escape(currentTitle(item))}</strong></button><div class="desk-requirements">${requirements.length ? requirements.map((requirement) => `<span>${escape(requirementText(requirement))}</span>`).join("") : "<span>Structured requirements not recorded</span>"}</div></div><div class="desk-states"><div><span class="desk-cell-label">Work</span>${statusBadge(work.label, work.tone)}</div><div><span class="desk-cell-label">Decision</span>${statusBadge(decision.label, decision.tone)}</div></div><div class="desk-reason"><span class="desk-cell-label">${bucket === "Needs you" ? "Buyer decision required" : "Current commercial position"}</span><strong>${escape(action.title)}</strong><span>${escape(action.reason)}</span>${latest ? `<small>${escape(label(latest.event_type))} · ${date(latest.created_at)}</small>` : "<small>No activity record</small>"}</div><button class="desk-open" type="button" data-case="${item.id}" data-view="${escape(route)}"><span>${escape(action.label)}</span><b aria-hidden="true">↗</b></button></article>`;
}

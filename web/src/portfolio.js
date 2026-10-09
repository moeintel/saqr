import { buyerPlanningText, escapeHtml as e } from "./comparisons/table.js?v=20261009-integration-repairs";

const titles = {
  cases: ["CASE COMMAND", "All sourcing cases", "Attention, stage and commercial readiness across the recorded portfolio."],
  suppliers: ["SUPPLIER FIELD", "Supplier records in context", "Qualification, current quotation and unresolved replies stay tied to the sourcing case."],
  quotations: ["COMMERCIAL INBOX", "Quotations and supplier replies", "Review changing terms without losing the original message, revision or request context."],
  knowledge: ["EVIDENCE & KNOWLEDGE", "Permitted sourcing knowledge", "Reusable observations retain their source, scope, age and recheck requirement."],
};

export function portfolioContentFingerprint(value) {
  return JSON.stringify(value, (key, item) => ["as_of", "next_cursor"].includes(key) ? undefined : item);
}

const dateTime = (value) => {
  if (!value) return "Not recorded";
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime())
    ? "Recorded time unavailable"
    : new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(parsed);
};

function stateLabel(item) {
  return item.execution?.label || item.execution?.state?.replaceAll("_", " ") || "Not started";
}

function environmentBar(summary, error) {
  const age = summary?.as_of ? `Recorded ${dateTime(summary.as_of)}` : "Recorded time unavailable";
  const stale = summary?.as_of && Date.now() - new Date(summary.as_of).getTime() > 10_000;
  const label = error || stale ? "LAST RECORDED SNAPSHOT" : "RECORDED CASE STATE";
  const detail = error ? `${e(error)} Saved data remains visible where available.` : `${e(age)} · ${summary?.data_class === "fixture" ? "Labelled fixture" : "Recorded workspace"}${stale ? " · refresh age exceeds 10 seconds" : ""}`;
  return `<div class="portfolio-status" role="status" data-error="${String(Boolean(error || stale))}"><span>${label}</span><p>${detail}</p>${error ? '<button type="button" data-action="portfolio-retry">Retry recorded reads</button>' : ""}</div>`;
}

function selected(value, current) {
  return value === current ? " selected" : "";
}

function portfolioFilters(options) {
  return `<form class="portfolio-filters" aria-label="Portfolio filters">
    <label>Data<select name="data_class"><option value="recorded"${selected("recorded", options.dataClass)}>Recorded records</option><option value="fixture"${selected("fixture", options.dataClass)}>Labelled fixture</option></select></label>
    <label>Region<select name="region"><option value=""${selected("", options.region)}>All regions</option><option value="abu_dhabi"${selected("abu_dhabi", options.region)}>Abu Dhabi</option><option value="dubai"${selected("dubai", options.region)}>Dubai</option><option value="sharjah"${selected("sharjah", options.region)}>Sharjah</option><option value="ajman"${selected("ajman", options.region)}>Ajman</option><option value="umm_al_quwain"${selected("umm_al_quwain", options.region)}>Umm Al Quwain</option><option value="ras_al_khaimah"${selected("ras_al_khaimah", options.region)}>Ras Al Khaimah</option><option value="fujairah"${selected("fujairah", options.region)}>Fujairah</option></select></label>
    <label>Stage<select name="stage"><option value=""${selected("", options.stage)}>All stages</option><option value="brief"${selected("brief", options.stage)}>Brief</option><option value="research"${selected("research", options.stage)}>Research</option><option value="qualification"${selected("qualification", options.stage)}>Qualification</option><option value="outreach"${selected("outreach", options.stage)}>Outreach &amp; negotiation</option><option value="comparison"${selected("comparison", options.stage)}>Comparison</option></select></label>
    <label>State<select name="state"><option value=""${selected("", options.state)}>All states</option><option value="needs_buyer"${selected("needs_buyer", options.state)}>Needs buyer</option><option value="running"${selected("running", options.state)}>Case processing</option><option value="queued"${selected("queued", options.state)}>Queued</option><option value="waiting"${selected("waiting", options.state)}>Waiting</option><option value="blocked"${selected("blocked", options.state)}>Blocked</option><option value="ready"${selected("ready", options.state)}>Decision ready</option><option value="recorded"${selected("recorded", options.state)}>Recorded</option><option value="not_started"${selected("not_started", options.state)}>Not started</option><option value="stopped"${selected("stopped", options.state)}>Stopped</option></select></label>
  </form>`;
}

function compactCounts(summary, data, page) {
  const counts = summary?.counts || {};
  const pageCounts = data?.counts || {};
  const values = page === "cases"
    ? [["Cases", counts.cases], ["Processing", counts.processing_cases], ["Needs buyer", counts.needs_buyer_cases], ["Unmapped", counts.unmapped_cases]]
    : page === "suppliers"
      ? [["Supplier records", pageCounts.supplier_records], ["Cases", counts.cases], ["Needs buyer", counts.needs_buyer_cases], ["Current quotations", counts.current_quotations]]
      : page === "quotations"
        ? [["Current quotations", pageCounts.quotations], ["Replies to review", pageCounts.replies_needing_review], ["Cases", counts.cases], ["Supplier records", counts.supplier_records]]
        : [["Permitted observations", pageCounts.permitted_observations], ["Cases", counts.cases], ["Supplier records", counts.supplier_records], ["Unmapped", counts.unmapped_cases]];
  return `<dl class="portfolio-counts">${values.map(([label, value]) => `<div><dt>${e(label)}</dt><dd>${value ?? "—"}</dd></div>`).join("")}</dl>`;
}

function caseRows(items) {
  return items.map((item) => {
    const attention = item.buyer_attention?.needs_buyer;
    const action = item.latest_decision_package?.is_stale
      ? "Refresh commercial comparison"
      : item.buyer_attention?.reason || item.run?.reason || (item.latest_decision_package ? "Review decision package" : "Open sourcing case");
    return `<button class="portfolio-row case-portfolio-row" type="button" data-case="${e(item.id)}" data-view="desk">
      <span class="portfolio-state-mark" data-tone="${attention ? "attention" : item.execution?.case_processing ? "processing" : "recorded"}" aria-hidden="true"></span>
      <span><small>${e(item.location?.label || "Location unresolved")} · ${e(item.category)}</small><strong>${e(item.title)}</strong><em>${e(action)}</em></span>
      <span><small>Workflow</small><strong>${e(stateLabel(item))}</strong><em>${item.supplier_count} supplier ${item.supplier_count === 1 ? "record" : "records"}</em></span>
      <span><small>Evidence state</small><strong>${item.latest_decision_package ? (item.latest_decision_package.is_stale ? "Comparison stale" : "Decision package current") : "No decision package"}</strong><em>${item.replies_needing_review || 0} replies need review</em></span>
      <i aria-hidden="true">→</i>
    </button>`;
  }).join("");
}

function supplierRows(items) {
  return items.map((item) => {
    const quote = item.latest_quotation;
    return `<button class="portfolio-row supplier-portfolio-row" type="button" data-case="${e(item.case_id)}" data-view="suppliers" data-supplier="${e(item.id)}">
      <span class="portfolio-state-mark" data-tone="${item.pending_replies ? "attention" : "recorded"}" aria-hidden="true"></span>
      <span><small>${e(item.case_title)}</small><strong>${e(item.name)}</strong><em>${e(item.website || "Website not recorded")}</em></span>
      <span><small>Case qualification</small><strong>${e(String(item.qualification_status || "not assessed").replaceAll("_", " "))}</strong><em>Case-linked supplier record</em></span>
      <span><small>Latest quotation</small><strong>${quote ? `${e(quote.currency)} ${e(quote.commercial?.quoted_grand_total ?? quote.unit_price ?? "terms captured")}${quote.commercial ? ({before_tax:" · before tax",including_tax:" · includes tax",unknown:" · tax basis unconfirmed"}[quote.commercial.quoted_total_basis || "unknown"]) : ""}` : "No quotation captured"}</strong>${buyerPlanningText(quote) ? `<em class="buyer-planning-context">${e(buyerPlanningText(quote))}</em>` : ""}<em>${item.pending_replies} ${item.pending_replies === 1 ? "reply" : "replies"} need review</em></span>
      <i aria-hidden="true">→</i>
    </button>`;
  }).join("");
}

function quotationRows(items) {
  return items.map((item) => {
    const reply = item.item_type === "raw_reply";
    const conditions = reply
      ? item.subject
      : [item.lead_time_days != null ? `${item.lead_time_days} days` : null, item.minimum_order_quantity != null ? `MOQ ${item.minimum_order_quantity}` : null].filter(Boolean).join(" · ") || "No delivery conditions captured";
    return `<button class="portfolio-row quotation-portfolio-row" type="button" data-case="${e(item.case_id)}" data-view="${reply ? "suppliers" : "decision"}" ${item.supplier_id ? `data-supplier="${e(item.supplier_id)}"` : ""}>
      <span class="portfolio-state-mark" data-tone="${reply ? "attention" : "recorded"}" aria-hidden="true"></span>
      <span><small>${reply ? "SUPPLIER REPLY" : `QUOTATION · REVISION ${item.revision}`}</small><strong>${e(item.supplier_name)}</strong><em>${e(item.case_title)}</em></span>
      <span><small>Commercial terms</small><strong>${reply ? "Review required" : `${e(item.currency)} ${e(item.commercial?.quoted_grand_total ?? item.unit_price ?? "price not supplied")}${item.commercial ? ({before_tax:" · before tax",including_tax:" · includes tax",unknown:" · tax basis unconfirmed"}[item.commercial.quoted_total_basis || "unknown"]) : ""}`}</strong>${buyerPlanningText(item) ? `<em class="buyer-planning-context">${e(buyerPlanningText(item))}</em>` : ""}<em>${e(conditions)}</em></span>
      <span><small>Recorded</small><strong>${e(dateTime(item.sort_time || item.created_at))}</strong><em>${reply ? "Original message retained" : item.valid_until ? `Valid until ${e(item.valid_until)}` : "Validity not supplied"}</em></span>
      <i aria-hidden="true">→</i>
    </button>`;
  }).join("");
}

function knowledgeRows(items) {
  return items.map((item) => `<button class="portfolio-row knowledge-portfolio-row" type="button" data-case="${e(item.case_id)}" data-view="evidence" data-evidence="${e(item.id)}">
    <span class="portfolio-state-mark" data-tone="${item.freshness_warning ? "warning" : "recorded"}" aria-hidden="true"></span>
    <span><small>${e(item.category)} · ${e(item.jurisdiction)}</small><strong>${e(item.claim_key.replaceAll("_", " "))}</strong><em>${e(item.supplier_name || item.case_title)}</em></span>
    <span><small>Source</small><strong>${e(item.source_label)}</strong><em>${e(item.evidence_status.replaceAll("_", " "))} · ${e(item.confidentiality)}</em></span>
    <span><small>Freshness</small><strong>${e(dateTime(item.observed_at))}</strong><em>${e(item.freshness_warning || `Valid until ${item.valid_until}`)}</em></span>
    <i aria-hidden="true">→</i>
  </button>`).join("");
}

function searchResults(search) {
  if (!search) return "";
  const groups = Object.entries(search.groups).filter(([, items]) => items.length);
  if (!groups.length) return `<section class="portfolio-search-results"><header><span class="eyebrow">SAVED-RECORD SEARCH</span><h2>No recorded result</h2></header><p>No saved case, supplier, quotation or permitted observation matches “${e(search.query)}”. External market discovery was not run.</p></section>`;
  return `<section class="portfolio-search-results"><header><div><span class="eyebrow">SAVED-RECORD SEARCH</span><h2>Results for “${e(search.query)}”</h2></div><small>Deterministic local search · no model call</small></header>${groups.map(([group, items]) => `<div class="portfolio-search-group"><h3>${e(group)} · ${search.totals[group]}</h3>${items.slice(0, 5).map((item) => {
    const context = item.case_title || item.category || item.execution?.label || "Recorded sourcing item";
    return `<button type="button" data-case="${e(item.case_id || item.id)}" data-view="${e(item.destination?.view || "desk")}" ${item.destination?.supplier_id ? `data-supplier="${e(item.destination.supplier_id)}"` : ""}><strong>${e(item.title || item.name || item.supplier_name || item.claim_key || item.id)}</strong><span>${e([context, item.snippet].filter(Boolean).join(" · "))}</span></button>`;
  }).join("")}</div>`).join("")}</section>`;
}

export function renderPortfolioWorkspace(page, payload, options = {}) {
  const [kicker, title, description] = titles[page] || titles.cases;
  const summary = payload?.summary;
  const data = page === "cases" ? (payload?.data || summary) : payload?.data;
  const items = data?.items || [];
  const rows = page === "cases" ? caseRows(items)
    : page === "suppliers" ? supplierRows(items)
      : page === "quotations" ? quotationRows(items) : knowledgeRows(items);
  return `<div class="portfolio-workspace" data-page="${e(page)}">
    <header class="portfolio-hero"><div><span class="eyebrow">${e(kicker)}</span><h1>${e(title)}</h1><p>${e(description)}</p></div>
      <form class="portfolio-search" role="search"><label for="portfolio-search-input">Search saved sourcing records</label><div><input id="portfolio-search-input" name="q" type="search" minlength="2" maxlength="200" value="${e(options.query || "")}" placeholder="Case, supplier, quotation or evidence"><button type="submit">Search</button></div><small>Searches saved records only. Market discovery remains a controlled case action.</small></form>
    </header>
    ${environmentBar(summary, options.error)}
    ${portfolioFilters(options)}
    ${searchResults(payload?.search)}
    ${compactCounts(summary, data, page)}
    <section class="portfolio-list"><header><div><span class="eyebrow">${summary?.data_class === "fixture" ? "LABELLED FIXTURE" : "RECORDED WORKSPACE"}</span><h2>${data?.total ?? 0} matching ${page === "knowledge" ? "observations" : page}</h2></div><span>Updated ${e(dateTime(data?.as_of))}</span></header>
      ${rows || `<div class="portfolio-empty"><h3>No recorded ${e(page)} match this view.</h3><p>Change the search or open a sourcing case. Missing data is not replaced with demo content.</p></div>`}
      ${options.pageNotice ? `<p class="portfolio-page-notice" role="status">${e(options.pageNotice)}</p>` : ""}
      ${data?.next_cursor ? `<div class="portfolio-pagination"><span>${items.length} of ${data.total} records shown</span><button type="button" data-action="portfolio-more">Load next 50</button></div>` : ""}
    </section>
  </div>`;
}

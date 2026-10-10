import { escapeHtml as e } from "../comparisons/table.js?v=20261009-integration-repairs";

export const AGENTS = [
  { stage: "brief", name: "Sourcing Brief Agent", job: "Turn your brief into proposed requirements and identify missing buyer decisions.", documents: "Briefs, specifications and scope documents" },
  { stage: "research", name: "Market Research Agent", job: "Find supplier candidates, show the search terms and sources, and keep what needs checking visible.", documents: "Supplier profiles, catalogues and research evidence" },
  { stage: "qualification", name: "Qualification Agent", job: "Check supplier evidence against the current mandatory requirements.", documents: "Certificates, credentials and capability evidence" },
  { stage: "outreach", name: "Outreach & Negotiation Agent", job: "Interpret correspondence and propose clarification or negotiation questions.", documents: "Supplier replies, RFQs and statements of work" },
  { stage: "comparison", name: "Commercial Intelligence Agent", job: "Read the offer, check its arithmetic and conditions, and identify questions before a commercial decision.", documents: "Commercial offers, price schedules and revised quotations" },
];

const amount = (value, currency) => value == null ? "Unknown" : `${Number(value).toLocaleString("en-AE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${e(currency || "currency unknown")}`;
const list = (items) => items?.length ? `<ul>${items.map((text) => `<li>${e(text)}</li>`).join("")}</ul>` : "<p>No items recorded.</p>";
const source = (analysis, location) => location ? `<button class="text-button" type="button" data-analysis-source="${e(analysis.id)}" data-source-page="${location.page}" data-source-excerpt="${e(location.excerpt)}">Source · page ${location.page} ↗</button>` : "";

export function renderAgentLauncher(cases, stage) {
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent) return "";
  const usable = cases.filter((item) => item.status !== "stopped" && item.data_label !== "illustrative_scenario");
  return `<section class="agent-launcher"><div><span class="eyebrow">USE A SPECIALIST DIRECTLY</span><h3>${e(agent.name)}</h3><p>${e(agent.job)}</p></div>${usable.length ? `<form id="agent-launch-form" data-agent="${stage}"><label>Continue a saved case<select name="case_id" required>${usable.map((item) => `<option value="${e(item.id)}">${e(item.title)}${item.data_label === "development_fixture" ? " · development replay" : ""}</option>`).join("")}</select></label><button class="button button-primary" type="submit">Open agent workspace →</button></form>` : '<p>No active cases yet. Start a task below.</p>'}<details class="agent-direct-start" ${usable.length?'':'open'}><summary>Start a new task with this agent</summary><form id="agent-direct-form" data-agent="${stage}" class="agent-form"><div class="agent-fields"><label>Task name${stage==='research'?' · optional':''}<input name="title" ${stage==='research'?'':'required'} minlength="3" maxlength="180" placeholder="A short name for this work"></label><label>Delivery area · if known<input name="jurisdiction" maxlength="120" placeholder="Leave empty if it does not affect this task"></label></div><label>${stage==='research'?'What do you want to research?':'What do you need help with?'}<textarea name="description" required minlength="10" maxlength="4000" rows="2" placeholder="${stage==='research'?'For example: two photographers for five hours each':''}"></textarea></label>${stage==='research'?'<p class="small-note">Start with what you know. Saqr can ask a short follow-up before searching; date and budget can remain open.</p>':''}<p class="small-note">Creates one saved case with an exploratory brief. You can use this specialist now and confirm purchasing requirements when needed.</p><button type="submit" class="button button-secondary">Start with ${e(agent.name)}</button><p class="form-error" role="alert" hidden></p></form></details></section>`;
}

export function renderAgentHeader(data, stage) {
  const agent=AGENTS.find(item=>item.stage===stage);
  const titles={brief:'Turn the need into a clear brief.',research:'Supplier options, with evidence.',qualification:'Check suppliers against the brief.',outreach:'Prepare the right supplier request.',comparison:'Understand the offer and its questions.'};
  const requirements=(data.requirements?.requirements||[]).slice(0,4);
  return `<nav class="agent-workspace-nav" aria-label="Choose an agent">${AGENTS.map(item=>`<button type="button" data-view="agent-${item.stage}" aria-current="${stage===item.stage?'page':'false'}">${e(item.name)}</button>`).join('')}</nav><div class="agent-heading"><span class="eyebrow">${e(agent.name)}</span><h2 id="agent-heading" tabindex="-1">${titles[stage]}</h2><p>${e(agent.job)}</p></div><div class="agent-brief-strip"><span>${requirements.length?requirements.map(item=>`${e(item.label)}: ${e(typeof item.value==='object'?JSON.stringify(item.value):item.value)}`).join(' · '):'Exploratory task · purchasing requirements not confirmed'}</span><button type="button" class="text-button" data-view="agent-brief">${stage==='brief'?'Review this brief':'Review brief →'}</button></div>`;
}

export function renderAgentWorkspace(data, stage, supplierId) {
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent || stage !== "comparison") return "";
  const needsSupplier = true;
  const analyses = (data.agent_analyses || []).filter((item) => item.agent === stage);
  const stopped = data.status === "stopped";
  return `<div class="content-limit agent-workspace agent-comparison">${renderAgentHeader(data, stage)}<div class="agent-grid commercial-grid"><div class="agent-main">
  <form id="agent-document-form" class="agent-document-form editor-section" data-agent="${stage}"><h3>Choose an offer to review</h3><p>${e(agent.documents)}. The document stays attached to this case.</p>
  <label>Supplier${needsSupplier ? " · required" : " · optional"}<select name="supplier_id" ${needsSupplier ? "required" : ""}><option value="">${needsSupplier ? "Choose a supplier" : "Buyer or general case document"}</option>${data.suppliers.map((item) => `<option value="${e(item.id)}" ${item.id === supplierId ? "selected" : ""}>${e(item.name)}</option>`).join("")}<option value="new">Add a supplier</option></select></label>
  <label data-new-supplier hidden>New supplier name<input name="new_supplier_name" maxlength="180"></label>
  <label>Upload a document<input type="file" name="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.md,.json"></label>
  <label>Or use an existing document<select name="document_id"><option value="">Choose a saved document</option>${(data.documents || []).map((item) => `<option value="${e(item.id)}" data-owner="${e(item.supplier_id||'')}" ${item.supplier_id && item.supplier_id!==supplierId?'disabled':''}>${e(item.filename)}${item.supplier_id ? ` · ${e(data.suppliers.find((s) => s.id === item.supplier_id)?.name || "supplier document")}` : ""}</option>`).join("")}</select></label>
  <p class="small-note">PDF, DOCX, XLSX, CSV or text · maximum 25 MB. Scanned pages need readable text. Workbook formulas use their saved values.</p>
  <label>What should the agent pay attention to?<textarea name="instruction" maxlength="4000" rows="2" placeholder="Optional: explain the context or a point to check"></textarea></label>
  <button class="button button-primary" type="submit" ${stopped ? "disabled" : ""}>Review offer</button><p class="form-error" role="alert" hidden></p><p class="agent-upload-status" aria-live="polite"></p></form></div>
  <section class="agent-results agent-main"><h3>Offer review and sources</h3>${analyses.length ? analyses.map((analysis) => renderAnalysis(analysis, stopped)).join("") : '<p>Choose an offer to start. Language analysis uses the configured Model Service. Commercial tables can also use the labelled table reader.</p>'}</section>
  </div><p class="small-note">An offer assessment keeps open questions visible. The buyer retains the purchase decision.</p>
  <button class="text-button" type="button" data-view="desk">Open confirmed brief →</button> <button class="text-button" type="button" data-view="suppliers">Open supplier records →</button> <button class="text-button" type="button" data-view="evidence">Open evidence →</button></div>`;
}

function renderAnalysis(analysis, stopped) {
  const historical = analysis.status !== "recorded" && analysis.is_stale;
  return `<article class="agent-analysis editor-section"><div class="section-heading"><h4>${analysis.status === "recorded" ? "Recorded quotation" : historical ? "Historical proposal · case changed" : "Review proposal"}</h4><small>${e(analysis.created_at)}</small></div><p class="small-note">${e(analysis.model?.provider === "deterministic_table_extraction" ? "Table extraction · review required" : analysis.model?.display_name || analysis.model?.label || analysis.model?.model_id || analysis.model?.model || analysis.model?.provider || "Model attribution unavailable")}</p>${analysis.model?.fact_method === "explicit_table" ? `<p class="small-note">Service rows and supplier conditions are copied from the document. ${analysis.model.provider === "deterministic_table_extraction" ? "Model review is unavailable; review the retained facts and questions." : "The model supplies commercial questions; code checks the figures."}</p>` : ""}<button class="text-button" type="button" data-document="${e(analysis.document_id)}">Open original document text ↗</button>
  ${analysis.body.offer ? renderOffer(analysis, stopped || historical) : `<p>${e(analysis.body.summary)}</p><h4>Source-linked observations</h4>${(analysis.body.facts || []).map((fact) => `<p><strong>${e(fact.label)}:</strong> ${e(fact.value)} ${source(analysis, fact.source)}</p>`).join("")}<h4>Questions to resolve</h4>${list(analysis.body.questions)}`}</article>`;
}

function renderOffer(analysis, disabled) {
  const { offer, assessment } = analysis.body;
  const assumptions = offer.buyer_assumptions;
  const currency = assessment.currency;
  const saved = analysis.status === "recorded";
  return `<p><strong>Supplier stated in document:</strong> ${e(offer.supplier_name || "Unknown")} · <strong>Supplier currency:</strong> ${e(offer.currency || "Unstated")}</p>
  <dl class="brief-facts"><div><dt>Recalculated subtotal</dt><dd>${amount(assessment.known_subtotal, currency)}</dd></div><div><dt>Before additional tax</dt><dd>${amount(assessment.before_tax, currency)}</dd></div><div><dt>Conditional total</dt><dd>${amount(assessment.conditional_total, currency)}</dd></div><div><dt>Proposed action</dt><dd>${e(assessment.commercial_action)} · buyer decides</dd></div></dl>
  <p class="small-note">Quoted total: ${e({before_tax:"before tax",including_tax:"includes tax",unknown:"tax basis unconfirmed"}[offer.quoted_total_basis || "unknown"])}. A conditional total depends on the recorded tax base and charging basis. Open issues prevent automatic comparison.</p>
  <form class="record-offer-form" data-analysis="${e(analysis.id)}"><details class="offer-lines"><summary>Review ${offer.lines.length} service lines and included components</summary><p>Review the charging basis. Supplier quantities, prices and conditions must match the uploaded document; changed supplier facts need a revised document.</p><div class="table-wrap"><table class="record-table"><thead><tr><th>Category / service</th><th>Quantity</th><th>Duration</th><th>Charging basis</th><th>Rate</th><th>Quoted total</th><th>Check / source</th></tr></thead><tbody>${assessment.lines.map((line) => `<tr data-offer-line="${e(line.id)}"><td>${e(line.category)}<br><strong>${e(line.description)}</strong>${line.parent_id ? "<small>Included component · no separate price</small>" : ""}</td>${["quantity", "duration"].map((field) => `<td><input aria-label="${field} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td><select aria-label="Charging basis for ${e(line.description)}" data-offer-field="rate_basis" ${line.parent_id || disabled || saved ? "disabled" : ""}>${["fixed", "quantity", "quantity_duration", "component", "unknown"].map((basis) => `<option value="${basis}" ${basis === line.rate_basis ? "selected" : ""}>${{ fixed: "Fixed amount", quantity: "Quantity × rate", quantity_duration: "Quantity × duration × rate", component: "Included component", unknown: "Unresolved" }[basis]}</option>`).join("")}</select></td>${["unit_rate", "quoted_total"].map((field) => `<td><input aria-label="${field === "unit_rate" ? "Rate" : "Quoted total"} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td>${e(line.formula || line.state)}<br>${line.calculated_total == null ? "" : amount(line.calculated_total, currency)}<br>${source(analysis, line.source)}</td></tr>`).join("")}</tbody></table></div></details>
  <h4>Fees, discounts and tax</h4>${assessment.charges.map((charge) => `<p><strong>${e(charge.description)}:</strong> ${charge.percent != null ? `${e(charge.percent)}% · ${e(charge.base.replaceAll("_", " "))} · ${e(charge.base_status)}` : amount(charge.amount, currency)} → ${amount(charge.calculated_amount, currency)} ${source(analysis, charge.source)}</p>`).join("") || "<p>No charges extracted; confirm completeness.</p>"}
  <details><summary>Commercial conditions</summary>${offer.conditions.map((condition) => `<p>${e(condition.text)} ${source(analysis, condition.source)}</p>`).join("") || "<p>No conditions extracted; confirm completeness.</p>"}</details>
  <h4>Questions and flags</h4>${list(assessment.questions)}<p><strong>Benchmark:</strong> ${e(assessment.benchmark_status)}</p>${assessment.benchmarks.map((item) => `<p>Line ${e(item.line_id)}: ${e(item.difference_percent)}% rate difference. ${e(item.outcome)} <button type="button" class="text-button" data-evidence="${e(item.evidence_id)}">Benchmark source ↗</button></p>`).join("")}
  <fieldset ${disabled || saved ? "disabled" : ""}><legend>Your planning assumptions</legend><p class="small-note">Use these when planning. They stay separate from supplier statements and require supplier confirmation.</p><label>Assumed currency<input name="assumed_currency" aria-label="Assumed currency" maxlength="3" pattern="[A-Za-z]{3}" placeholder="e.g. AED" value="${e(assumptions?.currency || "")}"></label><label>Planned delivery date<input name="assumed_delivery_date" aria-label="Planned delivery date" type="date" value="${e(assumptions?.delivery_date || "")}"></label>${assumptions ? `<p>Buyer assumes: ${e(assumptions.currency || "Currency not set")} · delivery ${e(assumptions.delivery_date || "Date not set")}.</p><p>Buyer note: ${e(assumptions.note)}</p>` : ""}</fieldset>
  ${analysis.status === "recorded" ? '<p>Saved as a versioned quotation. Upload a revision or run a fresh analysis to record a new version.</p><button class="text-button" type="button" data-view="decision">Open commercial decision →</button>' : `<label>Review note<textarea name="review_note" minlength="3" maxlength="1000" required rows="2" placeholder="Confirm what you checked and which questions remain"></textarea></label><button class="button button-primary" type="submit" ${disabled ? "disabled" : ""}>Record reviewed quotation</button><p class="small-note">Recording preserves the source and unresolved questions. It does not approve the offer or send a supplier message. Edits are recalculated when recorded.</p><p class="form-error" role="alert" hidden></p>`}</form>`;
}

export function reviewedOffer(form, analysis) {
  const offer = structuredClone(analysis.body.offer);
  for (const row of form.querySelectorAll("[data-offer-line]")) {
    const line = offer.lines.find((item) => item.id === row.dataset.offerLine);
    for (const input of row.querySelectorAll("[data-offer-field]:not(:disabled)")) line[input.dataset.offerField] = input.value || null;
  }
  const currency = form.querySelector('[name="assumed_currency"]')?.value.trim().toUpperCase() || null;
  const deliveryDate = form.querySelector('[name="assumed_delivery_date"]')?.value || null;
  offer.buyer_assumptions = currency || deliveryDate ? {
    currency, delivery_date: deliveryDate, note: form.querySelector('[name="review_note"]').value.trim(),
  } : null;
  return offer;
}

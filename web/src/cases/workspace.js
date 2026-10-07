import {
  decisionIsStale,
  escapeHtml as e,
  renderComparison,
} from "../comparisons/table.js?v=20261006-7";
import { renderAssistant } from "../components/assistant-presence.js?v=20261006-7";
import { renderK2Field } from "../components/k2-action.js?v=20261006-7";
import { humanClaim } from "../components/source-inspector.js?v=20261006-7";
import { renderWorkflow } from "../components/workflow-view.js?v=20261006-7";
import {
  currentTitle,
  date,
  decisionState,
  evidenceGroups,
  importantRequirements,
  label,
  latestQuotes,
  nextAction,
  previousQuote,
  requirement,
  requirementText,
  statusBadge,
  supplierFocus,
  valueText,
  workState,
} from "./presentation.js?v=20261006-7";

export { currentTitle, date, label, valueText } from "./presentation.js?v=20261006-7";

export function renderTab(caseData, tab, supplierId, options = {}) {
  const context = { caseData, options };
  if (tab === "suppliers") return renderSuppliers(caseData, supplierId) + companion(context, "Supplier wording");
  if (tab === "evidence") return renderEvidence(caseData) + companion(context, "Evidence summary");
  if (tab === "decision")
    return (
      renderComparison(caseData, options) +
      renderK2Field(caseData, {
        surface: "decision",
        title: "Decision explanation",
        text: caseData.latest_decision_package?.recommendation?.reason || "",
        hint: "Explain the current deterministic comparison. This wording cannot change its gates, amounts or ranking.",
      }) +
      companion(context, "Decision context")
    );
  return renderDesk(caseData, options);
}

function renderDesk(data, options) {
  const changed = requirementChange(data);
  return `${renderCapabilityLinks(data)}<div class="case-command-grid case-editorial-layout">
      <div class="case-operating-sheet">
      ${renderCurrentRequest(data)}
      ${renderWorkflow(data, { expanded: options.workflowExpanded, motion: options.motion })}
      <section class="supplier-position ${options.motion?.quote ? "observed-panel" : ""}"><div class="section-heading"><div><span class="eyebrow">CURRENT REQUEST</span><h2>Supplier position</h2></div><button class="text-button" type="button" data-view="suppliers">Open suppliers →</button></div>${renderSupplierPosition(data)}<p class="small-note">Mandatory conditions come first. A quoted amount is not comparable until its current scope and required terms are supported.</p></section>
      <div class="desk-lower"><section class="${options.motion?.inbound ? "observed-panel" : ""}"><div class="section-heading"><h2>Recorded changes</h2><button class="text-button" type="button" data-action="open-activity">View case record →</button></div><div class="change-list">${changed || quotationChanges(data) || '<p class="muted">No material revision is recorded yet.</p>'}</div></section></div>
      </div>
      ${renderBuyerStation(data, options)}
    </div>
    <details id="requirements-editor" class="editor-section"><summary>Current brief, original request and authority</summary><div class="section-heading"><div><h2>The current instruction</h2><p>Requirements v${data.active_requirement_version}</p></div>${statusBadge(workState(data).label, workState(data).tone)}</div><dl class="brief-facts">${(data.requirements?.requirements || []).map((item) => `<div><dt>${e(item.label)} <span>${item.mandatory ? "Mandatory" : "Preference"}</span></dt><dd>${e(valueText(item.value))}${item.unit ? ` ${e(item.unit)}` : ""}</dd></div>`).join("")}</dl>${renderQuestionForms(data)}${renderRequirements(data)}<h3>Original request and version history</h3><p>${e(data.description)}</p><div class="table-wrap"><table class="record-table"><thead><tr><th>Version</th><th>Reason</th><th>Created</th></tr></thead><tbody>${data.requirement_versions.map((version) => `<tr><td>v${version.version}</td><td>${e(version.correction_note || "Original extraction")}</td><td>${date(version.created_at)}</td></tr>`).join("")}</tbody></table></div><h3>Mandate and completion criteria</h3><p>No purchase authority. Allowed actions: ${e(data.mandate.allowed_actions.map(label).join(", "))}.</p><p>${data.mandate.max_follow_ups} follow-ups and ${data.mandate.max_negotiation_rounds} negotiation rounds per supplier. ${data.completion.minimum_comparable_quotes} comparable offers required.</p></details>
    <details class="editor-section"><summary>Brief narrative and K2 wording</summary>${renderK2Field(data, { surface: "brief", title: "Brief narrative", text: data.active_requirement_version > 1 ? `Current requirements (v${data.active_requirement_version}):\n${data.requirements.requirements.map((item) => `${item.label}: ${valueText(item.value)} ${item.unit || ""}`).join("\n")}` : data.description, hint: "Improve wording against current requirements. Structured facts change only in the correction form." })}</details>
    ${renderActivity(data)}`;
}

function renderCapabilityLinks(data) {
  const interventions = data.interventions || [];
  const knowledge = data.reusable_knowledge || [];
  const activity = data.activity || [];
  return `<nav class="case-capability-links" aria-label="Inspect case records">
    <button type="button" data-action="open-workflow"><strong>Agent work</strong><span>${e(label(data.run?.status || "No run recorded"))}</span><small>Inspect recorded stages →</small></button>
    <button type="button" data-action="open-acc"><strong>ACC interventions</strong><span>${interventions.length} recorded</span><small>${interventions[0] ? `Latest ${date(interventions[0].created_at)}` : "No intervention yet"} →</small></button>
    <button type="button" data-action="open-activity"><strong>Case activity &amp; recovery</strong><span>${activity.length} events</span><small>${activity[0] ? `Latest ${date(activity[0].created_at)}` : "No activity yet"} →</small></button>
    <button type="button" data-view="knowledge"><strong>Reusable knowledge</strong><span>${knowledge.length} permitted candidates</span><small>${knowledge[0] ? `Latest ${date(knowledge[0].observed_at)}` : "No candidates yet"} →</small></button>
  </nav>`;
}

function renderBuyerStation(data, options) {
  const action = nextAction(data);
  const work = workState(data);
  const decision = decisionState(data);
  const rows = data.latest_decision_package?.comparison || [];
  const comparable = data.latest_decision_package?.is_stale
    ? 0
    : rows.filter((row) => row.eligible).length;
  const unresolved = rows.reduce(
    (total, row) => total + (row.gates || []).filter((gate) => gate.status !== "pass").length,
    0,
  );
  const actionAttribute = action.view
    ? `data-view="${action.view}"`
    : `data-action="${action.action}"`;
  return `<aside class="buyer-station ${decision.key === "historical" || data.status === "stopped" ? "exception" : ""}" aria-label="Buyer station"><span class="eyebrow">BUYER STATION</span><h2>Your next commercial move</h2><div class="buyer-next"><strong>${e(action.title)}</strong><p>${e(action.reason)}</p><button class="button button-primary" type="button" ${actionAttribute} ${action.supplierId ? `data-supplier="${action.supplierId}"` : ""}>${e(action.label)} <span aria-hidden="true">→</span></button></div><dl class="buyer-state"><div><dt>Work</dt><dd>${statusBadge(work.label, work.tone)}</dd></div><div><dt>Decision</dt><dd>${statusBadge(decision.label, decision.tone)}</dd></div><div><dt>Comparable</dt><dd><strong>${comparable}</strong> current offers</dd></div><div><dt>Conditions</dt><dd><strong>${unresolved}</strong> unresolved</dd></div></dl><div class="buyer-companion">${renderAssistant(data, options.person, options.health, "Buyer station")}</div></aside>`;
}

function renderCurrentRequest(data) {
  const requirements = importantRequirements(data, data.requirements.requirements.length);
  const mandatoryCount = requirements.filter((item) => item.mandatory).length;
  const openQuestions = (data.questions || []).filter(
    (question) => question.status === "open" && !question.supplier_id,
  ).length;
  return `<section class="request-command" aria-label="Current sourcing request"><div class="request-command-heading"><div><span class="eyebrow">CURRENT INSTRUCTION · VERSION ${data.active_requirement_version}</span><h2>What the market must satisfy</h2><p>${mandatoryCount} mandatory ${mandatoryCount === 1 ? "condition" : "conditions"}${openQuestions ? ` · ${openQuestions} buyer ${openQuestions === 1 ? "question" : "questions"} unresolved` : " · no buyer question recorded"}</p></div><button class="text-button" type="button" data-view="requirements">Review brief and authority →</button></div><div class="request-facts">${requirements.length ? requirements.map((item) => `<div><span>${e(item.label)}</span><strong>${e(requirementText(item, { includeLabel: false }))}</strong><small>${item.mandatory ? "Mandatory" : "Preference"}</small></div>`).join("") : '<p class="muted">No structured requirement is recorded.</p>'}</div></section>`;
}

function renderSupplierPosition(data) {
  if (!data.suppliers.length)
    return '<div class="desk-empty compact"><p>No supplier candidates are recorded. Continue sourcing or add a permitted candidate.</p></div>';
  const quoteMap = latestQuotes(data);
  const comparison = new Map(
    (data.latest_decision_package?.comparison || []).map((row) => [row.supplier_id, row]),
  );
  const stale = decisionIsStale(data);
  return `<div class="table-wrap supplier-position-wrap" tabindex="0" role="region" aria-label="Supplier position; scroll horizontally on small screens"><table class="supplier-position-table"><thead><tr><th>Supplier / quotation</th><th>Current fit</th><th>Delivery</th><th class="number">Commercial amount</th><th>Evidence</th></tr></thead><tbody>${data.suppliers.map((supplier) => {
    const quote = quoteMap.get(supplier.id);
    const row = comparison.get(supplier.id);
    const failed = (row?.gates || []).filter((gate) => gate.status !== "pass");
    const fit = stale
      ? "Recheck against current request"
      : row?.eligible
        ? "Current mandatory terms supported"
        : failed[0]?.explanation || row?.unknowns?.[0] || "Current fit not established";
    const comparable = Boolean(row?.eligible && !stale);
    return `<tr><td><button type="button" class="supplier-link" data-open-supplier="${supplier.id}">${e(supplier.name)} ↗</button><small>${quote ? `Revision ${quote.revision} · ${quote.quantity ?? "quantity unknown"} units` : "No quotation recorded"}</small></td><td class="${comparable ? "supported" : "condition-text"}">${e(fit)}<small>${comparable ? "Comparable for the current request" : "Does not establish a current comparable offer"}</small></td><td>${quote?.lead_time_days == null ? "Unknown" : `${e(quote.lead_time_days)} days`}<small>${quote?.delivery_charge == null ? "Delivery charge not supplied" : `${e(quote.currency)} ${e(quote.delivery_charge)} delivery`}</small></td><td class="number">${comparable ? `<strong>${money(row.total, row.currency)}</strong><small>Supported comparable total</small>` : `<strong>Not comparable</strong>${row?.total != null ? `<small>Historical/conditional amount ${money(row.total, row.currency)}</small>` : ""}`}</td><td>${quote?.source_evidence_id ? `<button class="source-button" type="button" data-evidence="${quote.source_evidence_id}" aria-label="Inspect ${e(supplier.name)} quotation source">↗</button>` : '<span class="source-missing">Not linked</span>'}</td></tr>`;
  }).join("")}</tbody></table></div>`;
}

function renderSuppliers(data, selected) {
  const active = data.suppliers.find((supplier) => supplier.id === selected) || data.suppliers[0];
  const quotes = latestQuotes(data);
  const attention = data.suppliers.filter((supplier) => !["comparable"].includes(supplierFocus(data, supplier.id).key)).length;
  return `<div class="section-heading supplier-heading"><div><span class="eyebrow">SUPPLIER WORKBENCH</span><h2>Offers, conditions and correspondence</h2><p>Current commercial terms, unresolved conditions and supplier work in one place.</p></div><span class="small-badge">${data.suppliers.length} candidates</span></div>
    <div class="workbench-summary" aria-label="Supplier workbench summary"><span><strong>${data.suppliers.length}</strong> candidates</span><span><strong>${quotes.size}</strong> current quotations</span><span><strong>${attention}</strong> requiring review</span><span><strong>${data.evidence.length}</strong> source records</span></div>
    <details class="editor-section" ${data.suppliers.length ? "" : "open"}><summary>Add a supplier candidate</summary><form id="supplier-form" class="form-grid"><label>Supplier name<input name="name" required minlength="2"></label><label>Source website, if available<input name="website" type="url" placeholder="https://…"></label><p class="small-note">A candidate still needs evidence and qualification. Adding a record does not confirm suitability.</p><button type="submit" class="button button-primary" ${data.status === "stopped" ? "disabled" : ""}>Add candidate</button><p class="form-error" role="alert" hidden></p></form></details>
    ${active ? `<div class="supplier-workbench"><nav class="supplier-list" aria-label="Supplier candidates">${data.suppliers.map((supplier) => supplierListItem(data, supplier, active.id === supplier.id)).join("")}</nav><section id="supplier-detail" class="supplier-detail">${supplierDetail(data, active.id)}</section></div>` : '<p class="empty-note">No permitted search candidates are recorded yet. Add a supplier and its source, then continue the case.</p>'}`;
}

function supplierListItem(data, supplier, selected) {
  const quote = latestQuotes(data).get(supplier.id);
  const focus = supplierFocus(data, supplier.id);
  const price = quote?.unit_price == null ? "Price unknown" : `${quote.currency} ${quote.unit_price} / unit`;
  return `<button type="button" data-select-supplier="${supplier.id}" aria-current="${selected ? "page" : "false"}"><span class="supplier-list-top"><strong>${e(supplier.name)}</strong><i class="supplier-state ${e(focus.tone)}">${e(focus.label)}</i></span><span>${e(price)}</span><small>${quote ? `Quotation v${quote.revision} · ${quote.quantity ?? "quantity unknown"} units` : "No quotation recorded"}</small></button>`;
}

export function supplierDetail(data, id) {
  const supplier = data.suppliers.find((item) => item.id === id);
  const quotes = data.quotations
    .filter((quote) => quote.supplier_id === id)
    .sort((a, b) => Number(b.revision) - Number(a.revision));
  const latest = quotes[0];
  const prior = latest ? previousQuote(data, id, latest.revision) : null;
  const evidence = data.evidence.filter((item) => item.supplier_id === id);
  const messages = data.messages.filter((message) => message.supplier_id === id);
  const gates = data.latest_decision_package?.comparison.find((row) => row.supplier_id === id);
  const focus = supplierFocus(data, id);
  const gateCounts = (gates?.gates || []).reduce(
    (counts, gate) => ({ ...counts, [gate.status]: (counts[gate.status] || 0) + 1 }),
    { pass: 0, fail: 0, unknown: 0 },
  );
  const unresolved = gates
    ? [...new Set([...(gates.unknowns || []), ...(gates.gates || []).filter((gate) => gate.status !== "pass").map((gate) => gate.explanation)])]
    : ["Please confirm price, delivery charge, lead time, minimum order and quotation validity."];
  const rfq = `Please quote against the current requirements (v${data.active_requirement_version}):\n${data.requirements.requirements.map((item) => `${item.label}: ${valueText(item.value)} ${item.unit || ""} (${item.mandatory ? "mandatory" : "preference"})`).join("\n")}\nPlease state all conditions. No purchase commitment is made.`;
  const clarification = `Thank you for your quotation. Please confirm:\n${unresolved.map((item) => `- ${item}`).join("\n")}\nNo purchase commitment is made.`;
  return `<header class="supplier-command-head"><div><span class="eyebrow">SELECTED SUPPLIER</span><h2>${e(supplier.name)}</h2><p>${e(label(supplier.data_label))} · Thread owner: Outreach &amp; Negotiation Agent</p></div>${statusBadge(focus.label, focus.tone)}</header>
    <section class="supplier-focus ${e(focus.tone)}" aria-label="Next supplier action"><span class="eyebrow">WHAT MATTERS NOW</span><strong>${e(focus.title)}</strong><p>${e(focus.reason)}</p></section>
    ${latest ? `<section class="current-quote offer-sheet"><div class="offer-heading"><div><span class="eyebrow">CURRENT OFFER · REVISION ${latest.revision}</span><div class="offer-price"><strong>${latest.unit_price == null ? "Price unknown" : `${e(latest.currency)} ${e(latest.unit_price)}`}</strong>${latest.unit_price == null ? "" : "<span>per unit</span>"}</div></div><div class="offer-source"><span>Recorded ${date(latest.created_at)}</span>${latest.source_evidence_id ? `<button class="text-button" data-evidence="${latest.source_evidence_id}">Inspect source →</button>` : '<span class="source-warning">Source link not recorded</span>'}</div></div><dl class="quote-facts">${quoteFacts(latest)}</dl>${prior ? quoteDelta(latest, prior) : '<p class="small-note">This is the first recorded quotation revision.</p>'}</section>` : '<p class="empty-note">No quotation is recorded. The sourcing run can prepare a routine RFQ within the mandate.</p>'}
    ${gates ? `<section class="supplier-gates"><div class="condition-heading"><div><span class="eyebrow">CURRENT REQUEST</span><h3>Mandatory-condition ledger</h3></div><div class="condition-counts"><span class="pass">${gateCounts.pass} supported</span><span class="fail">${gateCounts.fail} failed</span><span class="unknown">${gateCounts.unknown} unknown</span></div></div>${gates.gates.map((gate) => `<div class="supplier-gate ${gate.status}"><span aria-hidden="true">${gate.status === "pass" ? "✓" : gate.status === "fail" ? "×" : "?"}</span><div><strong>${e(gate.label)}</strong><small>${e(gate.explanation)}</small></div>${gate.evidence_id ? `<button type="button" class="source-button" data-evidence="${gate.evidence_id}" aria-label="Inspect source for ${e(gate.label)}">↗</button>` : '<span class="source-missing">Not linked</span>'}</div>`).join("")}</section>` : ""}
    ${quotes.length > 1 ? `<details class="editor-section"><summary>Earlier quotation revisions · ${quotes.length - 1}</summary><div class="revision-stack">${quotes.slice(1).map((quote) => `<article class="revision"><div class="revision-head"><strong>Revision ${quote.revision}</strong><span>${date(quote.created_at)}</span></div><dl class="quote-facts">${quoteFacts(quote)}</dl>${quote.source_evidence_id ? `<button class="text-button" data-evidence="${quote.source_evidence_id}">Open supporting passage →</button>` : ""}</article>`).join("")}</div></details>` : ""}
    <details class="editor-section"><summary>Record a supplier reply or revised quotation</summary>${replyForm(id, data.status === "stopped")}</details>
    <details class="editor-section"><summary>Supplier assessment wording</summary>${renderK2Field(data, { surface: "assessment", supplierId: id, title: "Supplier assessment", text: `Current qualification: ${label(supplier.qualification_status)}. ${unresolved.join(" ")}`, hint: "Use supported claims and preserve unresolved conditions." })}</details>
    <details class="editor-section"><summary>RFQ wording</summary>${renderK2Field(data, { surface: "rfq", supplierId: id, title: "RFQ wording", text: rfq, hint: "Generate a draft for this supplier using the current brief." })}</details>
    <details class="editor-section"><summary>Clarification wording</summary>${renderK2Field(data, { surface: "clarification", supplierId: id, title: "Clarification wording", text: clarification, hint: "Ask for missing or conditional terms. Applying wording does not send it." })}</details>
    <section class="correspondence"><div class="section-heading"><div><h3>Supplier correspondence</h3><p>One controlled thread · local sandbox delivery only</p></div></div>${messages.length ? `<ol class="message-list">${messages.map((message) => `<li><div class="message-head"><strong>${e(message.subject)}</strong><span>${message.direction === "inbound" ? "Supplier reply" : "Saqr"} · ${e(label(message.status))} · ${date(message.created_at)}</span></div><pre>${e(message.body)}</pre>${message.direction === "inbound" && message.status === "needs_review" ? `<form class="message-review-form" data-message="${message.id}" data-supplier="${id}"><label>Review note<input name="note" required minlength="3" maxlength="1000" placeholder="What did you verify or leave unresolved?"></label><label class="checkbox-label"><input name="include_quote" type="checkbox"> Capture quotation terms from this reply</label><div class="quote-inputs form-grid" hidden>${quoteFields()}</div><p class="small-note">Check this exact reply. Captured terms will cite its original passage; empty fields stay unknown.</p><button type="submit" class="button button-secondary" ${data.status === "stopped" ? "disabled" : ""}>Mark this reply reviewed</button><p class="form-error" role="alert" hidden></p></form>` : ""}</li>`).join("")}</ol>` : '<p class="muted">No correspondence has been recorded. Continue sourcing to prepare permitted routine messages.</p>'}</section>
    <details class="editor-section"><summary>Compose a manual sandbox message</summary><form id="message-form" data-supplier="${id}"><label>Purpose<select name="action_type"><option value="clarify_terms">Clarify terms</option><option value="sandbox_send">Request quotation</option><option value="follow_up">Follow up</option><option value="request_revision">Request revision</option></select></label><label>Subject<input name="subject" required value="Clarification — ${e(currentTitle(data))}"></label><label>Message<textarea name="body" rows="5" required>${e(clarification)}</textarea></label><p class="small-note">This explicit action sends to the local sandbox after current-state and mandate checks. Generated wording is never sent by Apply.</p><button type="submit" class="button button-primary" ${data.status === "stopped" ? "disabled" : ""}>Send to sandbox</button><p class="form-error" role="alert" hidden></p></form></details>
    <h3 class="subheading">Supporting claims</h3><div class="evidence-items">${evidence.length ? evidence.map((item) => `<button type="button" data-evidence="${item.id}"><span>${e(item.source_label)} · v${item.version}</span><strong>${e(humanClaim(item.claim_key))} · ${e(valueText(item.value))}</strong><small>${e(label(item.evidence_status))} · ${e(item.scope)}</small></button>`).join("") : '<p class="muted">No supplier claim is linked yet.</p>'}</div>`;
}

function quoteFacts(quote) {
  return [
    ["Quoted quantity", quote.quantity == null ? "Unknown" : `${quote.quantity} units`],
    ["Lead time", quote.lead_time_days == null ? "Unknown" : `${quote.lead_time_days} days`],
    ["Minimum order", quote.minimum_order_quantity == null ? "Unknown" : `${quote.minimum_order_quantity} units`],
    ["Delivery charge", quote.delivery_charge == null ? "Unknown" : `${quote.currency} ${quote.delivery_charge}`],
    ["Valid until", quote.valid_until ? date(quote.valid_until) : "Not recorded"],
  ].map(([term, value]) => `<div class="${value === "Unknown" || value === "Not recorded" ? "unknown" : ""}"><dt>${term}</dt><dd>${e(value)}</dd></div>`).join("");
}

function quoteDelta(latest, prior) {
  const fields = [
    ["Unit price", "unit_price", (value, quote) => value == null ? "Unknown" : `${quote.currency} ${value}`],
    ["Quoted quantity", "quantity", valueText],
    ["Delivery charge", "delivery_charge", (value, quote) => value == null ? "Unknown" : `${quote.currency} ${value}`],
    ["Lead time", "lead_time_days", (value) => value == null ? "Unknown" : `${value} days`],
    ["Minimum order", "minimum_order_quantity", valueText],
    ["Validity", "valid_until", (value) => value ? date(value) : "Not recorded"],
  ];
  const changes = fields
    .filter(([, key]) => String(latest[key] ?? "") !== String(prior[key] ?? ""))
    .map(([name, key, format]) => `<li><strong>${name}</strong><span>${e(format(prior[key], prior))} → ${e(format(latest[key], latest))}</span></li>`)
    .join("");
  return changes ? `<div class="quote-delta"><h3>What changed from revision ${prior.revision}</h3><ul>${changes}</ul></div>` : '<p class="small-note">No commercial field changed from the preceding recorded revision.</p>';
}

function quoteFields() {
  return [
    ["currency", "Currency", "text", "AED"],
    ["unit_price", "Unit price", "number", ""],
    ["quantity", "Quoted quantity", "number", ""],
    ["delivery_charge", "Delivery charge", "number", ""],
    ["lead_time_days", "Lead time in days", "number", ""],
    ["minimum_order_quantity", "Minimum order", "number", ""],
    ["valid_until", "Valid until", "date", ""],
  ].map(([name, title, type, value]) => `<label>${title}<input name="${name}" type="${type}" value="${value}" ${type === "number" ? 'min="0" step="any"' : ""}></label>`).join("");
}

function replyForm(id, stopped) {
  return `<form id="reply-form" data-supplier="${id}"><label>Subject<input name="subject" value="Supplier reply" required></label><label>Original supplier reply<textarea name="body" rows="4" required placeholder="Retain the exact source passage"></textarea></label><label class="checkbox-label"><input name="include_quote" type="checkbox"> Record quotation fields checked against this reply</label><div class="quote-inputs form-grid" hidden>${quoteFields()}</div><p class="small-note">Empty commercial fields stay unknown. A reply without reviewed quotation fields remains marked for review.</p><button type="submit" class="button button-primary" ${stopped ? "disabled" : ""}>Record supplier reply</button><p class="form-error" role="alert" hidden></p></form>`;
}

function renderEvidence(data) {
  const groups = evidenceGroups(data.evidence);
  const documents = data.documents || [];
  return `<div class="section-heading evidence-heading"><div><span class="eyebrow">EVIDENCE REGISTER</span><h2>Every material claim stays inspectable</h2><p>Source, scope, version and unresolved conditions remain visible beside the commercial record.</p></div><span class="small-badge">${data.evidence.length} records</span></div>
    <div class="evidence-summary" aria-label="Evidence summary"><span><strong>${groups.attention.length}</strong> need review</span><span><strong>${groups.current.length}</strong> current records</span><span><strong>${groups.historical.length}</strong> historical</span><span><strong>${documents.length}</strong> documents</span><button type="button" class="text-button" data-view="knowledge">${(data.reusable_knowledge || []).length} permitted knowledge candidates →</button></div>
    <div class="evidence-tools"><details class="editor-section"><summary>Add a source document</summary><form id="document-form"><label>Document<input name="file" type="file" required accept=".txt,.md,.json,.csv,.pdf,.docx"></label><p class="small-note">TXT, MD, JSON, CSV, PDF or DOCX. Image-only documents need a readable text version.</p><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Upload and extract</button><p class="form-error" role="alert" hidden></p></form></details>
    ${(data.documents || []).map((document) => `<div class="document-row"><button class="text-button" data-document="${document.id}" type="button">${e(document.filename)}</button><span class="muted">${e(document.extraction_status)}</span></div>`).join("")}
    <details class="editor-section"><summary>Record a sourced claim</summary><form id="evidence-form"><div class="form-grid"><label>Supplier<select name="supplier_id"><option value="">Whole case</option>${data.suppliers.map((supplier) => `<option value="${supplier.id}">${e(supplier.name)}</option>`).join("")}</select></label><label>Claim key<input name="claim_key" required placeholder="standard, jurisdiction, warranty_years…"></label><label>Value<input name="value" placeholder="Unknown if empty"></label><label>Evidence status<select name="evidence_status"><option value="supplier_stated">Supplier stated</option><option value="supported">Supported</option><option value="unresolved">Unresolved</option><option value="contradicted">Contradicted</option></select></label><label>Source label<input name="source_label" required></label><label>Validity, if stated<input name="valid_until" type="date"></label></div><label>Original passage<textarea name="passage" rows="4" required></textarea></label><label>Scope<input name="scope" value="current sourcing request" required></label><label>Source document<select name="document_id"><option value="">Other retained passage</option>${(data.documents || []).map((document) => `<option value="${document.id}">${e(document.filename)}</option>`).join("")}</select></label><label>Supersedes evidence, if applicable<select name="supersedes_id"><option value="">New claim</option>${data.evidence.map((item) => `<option value="${item.id}">${e(item.source_label)} · ${e(humanClaim(item.claim_key))} · v${item.version}</option>`).join("")}</select></label><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Record claim</button><p class="form-error" role="alert" hidden></p></form></details></div>
    <div class="evidence-register">${data.evidence.length ? [evidenceSection(data, "NEEDS REVIEW", "Unresolved or contradicted claims", groups.attention, "attention"), evidenceSection(data, "CURRENT RECORDS", "Recorded claims that have not been superseded", groups.current, "current"), evidenceSection(data, "HISTORY", "Superseded claims retained for traceability", groups.historical, "historical")].join("") : '<p class="empty-note">No evidence record is saved yet.</p>'}</div>
    <details id="reusable-knowledge" class="editor-section"><summary>Permitted reusable knowledge</summary>${(data.reusable_knowledge || []).length ? data.reusable_knowledge.map((item) => `<p><strong>${e(item.supplier_name)} · ${e(humanClaim(item.claim_key))}</strong><br>${e(valueText(item.value))} · ${item.fresh ? "Within recorded validity" : "Stale or expired"} · Recheck for this request</p>`).join("") : "<p>No permitted reusable records. Case-confidential evidence and competing quotations remain excluded.</p>"}</details>`;
}

function evidenceSection(data, eyebrow, description, records, tone) {
  if (!records.length) return "";
  return `<section class="evidence-group ${tone}"><div class="evidence-group-heading"><div><span class="eyebrow">${eyebrow}</span><h3>${description}</h3></div><span>${records.length}</span></div>${records.map((item) => evidenceRecord(data, item)).join("")}</section>`;
}

function evidenceRecord(data, item) {
  const supplier = data.suppliers.find((record) => record.id === item.supplier_id);
  return `<article class="evidence-record"><div class="evidence-record-main"><span>${supplier ? `${e(supplier.name)} · ` : ""}${e(item.source_label)} · v${item.version}</span><strong>${e(humanClaim(item.claim_key))}</strong><p>${e(valueText(item.value))}</p></div><div class="evidence-record-state"><span class="evidence-status ${e(item.evidence_status)}">${e(label(item.evidence_status))}</span><small>${e(item.scope)}</small><small>${item.valid_until ? `Valid until ${date(item.valid_until)}` : "Validity not recorded"}</small></div><button type="button" class="text-button" data-evidence="${item.id}">Inspect source →</button></article>`;
}

function renderRequirements(data) {
  const questions = data.questions
    .filter((question) => question.status === "open" && !question.supplier_id)
    .map((question) => question.question)
    .join("\n");
  return `<form id="requirements-form"><datalist id="requirement-keys">${["quantity", "lead_time_days", "jurisdiction", "standard", "warranty_years"].map((key) => `<option value="${key}">`).join("")}</datalist><div id="requirement-rows">${data.requirements.requirements.map(requirementRow).join("")}</div><button type="button" class="text-button" data-action="add-requirement">Add requirement</button><label>Unresolved buyer questions · one per line<textarea name="unresolved_questions" rows="3">${e(questions)}</textarea></label><p class="small-note">Removing a question explicitly records it as resolved. Record any factual correction in the requirements above.</p><label>Reason for correction<input name="correction_note" required minlength="3" placeholder="Explain what changed"></label><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Save new requirement version</button><p class="form-error" role="alert" hidden></p></form>`;
}

function renderQuestionForms(data) {
  const open = (data.questions || []).filter(
    (question) => question.status === "open" && !question.supplier_id,
  );
  if (!open.length) return "";
  return `<section class="buyer-questions"><h3>Questions needing your judgment</h3>${open.map((question) => `<form class="question-form" data-question="${question.id}"><label><span>${e(question.question)}</span><input name="answer" required placeholder="Record the buyer answer"></label><button class="button button-secondary" type="submit">Save answer</button><p class="form-error" role="alert" hidden></p></form>`).join("")}</section>`;
}

export function requirementRow(item = { key: "", label: "", value: "", mandatory: true, operator: "equals", unit: "" }) {
  return `<div class="requirement-row"><label>Field key<input data-field="key" required value="${e(item.key)}" placeholder="quantity" list="requirement-keys"></label><label>Label<input data-field="label" required value="${e(item.label)}"></label><label>Value<input data-field="value" required value="${e(valueText(item.value))}"></label><label>Rule<select data-field="operator">${[["equals", "Equals"], ["lte", "At most"], ["gte", "At least"], ["contains", "Contains"], ["true", "Required"]].map(([value, text]) => `<option value="${value}" ${value === item.operator ? "selected" : ""}>${text}</option>`).join("")}</select></label><label>Unit<input data-field="unit" value="${e(item.unit || "")}"></label><label class="checkbox-label"><input type="checkbox" data-field="mandatory" ${item.mandatory ? "checked" : ""}> Mandatory</label><button type="button" class="text-button" data-action="remove-requirement">Remove</button></div>`;
}

function renderActivity(data) {
  const interventions = data.interventions || [];
  return `<div class="section-rule"></div><div class="section-heading"><h2>Case activity</h2><button type="button" class="text-button" data-action="controller" ${data.status === "stopped" ? "disabled" : ""}>Inspect context with ACC</button></div><details id="acc-interventions" class="editor-section"><summary>ACC interventions · ${interventions.length} recorded</summary>${interventions.length ? `<ol class="activity">${interventions.map((item) => `<li><span class="event-dot"></span><div><strong>${e(label(item.response))}</strong><p>${date(item.created_at)} · ${e(item.reason)}</p></div></li>`).join("")}</ol>` : '<p class="muted">No controller intervention is recorded for this case.</p>'}</details><details id="case-activity" class="editor-section"><summary>Actions, interventions and recovery history</summary><ol class="activity">${data.activity.map((item) => `<li><span class="event-dot"></span><div><strong>${e(label(item.event_type))}</strong><p>${e(item.actor)} · ${date(item.created_at)}</p><p>${e(Object.entries(item.detail || {}).map(([key, value]) => `${label(key)}: ${valueText(value)}`).join(" · "))}</p></div></li>`).join("")}</ol></details>`;
}

function companion({ caseData, options }, surface) {
  return `<section class="companion-strip">${renderAssistant(caseData, options.person, options.health, surface)}</section>`;
}

function requirementChange(data) {
  if ((data.requirement_versions || []).length < 2) return "";
  const current = data.requirement_versions.at(-1);
  const prior = data.requirement_versions.at(-2);
  const before = new Map((prior.requirements || []).map((item) => [item.key, item]));
  return (current.requirements || [])
    .filter((item) => valueText(before.get(item.key)?.value) !== valueText(item.value))
    .map((item) => `<div class="change-entry"><time>${date(current.created_at)}</time><div><strong>${e(item.label)}</strong><small>${e(valueText(before.get(item.key)?.value))} → ${e(valueText(item.value))} · ${e(current.correction_note || "Buyer correction")}</small></div></div>`)
    .join("");
}

function quotationChanges(data) {
  return data.suppliers.map((supplier) => {
    const latest = latestQuotes(data).get(supplier.id);
    const prior = latest && previousQuote(data, supplier.id, latest.revision);
    if (!latest || !prior) return "";
    const fields = ["unit_price", "quantity", "delivery_charge", "lead_time_days", "minimum_order_quantity", "valid_until"];
    const count = fields.filter((key) => String(latest[key] ?? "") !== String(prior[key] ?? "")).length;
    return count ? `<div class="change-entry"><time>${date(latest.created_at)}</time><div><strong>${e(supplier.name)} · quotation v${latest.revision}</strong><small>${count} recorded commercial ${count === 1 ? "field changed" : "fields changed"}. Inspect the supplier for exact terms and source.</small></div></div>` : "";
  }).join("");
}

function money(value, currency) {
  if (value == null) return "Unknown";
  return new Intl.NumberFormat("en-AE", {
    style: "currency",
    currency: currency || "AED",
    maximumFractionDigits: 2,
  }).format(Number(value));
}

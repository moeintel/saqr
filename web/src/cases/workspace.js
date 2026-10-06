import { decisionIsStale, escapeHtml, renderComparison } from "../comparisons/table.js";

const statusText = value => String(value || "").replaceAll("_", " ");
const dateText = value => value ? new Intl.DateTimeFormat("en-AE", { dateStyle: "medium", timeStyle: "short" }).format(new Date(value)) : "—";

export function renderTab(caseData, tab) {
  if (tab === "requirements") return renderRequirements(caseData);
  if (tab === "suppliers") return renderSuppliers(caseData);
  if (tab === "evidence") return renderEvidence(caseData);
  if (tab === "conversations") return renderMessages(caseData);
  if (tab === "comparison") return renderComparison(caseData);
  if (tab === "knowledge") return renderKnowledge(caseData);
  if (tab === "activity") return renderActivity(caseData);
  return renderOverview(caseData);
}

function renderOverview(caseData) {
  const openQuestions = caseData.questions.filter(item => item.status === "open");
  const latest = caseData.latest_decision_package;
  const staleDecision = decisionIsStale(caseData, latest);
  const next = caseData.status === "stopped" ? ["Case stopped", "No action will execute until a buyer explicitly creates a new case."]
    : staleDecision ? ["Refresh the stale comparison", "Requirements or supplier quotations changed after the last decision package was created."]
    : latest?.status === "incomplete" ? ["Resolve failed gates and unknowns", "No supplier currently satisfies every mandatory requirement with complete evidence."]
    : latest?.status === "decision_ready" ? ["Review the decision package", "Check the recommendation, quotation revisions and source passages before deciding."]
    : openQuestions.length ? ["Resolve material unknowns", "Complete the sourcing brief or supplier clarification before relying on a comparison."]
    : ["Continue the sourcing workflow", "Inspect supplier evidence and refresh the commercial comparison."];
  const attention = [];
  if (caseData.data_label === "development_fixture") attention.push("This case contains development fixtures. It is not a real sourcing result.");
  if (staleDecision) attention.push("The latest decision package is stale and must be refreshed before use.");
  openQuestions.forEach(item => attention.push(item.question));
  const latestRows = latest?.comparison || [];
  latestRows.flatMap(row => row.unknowns.map(item => `${row.supplier_name}: ${item}`)).forEach(item => attention.push(item));
  return `<div class="content-limit">
    <div class="section-heading"><div><h2>Case command view</h2><p>Current state, material exceptions and the next justified action.</p></div><span class="small-badge">${escapeHtml(statusText(caseData.phase))} phase</span></div>
    <div class="work-grid">
      <section class="work-panel"><div class="panel-heading"><h3>Next best action</h3><span class="quiet">Buyer authority retained</span></div><div class="panel-body">
        <div class="next-action"><div class="next-action-icon">→</div><div><h3>${escapeHtml(next[0])}</h3><p>${escapeHtml(next[1])}</p></div></div>
      </div><div class="fact-strip">
        <div class="fact"><strong>${caseData.suppliers.length}</strong><span>Suppliers</span></div>
        <div class="fact"><strong>${caseData.quotations.length}</strong><span>Quote versions</span></div>
        <div class="fact"><strong>${caseData.evidence.length}</strong><span>Evidence records</span></div>
        <div class="fact"><strong>${openQuestions.length}</strong><span>Open questions</span></div>
      </div></section>
      <aside class="side-panel"><div class="panel-heading"><h3>Needs attention</h3><span>${attention.length}</span></div><div class="panel-body">
        ${attention.length ? `<ul class="attention-list">${attention.slice(0,8).map(item => `<li><span class="attention-marker"></span><span>${escapeHtml(item)}</span></li>`).join("")}</ul>` : '<p class="quiet">No unresolved condition is currently recorded.</p>'}
      </div></aside>
    </div>
    <div class="work-grid" style="margin-top:18px">
      <section class="list-panel"><div class="panel-heading"><h3>Current requirements</h3><span>Version ${caseData.active_requirement_version}</span></div><div class="panel-body">${renderRequirementSummary(caseData)}</div></section>
      <aside class="side-panel"><div class="panel-heading"><h3>Mandate</h3></div><div class="panel-body"><p><strong>No purchase authority</strong></p><p class="quiet">${caseData.mandate.allowed_actions.length} routine action types · ${caseData.mandate.max_follow_ups} follow-ups · ${caseData.mandate.max_negotiation_rounds} revision rounds</p></div></aside>
    </div>
  </div>`;
}

function renderRequirementSummary(caseData) {
  const items = caseData.requirements?.requirements || [];
  return `<table class="record-table"><thead><tr><th>Condition</th><th>Value</th><th>Priority</th></tr></thead><tbody>${items.map(item => `<tr><td>${escapeHtml(item.label)}</td><td><strong>${escapeHtml(item.value)}${item.unit ? ` ${escapeHtml(item.unit)}` : ""}</strong></td><td>${item.mandatory ? '<span class="gate fail">Mandatory</span>' : '<span class="gate unknown">Preference</span>'}</td></tr>`).join("")}</tbody></table>`;
}

function renderRequirements(caseData) {
  const record = caseData.requirements;
  const rows = (record?.requirements || []).map((item, index) => `<div class="requirement-row" data-index="${index}">
    <input aria-label="Requirement label" data-field="label" value="${escapeHtml(item.label)}">
    <input aria-label="Requirement value" data-field="value" value="${escapeHtml(item.value)}">
    <select aria-label="Operator" data-field="operator"><option value="equals" ${item.operator === "equals" ? "selected" : ""}>Equals</option><option value="lte" ${item.operator === "lte" ? "selected" : ""}>At most</option><option value="gte" ${item.operator === "gte" ? "selected" : ""}>At least</option><option value="contains" ${item.operator === "contains" ? "selected" : ""}>Contains</option></select>
    <label><input type="checkbox" data-field="mandatory" ${item.mandatory ? "checked" : ""}> Mandatory</label>
    <input type="hidden" data-field="key" value="${escapeHtml(item.key)}"><input type="hidden" data-field="unit" value="${escapeHtml(item.unit || "")}">
  </div>`).join("");
  return `<div class="content-limit"><div class="section-heading"><div><h2>Sourcing brief</h2><p>Correct the structured record before supplier action. Each save creates a new inspectable version.</p></div><span class="small-badge">Version ${caseData.active_requirement_version}</span></div>
    <div class="work-panel"><div class="panel-body"><p class="version-note">Current version created ${dateText(record?.created_at)}${record?.correction_note ? ` · ${escapeHtml(record.correction_note)}` : ""}</p><form id="requirements-form">${rows}<label style="display:grid;gap:6px;margin-top:14px"><strong>Correction note</strong><input id="correction-note" required minlength="3" placeholder="Why this requirement changed"></label><div class="requirement-actions"><button class="button button-primary" type="submit">Save new requirement version</button></div></form></div></div>
    <div class="section-heading" style="margin-top:25px"><div><h2>Version history</h2></div></div><table class="record-table"><thead><tr><th>Version</th><th>Created by</th><th>Reason</th><th>Date</th></tr></thead><tbody>${caseData.requirement_versions.slice().reverse().map(item => `<tr class="${item.version === caseData.active_requirement_version ? "current-row" : ""}"><td><strong>v${item.version}</strong></td><td>${escapeHtml(item.created_by)}</td><td>${escapeHtml(item.correction_note || "Initial extraction")}</td><td>${dateText(item.created_at)}</td></tr>`).join("")}</tbody></table></div>`;
}

function renderSuppliers(caseData) {
  if (!caseData.suppliers.length) return `<div class="error-state"><h2>No supplier candidates yet</h2><p>Add permitted supplier evidence or configure a search adapter.</p></div>`;
  const first = caseData.suppliers[0];
  return `<div class="content-limit"><div class="section-heading"><div><h2>Supplier workbench</h2><p>Current status, commercial changes and source-backed conditions.</p></div></div><div class="supplier-grid"><ul class="supplier-list">${caseData.suppliers.map((supplier,index) => `<li><button type="button" data-supplier="${supplier.id}" aria-selected="${index===0}"><strong>${escapeHtml(supplier.name)}</strong><span>${escapeHtml(statusText(supplier.qualification_status))} · ${escapeHtml(statusText(supplier.status))}</span></button></li>`).join("")}</ul><div id="supplier-detail" class="supplier-detail">${supplierDetail(caseData, first.id)}</div></div></div>`;
}

export function supplierDetail(caseData, supplierId) {
  const supplier = caseData.suppliers.find(item => item.id === supplierId);
  const quotes = caseData.quotations.filter(item => item.supplier_id === supplierId).sort((a,b) => b.revision-a.revision);
  const evidence = caseData.evidence.filter(item => item.supplier_id === supplierId);
  return `<div class="section-heading"><div><h2>${escapeHtml(supplier.name)}</h2><p>${escapeHtml(supplier.data_label.replaceAll("_"," "))} · thread owned by ${escapeHtml(supplier.thread_owner)}</p></div><span class="status-badge ${supplier.qualification_status}">${escapeHtml(statusText(supplier.qualification_status))}</span></div>
    <h3>Quotation revisions</h3><div class="revision-stack">${quotes.length ? quotes.map((quote,index) => `<article class="revision ${index===0?"current":""}"><div class="revision-head"><strong>Revision ${quote.revision}</strong><span class="quiet">${dateText(quote.created_at)}</span></div><dl><div><dt>Unit price</dt><dd>${escapeHtml(quote.unit_price ?? "Unknown")} ${escapeHtml(quote.currency)}</dd></div><div><dt>Delivery</dt><dd>${escapeHtml(quote.delivery_charge ?? "Unknown")}</dd></div><div><dt>Lead time</dt><dd>${quote.lead_time_days == null ? "Unknown" : `${quote.lead_time_days} days`}</dd></div><div><dt>MOQ</dt><dd>${escapeHtml(quote.minimum_order_quantity ?? "Unknown")}</dd></div></dl></article>`).join("") : '<p class="quiet">No quotation recorded.</p>'}</div>
    <h3 style="margin-top:24px">Supporting claims</h3><ul class="attention-list">${evidence.slice(0,6).map(item => `<li><span class="attention-marker"></span><button class="link-button" data-evidence="${item.id}" type="button"><strong>${escapeHtml(item.claim_key)}</strong> · ${escapeHtml(statusText(item.evidence_status))}</button></li>`).join("")}</ul>`;
}

function renderEvidence(caseData) {
  return `<div class="content-limit"><div class="section-heading"><div><h2>Evidence register</h2><p>Open a claim to inspect its passage, source, scope, date and version.</p></div><span class="small-badge">${caseData.evidence.length} records</span></div><ul class="evidence-list">${caseData.evidence.map(item => `<li class="evidence-item"><button type="button" data-evidence="${item.id}"><strong>${escapeHtml(item.claim_key)}</strong><span>${escapeHtml(item.claim_type)}</span></button><div><strong>${escapeHtml(displayValue(item.value))}</strong><span>${escapeHtml(item.source_label)}</span></div><span class="evidence-status ${item.evidence_status}">${escapeHtml(statusText(item.evidence_status))}</span><span>v${item.version}</span></li>`).join("")}</ul></div>`;
}

function renderMessages(caseData) {
  return `<div class="content-limit"><div class="section-heading"><div><h2>Supplier correspondence</h2><p>One controlled thread per supplier. This environment writes only to the local sandbox mailbox.</p></div><span class="small-badge">Sandbox</span></div>${caseData.messages.length ? `<ul class="message-list">${caseData.messages.map(item => `<li class="message ${item.direction}"><div class="message-head"><strong>${escapeHtml(item.subject)}</strong><span>${escapeHtml(item.status)} · ${dateText(item.created_at)}</span></div><pre>${escapeHtml(item.body)}</pre></li>`).join("")}</ul>` : '<div class="work-panel"><div class="panel-body"><p class="quiet">No messages have been sent. Quotations in the development replay were loaded as records, not delivered email.</p></div></div>'}</div>`;
}

function renderActivity(caseData) {
  return `<div class="content-limit"><div class="section-heading"><div><h2>Case history</h2><p>Actions, corrections, interventions and recovery events remain inspectable.</p></div></div><ul class="activity-list">${caseData.activity.map(item => `<li><strong>${escapeHtml(statusText(item.event_type))}</strong><span>${escapeHtml(item.actor)} · ${dateText(item.created_at)}</span></li>`).join("")}</ul></div>`;
}

function renderKnowledge(caseData) {
  const candidates = caseData.reusable_knowledge || [];
  return `<div class="content-limit"><div class="section-heading"><div><h2>Reusable sourcing knowledge</h2><p>Only explicitly reusable internal records appear. Every item must be rechecked for freshness and request conditions.</p></div><span class="small-badge">${candidates.length} candidates</span></div>
    ${candidates.length ? `<table class="record-table"><thead><tr><th>Supplier</th><th>Prior claim</th><th>Fresh</th><th>Use</th></tr></thead><tbody>${candidates.map(item => `<tr><td><strong>${escapeHtml(item.supplier_name)}</strong></td><td>${escapeHtml(item.claim_key)} · ${escapeHtml(displayValue(item.value))}<br><span class="quiet">${escapeHtml(item.source_label)}</span></td><td><span class="gate ${item.fresh ? "pass" : "unknown"}">${item.fresh ? "Current validity window" : "Stale or expired"}</span></td><td>Candidate only · re-ground for this request</td></tr>`).join("")}</tbody></table>` : '<div class="work-panel"><div class="panel-body"><p><strong>No permitted reusable records yet.</strong></p><p class="quiet">Case-confidential evidence and competing quotations stay excluded. New sourcing proceeds without silently borrowing prior terms.</p></div></div>'}
  </div>`;
}

export function renderEvidenceDetail(item) {
  return `<h2>${escapeHtml(item.claim_key)}</h2><span class="evidence-status ${item.evidence_status}">${escapeHtml(statusText(item.evidence_status))}</span><div class="source-passage">${escapeHtml(item.passage)}</div><dl class="detail-list"><dt>Value</dt><dd>${escapeHtml(displayValue(item.value))}</dd><dt>Source</dt><dd>${escapeHtml(item.source_label)}</dd><dt>Page/passage</dt><dd>${escapeHtml(item.page || "Passage retained above")}</dd><dt>Scope</dt><dd>${escapeHtml(item.scope)}</dd><dt>Observed</dt><dd>${dateText(item.observed_at)}</dd><dt>Valid until</dt><dd>${escapeHtml(item.valid_until || "No validity date recorded")}</dd><dt>Version</dt><dd>${item.version}</dd><dt>Access</dt><dd>${escapeHtml(item.confidentiality)}</dd></dl>`;
}

function displayValue(value) { return typeof value === "object" ? JSON.stringify(value) : String(value ?? "Unknown"); }

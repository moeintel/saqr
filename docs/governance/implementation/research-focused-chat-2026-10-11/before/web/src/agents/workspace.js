import { agentAvatar } from './personas.js?v=20261010-role-labels';
import { escapeHtml as e } from "../comparisons/table.js?v=20261009-integration-repairs";

export const AGENTS = [
  { stage: "brief", name: "Sourcing Brief Agent", job: "Turn your brief into proposed requirements and identify missing buyer decisions.", documents: "Briefs, specifications and scope documents" },
  { stage: "research", name: "Market Research Agent", job: "Find supplier candidates, show the search terms and sources, and keep what needs checking visible.", documents: "Supplier profiles, catalogues and research evidence" },
  { stage: "qualification", name: "Qualification Agent", job: "Check supplier evidence against the current mandatory requirements.", documents: "Certificates, credentials and capability evidence" },
  { stage: "outreach", name: "Outreach & Negotiation Agent", job: "Interpret correspondence and propose clarification or negotiation questions.", documents: "Supplier replies, RFQs and statements of work" },
  { stage: "comparison", name: "Commercial Intelligence Agent", job: "Read the offer, check its arithmetic and conditions, and identify questions before a commercial decision.", documents: "Commercial offers, price schedules and revised quotations" },
];

const conversationTime=value=>{const date=new Date(value);return Number.isNaN(date.valueOf())?'Time unavailable':date.toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'});};
const amount = (value, currency) => value == null ? "Unknown" : `${Number(value).toLocaleString("en-AE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${e(currency || "currency unknown")}`;
const list = (items) => items?.length ? `<ul>${items.map((text) => `<li>${e(text)}</li>`).join("")}</ul>` : "<p>No items recorded.</p>";
const source = (analysis, location) => location ? `<button class="text-button" type="button" data-analysis-source="${e(analysis.id)}" data-source-page="${location.page}" data-source-excerpt="${e(location.excerpt)}">Source · page ${location.page} ↗</button>` : "";

export const AGENT_PROMPTS = {
  brief: ['Help me write a clear purchasing brief.', 'What details are missing from my request?'],
  research: ['Two photographers for five hours each.', 'Find media production companies in Abu Dhabi.'],
  qualification: ['What evidence should I ask this supplier for?', 'Explain the current supplier checks.'],
  outreach: ['Help me ask a supplier for a quotation.', 'Draft a polite request to clarify delivery.'],
  comparison: ['Help me understand a commercial offer.', 'What costs and conditions should I check?'],
};
const startQuestions={
  brief:'What do you need to buy?',
  research:'What would you like to find?',
  qualification:'What should we check?',
  outreach:'What should we ask the supplier?',
  comparison:'What would you like to understand?',
};
const workspacePortrait=(stage,values)=>`<div class="workspace-portrait">${agentAvatar(stage,values,'workspace-photo')}<button class="text-button" type="button" data-agent-persona="${stage}" aria-label="Edit ${e(AGENTS.find(item=>item.stage===stage).name)} workspace avatar">Edit avatar</button></div>`;
const shortNames={brief:'Brief',research:'Research',qualification:'Qualification',outreach:'Outreach',comparison:'Commercial'};
export function renderAgentSwitcher(stage, values={}, landing=false) {
  return `<nav class="agent-workspace-nav" aria-label="Choose an agent">${AGENTS.map(item=>`<button type="button" ${landing?`data-desk-agent="${item.stage}"`:`data-view="agent-${item.stage}"`} aria-current="${stage===item.stage?'page':'false'}">${agentAvatar(item.stage,values,'avatar-small')}<span>${shortNames[item.stage]}</span></button>`).join('')}</nav>`;
}
export function renderAgentPanel(cases, stage, values={}, caseOpen=false, context='') {
  const agent=AGENTS.find(item=>item.stage===stage);
  return `<section id="command-agent-panel" class="command-agent-panel" data-agent-stage="${agent?.stage||''}" ${agent?'':'hidden'} aria-label="Agent workspace">${agent?`<header class="command-agent-panel-head"><button class="text-button" type="button" data-desk-agent="all" aria-label="Close agent workspace">Close workspace ×</button></header><div id="command-agent-content">${caseOpen?'':renderAgentLauncher(cases,stage,values,true)}</div><div class="workspace-support"><div id="command-agent-context">${context}</div><section id="command-agent-details" class="badge-details workspace-inspector" aria-live="polite" hidden></section></div>`:''}</section>`;
}
export function renderAgentSavedCases(cases,stage) {
  const usable=cases.filter(item=>item.status!=='stopped'&&item.data_label!=='illustrative_scenario');
  return usable.length?`<details class="agent-saved-cases"><summary>Continue a saved case <span>${usable.length}</span></summary><form id="agent-launch-form" data-agent="${stage}"><label class="sr-only" for="agent-saved-case">Saved case</label><select id="agent-saved-case" name="case_id" required>${usable.map(item=>`<option value="${e(item.id)}">${e(item.title)}${item.data_label==='development_fixture'?' · development replay':''}</option>`).join('')}</select><button class="button button-secondary" type="submit">Continue →</button></form></details>`:'';
}
export function renderAgentLauncher(cases, stage, values={}, inline=false) {
  const agent=AGENTS.find(item=>item.stage===stage);if(!agent)return '';
  return `<section class="agent-landing agent-launcher${inline?' agent-inline-launcher':''}" aria-label="${e(agent.name)} workspace">${inline?'':'<header class="agent-landing-top"><button class="text-button" type="button" data-desk-agent="all">← Command</button></header>'+renderAgentSwitcher(stage,values,true)}<div class="workspace-layout">${workspacePortrait(stage,values)}<div class="agent-start workspace-copy"><div class="agent-welcome"><span class="workspace-role">${e(agent.name)}</span><${inline?'h2':'h1'} id="agent-start-heading" tabindex="-1">${startQuestions[stage]}</${inline?'h2':'h1'}><p>${e(agent.job)}</p></div><form id="agent-direct-form" data-agent="${stage}" class="agent-form agent-composer"><label class="sr-only" for="agent-start-message">What do you need help with?</label><textarea id="agent-start-message" name="description" required minlength="10" maxlength="4000" rows="3" placeholder="Describe it in your own words. Start with what you know."></textarea><details class="agent-task-details"><summary>Task details · optional</summary><div class="agent-fields"><label>Task name<input name="title" maxlength="180" placeholder="Saqr can use your first sentence"></label><label>Delivery area<input name="jurisdiction" maxlength="120" placeholder="If it matters to this task"></label></div></details><div class="agent-composer-footer"><span>Saved as one case · you stay in control</span><button type="submit" class="button button-primary">Start conversation →</button></div><p class="form-error" role="alert" hidden></p></form><div class="agent-starters" aria-label="Example requests"><span class="starter-caption">Try a starting point</span>${AGENT_PROMPTS[stage].map(text=>`<button class="text-button" type="button" data-agent-example="${e(text)}">${e(text)}</button>`).join('')}</div><p class="small-note agent-start-note">Your request is saved as a case. You confirm the important decisions. ${stage==='research'?'Review the goal before any search starts.':'Suggestions stay separate from confirmed purchasing decisions.'}</p>${inline?'':renderAgentSavedCases(cases,stage)}</div></div></section>`;
}
export function renderAgentHeader(data, stage, values={}) {
  const agent=AGENTS.find(item=>item.stage===stage);
  return `${renderAgentSwitcher(stage,values)}<header class="agent-heading">${workspacePortrait(stage,values)}<div class="workspace-copy"><span class="workspace-role">${e(agent.name)}</span><h2 id="agent-heading" tabindex="-1">${e(startQuestions[stage])}</h2><p class="workspace-job">${e(agent.job)}</p></div></header><div class="agent-brief-strip"><span>${e(data.jurisdiction||'Area unconfirmed')} · ${data.requirements?.requirements?.length||0} confirmed requirements · ${data.suppliers.length} suppliers</span><button type="button" class="text-button" data-view="desk">Case overview →</button></div>`;
}
export function renderAgentConversation(data,stage,health={},supplierId=null) {
  const turns=(data.agent_conversations||[]).filter(item=>item.agent===stage);
  const pending=turns.some(item=>item.status==='pending' && Date.now()-Date.parse(item.created_at)<120000);
  const unavailable=health.model_configured===false;
  const stopped=data.status==='stopped';
  return `<section class="specialist-conversation" aria-label="Agent conversation"><div class="conversation-messages" role="log" aria-label="Saved conversation">${turns.length?turns.map(turn=>`<article class="conversation-turn"><div class="buyer-message"><span>You${turn.supplier_id?` · ${e(data.suppliers.find(s=>s.id===turn.supplier_id)?.name||'Supplier')}`:''}</span><p>${e(turn.message)}</p></div><div class="specialist-message"><span>${e(AGENTS.find(a=>a.stage===stage).name)}</span>${turn.status==='pending'?'<p role="status">Preparing a reply. Your message is saved.</p>':turn.status==='failed'?`<p class="inline-error">Reply unavailable: ${e(turn.error)} Your message is saved.</p>`:`<p>${e(turn.reply)}</p>${turn.source_ids.map(id=>`<button class="text-button" type="button" ${data.evidence.some(item=>item.id===id)?'data-evidence':'data-document'}="${e(id)}">Check source ↗</button>`).join('')}${turn.is_stale?'<small>Earlier context · review current records before relying on this reply.</small>':''}<small>${e(turn.model?.label||'Language assistance')} · ${e(conversationTime(turn.created_at))}</small>`}</div></article>`).join(''):`<div class="conversation-empty"><h3>Let’s work through it.</h3><p>${e(data.description)}</p><small>Your request is saved. Ask a question or describe the next step.</small></div>`}</div><form id="agent-conversation-form" data-agent="${stage}" data-supplier="${e(supplierId||'')}" class="agent-composer"><label class="sr-only" for="specialist-message">Message ${e(AGENTS.find(a=>a.stage===stage).name)}</label><textarea id="specialist-message" name="message" required minlength="3" maxlength="4000" rows="2" placeholder="Ask a question, add context, or tell me what to focus on…" ${stopped?'disabled':''}></textarea><div class="agent-composer-footer"><span>${turns.length} / 20 messages · no automatic actions</span><button class="button button-primary" type="submit" ${stopped||pending||unavailable||turns.length>=20?'disabled':''}>${pending?'Preparing reply…':'Send →'}</button></div>${unavailable?'<p class="small-note">AI is not connected. Your saved records and role tools remain available below.</p>':''}<p class="form-error" role="alert" hidden></p></form></section>`;
}

export function renderAgentWorkspace(data, stage, supplierId, options={}) {
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent || stage !== "comparison") return "";
  const needsSupplier = true;
  const analyses = (data.agent_analyses || []).filter((item) => item.agent === stage);
  const stopped = data.status === "stopped";
  const focus=(data.agent_conversations||[]).filter(turn=>turn.agent===stage).at(-1)?.message||"";
  return `<div class="content-limit agent-workspace agent-comparison">${renderAgentHeader(data, stage, options.preferences)}${renderAgentConversation(data,stage,options.health,supplierId)}<div class="agent-grid commercial-grid"><div class="agent-main">
  <form id="agent-document-form" class="agent-document-form editor-section" data-agent="${stage}"><h3>Choose an offer to review</h3><p>${e(agent.documents)}. The document stays attached to this case.</p>
  <label>Supplier${needsSupplier ? " · required" : " · optional"}<select name="supplier_id" ${needsSupplier ? "required" : ""}><option value="">${needsSupplier ? "Choose a supplier" : "Buyer or general case document"}</option>${data.suppliers.map((item) => `<option value="${e(item.id)}" ${item.id === supplierId ? "selected" : ""}>${e(item.name)}</option>`).join("")}<option value="new">Add a supplier</option></select></label>
  <label data-new-supplier hidden>New supplier name<input name="new_supplier_name" maxlength="180"></label>
  <label>Upload a document<input type="file" name="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.md,.json"></label>
  ${data.documents?.length?'<details class="agent-existing-document"><summary>Use a saved document instead</summary>':''}<label ${data.documents?.length?'':'hidden'}>Or use an existing document<select name="document_id"><option value="">Choose a saved document</option>${(data.documents || []).map((item) => `<option value="${e(item.id)}" data-owner="${e(item.supplier_id||'')}" ${item.supplier_id && item.supplier_id!==supplierId?'disabled':''}>${e(item.filename)}${item.supplier_id ? ` · ${e(data.suppliers.find((s) => s.id === item.supplier_id)?.name || "supplier document")}` : ""}</option>`).join("")}</select></label>${data.documents?.length?'</details>':''}
  <p class="small-note">PDF, DOCX, XLSX, CSV or text · maximum 25 MB. Scanned pages need readable text. Workbook formulas use their saved values.</p>
  <details class="agent-review-focus"><summary>Review focus · optional</summary><label>What should the agent pay attention to?<textarea name="instruction" maxlength="4000" rows="2" placeholder="Optional: explain the context or a point to check">${e(focus)}</textarea></label></details>
  <button class="button button-primary" type="submit" ${stopped ? "disabled" : ""}>Review offer</button><p class="form-error" role="alert" hidden></p><p class="agent-upload-status" aria-live="polite"></p></form></div>
  <section class="agent-results agent-main"><h3>Offer review and sources</h3>${analyses.length ? analyses.map((analysis) => renderAnalysis(analysis, stopped)).join("") : '<p>Choose an offer to start. Language analysis uses the configured Model Service. Commercial tables can also use the labelled table reader.</p>'}</section>
  </div><p class="small-note">An offer assessment keeps open questions visible. The buyer retains the purchase decision.</p>
  <button class="text-button" type="button" data-view="desk">Review brief →</button> <button class="text-button" type="button" data-view="suppliers">Open supplier records →</button> <button class="text-button" type="button" data-view="evidence">Open evidence →</button></div>`;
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

import {renderSpecialistCaseNavigation} from '../agents/conversation.js';
import {renderPricing} from './pricing.js';
import {renderReplyOffer} from './reply-offer.js';
import {quotedTotalChange} from './quotation-revision.js';
import {supplierThreadParams,visibleThreadSupplier} from '../engage/thread-link.js';
import {renderFamilyIcon} from '../icon-library/icons.js';
import {
  buyerPlanningText,
  decisionIsStale,
  escapeHtml as e,
  renderComparison,
  gateSources,
} from "../comparisons/table.js?v=20261009-integration-repairs";
import { renderAssistant } from "../components/assistant-presence.js?v=20261011-working-sheet";
import { renderK2Field } from "../components/k2-action.js?v=20261009-integration-repairs";
import { humanClaim, sourceValidityLabel } from "../components/source-inspector.js?v=20261016-review-fixes-2";
import { caseRoleIsWorking, renderWorkflow } from "../components/workflow-view.js?v=20261011-icon-placement";
import { renderAuthority } from "./authority.js?v=20261017-command-final";
import { AGENTS, renderAgentWorkspace, renderAgentHeader, renderAgentWorkLayout } from "../agents/workspace.js?v=20261017-command-final";
import { renderResearch, renderResearchWorkspace } from "../agents/research.js?v=20261011-icon-placement";
import { renderOutreachResearchQuestions } from "../agents/research-methods.js?v=20261009-research-methods";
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
} from "./presentation.js?v=20261009-integration-repairs";

export { currentTitle, date, label, valueText } from "./presentation.js?v=20261009-integration-repairs";

export function renderTab(caseData, tab, supplierId, options = {}) {
  const context = { caseData, options };
  if (tab.startsWith("agent-")) return renderRoleWorkspace(caseData, tab.slice(6), supplierId, options);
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

function renderRoleWorkspace(data, stage, supplierId, options) {
  if (stage === "comparison") return renderAgentWorkspace(data, stage, supplierId, options);
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent) return "";
  if (stage === "research" && data.goal_first) {
    const content = renderResearch(data, options.health, options.preferences);
    return renderResearchWorkspace(data, options.health, content);
  }
  const heading = data.goal_first ? renderSpecialistCaseNavigation(stage,data,options.health) :
    renderAgentHeader(data,stage,options.preferences,options.health,{supplierId});
  let work = "";
  if (stage === "brief") work = `<section class="agent-requirements-review"><header><h3>Your purchasing requirements</h3><span>Version ${data.active_requirement_version}</span></header><p>Check what suppliers must provide. Chat suggestions become requirements only when you review and save them.</p>${data.requirements?.requirements?.length?`<dl class="agent-requirement-summary">${data.requirements.requirements.map(item=>`<div><dt>${e(item.label)}<small>${item.mandatory?'Must-have':'Preference'}</small></dt><dd>${item.value_type==='money'?e(requirementText(item,{includeLabel:false})):e(({lte:'At most ',gte:'At least ',contains:'Includes ',true:'Required · '}[item.operator]||'')+valueText(item.value))+(item.unit?' '+e(item.unit):'')}</dd></div>`).join('')}</dl>`:'<p class="agent-requirements-empty">No purchasing requirements saved yet. Start with the conversation, then review the proposed brief here.</p>'}<p id="brief-proposal-notice" role="status"></p><section data-record-section id="agent-requirements-editor"><h3 class="record-section-heading">${data.requirements?.requirements?.length?'Review & edit requirements':'Add purchasing requirements'}</h3>${renderRequirements(data)}</section>${renderQuestionForms(data)}</section><section data-record-section id="agent-brief-drafting" class="agent-brief-drafting"><h3 class="record-section-heading">Draft the brief from your saved request</h3><form id="agent-brief-form" class="editor-section"><h3>Describe what you need</h3><label>Your purchasing need<textarea name="description" minlength="10" maxlength="10000" required rows="4">${e(data.description)}</textarea></label><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Help me build the brief</button><p class="form-error" role="alert" hidden></p></form></section>${renderK2Field(data, { surface: "brief", title: "Supplier-ready brief wording", text: data.description, hint: "Prepare clearer wording from the confirmed requirements." })}`;
  if (stage === "research") work = renderResearch(data, options.health, options.preferences);
  if (stage === "qualification") work = `${supplierIntake(data)}<section class="editor-section qualification-results"><h3>Check suppliers against the requirements</h3><p>A failed mandatory condition blocks the supplier. Missing evidence stays unknown. Inspect the source beside each result.</p><button class="button button-primary" type="button" data-action="qualify" ${data.status === "stopped" || !data.requirements?.requirements?.length || !data.suppliers.length ? "disabled" : ""}>Check current suppliers</button>${!data.requirements?.requirements?.length?'<p class="agent-notice">Confirm the purchasing requirements before checking supplier fit.</p>':""}${(data.qualifications || []).some(row => row.is_stale) ? '<p class="stale-warning">Case changed. Check again before relying on these results.</p>' : ""}${(data.qualifications || []).filter(row => !row.is_stale).map((row) => `<article class="editor-section"><h4>${e(row.supplier_name)}</h4>${row.gates.map((gate) => `<p><strong>${e(gate.label)}: ${gate.status === "pass" ? "Meets requirement" : gate.status === "fail" ? "Does not meet requirement" : "Evidence needed"}</strong><br>${e(qualificationExplanation(data, gate))} ${gateSources(gate)}</p>`).join("")}<button class="text-button" type="button" data-view="suppliers" data-supplier="${e(row.supplier_id)}">Review this supplier →</button></article>`).join("") || ((data.qualifications || []).some(row => row.is_stale) ? "<p>Earlier checks remain in the saved case history. Use Check current suppliers above to assess the confirmed requirements.</p>" : "<p>No supplier assessment yet. Add a supplied candidate here or inherit one from Market Research, then check its evidence.</p>")}<button class="text-button" type="button" data-view="evidence">Add or review supporting evidence →</button></section>`;
  if (stage === "outreach") work = renderOutreachResearchQuestions(data, supplierId||data.suppliers[0]?.id) + renderOutreach(data, supplierId, options.health);
  const focusSupplier=stage==='brief'?null:stage==='outreach'?supplierId:(supplierId||data.suppliers[0]?.id);
  return `<div class="content-limit agent-workspace agent-${e(stage)} specialist-chat-first">${heading}${stage==='research'?work:renderAgentWorkLayout(data,stage,`<section class="agent-role-tools">${work}</section>`,options.health,focusSupplier,options.preferences)}</div>`;
}

function supplierIntake(data) {
  return `<section data-record-section class="editor-section" ><h3 class="record-section-heading">Add a supplied candidate</h3><p>Use a supplier you already know. Market Research does not have to run first.</p><form id="supplier-form" class="agent-form"><div class="agent-fields"><label>Supplier name<input name="name" minlength="2" maxlength="180" required></label><label>Website<input name="website" type="url"></label></div><button class="button button-secondary" type="submit" ${data.status==='stopped'?'disabled':''}>Add candidate</button><p class="form-error" role="alert" hidden></p></form><button type="button" class="text-button" data-view="evidence">Add supporting evidence →</button></section>`;
}

function renderOutreach(data, supplierId, health={}) {
  const suppliers=data.suppliers.filter(s=>visibleThreadSupplier(data,s));
  const supplier=suppliers.find(s=>s.id===supplierId)||suppliers[0];
  if(!supplier) return `<div class="agent-notice"><strong>Add the supplier you want to work with.</strong><p>Provide its identity and the communication goal. Research and qualification do not need to run just to prepare wording.</p></div>${supplierIntake(data)}`;
  const id=supplier.id;
  const next=(data.messages||[]).findLast(m=>m.supplier_id===id&&m.direction==='inbound'&&m.status==='needs_review');
  const threadUrl=supplierThreadParams(data.data_label,id,next?.id,data.id);
  const simulated=health?.prototype?.simulation_available===true&&data.data_label==='development_fixture'&&supplier.data_label==='development_fixture';
  const drafts=(data.drafts||[]).filter(d=>d.supplier_id===id&&['rfq','clarification'].includes(d.surface)&&['proposed','applied'].includes(d.status));
  const simulation=simulated&&drafts.length?`<section class="editor-section"><h3>Simulated supplier reply</h3><p>Constructed case only. No message is sent and the reply needs your review.</p>${drafts.map(d=>`<button type="button" class="button button-secondary" data-simulate-draft="${e(d.id)}">Simulate reply to ${e(d.surface==='rfq'?'request':'clarification')}</button>`).join('')}</section>`:'';
  const rfq='Please provide an itemized quotation. Include availability, delivery, inclusions, exclusions and commercial terms. No purchase commitment is made.';
  const clarification='Please confirm the missing scope and terms for this purchasing need. Preserve any unresolved dates, capacities and conditions. No purchase commitment is made.';
  return `<div class="agent-grid"><div class="agent-main"><nav class="agent-supplier-picker" aria-label="Choose a supplier">${suppliers.map(s=>`<button class="button button-secondary" type="button" data-view="agent-outreach" data-supplier="${e(s.id)}" aria-current="${s.id===id?'true':'false'}">${e(s.name)}</button>`).join('')}</nav><div class="agent-notice"><strong>${e(supplier.name)}</strong><p>Use the Engage thread to review replies and continue drafts.</p><a class="button button-secondary" href="?${e(threadUrl)}" data-open-engage-thread>Open supplier thread →</a></div>${renderK2Field(data,{surface:'rfq',supplierId:id,title:'Request wording',text:rfq,hint:'Prepare a request for this supplier. Applying wording does not send it.'})}${renderK2Field(data,{surface:'clarification',supplierId:id,title:'Clarification or negotiation wording',text:clarification,hint:'Describe the questions or revision you want. Buyer authority and supplier facts remain unchanged.'})}${simulation}<section data-record-section class="editor-section"><h3 class="record-section-heading">Record a supplier reply</h3>${replyForm(id,data.status==='stopped')}</section></div><aside class="agent-summary"><section><h3>Sending and authority</h3><p>Drafting is available here. Sending still requires the current buyer mandate. No purchase, price acceptance or contract commitment is delegated.</p><button type="button" class="text-button" data-view="authority">Review authority →</button></section>${supplierIntake(data)}</aside></div>`;
}

function renderCorrespondence(data,id,messages) {
  return `<section class="correspondence"><div class="section-heading"><div><h3>Supplier correspondence</h3><p>${data.goal_first ? 'Recorded correspondence · sending disabled for this case' : 'One controlled thread · local sandbox delivery only'}</p></div></div>${messages.length ? `<ol class="message-list">${messages.map((message) => `<li data-message-id="${e(message.id)}" tabindex="-1"><div class="message-head"><strong>${e(message.subject)}</strong><span>${message.direction === "inbound" ? "Supplier reply" : "Saqr"} · ${e(label(message.status))} · ${date(message.created_at)}</span></div><pre>${e(message.body)}</pre>${message.direction === "inbound" && message.status === "needs_review" ? `<form class="message-review-form" data-requirement-version="${e(data.active_requirement_version || "")}" data-message="${e(message.id)}" data-supplier="${e(id)}"><label>Review note<input name="note" required minlength="3" maxlength="1000" placeholder="What did you verify or leave unresolved?"></label><label class="checkbox-label"><input name="include_quote" type="checkbox"> Capture basic quotation terms from this reply</label><div class="quote-inputs form-grid" hidden>${quoteFields()}</div><p class="small-note">Check this exact reply. Captured terms will cite its original passage; empty fields stay unknown.</p><button type="submit" class="button button-secondary" ${data.status === "stopped" ? "disabled" : ""}>Mark this reply reviewed</button>${data.status === 'stopped' ? '' : renderReplyOffer(data.requirements?.requirements || [], message.id)}<p class="form-error" role="alert" hidden></p></form>` : ""}</li>`).join("")}</ol>` : '<p class="muted">No correspondence has been recorded. Continue sourcing to prepare permitted routine messages.</p>'}</section>`;
}

function qualificationExplanation(data, gate) {
  if (gate.status === "unknown") return "The available source does not establish this requirement.";
  const condition = data.requirements?.requirements.find((item) => item.key === gate.key);
  const rule = { equals: "exactly", lte: "at most", gte: "at least", contains: "includes", true: "confirmed" }[condition?.operator] || "matches";
  const unit = condition?.unit ? ` ${condition.unit}` : "";
  return `Required: ${rule} ${valueText(gate.expected)}${unit}. Supplier: ${valueText(gate.actual)}${unit}.`;
}


function renderDesk(data, options) {
 const changed = requirementChange(data);
 return `<div class="case-focus-grid">${renderCurrentRequest(data)}${renderBuyerStation(data,options)}</div>
 <div class="case-record-grid"><section class="supplier-position"><div class="section-heading"><div><span class="case-panel-label">${caseIcon('supplier')} MARKET POSITION</span><h2>Suppliers &amp; offers</h2></div><button class="text-button" type="button" data-view="suppliers">Manage suppliers →</button></div>${renderSupplierPosition(data)}<p class="small-note">A quoted price becomes comparable only when scope and required terms are supported.</p></section>
 <section class="case-recent"><div class="section-heading"><h2>${renderFamilyIcon('history',{size:22})} Latest activity</h2><button class="text-button" type="button" data-action="open-activity">All history →</button></div>${data.activity.length?`<ol>${data.activity.slice(0,4).map(item=>`<li><i aria-hidden="true"></i><span><strong>${e(item.event_type==='agent_entry'?(item.detail?.kind==='workflow_handoff'?'Work handed to '+(AGENTS.find(agent=>agent.stage===item.detail?.agent)?.name||'an agent'):'Agent request saved'):label(item.event_type))}</strong><small>${e(item.actor)} · ${date(item.created_at)}</small></span></li>`).join('')}</ol>`:'<p class="muted">No activity recorded yet.</p>'}<div class="case-revisions"><h3>What changed</h3>${changed||quotationChanges(data)||'<p class="muted">No requirement or quotation revision recorded.</p>'}</div></section></div>
 <div class="case-detail-grid"><section data-record-section id="working-limits" class="case-record-detail"><h3 class="record-section-heading"><span class="case-detail-icon">${caseIcon('shield')}</span><span><strong>Working limits</strong><small>Permitted actions, recipients and version history</small></span></h3>${renderAuthority(data)}</section>
 <section data-record-section id="case-workflow-detail" class="case-record-detail"><h3 class="record-section-heading"><span class="case-detail-icon">${caseIcon('route')}</span><span><strong>Agent work</strong><small>Saved stages, supplier waits and recovery</small></span></h3>${renderWorkflow(data,{motion:options.motion})}</section></div>
 ${renderCapabilityLinks(data)}
    <section data-record-section id="requirements-editor" class="editor-section"><h3 class="record-section-heading">Edit brief &amp; version history</h3><div class="section-heading"><div><h2>The current instruction</h2><p>Requirements v${data.active_requirement_version}</p></div>${statusBadge(workState(data).label, workState(data).tone)}</div><dl class="brief-facts">${(data.requirements?.requirements || []).map((item) => `<div><dt>${e(item.label)} <span>${item.mandatory ? "Mandatory" : "Preference"}</span></dt><dd>${item.value_type==='money'?e(requirementText(item,{includeLabel:false})):e(valueText(item.value))+(item.unit ? ` ${e(item.unit)}` : "")}</dd></div>`).join("")}</dl>${renderQuestionForms(data)}${renderRequirements(data)}<h3>Original request and version history</h3><p>${e(data.description)}</p><div class="table-wrap"><table class="record-table"><thead><tr><th>Version</th><th>Reason</th><th>Created</th></tr></thead><tbody>${data.requirement_versions.map((version) => `<tr><td>v${version.version}</td><td>${e(version.correction_note || "Original extraction")}</td><td>${date(version.created_at)}</td></tr>`).join("")}</tbody></table></div></section>
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Writing help · improve the brief</h3>${renderK2Field(data, { surface: "brief", title: "Brief narrative", text: data.active_requirement_version > 1 ? `Current requirements (v${data.active_requirement_version}):\n${data.requirements.requirements.map((item) => item.value_type==='money'?requirementText(item):`${item.label}: ${valueText(item.value)} ${item.unit || ""}`).join("\n")}` : data.description, hint: "Improve wording against current requirements. Structured facts change only in the correction form." })}</section>
    ${renderActivity(data)}`;
}

function renderCapabilityLinks(data) {
  const interventions = data.interventions || [];
  const knowledge = data.reusable_knowledge || [];
  const activity = data.activity || [];
  return `<nav class="case-capability-links" aria-label="Inspect case records">
    <button type="button" data-action="open-acc">${caseIcon('evidence')}<strong>System checks</strong><span>${interventions.length} recorded</span><small>${interventions[0] ? `Latest ${date(interventions[0].created_at)}` : "No intervention yet"} →</small></button>
    <button type="button" data-action="open-activity">${caseIcon('offer')}<strong>Case history</strong><span>${activity.length} events</span><small>${activity[0] ? `Latest ${date(activity[0].created_at)}` : "No activity yet"} →</small></button>
    <button type="button" data-view="knowledge">${caseIcon('evidence')}<strong>Reusable findings</strong><span>${knowledge.length} permitted records</span><small>${knowledge[0] ? `Latest ${date(knowledge[0].observed_at)}` : "No candidates yet"} →</small></button>
  </nav>`;
}

export function renderCaseFacts(data) {
  const qualified=data.suppliers.filter(supplier=>supplier.qualification_status==='qualified'&&!supplier.qualification_is_stale).length;
  return `<button type="button" data-view="suppliers">${caseIcon('supplier')}<strong>${data.suppliers.length}</strong><span>suppliers<small>${qualified} currently qualified</small></span></button><button type="button" data-view="suppliers">${caseIcon('offer')}<strong>${latestQuotes(data).size}</strong><span>offers<small>Latest per supplier</small></span></button><button type="button" data-view="evidence">${caseIcon('evidence')}<strong>${data.evidence.length}</strong><span>sources<small>Attached evidence</small></span></button><div class="case-header-authority"><span class="authority-seal">✓</span><span>You choose the supplier.<small>Purchases and commitments stay with you.</small></span></div>`;
}

function caseIcon(name) {
 const family={supplier:'suppliers',offer:'quotations',evidence:'evidence',shield:'locked',route:'method',pause:'paused',arrow:'outreach'};
 return renderFamilyIcon(family[name]||'outreach',{size:24});
}
function renderBuyerStation(data,options) {
 const action=nextAction(data),work=workState(data),decision=decisionState(data);
 const state=data.status==='stopped'?'stopped':decision.key==='historical'||['needs_buyer','blocked','needs_detail'].includes(work.key)||(data.open_question_count||0)>0?'attention':AGENTS.some(agent=>caseRoleIsWorking(data,agent.stage))?'working':work.key==='waiting'?'waiting':'saved';
 const attr=action.view?`data-view="${action.view}"`:`data-action="${action.action}"`;
 return `<aside class="case-next" data-case-state="${state}" aria-label="Your next step"><span class="case-next-watermark" aria-hidden="true"></span><div class="case-next-top"><span class="case-state-icon">${caseIcon(state==='stopped'?'pause':'arrow')}</span><span class="eyebrow">YOUR NEXT STEP</span><span class="case-next-status">${e(work.label)}</span></div><h2>${e(action.title)}</h2><p>${e(action.reason)}</p><div class="case-next-action"><button type="button" class="button button-primary" ${attr} ${action.supplierId?`data-supplier="${action.supplierId}"`:''}>${e(action.label)} →</button><span>You decide.<small>No purchase authority delegated.</small></span></div><div class="case-decision-line"><span>${caseIcon('shield')}</span><strong>${e(decision.label)}</strong></div><section data-record-section class="case-assistance"><h3 class="record-section-heading">Case assistance &amp; connection details</h3>${renderAssistant(data,options.person,options.health,'Buyer station',{title:'Case companion'})}</section></aside>`;
}

function renderCurrentRequest(data) {
  const requirements = importantRequirements(data, data.requirements.requirements.length);
  const mandatoryCount = requirements.filter((item) => item.mandatory).length;
  const openQuestions = (data.questions || []).filter(
    (question) => question.status === "open" && !question.supplier_id,
  ).length;
  return `<section class="request-command" aria-label="Current sourcing request"><div class="request-command-heading"><div><span class="eyebrow">CURRENT BRIEF · VERSION ${data.active_requirement_version}</span><h2>Your current brief</h2><p>${mandatoryCount} mandatory ${mandatoryCount === 1 ? "condition" : "conditions"}${openQuestions ? ` · ${openQuestions} buyer ${openQuestions === 1 ? "question" : "questions"} unresolved` : " · no buyer question recorded"}</p></div><div><button class="text-button" type="button" data-action="open-authority">Working limits →</button><button class="text-button" type="button" data-view="requirements">Edit brief →</button></div></div><div class="request-facts">${requirements.length ? requirements.map((item) => `<div><span>${e(item.label)}</span><strong>${e(requirementText(item, { includeLabel: false }))}</strong><small>${item.mandatory ? "Mandatory" : "Preference"}</small></div>`).join("") : '<p class="muted">No requirements have been saved. Review the original request in the brief editor below.</p>'}</div></section>`;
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
    const assessment = (data.qualifications || []).find(item => item.supplier_id === supplier.id);
    const gates = assessment && !assessment.is_stale ? assessment.gates : stale ? [] : row?.gates || [];
    const failed = gates.filter((gate) => gate.status !== "pass");
    const fit = assessment?.is_stale || !assessment && stale
      ? "Recheck against current request"
      : gates.length && !failed.length
        ? "Current mandatory terms supported"
        : failed[0]?.explanation || row?.unknowns?.[0] || "Current fit not established";
    const comparable = Boolean(row?.eligible && !stale);
    return `<tr><td><button type="button" class="supplier-link" data-open-supplier="${supplier.id}">${e(supplier.name)} ↗</button><small>${quote ? `Revision ${quote.revision} · ${quote.commercial ? "complete service offer" : `${quote.quantity ?? "quantity unknown"} units`}` : "No quotation recorded"}</small></td><td class="${comparable ? "supported" : "condition-text"}">${e(fit)}<small>${comparable ? "Comparable for the current request" : "Does not establish a current comparable offer"}</small></td><td>${quote?.lead_time_days == null ? "Unknown" : `${e(quote.lead_time_days)} days`}<small>${quote?.delivery_charge == null ? "Delivery charge not supplied" : `${e(quote.currency)} ${e(quote.delivery_charge)} delivery`}</small></td><td class="number">${comparable ? `<strong>${money(row.total, row.currency)}</strong><small>Supported comparable total</small>` : `<strong>Not comparable</strong>${row?.total != null ? `<small>Historical/conditional amount ${money(row.total, row.currency)}</small>` : ""}`}${buyerPlanningText(quote) ? `<small>${e(buyerPlanningText(quote))}</small>` : ""}</td><td>${quote?.source_evidence_id ? `<button class="source-button" type="button" data-evidence="${quote.source_evidence_id}" aria-label="Inspect ${e(supplier.name)} quotation source">↗</button>` : '<span class="source-missing">Not linked</span>'}</td></tr>`;
  }).join("")}</tbody></table></div>`;
}

function renderSuppliers(data, selected) {
  if (selected && !data.suppliers.some(item => item.id === selected)) return '<section role="alert"><h2 tabindex="-1">Supplier unavailable</h2><p>The selected supplier is no longer available. No replacement was selected.</p></section>';
  const active = data.suppliers.find((supplier) => supplier.id === selected) || data.suppliers[0];
  const quotes = latestQuotes(data);
  const attention = data.suppliers.filter((supplier) => !["comparable"].includes(supplierFocus(data, supplier.id).key)).length;
  return `<div class="section-heading supplier-heading"><div><span class="eyebrow">SUPPLIER WORKBENCH</span><h2>Offers, conditions and correspondence</h2><p>Current commercial terms, unresolved conditions and supplier work in one place.</p></div><span class="small-badge">${data.suppliers.length} candidates</span></div>
    <div class="workbench-summary" aria-label="Supplier workbench summary"><span><strong>${data.suppliers.length}</strong> candidates</span><span><strong>${quotes.size}</strong> current quotations</span><span><strong>${attention}</strong> requiring review</span><span><strong>${data.evidence.length}</strong> source records</span></div>
    <section data-record-section class="editor-section" ><h3 class="record-section-heading">Add a supplier candidate</h3><form id="supplier-form" class="form-grid"><label>Supplier name<input name="name" required minlength="2"></label><label>Source website, if available<input name="website" type="url" placeholder="https://…"></label><p class="small-note">A candidate still needs evidence and qualification. Adding a record does not confirm suitability.</p><button type="submit" class="button button-primary" ${data.status === "stopped" ? "disabled" : ""}>Add candidate</button><p class="form-error" role="alert" hidden></p></form></section>
    ${active ? `<div class="supplier-workbench"><nav class="supplier-list" aria-label="Supplier candidates">${data.suppliers.map((supplier) => supplierListItem(data, supplier, active.id === supplier.id)).join("")}</nav><section id="supplier-detail" class="supplier-detail">${supplierDetail(data, active.id)}</section></div>` : '<p class="empty-note">No permitted search candidates are recorded yet. Add a supplier and its source, then continue the case.</p>'}`;
}

function supplierListItem(data, supplier, selected) {
  const quote = latestQuotes(data).get(supplier.id);
  const focus = supplierFocus(data, supplier.id);
  const price = quote?.commercial ? `Quoted amount ${money(quote.commercial.quoted_grand_total, quote.currency)} · check tax${buyerPlanningText(quote) ? ` · ${buyerPlanningText(quote)}` : ""}` : quote?.unit_price == null ? "Price unknown" : `${quote.currency || "Currency unknown"} ${quote.unit_price} / unit`;
  return `<button type="button" data-select-supplier="${supplier.id}" aria-current="${selected ? "page" : "false"}"><span class="supplier-list-top"><strong>${e(supplier.name)}</strong><i class="supplier-state ${e(focus.tone)}">${e(focus.label)}</i></span><span>${e(price)}</span><small>${quote ? `Quotation v${quote.revision} · ${quote.commercial ? "complete service offer" : `${quote.quantity ?? "quantity unknown"} units`}` : "No quotation recorded"}</small></button>`;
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
  const gates = (data.qualifications || []).find(row => row.supplier_id === id && !row.is_stale) || (!decisionIsStale(data) ? data.latest_decision_package?.comparison.find((row) => row.supplier_id === id) : null);
  const focus = supplierFocus(data, id);
  const gateCounts = (gates?.gates || []).reduce(
    (counts, gate) => ({ ...counts, [gate.status]: (counts[gate.status] || 0) + 1 }),
    { pass: 0, fail: 0, unknown: 0 },
  );
  const unresolved = gates
    ? [...new Set([...(gates.unknowns || []), ...(gates.gates || []).filter((gate) => gate.status !== "pass").map((gate) => gate.explanation)])]
    : ["Please confirm price, delivery charge, lead time, minimum order and quotation validity."];
  const rfq = `Please quote against the current requirements (v${data.active_requirement_version}):\n${data.requirements.requirements.map((item) => `${item.value_type==='money'?requirementText(item):`${item.label}: ${valueText(item.value)} ${item.unit || ""}`} (${item.mandatory ? "mandatory" : "preference"})`).join("\n")}\nPlease state all conditions. No purchase commitment is made.`;
  const clarification = `Thank you for your quotation. Please confirm:\n${unresolved.map((item) => `- ${item}`).join("\n")}\nNo purchase commitment is made.`;
  return `<header class="supplier-command-head"><div><span class="eyebrow">SELECTED SUPPLIER</span><h2>${e(supplier.name)}</h2><p>${e(label(supplier.data_label))} · Thread owner: ${e(AGENTS.find(agent => agent.stage === "outreach").name)}</p></div>${statusBadge(focus.label, focus.tone)}</header>
    <section class="supplier-focus ${e(focus.tone)}" aria-label="Next supplier action"><span class="eyebrow">WHAT MATTERS NOW</span><strong>${e(focus.title)}</strong><p>${e(focus.reason)}</p></section>
    ${latest ? `<section class="current-quote offer-sheet" data-quotation-id="${e(latest.id)}" tabindex="-1"><div class="offer-heading"><div><span class="eyebrow">CURRENT OFFER · REVISION ${latest.revision}</span><div class="offer-price"><strong>${latest.commercial?.lines ? money(latest.commercial.quoted_grand_total, latest.currency) : latest.unit_price == null ? "Price unknown" : `${e(latest.currency)} ${e(latest.unit_price)}`}</strong>${latest.commercial?.lines ? "<span>quoted grand total · review tax treatment</span>" : latest.unit_price == null ? "" : "<span>per unit</span>"}</div></div><div class="offer-source"><span>Recorded ${date(latest.created_at)}</span>${latest.source_evidence_id ? `<button class="text-button" data-evidence="${latest.source_evidence_id}">Inspect source →</button>` : '<span class="source-warning">Source link not recorded</span>'}</div></div>${buyerPlanningText(latest) ? `<p class="small-note">${e(buyerPlanningText(latest))}</p>` : ""}<dl class="quote-facts${latest.commercial ? " quote-facts-structured" : ""}">${quoteFacts(latest)}</dl>${prior ? quoteDelta(latest, prior) : '<p class="small-note">This is the first recorded quotation revision.</p>'}</section>` : '<p class="empty-note">No quotation is recorded. The sourcing run can prepare a routine RFQ within the mandate.</p>'}
    ${gates ? `<section class="supplier-gates"><div class="condition-heading"><div><span class="eyebrow">CURRENT REQUEST</span><h3>Mandatory-condition ledger</h3></div><div class="condition-counts"><span class="pass">${gateCounts.pass} supported</span><span class="fail">${gateCounts.fail} failed</span><span class="unknown">${gateCounts.unknown} unknown</span></div></div>${gates.gates.map((gate) => `<div class="supplier-gate ${gate.status}"><span aria-hidden="true">${gate.status === "pass" ? "✓" : gate.status === "fail" ? "×" : "?"}</span><div><strong>${e(gate.label)}</strong><small>${e(qualificationExplanation(data, gate))}</small></div>${gateSources(gate) || '<span class="source-missing">Not linked</span>'}</div>`).join("")}</section>` : ""}
    ${quotes.length > 1 ? `<section data-record-section class="editor-section"><h3 class="record-section-heading">Earlier quotation revisions · ${quotes.length - 1}</h3><div class="revision-stack">${quotes.slice(1).map((quote) => `<article class="revision" data-quotation-id="${e(quote.id)}" tabindex="-1"><div class="revision-head"><strong>Revision ${quote.revision}</strong><span>${date(quote.created_at)}</span></div><dl class="quote-facts${quote.commercial ? " quote-facts-structured" : ""}">${quoteFacts(quote, {includeTotal: true})}</dl>${quote.source_evidence_id ? `<button class="text-button" data-evidence="${quote.source_evidence_id}">Open supporting passage →</button>` : ""}</article>`).join("")}</div></section>` : ""}
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Record a supplier reply or revised quotation</h3>${replyForm(id, data.status === "stopped")}</section>
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Supplier assessment wording</h3>${renderK2Field(data, { surface: "assessment", supplierId: id, title: "Supplier assessment", text: `Current qualification: ${label(supplier.qualification_status)}. ${unresolved.join(" ")}`, hint: "Use supported claims and preserve unresolved conditions." })}</section>
    <section data-record-section class="editor-section"><h3 class="record-section-heading">RFQ wording</h3>${renderK2Field(data, { surface: "rfq", supplierId: id, title: "RFQ wording", text: rfq, hint: "Generate a draft for this supplier using the current brief." })}</section>
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Clarification wording</h3>${renderK2Field(data, { surface: "clarification", supplierId: id, title: "Clarification wording", text: clarification, hint: "Ask for missing or conditional terms. Applying wording does not send it." })}</section>
    ${renderCorrespondence(data, id, messages)}
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Compose a manual sandbox message</h3><form id="message-form" data-supplier="${id}"><label>Purpose<select name="action_type"><option value="clarify_terms">Clarify terms</option><option value="sandbox_send">Request quotation</option><option value="follow_up">Follow up</option><option value="request_revision">Request revision</option></select></label><label>Subject<input name="subject" required value="Clarification — ${e(currentTitle(data))}"></label><label>Message<textarea name="body" rows="5" required>${e(clarification)}</textarea></label><p class="small-note">This explicit action sends to the local sandbox after current-state and mandate checks. Generated wording is never sent by Apply.</p><button type="submit" class="button button-primary" ${data.status === "stopped" ? "disabled" : ""}>Send to sandbox</button><p class="form-error" role="alert" hidden></p></form></section>
    <h3 class="subheading">Supporting claims</h3><div class="evidence-items">${evidence.length ? evidence.map((item) => `<button type="button" data-evidence="${item.id}"><span>${e(item.source_label)} · v${item.version}</span><strong>${e(humanClaim(item.claim_key))} · ${e(valueText(item.value))}</strong><small>${e(label(item.evidence_status))} · ${e(item.scope)}</small></button>`).join("") : '<p class="muted">No supplier claim is linked yet.</p>'}</div>`;
}

function quotationTerm(quote, key) {
  if (key === "quantity") {
    const lines = quote.commercial?.lines || [];
    // A stated unit can belong to duration; keep the stored fields separate.
    const values = lines.map(line => `${line.description}${line.rate_basis === "component" ? " (component)" : ""}: quantity ${line.quantity ?? "not stated"}${line.duration == null ? "" : `; duration ${line.duration}`}; ${line.unit ? `stated unit ${line.unit}` : "unit not stated"}`);
    if (quote.quantity != null) values.push(`${lines.length ? "Recorded quantity: " : ""}${quote.quantity} units`);
    return values.length ? values.join("\n") : "Unknown";
  }
  if (key === "valid_until") {
    if (!quote.commercial) return quote.valid_until ? date(quote.valid_until) : "Not recorded";
    const values = (quote.commercial?.conditions || []).filter(item => item.kind === "validity").map(item => item.text);
    if (quote.valid_until) values.push(`Recorded valid-until: ${quote.valid_until}`);
    return values.length ? values.join("\n") : quote.commercial ? "Validity not classified; inspect the retained source." : "Not recorded";
  }
  return String(quote[key] ?? "");
}

function quotationTermChanged(latest, prior, key) {
  if ((key === "quantity" || key === "valid_until") && (latest.commercial || prior.commercial))
    return quotationTerm(latest, key) !== quotationTerm(prior, key);
  return String(latest[key] ?? "") !== String(prior[key] ?? "");
}

function quoteFacts(quote, {includeTotal = false} = {}) {
  const structured = Boolean(quote.commercial);
  return [
    ...(includeTotal && structured ? [["Quoted total", quote.commercial.quoted_grand_total == null ? "Not recorded" : money(quote.commercial.quoted_grand_total, quote.currency), true]] : []),
    [quote.commercial?.lines?.length ? "Line quantities" : "Quoted quantity", quotationTerm(quote, "quantity"), structured],
    ["Lead time", quote.lead_time_days == null ? "Unknown" : `${quote.lead_time_days} days`],
    ["Minimum order", quote.minimum_order_quantity == null ? "Unknown" : `${quote.minimum_order_quantity} units`],
    ["Delivery charge", quote.delivery_charge == null ? "Unknown" : `${quote.currency} ${quote.delivery_charge}`],
    [structured ? "Stated validity" : "Valid until", quotationTerm(quote, "valid_until"), structured],
  ].map(([term, value, wide]) => `<div class="${value === "Unknown" || value === "Not recorded" ? "unknown" : ""}${wide ? " quote-fact-wide" : ""}"><dt>${term}</dt><dd>${e(value).replaceAll("\n", "<br>")}</dd></div>`).join("");
}

function quoteDelta(latest, prior) {
  const fields = [
    ["Unit price", "unit_price", (value, quote) => value == null ? "Unknown" : `${quote.currency} ${value}`],
    [latest.commercial || prior.commercial ? "Line details" : "Quoted quantity", "quantity", (value, quote) => quote.commercial ? quotationTerm(quote, "quantity") : valueText(value)],
    ["Delivery charge", "delivery_charge", (value, quote) => value == null ? "Unknown" : `${quote.currency} ${value}`],
    ["Lead time", "lead_time_days", (value) => value == null ? "Unknown" : `${value} days`],
    ["Minimum order", "minimum_order_quantity", valueText],
    ["Validity", "valid_until", (_, quote) => quotationTerm(quote, "valid_until")],
  ];
  const totalChange = quotedTotalChange(latest, prior);
  const termChanges = fields
    .filter(([, key]) => quotationTermChanged(latest, prior, key))
    .map(([name, key, format]) => `<li><strong>${name}</strong><span>${e(format(prior[key], prior)).replaceAll("\n", "<br>")} → ${e(format(latest[key], latest)).replaceAll("\n", "<br>")}</span></li>`)
    .join("");
  const changes = (totalChange ? `<li><strong>Quoted total</strong><span>${e(totalChange)}</span></li>` : "") + termChanges;
  return changes ? `<div class="quote-delta"><h3>What changed from revision ${prior.revision}</h3><ul>${changes}</ul></div>` : '<p class="small-note">The terms shown here are unchanged from the preceding revision.</p>';
}

function quoteFields() {
  return [
    ["currency", "Currency stated in reply", "text", ""],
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
    ${renderPricing(data)}
    <div class="evidence-tools"><section data-record-section class="editor-section"><h3 class="record-section-heading">Add a source document</h3><form id="document-form"><label>Source supplier · optional<select name="supplier_id"><option value="">Whole-case document</option>${data.suppliers.map(s=>`<option value="${e(s.id)}">${e(s.name)}</option>`).join('')}</select></label><label>Document<input name="file" type="file" required accept=".txt,.md,.json,.csv,.pdf,.docx,.xlsx,.png,.jpg,.jpeg"></label><p class="small-note">TXT, MD, JSON, CSV, PDF, PNG, JPEG, DOCX or XLSX. Image-only originals have no verified text prices; use Commercial Intelligence for a permitted image review.</p><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Upload and extract</button><p class="form-error" role="alert" hidden></p></form></section>
    ${data.completion?.tco ? `<section data-record-section class="editor-section"><h3 class="record-section-heading">Record a lifecycle cost source</h3><form id="lifecycle-cost-form"><label>Supplier<select name="supplier_id" required>${data.suppliers.map(s=>`<option value="${e(s.id)}">${e(s.name)}</option>`).join('')}</select></label><label>Cost component<select name="component" required>${data.completion.tco.components.map(c=>`<option value="${e(c.key)}">${e(c.label)} · ${e(c.period)}</option>`).join('')}</select></label><label>Current quotation · optional<select name="quotation_id" title="Financial use binds the selected current supplier quotation. Without a binding, this remains documentary evidence."><option value="">Unverified documentary record</option>${[...latestQuotes(data).values()].map(q=>`<option value="${e(q.id)}">${e(data.suppliers.find(s=>s.id===q.supplier_id)?.name||q.supplier_id)} · revision ${e(q.revision)}</option>`).join('')}</select></label><label>Retained supplier source · optional<select name="document_id" title="Select the complete retained source. A passage alone cannot authorize lifecycle costs."><option value="">No verified native origin</option>${documents.filter(d=>d.supplier_id).map(d=>`<option value="${e(d.id)}">${e(d.filename)} · ${e(data.suppliers.find(s=>s.id===d.supplier_id)?.name||d.supplier_id)}</option>`).join('')}</select></label><label>Amount stated in source<input name="amount" type="text" inputmode="decimal" required></label><label>Currency stated in source<input name="currency" required pattern="[A-Za-z]{3}" maxlength="3" placeholder="AED"></label><label>Included for the entire lifecycle horizon?<select name="included" required><option value="">Confirm from the source</option><option value="false">Additional cost</option><option value="true">Already included · do not add again</option></select></label><label>Source label<input name="source_label" required></label><label>Exact supporting passage<textarea name="passage" required rows="3"></textarea></label><label>Evidence basis<select name="evidence_status"><option value="supplier_stated">Supplier statement</option><option value="supported">Reviewed supporting evidence</option></select></label><label>Source observed on (if known)<input name="observed_at" type="date"></label><label>Source valid until<input name="valid_until" type="date"></label><button type="submit" class="button button-primary" ${data.status === 'stopped' ? 'disabled' : ''}>Save cost evidence</button><p class="form-error" role="alert" hidden></p></form></section>` : ''}
    ${(data.documents || []).map((document) => `<div class="document-row"><button class="text-button" data-document="${document.id}" type="button">${e(document.filename)}</button><span class="muted">${e(document.extraction_status)}</span></div>`).join("")}
    <section data-record-section class="editor-section"><h3 class="record-section-heading">Record a sourced claim</h3><form id="evidence-form"><label>Source use<select name="claim_type"><option value="sourcing_claim">Supplier or purchasing fact</option><option value="billing">Provider billing evidence</option></select></label><div class="form-grid"><label>Supplier<select name="supplier_id"><option value="">Whole case</option>${data.suppliers.map((supplier) => `<option value="${supplier.id}">${e(supplier.name)}</option>`).join("")}</select></label><label>Claim key<input name="claim_key" required placeholder="standard, jurisdiction, warranty_years…"></label><label>Value<input name="value" placeholder="Unknown if empty"></label><label>Evidence status<select name="evidence_status"><option value="supplier_stated">Supplier stated</option><option value="supported">Supported</option><option value="unresolved">Unresolved</option><option value="contradicted">Contradicted</option></select></label><label>Source label<input name="source_label" required></label><label>Source observed on (if known)<input name="observed_at" type="date"></label><label>Validity, if stated<input name="valid_until" type="date"></label></div><label>Original passage<textarea name="passage" rows="4" required></textarea></label><label>Scope<input name="scope" value="case" required></label><label>Source reuse permission<select name="confidentiality" title="Choose reusable only when the source rights permit reconsideration in other cases. Every destination viewer still needs native source-case access."><option value="case">This case only</option><option value="reusable">Permitted reuse in authorized cases</option></select></label><label>Source document<select name="document_id"><option value="">Other retained passage</option>${(data.documents || []).map((document) => `<option value="${document.id}">${e(document.filename)}</option>`).join("")}</select></label><label>Supersedes evidence, if applicable<select name="supersedes_id"><option value="">New claim</option>${data.evidence.map((item) => `<option value="${item.id}">${e(item.source_label)} · ${e(humanClaim(item.claim_key))} · v${item.version}</option>`).join("")}</select></label><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Record claim</button><p class="form-error" role="alert" hidden></p></form></section></div>
    <div class="evidence-register">${data.evidence.length ? [evidenceSection(data, "NEEDS REVIEW", "Unresolved or contradicted claims", groups.attention, "attention"), evidenceSection(data, "CURRENT RECORDS", "Recorded claims that have not been superseded", groups.current, "current"), evidenceSection(data, "HISTORY", "Superseded claims retained for traceability", groups.historical, "historical")].join("") : '<p class="empty-note">No evidence record is saved yet.</p>'}</div>
    <section data-record-section id="reusable-knowledge" class="editor-section"><h3 class="record-section-heading">Permitted reusable knowledge</h3>${(data.reusable_knowledge || []).length ? data.reusable_knowledge.map((item) => `<p><strong>${e(item.supplier_name)} · ${e(humanClaim(item.claim_key))}</strong><br>${e(valueText(item.value))} · ${item.fresh ? "Within recorded validity" : "Stale or expired"} · Recheck for this request</p>`).join("") : "<p>No permitted reusable records. Case-confidential evidence and competing quotations remain excluded.</p>"}</section>`;
}

function evidenceSection(data, eyebrow, description, records, tone) {
  if (!records.length) return "";
  return `<section class="evidence-group ${tone}"><div class="evidence-group-heading"><div><span class="eyebrow">${eyebrow}</span><h3>${description}</h3></div><span>${records.length}</span></div>${records.map((item) => evidenceRecord(data, item)).join("")}</section>`;
}

function evidenceRecord(data, item) {
  const supplier = data.suppliers.find((record) => record.id === item.supplier_id);
  return `<article class="evidence-record"><div class="evidence-record-main"><span>${supplier ? `${e(supplier.name)} · ` : ""}${e(item.source_label)} · v${item.version}</span><strong>${e(humanClaim(item.claim_key))}</strong><p>${e(valueText(item.value))}</p></div><div class="evidence-record-state"><span class="evidence-status ${e(item.evidence_status)}">${e(label(item.evidence_status))}</span><small>${e(item.scope)}</small><small>${e(sourceValidityLabel(item.valid_until))}</small></div><button type="button" class="text-button" data-evidence="${item.id}">Inspect source →</button></article>`;
}

function renderRequirements(data) {
  const questions = data.questions
    .filter((question) => question.status === "open" && !question.supplier_id)
    .map((question) => question.question)
    .join("\n");
  return `<form id="requirements-form" class="plain-requirements"><datalist id="requirement-keys">${["quantity", "lead_time_days", "jurisdiction", "standard", "warranty_years"].map((key) => `<option value="${key}">`).join("")}</datalist><div id="requirement-rows">${data.requirements.requirements.map(item => requirementRow(item, data.evidence || [])).join("")}</div><button type="button" class="text-button" data-action="add-requirement">Add requirement</button><label>Unresolved buyer questions · one per line<textarea name="unresolved_questions" rows="3">${e(questions)}</textarea></label><p class="small-note">Removing a question explicitly records it as resolved. Record any factual correction in the requirements above.</p><label>Reason for correction<input name="correction_note" required minlength="3" placeholder="Explain what changed"></label><button class="button button-primary" type="submit" ${data.status === "stopped" ? "disabled" : ""}>Save new requirement version</button><p class="form-error" role="alert" hidden></p></form>`;
}

function renderQuestionForms(data) {
  const open = (data.questions || []).filter(
    (question) => question.status === "open" && !question.supplier_id,
  );
  const answers = (data.questions || []).filter(q => q.status === "resolved" && q.answer && !q.supplier_id);
  const saved = answers.length ? `<section class="buyer-answers"><h3>Your saved answers</h3>${answers.map(q => `<p><strong>${e(q.question)}</strong><br>${e(q.answer)}</p>`).join("")}<p class="small-note">These answers are available to the agents. If an answer changes a purchasing condition, update the requirements above and save a new version.</p></section>` : "";
  if (!open.length) return saved;
  return saved + `<section class="buyer-questions"><h3>Questions needing your judgment</h3>${open.map((question) => `<form class="question-form" data-question="${question.id}"><label><span>${e(question.question)}</span><input name="answer" required placeholder="Record the buyer answer"></label><button class="button button-secondary" type="submit">Save answer</button><p class="form-error" role="alert" hidden></p></form>`).join("")}</section>`;
}

export function requirementRow(item = { key: "", label: "", value: "", mandatory: true, operator: "equals", unit: "" }, sources = []) {
  return `<div class="requirement-row"><label class="requirement-key">Field key<input data-field="key" type="hidden" value="${e(item.key)}" placeholder="quantity" list="requirement-keys"></label><label>Requirement<input data-field="label" required value="${e(item.label)}"></label><label>What is required?<input data-field="value" required value="${e(valueText(item.value))}"></label><label>Rule<select data-field="operator">${[["equals", "Equals"], ["lte", "At most"], ["gte", "At least"], ["contains", "Contains"], ["true", "Required"]].map(([value, text]) => `<option value="${value}" ${value === item.operator ? "selected" : ""}>${text}</option>`).join("")}</select></label><label>Unit<input title="For Money use CODE or CODE / unit, for example AED / hour." data-field="unit" value="${e(item.value_type==='money'?(item.currency||'')+(item.unit?' / '+item.unit:''):item.unit || "")}"></label><label class="checkbox-label"><input type="checkbox" data-field="mandatory" ${item.mandatory ? "checked" : ""}> Mandatory</label><label>Preference weight · ignored for must-haves<input type="number" min="0.001" max="1000" step="any" data-field="weight" value="${e(item.weight ?? "")}"></label><button type="button" class="text-button" data-action="remove-requirement">Remove</button><section data-record-section class="requirement-details"><h3 class="record-section-heading">Type, tolerance and source</h3><div class="form-grid"><label>Value type<select data-field="value_type"><option value="">Existing rule</option>${['text','number','boolean','money'].map(type=>`<option value="${type}" ${item.value_type===type?'selected':''}>${type}</option>`).join('')}</select></label><label>Absolute tolerance · numeric or Money rules<input type="text" inputmode="decimal" data-field="tolerance" value="${e(item.tolerance ?? '')}"></label><label>Requirement valid until<input type="date" data-field="valid_until" value="${e((item.valid_until || '').slice(0,10))}"></label><label>Source retained in this case<select data-field="source_evidence_id"><option value="">Buyer confirmed · no source linked</option>${sources.map(source=>`<option value="${e(source.id)}" ${item.source_evidence_id===source.id?'selected':''}>${e(source.source_label)} · ${e(source.claim_key)}</option>`).join('')}</select></label><label>Source or buyer note<input data-field="source_note" maxlength="500" value="${e(item.source_note || '')}"></label></div><p class="small-note">Tolerance is an absolute amount in the stated unit. Source links record the requirement basis; buyer confirmation remains authoritative. Expired requirements need review.</p></section></div>`;
}

function renderActivity(data) {
  const interventions = data.interventions || [];
  return `<div class="section-rule"></div><div class="section-heading"><h2>Case activity</h2><button type="button" class="text-button" data-action="controller" ${data.status === "stopped" ? "disabled" : ""}>Check current case context</button></div><section data-record-section id="acc-interventions" class="editor-section"><h3 class="record-section-heading">System checks (ACC) · ${interventions.length} recorded</h3>${interventions.length ? `<ol class="activity">${interventions.map((item) => `<li><span class="event-dot"></span><div><strong>${e(label(item.response))}</strong><p>${date(item.created_at)} · ${e(item.reason)}</p></div></li>`).join("")}</ol>` : '<p class="muted">No system intervention is recorded for this case.</p>'}</section><section data-record-section id="case-activity" class="editor-section"><h3 class="record-section-heading">Actions, interventions and recovery history</h3><ol class="activity">${data.activity.map((item) => `<li><span class="event-dot"></span><div><strong>${e(label(item.event_type))}</strong><p>${e(item.actor)} · ${date(item.created_at)}</p><p>${e(Object.entries(item.detail || {}).map(([key, value]) => `${label(key)}: ${valueText(value)}`).join(" · "))}</p></div></li>`).join("")}</ol></section>`;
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
    .filter((item) => item.value_type==='money'||before.get(item.key)?.value_type==='money'?['value','value_type','currency','unit','operator','tolerance'].some(field=>before.get(item.key)?.[field]!==item[field]):valueText(before.get(item.key)?.value) !== valueText(item.value))
    .map((item) => `<div class="change-entry"><time>${date(current.created_at)}</time><div><strong>${e(item.label)}</strong><small>${e(before.get(item.key)?.value_type==='money'?requirementText(before.get(item.key),{includeLabel:false}):valueText(before.get(item.key)?.value))} → ${e(item.value_type==='money'?requirementText(item,{includeLabel:false}):valueText(item.value))} · ${e(current.correction_note || "Buyer correction")}</small></div></div>`)
    .join("");
}

function quotationChanges(data) {
  return data.suppliers.map((supplier) => {
    const latest = latestQuotes(data).get(supplier.id);
    const prior = latest && previousQuote(data, supplier.id, latest.revision);
    if (!latest || !prior) return "";
    const fields = ["unit_price", "quantity", "delivery_charge", "lead_time_days", "minimum_order_quantity", "valid_until"];
    const count = fields.filter((key) => quotationTermChanged(latest, prior, key)).length;
    return count ? `<div class="change-entry"><time>${date(latest.created_at)}</time><div><strong>${e(supplier.name)} · quotation v${latest.revision}</strong><small>${count} recorded commercial ${count === 1 ? "field changed" : "fields changed"}. Inspect the supplier for exact terms and source.</small></div></div>` : "";
  }).join("");
}

function money(value, currency) {
  if (value == null) return "Unknown";
  if (!/^[A-Za-z]{3}$/.test(currency || "")) return `${new Intl.NumberFormat("en-AE").format(value)} · currency unknown`;
  return new Intl.NumberFormat("en-AE", {
    style: "currency",
    currency: currency,
    maximumFractionDigits: 2,
  }).format(value);
}

import {ROLE_ROSTER,roleLabel} from '../agents/roles.js';
import {renderCaseMode} from '../cases/delegation.js';
import {agentAvatar} from "../agents/personas.js?v=20261017-command-final";
import {badgeWork} from "../agents/badges.js?v=20261011-icon-placement";
import { escapeHtml as escape } from "../comparisons/table.js?v=20261006-7";
import {
  date,
  currentTitle,
  decisionState,
  importantRequirements,
  label,
  requirementText,
  supplierFocus,
} from "../cases/presentation.js?v=20261009-buyer-context-2";

const STAGES = [
  ["define", "Define", "Brief"],
  ["explore", "Explore", "Market"],
  ["qualify", "Qualify", "Conditions"],
  ["engage", "Engage", "Terms"],
  ["decide", "Decide", "Package"],
];

const ROLES = [
  ["brief", roleLabel('brief'), "Current instruction"],
  ["research", roleLabel('research'), "Candidate field"],
  ["qualification", roleLabel('qualification'), "Mandatory conditions"],
  ["outreach", roleLabel('outreach'), "Supplier terms"],
  ["comparison", roleLabel('comparison'), "Decision package"],
];

export function recordedJourney(caseData) {
  const completedSteps = new Set(
    Object.entries(caseData.run?.steps || {})
      .filter(([, step]) => ["complete", "completed"].includes(step?.status))
      .map(([key]) => key),
  );
  const activity = caseData.agent_activity || {};
  const assessments = caseData.qualifications || [];
  const hasQualification = assessments.length > 0 || (caseData.suppliers || []).some((supplier) => {
    const focus = supplierFocus(caseData, supplier.id);
    return !["no-quote", "incomplete"].includes(focus.key);
  });
  const recorded = [
    Boolean((caseData.requirements?.requirements || caseData.current_requirements || []).length || caseData.goal_first?.facts?.length || completedSteps.has("brief")),
    Boolean((caseData.suppliers || []).length || activity.research || completedSteps.has("research")),
    Boolean(hasQualification || activity.qualification || completedSteps.has("qualification")),
    Boolean((caseData.messages || []).length || (caseData.quotations || []).length || (caseData.drafts || []).some(draft => ["rfq", "clarification"].includes(draft.surface) && ["proposed", "applied"].includes(draft.status)) || completedSteps.has("outreach")),
    Boolean(caseData.latest_decision_package && !caseData.latest_decision_package.is_stale || completedSteps.has("comparison")),
  ];
  const packageData = caseData.latest_decision_package;
  const buyerQuestions = (caseData.questions || []).some((question) => question.status === "open" && !question.supplier_id);
  const checkRows = assessments.length ? assessments : packageData?.is_stale ? [] : packageData?.comparison || [];
  const currentChecks = checkRows.length > 0 && checkRows.length === (caseData.suppliers || []).length
    && checkRows.every((row) => !row.is_stale && row.gates?.length > 0
      && row.gates.every((gate) => ["pass", "fail"].includes(gate.status)));
  const completed = [
    caseData.goal_first ? Boolean(caseData.goal_first.confirmed_requirement_version != null && caseData.goal_first.confirmed_requirement_version === caseData.active_requirement_version && !buyerQuestions) : recorded[0] && !buyerQuestions,
    completedSteps.has("research") || activity.research?.status === "ready_for_qualification",
    Boolean(currentChecks),
    Boolean((caseData.messages || []).some((message) =>
      message.direction === "outbound" && message.status === "sent"
      || message.direction === "inbound" && message.status === "reviewed")),
    Boolean(packageData && !packageData.is_stale && packageData.status === "decision_ready" && !buyerQuestions),
  ];
  const lastRecorded = recorded.lastIndexOf(true);
  return { recorded, completed, current: Math.max(0, lastRecorded) };
}

// Reuse Command's execution/role/lease checks. A saved running label is not live work.
export function caseRoleIsWorking(caseData, key) {
  const role = ROLES.find(([stage]) => stage === key);
  if (!role) return false;
  const step = caseData.agent_activity?.[key] || caseData.run?.steps?.[key]
    || (caseData.run?.status === "running" && caseData.run?.stage === key ? {status:"running"} : {});
  return badgeWork({stage:key,name:role[1],current:{item:caseData,step}}).working;
}

export function renderCaseJourney(caseData, motion = {}, preferences = {}) {
  const journey = recordedJourney(caseData);
  const outcomes = ["Requirements confirmed", "Search completed", "Checks complete", "Communication recorded", "Decision ready"];
  return `<p class="case-work-areas-caption">Case records · work areas can be used independently</p><nav class="case-journey-rail independent-areas" aria-label="Case work areas">${STAGES.map(([key, name, output], index) => {
    const state = journey.completed[index] ? "complete" : journey.recorded[index] ? "recorded" : "not-recorded";
    const status = journey.completed[index] ? outcomes[index] : journey.recorded[index] ? "Case records available" : "No records yet";
    const observed = motion.stage === key || motion.stage === ROLES[index]?.[0];
    const live = caseRoleIsWorking(caseData, ROLES[index][0]);
    return `<button type="button" class="journey-stage ${state} ${observed ? "observed-change" : ""} ${live ? "is-live" : ""}" data-agent-stage="${ROLES[index][0]}" title="${ROLES[index][1]}" data-view="agent-${ROLES[index][0]}" aria-label="${name}: ${live ? "Working · incomplete" : status}">${agentAvatar(ROLES[index][0],preferences,"case-journey-photo")}<span><strong>${name}</strong><small>${live ? "Working · incomplete" : `${output} · ${status}`}</small></span><i aria-hidden="true">${live ? '<span class="case-live-dots"><b></b><b></b><b></b></span>' : journey.completed[index] ? "✓" : journey.recorded[index] ? "•" : "—"}</i></button>`;
  }).join("")}</nav>`;
}

export function renderCaseNavigation(caseData, {specialist=false,enabled=true,motion={},preferences={}}={}) {
  return renderCaseMode(caseData,{enabled,compact:specialist})
    +(specialist?'':renderCaseJourney(caseData,motion,preferences));
}

export function renderWorkflow(caseData, { motion = {} } = {}) {
  const waits = Object.entries(caseData.run?.state?.waiting || {});
  const journey = recordedJourney(caseData);
  return `<section id="case-workflow" class="execution" aria-label="Case progress"><div class="execution-heading"><div><span class="eyebrow">CASE PROGRESS</span><h2>One commercial thread from request to decision</h2><span>Recorded work only · four specialist roles · evidence stays attached</span></div></div>
    <div class="workflow-summary">${summary(caseData)}</div>
    <div class="case-motion" data-recorded-stages="${journey.recorded.filter(Boolean).length}">
      ${outcomeCard(caseData)}
      <span class="motion-connector" aria-hidden="true">→</span>
      ${supplierField(caseData, motion)}
      <span class="motion-connector" aria-hidden="true">→</span>
      ${commercialOutcome(caseData, motion)}
    </div>
    <div class="workflow-roles">${ROLE_ROSTER.map((owner,index)=>{const indices=owner.capabilities.map(cap=>ROLES.findIndex(([key])=>key===cap)).filter(i=>i>=0);return role(caseData,owner.stage,owner.name,indices.map(i=>ROLES[i][2]).join(' / '),index,motion,indices.some(i=>journey.recorded[i]),indices.every(i=>journey.completed[i]));}).join("")}</div>
    ${latestActivity(caseData)}
    <div class="workflow-detail"><div class="workflow-returns"><span>Recorded supplier reply</span><span aria-hidden="true">→</span><span>Qualification</span><span aria-hidden="true">→</span><span>Commercial comparison</span><small>Replies return to the recorded case. Saqr does not infer a transition that is absent from the record.</small></div>${waits.length ? `<div class="supplier-waits"><strong>Supplier waits</strong>${waits.map(([supplierId, wait]) => `<div><span class="wait-dot"></span><span>${escape(supplierName(caseData, supplierId))}<small>${escape(readable(wait.intent) || "Awaiting supplier information")} · due ${date(wait.due)}</small></span></div>`).join("")}</div>` : `<p class="workflow-empty">${caseData.run ? escape(caseData.run.reason || "No supplier wait is recorded.") : "No run recorded. Historical evidence and decisions remain available."}</p>`}</div>
    <p class="workflow-truth">Stages show saved records. A tick requires a confirmed brief, a completed search, resolved condition checks, actual communication or a ready decision. Uploading an offer does not complete the other agents. This view does not expose hidden reasoning or estimate unrecorded progress.</p></section>`;
}

function summary(caseData) {
  const run = caseData.run;
  if (caseData.status === "stopped") return `<span class="workflow-mark stopped">■</span><strong>Stopped</strong><small>Pending actions remain cancelled.</small>`;
  if (!run) return `<span class="workflow-mark">—</span><strong>Case record</strong><small>Review the saved commercial state.</small>`;
  return `<span class="workflow-mark ${["running", "queued"].includes(run.status) ? "active" : ""}">●</span><strong>${escape(label(run.status))}</strong><small>${escape(run.reason || `Current stage: ${label(run.stage)}`)}</small>${run.next_due_at ? `<time>Next due ${date(run.next_due_at)}</time>` : ""}`;
}

function outcomeCard(caseData) {
  const requirements = importantRequirements(caseData, 3);
  return `<article class="motion-card buyer-outcome"><span class="eyebrow">BUYER OUTCOME</span><h3>${escape(currentTitle(caseData))}</h3><ul>${requirements.length ? requirements.map((item) => `<li><strong>${escape(item.label)}</strong><span>${escape(requirementText(item, { includeLabel: false }))}</span></li>`).join("") : "<li><span>No structured requirement recorded</span></li>"}</ul><button class="text-button" type="button" data-view="requirements">Open current instruction →</button></article>`;
}

function supplierField(caseData, motion) {
  if (!(caseData.suppliers || []).length)
    return `<article class="motion-card supplier-field"><span class="eyebrow">SUPPLIER FIELD</span><h3>No candidates recorded</h3><p>Explore permitted sources, then attach evidence to each candidate.</p><button class="text-button" type="button" data-view="suppliers">Open supplier workbench →</button></article>`;
  return `<article class="motion-card supplier-field ${motion.quote || motion.inbound ? "observed-panel" : ""}"><span class="eyebrow">SUPPLIER FIELD</span><h3>${caseData.suppliers.length} ${caseData.suppliers.length === 1 ? "candidate" : "candidates"} in the same case</h3><div class="motion-suppliers">${caseData.suppliers.slice(0, 3).map((supplier) => {
    const focus = supplierFocus(caseData, supplier.id);
    return `<button type="button" data-open-supplier="${supplier.id}"><strong>${escape(supplier.name)}</strong><span class="supplier-state ${escape(focus.tone)}">${escape(focus.label)}</span><small>${escape(focus.title)}</small></button>`;
  }).join("")}</div><button class="text-button" type="button" data-view="suppliers">Manage supplier field →</button></article>`;
}

function commercialOutcome(caseData, motion) {
  const decision = decisionState(caseData);
  const recommendation = caseData.latest_decision_package?.recommendation;
  return `<article class="motion-card commercial-outcome ${motion.comparison ? "observed-panel" : ""}"><span class="eyebrow">COMMERCIAL OUTCOME</span><h3>${escape(decision.label)}</h3><p>${escape(recommendation?.supplier_name ? `${recommendation.supplier_name} · ${recommendation.reason || "Review the current recorded recommendation."}` : outcomeExplanation(caseData, decision))}</p><div class="authority-line"><span aria-hidden="true">◆</span><span><strong>Buyer authority</strong><small>No purchase authority delegated</small></span></div><button class="text-button" type="button" data-view="decision">Open decision package →</button></article>`;
}

function outcomeExplanation(caseData, decision) {
  if (decision.key === "historical") return "Refresh the comparison against the current request and source versions.";
  if (caseData.status === "stopped") return "The case is stopped. Saved records remain available for inspection.";
  return "Resolve unsupported conditions before making a commercial decision.";
}

function role(caseData, key, name, output, index, motion, recorded, completed) {
  const step = caseData.agent_activity?.[key] || caseData.run?.steps?.[key];
  const current = step?.status === "running" || caseData.run?.status === "running" && caseData.run?.stage === key;
  const changed = motion.stage === key;
  const state = step?.status || (current ? "active" : recorded ? "recorded" : "not-recorded");
  return `<article class="workflow-role ${escape(state)} ${recorded ? "recorded" : ""} ${current ? "current" : ""} ${changed ? "observed-change" : ""}"><span class="role-index">0${index + 1}</span><span class="role-mark" aria-hidden="true">${completed ? "✓" : current ? "●" : "○"}</span><div><strong>${name}</strong><small>${escape(completed ? "Complete" : current ? "Current role · incomplete" : recorded ? "Recorded · incomplete" : "Not recorded")}</small><p>${step?.detail ? escape(readable(step.detail)) : output}</p></div></article>`;
}

function latestActivity(caseData) {
  const event = caseData.activity?.[0] || caseData.latest_activity;
  if (!event) return "";
  return `<div class="workflow-event"><span class="event-pulse" aria-hidden="true"></span><span><strong>Latest recorded change</strong><small>${escape(label(event.event_type || event.type || "case event"))} · ${date(event.created_at)}</small></span><button class="text-button" type="button" data-action="open-activity">Open record →</button></div>`;
}

function supplierName(caseData, supplierId) {
  return caseData.suppliers?.find((supplier) => supplier.id === supplierId)?.name || "Recorded supplier";
}

function readable(value) {
  if (value == null) return "";
  if (typeof value !== "object") return String(value);
  return Object.entries(value)
    .map(([key, item]) => `${label(key)}: ${typeof item === "object" ? JSON.stringify(item) : item}`)
    .join(" · ");
}

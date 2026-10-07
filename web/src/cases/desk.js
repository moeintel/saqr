import { escapeHtml as escape } from "../comparisons/table.js";
import {
  caseBucket,
  currentTitle,
  label,
  nextAction,
  workState,
} from "./presentation.js";

const FILTERS = ["All", "Needs you", "In progress", "Ready", "Waiting"];
const ORDER = ["Needs you", "Ready", "In progress", "Waiting", "Not started", "Stopped"];
const LIVE_RUN_STATES = new Set(["queued", "running", "waiting", "needs_buyer", "blocked"]);

export const SOURCING_AGENTS = [
  { stage: "brief", name: "Sourcing Brief Agent", short: "Brief" },
  { stage: "research", name: "Market Research Agent", short: "Research" },
  { stage: "qualification", name: "Qualification Agent", short: "Qualification" },
  { stage: "outreach", name: "Outreach & Negotiation Agent", short: "Negotiation" },
  { stage: "comparison", name: "Commercial Comparison Agent", short: "Comparison" },
];

const REGIONS = [
  { name: "Abu Dhabi", id: "AEAZ", x: 576, y: 575 },
  { name: "Dubai", id: "AEDU", x: 762, y: 317 },
  { name: "Sharjah", id: "AESH", x: 843, y: 265 },
  { name: "Ajman", id: "AEAJ", x: 787, y: 150 },
  { name: "Umm Al Quwain", id: "AEUQ", x: 800, y: 108 },
  { name: "Ras Al Khaimah", id: "AERK", x: 893, y: 74 },
  { name: "Fujairah", id: "AEFU", x: 947, y: 177 },
];

const REGION_ALIASES = [
  ["abu dhabi", "Abu Dhabi"],
  ["dubai", "Dubai"],
  ["dubay", "Dubai"],
  ["sharjah", "Sharjah"],
  ["ajman", "Ajman"],
  ["umm al quwain", "Umm Al Quwain"],
  ["umm al qaywayn", "Umm Al Quwain"],
  ["ras al khaimah", "Ras Al Khaimah"],
  ["ras al khaymah", "Ras Al Khaimah"],
  ["rak", "Ras Al Khaimah"],
  ["fujairah", "Fujairah"],
  ["fujayrah", "Fujairah"],
];

function scenarioCase({
  id,
  title,
  description,
  category,
  jurisdiction,
  time,
  stage,
  status,
  reason,
  steps,
  suppliers,
  openQuestions = 0,
  replies = 0,
  decisionReady = false,
}) {
  return {
    id: `scenario-${id}`,
    title,
    description,
    category,
    jurisdiction,
    status: "active",
    data_label: "development_fixture",
    updated_at: `2026-10-06T${time}:00+04:00`,
    activity_time: time,
    active_requirement_version: 1,
    supplier_count: suppliers,
    suppliers: Array.from({ length: suppliers }, (_, index) => ({ id: `${id}-supplier-${index + 1}` })),
    quotations: [],
    questions: [],
    open_question_count: openQuestions,
    replies_needing_review: replies,
    run: { stage, status, reason, steps },
    latest_decision_package: decisionReady
      ? {
          is_stale: false,
          status: "decision_ready",
          comparison: [{ eligible: true }],
          recommendation: {
            supplier_name: "Illustrative supplier",
            reason: "Current illustrative evidence supports buyer review.",
            buyer_authority: "Buyer decides",
          },
        }
      : null,
  };
}

// These fixtures make the command surface inspectable without writing fake records to storage.
export const SCENARIO_CASES = [
  scenarioCase({
    id: "photography",
    title: "Two professional event photographers",
    description: "Leadership event coverage with overtime and backup-equipment terms still unresolved.",
    category: "professional-services",
    jurisdiction: "Abu Dhabi, UAE",
    time: "14:35",
    stage: "outreach",
    status: "needs_buyer",
    reason: "Approve, edit or hold the proposed overtime counteroffer.",
    replies: 1,
    suppliers: 3,
    steps: {
      brief: { status: "complete", detail: "Event scope and access window confirmed." },
      research: { status: "complete", detail: "Twelve providers screened." },
      qualification: { status: "complete", detail: "Three providers passed evidence checks." },
      outreach: { status: "needs_buyer", detail: "Overtime changed from AED 450 to AED 600." },
      comparison: { status: "incomplete", detail: "Two final offers still contain missing terms." },
    },
  }),
  scenarioCase({
    id: "docks",
    title: "500 USB-C docking stations",
    description: "Authorized distributor coverage, warranty evidence and stock availability are being checked.",
    category: "technology-hardware",
    jurisdiction: "Dubai, UAE",
    time: "14:22",
    stage: "research",
    status: "running",
    reason: "Scanning permitted distributor sources and current stock evidence.",
    suppliers: 7,
    steps: {
      brief: { status: "complete", detail: "Ports, power delivery and quantity recorded." },
      research: { status: "running", detail: "Two new distributor sources are being verified." },
    },
  }),
  scenarioCase({
    id: "chairs",
    title: "250 ergonomic task chairs",
    description: "Shortlisted suppliers require verifiable EN 1335 support before outreach.",
    category: "workplace-furniture",
    jurisdiction: "Sharjah, UAE",
    time: "14:12",
    stage: "qualification",
    status: "blocked",
    reason: "Hold two suppliers until their EN 1335 evidence is verified.",
    suppliers: 5,
    steps: {
      brief: { status: "complete", detail: "Quantity, delivery and standard recorded." },
      research: { status: "complete", detail: "Five plausible suppliers identified." },
      qualification: { status: "blocked", detail: "Two certificates could not be verified." },
    },
  }),
  scenarioCase({
    id: "chargers",
    title: "Fleet EV charging installation",
    description: "Site capacity and civil-work responsibility need buyer confirmation before research.",
    category: "facilities-services",
    jurisdiction: "Abu Dhabi, UAE",
    time: "13:58",
    stage: "brief",
    status: "needs_buyer",
    reason: "Confirm available electrical capacity and site-work boundaries.",
    openQuestions: 2,
    suppliers: 0,
    steps: {
      brief: { status: "needs_buyer", detail: "Electrical capacity and site works remain unresolved." },
    },
  }),
  scenarioCase({
    id: "catering",
    title: "Executive summit catering",
    description: "Menu revisions are received; allergen documentation remains incomplete.",
    category: "hospitality-services",
    jurisdiction: "Dubai, UAE",
    time: "13:41",
    stage: "outreach",
    status: "waiting",
    reason: "Waiting for two suppliers to provide current allergen schedules.",
    suppliers: 4,
    steps: {
      brief: { status: "complete", detail: "Guest count, format and service window confirmed." },
      research: { status: "complete", detail: "Four event caterers shortlisted." },
      qualification: { status: "complete", detail: "Capacity and licensing evidence checked." },
      outreach: { status: "waiting", detail: "Allergen schedules requested from two suppliers." },
    },
  }),
  scenarioCase({
    id: "translation",
    title: "Arabic-English interpretation team",
    description: "Research is mapping interpreters with government-event and technical-domain experience.",
    category: "professional-services",
    jurisdiction: "Ajman, UAE",
    time: "13:18",
    stage: "research",
    status: "running",
    reason: "Expanding the supplier field within the approved professional-services sources.",
    suppliers: 6,
    steps: {
      brief: { status: "complete", detail: "Languages, dates and attendance mode confirmed." },
      research: { status: "running", detail: "Six relevant interpreters and agencies identified." },
    },
  }),
  scenarioCase({
    id: "ppe",
    title: "1,200 industrial safety kits",
    description: "Commercial comparison is complete for suppliers with current conformity evidence.",
    category: "safety-equipment",
    jurisdiction: "Ras Al Khaimah, UAE",
    time: "12:54",
    stage: "comparison",
    status: "complete",
    reason: "A decision-ready package is available for buyer review.",
    suppliers: 4,
    decisionReady: true,
    steps: {
      brief: { status: "complete", detail: "Kit composition and quantities confirmed." },
      research: { status: "complete", detail: "Four suppliers screened." },
      qualification: { status: "complete", detail: "Current conformity evidence linked." },
      outreach: { status: "complete", detail: "Final commercial terms received." },
      comparison: { status: "complete", detail: "Three supported offers normalized." },
    },
  }),
  scenarioCase({
    id: "drone",
    title: "Industrial drone inspection service",
    description: "Qualification is waiting for aviation permissions and insurance documents.",
    category: "technical-services",
    jurisdiction: "Fujairah, UAE",
    time: "12:31",
    stage: "qualification",
    status: "waiting",
    reason: "Waiting for current operating permission and liability-cover evidence.",
    suppliers: 3,
    steps: {
      brief: { status: "complete", detail: "Inspection zones and outputs confirmed." },
      research: { status: "complete", detail: "Three operators shortlisted." },
      qualification: { status: "waiting", detail: "Permission and insurance evidence requested." },
    },
  }),
  scenarioCase({
    id: "venue",
    title: "Three-day leadership training venue",
    description: "The brief is queued with capacity, breakout-room and accommodation requirements.",
    category: "venue-services",
    jurisdiction: "Umm Al Quwain, UAE",
    time: "12:06",
    stage: "brief",
    status: "queued",
    reason: "Structuring the venue brief and mandatory service conditions.",
    suppliers: 0,
    steps: {
      brief: { status: "queued", detail: "Brief structure is queued for review." },
    },
  }),
  scenarioCase({
    id: "cold-chain",
    title: "Temperature-controlled courier contract",
    description: "Final offers are comparable, but liability limits require commercial judgment.",
    category: "logistics-services",
    jurisdiction: "Abu Dhabi, UAE",
    time: "11:42",
    stage: "comparison",
    status: "needs_buyer",
    reason: "Choose whether to accept or counter the proposed liability cap.",
    suppliers: 4,
    steps: {
      brief: { status: "complete", detail: "Routes, temperature range and volumes confirmed." },
      research: { status: "complete", detail: "Four licensed operators identified." },
      qualification: { status: "complete", detail: "Cold-chain controls supported by evidence." },
      outreach: { status: "complete", detail: "Final revised offers received." },
      comparison: { status: "needs_buyer", detail: "Liability limits differ materially." },
    },
  }),
];

export function orderedCases(cases, filter = "All") {
  return [...cases]
    .filter((item) => filter === "All" || caseBucket(item) === filter)
    .sort((a, b) => {
      const bucket = ORDER.indexOf(caseBucket(a)) - ORDER.indexOf(caseBucket(b));
      return bucket || new Date(b.updated_at) - new Date(a.updated_at);
    });
}

export function recordedEmirate(item) {
  const recordedRegion = item?.location?.region;
  const exactRegions = {
    abu_dhabi: "Abu Dhabi", dubai: "Dubai", sharjah: "Sharjah", ajman: "Ajman",
    umm_al_quwain: "Umm Al Quwain", ras_al_khaimah: "Ras Al Khaimah", fujairah: "Fujairah",
  };
  if (recordedRegion in exactRegions) return exactRegions[recordedRegion];
  if (item?.location) return null;
  const jurisdiction = String(item?.jurisdiction || "").trim().toLowerCase();
  if (!jurisdiction || jurisdiction === "uae" || jurisdiction === "united arab emirates" || jurisdiction === "not specified") return null;
  return REGION_ALIASES.find(([alias]) => jurisdiction.includes(alias))?.[1] || null;
}

export function recordedAgentStep(item, stage) {
  const run = item?.run;
  if (!run) return null;
  const saved = run.steps?.[stage];
  if (run.stage === stage) {
    return {
      status: run.status || saved?.status || "recorded",
      detail: run.reason || saved?.detail || "Recorded workflow activity",
    };
  }
  return saved ? { status: saved.status || "recorded", detail: saved.detail || "Recorded workflow activity" } : null;
}

export function agentPortfolio(cases) {
  return SOURCING_AGENTS.map((agent) => {
    const assignments = cases
      .map((item) => ({ item, step: recordedAgentStep(item, agent.stage) }))
      .filter(({ step }) => step);
    const active = assignments.filter(({ item, step }) => item.data_label === "development_fixture"
      ? LIVE_RUN_STATES.has(step.status)
      : item.execution?.confirmed_executing_role === agent.name);
    const buyer = assignments.filter(({ step }) => step.status === "needs_buyer");
    const current = active[0] || assignments[0] || null;
    return { ...agent, assignments, active, buyer, current };
  });
}

function normalizeView(view, loadError) {
  if (typeof view === "string") {
    return { filter: view, region: "all", agent: "all", caseId: "all", mode: "recorded", loadError };
  }
  return {
    filter: view?.filter || "All",
    region: view?.region || "all",
    agent: view?.agent || "all",
    caseId: view?.caseId || "all",
    mode: view?.mode === "scenario" ? "scenario" : "recorded",
    summary: view?.summary || null,
    activity: view?.activity || null,
    playFalcon: view?.playFalcon === true,
    loadError: view?.loadError || loadError || null,
  };
}

function regionCounts(cases) {
  const counts = Object.fromEntries(REGIONS.map(({ name }) => [name, 0]));
  for (const item of cases) {
    const region = recordedEmirate(item);
    if (region) counts[region] += 1;
  }
  return counts;
}

function currentRecordedCases(cases, summary) {
  const snapshotStale = summary?.as_of
    ? Date.now() - new Date(summary.as_of).getTime() > 10_000
    : false;
  return cases.map((item) => {
    const execution = item.execution;
    if (!execution?.case_processing) return item;
    const leaseExpired = execution.lease_until
      ? new Date(execution.lease_until).getTime() <= Date.now()
      : true;
    if (!leaseExpired && !snapshotStale) return item;
    return {
      ...item,
      execution: {
        ...execution,
        state: "recorded",
        case_processing: false,
        lease_expired: leaseExpired,
        label: leaseExpired
          ? `Execution unconfirmed · recovery needed · last recorded stage: ${execution.recorded_stage}`
          : `Snapshot stale · last recorded stage: ${execution.recorded_stage}`,
      },
    };
  });
}

const MAP_COMMAND_HUB = { x: 430, y: 684 };
const MAP_AGENT_OFFSETS = [
  { x: -34, y: -42 },
  { x: 18, y: -46 },
  { x: 34, y: 8 },
  { x: -48, y: 12 },
  { x: 4, y: 36 },
];

function renderMap(selectedRegion, counts, mode, agents) {
  const stateLabel = mode === "scenario" ? "illustrative" : "recorded";
  const regions = REGIONS.map(({ name, id, x, y }, index) => {
    const selected = selectedRegion === name;
    const count = counts[name];
    const beacon = count
      ? `<circle class="regional-map-halo" cx="${x}" cy="${y}" r="15" style="animation-delay:${index * 120}ms"></circle><circle class="regional-map-core" cx="${x}" cy="${y}" r="7"></circle>${count > 1 ? `<text class="regional-map-count" x="${x + 12}" y="${y + 5}">${count}</text>` : ""}`
      : `<circle class="regional-map-core" cx="${x}" cy="${y}" r="4"></circle>`;
    return `<g class="regional-map-region" role="button" tabindex="0" style="--scan-delay:${(y / 788 * 4.8).toFixed(2)}s" data-desk-region="${escape(name)}" data-selected="${String(selected)}" data-has-cases="${String(count > 0)}" aria-label="${escape(name)} · ${count} ${stateLabel} ${count === 1 ? "case" : "cases"}"><use href="/src/assets/uae-emirates.svg#${id}"></use>${beacon}<text x="${x}" y="${y - 18}">${escape(name)}</text></g>`;
  }).join("");
  const assignedAgents = (mode === "scenario" ? agents : []).flatMap((agent, index) => {
    const regionName = agent.current ? recordedEmirate(agent.current.item) : null;
    const region = REGIONS.find((item) => item.name === regionName);
    if (!region) return [];
    return [{ agent, index, region, offset: MAP_AGENT_OFFSETS[index] }];
  });
  const routes = assignedAgents.map(({ agent, index, region }) => {
    const bendX = (MAP_COMMAND_HUB.x + region.x) / 2 + (index - 2) * 22;
    const bendY = Math.min(MAP_COMMAND_HUB.y, region.y) - 105 - index * 8;
    return `<path class="regional-agent-route" data-agent-stage="${agent.stage}" style="--route-delay:${index * 180}ms" d="M ${MAP_COMMAND_HUB.x} ${MAP_COMMAND_HUB.y} Q ${bendX.toFixed(1)} ${bendY.toFixed(1)} ${region.x} ${region.y}"></path>`;
  }).join("");
  const agentMarkers = assignedAgents.map(({ agent, region, offset }) => {
    const state = agentState(agent);
    return `<foreignObject class="regional-map-agent-object" x="${region.x + offset.x - 24}" y="${region.y + offset.y - 24}" width="48" height="48"><button xmlns="http://www.w3.org/1999/xhtml" class="regional-map-agent" type="button" data-desk-agent="${agent.stage}" data-agent-stage="${agent.stage}" data-tone="${state.tone}" aria-label="Follow ${escape(agent.name)} · ${escape(state.title)}"><span class="agent-role-icon" aria-hidden="true"></span></button></foreignObject>`;
  }).join("");
  return `<svg class="regional-map" viewBox="0 0 1000 788" role="group" aria-labelledby="regional-map-title regional-map-description"><title id="regional-map-title">United Arab Emirates sourcing field</title><desc id="regional-map-description">Choose an emirate or specialist to inspect ${stateLabel} case assignments. UAE-wide recorded cases are not assigned to a region.</desc><g class="regional-route-layer" aria-hidden="true"><circle class="regional-command-hub" cx="${MAP_COMMAND_HUB.x}" cy="${MAP_COMMAND_HUB.y}" r="7"></circle></g>${regions}<g class="regional-route-layer" aria-hidden="true">${routes}</g><g class="regional-map-agent-layer">${agentMarkers}</g></svg>`;
}

function agentState(agent) {
  if (!agent.current) return { tone: "standby", title: "Standby", detail: "No recorded assignment" };
  const { status, detail } = agent.current.step;
  const recordedCase = agent.current.item.data_label !== "development_fixture";
  if (recordedCase && status === "running") {
    return {
      tone: "recorded",
      title: agent.current.item.execution?.case_processing ? "Case processing" : "Last recorded stage",
      detail: `${detail} The executing specialist role is not confirmed.`,
    };
  }
  const titles = {
    queued: "Queued",
    running: "Working now",
    waiting: "Waiting on supplier",
    needs_buyer: "Needs buyer",
    blocked: "Blocked safely",
    complete: "Recorded complete",
    incomplete: "Terms incomplete",
  };
  const tone = status === "needs_buyer" || status === "blocked" ? "attention" : LIVE_RUN_STATES.has(status) ? "active" : "recorded";
  return { tone, title: titles[status] || label(status), detail };
}

function renderAgent(agent, selected) {
  const state = agentState(agent);
  const assignment = agent.current?.item;
  const count = `${agent.assignments.length} ${agent.assignments.length === 1 ? "assignment" : "assignments"}`;
  return `<button class="regional-agent" type="button" data-desk-agent="${agent.stage}" data-agent-stage="${agent.stage}" aria-pressed="${String(selected)}" data-tone="${state.tone}"><span class="agent-role-icon" aria-hidden="true"></span><span class="regional-agent-copy"><strong>${escape(agent.name)}</strong><small>${escape(state.title)} · ${count}${assignment ? ` · ${escape(currentTitle(assignment))}` : ""}</small><span class="regional-agent-detail">${escape(state.detail)}</span></span><span class="regional-agent-state" aria-hidden="true"></span></button>`;
}

function renderFieldCase(item, index, options) {
  const work = workState(item);
  const action = nextAction(item);
  const region = recordedEmirate(item) || "UAE-wide · emirate not specified";
  const target = `data-desk-case="${item.id}" aria-pressed="${String(options.caseId === item.id)}"`;
  return `<button class="field-case" type="button" ${target}><span class="field-case-index">${String(index + 1).padStart(2, "0")}</span><span class="field-case-copy"><small>${escape(region)} · ${escape(label(item.category))}</small><strong>${escape(currentTitle(item))}</strong><span>${escape(action.title)}</span></span><span class="field-case-state" data-tone="${escape(work.tone)}">${escape(work.label)}</span><span class="field-case-open" aria-hidden="true">→</span></button>`;
}

function focusContent(cases, agents, options) {
  const selectedCase = cases.find((item) => item.id === options.caseId);
  if (selectedCase) {
    const action = nextAction(selectedCase);
    return {
      kicker: "CURRENT FOCUS · CASE",
      title: currentTitle(selectedCase),
      description: selectedCase.description,
      action: action.title,
      item: selectedCase,
    };
  }
  if (options.agent !== "all") {
    const agent = agents.find((item) => item.stage === options.agent);
    const state = agentState(agent);
    return {
      kicker: "CURRENT FOCUS · SPECIALIST",
      title: agent.name,
      description: options.mode === "scenario"
        ? `${agent.assignments.length} assignments · ${agent.active.length} active across the field.`
        : `${agent.assignments.length} recorded case assignments. Live role execution is shown only when confirmed.`,
      action: state.detail,
      item: agent.current?.item || null,
    };
  }
  if (options.region !== "all") {
    const regionalCases = cases.filter((item) => recordedEmirate(item) === options.region);
    const priority = orderedCases(regionalCases)[0];
    return {
      kicker: "CURRENT FOCUS · REGION",
      title: options.region,
      description: `${regionalCases.length} ${options.mode === "scenario" ? "illustrative" : "recorded"} ${regionalCases.length === 1 ? "case" : "cases"} in this field.`,
      action: priority ? nextAction(priority).title : "No regional case activity is available.",
      item: priority || null,
    };
  }
  const priority = orderedCases(cases)[0];
  return {
    kicker: "CURRENT FOCUS · PORTFOLIO",
    title: options.mode === "scenario" ? "Ten sourcing missions" : `${cases.length} recorded ${cases.length === 1 ? "case" : "cases"}`,
    description: options.mode === "scenario"
      ? "Five specialist agents are researching, qualifying and advancing commercial work across all seven Emirates."
      : "Select a region, specialist or case to inspect the evidence-backed operating state.",
    action: priority ? nextAction(priority).title : "Create a sourcing request to begin the field.",
    item: priority || null,
  };
}

function flowTone(status) {
  if (["needs_buyer", "blocked"].includes(status)) return "attention";
  if (["queued", "running"].includes(status)) return "current";
  if (status === "waiting" || status === "incomplete") return "waiting";
  if (status === "complete") return "complete";
  return "idle";
}

function renderWorkflow(focusItem, agents) {
  const steps = SOURCING_AGENTS.map((agent) => {
    const saved = focusItem ? recordedAgentStep(focusItem, agent.stage) : agent.current?.step;
    const status = saved?.status || "idle";
    return `<span class="regional-flow-step" data-agent-stage="${agent.stage}" data-tone="${flowTone(status)}"><i aria-hidden="true"></i><b>${escape(agent.short)}</b><small>${escape(status === "idle" ? "Standby" : label(status))}</small></span>`;
  }).join("");
  return `<div class="regional-workflow-rail">${steps}</div>`;
}

function renderActivity(item, options) {
  const stage = SOURCING_AGENTS.find((agent) => agent.stage === item.run?.stage);
  const target = options.mode === "scenario" ? `data-desk-case="${item.id}"` : `data-case="${item.id}" data-view="desk"`;
  return `<button class="regional-activity" type="button" data-agent-stage="${stage?.stage || "brief"}" ${target}><time>${escape(item.activity_time || "—")}</time><span><small>${escape(recordedEmirate(item) || "UAE-wide")} · ${escape(stage?.short || "Case")}</small><strong>${escape(currentTitle(item))}</strong><em>${escape(item.run?.reason || nextAction(item).title)}</em></span><i aria-hidden="true">→</i></button>`;
}

function renderRecordedActivity(activity) {
  return (activity?.items || []).slice(0, 3).map((item) => `<button class="regional-audit-event" type="button" data-case="${escape(item.case_id)}" data-view="desk"><span>${escape(label(item.event_type))}</span><strong>${escape(item.case_title)}</strong><time>${escape(item.created_at || "Time not recorded")}</time></button>`).join("");
}

export function renderSourcingDesk(cases, view = {}, loadError = null) {
  const options = normalizeView(view, loadError);
  const sourceCases = options.mode === "scenario"
    ? SCENARIO_CASES
    : currentRecordedCases(cases, options.summary);
  const unavailable = options.mode === "recorded" && Boolean(options.loadError) && !sourceCases.length;
  const agents = agentPortfolio(sourceCases);
  const regions = regionCounts(sourceCases);
  const rows = orderedCases(sourceCases, options.filter)
    .filter((item) => options.region === "all" || recordedEmirate(item) === options.region)
    .filter((item) => options.agent === "all" || recordedAgentStep(item, options.agent));
  const openCases = options.mode === "recorded" && options.summary ? options.summary.counts.cases : sourceCases.filter((item) => item.status !== "stopped").length;
  const activeCases = options.mode === "recorded"
    ? sourceCases.filter((item) => item.execution?.case_processing).length
    : sourceCases.filter((item) => LIVE_RUN_STATES.has(item.run?.status)).length;
  const activeAgents = options.mode === "recorded" && options.summary ? options.summary.roles.filter((role) => role.assignments).length : agents.filter((agent) => agent.active.length).length;
  const needsBuyer = sourceCases.filter((item) => caseBucket(item) === "Needs you").length;
  const explicitRegions = Object.values(regions).reduce((sum, count) => sum + count, 0);
  const selectedAgent = SOURCING_AGENTS.find((agent) => agent.stage === options.agent);
  const focus = unavailable
    ? { kicker: "CASE DATA UNAVAILABLE", title: "Saved cases could not be loaded", description: "The current portfolio and agent assignments are unknown until the case list refreshes.", action: "Retry loading before relying on this field." }
    : focusContent(sourceCases, agents, options);
  const fieldTitle = selectedAgent
    ? `${selectedAgent.name} · ${options.mode === "scenario" ? "illustrative" : "recorded"} assignments`
    : options.region === "all"
      ? `${rows.length} ${options.mode === "scenario" ? "illustrative" : "recorded"} sourcing ${rows.length === 1 ? "case" : "cases"}`
      : `${options.region} · ${options.mode === "scenario" ? "illustrative" : "recorded"} cases`;
  const fieldNote = selectedAgent
    ? "The field now follows this specialist across every assigned case."
    : options.region === "all"
      ? "Select a case, region or specialist to follow its exact operating context."
      : `Only cases whose jurisdiction names ${options.region} appear here.`;
  const truthLabel = options.mode === "scenario" ? "INTERACTIVE SCENARIO" : unavailable ? "RECORDED CASES UNAVAILABLE" : "RECORDED CASE STATE";
  const truthCopy = options.mode === "scenario"
    ? "10 illustrative cases · designed to demonstrate the operating experience · not live procurement data."
    : unavailable ? "Saved case state could not be loaded. Retry before relying on counts or assignments." : "Locations come from exact saved jurisdictions. Processing means an active case lease; a specialist is never shown as executing unless the record confirms it.";
  const focusWork = focus.item ? workState(focus.item) : null;
  const focusSource = focus.item
    ? `Requirements v${focus.item.active_requirement_version || 1} · authority v${focus.item.active_authority_version || 1}`
    : "No case selected";
  const attentionQueue = options.caseId === "all" && options.agent === "all" && options.region === "all"
    ? rows.slice(0, 3)
    : [];

  return `<header class="field-prologue">
      <div><span class="eyebrow">SAQR / REGIONAL COMMAND</span><h1>See the sourcing field before opening a case.</h1></div>
      <p>Supervise sourcing cases, five specialist agents and unresolved commercial conditions across the Emirates.</p>
    </header>
    <section class="regional-command" data-command-mode="${options.mode}" data-selected-agent="${options.agent}" aria-label="Regional sourcing command">
      <header class="regional-command-head">
        <div><span class="eyebrow">REGIONAL COMMAND / UAE</span><h2>Where Saqr is working now.</h2><p>${options.mode === "scenario" ? "A labelled operating scenario showing the full sourcing field in motion." : "Recorded cases, agent activity and buyer gates in one operating field."}</p></div>
        <dl class="regional-metrics"><div><dt>Open cases</dt><dd>${unavailable ? "—" : openCases}</dd></div><div><dt>${options.mode === "recorded" ? "Processing cases" : "Active runs"}</dt><dd>${unavailable ? "—" : activeCases}</dd></div><div><dt>${options.mode === "recorded" ? "Roles assigned" : "Agents engaged"}</dt><dd>${unavailable ? "—" : activeAgents}</dd></div><div><dt>Needs buyer</dt><dd>${unavailable ? "—" : needsBuyer}</dd></div></dl>
        <div class="regional-command-actions"><div class="regional-mode-switch" aria-label="Regional command data mode"><button type="button" data-desk-mode="recorded" aria-pressed="${String(options.mode === "recorded")}" aria-label="Use recorded case state"><span class="regional-mode-full">Recorded cases</span><span class="regional-mode-short" aria-hidden="true">Recorded</span></button><button type="button" data-desk-mode="scenario" aria-pressed="${String(options.mode === "scenario")}" aria-label="Explore the illustrative sourcing scenario"><span class="regional-mode-full">Explore illustrative scenario</span><span class="regional-mode-short" aria-hidden="true">Scenario</span></button></div><button class="regional-new-request" data-action="new-request" type="button">New request <span aria-hidden="true">↗</span></button></div>
      </header>
      <div class="regional-truth-strip" data-mode="${options.mode}"><span>${truthLabel}</span><p>${truthCopy}</p></div>
      ${options.loadError && options.mode === "recorded" ? `<div class="desk-load-error" role="alert"><strong>Cases could not be refreshed.</strong><p>${escape(options.loadError)}</p><button class="text-button" data-action="retry-cases" type="button">Retry loading</button></div>` : ""}
      <div class="regional-operating-field">
        <section class="regional-map-panel" aria-label="Emirate coverage">
          <div class="regional-falcon-presence${options.playFalcon ? " is-entering" : ""}" aria-hidden="true"><img class="regional-falcon-frame regional-falcon-v12-frame-01" src="/src/assets/al-hurr-v12-frame-01.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-02" src="/src/assets/al-hurr-v12-frame-02.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-03" src="/src/assets/al-hurr-v12-frame-03.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-04" src="/src/assets/al-hurr-v12-frame-04.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-05" src="/src/assets/al-hurr-v12-frame-05.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-06" src="/src/assets/al-hurr-v12-frame-06.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-07" src="/src/assets/al-hurr-v12-frame-07.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-08" src="/src/assets/al-hurr-v12-frame-08.png" alt=""><img class="regional-falcon-frame regional-falcon-v12-frame-09" src="/src/assets/al-hurr-v12-frame-09.png" alt=""></div>
          <header><div class="regional-map-heading"><span class="eyebrow">EMIRATE COVERAGE</span><h3>${options.region === "all" ? "Select a region to inspect activity" : escape(options.region)}</h3></div><div class="regional-map-actions"><button type="button" data-desk-region="all" aria-pressed="${String(options.region === "all")}">All regions</button></div></header>
          <div class="regional-map-scan" aria-hidden="true"></div>
          ${renderMap(options.region, regions, options.mode, agents)}
          <div class="regional-map-status"><span>${explicitRegions ? `${explicitRegions} region-specific ${explicitRegions === 1 ? "case" : "cases"}` : "No emirate-specific case location recorded"}</span><small>${options.mode === "scenario" ? "Activity beacons belong to the labelled scenario." : "UAE-wide cases remain visible in the field stream."} The sweep is ambient presentation, not a sourcing event.</small></div>
        </section>
        <aside class="regional-agent-panel" data-focus-agent="${options.agent}" aria-label="Five specialist sourcing agents">
          <header><div><span class="eyebrow">AGENT FIELD</span><h3>Five specialists.</h3></div><button type="button" data-desk-agent="all" aria-pressed="${String(options.agent === "all")}">All agents</button></header>
          <article class="regional-focus"><span>${escape(focus.kicker)}</span><h4>${escape(focus.title)}</h4><p>${escape(focus.description)}</p>${focus.item ? `<div class="regional-focus-state"><small>Current state · recorded ${escape(focus.item.updated_at || "time unavailable")}</small><strong>${escape(focusWork.label)}</strong></div><div class="regional-focus-condition"><small>Unresolved commercial condition</small><strong>${escape(focus.item.run?.reason || nextAction(focus.item).reason || "No unresolved condition recorded")}</strong></div><div><small>Next permitted move</small><strong>${escape(focus.action)}</strong></div>${options.mode === "recorded" ? `<div class="regional-focus-links"><button type="button" data-case="${escape(focus.item.id)}" data-view="${escape(nextAction(focus.item).view || "desk")}">Open case →</button><button type="button" data-case="${escape(focus.item.id)}" data-view="evidence">${escape(focusSource)} · sources →</button></div>` : `<small class="regional-scenario-source">Illustrative scenario · no saved source</small>`}` : `<div><small>Next permitted move</small><strong>${escape(focus.action)}</strong></div>`}</article>
          <div class="regional-agent-list">${agents.map((agent) => renderAgent(agent, options.agent === agent.stage)).join("")}</div>
          ${attentionQueue.length ? `<div class="regional-attention-queue"><span class="eyebrow">ATTENTION QUEUE</span>${attentionQueue.map((item) => `<button type="button" ${options.mode === "scenario" ? `data-desk-case="${escape(item.id)}"` : `data-case="${escape(item.id)}" data-view="desk"`}><strong>${escape(currentTitle(item))}</strong><small>${escape(workState(item).label)} · ${escape(nextAction(item).title)}</small></button>`).join("")}</div>` : ""}
          ${options.mode === "recorded" && options.activity?.items?.length ? `<div class="regional-audit-list"><span class="eyebrow">RECORDED ACTIVITY</span>${renderRecordedActivity(options.activity)}</div>` : ""}
          <div class="regional-authority"><span>Commercial authority</span><strong>Buyer decides.</strong><p>No award, commitment or purchase authority is delegated.</p></div>
        </aside>
      </div>
      <section class="field-stream" aria-live="polite">
        <header><div><span class="eyebrow">${options.mode === "scenario" ? "SCENARIO FIELD STREAM" : "RECORDED FIELD STREAM"}</span><h3>${escape(fieldTitle)}</h3><p>${escape(fieldNote)}</p></div><nav aria-label="Case state filters">${FILTERS.map((name) => `<button type="button" data-filter="${name}" aria-pressed="${String(options.filter === name)}">${name}</button>`).join("")}</nav></header>
        <div class="regional-focus-band"><section><span class="eyebrow">FIVE-AGENT WORKFLOW</span><h4>${escape(focus.item ? currentTitle(focus.item) : "Portfolio state")}</h4>${renderWorkflow(focus.item, agents)}</section><section><span class="eyebrow">LATEST FIELD ACTIVITY</span><div class="regional-activity-list">${rows.slice(0, 4).map((item) => renderActivity(item, options)).join("") || "<p>No activity matches this field view.</p>"}</div></section></div>
        ${rows.length ? `<div class="field-case-list">${rows.map((item, index) => renderFieldCase(item, index, options)).join("")}</div>` : `<div class="field-empty"><h4>${options.loadError && options.mode === "recorded" ? "Saved cases could not be loaded." : sourceCases.length ? "No cases match this field view." : "Start with the purchasing need."}</h4><p>${options.loadError && options.mode === "recorded" ? "Retry loading before relying on this operating view." : sourceCases.length ? "Choose all regions, all agents, or another case state." : "One durable case will hold the brief, supplier evidence, quotations and commercial decision."}</p>${sourceCases.length || options.loadError ? "" : '<button class="button button-secondary" data-action="load-demo" type="button">Explore a labelled development replay</button>'}</div>`}
      </section>
      <footer class="regional-command-foot"><span>SAQR / REGIONAL COMMAND</span><p>${options.mode === "scenario" ? "Illustrative mode demonstrates interaction and motion. Recorded mode remains the source of operational truth." : "Map locations, role assignments and buyer gates come from current case records. Motion is ambient unless execution is explicitly confirmed. Saqr does not invent location, progress, savings or confidence."}</p><span>Commercial authority remains with the buyer.</span></footer>
    </section>`;
}

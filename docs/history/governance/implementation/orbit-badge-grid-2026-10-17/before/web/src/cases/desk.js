import {renderAgentOrbit} from '../agents/orbit.js';
import { renderAgentBadge, renderAgentBadgeDetails } from '../agents/badges.js?v=20261017-refined-orbits';
import { escapeHtml as escape } from "../comparisons/table.js?v=20261009-integration-repairs";
import { renderAgentPanel } from "../agents/workspace.js?v=20261011-icon-placement";
import {renderSavedSearch, searchDefaults, normalizeSearchQuery} from "../components/saved-search.js?v=20261016-review-fixes";
import {
  caseBucket,
  currentTitle,
  label,
  nextAction,
  workState,
} from "./presentation.js?v=20261009-integration-repairs";

const FILTERS = ["All", "Needs you", "In progress", "Ready", "Waiting"];
const ORDER = ["Needs you", "Ready", "In progress", "Waiting", "Not started", "Stopped"];
const LIVE_RUN_STATES = new Set(["queued", "running", "waiting", "needs_buyer", "blocked"]);
const IN_BETWEEN_AFTER = [3, 5, 7, 9, 11, 13, 15, 17, 22, 26];
const FALCON_FRAMES = Array.from({ length: 28 }, (_, index) => {
  const original = `al-hurr-v13-frame-${String(index + 1).padStart(2, "0")}.webp`;
  const between = IN_BETWEEN_AFTER.indexOf(index + 1);
  return between < 0 ? [original] : [original, `al-hurr-v14-between-${String(between + 1).padStart(2, "0")}.webp`];
}).flat();

function renderMapControls(variant) {
  return `<div class="map-viewport-controls" aria-label="Map zoom"><button id="map-zoom-out-${variant}" type="button" data-map-zoom="out" aria-label="Zoom out">−</button><output aria-label="Map zoom level">100%</output><button id="map-zoom-in-${variant}" type="button" data-map-zoom="in" aria-label="Zoom in">+</button><button id="map-zoom-fit-${variant}" type="button" data-map-zoom="fit" aria-label="Show full map">Full map</button></div>`;
}

function renderMapFalcon(play, reduced) {
  const frames = play ? FALCON_FRAMES.map((asset, index) => {
    const frame = String(index + 1).padStart(2, "0");
    return `<img class="regional-falcon-frame regional-falcon-v14-frame-${frame}" style="--falcon-frame-animation:falcon-v14-frame-${frame}" src="/src/assets/${asset}" alt="">`;
  }).join("") : "";
  if (reduced) return '<img class="regional-falcon-still" src="/src/assets/al-hurr-v13-frame-10.webp" alt="" aria-hidden="true">';
  return play ? `<div class="regional-falcon-presence" aria-hidden="true">${frames}</div>` : "";
}
export const SOURCING_AGENTS = [
  { stage: "brief", name: "Sourcing Brief Agent", short: "Brief" },
  { stage: "research", name: "Market Research Agent", short: "Research" },
  { stage: "qualification", name: "Qualification Agent", short: "Qualification" },
  { stage: "outreach", name: "Outreach & Negotiation Agent", short: "Negotiation" },
  { stage: "comparison", name: "Commercial Intelligence Agent", short: "Comparison" },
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
  const independent = item?.agent_activity?.[stage];
  if (independent && (!run || run.status !== "running" || run.stage !== stage)) return independent;
  if (!run) return independent || null;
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
    agentCase: view?.agentCase === true,
    agentEntry: view?.agentEntry || "lobby",
    caseId: view?.caseId || "all",
    mode: view?.mode === "scenario" ? "scenario" : "recorded",
    summary: view?.summary || null,
    launchCases: view?.launchCases || null,
    activity: view?.activity || null,
    appearanceMarkup: view?.appearanceMarkup || "",
    preferences: view?.preferences || {},
    health: view?.health || {},
    healthAt: view?.healthAt || null,
    healthError: view?.healthError || null,
    agentDetail: view?.agentDetail || null,
    badgeRecords: view?.badgeRecords || {},
    searchState: view?.searchState || null,
    playFalcon: view?.playFalcon === true && !view?.reducedMotion,
    reducedMotion: view?.reducedMotion === true,
    expandedMap: view?.expandedMap === true,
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
  { x: -70, y: 40 },
  { x: 0, y: 80 },
  { x: 85, y: 42 },
  { x: -70, y: 120 },
  { x: 75, y: 125 },
];

function renderMap(selectedRegion, counts, mode, agents, variant = "compact") {
  const stateLabel = mode === "scenario" ? "illustrative" : "recorded";
  const regions = REGIONS.map(({ name, id, x, y }, index) => {
    const selected = selectedRegion === name;
    const count = counts?.[name];
    const labelPoint = [{x:576,y:540},{x:740,y:327},{x:830,y:295},{x:710,y:180},{x:665,y:110},{x:880,y:45},{x:985,y:210}][index];
    const beacon = count
      ? `<circle class="regional-map-halo" cx="${x}" cy="${y}" r="15" style="--halo-delay:${index * 120}ms"></circle><circle class="regional-map-core" cx="${x}" cy="${y}" r="7"></circle><text class="regional-map-count" x="${x + 12}" y="${y + 5}">${count}</text>`
      : `<circle class="regional-map-core" cx="${x}" cy="${y}" r="4"></circle>`;
    return `<g class="regional-map-region" role="button" tabindex="0" style="--scan-delay:${(y / 788 * 4.8).toFixed(2)}s" data-desk-region="${escape(name)}" data-selected="${String(selected)}" data-has-cases="${String(count > 0)}" aria-label="${escape(name)} · ${count == null ? "case records unavailable" : `${count} ${stateLabel} ${count === 1 ? "case" : "cases"}`}"><use href="/src/assets/uae-emirates.svg#${id}"></use>${beacon}<text class="${index > 1 ? "regional-full-label" : "regional-main-label"}" x="${labelPoint.x}" y="${labelPoint.y}"${index === 6 ? ' text-anchor="end"' : ""}>${escape(name)}</text></g>`;
  }).join("");
  const assignedAgents = agents.flatMap((agent, index) => {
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
    const detail = `${agent.name} · ${state.title} · ${region.name} · ${currentTitle(agent.current.item)}`;
    return `<foreignObject class="regional-map-agent-object" x="${region.x + offset.x - 32}" y="${region.y + offset.y - 32}" width="64" height="64"><button xmlns="http://www.w3.org/1999/xhtml" class="regional-map-agent" type="button" data-desk-agent="${agent.stage}" data-agent-stage="${agent.stage}" data-tone="${state.tone}" title="${escape(detail)}" aria-label="Open ${escape(detail)}"><span class="agent-role-icon" aria-hidden="true"></span></button></foreignObject>`;
  }).join("");
  return `<svg id="regional-map-${variant}" class="regional-map" tabindex="0" aria-description="Use plus and minus to zoom, arrow keys to pan, and Home to show the full map." viewBox="0 0 1000 788" role="group" aria-labelledby="regional-map-title-${variant} regional-map-description-${variant}"><title id="regional-map-title-${variant}">United Arab Emirates sourcing field</title><desc id="regional-map-description-${variant}">Choose an emirate or specialist to inspect ${stateLabel} case assignments. UAE-wide recorded cases are not assigned to a region.</desc><g class="regional-route-layer" aria-hidden="true"><circle class="regional-command-hub" cx="${MAP_COMMAND_HUB.x}" cy="${MAP_COMMAND_HUB.y}" r="7"></circle></g>${regions}<g class="regional-route-layer" aria-hidden="true">${routes}</g><g class="regional-map-agent-layer">${agentMarkers}</g></svg>`;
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
    prepared: "Goal ready",
    answer_ready: "Answer saved",
    needs_detail: "Detail needed",
    ready_for_qualification: "Research saved",
    queued: "Queued",
    running: "Working now",
    waiting: "Waiting on supplier",
    needs_buyer: "Needs buyer",
    blocked: "Blocked safely",
    complete: "Recorded complete",
    incomplete: "Terms incomplete",
    stopped: "Stopped",
    changed: "Case changed",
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
  return (activity?.items || []).slice(0, 3).map((item) => {
    const action = label(item.event_type) || "Recorded update";
    const name = action.charAt(0).toUpperCase() + action.slice(1);
    const date = item.created_at ? new Date(item.created_at) : null;
    const validTime = date && Number.isFinite(date.getTime());
    const time = validTime ? new Intl.DateTimeFormat("en-GB", {
      day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "Asia/Dubai",
    }).format(date).replace(",", " ·") : "Time not recorded";
    const detail = `${name} · ${item.case_title || "Sourcing case"} · ${item.created_at || "Time not recorded"}`;
    return `<button class="regional-audit-event" type="button" data-case="${escape(item.case_id)}" data-view="desk" title="${escape(detail)}" aria-label="${escape(detail)}"><span class="command-activity-copy"><strong>${escape(name)}</strong><span> · ${escape(item.case_title || "Sourcing case")}</span></span><time${validTime ? ` datetime="${escape(item.created_at)}"` : ""}>${escape(time)}</time></button>`;
  }).join("");
}

const AGENT_JOBS = {
  brief: "Turn your need into clear requirements.",
  research: "Find suppliers and inspect their sources.",
  qualification: "Check evidence against your requirements.",
  outreach: "Prepare supplier questions and replies.",
  comparison: "Review offers, figures and open conditions.",
};

function renderRegionSelect(region, variant) {
  return `<label class="command-region-control" for="command-region-${variant}">Region<select id="command-region-${variant}" data-command-region><option value="all"${region === "all" ? " selected" : ""}>All regions</option>${REGIONS.map(({name}) => `<option value="${escape(name)}"${region === name ? " selected" : ""}>${escape(name)}</option>`).join("")}</select></label>`;
}

function renderWorkRow(item, options) {
  const action = nextAction(item);
  const target = options.mode === "scenario"
    ? `data-desk-case="${escape(item.id)}"`
    : `data-case="${escape(item.id)}" data-view="${escape(action.view || "desk")}"`;
  const region = recordedEmirate(item) || "Emirate not specified";
  const status = workState(item).label;
  const detail = `${currentTitle(item)} · ${region} · ${status} · ${action.title}`;
  return `<button class="command-work-row" type="button" ${target} title="${escape(detail)}" aria-label="${escape(detail)}"><span class="command-work-copy"><strong>${escape(currentTitle(item))}</strong><small>${escape(region)} · ${escape(status)}</small><span class="command-next">${escape(action.title)}</span></span><span class="command-work-arrow" aria-hidden="true">→</span></button>`;
}

export function sourcingDeskHeading(cases,view={}) {
  const options=normalizeView(view,null);
  const firstVisit=options.mode==='recorded'&&!currentRecordedCases(cases,options.summary).length&&!options.loadError;
  return {title:firstVisit?'Start with what you need.':'Your sourcing work, in focus.',description:firstVisit?'One place to define the need, find suppliers and review their offers.':'Your cases, the next useful step and five specialists ready to help.'};
}

export function renderSourcingDesk(cases, view = {}, loadError = null) {
  const options = normalizeView(view, loadError);
  const sourceCases = options.mode === "scenario" ? SCENARIO_CASES : currentRecordedCases(cases, options.summary);
  const unavailable = options.mode === "recorded" && Boolean(options.loadError) && !sourceCases.length;
  const firstVisit = options.mode === "recorded" && !sourceCases.length && !options.loadError;
  const agents = agentPortfolio(sourceCases);
  const regions = regionCounts(sourceCases);
  const rows = orderedCases(sourceCases, options.filter)
    .filter(item => options.region === "all" || recordedEmirate(item) === options.region)
    .filter(item => options.mode === "recorded" || options.agent === "all" || recordedAgentStep(item, options.agent));
  const openCases = options.mode === "recorded" && options.summary ? options.summary.counts.cases : sourceCases.filter(item => item.status !== "stopped").length;
  const activeCases = sourceCases.filter(item => options.mode === "recorded" ? item.execution?.case_processing : LIVE_RUN_STATES.has(item.run?.status)).length;
  const needsBuyer = sourceCases.filter(item => caseBucket(item) === "Needs you").length;
  const needsAttention = rows.filter(item => caseBucket(item) === "Needs you");
  const workRows = (needsAttention.length ? needsAttention : rows).slice(0, 4);
  const explicitRegions = Object.values(regions).reduce((sum, count) => sum + count, 0);
  const focus = focusContent(sourceCases, agents, options);
  const selectedCase = sourceCases.find(item => item.id === options.caseId);
  const truthLabel = options.mode === "scenario" ? "INTERACTIVE SCENARIO" : unavailable ? "RECORDED CASES UNAVAILABLE" : "RECORDED CASE STATE";
  const truthCopy = options.mode === "scenario"
    ? "10 illustrative cases · not live procurement data."
    : unavailable ? "Saved case state could not be loaded. Retry before relying on counts or assignments."
    : "Locations come from saved jurisdictions. Processing means an active case lease; the executing specialist role is not confirmed unless recorded.";
  const regionNote = unavailable ? "Region counts are unavailable until case records load."
    : options.region === "all"
    ? `${explicitRegions} region-specific ${explicitRegions === 1 ? "case" : "cases"}. UAE-wide cases have no assigned emirate.`
    : `${regions[options.region] || 0} ${options.mode === "scenario" ? "illustrative" : "recorded"} cases in ${options.region}.`;

  const savedSearch = options.mode === "recorded" ? `<section id="command-saved-search" class="command-saved-search portfolio-workspace" aria-label="Search saved sourcing records"${options.agent !== "all" ? " hidden" : ""}>
    ${renderSavedSearch(options.searchState || {query:"",scope:searchDefaults(),status:"idle",groups:[]}, "command-search-input")}
  </section>` : "";

  return `<section class="command-home" data-search-active="${Boolean(options.agent === "all" && normalizeSearchQuery(options.searchState?.query))}" data-command-mode="${options.mode}" data-selected-agent="${options.agent}" aria-label="Sourcing command">

    ${options.loadError && options.mode === "recorded" ? `<div class="desk-load-error" role="alert"><strong>Saved cases could not be loaded${sourceCases.length ? " again" : ""}.</strong><p>${escape(options.loadError)}</p><button class="text-button" data-action="retry-cases" type="button">Retry loading</button></div>` : ""}
    ${options.mode === "scenario" ? `<p class="command-scenario" role="status">${truthLabel} · ${truthCopy}<button class="text-button" data-desk-mode="recorded" type="button">Return to recorded cases →</button></p>` : ""}
    ${savedSearch}
    <section class="command-specialists" data-focus-agent="${options.agent}" aria-label="Five specialist sourcing agents"><header class="command-panel-head"><div><h2>Your sourcing specialists</h2></div><div class="orbit-layout-controls" role="group" aria-label="Agent Orbit layout"><button type="button" data-agent-orbit-choice="compact" aria-pressed="true">Compact Orbit</button><button type="button" data-agent-orbit-choice="original" aria-pressed="false">Original Orbit</button></div></header>${renderAgentOrbit(agents.map(agent => renderAgentBadge(agent, {preferences: options.preferences, health: options.health, selected: options.agent === agent.stage && options.mode === "recorded", unavailable, figuresUnavailable:Boolean(options.loadError), record:options.badgeRecords[agent.current?.item.id], detail: options.agentDetail}, AGENT_JOBS[agent.stage])))}
    ${options.mode === "recorded" ? renderAgentPanel((options.launchCases || sourceCases).map(item => ({...item, title: currentTitle(item)})), options.agent, options.preferences, options.agentCase, options.agentEntry, options.health) : `<section id="command-agent-details" class="badge-details" aria-live="polite" ${options.agentDetail ? "" : "hidden"}>${renderAgentBadgeDetails(options.agentDetail, {agents, cases: [], health: options.health, healthAt: options.healthAt, error: options.healthError, unavailable, records:options.badgeRecords})}</section>`}</section>
    <div class="command-dashboard"><aside class="command-aside"><section class="regional-map-panel" aria-label="Emirate coverage">
      <header><h2>UAE regional view</h2><div class="command-map-actions"><button type="button" data-action="replay-map-falcon" aria-label="Replay map animation"${options.reducedMotion ? ' disabled title="Reduce motion is on"' : ""}>Replay</button><button type="button" data-action="expand-map" aria-haspopup="dialog">Expand ↗</button></div></header><div class="command-map-canvas${options.playFalcon && !options.expandedMap ? ' is-entering' : ''}">${renderMapFalcon(options.playFalcon && !options.expandedMap, options.reducedMotion)}<div class="regional-map-scan" aria-hidden="true"></div>${renderMap(options.region, unavailable ? null : regions, options.mode, agents)}${renderMapControls("compact")}</div>
      <div class="command-map-controls">${renderRegionSelect(options.region, "compact")}<p>${escape(regionNote)}</p><small class="command-map-legend">${options.mode === "scenario" ? "Illustrative cases and agent assignments" : "Case counts · saved agent assignments"}</small></div><button type="button" id="command-map-resize" class="command-map-resize" data-map-resize aria-label="Map size" aria-description="Drag right or down to enlarge. Arrow keys also work. Home restores the starting size." title="Drag right or down to enlarge. Arrow keys also work. Home restores the starting size."><span>Drag to enlarge</span><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 13 13 3M8 13l5-5M13 13h0"/></svg></button></section>
    </aside><div class="command-work">
      <section class="command-brand-hero command-overview-hero" aria-label="Sourcing overview"><header><h2>Sourcing overview</h2><button class="button button-primary overview-new-case" data-action="new-request" type="button">New sourcing case <span aria-hidden="true">＋</span></button><strong class="overview-wordmark">Saqr</strong></header>${firstVisit ? `<div class="overview-first"><h3>Your next sourcing decision starts here.</h3><p>Describe a need or choose a specialist above.</p></div>` : `<dl class="overview-metrics"><div class="overview-priority"><dt>Needs you</dt><dd>${unavailable ? "—" : needsBuyer}</dd></div><div><dt>Open cases</dt><dd>${unavailable ? "—" : openCases}</dd></div><div><dt>${options.mode === "scenario" ? "Active runs" : "Processing cases"}</dt><dd>${unavailable ? "—" : activeCases}</dd></div></dl><p class="overview-source">${options.mode === "scenario" ? "Illustrative example" : unavailable ? "Case records unavailable" : "All saved cases · across all regions"}</p>`}</section>
      ${firstVisit ? `<section class="command-panel command-work-panel command-onboarding"><h2>Start with a sourcing case</h2><p>For example: “An event company for 100 guests, with dinner, AV and a stage.”</p><ol><li><strong>Describe what you need</strong><span>The Sourcing Brief Agent helps clarify requirements.</span></li><li><strong>Find and check suppliers</strong><span>Keep supplier evidence and questions with the case.</span></li><li><strong>Review the commercial offer</strong><span>Compare figures and open conditions. You make the decision.</span></li></ol><button class="button button-primary" data-action="new-request" type="button">Create your first case →</button></section>` : `<section class="command-panel command-work-panel"><header class="command-panel-head"><div><h2>${unavailable ? "Case records unavailable" : needsAttention.length ? "Needs your attention" : "Continue your work"}</h2></div><button type="button" class="text-button" data-action="all-cases">All cases →</button></header>${workRows.map(item => renderWorkRow(item, options)).join("") || `<p class="command-empty">${unavailable ? "Retry loading to see the current state." : "No cases match this view. Try another region or case filter."}</p>`}</section>`}
      ${selectedCase ? `<article class="command-panel command-selected"><span class="eyebrow">SELECTED CASE</span><h2>${escape(currentTitle(selectedCase))}</h2><p>${escape(nextAction(selectedCase).reason || selectedCase.run?.reason || nextAction(selectedCase).title)}</p>${options.mode === "recorded" ? `<div class="command-links"><button class="text-button" type="button" data-case="${escape(selectedCase.id)}" data-view="${escape(nextAction(selectedCase).view || "desk")}">${escape(nextAction(selectedCase).title)} →</button><button class="text-button" type="button" data-case="${escape(selectedCase.id)}" data-view="evidence">Inspect case sources →</button></div>` : `<small>Illustrative scenario · no saved source</small>`}</article>` : ""}

    <aside class="command-updates" aria-label="${firstVisit ? "Getting started" : "Recent recorded activity"}">
      ${firstVisit ? `<section class="command-panel command-guide"><h2>One specific task?</h2><p>Choose a specialist above. Start a focused task or use a saved case.</p></section>` : `<section class="command-panel command-activity-panel"><header class="command-panel-head"><h2>Recent activity</h2><small>${options.mode === "scenario" ? "Illustrative" : "UAE time"}</small></header><div class="command-recent-activity">${options.mode === "scenario" ? "<p>Scenario activity is illustrative.</p>" : renderRecordedActivity(options.activity) || "<p>No recorded activity available.</p>"}</div></section>`}
    </aside></div></div>
    ${firstVisit ? "" : `<details class="command-records" data-command-disclosure="cases"${options.filter !== "All" || options.region !== "all" || (options.mode === "scenario" && options.agent !== "all") || options.caseId !== "all" ? " open" : ""}><summary>Browse ${rows.length} ${options.mode === "scenario" ? "illustrative" : "recorded"} cases</summary><nav class="command-filters" aria-label="Case state filters">${FILTERS.map(name => `<button type="button" data-filter="${name}" aria-pressed="${options.filter === name}">${name}</button>`).join("")}</nav><div class="command-case-list">${rows.map((item, index) => renderFieldCase(item, index, options)).join("") || '<p class="command-empty">No cases match this view. Choose all regions, all agents, or another case state.</p>'}</div><details data-command-disclosure="workflow"><summary>Inspect workflow and case state</summary>${renderWorkflow(focus.item, agents)}<div class="regional-activity-list">${rows.slice(0, 4).map(item => renderActivity(item, options)).join("")}</div></details></details>`}
    <footer class="command-footer"><span>Evidence stays with its case. Commercial authority remains with the buyer.</span><div class="regional-mode-switch" aria-label="Command data mode"><button type="button" data-desk-mode="recorded" aria-pressed="${options.mode === "recorded"}">Recorded cases</button><button type="button" data-desk-mode="scenario" aria-pressed="${options.mode === "scenario"}">Explore illustrative scenario</button></div></footer>
    <details class="command-records" data-command-disclosure="activity"><summary>Source and assignment details</summary><p class="command-truth"><strong>${truthLabel}</strong> · ${truthCopy} Saqr does not invent location, progress, savings or confidence.</p><div class="command-assignment-details">${unavailable ? "<p>Assignments will appear when case records load.</p>" : agents.map(agent => renderAgent(agent, options.agent === agent.stage)).join("")}</div></details>
    <dialog id="command-map-dialog" class="command-map-dialog" aria-labelledby="command-map-heading"><header><h2 id="command-map-heading">UAE regional view</h2><div class="command-map-actions"><button class="text-button" type="button" data-action="replay-map-falcon" aria-label="Replay map animation"${options.reducedMotion ? ' disabled title="Reduce motion is on"' : ""}>Replay</button><button class="text-button" type="button" data-action="close-map" aria-label="Close expanded map">Close ×</button></div></header><div class="command-map-detail"><div class="command-map-expanded-canvas${options.playFalcon && options.expandedMap ? ' is-entering' : ''}">${renderMapFalcon(options.playFalcon && options.expandedMap, options.reducedMotion)}<div class="regional-map-scan" aria-hidden="true"></div>${renderMap(options.region, unavailable ? null : regions, options.mode, agents, "expanded")}${renderMapControls("expanded")}</div>${renderRegionSelect(options.region, "expanded")}<p>${escape(regionNote)} Connections show saved agent assignments. Processing and role execution are shown only when confirmed.</p></div></dialog>
  </section>`;
}

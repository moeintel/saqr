import test from "node:test";
import assert from "node:assert/strict";

import {
  SCENARIO_CASES,
  agentPortfolio,
  orderedCases,
  recordedEmirate,
  renderSourcingDesk, sourcingDeskHeading,
} from "../src/cases/desk.js";
import {
  caseBucket,
  decisionState,
  evidenceGroups,
  importantRequirements,
  nextAction,
  requirementText,
  supplierFocus,
  workState,
} from "../src/cases/presentation.js";
import { renderComparison } from "../src/comparisons/table.js";
import { renderCaseFacts, renderTab } from "../src/cases/workspace.js";
import {
  caseRoleIsWorking,
  recordedJourney,
  renderCaseJourney,
  renderWorkflow,
} from "../src/components/workflow-view.js";
import { buildCasePayload } from "../src/requests/form.js";
import { renderAuthority } from "../src/cases/authority.js";
import { renderSettingsCenter } from "../src/settings-center.js";
import { portfolioContentFingerprint, renderPortfolioWorkspace } from "../src/portfolio.js";

function caseRecord(overrides = {}) {
  return {
    id: "case-1",
    title: "Task chairs",
    description: "Source task chairs for the current office requirement.",
    category: "repeat-purchase-goods",
    status: "active",
    jurisdiction: "UAE",
    updated_at: "2026-10-06T12:00:00Z",
    active_requirement_version: 2,
    current_requirements: [
      { key: "quantity", label: "Requested quantity", value: 250, unit: "units", operator: "equals", mandatory: true },
    ],
    original_requirements: [
      { key: "quantity", label: "Requested quantity", value: 200, unit: "units", operator: "equals", mandatory: true },
    ],
    requirements: {
      requirements: [
        { key: "quantity", label: "Requested quantity", value: 250, unit: "units", operator: "equals", mandatory: true },
      ],
    },
    suppliers: [{ id: "supplier-1", name: "Northstar" }],
    quotations: [{ id: "quote-1", supplier_id: "supplier-1", revision: 1, quantity: 200 }],
    messages: [],
    evidence: [],
    questions: [],
    drafts: [],
    activity: [],
    requirement_versions: [{ version: 2, requirements: [], created_at: "2026-10-06T12:00:00Z" }],
    mandate: { allowed_actions: ["supplier_search"], max_follow_ups: 2, max_negotiation_rounds: 1 },
    completion: { minimum_comparable_quotes: 2 },
    run: null,
    open_question_count: 0,
    replies_needing_review: 0,
    latest_decision_package: null,
    ...overrides,
  };
}

test("intake confirmation turns answers into requirements and preserves unknowns", () => {
  const interpretation = {
    title: "Event photography",
    description: "We need two event photographers.",
    category: "professional-services",
    jurisdiction: "UAE",
    language: "en",
    requirements: [{ key: "photographer_count", label: "Photographers", value: 2, mandatory: true, operator: "gte", unit: "people" }],
    unresolved_questions: [
      { key: "maximum_budget", label: "Maximum budget", question: "What is the maximum budget?", mandatory: true, operator: "lte", unit: "AED" },
      { key: "raw_files", label: "Raw files", question: "Should raw files be included?", mandatory: true, operator: "equals", unit: null },
    ],
  };
  const payload = buildCasePayload(interpretation, {
    title: "Leadership event photography",
    category: interpretation.category,
    jurisdiction: interpretation.jurisdiction,
    requirements: interpretation.requirements,
    answers: ["9000", ""],
    mandate: { allowed_actions: ["draft_rfq", "compare_offers"], allowed_recipients: [], max_follow_ups: 0, max_negotiation_rounds: 0, operating_budget: "0", purchase_authority: false },
    completion: { minimum_qualified_suppliers: 2, minimum_comparable_quotes: 2, require_all_mandatory_supported: true },
  });
  assert.equal(payload.requirements.at(-1).value, 9000);
  assert.equal(payload.requirements.at(-1).operator, "lte");
  assert.deepEqual(payload.unresolved_questions, ["Should raw files be included?"]);
  assert.equal(payload.title, "Leadership event photography");
  assert.deepEqual(payload.mandate.allowed_actions, ["draft_rfq", "compare_offers"]);
  assert.equal(payload.completion.minimum_comparable_quotes, 2);
});

test("case authority shows effective limits, version and sandbox recipient boundary", () => {
  const html = renderAuthority(caseRecord({
    active_authority_version: 2,
    authority_versions: [{ version: 1, reason: "Original saved case authority", created_at: "2026-10-06" }, { version: 2, reason: "Buyer removed follow-up permission", created_at: "2026-10-07" }],
    mandate: { allowed_actions: ["compare_offers"], allowed_recipients: [], max_follow_ups: 0, max_negotiation_rounds: 0, operating_budget: "0", purchase_authority: false },
    completion: { minimum_qualified_suppliers: 2, minimum_comparable_quotes: 2, require_all_mandatory_supported: true },
  }));
  assert.match(html, /Working limits/);
  assert.match(html, /Any supplier added to this case/);
  assert.match(html, /Local sandbox only/);
  assert.match(html, /Buyer removed follow-up permission/);
  assert.match(html, /Paid work reserves the shared AED budget/);
  assert.doesNotMatch(html, /purchase_authority.*true/);
});

test("current operations and academic views distinguish recorded data from unrun studies", () => {
  const record = { case: { id: "case-1", title: "Task chairs", status: "active", phase: "brief", requirement_version: 1, authority_version: 1, run: null }, actions: [], interventions: [], outbox: [], model_calls: [], activity: [] };
  const system = renderSettingsCenter({ section: "operations", roles: ["buyer"], systemRecord: record });
  assert.match(system, /No run recorded/);
  assert.match(system, /No model calls recorded/);
  assert.match(system, /permitted scope/);
  assert.match(system, /Operator permission is required to run recovery/);
  assert.doesNotMatch(system, /data-settings-action="recovery"|Retry send/);
  assert.match(renderSettingsCenter({ section: "operations", roles: [], systemRecord: record }), /Permission required/);
  const research = renderSettingsCenter({ section: "results", roles: ["researcher"], academic: { sharing: "Local owner view", artifacts: {}, tracks: [
    { id: "nlp", title: "Applied NLP · Fall", status: "measured_development_fixture", contribution: "Grounded retrieval", finding: "Lexical beat concept proxy", metrics: { lexical_recall_at_3: 0.9167 }, limit: "Tiny fixture", sources: [] },
    { id: "capstone", title: "Individual capstone · later", status: "future_phase", contribution: "Fresh evaluation", finding: "Four-arm study has not run", metrics: {}, limit: "Model access pending", sources: [] },
  ] } });
  assert.match(research, /Lexical beat concept proxy/);
  assert.match(research, /Four-arm study has not run/);
  assert.match(research, /No comparative controller result is established/);
});

test("buyer queue gives unresolved questions priority", () => {
  const item = caseRecord({ open_question_count: 2 });
  assert.equal(caseBucket(item), "Needs you");
  assert.match(nextAction(item).reason, /2 unresolved buyer questions/);
  assert.equal(caseBucket(caseRecord({ buyer_attention: { needs_buyer: true } })), "Needs you");
  assert.equal(caseBucket(caseRecord({ replies_needing_review: 1 })), "Needs you");
});

test("work and decision state stay separate", () => {
  const item = caseRecord({
    run: { status: "waiting", reason: "Awaiting validity" },
    latest_decision_package: {
      is_stale: false,
      status: "decision_ready",
      comparison: [{ eligible: true }],
    },
  });
  assert.equal(workState(item).label, "Waiting on suppliers");
  assert.equal(decisionState(item).label, "Decision ready · 1 comparable");
  assert.equal(caseBucket(item), "Ready");
});

test("stale decision is historical and never presented as comparable", () => {
  const item = caseRecord({
    latest_decision_package: {
      is_stale: true,
      status: "decision_ready",
      requirement_version: 1,
      recommendation: {
        supplier_name: "Northstar",
        reason: "Earlier result",
        buyer_authority: "Buyer decides",
      },
      comparison: [{
        supplier_id: "supplier-1",
        supplier_name: "Northstar",
        quote_revision: 1,
        eligible: true,
        gates: [],
        unknowns: [],
        total: 25000,
        currency: "AED",
      }],
    },
  });
  assert.equal(decisionState(item).label, "Historical comparison");
  const html = renderComparison(item);
  assert.match(html, /Not comparable/);
  assert.match(html, /Quoted amount/);
  assert.match(html, /Buyer next action/);
  assert.doesNotMatch(html, /Supported comparable total/);
  assert.equal(
    supplierFocus(item, "supplier-1").reason,
    "The saved comparison does not reflect quotation revision 1 and the current request.",
  );
});

test("queue ordering is deterministic by buyer need then recency", () => {
  const waiting = caseRecord({ id: "waiting", run: { status: "waiting" } });
  const ready = caseRecord({
    id: "ready",
    updated_at: "2026-10-05T12:00:00Z",
    latest_decision_package: {
      is_stale: false,
      status: "decision_ready",
      comparison: [{ eligible: true }],
    },
  });
  const needs = caseRecord({ id: "needs", open_question_count: 1 });
  assert.deepEqual(orderedCases([waiting, ready, needs]).map((item) => item.id), [
    "needs",
    "ready",
    "waiting",
  ]);
});

test("regional command presents recorded cases and the next real action", () => {
  const item = caseRecord({
    category: "repeat-purchase-goods",
    open_question_count: 1,
    latest_activity: {
      event_type: "case_created",
      created_at: "2026-10-06T12:00:00Z",
    },
    location: { region: null, label: "UAE" },
    execution: { case_processing: false, confirmed_executing_role: null, state: "not_started" },
  });
  const html = renderSourcingDesk([item]);
  assert.equal(sourcingDeskHeading([item]).title,'Your sourcing command');
  assert.match(html, /Current cases/);
  assert.doesNotMatch(html, /Needs your attention/);
  assert.match(html, /Your sourcing specialists/);
  assert.match(html, /Sourcing Lead/);
  assert.match(html, /Supplier Intelligence/);
  assert.match(html, /Supplier Intelligence/);
  assert.match(html, /Supplier Engagement &amp; Negotiation/);
  assert.match(html, /Commercial Intelligence/);
  assert.match(html, /UAE-wide · emirate not specified/);
  assert.match(html, /brief needs your judgment/i);
  assert.match(html, /Commercial authority remains with the buyer/);
  assert.doesNotMatch(html, /Source and assignment details/);
  assert.doesNotMatch(html, /data-(?:confidence|savings)-score/i);
});

test("recorded command does not turn a processing case into a live specialist claim", () => {
  const asOf = new Date().toISOString();
  const leaseUntil = new Date(Date.now() + 60_000).toISOString();
  const item = caseRecord({
    jurisdiction: "Abu Dhabi, UAE",
    location: { region: "abu_dhabi", label: "Abu Dhabi, UAE" },
    execution: { case_processing: true, confirmed_executing_role: null, state: "running", lease_until: leaseUntil, recorded_stage: "research" },
    run: { stage: "research", status: "running", reason: "Processing the saved case", steps: {} },
  });
  const html = renderSourcingDesk([item], {
    summary: { as_of: asOf, counts: { cases: 1, processing_cases: 1 }, roles: [{ assignments: 1 }] },
  });
  assert.match(html, /Case processing/);
  assert.match(html, /Processing and role execution are shown only when confirmed/);
  assert.doesNotMatch(html, /Working now/);
  assert.match(html, /Case processing/);
});

test("portfolio workspaces preserve source context and controlled empty states", () => {
  const summary = {
    as_of: "2026-10-07T10:00:00Z", data_class: "recorded",
    counts: { cases: 1, processing_cases: 0, needs_buyer_cases: 1, unmapped_cases: 0, supplier_records: 1, quotation_revisions: 1 },
    items: [], total: 1,
  };
  const supplierHtml = renderPortfolioWorkspace("suppliers", {
    summary,
    data: {
      as_of: summary.as_of, total: 1, counts: { supplier_records: 1 },
      items: [{ id: "supplier-1", case_id: "case-1", case_title: "Task chairs", name: "Northstar", website: null, qualification_status: "candidate", latest_quotation: null, pending_replies: 1 }],
    },
  }, {supplierView:'cases'});
  assert.match(supplierHtml, /Case-linked supplier record/);
  assert.match(supplierHtml, /data-portfolio-record="supplier-1"/);
  assert.match(supplierHtml, /data-portfolio-record="supplier-1" aria-current="false"/);
  assert.doesNotMatch(supplierHtml, /data-portfolio-record="supplier-1"[^>]*aria-expanded|portfolio-fold-supplier-1/);
  assert.doesNotMatch(supplierHtml, /AI confidence|savings/i);

  const emptyHtml = renderPortfolioWorkspace("knowledge", {
    summary,
    data: { as_of: summary.as_of, total: 0, counts: { permitted_observations: 0 }, items: [] },
  });
  assert.match(emptyHtml, /No recorded observations match this view/);
  assert.match(emptyHtml, /Searches saved records only/);
});

test("portfolio polling ignores timestamp-only snapshots and detects business changes", () => {
  const first = {
    as_of: "2026-10-07T10:00:00Z",
    counts: { cases: 3, needs_buyer_cases: 1 },
    items: [{ id: "case-1", title: "Event photography", updated_at: "2026-10-07T09:00:00Z" }],
  };
  const nextPoll = { ...first, as_of: "2026-10-07T10:00:03Z" };
  assert.equal(portfolioContentFingerprint(first), portfolioContentFingerprint(nextPoll));

  const changed = { ...nextPoll, counts: { ...nextPoll.counts, needs_buyer_cases: 2 } };
  assert.notEqual(portfolioContentFingerprint(first), portfolioContentFingerprint(changed));
});

test("activity pagination timestamps do not restart Command but changed records do", () => {
  const cursor = (upper) => Buffer.from(JSON.stringify({
    after_time: "2026-10-06T12:25:15+00:00",
    after_id: "audit-8",
    upper,
    filters: "recorded-activity",
  })).toString("base64url");
  const summary = { as_of: "2026-10-08T03:24:45Z", counts: { cases: 3 } };
  const first = {
    as_of: summary.as_of,
    next_cursor: cursor("2026-10-08T03:24:45+00:00"),
    total: 10,
    items: [{ id: "audit-8", event_type: "case_created", created_at: "2026-10-06T12:25:15+00:00" }],
  };
  const nextPoll = {
    ...first,
    as_of: "2026-10-08T03:24:48Z",
    next_cursor: cursor("2026-10-08T03:24:48+00:00"),
  };
  const fingerprint = portfolioContentFingerprint([summary, first]);
  assert.notEqual(first.next_cursor, nextPoll.next_cursor);
  assert.equal(fingerprint, portfolioContentFingerprint([summary, nextPoll]));
  assert.equal(nextPoll.next_cursor, cursor("2026-10-08T03:24:48+00:00"));

  for (const changed of [
    { ...nextPoll, total: 11 },
    { ...nextPoll, items: [{ ...first.items[0], event_type: "case_stopped" }] },
    { ...nextPoll, items: [{ id: "audit-9", event_type: "case_created" }, ...first.items] },
  ]) {
    assert.notEqual(fingerprint, portfolioContentFingerprint([summary, changed]));
  }
});

test("regional command scenario exposes ten labelled illustrative cases", () => {
  const html = renderSourcingDesk([], { mode: "scenario", playFalcon: true });
  assert.equal(SCENARIO_CASES.length, 10);
  const caseIds = new Set([...html.matchAll(/data-desk-case="(scenario-[^"]+)"/g)].map((match) => match[1]));
  assert.equal(caseIds.size, 10);
  assert.match(html, /INTERACTIVE SCENARIO/);
  assert.match(html, /10 illustrative cases/);
  assert.match(html, /not live procurement data/i);
  assert.match(html, /Two professional event photographers/);
  assert.match(html, /Fleet EV charging installation/);
  assert.match(html, /Temperature-controlled courier contract/);
  assert.match(html, /Explore illustrative scenario/);
  assert.match(html, /Recorded cases/);
  assert.match(html, /class="regional-map-scan" aria-hidden="true"/);
  assert.match(html, /regional-falcon-presence"/);
  assert.doesNotMatch(html, /al-hurr-v12-frame-/);
  assert.doesNotMatch(html, /al-hurr-wing-(?:up|upper-mid|mid|lower-mid|down)-v11\.png/);
  assert.doesNotMatch(html, /Replay flight/);
  assert.doesNotMatch(html, /falcon-flight|al-hurr-flight\.png|replay-falcon/);
  assert.match(html, /class="regional-agent-route"/);
  assert.match(html, /class="regional-map-agent-object"/);
  assert.match(html, /data-agent-stage="brief"/);
  assert.match(html, /data-agent-stage="research"/);
  assert.doesNotMatch(html, /class="staff-badge" data-agent-stage="qualification"/);
  assert.match(html, /data-agent-stage="outreach"/);
  assert.match(html, /data-agent-stage="comparison"/);
  assert.match(html, /data-focus-agent="all"/);

  const refreshedHtml = renderSourcingDesk([], { mode: "scenario" });
  assert.doesNotMatch(refreshedHtml, /regional-falcon-presence|class="regional-falcon-frame /);
  assert.doesNotMatch(refreshedHtml, /class="regional-falcon-still"/);
  assert.doesNotMatch(refreshedHtml, /regional-falcon-presence is-entering/);
});

test("recorded cases remain the truthful default, including a load failure", () => {
  const html = renderSourcingDesk([], {}, "Service unavailable");
  assert.match(html, /data-command-mode="recorded"/);
  assert.match(html, /data-desk-mode="recorded" aria-pressed="true"/);
  assert.match(html, /Explore illustrative scenario/);
  assert.match(html, /Saved cases could not be loaded/);
  assert.match(html, /Saved cases unavailable/);
  assert.match(html, /<span class="count">Unavailable<\/span>/);
  assert.doesNotMatch(html, /10 illustrative cases/);
});

test("regional command does not infer an emirate from a UAE-wide case", () => {
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "UAE" })), null);
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Not specified" })), null);
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Abu Dhabi, UAE" })), "Abu Dhabi");
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Ras Al Khaimah" })), "Ras Al Khaimah");
});

test("agent field derives assignments but does not infer live engagement", () => {
  const item = caseRecord({
    title: "Leadership event photography",
    run: {
      stage: "outreach",
      status: "needs_buyer",
      reason: "Approve revised overtime terms.",
      steps: {
        brief: { status: "complete", detail: "Brief recorded." },
        research: { status: "complete", detail: "Three candidates recorded." },
        outreach: { status: "needs_buyer", detail: "Approve revised overtime terms." },
      },
    },
  });
  const agents = Object.fromEntries(agentPortfolio([item]).map((agent) => [agent.stage, agent]));
  assert.equal(agents.brief.assignments.length, 1);
  assert.equal(agents.research.assignments.length, 1);
  assert.equal(agents.outreach.active.length, 0);
  assert.equal(agents.outreach.buyer.length, 1);
  assert.equal(agents.qualification, undefined); // Both capabilities belong to Supplier Intelligence.
});

test("requirement presentation prioritizes commercial facts without changing them", () => {
  const item = caseRecord({
    current_requirements: [
      { key: "jurisdiction", label: "Jurisdiction", value: "UAE", operator: "equals" },
      { key: "lead_time_days", label: "Lead time", value: 10, unit: "days", operator: "lte" },
      { key: "quantity", label: "Quantity", value: 250, unit: "units", operator: "gte" },
    ],
    requirements: undefined,
  });
  assert.deepEqual(importantRequirements(item).map((record) => record.key), [
    "quantity",
    "lead_time_days",
    "jurisdiction",
  ]);
  assert.equal(requirementText(importantRequirements(item)[1]), "Lead time: ≤ 10 days");
});

test("supplier focus uses current gates and does not invent an assessment", () => {
  const item = caseRecord({
    latest_decision_package: {
      is_stale: false,
      status: "incomplete",
      comparison: [{
        supplier_id: "supplier-1",
        eligible: false,
        unknowns: [],
        gates: [{
          label: "Requested quantity",
          status: "fail",
          explanation: "Actual value 200 does not meet gte 250",
        }],
      }],
    },
  });
  assert.deepEqual(supplierFocus(item, "supplier-1"), {
    key: "failed",
    label: "Condition failed",
    title: "Requested quantity does not meet the current request",
    reason: "Actual value 200 does not meet gte 250",
    tone: "danger",
  });
});

test("evidence register separates attention, current and historical records", () => {
  const grouped = evidenceGroups([
    { id: "a", evidence_status: "unresolved" },
    { id: "b", evidence_status: "supplier_stated" },
    { id: "c", evidence_status: "superseded" },
    { id: "d", evidence_status: "contradicted" },
  ]);
  assert.deepEqual(grouped.attention.map((item) => item.id), ["a", "d"]);
  assert.deepEqual(grouped.current.map((item) => item.id), ["b"]);
  assert.deepEqual(grouped.historical.map((item) => item.id), ["c"]);
});

test("comparison presents recorded offer economics without market claims", () => {
  const item = caseRecord({
    latest_decision_package: {
      is_stale: false,
      status: "decision_ready",
      requirement_version: 2,
      recommendation: {
        supplier_name: "Northstar",
        reason: "Current mandatory conditions are supported.",
        buyer_authority: "Buyer decides",
      },
      comparison: [{
        supplier_id: "supplier-1",
        supplier_name: "Northstar",
        quote_revision: 1,
        eligible: true,
        gates: [],
        unknowns: [],
        total: 25000,
        currency: "AED",
      }],
    },
    quotations: [{
      id: "quote-1",
      supplier_id: "supplier-1",
      revision: 1,
      currency: "AED",
      unit_price: 100,
      quantity: 250,
    }],
  });
  const html = renderComparison(item);
  assert.match(html, /AED 100 \/ unit/);
  assert.match(html, /currently comparable/);
  assert.match(html, /Buyer authority/);
  assert.match(html, /Buyer decides/);
  assert.doesNotMatch(html, /market benchmark|savings score|confidence score/i);
});

test("journey records only stages supported by saved case artifacts", () => {
  const item = caseRecord({ quotations: [], messages: [], latest_decision_package: null });
  assert.deepEqual(recordedJourney(item).recorded, [true, true, false, false, false]);
  const html = renderCaseJourney(item);
  assert.match(html, /Define/);
  assert.match(html, /Explore/);
  assert.equal((html.match(/class="journey-stage complete/g) || []).length, 1);
  assert.doesNotMatch(html, /journey-stage current|aria-current="step"/);
  for (const capability of ["brief","research","qualification","outreach","comparison"]) assert.match(html, new RegExp(`data-agent-stage="${capability}"[^>]*data-view="agent-${capability}"`));
});

test("goal-first work areas do not imply a mandatory sequence or confirm proposed facts", () => {
  const item = caseRecord({requirements:{requirements:[]},current_requirements:[],run:null,goal_first:{facts:[{state:'proposed'}],confirmed_requirement_version:null}});
  const journey = recordedJourney(item);
  assert.equal(journey.recorded[0],true);
  assert.equal(journey.completed[0],false);
  const html=renderCaseJourney(item);
  assert.match(html,/Case records · work areas can be used independently/);
  assert.match(html,/Define: Case records available/);
  assert.doesNotMatch(html,/journey-index|aria-current="step"/);
  assert.equal((html.match(/data-agent-stage=/g)||[]).length,5);
  for (const capability of ['brief','research','qualification','outreach','comparison'])
    assert.match(html, new RegExp(`data-agent-stage="${capability}"[^>]*data-view="agent-${capability}"`));
});

test("goal-first shared records do not claim that a specialist performed the work", () => {
  const item = caseRecord({goal_first:{facts:[],confirmed_requirement_version:null},run:null,
    agent_activity:{},suppliers:[{id:'manual',name:'Buyer supplied'}],
    quotations:[{supplier_id:'manual',revision:1}],messages:[],latest_decision_package:null});
  const html=renderCaseJourney(item);
  assert.match(html,/Explore: Case records available/);
  assert.match(html,/Engage: Case records available/);
  assert.doesNotMatch(html,/Explore: (?:Complete|Working)|Engage: (?:Complete|Working)/);
});

test("supplier simulation is clearly labelled and limited to constructed prototype cases", () => {
 const item=caseRecord({data_label:'development_fixture',goal_first:{},suppliers:[{id:'supplier-1',name:'Synthetic supplier',data_label:'development_fixture'}],drafts:[{id:'draft-1',supplier_id:'supplier-1',surface:'rfq',status:'proposed',body:'A synthetic draft',source_ids:[],model:{},requirement_version:2}]});
 const prototype=renderTab(item,'agent-outreach','supplier-1',{health:{prototype:{simulation_available:true}}});
 assert.match(prototype,/data-simulate-draft="draft-1"/);
 assert.match(prototype,/No message is sent and the reply needs your review/);
 assert.doesNotMatch(prototype,/id="message-form"/);
 const ordinary=renderTab({...item,data_label:'user_supplied'},'agent-outreach','supplier-1',{health:{prototype:{simulation_available:true}}});
 assert.doesNotMatch(ordinary,/data-simulate-draft=/);
 assert.doesNotMatch(renderTab(item,'agent-outreach','supplier-1',{health:{prototype:{}}}),/data-simulate-draft=/);
 assert.doesNotMatch(renderTab(item,'agent-outreach','supplier-1',{health:{}}),/data-simulate-draft=/);
});

test("a current decision package activates the recorded Decide stage", () => {
  const item = caseRecord({
    latest_decision_package: {
      is_stale: false,
      status: "decision_ready",
      comparison: [{ supplier_id: "supplier-1", eligible: true, gates: [], unknowns: [] }],
    },
  });
  assert.deepEqual(recordedJourney(item).recorded, [true, true, true, true, true]);
  assert.match(renderCaseJourney(item), /Decide: Decision ready/);
});

test("a manually uploaded offer does not complete other agents", () => {
  const item = caseRecord({
    questions: [{status: "open", supplier_id: null, question: "Confirm buyer scope"}],
    latest_decision_package: {
      is_stale: false, status: "incomplete",
      comparison: [{ supplier_id: "supplier-1", eligible: false,
        gates: [{status: "unknown"}], unknowns: ["Currency unstated"] }],
    },
  });
  assert.deepEqual(recordedJourney(item).completed, [false, false, false, false, false]);
  const rail = renderCaseJourney(item);
  const roles = renderWorkflow(item);
  assert.doesNotMatch(rail + roles, /✓/);
  assert.match(rail + roles, /Recorded · incomplete/);
  assert.match(roles, /Uploading an offer does not complete the other agents/);
});

test("completion requires actual search, resolved checks and communication", () => {
  const item = caseRecord({
    run: { steps: { research: { status: "complete" } } },
    messages: [{ direction: "outbound", status: "draft" }],
    latest_decision_package: {
      is_stale: false, status: "incomplete",
      comparison: [{supplier_id: "supplier-1", gates: [{status: "unknown"}]}],
    },
  });
  assert.deepEqual(recordedJourney(item).completed, [true, true, false, false, false]);
  item.messages[0].status = "sent";
  item.latest_decision_package.comparison[0].gates[0].status = "pass";
  assert.deepEqual(recordedJourney(item).completed, [true, true, true, true, false]);
  item.latest_decision_package.is_stale = true;
  assert.equal(recordedJourney(item).completed[2], false);
});

test("case motion connects buyer outcome, supplier field and commercial outcome", () => {
  const html = renderWorkflow(caseRecord());
  assert.match(html, /BUYER OUTCOME/);
  assert.match(html, /SUPPLIER FIELD/);
  assert.match(html, /COMMERCIAL OUTCOME/);
  assert.doesNotMatch(html, /Show detail|Hide detail|toggle-workflow/);
  assert.match(html, /class="workflow-detail"/);
  assert.doesNotMatch(html, /replay-journey|Replay recorded journey/);
  assert.match(html, /does not expose hidden reasoning/);
});

test("case desk presents one next step beside the current brief", () => {
  const html = renderTab(caseRecord(), "desk", null, {
    workflowExpanded: false,
    motion: {},
    person: "mira",
    health: {},
  });
  assert.match(html, /class="case-focus-grid"/);
  assert.match(html, /class="request-command"/);
  assert.match(html, /Your current brief/);
  assert.match(html, /class="case-next"/);
  assert.match(html, /Your next step/);
  assert.equal((html.match(/class="case-next"/g) || []).length, 1);
});

test("case records expose direct paths to ACC, activity, agents and permitted knowledge", () => {
  const html = renderTab(caseRecord({
    interventions: [{ response: "retrieve", reason: "Missing current terms", created_at: "2026-10-06T12:00:00Z" }],
    reusable_knowledge: [{ supplier_name: "Northstar", claim_key: "lead_time", value: 9, observed_at: "2026-10-06T11:00:00Z", fresh: true }],
  }), "desk", null, { workflowExpanded: false, motion: {}, person: "mira", health: {} });
  assert.match(html, /<section data-record-section[^>]*id="case-workflow-detail"/);
  assert.match(html, /id="case-workflow"/);
  assert.match(html, /data-action="open-acc"/);
  assert.match(html, /data-action="open-activity"/);
  assert.match(html, /data-view="knowledge"/);
  assert.match(html, /id="acc-interventions"/);
  assert.match(html, /Missing current terms/);
});

test('case counts use latest offers per supplier, not quotation revisions', () => {
  const html = renderCaseFacts(caseRecord({ quotations: [
    { id: 'q1', supplier_id: 'supplier-1', revision: 1 },
    { id: 'q2', supplier_id: 'supplier-1', revision: 2 },
  ], evidence: [{ id: 'e1' }, { id: 'e2' }] }));
  assert.match(html, /<strong>1<\/strong><span>offers<small>Latest per supplier/);
  assert.match(html, /data-view="evidence"[^]*<strong>2<\/strong>/);
  assert.match(html, /Purchases and commitments stay with you/);
});

test('case animation requires confirmed role, processing and a fresh execution lease', () => {
  const live = caseRecord({
    agent_activity: { research: { status: 'running' } },
    execution: { case_processing: true, confirmed_executing_role: 'Supplier Intelligence', confirmed_executing_capability:'research', lease_until: new Date(Date.now() + 60000).toISOString() },
  });
  assert.equal(caseRoleIsWorking(live, 'research'), true);
  assert.equal(caseRoleIsWorking(live, 'brief'), false);
  for (const change of [
    { execution: undefined },
    { execution: { ...live.execution, case_processing: false } },
    { execution: { ...live.execution, confirmed_executing_role: 'Supplier Intelligence', confirmed_executing_capability:'qualification' } },
    { execution: { ...live.execution, lease_until: '2000-01-01T00:00:00Z' } },
    { status: 'stopped' },
    { agent_activity: { research: { status: 'queued' } } },
  ]) assert.equal(caseRoleIsWorking({ ...live, ...change }, 'research'), false);
  const html = renderCaseJourney(live);
  assert.equal((html.match(/is-live/g) || []).length, 1);
  assert.match(html, /aria-label="Explore: Working · incomplete"/);
  assert.doesNotMatch(renderCaseJourney({ ...live, status: 'stopped' }), /is-live|case-live-dots/);
});

test('case journey respects the chosen portraits and role-symbol preference', () => {
  const html = renderCaseJourney(caseRecord(), {}, { agent_personas: { brief: 'gen-7', research: 'role' } });
  assert.match(html, /saqr-maryam.webp/);
  assert.doesNotMatch(html, /saqr-reem.webp|saqr-emma.webp/);
  assert.match(html, /title="Supplier Intelligence"/);
  assert.equal((html.match(/class="journey-stage/g) || []).length, 5);
});

test('case overview retains editable brief, limits, writing and history controls', () => {
  const html = renderTab(caseRecord(), 'desk', null, { person: 'mira', health: {} });
  for (const id of ['requirements-editor', 'requirements-form', 'authority-form', 'case-activity', 'acc-interventions', 'case-authority', 'case-workflow']) {
    assert.match(html, new RegExp(`id="${id}"`));
  }
  assert.match(html, /data-generation="brief-case"/);
  assert.match(html, /Working limits/);
  assert.match(html, /Case companion/);
  assert.match(html, /No purchase authority delegated/);
  const stopped = renderTab(caseRecord({ status: 'stopped' }), 'desk', null, { person: 'mira', health: {} });
  assert.match(stopped, /data-case-state="stopped"/);
  assert.doesNotMatch(stopped, /data-case-state="working"/);
});

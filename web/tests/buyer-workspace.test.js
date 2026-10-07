import test from "node:test";
import assert from "node:assert/strict";

import {
  SCENARIO_CASES,
  agentPortfolio,
  orderedCases,
  recordedEmirate,
  renderSourcingDesk,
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
import { renderTab } from "../src/cases/workspace.js";
import {
  recordedJourney,
  renderCaseJourney,
  renderWorkflow,
} from "../src/components/workflow-view.js";
import { buildCasePayload } from "../src/requests/form.js";
import { renderAuthority } from "../src/cases/authority.js";
import { renderResearchEvidence, renderSettings, renderSystemRecord } from "../src/secondary-views.js";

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
  assert.match(html, /Case Authority/);
  assert.match(html, /Any supplier added to this case/);
  assert.match(html, /Local sandbox only/);
  assert.match(html, /Buyer removed follow-up permission/);
  assert.match(html, /Operating spend control is not active/);
  assert.doesNotMatch(html, /purchase_authority.*true/);
});

test("technical and academic pages distinguish recorded data from unrun studies", () => {
  const system = renderSystemRecord({ scope: "local", case: { id: "case-1", title: "Task chairs", status: "active", phase: "brief", requirement_version: 1, authority_version: 1, run: null }, actions: [], interventions: [], outbox: [], model_calls: [], activity: [] }, { mailbox: "sandbox", external_actions: "disabled", model_configured: false, validated_scope: { jurisdiction: "UAE", language: "en", category: "one category" } });
  assert.match(system, /No run recorded/);
  assert.match(system, /No model call recorded/);
  assert.match(system, /no authenticated operator/i);
  assert.doesNotMatch(system, /Retry send/);
  const research = renderResearchEvidence({ sharing: "Local owner view", artifacts: {}, tracks: [
    { id: "nlp", title: "Applied NLP · Fall", status: "measured_development_fixture", contribution: "Grounded retrieval", finding: "Lexical beat concept proxy", metrics: { lexical_recall_at_3: 0.9167 }, limit: "Tiny fixture", sources: [] },
    { id: "capstone", title: "Individual capstone · later", status: "future_phase", contribution: "Fresh evaluation", finding: "Four-arm study has not run", metrics: {}, limit: "Model access pending", sources: [] },
  ] }, []);
  assert.match(research, /Lexical beat concept proxy/);
  assert.match(research, /Four-arm study has not run/);
  assert.match(research, /Load labelled development replay/);
  const settings = renderSettings({ style: "precision", appearance: "light", reducedMotion: true, person: "mira", health: { external_actions: "disabled" } });
  assert.match(settings, /data-motion-choice="reduced" aria-pressed="true"/);
  assert.match(settings, /Case authority is set in each sourcing case/);
});

test("buyer queue gives unresolved questions priority", () => {
  const item = caseRecord({ open_question_count: 2 });
  assert.equal(caseBucket(item), "Needs you");
  assert.match(nextAction(item).reason, /2 unresolved buyer questions/);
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
  });
  const html = renderSourcingDesk([item]);
  assert.match(html, /See the sourcing field before opening a case\./);
  assert.match(html, /Where Saqr is working now\./);
  assert.match(html, /Five specialists\./);
  assert.match(html, /Sourcing Brief Agent/);
  assert.match(html, /Market Research Agent/);
  assert.match(html, /Qualification Agent/);
  assert.match(html, /Outreach &amp; Negotiation Agent/);
  assert.match(html, /Commercial Comparison Agent/);
  assert.match(html, /UAE-wide · emirate not specified/);
  assert.match(html, /brief needs your judgment/i);
  assert.match(html, /Commercial authority remains with the buyer/);
  assert.match(html, /does not invent location, progress, savings or confidence/i);
  assert.doesNotMatch(html, /data-(?:confidence|savings)-score/i);
});

test("regional command scenario exposes ten labelled illustrative cases", () => {
  const html = renderSourcingDesk([], { mode: "scenario" });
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
  assert.match(html, /class="regional-map-scan"/);
  assert.match(html, /class="regional-falcon-presence"/);
  assert.equal((html.match(/class="regional-falcon-frame/g) || []).length, 9);
  for (let frame = 1; frame <= 9; frame += 1) {
    assert.match(html, new RegExp(`al-hurr-v12-frame-${String(frame).padStart(2, "0")}\\.png`));
  }
  assert.doesNotMatch(html, /al-hurr-wing-(?:up|upper-mid|mid|lower-mid|down)-v11\.png/);
  assert.doesNotMatch(html, /Replay flight/);
  assert.doesNotMatch(html, /falcon-flight|al-hurr-flight\.png|replay-falcon/);
  assert.match(html, /class="regional-agent-route"/);
  assert.match(html, /class="agent-role-icon"/);
  assert.match(html, /data-agent-stage="brief"/);
  assert.match(html, /data-agent-stage="research"/);
  assert.match(html, /data-agent-stage="qualification"/);
  assert.match(html, /data-agent-stage="outreach"/);
  assert.match(html, /data-agent-stage="comparison"/);
  assert.match(html, /data-focus-agent="all"/);
});

test("recorded cases remain the truthful default, including a load failure", () => {
  const html = renderSourcingDesk([], {}, "Service unavailable");
  assert.match(html, /data-command-mode="recorded"/);
  assert.match(html, /data-desk-mode="recorded" aria-pressed="true"/);
  assert.match(html, /Explore illustrative scenario/);
  assert.match(html, /Saved cases could not be loaded/);
  assert.match(html, /RECORDED CASES UNAVAILABLE/);
  assert.match(html, /<dt>Open cases<\/dt><dd>—<\/dd>/);
  assert.doesNotMatch(html, /10 illustrative cases/);
});

test("regional command does not infer an emirate from a UAE-wide case", () => {
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "UAE" })), null);
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Not specified" })), null);
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Abu Dhabi, UAE" })), "Abu Dhabi");
  assert.equal(recordedEmirate(caseRecord({ jurisdiction: "Ras Al Khaimah" })), "Ras Al Khaimah");
});

test("agent field derives engagement from saved workflow steps", () => {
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
  assert.equal(agents.outreach.active.length, 1);
  assert.equal(agents.outreach.buyer.length, 1);
  assert.equal(agents.qualification.assignments.length, 0);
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
  assert.equal((html.match(/class="journey-stage current/g) || []).length, 1);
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
  assert.match(renderCaseJourney(item), /aria-current="step"[^>]*><span class="journey-index">05/);
});

test("case motion connects buyer outcome, supplier field and commercial outcome", () => {
  const html = renderWorkflow(caseRecord());
  assert.match(html, /BUYER OUTCOME/);
  assert.match(html, /SUPPLIER FIELD/);
  assert.match(html, /COMMERCIAL OUTCOME/);
  assert.match(html, /Replay recorded journey/);
  assert.match(html, /does not expose hidden reasoning/);
});

test("case desk presents one persistent buyer station beside the case motion", () => {
  const html = renderTab(caseRecord(), "desk", null, {
    workflowExpanded: false,
    motion: {},
    person: "mira",
    health: {},
  });
  assert.match(html, /class="case-command-grid case-editorial-layout"/);
  assert.match(html, /class="case-operating-sheet"/);
  assert.match(html, /What the market must satisfy/);
  assert.match(html, /BUYER STATION/);
  assert.match(html, /Your next commercial move/);
  assert.equal((html.match(/BUYER STATION/g) || []).length, 1);
});

test("case records expose direct paths to ACC, activity, agents and permitted knowledge", () => {
  const html = renderTab(caseRecord({
    interventions: [{ response: "retrieve", reason: "Missing current terms", created_at: "2026-10-06T12:00:00Z" }],
    reusable_knowledge: [{ supplier_name: "Northstar", claim_key: "lead_time", value: 9, observed_at: "2026-10-06T11:00:00Z", fresh: true }],
  }), "desk", null, { workflowExpanded: false, motion: {}, person: "mira", health: {} });
  assert.match(html, /data-action="open-workflow"/);
  assert.match(html, /data-action="open-acc"/);
  assert.match(html, /data-action="open-activity"/);
  assert.match(html, /data-view="knowledge"/);
  assert.match(html, /id="acc-interventions"/);
  assert.match(html, /Missing current terms/);
});

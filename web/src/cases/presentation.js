import { decisionIsStale, escapeHtml as escape } from "../comparisons/table.js?v=20261009-buyer-context-2";
import {supplierThreadParams,visibleThreadSupplier} from '../engage/thread-link.js';

export const label = (value) =>
  String(value || "").replaceAll("_", " ").replaceAll("-", " ");

export const date = (value) =>
  value
    ? new Intl.DateTimeFormat("en-AE", {
        dateStyle: "medium",
        timeStyle: "short",
      }).format(new Date(value))
    : "Not recorded";

export function valueText(value) {
  if (value == null || value === "") return "Unknown";
  if (Array.isArray(value)) return value.map(valueText).join(", ");
  if (typeof value !== "object") return String(value);
  if (Array.isArray(value.lines) && Array.isArray(value.charges)) {
    const priced = value.lines.filter((line) => line.rate_basis !== "component").length;
    return `${priced} priced service entries · ${value.lines.length - priced} included components · ${value.charges.length} charges · ${value.conditions?.length || 0} conditions · ${value.currency || "Currency unstated"}`;
  }
  const fields = {
    currency: "Currency",
    unit_price: "Unit price",
    quantity: "Quantity",
    delivery_charge: "Delivery charge",
    lead_time_days: "Lead time (days)",
    minimum_order_quantity: "Minimum order",
    valid_until: "Valid until",
  };
  return Object.entries(value)
    .filter(([key]) => !["supplier_id", "source_evidence_id"].includes(key))
    .filter(([, item]) => item == null || typeof item !== "object" || Object.keys(item).length)
    .map(([key, item]) => `${fields[key] || label(key)}: ${valueText(item)}`)
    .join(" · ");
}

export function requirement(caseData, key) {
  const records =
    caseData.requirements?.requirements || caseData.current_requirements || [];
  return records.find((item) => item.key === key);
}

const requirementPriority = [
  "quantity",
  "standard",
  "lead_time_days",
  "jurisdiction",
];

export function importantRequirements(caseData, limit = 3) {
  const records = [
    ...(caseData.requirements?.requirements ||
      caseData.current_requirements ||
      []),
  ];
  return records
    .sort((left, right) => {
      const leftIndex = requirementPriority.indexOf(left.key);
      const rightIndex = requirementPriority.indexOf(right.key);
      const leftRank = leftIndex === -1 ? requirementPriority.length : leftIndex;
      const rightRank = rightIndex === -1 ? requirementPriority.length : rightIndex;
      return leftRank - rightRank;
    })
    .slice(0, limit);
}

export function requirementText(item, { includeLabel = true } = {}) {
  if (!item) return "Not recorded";
  const operators = {
    equals: "",
    lte: "≤ ",
    gte: "≥ ",
    contains: "Includes ",
    true: "Required",
  };
  const operator = operators[item.operator] ?? `${label(item.operator)} `;
  const monetary = item.value_type === "money";
  const value = item.operator === "true" ? "" : `${monetary ? `${item.currency || "currency unknown"} ` : ""}${valueText(item.value)}`;
  const unit = item.unit ? `${monetary ? " / " : " "}${item.unit}` : "";
  const tolerance = monetary && item.tolerance != null ? ` (absolute tolerance ${item.tolerance})` : "";
  const fact = `${operator}${value}${unit}${tolerance}`.trim();
  const name = item.label || label(item.key);
  return includeLabel ? `${name}: ${fact}` : fact;
}

export function currentTitle(caseData) {
  const originalRecords =
    caseData.requirement_versions?.[0]?.requirements ||
    caseData.original_requirements ||
    [];
  const original = originalRecords.find((item) => item.key === "quantity")?.value;
  const current = requirement(caseData, "quantity")?.value;
  const prefix = `${original} `;
  return original && current && caseData.title.startsWith(prefix)
    ? `${current} ${caseData.title.slice(prefix.length)}`
    : caseData.title;
}

export function latestQuotes(caseData) {
  const latest = new Map();
  for (const quote of caseData.quotations || []) {
    const existing = latest.get(quote.supplier_id);
    if (!existing || Number(quote.revision) > Number(existing.revision))
      latest.set(quote.supplier_id, quote);
  }
  return latest;
}

export function previousQuote(caseData, supplierId, revision) {
  return (caseData.quotations || [])
    .filter(
      (quote) =>
        quote.supplier_id === supplierId && Number(quote.revision) < Number(revision),
    )
    .sort((a, b) => Number(b.revision) - Number(a.revision))[0];
}

export function supplierFocus(caseData, supplierId) {
  const quote = latestQuotes(caseData).get(supplierId);
  const row = caseData.latest_decision_package?.comparison?.find(
    (item) => item.supplier_id === supplierId,
  );
  if (!quote)
    return {
      key: "no-quote",
      label: "Quotation required",
      title: "Request current commercial terms",
      reason: "No quotation is recorded for this supplier.",
      tone: "warning",
    };
  if (decisionIsStale(caseData))
    return {
      key: "recheck",
      label: "Recheck required",
      title: "Recheck this offer against the current request",
      reason: `The saved comparison does not reflect quotation revision ${quote.revision} and the current request.`,
      tone: "historical",
    };
  const failed = row?.gates?.find((gate) => gate.status === "fail");
  if (failed)
    return {
      key: "failed",
      label: "Condition failed",
      title: `${failed.label} does not meet the current request`,
      reason: failed.explanation,
      tone: "danger",
    };
  const unknown = row?.gates?.find((gate) => gate.status === "unknown");
  if (unknown)
    return {
      key: "unknown",
      label: "Evidence required",
      title: `${unknown.label} is unresolved`,
      reason: unknown.explanation,
      tone: "warning",
    };
  if (row?.eligible)
    return {
      key: "comparable",
      label: "Comparable",
      title: "Current mandatory conditions are supported",
      reason: "This offer can enter the current commercial comparison.",
      tone: "good",
    };
  return {
    key: "incomplete",
    label: "Terms incomplete",
    title: "Complete the commercial record",
    reason: row?.unknowns?.[0] || "Current fit has not been established.",
    tone: "warning",
  };
}

export function evidenceGroups(records = []) {
  const groups = {
    attention: [],
    current: [],
    historical: [],
  };
  for (const item of records) {
    if (item.evidence_status === "superseded") groups.historical.push(item);
    else if (["unresolved", "contradicted"].includes(item.evidence_status))
      groups.attention.push(item);
    else groups.current.push(item);
  }
  return groups;
}

export function decisionState(caseData) {
  const decision = caseData.latest_decision_package;
  const stale = decision?.is_stale ?? decisionIsStale(caseData, decision);
  if (!decision) return { key: "none", label: "No current comparison", tone: "neutral" };
  if (stale) return { key: "historical", label: "Historical comparison", tone: "historical" };
  const eligible = (decision.comparison || []).filter((row) => row.eligible).length;
  if (decision.status === "decision_ready")
    return {
      key: "ready",
      label: `Decision ready · ${eligible} comparable`,
      tone: "good",
    };
  return {
    key: "incomplete",
    label: `${eligible} comparable · ${caseData.completion?.minimum_comparable_quotes || 1} required`,
    tone: "warning",
  };
}

export function commandCaseDestination(caseData) {
  if (caseData.status === "stopped") return { view: "desk" };
  const supplierIds = new Set((caseData.suppliers || [])
    .filter(supplier => visibleThreadSupplier(caseData,supplier))
    .map(supplier => supplier.id));
  const reply = (caseData.messages || []).findLast(message =>
    message.direction === "inbound" && message.status === "needs_review" && supplierIds.has(message.supplier_id));
  if (reply) return Object.fromEntries(supplierThreadParams(caseData.data_label,reply.supplier_id,reply.id));
  if (firstOpenQuestion(caseData)||Number(caseData.open_question_count||0)>0)
    return {view:"requirements"};
  return { view: decisionState(caseData).key === "ready" ? "decision" : "desk" };
}

export function workState(caseData) {
  const run = caseData.run;
  if (caseData.status === "stopped")
    return { key: "stopped", label: "Work stopped", tone: "historical" };
  if (Number(caseData.replies_needing_review || 0) > 0)
    return { key: "needs_buyer", label: "Reply needs review", tone: "warning" };
  const decision = decisionState(caseData);
  if (decision.key === "ready" && caseData.status === "decision_ready") return decision;
  const research = caseData.agent_activity?.research;
  if (research && run?.status !== "running") {
    const names = {prepared:"Research ready to start",answer_ready:"Research answer saved",queued:"Research queued",running:"Research in progress",paused:"Research paused",changed:"Research needs review",needs_detail:"Research needs your input",failed:"Research needs attention",ready_for_qualification:"Research saved for qualification"};
    return {key:research.status,label:names[research.status] || `Research · ${label(research.status)}`,tone:["failed","needs_detail","changed"].includes(research.status)?"warning":"neutral"};
  }
  if (decision.key === "incomplete" && !["queued", "running", "waiting", "needs_buyer", "blocked"].includes(run?.status))
    return { ...decision, label: "Comparison incomplete" };
  if (!run) return { key: "not_recorded", label: "No run recorded", tone: "neutral" };
  const labels = {
    queued: "Current check queued",
    running: "Sourcing team working",
    waiting: "Waiting on suppliers",
    needs_buyer: "Buyer input needed",
    blocked: "Work blocked",
    complete: "Work complete",
    stopped: "Work stopped",
  };
  return {
    key: run.status,
    label: labels[run.status] || label(run.status),
    tone: ["needs_buyer", "blocked"].includes(run.status)
      ? "warning"
      : run.status === "complete"
        ? "good"
        : "neutral",
  };
}

function firstOpenQuestion(caseData) {
  return (caseData.questions || []).find(
    (question) => question.status === "open" && !question.supplier_id,
  );
}

function firstSupplierIssue(caseData) {
  const decision = caseData.latest_decision_package;
  if (!decision || decisionIsStale(caseData, decision)) return null;
  return (decision.comparison || []).find((row) => !row.eligible) || null;
}

export function nextAction(caseData) {
  const work = workState(caseData);
  const decision = decisionState(caseData);
  const question = firstOpenQuestion(caseData);
  const issue = firstSupplierIssue(caseData);
  if (caseData.status === "stopped")
    return {
      title: "This case is stopped. The saved record is intact.",
      reason: "No sourcing action is running. Evidence, quotations and history remain available.",
      label: "Review saved evidence",
      view: "evidence",
    };
  const researchDraft = caseData.agent_activity?.research;
  if (decision.key !== "ready" && caseData.run?.status !== "running" && ["prepared","needs_detail"].includes(researchDraft?.status))
    return {title:work.label,reason:researchDraft.detail,label:"Review market research",view:"agent-research"};
  if (question)
    return {
      title: "The brief needs your judgment.",
      reason: question.question,
      label: "Review the brief",
      view: "requirements",
    };
  if (Number(caseData.open_question_count || 0) > 0)
    return {
      title: "The brief needs your judgment.",
      reason: `${caseData.open_question_count} unresolved buyer ${Number(caseData.open_question_count) === 1 ? "question remains" : "questions remain"} in the current brief.`,
      label: "Review the brief",
      view: "requirements",
    };
  if (Number(caseData.replies_needing_review || 0) > 0)
    return {
      title: "A supplier reply needs review.",
      reason: "Receipt is recorded. Its commercial terms are not accepted until the reviewed quotation is saved.",
      label: "Review supplier reply",
      view: "suppliers",
    };
  if (decision.key === "ready")
    return {
      title: "The current evidence supports a decision package.",
      reason: caseData.latest_decision_package.recommendation.reason,
      label: "Review decision",
      view: "decision",
    };
  const research = caseData.agent_activity?.research;
  if (research && caseData.run?.status !== "running" && ["prepared","answer_ready","queued","running","paused","changed","needs_detail","failed","limit","ready_for_qualification"].includes(research.status))
    return {title: work.label, reason:research.detail, label:"Review market research", view:"agent-research"};
  if (["queued", "running"].includes(work.key))
    return {
      title: work.key === "queued" ? "A current-state check is queued." : "The sourcing team is working.",
      reason: caseData.run?.reason || "Open the recorded work to inspect its current stage.",
      label: "View current work",
      action: "open-workflow",
    };
  if (work.key === "waiting")
    return {
      title: issue
        ? `${issue.supplier_name} has an unresolved commercial condition.`
        : "Saqr is waiting on supplier information.",
      reason: issue
        ? [...new Set([...(issue.unknowns || []), ...(issue.gates || []).filter((gate) => gate.status !== "pass").map((gate) => gate.explanation)])].join(" · ")
        : caseData.run?.reason || "Routine follow-ups continue within the recorded mandate.",
      label: issue ? "Inspect supplier terms" : "Open correspondence",
      view: "suppliers",
      supplierId: issue?.supplier_id || null,
    };
  if (decision.key === "historical")
    return {
      title: "Current inputs changed. Earlier offers need a fresh check.",
      reason: `Requirements v${caseData.active_requirement_version} no longer match the saved comparison. Historical terms remain inspectable.`,
      label: "Continue current check",
      action: "continue",
    };
  if (["needs_buyer", "blocked"].includes(work.key))
    return {
      title: work.label,
      reason: caseData.run?.reason || "Inspect the recorded exception before sourcing continues.",
      label: "Review the exception",
      action: "open-workflow",
    };
  return {
    title: "Move the sourcing case forward.",
    reason: "Review the current requirements and mandate, then continue the permitted sourcing work.",
    label: "Continue sourcing",
    action: "continue",
  };
}

export function statusBadge(text, tone = "neutral") {
  return `<span class="state-badge ${escape(tone)}">${escape(text)}</span>`;
}

export function caseBucket(caseData) {
  const work = workState(caseData);
  const decision = decisionState(caseData);
  if (caseData.status === "stopped") return "Stopped";
  if (
    caseData.buyer_attention?.needs_buyer
    || ["needs_buyer", "blocked"].includes(work.key)
    || Number(caseData.open_question_count || 0)
    || Number(caseData.replies_needing_review || 0)
  )
    return "Needs you";
  if (decision.key === "ready") return "Ready";
  if (["queued", "running"].includes(work.key)) return "In progress";
  if (work.key === "waiting") return "Waiting";
  return "Not started";
}

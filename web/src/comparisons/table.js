const money = (value, currency) => value == null ? "Unknown" : new Intl.NumberFormat("en-AE", { style: "currency", currency: currency || "AED", maximumFractionDigits: 2 }).format(Number(value));

export function renderComparison(caseData) {
  const decision = caseData.latest_decision_package;
  if (!decision) {
    return `<div class="error-state"><h2>No comparison yet</h2><p>Record supplier evidence and quotations, then refresh the comparison.</p></div>`;
  }
  const stale = decisionIsStale(caseData, decision);
  const recommendation = decision.recommendation;
  const rows = decision.comparison.map(row => `
    <tr>
      <td><strong>${escapeHtml(row.supplier_name)}</strong><br><span class="quiet">Revision ${row.quote_revision ?? "—"}</span></td>
      <td>${row.gates.map(gate => `<span class="gate ${gate.status}" title="${escapeHtml(gate.explanation)}">${escapeHtml(gate.label)} · ${gate.status}</span>`).join("")}</td>
      <td>${row.unknowns.length ? row.unknowns.map(escapeHtml).join("<br>") : "None"}</td>
      <td class="number"><strong>${money(row.total, row.currency)}</strong></td>
      <td>${row.eligible ? '<span class="gate pass">Eligible</span>' : '<span class="gate unknown">Not comparable</span>'}</td>
    </tr>`).join("");
  return `
    <div class="content-limit">
      <div class="section-heading"><div><h2>Commercial comparison</h2><p>Mandatory gates are applied before price or preference.</p></div><span class="small-badge">Requirement v${decision.requirement_version}</span></div>
      ${stale ? `<div class="stale-warning"><strong>Refresh required.</strong> This package predates the current requirements or quotation revisions. Keep it for history, but do not rely on it for a commercial decision.</div>` : ""}
      <div class="recommendation ${decision.status === "incomplete" ? "incomplete" : ""}">
        <h3>${decision.status === "decision_ready" ? "Decision-ready recommendation" : "Explicitly incomplete outcome"}</h3>
        <p><strong>${recommendation.supplier_name ? escapeHtml(recommendation.supplier_name) : "No supplier recommended"}</strong></p>
        <p>${escapeHtml(recommendation.reason)}</p><p class="quiet">${escapeHtml(recommendation.buyer_authority)}</p>
      </div>
      <table class="record-table"><thead><tr><th>Supplier</th><th>Mandatory gates</th><th>Unknowns</th><th class="number">Supported total</th><th>Outcome</th></tr></thead><tbody>${rows}</tbody></table>
    </div>`;
}

export function decisionIsStale(caseData, decision = caseData.latest_decision_package) {
  if (!decision) return false;
  if (Number(decision.requirement_version) !== Number(caseData.active_requirement_version)) return true;
  const currentRevision = new Map();
  for (const quote of caseData.quotations || []) {
    currentRevision.set(quote.supplier_id, Math.max(currentRevision.get(quote.supplier_id) || 0, Number(quote.revision)));
  }
  return (decision.comparison || []).some(row => Number(row.quote_revision || 0) !== Number(currentRevision.get(row.supplier_id) || 0));
}

export function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>'"]/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" })[char]);
}

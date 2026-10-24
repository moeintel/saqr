import { escapeHtml as escape } from "../comparisons/table.js?v=20261006-7";
import { date, label, valueText } from "../cases/presentation.js?v=20261009-buyer-context-2";

export function renderEvidenceSource(item, caseData) {
  const supplier = caseData.suppliers?.find((record) => record.id === item.supplier_id);
  return `<span class="eyebrow">SOURCE INSPECTOR</span><h2>${escape(humanClaim(item.claim_key))}</h2><p class="source-subtitle">${supplier ? `${escape(supplier.name)} · ` : ""}${escape(item.source_label)} · version ${item.version}</p><div class="source-verdict"><div><span>Recorded value</span><strong>${escape(valueText(item.value))}</strong></div><div><span>Evidence state</span><strong class="evidence-status ${escape(item.evidence_status)}">${escape(label(item.evidence_status))}</strong></div><div><span>Applies to</span><strong>${escape(item.scope)}</strong></div></div><div class="source-passage"><span class="eyebrow">RETAINED SOURCE PASSAGE</span><blockquote>${escape(item.passage)}</blockquote></div><h3 class="source-trace-title">Trace and validity</h3><dl class="source-details">${[
    ["Claim value", valueText(item.value)],
    ["Status", label(item.evidence_status)],
    ["Scope", item.scope],
    ["Observed", date(item.observed_at)],
    ["Valid until", item.valid_until ? date(item.valid_until) : "Not recorded"],
    ["Page", item.page || "Source location not recorded"],
    ["Access", item.confidentiality],
  ].map(([term, value]) => `<dt>${term}</dt><dd>${escape(value)}</dd>`).join("")}</dl>${item.valid_until && new Date(item.valid_until) < new Date() ? '<p class="source-warning">This recorded validity date has passed. Recheck before relying on the claim.</p>' : ""}`;
}

export function renderDocumentSource(document) {
  return `<span class="eyebrow">SOURCE DOCUMENT</span><h2>${escape(document.filename)}</h2><p class="source-subtitle">Extraction state · ${escape(document.extraction_status)}</p><div class="source-passage"><span class="eyebrow">EXTRACTED TEXT</span><pre class="document-text">${escape(document.extracted_text || "No text was extracted. The original document is retained.")}</pre></div><p class="small-note">Retained document hash · SHA-256 ${escape(document.sha256)}</p>`;
}

export function humanClaim(key) {
  const names = {
    lead_time_days: "Delivery lead time",
    delivery_charge: "Delivery charge",
    minimum_order_quantity: "Minimum order quantity",
    unit_price: "Unit price",
    valid_until: "Quotation validity",
    standard: "Product standard",
    quantity: "Quoted quantity",
  };
  return names[key] || String(key || "Source claim").replaceAll("_", " ");
}

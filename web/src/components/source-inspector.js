import { escapeHtml as escape } from "../comparisons/table.js?v=20261006-7";
import { date, label, valueText } from "../cases/presentation.js?v=20261009-buyer-context-2";

function sourceValidityDate(value) {
  if (!value) return null;
  let timestamp = String(value).replace(' ', 'T');
  const parts = /^(\d{4})-(\d{2})-(\d{2})(?:T|$)/.exec(timestamp);
  if (!parts) return null;
  const calendar = new Date(`${parts[1]}-${parts[2]}-${parts[3]}T00:00:00Z`);
  if (calendar.getUTCFullYear() !== Number(parts[1]) || calendar.getUTCMonth() + 1 !== Number(parts[2]) || calendar.getUTCDate() !== Number(parts[3])) return null;
  // Preserve the API rule: date-only and timezone-free legacy values mean UTC.
  if (/^\d{4}-\d{2}-\d{2}$/.test(timestamp)) timestamp += 'T00:00:00Z';
  else if (!/(Z|[+-]\d{2}:\d{2})$/i.test(timestamp)) timestamp += 'Z';
  const expiry = new Date(timestamp);
  return Number.isFinite(expiry.getTime()) ? expiry : null;
}
export function sourceValidityLabel(value) {
  if (!value) return 'Validity not recorded';
  const expiry = sourceValidityDate(value);
  return expiry ? `Valid until ${date(expiry)}` : 'Validity could not be read; recheck required.';
}
export function sourceValidityWarning(value, atTime = Date.now()) {
  if (!value) return 'No expiry supplied; recheck required.';
  const expiry = sourceValidityDate(value);
  if (!expiry) return 'Validity could not be read; recheck required.';
  return expiry.getTime() <= Number(atTime) ? 'Recorded validity has expired; recheck required.' : null;
}

export function renderEvidenceSource(item, caseData) {
  const warning = sourceValidityWarning(item.valid_until);
  const validity = sourceValidityDate(item.valid_until);
  const supplier = caseData.suppliers?.find((record) => record.id === item.supplier_id);
  const certificate = item.claim_key === 'registry_certificate_sector';
  const officialPdf = certificate && /^https:\/\/accreditation\.eiac\.gov\.ae\/api\/return_pdf_file\?file_name=[A-Za-z0-9]+\.pdf#page=[0-9]+$/.test(item.source_uri || '');
  const sourceLink = officialPdf ? `<p><a href="${escape(item.source_uri)}" target="_blank" rel="noopener noreferrer">Open official certificate ↗</a></p>` : '';
  return `<span class="eyebrow">SOURCE INSPECTOR</span><h2>${escape(humanClaim(item.claim_key))}</h2><p class="source-subtitle">${supplier ? `${escape(supplier.name)} · ` : ""}${escape(item.source_label)} · version ${item.version}</p><div class="source-verdict"><div><span>Recorded value</span><strong>${escape(valueText(item.value))}</strong></div><div><span>Evidence state</span><strong class="evidence-status ${escape(item.evidence_status)}">${escape(label(item.evidence_status))}</strong></div><div><span>Applies to</span><strong>${escape(item.scope)}</strong></div></div><div class="source-passage"><span class="eyebrow">RETAINED SOURCE PASSAGE</span><blockquote>${escape(item.passage)}</blockquote></div><h3 class="source-trace-title">Trace and validity</h3><dl class="source-details">${[
    ["Claim value", valueText(item.value)],
    ["Status", label(item.evidence_status)],
    ["Scope", item.scope],
    ["Observed", date(item.observed_at)],
    [certificate ? "Recheck by" : "Valid until", validity ? date(validity) : item.valid_until ? `Unrecognized date: ${item.valid_until}` : "Not recorded"],
    ["Page", item.page || "Source location not recorded"],
    ["Access", item.confidentiality],
  ].map(([term, value]) => `<dt>${term}</dt><dd>${escape(value)}</dd>`).join("")}</dl>${sourceLink}${warning ? `<p class="source-warning">${escape(warning)}</p>` : ""}`;
}

export function documentReadingNotice(document) {
  const notices=[];
  if(document.pages?.some(page=>page.reading?.method==='local_ocr'))notices.push('This is machine-read text from a scanned original. Review every original page and extracted text segment before using its prices. Unreadable or incorrect text needs a reviewed readable source; OCR confidence is not proof of accuracy.');
  if(document.pages?.some(page=>page.reading?.image_text==='not_read'))notices.push('Some PDF pages contain images whose text has not been read. Inspect the original or re-upload it and select pages for image reading. This reading does not establish complete diagram or condition coverage.');
  return notices.join(' ');
}

export function renderDocumentSource(document) {
  const notice=documentReadingNotice(document);
  const original=typeof document.original_url==='string' && /^\/api\/cases\/[^/]+\/documents\/[^/]+\/original$/.test(document.original_url)
    ? `<p><a href="${escape(document.original_url)}" download>Download retained original file ↗</a></p>` : '';
  const nativeLayers=(document.pages||[]).filter(page=>page.reading?.selection==='explicit_page' && typeof page.reading.native_text_layer?.text==='string');
  const comparison=nativeLayers.length?`<section class="source-passage"><h3>Native text from selected pages · comparison only</h3><p>The image reading above is the primary draft. This retained text layer is not a second price list or accepted supplier terms.</p>${nativeLayers.map(page=>`<h3>Page ${escape(page.page)}</h3><pre class="document-text">${escape(page.reading.native_text_layer.text||'No native text was readable.')}</pre>`).join('')}</section>`:'';
  const alternatives=(document.pages||[]).flatMap(page=>(Array.isArray(page.reading?.alternate_readings)?page.reading.alternate_readings:[]).map(item=>({page:page.page,...item})));
  const disagreements=alternatives.length?`<section class="source-passage"><h3>Reader disagreements · original review required (${alternatives.length})</h3><p>These are alternative machine readings of the same image regions, not extra prices or accepted supplier terms. Check the original before relying on either reading.</p><ul>${alternatives.map(item=>`<li>Page ${escape(item.page)} · main reading: <q>${escape(Array.isArray(item.primary_text)?item.primary_text.join(' / '):'Unavailable')}</q> · alternate: <q>${escape(item.alternate_text||'Unavailable')}</q></li>`).join('')}</ul></section>`:'';
  return `${notice?`<p class="source-warning" role="status">${escape(notice)}</p>`:''}<span class="eyebrow">SOURCE DOCUMENT</span><h2>${escape(document.filename)}</h2><p class="source-subtitle">Extraction state · ${escape(document.extraction_status)}</p>${original}<div class="source-passage"><span class="eyebrow">EXTRACTED TEXT</span><pre class="document-text">${escape(document.extracted_text || "No text was extracted. The original document is retained.")}</pre></div><p class="small-note">Retained document hash · SHA-256 ${escape(document.sha256)}</p>${comparison}${disagreements}`;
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
    registry_certificate_sector: "Official sector scope",
  };
  return names[key] || String(key || "Source claim").replaceAll("_", " ");
}

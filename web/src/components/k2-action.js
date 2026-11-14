import { escapeHtml as escape } from "../comparisons/table.js?v=20261006-7";

// One shared pattern for language generation. It never edits commercial fields.
export function renderK2Field(
  caseData,
  { surface, supplierId = null, title, text = "", hint = "" },
) {
  const records = (caseData.drafts || []).filter(
    (draft) => draft.surface === surface && draft.supplier_id === supplierId,
  );
  const accepted = records.find((draft) => draft.status === "applied");
  const proposed = records.find((draft) => draft.status === "proposed");
  const pending = records.find((draft) => draft.status === "generating");
  const latest = records[0];
  const supplier = caseData.suppliers.find((item) => item.id === supplierId);
  const fingerprint =
    supplier?.context_fingerprint || caseData.context_fingerprint;
  const stale =
    proposed &&
    (proposed.context_fingerprint !== fingerprint ||
      proposed.parent_id !== (accepted?.id || null));
  const stopped = caseData.status === "stopped";
  const needsComparison =
    surface === "decision" &&
    (!caseData.latest_decision_package ||
      caseData.latest_decision_package.is_stale);
  const key = `${surface}-${supplierId || "case"}`;
  const currentText = accepted?.body || text;
  const rfqStarter = surface === "rfq" && !accepted;
  return `<section class="generation-field" data-generation="${key}" data-surface="${surface}" data-supplier-id="${supplierId || ""}">
    <div class="generation-heading"><div><span class="eyebrow">CONTROLLED WRITING ASSISTANCE</span><h3>${escape(title)}</h3></div><button class="k2-button" data-action="generate" type="button" ${pending || stopped || needsComparison ? "disabled" : ""}><span class="k2-mark">AI</span> ${pending ? "Generating…" : currentText ? "Regenerate with AI" : "Generate with AI"}<span class="sr-only"> ${escape(title)}</span></button></div>
    ${needsComparison ? '<p class="field-note">Refresh the decision package before generating its explanation.</p>' : ""}
    ${hint ? `<p class="field-note">${escape(hint)}</p>` : ""}
    <label class="sr-only" for="accepted-${key}">${escape(title)} — ${rfqStarter ? "starter wording" : "accepted text"}</label><textarea id="accepted-${key}" class="accepted-text" readonly rows="4">${escape(currentText)}</textarea>
    <div class="generation-state" aria-label="Writing state"><span class="complete"><i aria-hidden="true">✓</i> Current case context</span><span class="${proposed || pending || accepted ? "complete" : ""}"><i aria-hidden="true">${proposed || pending || accepted ? "✓" : "○"}</i> AI draft</span><span class="${accepted ? "complete" : ""}"><i aria-hidden="true">${accepted ? "✓" : "○"}</i> Buyer applied</span></div>
    <div class="field-footer"><span>${accepted ? `Accepted wording · requirements v${accepted.requirement_version}${accepted.context_fingerprint !== fingerprint ? " · context changed" : ""}` : rfqStarter ? "Starter wording · no draft applied" : "Current record · no generated wording applied"}</span><span>${escape(accepted?.model?.label || (pending ? "Request in progress" : "Shared Model Service"))}</span></div>
    ${latest?.status === "failed" ? `<p class="inline-error" role="alert">${escape(latest.error)} Saved wording is retained.</p>` : ""}
    ${pending ? '<p class="generation-progress" role="status">Generating from this case’s current context. You can return later; the request is recorded.</p>' : ""}
    ${
      proposed
        ? `<div class="draft-panel" data-draft="${proposed.id}"><div class="section-heading"><strong>Proposed wording</strong><span class="small-badge">${escape(proposed.model?.label || "Model draft")}</span></div><p class="field-note">Requirements v${proposed.requirement_version} · ${proposed.source_ids.length} source references · review before applying</p>
      <label for="draft-${proposed.id}">Edit the draft</label><textarea id="draft-${proposed.id}" data-draft-body rows="5" ${stopped ? "readonly" : ""}>${escape(proposed.body)}</textarea>
      ${proposed.source_ids.length ? `<div class="source-links">${proposed.source_ids.map((id) => (caseData.evidence.some((e) => e.id === id) ? `<button type="button" class="text-button" data-evidence="${id}">Source ${escape(id.slice(-5))}</button>` : `<button type="button" class="text-button" data-document="${id}">Document ${escape(id.slice(-5))}</button>`)).join(" ")}</div>` : ""}
      ${stale ? '<p class="inline-error">Case inputs or accepted wording changed. Save your edit, then regenerate before applying.</p>' : ""}
      <p class="generation-error inline-error" role="alert" hidden></p><div class="action-row"><button class="button button-primary" type="button" data-action="apply-draft" ${stale || stopped ? "disabled" : ""}>Apply wording</button><button type="button" class="button button-secondary" data-action="save-draft" ${stopped ? "disabled" : ""}>Save draft</button><button type="button" class="text-button" data-action="discard-draft" ${stopped ? "disabled" : ""}>Discard</button></div></div>`
        : ""
    }
    <p class="generation-error inline-error" role="alert" hidden></p>
    ${latest?.model?.model_id ? `<section data-record-section class="history"><h3 class="record-section-heading">Generation details</h3><p>Provider: ${escape(latest.model.provider)} · Model: ${escape(latest.model.model_id)} · Reported version: ${escape(latest.model.model_version || "Not supplied")} · ${escape(latest.model.latency_ms)} ms</p></section>` : ""}
    ${records.length ? `<section data-record-section class="history"><h3 class="record-section-heading">Wording history · ${records.length}</h3>${records.map((draft) => `<article><strong>${escape(draft.status)} · v${draft.requirement_version}</strong><small>${escape(draft.model?.label || draft.error || "Request recorded")}</small><p>${escape(draft.body || "No output was applied.")}</p></article>`).join("")}</section>` : ""}
  </section>`;
}

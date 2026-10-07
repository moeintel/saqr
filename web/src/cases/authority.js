import { escapeHtml as e } from "../comparisons/table.js";

export const AUTHORITY_ACTIONS = [
  ["draft_rfq", "Draft quotation requests"],
  ["sandbox_send", "Send quotation requests to the sandbox"],
  ["clarify_terms", "Clarify supplier terms"],
  ["follow_up", "Follow up with suppliers"],
  ["request_revision", "Ask for a revised offer"],
  ["compare_offers", "Compare current offers"],
];

export function authorityPayload(form, caseData) {
  const data = new FormData(form);
  const named = data.get("recipient_mode") === "named";
  const recipients = named
    ? [...new Set(String(data.get("allowed_recipients") || "").split("\n").map((value) => value.trim()).filter(Boolean))]
    : [];
  if (named && recipients.length === 0) throw new Error("Enter at least one exact supplier name for the restricted recipient rule.");
  return {
    mandate: {
      allowed_actions: data.getAll("allowed_action"),
      allowed_recipients: recipients,
      max_follow_ups: Number(data.get("max_follow_ups")),
      max_negotiation_rounds: Number(data.get("max_negotiation_rounds")),
      operating_budget: caseData.mandate.operating_budget || "0",
      purchase_authority: false,
    },
    completion: {
      minimum_qualified_suppliers: Number(data.get("minimum_qualified_suppliers")),
      minimum_comparable_quotes: Number(data.get("minimum_comparable_quotes")),
      require_all_mandatory_supported: true,
    },
    reason: String(data.get("reason") || "").trim(),
    expected_version: caseData.active_authority_version,
  };
}

export function renderAuthority(caseData) {
  const mandate = caseData.mandate || {};
  const completion = caseData.completion || {};
  const named = (mandate.allowed_recipients || []).length > 0;
  const current = (caseData.authority_versions || []).at(-1);
  const pending = (caseData.messages || []).filter((item) => item.direction === "outbound" && item.status === "pending").length;
  const decisions = !caseData.latest_decision_package
    ? "No comparison is recorded yet."
    : caseData.latest_decision_package.is_stale
      ? "The prior comparison needs a current-state refresh."
      : "The recorded comparison reflects the current case inputs.";
  return `<section id="case-authority" class="case-authority" aria-labelledby="authority-heading">
    <div class="section-heading"><div><span class="eyebrow">BUYER CONTROL · VERSION ${e(caseData.active_authority_version || 1)}</span><h2 id="authority-heading">Case Authority</h2><p>Routine work can continue inside this saved mandate. Commercial commitments remain yours.</p></div><div><button class="text-button" type="button" data-action="open-activity">Inspect authority record →</button><button class="text-button" type="button" data-action="open-system-record">Open System Record →</button></div></div>
    <div class="authority-summary"><div><span>Recipient boundary</span><strong>${named ? `${mandate.allowed_recipients.length} exact supplier ${mandate.allowed_recipients.length === 1 ? "name" : "names"}` : "Any supplier added to this case"}</strong><small>Local sandbox only · no external send</small></div><div><span>Follow-ups / revised offers</span><strong>${e(mandate.max_follow_ups ?? 0)} / ${e(mandate.max_negotiation_rounds ?? 0)} per supplier</strong><small>Current limits</small></div><div><span>Completion</span><strong>${e(completion.minimum_qualified_suppliers ?? "?")} qualified · ${e(completion.minimum_comparable_quotes ?? "?")} comparable</strong><small>All mandatory conditions need support</small></div></div>
    <p class="authority-note">${e(decisions)} ${pending ? `${pending} outbound message ${pending === 1 ? "is" : "are"} pending and will be rechecked before dispatch.` : "No outbound message is pending."} No purchase, award, payment or signature authority is delegated.</p>
    <details class="authority-editor"><summary>Amend authority for future work</summary>
      <form id="authority-form">
        <fieldset class="authority-actions"><legend>Routine actions Saqr may take</legend>${AUTHORITY_ACTIONS.map(([name, label]) => `<label class="checkbox-label"><input type="checkbox" name="allowed_action" value="${name}" ${(mandate.allowed_actions || []).includes(name) ? "checked" : ""}> ${e(label)}</label>`).join("")}</fieldset>
        <div class="authority-grid"><label>Supplier recipient rule<select name="recipient_mode"><option value="case" ${named ? "" : "selected"}>Any supplier added to this case · sandbox only</option><option value="named" ${named ? "selected" : ""}>Only the exact supplier names below</option></select></label><label>Exact supplier names · one per line<textarea name="allowed_recipients" rows="2" ${named ? "" : "disabled"}>${e((mandate.allowed_recipients || []).join("\n"))}</textarea></label><label>Follow-ups per supplier<input name="max_follow_ups" type="number" min="0" max="5" required value="${e(mandate.max_follow_ups ?? 0)}"></label><label>Revised-offer rounds per supplier<input name="max_negotiation_rounds" type="number" min="0" max="5" required value="${e(mandate.max_negotiation_rounds ?? 0)}"></label><label>Minimum qualified suppliers<input name="minimum_qualified_suppliers" type="number" min="1" max="20" required value="${e(completion.minimum_qualified_suppliers ?? 2)}"></label><label>Minimum comparable quotations<input name="minimum_comparable_quotes" type="number" min="1" max="20" required value="${e(completion.minimum_comparable_quotes ?? 2)}"></label></div>
        <label>Reason for amendment<input name="reason" required minlength="3" maxlength="500" placeholder="Explain what changed for this case"></label>
        <p class="small-note">The change is versioned. Older drafts and comparisons become stale; pending sends are rechecked and cancelled if their recorded context no longer matches. Operating spend control is not active in this local build.</p>
        <button class="button button-primary" type="submit" ${caseData.status === "stopped" ? "disabled" : ""}>Save authority version ${e((caseData.active_authority_version || 1) + 1)}</button><p class="form-error" role="alert" hidden></p>
      </form>
    </details>
    <details class="authority-history"><summary>Authority history · ${(caseData.authority_versions || []).length} ${current ? `· Latest: ${e(current.reason)}` : ""}</summary><ol>${(caseData.authority_versions || []).map((item) => `<li><strong>v${e(item.version)}</strong> · ${e(item.reason)} · ${e(item.created_at)}</li>`).join("")}</ol></details>
  </section>`;
}

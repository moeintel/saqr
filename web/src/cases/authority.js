import { escapeHtml as e } from "../comparisons/table.js";

export const AUTHORITY_ACTIONS = [
  ["draft_rfq", "Draft quotation requests"],
  ["sandbox_send", "Send quotation requests to the sandbox"],
  ["clarify_terms", "Clarify supplier terms"],
  ["follow_up", "Follow up with suppliers"],
  ["request_revision", "Ask for a revised offer"],
  ["compare_offers", "Compare current offers"],
];

export function publicResearchFields(mandate, {compact = false} = {}) {
  const limits = mandate.public_research;
  return `<fieldset class="authority-actions">
    <legend${compact ? ' class="sr-only"' : ''}>Supplier Research</legend><input type="hidden" name="public_research_present" value="1">
    <label class="checkbox-label"><input name="public_research_enabled" type="checkbox" ${limits?'checked':''}>${compact ? 'Check reviewed public sources after saved records' : 'Search reviewed public sources automatically after saved knowledge'}</label>
    <label class="checkbox-label"><input name="public_research_discover_web" type="checkbox" title="Sends public search terms, the delivery area and up to 12 known public supplier domains to Tavily. Known domains are excluded to find new suppliers." ${limits?.discover_web?'checked':''}>${compact ? 'Use Tavily if more sources are needed' : 'Use Tavily to find public supplier pages when saved and reviewed sources leave a gap'}</label>
    ${compact ? '' : '<p class="small-note">Tavily receives a short product or service search and the delivery area. Use a public product name in your first message.</p>'}
    <div class="authority-grid">
      <label>${compact ? 'Requests' : 'HTTP requests · max'}<input name="public_research_requests" type="number" min="1" max="200" value="${e(limits?.max_requests??20)}"></label>
      <label>${compact ? 'Minutes' : 'Approval window · minutes'}<input name="public_research_minutes" type="number" min="1" max="60" value="${e(limits?.minutes??30)}"></label>
      <label>${compact ? 'Spend (AED)' : 'Public search spend · AED max'}<input name="public_research_cost" type="text" inputmode="decimal" value="${e(limits?.max_cost_aed==null?'0':typeof limits.max_cost_aed==='string'?limits.max_cost_aed:'')}"></label>
    </div>
    <p class="small-note">${compact
      ? 'Tavily receives the search terms and delivery area. The timer starts when these search limits change.'
      : 'The case allowance starts when you enable or change these limits. Eligible public checks use this case’s request and spend caps. Supplier sends still need approval.'}</p>
  </fieldset>`;
}

export function renderWorkingLimitsForm(data) {
  const {mandate, completion} = data;
  const actions = mandate.allowed_actions || [];
  return `<form id="goal-limits-form" aria-labelledby="working-limits-heading">
    <header class="working-limits-heading">
      <div><h2 id="working-limits-heading" tabindex="-1">Working limits</h2>
        <p>Applies to this case · v${e(data.active_authority_version || 1)}</p></div>
      <button type="button" class="icon-button" data-goal-editor-close aria-label="Close working limits">×</button>
    </header>
    <fieldset class="working-limits-switch">
      <legend class="sr-only">Limits to review</legend>
      <label><input class="sr-only" type="radio" name="limits_section" value="research" checked><span>Research</span></label>
      <label><input class="sr-only" type="radio" name="limits_section" value="case"><span>Case work</span></label>
    </fieldset>
    <div class="working-limits-body">
      <div data-limits-section="research">${publicResearchFields(mandate, {compact:true})}</div>
      <fieldset data-limits-section="case">
        <legend class="sr-only">Case work</legend>
        <input type="hidden" name="limited_actions" value="1">
        <label class="checkbox-label"><input name="allowed_action" type="checkbox" value="draft_rfq" ${actions.includes('draft_rfq')?'checked':''}>Prepare quotation drafts</label>
        <label class="checkbox-label"><input name="allowed_action" type="checkbox" value="compare_offers" ${actions.includes('compare_offers')?'checked':''}>Compare offers</label>
        <div class="working-limits-targets">
          <label>Operating allowance (AED)<input name="operating_budget" type="text" inputmode="decimal" required value="${e(typeof mandate.operating_budget==='string'?mandate.operating_budget:'')}"></label>
          <label>Qualified suppliers<input name="minimum_qualified_suppliers" type="number" min="1" max="20" required value="${e(completion.minimum_qualified_suppliers ?? 2)}"></label>
          <label>Comparable offers<input name="minimum_comparable_quotes" type="number" min="1" max="20" required value="${e(completion.minimum_comparable_quotes ?? 2)}"></label>
        </div>
        <p class="small-note">Supplier messages require separate approval.</p>
      </fieldset>
    </div>
    <footer>
      <label>Reason for the change<input name="reason" required minlength="3" maxlength="500"></label>
      <p class="form-error" role="alert" hidden></p>
      <button class="button button-primary" type="submit">Save reviewed limits</button>
    </footer>
  </form>`;
}

export function authorityPayload(form, caseData) {
  const data = form instanceof FormData ? form : new FormData(form);
  const named = data.get("recipient_mode") === "named";
  const recipients = !data.has("recipient_mode") ? (caseData.mandate.allowed_recipients || []) : named
    ? [...new Set(String(data.get("allowed_recipients") || "").split("\n").map((value) => value.trim()).filter(Boolean))]
    : [];
  if (named && recipients.length === 0) throw new Error("Enter at least one exact supplier name for the restricted recipient rule.");
  const componentText = String(data.get('tco_components') || '').trim();
  const tco = data.has('tco_components') ? (componentText ? {
    years: Number(data.get('tco_years')),
    components: componentText.split('\n').map(line => {
      const parts = line.split('|').map(value => value.trim());
      if (parts.length !== 3 || !parts[0] || !parts[1] || !['annual','one_time'].includes(parts[2])) throw new Error('Each lifecycle component needs: key | label | annual or one_time.');
      return {key:parts[0],label:parts[1],period:parts[2]};
    }),
  } : null) : caseData.completion?.tco || null;
  return {
    mandate: {
      allowed_actions: data.has('limited_actions') ? [...new Set([
        ...(caseData.mandate.allowed_actions || []).filter(action => !['draft_rfq', 'compare_offers'].includes(action)),
        ...data.getAll("allowed_action"),
      ])] : data.getAll("allowed_action"),
      allowed_recipients: recipients,
      max_follow_ups: data.has("max_follow_ups") ? Number(data.get("max_follow_ups")) : caseData.mandate.max_follow_ups ?? 0,
      max_negotiation_rounds: data.has("max_negotiation_rounds") ? Number(data.get("max_negotiation_rounds")) : caseData.mandate.max_negotiation_rounds ?? 0,
      operating_budget: data.has("operating_budget") ? String(data.get("operating_budget")) : caseData.mandate.operating_budget || "0",
      public_research: !data.has("public_research_present") ? caseData.mandate.public_research ?? null :
        !data.has("public_research_enabled") ? null : {
          ...(data.has("public_research_discover_web") ? {discover_web:true} : {}),
          max_requests: Number(data.get("public_research_requests")),
          minutes: Number(data.get("public_research_minutes")),
          max_cost_aed: String(data.get("public_research_cost")),
        },
      purchase_authority: false,
    },
    completion: {
      ...caseData.completion,
      price_weight: data.has("price_weight") ? Number(data.get("price_weight")) : caseData.completion?.price_weight || 1,
      tco,
      minimum_qualified_suppliers: Number(data.get("minimum_qualified_suppliers")),
      minimum_comparable_quotes: Number(data.get("minimum_comparable_quotes")),
      require_all_mandatory_supported: true,
    },
    reason: String(data.get("reason") || "").trim(),
    expected_version: caseData.active_authority_version,
  };
}

function compactAuthorityForm(caseData,id,section) {
  const m=caseData.mandate||{},c=caseData.completion||{},named=(m.allowed_recipients||[]).length>0;
  const tabs=[['actions','Actions'],['recipients','Recipients'],['limits','Limits'],['comparison','Compare']];
  const number=(name,label,value,min,max)=>`<label>${label}<input name="${name}" type="number" min="${min}" ${max?`max="${max}"`:''} required value="${e(value)}"></label>`;
  const panel=(key,content)=>`<div id="badge-limits-${key}" class="authority-limit-panel" data-badge-limit-section="${key}" ${section===key?'':'hidden'}>${content}</div>`;
  const captions={draft_rfq:'Draft requests',sandbox_send:'Sandbox send',clarify_terms:'Clarify terms',follow_up:'Follow up',request_revision:'Revised offers',compare_offers:'Compare offers'};
  return `<form id="${e(id)}" novalidate><div class="badge-limit-tabs" role="group" aria-label="Working-limit sections">${tabs.map(([key,label])=>`<button type="button" data-badge-limit-tab="${key}" aria-controls="badge-limits-${key}" aria-pressed="${section===key}">${label}</button>`).join('')}</div>
    ${panel('actions',`<fieldset class="authority-actions"><legend class="sr-only">Allowed case actions</legend>${AUTHORITY_ACTIONS.map(([key,label])=>`<label class="checkbox-label" title="${e(label)}"><input type="checkbox" name="allowed_action" value="${key}" ${(m.allowed_actions||[]).includes(key)?'checked':''}>${captions[key]}</label>`).join('')}</fieldset><div class="authority-grid">${number('max_follow_ups','Follow-ups / supplier',m.max_follow_ups??0,0,5)}${number('max_negotiation_rounds','Offer rounds / supplier',m.max_negotiation_rounds??0,0,5)}</div>`)}
    ${panel('recipients',`<label>Supplier recipients · sandbox only<select name="recipient_mode"><option value="case" ${named?'':'selected'}>Any supplier in this case</option><option value="named" ${named?'selected':''}>Exact names listed below</option></select></label><label data-recipient-names ${named?'':'hidden'}>One exact supplier name per line<textarea name="allowed_recipients" rows="2" ${named?'':'disabled'}>${e((m.allowed_recipients||[]).join('\n'))}</textarea></label>`)}
    ${panel('limits',`<div class="authority-grid">${number('minimum_qualified_suppliers','Qualified suppliers · minimum',c.minimum_qualified_suppliers??2,1,20)}${number('minimum_comparable_quotes','Comparable offers · minimum',c.minimum_comparable_quotes??2,1,20)}<label>Operating budget · AED<input name="operating_budget" type="text" inputmode="decimal" required value="${e(typeof m.operating_budget==='string'?m.operating_budget:'')}"></label></div>${publicResearchFields(m)}`)}
    ${panel('comparison',`<div class="authority-grid">${costControl(c)}<label>Lifecycle years<input name="tco_years" type="number" min="0.001" max="100" step="any" value="${e(c.tco?.years||'')}"></label></div><label title="One component per line: key | label | annual or one_time. Each amount and currency need current supplier evidence.">Lifecycle components · optional<textarea name="tco_components" rows="2" placeholder="maintenance | Maintenance | annual">${e((c.tco?.components||[]).map(x=>`${x.key} | ${x.label} | ${x.period}`).join('\n'))}</textarea></label>`)}
    <label>Reason for change<input name="reason" required minlength="3" maxlength="500" placeholder="What changed?"></label><div class="badge-control-save"><button class="button button-primary" type="submit" ${caseData.status==='stopped'?'disabled':''}>Save v${e((caseData.active_authority_version||1)+1)}</button><span class="badge-info" tabindex="0" aria-label="About saving limits" title="Changes are versioned across this case. Older drafts and comparisons become stale; pending sends are rechecked. Buying, paying and signing remain yours.">i</span></div><p class="form-error" role="alert" hidden></p></form>`;
}

function costControl(completion) {
  const policy=completion.tender_scoring;
  return policy?`<p>Active tender matrix: <strong>${e(policy.technical_weight)}% technical / ${e(policy.commercial_weight)}% commercial</strong> · technical pass ${e(policy.minimum_technical_score)}/100. Review criterion scores in Decision.</p>`:`<label>Commercial cost weight<input name="price_weight" type="number" min="0.001" max="1000" step="any" required value="${e(completion.price_weight||1)}"></label>`;
}

export function renderAuthorityForm(caseData,{id='authority-form',compact=false,section='limits'}={}) {
  if(compact)return compactAuthorityForm(caseData,id,section);
  const mandate=caseData.mandate||{},completion=caseData.completion||{};
  const named=(mandate.allowed_recipients||[]).length>0;
  const advanced=`        ${publicResearchFields(mandate)}<div class="authority-grid"><label>Operating budget · AED<input name="operating_budget" type="text" inputmode="decimal" required value="${e(typeof mandate.operating_budget==='string'?mandate.operating_budget:'')}"></label>${costControl(completion)}<label>Lifecycle horizon · years<input name="tco_years" type="number" min="0.001" max="100" step="any" value="${e(completion.tco?.years || '')}"></label></div>
        <label>Lifecycle cost components · optional<textarea name="tco_components" rows="3" placeholder="maintenance | Maintenance | annual">${e((completion.tco?.components || []).map(c => `${c.key} | ${c.label} | ${c.period}`).join('\n'))}</textarea></label><p class="small-note">One component per line: key | label | annual or one_time. Every supplier needs current evidence of its amount, currency and whether it is included in the offer. Blank keeps comparison on offer totals. Lifecycle costs are undiscounted; no inflation is assumed. Preferences use the weights in Review requirements.</p>
`;
  const savingNote=`<p class="small-note">The change is versioned. Older drafts and comparisons become stale; pending sends are rechecked and cancelled if their recorded context no longer matches. Paid work reserves the shared AED budget before execution. Missing prices or uncertain charges can block further paid work; no live provider is enabled by saving these limits.</p>`;
  return `<form id="${e(id)}">
        <fieldset class="authority-actions"><legend>Routine actions Saqr may take</legend>${AUTHORITY_ACTIONS.map(([name, label]) => `<label class="checkbox-label"><input type="checkbox" name="allowed_action" value="${name}" ${(mandate.allowed_actions || []).includes(name) ? "checked" : ""}> ${e(label)}</label>`).join("")}</fieldset>
        <div class="authority-grid"><label>Supplier recipient rule<select name="recipient_mode"><option value="case" ${named ? "" : "selected"}>Any supplier added to this case · sandbox only</option><option value="named" ${named ? "selected" : ""}>Only the exact supplier names below</option></select></label><label>Exact supplier names · one per line<textarea name="allowed_recipients" rows="2" ${named ? "" : "disabled"}>${e((mandate.allowed_recipients || []).join("\n"))}</textarea></label><label>Follow-ups per supplier<input name="max_follow_ups" type="number" min="0" max="5" required value="${e(mandate.max_follow_ups ?? 0)}"></label><label>Revised-offer rounds per supplier<input name="max_negotiation_rounds" type="number" min="0" max="5" required value="${e(mandate.max_negotiation_rounds ?? 0)}"></label><label>Minimum qualified suppliers<input name="minimum_qualified_suppliers" type="number" min="1" max="20" required value="${e(completion.minimum_qualified_suppliers ?? 2)}"></label><label>Minimum comparable quotations<input name="minimum_comparable_quotes" type="number" min="1" max="20" required value="${e(completion.minimum_comparable_quotes ?? 2)}"></label></div>
        ${advanced}
        <label>Reason for amendment<input name="reason" required minlength="3" maxlength="500" placeholder="Explain what changed for this case"></label>
        ${savingNote}
        <button class="button button-primary" type="submit" ${caseData.status === "stopped" ? "disabled" : ""}>Save authority version ${e((caseData.active_authority_version || 1) + 1)}</button><p class="form-error" role="alert" hidden></p>
      </form>`;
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
    <div class="section-heading"><div><span class="eyebrow">BUYER CONTROL · VERSION ${e(caseData.active_authority_version || 1)}</span><h2 id="authority-heading">Working limits</h2><p>These saved limits define permitted work. Buying, awarding, paying and signing remain yours.</p></div><div><button class="text-button" type="button" data-action="open-activity">View limit history →</button><button class="text-button" type="button" data-action="open-system-record">Technical record →</button></div></div>
    <div class="authority-summary"><div><span>Supplier recipients</span><strong>${named ? `${mandate.allowed_recipients.length} exact supplier ${mandate.allowed_recipients.length === 1 ? "name" : "names"}` : "Any supplier added to this case"}</strong><small>Local sandbox only · no external send</small></div><div><span>Follow-ups / revised offers</span><strong>${e(mandate.max_follow_ups ?? 0)} / ${e(mandate.max_negotiation_rounds ?? 0)} per supplier</strong><small>Current limits</small></div><div><span>Completion</span><strong>${e(completion.minimum_qualified_suppliers ?? "?")} qualified · ${e(completion.minimum_comparable_quotes ?? "?")} comparable</strong><small>All mandatory conditions need support</small></div></div>
    <p class="authority-note">Operating budget: ${caseData.operating_budget?.accounting_status==='unsupported'?'Accounting unavailable — review required':`AED ${e(typeof mandate.operating_budget==='string'?mandate.operating_budget:'Unknown')}`} · ${caseData.operating_budget ? (caseData.operating_budget.committed_aed==null||caseData.operating_budget.remaining_aed==null?'Available balance unknown; review original charges and receipts.':`committed AED ${e(caseData.operating_budget.committed_aed)}; available AED ${e(caseData.operating_budget.remaining_aed)}${caseData.operating_budget.needs_reconciliation ? "; includes held or unresolved usage" : ""}.`) : "Usage not loaded."}</p>
    <p class="authority-note">${e(decisions)} ${pending ? `${pending} outbound message ${pending === 1 ? "is" : "are"} pending and will be rechecked before dispatch.` : "No outbound message is pending."} No purchase, award, payment or signature authority is delegated.</p>
    <section data-record-section class="authority-editor"><h3 class="record-section-heading">Edit limits for future work</h3>
      ${renderAuthorityForm(caseData)}
    </section>
    ${[...(caseData.operating_budget?.legacy_usage_unknown ? [{id:'legacy',kind:'all historical usage',status:'uncertain',charged_aed:'unknown'}] : []), ...(caseData.operating_budget?.reservations || [])].filter(r=>['uncertain','overrun'].includes(r.status)).map(r=>`<section data-record-section class="authority-editor"><h3 class="record-section-heading">Reconcile ${e(r.kind)} · held ${caseData.operating_budget?.accounting_status==='unsupported'||r.charged_aed==null||r.charged_aed==='unknown'?'amount unknown':`AED ${e(r.charged_aed)}`}</h3><form data-budget-reservation="${e(r.id)}"><p>Confirm the final billed amount from reviewed evidence. For historical usage, review all earlier case model and research charges and enter their aggregate AED total. This records a buyer reconciliation; it does not retry the provider request.</p><label>Actual final charge · AED<input name="actual_aed" type="text" inputmode="decimal" required></label><label>Reviewed billing evidence<select name="billing_evidence_id" required><option value="">Choose reviewed billing evidence</option>${(caseData.evidence||[]).filter(evidence=>evidence.evidence_status==='supported'&&evidence.claim_type==='billing').map(evidence=>`<option value="${e(evidence.id)}">${e(evidence.source_label)}</option>`).join('')}</select></label><label>Review note<input name="note" required minlength="3" maxlength="500"></label><button type="submit" class="button button-primary">Record reconciled charge</button><p class="form-error" role="alert" hidden></p></form></section>`).join('')}
    <section data-record-section class="authority-history"><h3 class="record-section-heading">Limit history · ${(caseData.authority_versions || []).length} ${current ? `· Latest: ${e(current.reason)}` : ""}</h3><ol>${(caseData.authority_versions || []).map((item) => `<li><strong>v${e(item.version)}</strong> · ${e(item.reason)} · ${e(item.created_at)}</li>`).join("")}</ol></section>
  </section>`;
}

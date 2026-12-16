import { escapeHtml as e, gateSources } from "../comparisons/table.js?v=20261009-integration-repairs";

const titles = {qualified:"Pass", failed:"Fail", unknown:"Unknown"};
const gateTitles = {pass:"Meets requirement", fail:"Doesn’t meet", unknown:"Unknown"};
const rulesFor = data => data.requirements?.requirements || [];
const optionsFor = (rows, label) => rows.map(x=>`<option value="${e(x.key)}">${e(label(x))}</option>`).join("");

export function shortlistStatus(row) {
  if (!row) return "Not checked";
  if (row.is_stale) return "Needs recheck";
  return titles[row.qualification_status] || "Unknown";
}

function gateText(gate, rules) {
  const rule = rules.find(r=>r.key===gate.key);
  const units = [rule?.currency, rule?.unit].filter(Boolean).join(" / ");
  const display = value => typeof value==="boolean" ? value ? "yes" : "no" : [value,units].filter(x=>x!=="" && x!=null).join(" ");
  const comparator = {lte:"at most ",gte:"at least ",contains:"includes "}[rule?.operator] || "";
  const required = gate.expected==null ? "" : "Required " + comparator + display(gate.expected);
  const tolerance = rule?.tolerance!=null ? " ± " + display(rule.tolerance) : "";
  const reason = gate.status==="unknown" || gate.actual==null ? gate.resolution_reason || gate.explanation :
    "Confirmed " + display(gate.actual);
  return `<li><strong>${e(gate.label || gate.key)}</strong> · ${gateTitles[gate.status] || "Unknown"} ${gateSources(gate)}
    ${required?`<div>${e(required + tolerance)}</div>`:""}<div>${e(reason || (gate.status==="unknown" ? "Check the original source for this condition." : ""))}</div></li>`;
}

function reviewForm(data, supplier, source, facts) {
  const rules = rulesFor(data).filter(r=>r.value_type!=="money");
  if (!rules.length || !source.passage || !source.observed_at || !source.version || source.review_resolved ||
      source.review_origin?.blocked || source.review_source_ids || !data.context_fingerprint || data.status==="stopped" ||
      !["supported","supplier_stated"].includes(source.evidence_status) &&
        !(source.scope==="candidate_only" && source.review_origin && source.evidence_status==="unresolved")) return "";
  const available = facts.filter(x=>x.id!==source.id && ["supported","supplier_stated"].includes(x.evidence_status)
    && x.passage===source.passage && x.source_uri===source.source_uri && x.document_id===source.document_id
    && (source.source_uri || source.document_id) && x.page===source.page && x.observed_at===source.observed_at
    && x.valid_until===source.valid_until && x.value?.subject_kind && !x.review_origin && rules.some(r=>r.key===x.claim_key));
  const quote = supplier.latest_quotation || data.quotations?.find(q=>q.supplier_id===supplier.id && !q.is_superseded);
  const base = `data-review-source="${e(source.id)}" data-review-version="${e(String(source.version))}" data-supplier="${e(supplier.id)}"
      data-context="${e(data.context_fingerprint)}" data-requirements="${data.active_requirement_version}"`;
  const confirm = `<label class="si-affirm"><input type="checkbox" name="confirmed" required> I checked the original, the supplier and all conditions.</label>
    <p class="form-error" role="alert" hidden></p>`;
  return `<section class="si-review"><button type="button" class="text-button" data-si-expand aria-expanded="false" aria-controls="si-source-${e(source.id)}">Use this passage</button><div id="si-source-${e(source.id)}" hidden>
    ${available.map(x=>`<form ${base}><input type="hidden" name="existing" value="${e(x.id)}">
      <p>${e(rules.find(r=>r.key===x.claim_key).label)} · ${e(String(x.value.value))} ${e(x.value.unit || "")} · ${e(x.value.subject_kind)}</p>
      ${confirm}<button type="submit" class="button button-secondary">Link existing fact</button></form>`).join("")}
    <form ${base}><label>Condition<select required name="key"><option value="">Choose a confirmed requirement</option>
    ${optionsFor(rules,r=>r.label+(r.unit?" · "+r.unit:""))}</select></label>
    <div class="si-fields"><label>Exact value<input name="value" required placeholder="Text, number or yes / no"></label>
    <label>Unit, if stated<input name="unit" maxlength="64"></label></div>
    <label>Applies to<select name="subject" required><option value="">Select the scope</option>
      <option value="case">This request</option><option value="company">Company as a whole</option>
      ${quote?.quantity?`<option value="offer">Current offer · ${e(String(quote.quantity))} units</option>`:""}</select></label>
    ${quote?.quantity?`<input type="hidden" name="offer" value="${e(quote.id)}"><input type="hidden" name="quantity" value="${e(String(quote.quantity))}">`:""}
    <p>Leave it open if the source is unclear. Check costs in the quotation.</p>
    ${confirm}<button type="submit" class="button button-secondary">Save fact and source</button></form></div></section>`;
}

export function sourceReviewBody(data, form, values) {
  const {reviewSource, reviewVersion, supplier, context, requirements} = form.dataset;
  const source = data.evidence.find(r=>r.id===reviewSource && r.supplier_id===supplier);
  const existing = values.get("existing");
  const key = existing ? data.evidence.find(x=>x.id===existing)?.claim_key : values.get("key");
  const rule = rulesFor(data).find(r=>r.key===key);
  if (!source || !rule || rule.value_type==="money" || !values.get("confirmed") || data.status==="stopped" ||
      source.review_origin?.blocked || !source.observed_at || !source.passage || !context || context!==data.context_fingerprint ||
      (existing && !data.evidence.some(x=>x.id===existing && x.supplier_id===supplier)) ||
      Number(reviewVersion)!==source.version || Number(requirements)!==data.active_requirement_version)
    throw Error("Review the current passage and condition before saving.");
  const result = {operation:"review_source", supplier_id:supplier, claim_key:key, requirement_version:Number(requirements),
    expected_context:context, source_evidence_id:reviewSource, expected_source_version:Number(reviewVersion)};
  if (source.scope==="candidate_only" && source.claim_key===key) result.lead_evidence_id=source.id;
  if (existing) return {...result,existing_fact_id:existing};
  const kind = values.get("subject");
  let value = values.get("value").trim();
  if (rule.value_type==="boolean" || rule.operator==="true") {
    if (!/^(yes|no|true|false)$/i.test(value)) throw Error("Confirm yes or no from the original wording.");
    value = /^(yes|true)$/i.test(value);
  }
  result.fact = {value, unit:values.get("unit").trim() || null, subject_kind:kind, subject_ref:supplier};
  if (kind==="offer") {
    result.fact.subject_ref=values.get("offer");
    result.fact.applies_to_quantity=Number(values.get("quantity"));
  }
  return result;
}

function supplierRow(data, supplier, row, selected) {
  const facts = (data.evidence || []).filter(x=>x.supplier_id===supplier.id && x.evidence_status!=="superseded");
  const status = shortlistStatus(row);
  const current = row && !row.is_stale;
  const gates = current ? row.gates || [] : [];
  const hint = !row ? "Check against the confirmed requirements." : row.is_stale ? "The evidence or request changed. Run the check again."
    : gates.find(g=>g.status==="fail")?.label || gates.find(g=>g.status==="unknown")?.label ||
      (status==="Pass" ? "Check offer terms and total cost separately." : "Review the required conditions and source coverage.");
  const origins = new Set(facts.flatMap(x=>x.review_source_ids || []));
  const passages = facts.filter(x=>!x.review_source_ids || !x.review_source_ids.every(id=>facts.some(f=>f.id===id)));
  return `<article class="si-company" data-shortlist-id="${e(supplier.id)}">
    <button type="button" class="si-heading" data-si-expand aria-expanded="${selected}" aria-controls="si-company-${e(supplier.id)}"><span>${e(supplier.name)}</span><strong data-check="${status}">${status}</strong><small>${e(hint)}</small></button>
    <div id="si-company-${e(supplier.id)}" ${selected?"":"hidden"}>
    ${gates.length?`<ul>${gates.map(g=>gateText(g,rulesFor(data))).join("")}</ul>`:""}
    ${passages.map(f=>`<section class="si-passage"><div>${e(f.source_label || "Saved source")} · ${e(f.observed_at?.slice(0,10) || "Observation date unknown")}</div>
        <small>${e(f.review_origin?.blocked || (origins.has(f.id)?"Reviewed fact linked":f.evidence_status==="unresolved"?"Lead only":"Saved statement"))}</small>
        ${f.passage?`<blockquote>${e(f.passage)}</blockquote><button type="button" class="text-button" data-evidence="${e(f.id)}">Inspect source</button>`:""}
        ${reviewForm(data,supplier,f,facts)}</section>`).join("") || "<p>No supporting evidence saved yet.</p>"}
    <button class="text-button" type="button" data-view="suppliers" data-supplier="${e(supplier.id)}">Review this supplier →</button>
    </div></article>`;
}

export function renderSupplierShortlist(data, selectedId) {
  const suppliers = data.suppliers || [];
  const rows = new Map((data.qualifications || []).map(row=>[row.supplier_id,row]));
  const previous = [...rows.values()].filter(r=>!r.is_stale && !suppliers.some(s=>s.id===r.supplier_id));
  const ready = rulesFor(data).some(r=>r.mandatory);
  return `<section class="si-list qualification-results" data-record-section id="supplier-shortlist">
    <h3 class="record-section-heading">Supplier shortlist · ${suppliers.length}</h3>
    <p>Check current suppliers against every must-have. Saving a lead keeps its sources. Only a separate check can establish a pass.</p>
    ${(data.qualifications || []).some(r=>r.is_stale)?"<p>Earlier checks remain in the saved case history.</p>":""}
    ${!ready?"<p>Confirm at least one mandatory condition before checking supplier fit.</p>":""}
    <button type="button" class="button button-primary" data-action="qualify" ${!ready||!suppliers.length||data.status==="stopped"?"disabled":""}>Check all ${suppliers.length} supplier${suppliers.length===1?"":"s"}</button>
    ${suppliers.map(s=>supplierRow(data,s,rows.get(s.id),s.id===selectedId)).join("")||"<p>No suppliers saved in this case yet.</p>"}
    ${previous.map(r=>`<section><h4>${e(r.supplier_name)}</h4><ul>${(r.gates||[]).map(g=>gateText(g,rulesFor(data))).join("")}</ul></section>`).join("")}
    <button class="text-button" type="button" data-view="evidence">Add or review supporting evidence →</button></section>`;
}

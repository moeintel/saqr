import {escapeHtml as e} from '../comparisons/table.js';

const TERMS = ['tax_basis', 'delivery', 'payment', 'scope', 'timing'];
const title = key => ({tax_basis:'Tax basis', delivery:'Delivery', payment:'Payment', scope:'Item / service scope', timing:'Delivery period / duration'}[key] || key);
const stageOptions = '<option value="">Choose the source stage</option>' + ['benchmark','quoted','negotiated','contracted','paid'].map(s=>`<option value="${s}">${s}</option>`).join('');
const error = '<p class="form-error" role="alert" hidden></p>';
const statusText = value => ({current_review:'Current source review',recheck_required:'Recheck required',exact_recorded_conditions:'Matching recorded conditions',no_eligible_history:'No eligible history',candidates:'Historical candidates',candidates_with_holds:'Candidates; some sources need review'}[value] || String(value || '').replaceAll('_',' '));
const facts = value => `<dl>${Object.entries(value).map(([key,v])=>`<dt>${e(title(key))}</dt><dd>${e(v ?? 'Unknown')}</dd>`).join('')}</dl>`;

export function keyValues(text) {
  const entries = String(text || '').split('\n').filter(line=>line.trim()).map(line=> {
    const split = line.indexOf('=');
    if (split < 1 || !line.slice(split+1).trim()) throw new Error('Use one distinct label=value per line.');
    return [line.slice(0,split).trim(), line.slice(split+1).trim()];
  });
  if (new Set(entries.map(([key])=>key)).size !== entries.length) throw new Error('Each specification or term needs a distinct label.');
  return Object.fromEntries(entries);
}

function productChoice(products) {
  return `<label>Product revision<select name="product" required><option value="">Choose an exact revision</option>${products.map(p=>`<option value="${e(p.id)}|${p.version}">${e(p.record.identity)} · ${e(p.record.name)} · v${p.version} · ${e(p.record.unit)}</option>`).join('')}</select></label>`;
}
function conditions(required=false) {
  return TERMS.map(key=>`<label>${title(key)}<input name="${key}" ${required?'required':''} title="Use the exact source wording. Leave unknown facts empty when recording history."></label>`).join('') + '<label>Other material terms<textarea name="other_terms" rows="2" placeholder="One label=value per line"></textarea></label>';
}
function review() {
  return `<label>Exact supporting excerpt<textarea name="excerpt" required rows="4" title="Include identity, specifications, source date, price expression, stage proof and every stated condition. Review all original pages above."></textarea></label><label>Review expires at (UTC)<input name="reviewed_until" type="datetime-local" required></label><label><input type="checkbox" name="complete_review" required> I reviewed every source page and the full terms; these fields accurately describe the documentary evidence.</label>`;
}

export function renderPricing(data) {
  const pricing = data.pricing;
  if (!pricing) return '<section class="editor-section" data-record-section><h3 class="record-section-heading">Products &amp; price history</h3><button type="button" class="button button-secondary" data-pricing-load>Open product catalogue and price history</button></section>';
  const products = pricing.catalogue.products;
  const owned = pricing.history.products.filter(p=>!p.superseded);
  const sources = (data.evidence || []).filter(r=>r.document_id && r.supplier_id && ['supported','supplier_stated'].includes(r.evidence_status));
  const observations = pricing.history.observations;
  return `<section class="editor-section" data-record-section aria-label="Products and price history">
    <h3 class="record-section-heading">Products &amp; price history</h3><p class="agent-notice">${e(pricing.history.notice)}</p>
    <form data-pricing-form="source"><label>Retained supplier-document evidence<select name="evidence_id" required><option value="">Choose a source</option>${sources.map(r=>`<option value="${e(r.id)}">${e(r.source_label)} · ${e(r.claim_key)}</option>`).join('')}</select></label><button type="submit" class="button button-secondary">Inspect the complete source</button>${error}</form>
    ${pricing.source ? `<section data-record-section><h4>Complete original source · ${e(pricing.source.evidence_id)}</h4><textarea readonly rows="12" aria-label="Complete retained source; inspect every page">${e(pricing.source.text)}</textarea><small>${pricing.source.pages.length} retained pages · native source verified</small></section>` : ''}
    <section data-record-section><h4>1. Record or revise a product, service or commodity</h4>
    <form data-pricing-form="product"><div class="form-grid"><label>Identity to revise<select name="revision"><option value="">Create a separate identity</option>${owned.map(p=>`<option value="${e(p.id)}|${p.version}">${e(p.record.identity)} · v${p.version}</option>`).join('')}</select></label>
    <label>Kind<select name="kind"><option value="product">Product</option><option value="service">Service</option><option value="commodity">Commodity</option></select></label>
    <label>Exact source identity<input name="identity" required title="An identity is immutable. Re-enter it when revising; use a separate identity for a different product."></label><label>Name<input name="name" required></label><label>Exact unit<input name="unit" required></label></div>
    <label>Specifications<textarea name="specifications" required rows="3" placeholder="One label=value per line"></textarea></label>${review()}<button type="submit" class="button button-primary" ${!pricing.source || !pricing.history.can_record?'disabled':''}>Save reviewed product revision</button>${error}</form></section>
    <section data-record-section><h4>2. Record a separate price-stage observation or correction</h4>
    <form data-pricing-form="price"><div class="form-grid">${productChoice(products)}<label>Supplier<select name="supplier_id" required>${data.suppliers.map(s=>`<option value="${e(s.id)}">${e(s.name)}</option>`).join('')}</select></label><label>Documentary stage<select name="stage" required title="Classify the supporting document. This never establishes that Saqr executed or independently verified a payment.">${stageOptions}</select></label>
    <label>Correct a previous observation<select name="replaces_id"><option value="">New separate observation</option>${observations.filter(r=>!r.superseded).map(r=>`<option value="${e(r.id)}">${e(r.stage)} · ${e(r.id)}</option>`).join('')}</select></label>
    <label>Date stated by source (unknown if empty)<input name="source_date" type="date"></label><label>Exact quantity<input name="quantity" inputmode="decimal"></label><label>Currency<input name="currency" pattern="[A-Z]{3}" maxlength="3"></label><label>Exact unit price<input name="unit_price" inputmode="decimal"></label>${conditions()}</div>
    <label>Complete price expression<textarea name="price_excerpt" rows="2" title="For a known price, quote one complete currency/price/unit expression, exactly as supported by the source."></textarea></label><label>Exact proof of the recorded stage<textarea name="stage_excerpt" rows="2" required></textarea></label>${review()}<button type="submit" class="button button-primary" ${!pricing.source || !products.length || !pricing.history.can_record?'disabled':''}>Save documentary observation</button>${error}</form></section>
    <section data-record-section><h4>3. Find history with matching recorded conditions</h4><form data-pricing-form="reuse"><div class="form-grid">${productChoice(products)}<label>Stage<select name="stage" required>${stageOptions}</select></label><label>Exact quantity<input name="quantity" required inputmode="decimal"></label><label>Currency<input name="currency" required pattern="[A-Z]{3}" maxlength="3"></label><label>Maximum source age (days)<input name="max_age_days" type="number" min="1" max="3650" required></label>${conditions(true)}</div><button type="submit" class="button button-primary" ${!products.length?'disabled':''}>Find permitted historical candidates</button>${error}</form>
    ${pricing.reuse ? `<p role="status">${pricing.reuse.returned} shown of ${pricing.reuse.eligible_matches} matches · ${e(statusText(pricing.reuse.status))}</p>${pricing.reuse.candidates.map(observation).join('')}` : ''}</section>
    <section data-record-section><h4>Saved history · ${owned.length} identities · ${observations.length} price observations</h4>
    ${pricing.history.products.map(p=>`<article><p><strong>${e(p.record.identity)} · ${e(p.record.name)} · v${p.version}</strong> · ${p.superseded?'historical revision':e(statusText(p.source_status))}<br>${e(p.record.unit)}<br><small>${e(p.id)} · ${e(p.reviewed_by)} · ${e(p.created_at)}</small></p>${facts(p.record.specifications)}</article>`).join('')}
    ${observations.map(observation).join('') || '<p>No recorded price observations.</p>'}</section></section>`;
}

function observation(row) {
  const p = row.record;
  return `<article class="editor-section"><strong>Buyer classified: ${e(row.stage)} · ${e(p.currency || 'Unknown currency')} ${e(p.unit_price ?? 'Unknown price')} / ${e(p.unit || 'Unknown unit')}</strong>
    <p>Source date: ${e(p.source_date || 'Unknown')} · Quantity: ${e(p.quantity ?? 'Unknown')} · ${row.superseded?'Superseded':e(statusText(row.source_status || row.match))}</p>
    <section data-record-section><h4>Provenance and recorded conditions</h4><p>Case ${e(row.case_id)} · supplier ${e(p.supplier_id)} · product ${e(p.product_id)} v${p.product_version}</p><p>Evidence ${e(p.source.evidence_id)} · reviewed by ${e(row.reviewed_by)} at ${e(row.created_at)}</p>${facts(p.terms)}<blockquote>${e(p.source.excerpt)}</blockquote></section></article>`;
}

export function pricingPayload(kind, data, pricing, requestKey) {
  const selected = String(data.get('product') || '').split('|');
  const product = pricing.catalogue.products.find(p=>p.id===selected[0] && p.version===Number(selected[1]));
  if (kind === 'source') return {evidence_id:data.get('evidence_id')};
  const extra = keyValues(data.get('other_terms'));
  if (Object.keys(extra).some(key=>TERMS.includes(key))) throw new Error('Use the named field for the five required terms.');
  const terms = {...Object.fromEntries(TERMS.map(key=>[key,data.get(key) || null])), ...extra};
  if (kind === 'reuse') {
    if (!product) throw new Error('Choose a currently permitted product revision.');
    return {product_id:product.id, product_version:product.version, unit:product.record.unit,
      stage:data.get('stage'), quantity:data.get('quantity'), currency:data.get('currency'),
      terms, max_age_days:Number(data.get('max_age_days')), limit:20};
  }
  if (!pricing.source || !data.get('complete_review')) throw new Error('Inspect the complete source and confirm its review before saving.');
  const source = {evidence_id:pricing.source.evidence_id, source_digest:pricing.source.source_digest,
    excerpt:data.get('excerpt'), reviewed_until:data.get('reviewed_until') + ':00+00:00', complete_source_reviewed:true};
  if (kind === 'product') {
    const revision = String(data.get('revision') || '').split('|');
    return {product_id:revision[0] || null, body:{request_key:requestKey, expected_version:Number(revision[1] || 0),
      kind:data.get('kind'), identity:data.get('identity'), name:data.get('name'), unit:data.get('unit'),
      specifications:keyValues(data.get('specifications')), source}};
  }
  if (!product) throw new Error('Choose a currently permitted product revision.');
  return {request_key:requestKey, product_id:product.id, product_version:product.version,
    supplier_id:data.get('supplier_id'), stage:data.get('stage'), replaces_id:data.get('replaces_id') || null,
    source_date:data.get('source_date') || null, quantity:data.get('quantity') || null,
    unit:product.record.unit, currency:data.get('currency') || null, unit_price:data.get('unit_price') || null,
    terms, stage_excerpt:data.get('stage_excerpt'), price_excerpt:data.get('price_excerpt') || null, source};
}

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

export async function feedReviewRequestKey(body) {
  const fields=Object.fromEntries(Object.keys(body).filter(key=>key!=='request_key').sort().map(key=>[key,body[key]]));
  const bytes=new TextEncoder().encode(JSON.stringify(fields));
  const digest=await crypto.subtle.digest('SHA-256',bytes);
  return 'feed-review-'+[...new Uint8Array(digest)].map(value=>value.toString(16).padStart(2,'0')).join('');
}

function productChoice(products) {
  return `<label>Product revision<select name="product" required><option value="">Choose an exact revision</option>${products.map(p=>`<option value="${e(p.id)}|${p.version}">${e(p.record.identity)} · ${e(p.record.name)} · v${p.version} · ${e(p.record.unit)}</option>`).join('')}</select></label>`;
}
function conditions(required=false, fixedExtra=false) {
  return TERMS.map(key=>`<label>${title(key)}<input name="${key}" ${required?'required':''} title="Use the exact source wording. Leave unknown facts empty when recording history."></label>`).join('') + `<label>Other material terms<textarea name="other_terms" rows="2" ${fixedExtra?'disabled':''} placeholder="${fixedExtra?'Captured feed conditions are included exactly from the source':'One label=value per line'}"></textarea></label>`;
}
const feedExtras = record => ({...(record.additional_terms === null?{additional_terms:null}:record.additional_terms || {}), ...(record.source_note == null?{}:{source_note:record.source_note})});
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
    ${renderFeeds(data, pricing)}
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
    <label>Date stated by source (unknown if empty)<input name="source_date" type="date"></label><label>Exact quantity<input name="quantity" inputmode="decimal"></label><label>Currency<input name="currency" pattern="[A-Z]{3}" maxlength="3"></label><label>Exact unit price<input name="unit_price" inputmode="decimal"></label>${conditions(false, Boolean(pricing.source?.market_feed))}</div>
    ${pricing.source?.market_feed?`<section><h5>Additional captured conditions · retained exactly</h5>${facts(feedExtras(pricing.source.market_feed.record))}</section>`:''}
    <label>Complete price expression<textarea name="price_excerpt" rows="2" title="For a known price, quote one complete currency/price/unit expression, exactly as supported by the source."></textarea></label><label>Exact proof of the recorded stage<textarea name="stage_excerpt" rows="2" required></textarea></label>${review()}<button type="submit" class="button button-primary" ${!pricing.source || !products.length || !pricing.history.can_record?'disabled':''}>Save documentary observation</button>${error}</form></section>
    <section data-record-section><h4>3. Find history with matching recorded conditions</h4><form data-pricing-form="reuse"><label>Use conditions from a saved observation<select name="terms_observation"><option value="">Manual comparison conditions</option>${observations.filter(r=>!r.superseded).map(r=>`<option value="${e(r.id)}">${e(r.stage)} · ${e(r.record.supplier_id)} · ${e(r.record.source_date || 'Unknown date')} · ${e(r.id)}</option>`).join('')}</select></label><input type="hidden" name="copied_terms_observation"><button type="button" class="button button-secondary" data-pricing-conditions>Apply selected conditions</button><p data-pricing-condition-source role="status"></p><div class="form-grid">${productChoice(products)}<label>Stage<select name="stage" required>${stageOptions}</select></label><label>Exact quantity<input name="quantity" required inputmode="decimal"></label><label>Currency<input name="currency" required pattern="[A-Z]{3}" maxlength="3"></label><label>Maximum source age (days)<input name="max_age_days" type="number" min="1" max="3650" required></label>${conditions(true)}</div><button type="submit" class="button button-primary" ${!products.length?'disabled':''}>Find permitted historical candidates</button><button type="submit" data-pricing-operation="analysis" class="button button-secondary" ${!products.length?'disabled':''} title="Inspect the complete permitted comparable series, keeping stages and supplier records separate.">Analyse comparable prices and trends</button>${error}</form>
    ${pricing.analysis ? renderAnalysis(pricing.analysis,data.suppliers) : ''}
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
  if (kind === 'feed-preview') return {index_document_id:data.get('index_document_id')};
  if (kind === 'feed-attach') {
    const feed = pricing.feed;
    if (!feed || !data.get('complete_feed_review')) throw new Error('Review the complete captured feed and selected record before retaining it.');
    if (!feed.records.some(item=>item.record.record_id===data.get('record_id'))) throw new Error('Choose an exact record from the inspected feed.');
    const until = String(data.get('reviewed_until') || '');
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(until)) throw new Error('Set an explicit UTC review expiry.');
    return {request_key:requestKey,index_document_id:feed.id,expected_content_hash:feed.content_hash,
      record_id:data.get('record_id'),supplier_id:data.get('supplier_id'),reviewed_until:until+':00+00:00',complete_source_reviewed:true};
  }
  if (kind === 'source') return {evidence_id:data.get('evidence_id')};
  let extra = keyValues(data.get('other_terms'));
  if (Object.keys(extra).some(key=>TERMS.includes(key))) throw new Error('Use the named field for the five required terms.');
  if (kind === 'price' && pricing.source?.market_feed) {
    if (Object.keys(extra).length) throw new Error('Retain captured feed conditions exactly; correct the source when its terms change.');
    extra = feedExtras(pricing.source.market_feed.record);
  }
  if (kind === 'reuse' || kind === 'analysis') {
    const selectedTerms = data.get('terms_observation') || '', copiedTerms = data.get('copied_terms_observation') || '';
    if (selectedTerms !== copiedTerms) throw new Error('Apply the selected recorded conditions or return to manual conditions.');
    if (copiedTerms) {
      const observation = pricing.history.observations.find(row=>row.id===copiedTerms && !row.superseded);
      if (!observation) throw new Error('The selected conditions are no longer in current saved history.');
      if (Object.keys(extra).length) throw new Error('Copied additional conditions remain exact; use manual conditions to enter a different comparison.');
      extra = Object.fromEntries(Object.entries(observation.record.terms).filter(([key])=>!TERMS.includes(key)));
    }
  }
  const terms = {...Object.fromEntries(TERMS.map(key=>[key,data.get(key) || null])), ...extra};
  if (kind === 'reuse' || kind === 'analysis') {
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

export function renderFeeds(data, pricing) {
  const feeds = pricing.feeds?.feeds || [], selected = pricing.feed;
  return `<section data-record-section><h4>External benchmark feeds · ${pricing.feeds?.error?'Inventory unavailable':`${feeds.length} current captured feeds`}</h4>
    ${pricing.feeds?.error?`<p class="form-error" role="alert">Feed inventory failed: ${e(pricing.feeds.error)}. No empty-source result is claimed.</p>`:''}
    <p>Collection runs separately under the reviewed source profile and a finite approved job. A feed record never qualifies a supplier or accepts an offer.</p>
    <form data-pricing-form="feed-preview"><label>Current permitted capture<select name="index_document_id" required><option value="">Choose a captured feed</option>${feeds.map(f=>`<option value="${e(f.id)}">${e(f.title)} · ${e(f.checked_at)} · ${e(f.record_count)} source records</option>`).join('')}</select></label>
      <button type="submit" class="button button-secondary" ${!feeds.length?'disabled':''}>Inspect complete captured feed</button>${error}</form>
    ${!feeds.length && !pricing.feeds?.error?'<p>No current captured feed is available in this case scope. An Operator must configure a permitted feed profile and complete its finite collection job in Settings → Workspace → Connected services → Supplier index.</p>':''}
    ${selected?`<section data-record-section><h4>Complete captured feed · ${e(selected.source_id)} v${selected.source_version}</h4>
      <p><a href="${e(selected.source_url)}" target="_blank" rel="noopener noreferrer">Publisher source</a> · checked ${e(selected.checked_at)} · inspection window ends ${e(selected.current_until)}</p>
      <textarea readonly rows="12" aria-label="Complete captured feed; inspect every record and its conditions">${e(selected.text)}</textarea>
      <p>${selected.records.length} complete source records · collection receipt ${e(selected.collection_receipt)}</p>
      <form data-pricing-form="feed-attach"><div class="form-grid"><label>Self-contained source record<select name="record_id" required><option value="">Choose the reviewed record</option>${selected.records.map(({record:r})=>`<option value="${e(r.record_id)}">${e(r.record_id)} · ${e(r.supplier_name)} · ${e(r.currency || 'Unknown currency')} ${e(r.unit_price ?? 'Unknown price')} / ${e(r.unit || 'Unknown unit')} · ${e(r.source_date || 'Unknown source date')}</option>`).join('')}</select></label>
        <label>Confirmed native supplier<select name="supplier_id" required>${data.suppliers.map(s=>`<option value="${e(s.id)}">${e(s.name)}</option>`).join('')}</select></label>
        <label>Complete-feed review valid until (UTC)<input name="reviewed_until" type="datetime-local" required></label></div>
        <label><input name="complete_feed_review" type="checkbox" required> I reviewed the complete capture and confirm the selected self-contained record and exact supplier identity.</label>
        <button type="submit" class="button button-primary" ${!pricing.history.can_record?'disabled':''}>Retain reviewed benchmark record</button>${error}</form></section>`:''}
    ${pricing.feedDraft?'<p role="status">The reviewed source record is retained. Product and price fields are proposals; review and save them separately below.</p>':''}</section>`;
}

export function populateFeedForms(root, draft, products, {product=true}={}) {
  if (!draft) return;
  const record = draft.record, source = draft.source;
  const set = (form, key, value) => {const field=form?.elements.namedItem(key);if(field)field.value=value ?? '';};
  const review = form => {
    set(form,'excerpt',source.text);set(form,'reviewed_until',new Date(draft.reviewed_until).toISOString().slice(0,16));
    const checkbox=form?.elements.namedItem('complete_review');if(checkbox)checkbox.checked=false;
  };
  if (product) {
    const form=root.querySelector('[data-pricing-form="product"]');
    for (const [key,value] of Object.entries({identity:record.product_identity,name:record.product_name,unit:record.unit,
      specifications:Object.entries(record.specifications).map(([k,v])=>`${k}=${v}`).join('\n')})) set(form,key,value);
    review(form);
  }
  const form=root.querySelector('[data-pricing-form="price"]');
  const canonical = value => JSON.stringify(Object.entries(value).sort(([a],[b])=>a.localeCompare(b)));
  const exact=products.filter(p=>p.record.identity===record.product_identity && p.record.name===record.product_name
    && p.record.unit===record.unit && canonical(p.record.specifications)===canonical(record.specifications));
  set(form,'product',exact.length===1?`${exact[0].id}|${exact[0].version}`:'');
  for (const [key,value] of Object.entries({supplier_id:draft.supplier_id,stage:'benchmark',
    source_date:record.source_date,quantity:record.quantity,currency:record.currency,unit_price:record.unit_price,
    price_excerpt:record.price_excerpt ?? source.text,stage_excerpt:draft.stage_excerpt,...Object.fromEntries(TERMS.map(k=>[k,record[k]]))})) set(form,key,value);
  review(form);
}

export function populateRecordedConditions(form, pricing) {
  const choice = form.elements.namedItem('terms_observation').value;
  const other = form.elements.namedItem('other_terms'), copied = form.elements.namedItem('copied_terms_observation');
  const notice = form.querySelector('[data-pricing-condition-source]');
  if (!choice) {
    copied.value='';other.value='';other.disabled=false;notice.textContent='Manual comparison conditions.';
    return;
  }
  const row=pricing.history.observations.find(r=>r.id===choice && !r.superseded);
  const p=row?.record;
  const product=pricing.catalogue.products.find(r=>r.id===p?.product_id && r.version===p.product_version);
  if (!p || !product) throw new Error('Inspect the current product revision before using these recorded conditions.');
  if (Object.values(p.terms).some(v=>v==null || v==='') || p.quantity==null || !p.currency) throw new Error('This record has unknown comparison facts. Clarify them from a current source.');
  for (const [key,value] of Object.entries({product:`${product.id}|${product.version}`,stage:row.stage,
    quantity:p.quantity,currency:p.currency,...Object.fromEntries(TERMS.map(k=>[k,p.terms[k]]))})) form.elements.namedItem(key).value=value;
  copied.value=choice;other.value='';other.disabled=true;
  const extras=Object.fromEntries(Object.entries(p.terms).filter(([key])=>!TERMS.includes(key)));
  notice.textContent='Additional recorded conditions: '+(Object.entries(extras).map(([k,v])=>`${k}: ${v}`).join(' · ') || 'None stated.');
}


export function restorePricingQuery(root,pricing) {
  const form=root?.querySelector('[data-pricing-form="reuse"]'),inputs=pricing?.queryInputs;
  if(!form||!inputs)return;
  for(const key of ['terms_observation','copied_terms_observation','product','stage','quantity','currency','max_age_days',...TERMS,'other_terms']) {
    const field=form.elements.namedItem(key);
    if(field&&Object.hasOwn(inputs,key))field.value=inputs[key];
  }
  const copied=inputs.copied_terms_observation,other=form.elements.namedItem('other_terms');
  if(other)other.disabled=Boolean(copied);
  const notice=form.querySelector('[data-pricing-condition-source]');
  if(!notice)return;
  const observation=pricing.history.observations.find(row=>row.id===copied&&!row.superseded);
  if(copied&&!observation)notice.textContent='The saved conditions are no longer available. Apply a current observation or choose manual conditions before another comparison.';
  else if(copied) {
    const extras=Object.entries(observation.record.terms).filter(([key])=>!TERMS.includes(key));
    notice.textContent='Additional recorded conditions: '+(extras.map(([key,value])=>`${key}: ${value}`).join(' · ')||'None stated.');
  }
}

export function renderAnalysis(result,suppliers=[]) {
  const scope = result.scope;
  const names=new Map(suppliers.map(supplier=>[supplier.id,supplier.name]));
  const supplier=id=>names.has(id)?`${names.get(id)} · ${id}`:`Supplier ${id}`;
  return `<section data-record-section aria-label="Comparable price analysis"><h4>Comparable price analysis</h4>
    <p role="status">${e(statusText(result.status))} · ${result.distinct_native_observations} distinct native observations · ${result.supplier_records} supplier records · ${e(scope.stage)} · ${e(scope.currency)} / ${e(scope.unit)}</p>
    ${result.held_sources ? `<p class="agent-notice">${result.held_sources} sources require re-review. This analysis is incomplete.</p>` : ''}
    <p>${e(result.notice)}</p>
    ${result.trends.map(t=>`<article><h5>${e(supplier(t.supplier_id))} · ${e(statusText(t.status))}</h5>
      <p>Unit-price change: ${e(t.unit_price_change ?? 'Not established')} · Percent: ${e(t.change_percent ?? 'Not established')}</p>
      <table><thead><tr><th>Source date</th><th>Lowest recorded unit price</th><th>Highest recorded unit price</th><th>Observation references</th></tr></thead><tbody>${t.dates.map(d=>`<tr><td>${e(d.source_date)}</td><td>${e(d.minimum_unit_price)}</td><td>${e(d.maximum_unit_price)}</td><td>${d.observation_ids.map(e).join(', ')}</td></tr>`).join('')}</tbody></table></article>`).join('')}
    <h5>Evidence-backed negotiation opportunities</h5>
    ${result.negotiation_opportunities.map(o=>`<article><p><strong>${e(supplier(o.supplier_id))}</strong> · recorded unit-price gap ${e(scope.currency)} ${e(o.unit_price_gap)} · quantity-price gap ${e(scope.currency)} ${e(o.quantity_price_gap)}</p>
      <p>${e(o.buyer_action)}</p><p>${e(o.outcome)}</p><small>Observation ${o.observation_ids.map(e).join(', ')} (${e(o.source_date)}) · compared with ${o.reference_observation_ids.map(e).join(', ')} (${o.reference_dates.map(e).join(', ')})</small></article>`).join('') || '<p>No eligible recorded-price gap is available for this exact comparison.</p>'}
    <section><h5>Sources and analysis limits</h5><ul>${result.observations.map(o=>`<li><a href="?case=${encodeURIComponent(o.case_id)}&view=evidence">Source case</a> · evidence ${e(o.evidence_id)} · observation ${e(o.observation_id)} · ${e(o.source_date)} · ${e(o.unit_price)}</li>`).join('')}</ul><ul>${result.limitations.map(t=>`<li>${e(t)}</li>`).join('')}</ul></section></section>`;
}

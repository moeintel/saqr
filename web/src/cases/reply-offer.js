import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

const field = (name, label, props = '') => `<label>${label}<input name="${name}" ${props}></label>`;
const select = (name, label, options) => `<label>${label}<select name="${name}">${options.map(([value, text]) => `<option value="${value}">${text}</option>`).join('')}</select></label>`;
const source = field('excerpt', 'Exact line from reply');
const group = (type, title, inputs) => `<fieldset data-offer-row="${type}"><legend>${title}</legend><div class="form-grid">${inputs}</div><button type="button" class="text-button" data-remove-reply-row>Remove ${title.toLowerCase()}</button></fieldset>`;
const line = group('line', 'Price line', field('description', 'Description') +
  select('rate_basis', 'Charging basis', [['quantity','Quantity × rate'],['fixed','Fixed amount'],['quantity_duration','Quantity × duration × rate'],['unknown','Unresolved']]) +
  field('quantity','Quantity') + field('duration','Duration') + field('unit','Stated unit') + field('unit_rate','Rate') + field('quoted_total','Stated line total') + source);
const charge = group('charge', 'Charge', select('kind','Type',[['tax','VAT or tax'],['fee','Fee'],['discount','Discount']]) +
  field('amount','Fixed amount') + field('percent','Percent') +
  select('base','Stated percentage basis',[['unknown','Unknown or fixed amount'],['subtotal','Subtotal'],['subtotal_plus_fees','Subtotal plus fees']]) + source);
const condition = group('condition', 'Condition', select('kind','Type',[
  ['validity','Validity'],['other','Other'],['advance','Advance'],['exclusion','Exclusion'],['cancellation','Cancellation'],
  ['availability','Availability'],['ownership','Ownership'],['start','Start'],['delivery','Delivery'],
]) + field('percent','Stated percent, if any') + source);

export function handleReplyOfferClick(event) {
  const opener = event.target.closest('[data-reply-section]');
  if (opener) {
    const panel = document.getElementById(opener.getAttribute('aria-controls'));
    panel.hidden = !panel.hidden;
    opener.setAttribute('aria-expanded', String(!panel.hidden));
    return;
  }
  const button = event.target.closest('[data-add-reply-row],[data-remove-reply-row]');
  if (!button) return;
  const form = button.form;
  if (button.hasAttribute('data-remove-reply-row')) {
    button.closest('[data-offer-row]').remove();
  } else {
    const template = form.querySelector(`[data-reply-row-template="${button.dataset.addReplyRow}"]`);
    const row = template.content.firstElementChild.cloneNode(true);
    form.querySelector('[data-reply-offer-rows]').append(row);
    row.querySelector('input, select').focus();
  }
  form.dispatchEvent(new Event('input',{bubbles:true}));
}

export function renderReplyOffer(requirements, messageId) {
  const offerId = `reply-offer-${e(messageId)}`, evidenceId = `${offerId}-evidence`;
  return `<button type="button" class="button button-secondary" data-reply-section aria-expanded="false" aria-controls="${offerId}">Review an itemized offer</button>
    <section id="${offerId}" hidden>
    <p>Copy complete price lines and sentences from the reply above. Leave missing requirements blank.</p>
    <div class="form-grid">${field('offer_currency','Currency code', 'maxlength="3"')}
      ${field('currency_excerpt','Exact currency passage')}
      ${field('offer_subtotal','Stated subtotal')}
      ${field('offer_grand_total','Stated grand total')}
      ${field('offer_total_excerpt','Exact totals passage')}
    </div>
    <div data-reply-offer-rows>${line}</div>
    <template data-reply-row-template="line">${line}</template>
    <template data-reply-row-template="charge">${charge}</template>
    <template data-reply-row-template="condition">${condition}</template>
    <div class="comparison-actions">
      <button type="button" class="button button-secondary" data-add-reply-row="line">Add price line</button>
      <button type="button" class="button button-secondary" data-add-reply-row="charge">Add charge</button>
      <button type="button" class="button button-secondary" data-add-reply-row="condition">Add condition</button>
    </div>
    ${requirements.length ? `<button type="button" class="button button-secondary" data-reply-section aria-expanded="false" aria-controls="${evidenceId}">Link evidence for requirements (${requirements.length})</button>
      <section id="${evidenceId}" hidden>
      ${requirements.map(rule => `<fieldset data-reply-requirement="${e(rule.key)}"><legend>${e(rule.label)}${rule.unit ? ` (${e(rule.unit)})` : ''}</legend>
        <div class="form-grid">${field('requirement_value','Supplier’s stated value')}${field('requirement_passage','Exact passage from reply')}</div>
      </fieldset>`).join('')}
    </section>` : ''}
    <button type="submit" class="button button-primary" data-save-itemized-offer>Save reviewed offer</button>
  </section>`;
}

export function itemizedReplyOffer(form, supplierId, version) {
  const get = (root, name) => root.querySelector(`[name="${name}"]`).value.trim() || null;
  const citation = excerpt => excerpt ? {page:1, excerpt} : null;
  const lines = [], charges = [], conditions = [];
  for (const row of form.querySelectorAll('[data-offer-row]')) {
    const source = citation(get(row,'excerpt'));
    if (!source) throw new Error('Enter the exact line from the reply for each price, charge or condition.');
    if (row.dataset.offerRow === 'line') {
      const description = get(row,'description');
      if (!description) throw new Error('Enter a description for each price line.');
      lines.push({id:`line-${lines.length+1}`,category:description,description,source,
        rate_basis:get(row,'rate_basis'),quantity:get(row,'quantity'),duration:get(row,'duration'),
        unit:get(row,'unit'),unit_rate:get(row,'unit_rate'),quoted_total:get(row,'quoted_total')});
    } else if (row.dataset.offerRow === 'charge') {
      const kind=get(row,'kind'),base=get(row,'base');
      charges.push({kind,description:kind,amount:get(row,'amount'),percent:get(row,'percent'),
        base,base_status:base==='unknown'?'unknown':'stated',source});
    } else {
      conditions.push({kind:get(row,'kind'),text:source.excerpt,percent:get(row,'percent'),source});
    }
  }
  if (!lines.length) throw new Error('Add at least one quoted price line.');
  const currency = get(form,'offer_currency');
  const quotation = {supplier_id:supplierId, commercial:{currency,
    currency_source:citation(get(form,'currency_excerpt')), quoted_subtotal:get(form,'offer_subtotal'),
    quoted_grand_total:get(form,'offer_grand_total'),total_source:citation(get(form,'offer_total_excerpt')),
    lines,charges,conditions}};
  const requirement_evidence=[];
  for (const row of form.querySelectorAll('[data-reply-requirement]')) {
    const value=get(row,'requirement_value'),passage=get(row,'requirement_passage');
    if (!value && !passage) continue;
    if (!value || !passage) throw new Error('Enter both the stated value and the exact passage for each selected requirement.');
    requirement_evidence.push({requirement_key:row.dataset.replyRequirement,value,passage});
  }
  return {quotation, ...(version ? {expected_requirement_version:version,requirement_evidence} : {})};
}

import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

let replyHelpId=0;

const field = (name, label, props = '') => `<label>${label}<input name="${name}" ${props}></label>`;
const textField = (name, label) => `<label>${label}<textarea name="${name}" rows="2"></textarea></label>`;
const select = (name, label, options) => `<label>${label}<select name="${name}">${options.map(([value, text]) => `<option value="${value}">${text}</option>`).join('')}</select></label>`;
const source = textField('excerpt', 'Exact passage from reply');
const group = (type, title, inputs) => `<fieldset data-offer-row="${type}"><legend>${title}</legend><div class="form-grid">${inputs}</div><button type="button" class="text-button" data-remove-reply-row>Remove ${title.toLowerCase()}</button></fieldset>`;
const line = group('line', 'Price line', textField('description', 'Description') +
  '<input type="hidden" name="line_id"><input type="hidden" name="parent_id"><input type="hidden" name="category"><input type="hidden" name="allowance">'+
  select('rate_basis', 'Charging basis', [['quantity','Quantity × rate'],['fixed','Fixed amount'],['quantity_duration','Quantity × duration × rate'],['component','Included component'],['unknown','Unresolved']]) +
  field('quantity','Quantity') + field('duration','Duration') + field('unit','Stated unit') + field('unit_rate','Rate') + field('quoted_total','Stated line total') + source);
const charge = group('charge', 'Charge', select('kind','Type',[['tax','VAT or tax'],['fee','Fee'],['discount','Discount']]) +
  '<input type="hidden" name="base_status"><input type="hidden" name="description">'+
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
    row.querySelector('input:not([type="hidden"]), select, textarea').focus();
  }
  invalidateReplyAssessment(form);
  form.dispatchEvent(new Event('input',{bubbles:true}));
}

export function renderReplyOffer(requirements, messageId, {prepare=false}={}) {
  const offerId = `reply-offer-${e(messageId)}`, evidenceId = `${offerId}-evidence`;
  return `${prepare?`<div class="comparison-actions"><label>Reply review method<select name="reply_review_method"><option value="ai">AI-assisted · buyer review required</option><option value="deterministic">Deterministic fallback · no AI call</option></select></label>
    <button type="button" class="button button-secondary" data-prepare-reply-offer>Prepare reply review</button>
    <button type="button" class="text-button" data-new-reply-offer-review hidden>Start a new reply review</button></div>
    <p data-reply-offer-status role="status" aria-live="polite"></p>`:''}
    <section data-reply-interpretation hidden aria-label="Proposed reply interpretation"></section>
    <section data-reply-assessment hidden aria-label="Draft native commercial assessment">
      <h3>Draft offer assessment</h3>
      <p data-reply-assessment-state role="status" aria-live="polite"></p>
      <div data-reply-assessment-content></div>
    </section>
    <button type="button" class="button button-secondary" data-reply-section aria-expanded="false" aria-controls="${offerId}">Review an itemized offer</button>
    <section id="${offerId}" hidden>
    <ul data-reply-offer-issues aria-label="Unresolved offer details"></ul>
    <section data-reply-offer-questions hidden><p>Suggested buyer questions</p><ul></ul></section>
    <p>Copy complete price lines and sentences from the reply above. Leave missing requirements blank.</p>
    <div class="form-grid">${field('offer_currency','Currency code', 'maxlength="3"')}
      ${textField('currency_excerpt','Exact currency passage')}
      ${field('offer_subtotal','Stated subtotal')}
      ${field('offer_grand_total','Stated grand total')}
      ${textField('offer_total_excerpt','Exact totals passage')}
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
        <div class="form-grid">${textField('requirement_value','Supplier’s stated value')}${textField('requirement_passage','Exact passage from reply')}</div>
      </fieldset>`).join('')}
    </section>` : ''}
    <button type="submit" class="button button-primary" data-save-itemized-offer>Save reviewed offer</button>
  </section>`;
}

export function populateReplyOffer(form, offer, assessment=null) {
  form.replyOfferDraft=offer;
  const issues=form.querySelector('[data-reply-offer-issues]');
  issues.hidden=Boolean(assessment);
  issues.replaceChildren(...(assessment?[]:offer.unresolved||[]).map(text=>{const node=document.createElement('li');node.textContent=text;return node;}));
  const questions=form.querySelector('[data-reply-offer-questions]');questions.hidden=Boolean(assessment)||!(offer.observations||[]).length;
  questions.querySelector('ul').replaceChildren(...(assessment?[]:offer.observations||[]).map(item=>{const node=document.createElement('li');node.textContent=item.question+' — '+item.source.excerpt;return node;}));
  const set=(root,name,value)=>{const input=root.querySelector(`[name="${name}"]`);if(input)input.value=value??'';};
  for(const [name,value] of Object.entries({offer_currency:offer.currency,currency_excerpt:offer.currency_source?.excerpt,
    offer_subtotal:offer.quoted_subtotal,offer_grand_total:offer.quoted_grand_total,offer_total_excerpt:offer.total_source?.excerpt}))set(form,name,value);
  const rows=form.querySelector('[data-reply-offer-rows]');rows.replaceChildren();
  for(const [type,items] of [['line',offer.lines],['charge',offer.charges],['condition',offer.conditions]])for(const item of items){
    const row=form.querySelector(`[data-reply-row-template="${type}"]`).content.firstElementChild.cloneNode(true);
    for(const [key,value] of Object.entries(item))set(row,key==='id'?'line_id':key,value);
    set(row,'excerpt',item.source?.excerpt);if(type==='condition')set(row,'percent',item.percent);
    rows.append(row);
  }
  const opener=form.querySelector('[data-reply-section]');
  const panel=form.querySelector(`#${opener.getAttribute('aria-controls')}`);panel.hidden=!offer.lines.length;opener.setAttribute('aria-expanded',String(!panel.hidden));
  form.dispatchEvent(new Event('input',{bubbles:true}));
  populateReplyAssessment(form,assessment,offer);
}

export function populateReplyAssessment(form, assessment, offer={}) {
  const host=form.querySelector('[data-reply-assessment]');
  const state=host.querySelector('[data-reply-assessment-state]');
  const content=host.querySelector('[data-reply-assessment-content]');
  content.replaceChildren();host.hidden=!assessment;
  if(!assessment)return;
  content.hidden=false;
  state.textContent='Draft recommendation: '+(assessment.commercial_action||'Unresolved')+' · buyer decision required';
  const add=(parent,tag,text)=>{const node=document.createElement(tag);node.textContent=text;parent.append(node);return node;};
  add(content,'p','Based on the last prepared draft. No approval, supplier message or purchase is performed. Complete source review and current save checks remain required.');
  const amounts=add(content,'dl','');
  for(const [label,value] of [
    ['Known line subtotal'+(assessment.subtotal_complete?'':' · incomplete'),assessment.known_subtotal],
    ['Calculated before tax',assessment.before_tax],['Calculated tax',assessment.tax],
    ['Conditional calculated total · not approved',assessment.conditional_total],
  ]){
    add(amounts,'dt',label);
    add(amounts,'dd',value==null?'Unresolved':(assessment.currency?assessment.currency+' ':'Currency unresolved · ')+value);
  }
  const warnings=new Map();
  const warning=(text,label,sources=[])=>{
    if(typeof text!=='string'||!text)return;
    if(!warnings.has(text))warnings.set(text,{labels:new Set(),sources:new Map()});
    const entry=warnings.get(text);entry.labels.add(label);
    for(const source of sources)if(source?.excerpt)entry.sources.set(JSON.stringify([source.page,source.excerpt]),source);
  };
  for(const flag of assessment.flags||[]){
    warning(flag.text,flag.severity ? flag.severity+' priority' : 'Review warning',[flag.source]);
    warning(flag.question,'Review question',[flag.source]);
  }
  for(const text of [...(assessment.unknowns||[]),...(offer.unresolved||[])])warning(text,'Unresolved detail');
  for(const text of assessment.questions||[])warning(text,'Review question');
  for(const item of offer.observations||[])warning(item.question,'Review question',[item.source,...(item.supporting_sources||[])]);
  for(const charge of offer.charges||[])warning(charge.source?.excerpt,'Quoted charge',[charge.source]);
  if(warnings.size){
    add(content,'h3','Warnings and review questions');
    const list=add(content,'ul','');
    for(const [text,entry] of warnings){
      const item=add(list,'li','');add(item,'strong',[...entry.labels].join(' · '));
      if(![...entry.sources.values()].some(source=>source.excerpt===text))add(item,'p',text);
      for(const source of entry.sources.values()){
        add(item,'small','Copied reply source'+(source.page==null?'':' · page '+source.page));
        add(item,'blockquote',source.excerpt);
      }
    }
  }
}

export function invalidateReplyAssessment(form, target=null, notice='Draft assessment out of date. Previous amounts and warnings are hidden. Prepare a new review to see a fresh draft; saving still uses current checks.') {
  if(target&&!target.matches('[name="offer_currency"],[name="currency_excerpt"],[name="offer_subtotal"],[name="offer_grand_total"],[name="offer_total_excerpt"]')
      &&!target.closest('[data-offer-row],[data-reply-requirement]'))return;
  const host=form?.querySelector('[data-reply-assessment]');
  if(!host||host.hidden)return;
  host.querySelector('[data-reply-assessment-content]').hidden=true;
  host.querySelector('[data-reply-assessment-state]').textContent=notice;
}

export function replyReviewStatus(review,method) {
  if(!review.body.offer?.lines.length) return review.body.interpretation
    ? 'Review the proposed reply type, copied terms, requests addressed to you, stated prerequisites, other source text and questions for the supplier against the original. No offer or requirement was changed. Record any material changes before marking the reply reviewed.'
    : (method==='deterministic'?'No AI call was made. ':'AI could not supply a verified interpretation. ')+
      'No priced lines were verified and the reply type is unclassified. Review the complete reply manually; no case fact was changed.';
  const prefix=method==='deterministic'?'Deterministic draft ready. No AI call was made. '
    :review.model?.provider==='deterministic_table_extraction'?'AI review did not supply a verified draft. The deterministic result is shown. '
    :'AI-assisted draft ready. ';
  return prefix+(!review.body.interpretation?'This review contains offer facts only; the reply type is not classified. ':'')+
    'Review the copied facts, complete source passages and unresolved terms. Add your note, then save the reviewed offer.';
}

export function populateReplyInterpretation(form, interpretation) {
  const host=form.querySelector('[data-reply-interpretation]');host.replaceChildren();host.hidden=!interpretation;
  if(!interpretation)return;
  const kinds={acknowledgement:'Acknowledgement',decline:'Decline',clarification:'Clarification',quotation:'Quotation',revised_offer:'Revised offer',counteroffer:'Counteroffer',other:'Other reply'};
  const add=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;host.append(el);return el;};
  const heading=(text,help)=>{
    const el=add('p',text),wrap=document.createElement('span'),button=document.createElement('button'),hint=document.createElement('span');
    wrap.className='saved-search-help agent-context-help';button.type='button';button.textContent='i';
    hint.id='reply-interpretation-help-'+(++replyHelpId);hint.className='saved-search-hint';hint.textContent=help;
    hint.setAttribute('role','tooltip');button.setAttribute('aria-label','About '+text);button.setAttribute('aria-describedby',hint.id);
    wrap.append(button,hint);el.append(wrap);
  };
  add('p','Proposed reply type: '+kinds[interpretation.kind]+' · buyer review required');
  add('blockquote',interpretation.basis.excerpt);
  if(interpretation.changed_terms.length)add('p','Stated or proposed terms in this reply. This draft does not establish differences from an earlier offer.');
  for(const term of interpretation.changed_terms)add('p',term.category+': '+term.text);
  const buyerRequests=interpretation.buyer_requests||[];
  if(buyerRequests.length)heading('Requests addressed to you · quoted context','An advisory source selection, not an approved obligation. A complete quote may contain other clauses whose responsibility is unstated.');
  for(const request of buyerRequests)add('blockquote',request.source.excerpt);
  const prerequisites=interpretation.prerequisites||[];
  if(prerequisites.length)heading('Stated prerequisites · quoted context','Responsibility and applicability remain as stated in the quote. This selection does not assign a provider, approve a requirement or establish that a prerequisite is satisfied.');
  for(const prerequisite of prerequisites)add('blockquote',prerequisite.source.excerpt);
  const uncategorized=interpretation.uncategorized||[];
  if(uncategorized.length)heading('Other source text · not categorized','Original blocks not selected into copied terms, requests, prerequisites or offer fields. This is literal coverage, not a complete assessment of meaning or materiality. Review the complete original.');
  for(const item of uncategorized)add('blockquote',item.source.excerpt);
  for(const item of interpretation.questions){add('p','Suggested supplier question: '+item.question);add('blockquote',item.source.excerpt);}
  add('p','Draft interpretation only. Save a reviewed offer revision or update the case evidence when needed. Marking the reply reviewed does not apply these proposed terms or send a supplier message.');
}

export function itemizedReplyOffer(form, supplierId, version) {
  const get = (root, name) => root.querySelector(`[name="${name}"]`)?.value.trim() || null;
  const getText = (root, name) => {
    const value = root.querySelector(`[name="${name}"]`)?.value;
    return value?.trim() ? value : null;
  };
  const citation = excerpt => excerpt ? {page:1, excerpt} : null;
  const lines = [], charges = [], conditions = [];
  for (const row of form.querySelectorAll('[data-offer-row]')) {
    const source = citation(getText(row,'excerpt'));
    if (!source) throw new Error('Enter the complete exact passage from the reply for each price, charge or condition.');
    if (row.dataset.offerRow === 'line') {
      const description = getText(row,'description');
      if (!description) throw new Error('Enter a description for each price line.');
      lines.push({id:get(row,'line_id')||`line-${lines.length+1}`,...(get(row,'parent_id')?{parent_id:get(row,'parent_id')}:{}),category:get(row,'category')||description,description,source,
        rate_basis:get(row,'rate_basis'),quantity:get(row,'quantity'),duration:get(row,'duration'),
        unit:get(row,'unit'),unit_rate:get(row,'unit_rate'),quoted_total:get(row,'quoted_total'),
        ...(get(row,'allowance')==='true'?{allowance:true}:{})});
    } else if (row.dataset.offerRow === 'charge') {
      const kind=get(row,'kind'),base=get(row,'base');
      charges.push({kind,description:get(row,'description')||kind,amount:get(row,'amount'),percent:get(row,'percent'),
        base,base_status:base==='unknown'?'unknown':get(row,'base_status')||'stated',source});
    } else {
      conditions.push({kind:get(row,'kind'),text:source.excerpt,percent:get(row,'percent'),source});
    }
  }
  if (!lines.length) throw new Error('Add at least one quoted price line.');
  const currency = get(form,'offer_currency');
  const quotation = {supplier_id:supplierId, commercial:{currency,
    currency_source:citation(getText(form,'currency_excerpt')), quoted_subtotal:get(form,'offer_subtotal'),
    quoted_grand_total:get(form,'offer_grand_total'),total_source:citation(getText(form,'offer_total_excerpt')),
    lines,charges,conditions,...(form.replyOfferDraft?{unresolved:form.replyOfferDraft.unresolved,
      observations:form.replyOfferDraft.observations}: {})}};
  const requirement_evidence=[];
  for (const row of form.querySelectorAll('[data-reply-requirement]')) {
    const value=getText(row,'requirement_value'),passage=getText(row,'requirement_passage');
    if (!value && !passage) continue;
    if (!value || !passage) throw new Error('Enter both the stated value and the exact passage for each selected requirement.');
    requirement_evidence.push({requirement_key:row.dataset.replyRequirement,value,passage});
  }
  return {quotation, ...(version ? {expected_requirement_version:version,requirement_evidence} : {})};
}

import {escapeHtml as e} from '../comparisons/table.js';
import {resultTable} from './nlp-results.js';
import {money,matchedItems,source,samePdfScope} from './recommendation-pack.js';
import {checkPair,latestPair} from './quote-pair.js';

// Buyer requirements are fixed independently of bidder statements. No prices
// or supplier identities are part of this optional classroom brief.
export const goal='Buy 2 R6 Scholar research arms with at least 5 kg payload and 900 mm reach, ROS 2 Jazzy SDK and 24 months of warranty. Deliver and commission in Abu Dhabi within 42 calendar days. Include freight, installation, operator training and VAT. Buyer budget: AED 160,000.';
const requirements=[
  ['model','Product model','R6 Scholar','contains'],
  ['quantity','Order quantity',2,'equals','arms'],
  ['payload','Payload',5,'gte','kg'],
  ['reach','Reach',900,'gte','mm'],
  ['sdk','SDK','ROS 2 Jazzy SDK','contains'],
  ['warranty','Warranty',24,'equals','months'],
  ['location','Location','Deliver and commission in Abu Dhabi','contains'],
  ['delivery','Delivery and commissioning',42,'lte','calendar days'],
  ['freight','Freight inclusion','freight','contains'],
  ['installation','Installation inclusion','installation','contains'],
  ['training','Training inclusion','operator training','contains'],
  ['vat','VAT inclusion','VAT','contains']
];
export async function suggestIssuer(file) {
  if(!/\.txt$/i.test(file.name)||file.size>50000)return null;
  const rows=(await file.text()).split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if(!/^[A-Z][\w &.-]{1,159}$/.test(rows[0]) || !/^Quotation [A-Z0-9._/-]+ · Revision \d+/.test(rows[1]))return null;
  return {name:rows[0],r6:rows.includes('R6 Scholar research robot arms')};
}

const signature=a=>JSON.stringify([a.body.offer,a.body.rate_review,a.body.pdf_review]);
const ensure=ok=>{if(!ok)throw Error('The case or quote details changed. Check the saved records before continuing.');};

export function canConfirm(data,pair) {
  const g=data.goal_first;
  if(!(g?.entry_intent==='specialist_task' && g.permissions?.can_control && g.permissions.can_operate &&
    data.status!=='stopped' && g.input_state==='ready' && g.control_state==='active' &&
    !data.mandate?.purchase_authority && !data.mandate?.allowed_actions?.length &&
    !g.facts.length && !g.confirmed_requirement_version && !data.quotations.length &&
    data.active_requirement_version===1 && data.active_authority_version===1 &&
    data.documents.length===2 && data.suppliers.length===2 && pair.length===2 &&
    pair[0].document_id!==pair[1].document_id && pair[0].supplier_id!==pair[1].supplier_id &&
    pair.every(a=>a.case_id===data.id && a.context_fingerprint===data.context_fingerprint && a.is_stale===false && a.status==='proposed' &&
      data.documents.some(d=>d.id===a.document_id && d.supplier_id===a.supplier_id) &&
      data.suppliers.some(s=>s.id===a.supplier_id))))return false;
  if(pair.every(a=>a.body.pdf_pair===true))return samePdfScope(pair) &&
    pair.every(a=>a.model?.fact_method==='explicit_table' && !a.body.source_reading_notice &&
      a.body.pdf_review.blockers.length===0 && a.body.pdf_review.items.length===a.body.offer.lines.length &&
      a.body.offer.currency && a.body.offer.currency===pair[0].body.offer.currency);
  return g.original_goal===goal && pair.every(a=>a.model?.fact_method==='quoted_rates_v1' &&
      a.body.classroom_pair===true && a.body.rate_review?.arithmetic_agrees===true && a.body.offer.currency==='AED' &&
      data.suppliers.some(s=>s.id===a.supplier_id && s.name===a.body.offer.supplier_name) &&
      requirements.every(([key])=>a.body.rate_review.facts[key]?.source?.excerpt));
}

function reviewPdf(pair,originals,data) {
  const offers=pair.map(a=>a.body.offer),names=pair.map(a=>data.suppliers.find(s=>s.id===a.supplier_id).name);
  return `<div class="nlp-label">Two PDFs · Buyer review</div>
    <h3>Check the scope and extracted prices</h3>
    <p>${e(data.goal_first.original_goal)}</p>
    ${resultTable('Extracted offer totals',['Amount',...names],[
      ['Before tax',...pair.map(a=>money(a.body.offer,a.body.assessment.before_tax))],
      ['Tax',...pair.map(a=>money(a.body.offer,a.body.assessment.tax)+a.body.offer.charges.filter(c=>c.kind==='tax').map(c=>source(c.source)).join(''))],
      ['Including tax',...offers.map(o=>'<strong>'+money(o,o.quoted_grand_total)+'</strong>'+source(o.total_source))],
      ['Check originals',...originals.map(d=>`<a target="_blank" rel="noopener" href="/api/cases/${encodeURIComponent(data.id)}/documents/${encodeURIComponent(d.id)}/original">${e(d.filename)} ↗</a>`)]
    ])}
    ${matchedItems(offers,names,pair.map(a=>a.body.pdf_review))}
    <h3>Terms and original wording</h3>
    <div class="nlp-owners">${originals.map((d,i)=>`<div><strong>${e(names[i])}</strong>${d.pages.map(p=>`<blockquote>${e(p.text)}</blockquote>`).join('')}</div>`).join('')}</div>
    <form data-pair-step="confirm-rates">
      <p class="nlp-warn">Only the matched items and quantities are mandatory here. If you need a budget, deadline, warranty or other constraint, review the brief separately.</p>
      <label><input type="checkbox" required name="reviewed"> I checked both PDFs, suppliers, units, terms and prices. These items are my complete scope. Record both quotes and recommend the lowest eligible total including tax.</label>
      <p class="nlp-note">The buyer decides. No supplier contact or purchase.</p>
      <div role="status" data-error></div><button type="submit" class="nlp-primary">Confirm scope &amp; compare</button>
    </form>`;
}

export function reviewBrief(pair,originals,data) {
  if(pair[0].body.pdf_pair)return reviewPdf(pair,originals,data);
  const offers=pair.map(a=>a.body.offer),names=offers.map(o=>o.supplier_name);
  const rows=requirements.map(([key,label,value,op,unit])=>[label,
    e(({gte:'≥ ',lte:'≤ '})[op]||'')+e(value)+(unit?' '+unit:''),
    ...pair.map(a=>{const f=a.body.rate_review.facts[key];return e(f.value)+(unit?' '+unit:'')+source(f.source);})]);
  return `<div class="nlp-label">Fictional classroom brief · Check both originals</div>
    <h3>R6 Scholar · two research arms</h3>
    <p>Budget AED 160,000 including VAT. Both offers must pass all 12 requirements. Lowest eligible total wins.</p>
    ${resultTable('Extracted offer totals',['Amount',...names],[
      ['Before tax',...pair.map(a=>money(a.body.offer,a.body.assessment.before_tax))],
      ['VAT',...pair.map(a=>money(a.body.offer,a.body.assessment.tax)+source(a.body.offer.charges[0].source))],
      ['Including tax',...offers.map(o=>'<strong>'+money(o,o.quoted_grand_total)+'</strong>'+source(o.total_source))]
    ])}
    ${matchedItems(offers,names)}
    ${resultTable('Brief and extracted evidence',['Requirement','Required',...names],rows)}
    <h3>Original wording</h3>
    <div class="nlp-owners">${originals.map(d=>`<div><strong>${e(d.filename)}</strong><blockquote>${e(d.pages[0].text)}</blockquote></div>`).join('')}</div>
    <form data-pair-step="confirm-rates">
      <label><input type="checkbox" required name="reviewed"> I checked both originals and the extracted terms. Use this classroom brief, record both offers and compare only.</label>
      <p class="nlp-note">Saving the brief and source checks permits comparison in this new case. The buyer retains the decision. No supplier contact or purchase.</p>
      <div role="status" data-error></div><button type="submit" class="nlp-primary">Confirm &amp; compare</button>
    </form>`;
}

// Each native command owns its permissions and version checks. Re-read both
// originals after the brief changes and again before recording the second bid.
export async function confirmRates(api,review,guard,progress) {
  const {id,pair,originals,basis}=review;
  const call=(method,...args)=>{guard();return api[method](id,...args);};
  const key='rates-'+crypto.randomUUID();
  const data=await call('getCase');
  const current=latestPair(data);
  ensure(canConfirm(data,current) && data.context_fingerprint===basis && current.every((a,i)=>a.id===pair[i].id));
  checkPair(data,originals);
  ensure(current.every((a,i)=>a.document_id===originals[i].id && signature(a)===signature(pair[i])));
  const pdf=pair[0].body.pdf_pair;
  const rules=pdf?pair[0].body.pdf_review.items.map(({value},i)=>['pdf_item_'+(i+1),'Item '+(i+1),value,'equals']):requirements;
  progress('Confirming the brief and checking both originals…');
  let version=data.goal_first.draft_version;
  const statements=new Map();
  if(pdf){
    // Only after the buyer explicitly adopts these requirements. Supplier
    // evidence is recorded independently against each original below.
    const pending=rules.map(r=>r[2]);
    while(pending.length){
      let message='Compare this complete scope by lowest eligible total including tax.\n';
      const batch=[];
      while(pending.length && message.length+pending[0].length<4000){
        batch.push(pending.shift());
        message+=batch.at(-1)+'\n';
      }
      ensure(batch.length);
      const receipt=await call('goalStatement',{request_key:key+'-statement-'+pending.length,expected_draft_version:version,message});
      version=receipt.draft_version;
      for(const value of batch)statements.set(value,[{kind:'statement',id:receipt.statement_id,passage:value}]);
    }
  }
  const citations=[{kind:'goal',id,passage:goal}];
  const facts=rules.map(([key,label,value,operator,unit])=>({
    key,label,role:'supplier_requirement',value,origin:'buyer_statement',sources:pdf?statements.get(value):citations,
    requirement:{key,label,value,operator,unit:unit||null,mandatory:true,value_type:unit?'number':'text'}
  }));
  if(!pdf)facts.push({key:'purchase_budget',label:'Buyer budget',role:'buyer_fact',value:'160000',value_type:'money',
    currency:'AED',origin:'buyer_statement',sources:citations});
  const draft=await call('patchGoal',{request_key:key+'-brief',expected_draft_version:version,facts});
  const after=await call('getCase');
  ensure(after.goal_first.draft_version===draft.draft_version && after.goal_first.input_version===data.goal_first.input_version);
  const selected=after.goal_first.facts.filter(f=>f.role==='supplier_requirement');
  ensure(selected.length===rules.length);
  const confirmation={expected_draft_version:draft.draft_version,expected_native_requirement_version:data.active_requirement_version,
    expected_confirmed_requirement_version:null,selected_fact_ids:selected.map(f=>f.id)};
  const proposal=await call('proposeGoalConfirmation',{...confirmation,request_key:key+'-proposal'});
  await call('confirmGoal',{...confirmation,request_key:key+'-confirm',decision_id:proposal.decision_id,
    expected_decision_version:proposal.decision_version,correction_note:pdf?'Confirmed the complete matched items and quantities for comparison by tax-inclusive cost.':'Confirmed the R6 classroom brief for these two quotes.'});
  const coverage=await call('getDocumentCoverage');
  ensure(coverage.required && !coverage.complete && coverage.segments.every(s=>!s.linked_fact_ids.length &&
    originals.some(d=>d.id===s.document_id && d.pages[s.page_index])) &&
    originals.every(d=>d.pages.length && d.pages.every((p,n)=>coverage.segments
      .filter(s=>s.document_id===d.id && s.page_index===n).map(s=>s.text).join('')===p.text)));
  await call('confirmDocumentCoverage',{request_key:key+'-coverage',expected_basis:coverage.basis,
    expected_progress_version:coverage.draft_version,original_documents_reviewed:true,
    decisions:coverage.segments.map(s=>({segment_id:s.id,disposition:'context',fact_ids:[],
      note:'Reviewed supplier quotation against the separate buyer brief. Each supplier fact is linked to its offer.'}))});
  await call('reviseAuthority',{expected_version:data.active_authority_version,mandate:{allowed_actions:['compare_offers'],purchase_authority:false},
    completion:{minimum_qualified_suppliers:2,minimum_comparable_quotes:2},reason:pdf?'Compare the two reviewed PDFs only. No purchase authority.':'Classroom comparison only. No purchase authority.'});
  for(const [i,a] of pair.entries()){
    progress('Checking and recording offer '+(i+1)+' of 2…');
    const fresh=await call('getCase');
    checkPair(fresh,originals);
    ensure(fresh.quotations.length===i && fresh.active_requirement_version===data.active_requirement_version+1 &&
      fresh.goal_first.input_version===data.goal_first.input_version && fresh.active_authority_version===data.active_authority_version+1);
    const {document_id,supplier_id}=a;
    const next=await call('analyseAgent','comparison',{document_id,supplier_id,method:'deterministic',request_key:key+'-source-'+i});
    ensure(next.document_id===document_id && next.supplier_id===supplier_id && !next.is_stale &&
      next.context_fingerprint===fresh.context_fingerprint && signature(next)===signature(a));
    const quote=await call('recordOffer',next.id,{offer:next.body.offer,review_note:'Confirmed unedited automatic extraction against the complete quotation.'});
    for(const requirement of rules){
      const claim_key=requirement[0],unit=requirement[4];
      const {value,source}=pdf?next.body.pdf_review.items.find(item=>item.value===requirement[2]):next.body.rate_review.facts[claim_key];
      await call('addEvidence',{document_id,supplier_id,claim_key,claim_type:'commercial_terms',
        value:{value,unit:unit||null,subject_kind:'offer',subject_ref:quote.id,case_id:id,requirement_version:fresh.active_requirement_version},
        evidence_status:'supplier_stated',source_label:originals[i].filename,passage:source.excerpt,page:String(source.page),scope:'offer:'+quote.id});
    }
  }
  progress('Checking supplier eligibility and calculating commercial scores…');
  await call('qualify');
  await call('compare');
}

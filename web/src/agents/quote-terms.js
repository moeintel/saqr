// Read-only interpretation of a verified pair. A page match is evidence for
// inspection, never an independent label or an instruction to change an offer.
import {escapeHtml as e} from '../comparisons/table.js';
import {resultTable} from './nlp-results.js';
import {money,difference,pageSource} from './recommendation-pack.js';

const clean=s=>String(s??'').replace(/\u00ad/g,'-').replace(/[|\s]+/gu,' ')
  .replace(/^(?:[•·]|o)\s+/i,'').replace(/\/\s*\/+/g,'/').trim();
const key=s=>clean(s).toLowerCase();
const distinct=items=>Array.from(new Map(items.filter(Boolean).map(s=>[s.page+'\n'+s.excerpt,s])).values());
const fact=(text,refs)=>text && refs.length?{text,refs}:null;
function wording(sources){
  const refs=distinct(sources);
  return fact([...new Set(refs.map(s=>clean(s.excerpt)))].join(' · '),refs);
}

// Keep the original excerpt, including line breaks, behind the normalized display.
function pageTerms(doc){
  const out={spec:[],warranty:[],payment:[],delivery:[],tax:[],validity:[],exclusions:[],freight:[],asset:[],revision:[]};
  const limits=[],freightLines=[];
  for(const page of doc.pages||[]){
    const lines=(page.text||'').split('\n');
    let tradeSection=false;
    for(const [i,raw] of lines.entries()){
      const text=clean(raw);
      if(!text)continue;
      const ref={page:page.page,excerpt:raw};
      const next=clean(lines[i+1]);
      if(/^trade[ -]?in(?: summary)?\s*:?$/i.test(text))tradeSection=true;
      if(tradeSection && /^(?:s\/?n|serial(?: no\.?| number)?)\s*[:#]?\s*[a-z0-9-]*\d/i.test(text))
        out.asset.push(ref);
      if(/^\d+(?:\.\d+)?\s*(?:hp|kw|kva|volts?|amps?)\b.{4,}/i.test(text))out.spec.push(ref);
      if(/^warranty\s*:?$/i.test(text) && /\d[\s-]*(?:years?|months?|hours?|days?)\b/i.test(next))
        limits.push({...ref,excerpt:raw+'\n'+lines[i+1]});
      if(/\b(?:warranty|guarantee)\b/i.test(text) && /\b(?:\d+[\s-]*(?:year|month|hour|day)s?|manufacturer[’']?s?|limited to|no warranty)\b/i.test(text))
        out.warranty.push(ref);
      if(/\b(?:payment|deposit|payable|advance|net\s+\d+)\b/i.test(text) && !/^down payment\s*\(?0+(?:\.0+)?\)?$/i.test(text) && /\d|on receipt|in advance/i.test(text))out.payment.push(ref);
      if(/\b(?:lead[ -]?time|delivery within|dispatch within|ships? in|delivery date)\b/i.test(text) && /\d|weeks?|days?|stock/i.test(text))out.delivery.push(ref);
      if(/\b(?:tax|vat|gst)\b/i.test(text) && /\d|includ|exclu|exempt|extra/i.test(text))out.tax.push(ref);
      if(/\b(?:valid for|valid until|expir(?:y|es|ation)|good for)\b/i.test(text) && /\d/.test(text))out.validity.push(ref);
      if(/\b(?:subject to (?:revision|change|adjustment)|price escalation|price adjustment)\b/i.test(text))out.revision.push(ref);
      if(/^(?:freight|shipping|frt disc)\s*:?$/i.test(text))freightLines.push(ref);
      if(/\b(?:freight|shipping|carriage)\b/i.test(text) && /\b(?:includ\w*|exclud\w*|extra|free|prepaid|additional|collect)\b/i.test(text))
        out.freight.push(ref);
      if(/\b(?:excludes?|not included|excluded|by others|does not include|extra charge)\b/i.test(text) &&
         !/\b(?:cannot|can not|must not|may not|no rights? can) be excluded\b|\bnot excluded\b/i.test(text))
        out.exclusions.push(ref);
    }
  }
  if(limits.length)out.warranty=limits;
  if(!out.freight.length && freightLines.length)out.freight=freightLines;
  return out;
}

function readSide(a,doc,matches){
  const body=a.body,t=body.trade_review,p=body.price_review;
  const found=pageTerms(doc);
  const side={};
  for(const k of Object.keys(found)){
    const native=p?.terms?.[k]||[];
    // Prefer the reader's grouped terms. Exclusion headings and bare labels
    // such as "Freight" are not obligations.
    const explicit=native.filter(s=>!/^(?:warranty|freight|shipping|payment|tax|delivery|validity|discount|exclusions?)\s*:?$/i.test(clean(s.excerpt)));
    const terms=k==='validity'?explicit.filter(s=>/\b(?:valid|expire\w*|good for|until|firm for)\b/i.test(clean(s.excerpt)) && !/please call/i.test(s.excerpt)):explicit;
    side[k]=wording([...terms,...found[k]]);
  }
  const shipping=found.freight;
  if(shipping.length && shipping.every(s=>/^(?:freight|shipping|frt disc)\s*:?$/i.test(clean(s.excerpt))))
    side.freight=fact('Freight listed · verify amounts',shipping);
  const excluded=found.exclusions.concat(p?.terms?.exclusions||[])
    .filter(s=>/\b(?:shipping|freight|carriage)\b/i.test(clean(s.excerpt)));
  if(excluded.length)side.freight=fact('Exclusions · '+wording(excluded).text,distinct([...excluded,...shipping]));
  if(p?.scan){
    const scan=p.scan,s=scan.sources;
    side.buyer=wording([s.buyer]);
    side.buyerKey=scan.buyer;
    side.productCode=scan.code;
    side.scope=fact(scan.quantity+' × '+scan.code,[s.item]);
    side.description=fact(clean(s.item.excerpt.split('$')[0]),[s.item]);
    for(const id of ['rate','subtotal','shipping','tax','total'])
      side[id]={amount:scan[id],currency:p.currency,refs:[id==='rate'?s.item:s[id]]};
    side.validity=wording(p.terms.validity);
  }else if(t){
    side.scope=fact(t.quantity+' × '+t.scope,[t.sources.scope]);
    side.item=fact(t.item,[t.sources.equipment]);
    side.asset=wording([t.trade_asset,...found.asset]);
    side.tax=wording([t.tax,...found.tax]);
    side.validity=wording([t.expiry,...found.validity]);
    for(const field of ['equipment','credit','balance']){
      const ref=t.sources[field];
      side[field]=ref?.excerpt && t[field]!=null?{amount:t[field],currency:t.currency,refs:[ref]}:null;
    }
  }else{
    const scope=(p?.scope||[]).map(r=>r.source).filter(s=>s?.excerpt);
    const items=(body.offer.lines||[]).map(l=>l.source).filter(s=>s?.excerpt);
    const work=scope.filter(r=>/\b(?:furnish|install|replacement of|supply|provide|repair)\b/i.test(clean(r.excerpt)));
    side.scope=wording([...work,...matches,...items,...scope]);
    const prices=p?.prices?.total?.map(r=>r.source).filter(s=>s?.excerpt)||[];
    if(p?.total!=null && prices.length)side.total={amount:p.total,currency:p.currency,refs:prices};
    const supplies=scope.filter(s=>/\b(?:recovered|reused|refurbished|reconditioned|recharge|re-use|recycled|disposal|consumables?|refrigerant|replacement fluid)\b/i.test(clean(s.excerpt)));
    side.material=wording([...supplies.filter(s=>/\b(?:recharge|with new)\b/i.test(clean(s.excerpt))),...supplies]);
    const tests=scope.filter(s=>/\b(?:test(?:ing|s)?|commission(?:ing)?|start[ -]?up|inspection|calibrat(?:e|ion))\b/i.test(clean(s.excerpt)));
    side.testing=wording(tests);
    const specs=scope.filter(s=>/\b\d+(?:\.\d+)?\s*(?:tons?|hp|kw|kva|phase|mm|cm|kg|volts?|amps?|lit(?:er|re)s?)\b/i.test(clean(s.excerpt)));
    side.spec=wording([...specs,...found.spec]);
  }
  return side;
}

const actions={
  buyer:'Check the recipient and delivery location.',
  description:'Verify the product, finish and customization.',
  rate:'Compare the cost of one unit.',
  subtotal:'Check quantity × unit price.',
  shipping:'Compare the stated shipping charges.',
  scope:'Confirm that both offers cover the same work and quantity.',
  item:'Check equipment equivalence against the brief.',
  asset:'Confirm the model and serial number before applying either credit.',
  equipment:'Compare the equipment prices before trade-in.',
  credit:'Use the same asset and condition for both allowances.',
  balance:'Compare balances only after confirming both credits.',
  total:'Confirm amounts include the same work and charges.',
  spec:'Confirm the required rating and compatibility.',
  material:'Confirm the material, quantity and cost of any top-up or disposal.',
  testing:'Agree on tests and acceptance criteria.',
  delivery:'Confirm lead time and the completion date.',
  payment:'Confirm the deposit and balance due dates.',
  tax:'Confirm the tax payable on each offer.',
  warranty:'Confirm coverage, exclusions and time or usage limits.',
  validity:'Request current prices and expiry dates.',
  revision:'Ask for a firm price through the order date.',
  exclusions:'Price the excluded work before choosing a supplier.',
  freight:'Confirm the delivered cost, including freight.',
};
const labels={buyer:'Quoted for',description:'Product line',rate:'Unit price',subtotal:'Subtotal',shipping:'Shipping',scope:'Scope',item:'Equipment',asset:'Trade-in asset',equipment:'Equipment price',credit:'Trade-in credit',
  balance:'Balance due',total:'Quoted total',spec:'Technical rating',material:'Materials & reuse',testing:'Testing',
  delivery:'Lead time',payment:'Payment',tax:'Tax',warranty:'Warranty',validity:'Validity',revision:'Price changes',
  exclusions:'Exclusions',freight:'Freight'};

function modelCode(asset){
  if(!asset?.excerpt)return null;
  const text=clean(asset.excerpt).split(/\s+-\s+|\b(?:s\/?n|serial)\b/i)[0];
  // A shared model is insufficient to prove a shared asset.
  const codes=text.match(/\b(?:[a-z]{0,6}\d{2,}[a-z][a-z\d]*|[a-z]+\d{2,})\b/ig)||[];
  return codes.length===1?codes[0].toUpperCase():null;
}

function differenceRow(id,sides,ranked){
  const cells=sides.map(side=>side[id]);
  const [a,b]=cells;
  const row={id,label:labels[id],cells,action:actions[id]};
  if(!a || !b)return {...row,state:a||b?'One-sided':'Unclear',tone:'gap'};
  if(a.amount!=null){
    const delta=ranked && a.currency && a.currency===b.currency && difference(a.amount,b.amount);
    if(!delta)return {...row,state:'Check basis',tone:'gap'};
    return {...row,state:delta.sign?'Price gap':'Equal',amount:delta.sign?delta.amount:null,tone:'price'};
  }
  if(id==='buyer'){
    const match=sides[0].buyerKey===sides[1].buyerKey;
    return {...row,state:match?'Same buyer':'Check buyer',tone:match?'same':'conflict'};
  }
  if(id==='description' && sides[0].productCode===sides[1].productCode)
    return {...row,state:'Same code',tone:'same'};
  if(id==='material'){
    function policy(text){
      if(/\b(?:not|never|no|without|instead of|optional|either)\b/i.test(text))return null;
      const reuse=/\b(?:with recovered|with the recovered|reused|recycled|re-use|use recovered)\b/i.test(text);
      const fresh=/\b(?:with new|new material|new refrigerant|new fluid)\b/i.test(text);
      return reuse===fresh?null:reuse?'reuse':'new';
    }
    const left=policy(a.text),right=policy(b.text);
    if(left && right && left!==right)
      return {...row,state:'Reuse vs new',tone:'conflict',action:'Confirm whether new or recovered material is required and price any extra quantity.'};
  }
  if(id==='asset'){
    const codes=cells.map(s=>modelCode(s.refs[0]));
    if(codes.every(Boolean) && codes[0]!==codes[1])return {...row,state:'Model conflict',tone:'conflict',codes};
    return {...row,state:key(a.text)===key(b.text)?'Check identity':'Check asset',tone:'gap'};
  }
  const same=key(a.text)===key(b.text);
  return {...row,state:same?'Same wording':'Different',tone:same?'same':'different'};
}

const scanOrder=['scope','description','rate','subtotal','shipping','tax','total','buyer','validity','payment','delivery','warranty','exclusions','revision'];
const tradeOrder=['scope','item','asset','equipment','credit','balance','spec','warranty','validity','tax','delivery','payment','freight','exclusions','revision'];
const projectOrder=['total','scope','material','spec','testing','freight','exclusions','delivery','payment','warranty','validity','tax','revision'];
const required=new Set(['scope','item','asset','equipment','credit','balance','total','payment','delivery','tax','warranty','validity']);
export function compareTerms(pair,originals,result){
  if(pair.length!==2 || originals.length!==2 || pair.some((a,i)=>a.is_stale!==false ||
      a.document_id!==originals[i].id || a.supplier_id!==originals[i].supplier_id))return null;
  const trade=pair.every(a=>a.body.trade_review);
  if(!trade && pair.some(a=>a.body.trade_review))return null;
  const sides=pair.map((a,i)=>readSide(a,originals[i],result?.matches?.[i]||[]));
  const scanned=pair.every(a=>a.body.price_review?.scan);
  const rows=(trade?tradeOrder:scanned?scanOrder:projectOrder).filter(id=>required.has(id)||sides.some(s=>s[id]))
    .map(id=>differenceRow(id,sides,result?.scores));
  if(scanned){
    const match=!!result?.matched_item && result.scores && !result.blockers?.length;
    return {trade,scanned,rows,hold:match?'':'Check item codes, quantities, buyers and delivered totals before ranking.',
      shared:result?.scope_terms||[]};
  }
  const asset=rows.find(r=>r.id==='asset');
  const conflict=rows.find(r=>r.tone==='conflict');
  const exposure=rows.find(r=>['exclusions','freight','revision'].includes(r.id) && r.tone!=='same');
  const gaps=rows.filter(r=>r.tone==='gap');
  const issues=pair.some(a=>a.body.price_review?.issues?.length);
  let hold='';
  if(!result?.scores || issues || result.blockers?.length)hold='Resolve the scope and price checks before ranking.';
  else if(conflict?.codes)hold='Trade-in models differ ('+conflict.codes.join(' vs ')+'). '+conflict.action;
  else if(asset)hold=asset.action;
  else if(conflict)hold=conflict.action;
  else if(exposure)hold=exposure.action;
  else if(rows.some(r=>r.id==='scope' && r.tone!=='same'))hold='Verify equal scope and quantities before relying on the price difference.';
  else if(gaps.length)hold='Clarify missing terms before choosing a supplier.';
  return {trade,rows,hold,shared:result?.scope_terms||[]};
}

function evidence(refs,doc,caseId){
  const url='/api/cases/'+encodeURIComponent(caseId)+'/documents/'+encodeURIComponent(doc.id)+'/original';
  return pageSource(refs,refs.map(r=>'<blockquote>'+e(r.excerpt)+'</blockquote><a target="_blank" rel="noopener" href="'+url+'#page='+encodeURIComponent(r.page)+'">Open PDF · page '+e(r.page)+' ↗</a>').join(''));
}

function termCell(cell,doc,caseId){
  if(!cell)return '<span class="nlp-missing">Not found</span>';
  const text=cell.amount!=null?'<strong>'+money(cell,cell.amount)+'</strong>':e(cell.text);
  const visible=cell.text?.length>108?'<span class="term-preview">'+text+'</span>':text;
  return '<div class="term-entry"><div>'+visible+'</div>'+evidence(cell.refs,doc,caseId)+'</div>';
}

export function comparisonTable(view,names,docs,caseId){
  if(!view)return '';
  const rows=view.rows.map(r=>[
    e(r.label),...r.cells.map((cell,i)=>termCell(cell,docs[i],caseId)),
    '<span class="term-flag" data-tone="'+r.tone+'">'+e(r.state)+'</span>'+
      (r.amount?'<strong>'+money(r.cells[0],r.amount)+'</strong>':'')+
      (r.codes?'<strong>'+r.codes.map(e).join(' / ')+'</strong>':''),
    e(r.action)
  ]);
  const shared=view.shared.length?'<p class="nlp-note"><strong>Shared words</strong> '+view.shared.map(e).join(' · ')+'</p>':'';
  return '<div class="term-matrix">'+shared+
    resultTable('Quote terms side by side',['Term',...names,'Difference','Buyer action'],rows)+
    '<p class="nlp-note">Select the page icon to check the source wording. “Not found” means the reader found no clear evidence. Confirm omissions and check the scope against the originals.</p></div>';
}

export function recommendationStatus(view){
  if(!view)return '';
  if(view.scanned && !view.hold)return '<div class="term-decision term-match"><strong>Historical price comparison</strong><span>Same buyer, item code and quantity. Both totals include shipping and tax. Verify current terms before buying.</span></div>';
  return '<div class="term-decision"><strong>'+(view.hold?'Recommendation on hold':'Buyer review required')+'</strong><span>'+
    e(view.hold||'Check technical fit and supplier eligibility before selecting an offer.')+'</span></div>';
}

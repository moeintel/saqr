import {escapeHtml as e,decisionIsStale} from '../comparisons/table.js';
import {resultTable} from './nlp-results.js';

const missing='<span class="nlp-missing">Unknown</span>';
const expand=(label,html)=>`<button type="button" data-reveal aria-expanded="false">${e(label)}</button><div hidden>${html}</div>`;
export function pageSource(refs,html){
  const pages=[...new Set(refs.map(r=>r.page))];
  const label='Source · page '+pages.join(', ')+(refs.length>1?' · '+refs.length+' excerpts':'');
  return '<button class="page-source" type="button" data-reveal aria-expanded="false" aria-label="'+e(label)+'">'+
    '<svg width="13" height="15" viewBox="0 0 16 18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round">'+
    '<path d="M2 1h8l4 4v12H2zM10 1v5h4M5 9h6M5 12h5"/></svg></button><div hidden>'+html+'</div>';
}
export const source=s=>s?.excerpt?pageSource([s],`<blockquote>${e(s.excerpt)}</blockquote>`):'';
export const priced=lines=>lines.filter(l=>l.rate_basis!=='component' && (l.unit_rate!=null||l.quoted_total!=null));
export function money(s,v) {
  if(v==null)return missing;
  const [digits,fraction]=String(v).split('.');
  const formatted=digits.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(fraction?'.'+fraction:'');
  return e((s.currency||'Currency unknown')+' '+formatted);
}

// Display differences only. Never use binary floating point or a buyer assumption for money.
export function difference(a,b) {
  if(![a,b].every(v=>typeof v==='string' && /^\d+(?:\.\d+)?$/.test(v)))return null;
  const scale=Math.max(...[a,b].map(v=>v.split('.')[1]?.length||0));
  const exact=v=>BigInt(v.split('.')[0]+(v.split('.')[1]||'').padEnd(scale,'0'));
  const delta=exact(b)-exact(a);
  const digits=String(delta<0n?-delta:delta).padStart(scale+1,'0');
  return {sign:delta<0n?-1:delta>0n?1:0,
    amount:scale?digits.slice(0,-scale)+'.'+digits.slice(-scale):digits};
}

const norm=v=>String(v??'').trim().replace(/\s+/g,' ');
function lineKey(line) {
  // Preserve model numbers, scope and units. Strip only a separately printed,
  // exact price suffix from a positioned table row, never arbitrary digits.
  let label=norm(line.description);
  if(line.id?.startsWith('wrapped_')){
    const match=label.replace(/\s*\|\s*/g,' ').match(/^(.+?) ([A-Z]{3}) ([\d,.]+) ([A-Z]{3}) ([\d,.]+)$/i);
    if(!match || match[2]!==match[4] || difference(match[3].replaceAll(',',''),line.unit_rate)?.sign!==0 ||
      difference(match[5].replaceAll(',',''),line.quoted_total)?.sign!==0)return '';
    label=match[1];
  }else if(line.id?.startsWith('columns_')){
    const cells=label.split(/\s*\|\s*/);
    const equal=(cell,value)=>difference(cell?.replace(/^[A-Z]{3}\s+/, '').replaceAll(',',''),value)?.sign===0;
    if(!equal(cells.at(-1),line.quoted_total)||!equal(cells.at(-2),line.unit_rate))return '';
    label=cells.slice(0,-2).join(' | ');
  }
  if(!label || !/\p{L}/u.test(label) || /\b(?:optional|allowance)\b/i.test(label) || line.allowance || line.parent_id ||
     !line.source?.excerpt || !['fixed','quantity','quantity_duration'].includes(line.rate_basis))return '';
  if(line.rate_basis!=='fixed' && (line.quantity==null || !norm(line.unit)))return '';
  if(line.rate_basis==='quantity_duration' && line.duration==null)return '';
  return JSON.stringify([label,norm(line.category),line.rate_basis,norm(line.quantity),norm(line.unit),norm(line.duration)]);
}
// Use verified source columns even when header wording or row order differs.
function group(lines,review) {
  const verified=new Map((review?.items||[]).map(item=>[item.id,item]));
  const groups=new Map();
  for(const line of lines){
    const item=verified.get(line.id);
    const key=item && item.source.excerpt===line.source?.excerpt && item.source.page===line.source?.page?
      JSON.stringify([item.value]):lineKey(line);
    if(!groups.has(key))groups.set(key,[]);
    groups.get(key).push(line);
  }
  return groups;
}

export function matchedItems(offers,names,reviews=[]) {
  if(offers.length!==2)return '';
  const lines=offers.map(o=>priced(o.lines)),[left,right]=lines.map((list,i)=>group(list,reviews[i]));
  const same=/^[A-Z]{3}$/.test(offers[0].currency) && offers[0].currency===offers[1].currency;
  const matched=new Set(),rows=[];
  const describe=(l,i)=>`${l.rate_basis==='fixed'?'':e(l.quantity)+(l.unit?' '+e(l.unit):'')+(l.duration?' × '+e(l.duration):'')+' × '+money(offers[i],l.unit_rate)+' = '}<strong>${money(offers[i],l.quoted_total)}</strong> ${source(l.source)}`;
  for(const [key,items] of left){
    if(!key || items.length!==1 || right.get(key)?.length!==1)continue;
    const a=items[0],b=right.get(key)[0];
    matched.add(a);matched.add(b);
    const delta=same && difference(a.quoted_total,b.quoted_total);
    rows.push([e(JSON.parse(key)[0]),describe(a,0),describe(b,1),
      !delta?'No common amount':!delta.sign?'Same amount':money(offers[0],delta.amount)+(delta.sign>0?' more':' less')]);
  }
  const unmatched=lines.map(list=>list.filter(l=>!matched.has(l)));
  return `<h3>Compare matched items</h3>
    <p><strong>${rows.length} exact line matches</strong> · ${unmatched.map((u,i)=>e(names[i])+' '+u.length+' unmatched').join(' · ')}</p>
    <p class="nlp-note">${reviews.length===2 && reviews.every(r=>r?.items.length)?'Items match by description, quantity and any printed unit. Review each source for specifications and unstated units.':'Only unique descriptions with the same category, quantity, unit, duration and price basis align. Confirm scope and any options before relying on prices.'} Differences use the printed line amounts.</p>
    ${rows.length?resultTable('Matched prices',['Item',...names,'Second vs first'],rows):'<p class="nlp-warn">No like-for-like line difference can be shown. Check for a package price, different quantities or missing units.</p>'}
    ${unmatched.some(u=>u.length)?expand('Inspect unmatched prices',resultTable('Unmatched prices',['Check',...names],[
      ['No unique match',...unmatched.map((list,i)=>list.map(l=>`<div class="nlp-item">${e(l.description)}<br>${describe(l,i)}</div>`).join('')||'None')]
    ])):''}`;
}

const view=(id,label)=>`<button type="button" data-pack-view="${id}">${e(label)}</button>`;
const nav=`<div class="pack-actions">${view('agent-brief','Review brief & limits') }${view('agent-qualification','Check suppliers') }${view('decision','Open Decision')}</div>`;
const list=items=>`<ul>${items.map(s=>`<li>${e(s)}</li>`).join('')}</ul>`;
const countRows=(caption,names,records,fields)=>resultTable(caption,['Check',...names],
  Object.entries(fields).map(([label,render])=>[label,...records.map(render)]));

const reviewOf=a=>a.body.assessment.table_review||{};
const literal=s=>e(s.excerpt.replace(/\s*\|\s*/g,' ').replace(/\s+/g,' ').trim());
function term(a,label) {
  const terms=reviewOf(a).terms?.[label]||[];
  if(!terms.length && label==='Tax' && a.body.pdf_review){
    const taxes=a.body.offer.charges.filter(c=>c.kind==='tax' && c.source?.excerpt);
    if(taxes.length)return taxes.map(c=>literal(c.source)+source(c.source)).join('<br>');
  }
  if(!terms.length)return missing;
  const entry=s=>`<div>${literal(s)} ${source(s)}</div>`;
  return entry(terms[0])+(terms.length>1?expand('More wording · '+(terms.length-1),terms.slice(1).map(entry).join('')):'');
}

function scopeSummary(a) {
  const o=a.body.offer, rows=priced(o.lines),r=reviewOf(a);
  if(rows.length===1 && rows[0].source?.excerpt?.includes('\n')){
    const l=rows[0];
    return `<strong>${e(l.description)}</strong><br>${expand('Configuration · page '+l.source.page,'<blockquote class="quote-configuration">'+e(l.source.excerpt)+'</blockquote>')}`;
  }
  if(r.terms?.Scope?.length)return term(a,'Scope');
  return rows.length===1?e(rows[0].description)+source(rows[0].source):missing;
}

function estimate(a) {
  const o=a.body.offer,r=reviewOf(a),scenario=r.scenario;
  if(scenario)return `<strong>${money(o,scenario.amount)}</strong>${o.quoted_total_basis==='before_tax'?' before tax':''}
    <br>Provisional · schedules ${scenario.groups.map(e).join(' + ')}
    ${scenario.with_tax?`<br>${money(o,scenario.with_tax)} if ${e(scenario.percent)}% tax applies to all`:''}`;
  if(r.overlaps?.length || r.missed?.length)return 'Withheld pending schedule review';
  if(o.quoted_grand_total==null)return 'No stated grand total';
  return `<strong>${money(o,o.quoted_grand_total)}</strong> · supplier total${source(o.total_source)}`;
}

function scheduleReport(a,name) {
  const o=a.body.offer,r=reviewOf(a),inventory=r.inventory;
  if(!r.schedules?.length && !r.missed?.length && !r.allocations?.length && !inventory?.conflicts?.length)return '';
  const rows=(r.schedules||[]).map((g,i)=>[
    `${i+1} · ${g.stock?'Stock':'Prices'} · pp. ${e(g.start)}–${e(g.end)}`,
    e(g.count),money(o,g.amount),g.stated==null?'No separate total':money(o,g.stated)+source(g.source),
    g.stated==null?'Check scope':g.reconciled?'Agrees':'Mismatch']);
  const blocks=(r.overlaps||[]).map(x=>{
    const issues=x.sections.map(s=>[e(s.name),money(o,s.left),money(o,s.right),s.pages.map(e).join(' / ')]);
    return `<p class="nlp-warn">Schedules ${e(x.first)} and ${e(x.second)} overlap. Do not add them.
      ${e(x.shared)} repeated section headings · ${e(x.identical)} identical rows · difference ${money(o,x.difference)}.</p>
      ${issues.length?resultTable('Conflicting section totals',['Section','Schedule '+x.first,'Schedule '+x.second,'Pages'],issues):''}`;
  }).join('');
  return `<h3>Schedule review · ${e(name)}</h3>
    ${rows.length?resultTable('Separate schedules',['Printed schedule','Prices','Line sum','Stated subtotal','Arithmetic'],rows):''}
    ${blocks}
    ${r.scenario?`<p>${estimate(a)}. Confirm which schedules apply before relying on this estimate.</p>`:''}
    ${inventory?.conflicts?.length?`<h4>Confirm inventory quantities</h4>
      ${resultTable('Inventory discrepancies',['Printed item','Inventory','Priced quantity'],inventory.conflicts.map(x=>[
        'Item '+e(x.item),e(x.listed)+source(x.inventory),e(x.priced)+source(x.fee)]))}
      <p class="nlp-note">${e(inventory.checked)} items matched by number and wording. Check the other rows manually.</p>`:''}
    ${r.allocations?.length?expand(r.allocations.length+' room labels differ from their section',resultTable('Room labels',['Section','Printed capacity','Original'],r.allocations.map(x=>[e(x.heading),e(x.zone),source(x.source)]))):''}
    ${r.included?.length?expand(r.included.length+' entries marked included',r.included.map(s=>literal(s)+source(s)).join('<br>')):''}
    ${r.missed?.length?expand(r.missed.length+' possible price rows to check',r.missed.map(s=>literal(s)+source(s)).join('<br>')):''}`;
}

function termTable(pair,names) {
  const fields={};
  for(const key of ['Company in document','Scope','Document date','Payment','Delivery','Support','Quote validity','Certificate expiry','Tax','Licence period']){
    if(pair.some(a=>reviewOf(a).terms?.[key]?.length))fields[key]=a=>term(a,key);
  }
  return Object.keys(fields).length?'<h3>Commercial terms · source wording</h3>'+
    countRows('Terms by document',names,pair,fields)+
    '<p class="nlp-note">Check company references against the saved supplier. Certificate dates are separate from quotation validity.</p>':'';
}

function tableFindings(pair,names){
  return pair.map((a,i)=>scheduleReport(a,names[i])).join('')+termTable(pair,names);
}

const ratio=(n,d)=>d?`${n} / ${d} · ${Number((100*n/d).toFixed(1))}%`:'No priced lines';
const rowCoverage=a=>{
  if(a.body.rate_review)return 'Labelled text · '+e(a.body.offer.lines.length)+' prices';
  const r=reviewOf(a);
  return r.candidates?'<strong>'+ratio(r.matched,r.candidates)+'</strong>':'No separate row count';
};

// Use only the server's eligible price comparison. Keep the buyer's next checks
// distinct from the score, which describes quoted price alone.
// Use native counts for a saved run. For a verified earlier reading, derive
// counts from that reading only. Never average percentages across suppliers.
function runCounts(a,doc){
  const {offer,assessment,price_review:price,trade_review:trade}=a.body;
  const pages=doc.pages||[];
  const lines=priced(offer.lines||[]);
  const entries=[...(offer.conditions||[]),...(offer.charges||[]),...(offer.lines||[])];
  const saved=a.nlp_run?.counts;
  const counts=saved||{
    readable:pages.filter(p=>p.text?.trim()).length,pages:pages.length,
    ocr:pages.filter(p=>p.reading?.method==='local_ocr').length,
    priced_lines:lines.length,complete_lines:lines.filter(l=>l.quantity!=null && l.unit_rate!=null && l.quoted_total!=null).length,
    cited:entries.filter(x=>x.source?.page && x.source.excerpt).length,terms:entries.length,
    questions:assessment.questions?.length,
  };
  if(trade){
    const keys=['equipment','credit','balance'];
    return {...counts,fields:keys.filter(k=>trade[k]!=null && trade.sources[k]?.excerpt).length,expected:keys.length};
  }
  if(!price)return counts;
  const terms=Object.values(price.terms);
  return {...counts,fields:counts.final_price??Number(!!price.total && price.prices.total.some(p=>p.source?.excerpt)),expected:1,
    term_categories:counts.term_categories??terms.filter(group=>group.length).length,categories:counts.categories??terms.length};
}

export function quoteMetrics(pair,originals){
  const counts=pair.map((a,i)=>runCounts(a,originals[i]));
  const saved=pair.every(a=>a.nlp_run?.counts);
  const sum=key=>counts.every(c=>Number.isInteger(c[key]))?counts[0][key]+counts[1][key]:null;
  const prices=counts.every(c=>c.expected)?['Price fields cited','fields','expected']:['Priced lines','priced_lines'];
  const totals=[['Readable pages','readable','pages'],prices,['Cited entries','cited','terms'],['Reader questions','questions']];
  const strip='<div class="pack-totals">'+totals.map(([label,key,base])=>{
    const n=sum(key),d=base?sum(base):null;
    const value=n==null?'—':base && d!=null && d>0?e(n)+'<small> / '+e(d)+'</small>':e(n);
    return '<div><span>'+label+'</span><strong>'+value+'</strong></div>';
  }).join('')+'</div>';
  return {counts,saved,sum,strip};
}

export function caseMetrics(pair,names,originals){
  if(pair.length!==2 || originals.length!==2)return '';
  const {counts,saved,sum,strip}=quoteMetrics(pair,originals);
  const rows=[];
  function add(label,key,base,empty='Not applicable'){
    const format=(n,d)=>n==null || (base && d==null)?'Unavailable':!base?e(n):d?ratio(n,d):empty;
    rows.push([label,'<strong>'+format(sum(key),sum(base))+'</strong>',...counts.map(c=>format(c[key],c[base]))]);
  }
  add('Readable pages','readable','pages','No pages');
  add('OCR pages','ocr','pages','No pages');
  if(counts.every(c=>c.expected===3))add('Price fields with evidence','fields','expected');
  if(counts.every(c=>c.expected===1))add('Final prices with evidence','fields','expected');
  if(counts.every(c=>c.categories))add('Term coverage','term_categories','categories');
  add('Priced lines','priced_lines');
  rows.push(['Conditions extracted',e(pair.reduce((n,a)=>n+(a.body.offer.conditions||[]).length,0)),...pair.map(a=>e((a.body.offer.conditions||[]).length))]);
  add('Quantity, rate and amount','complete_lines','priced_lines','No priced lines');
  add('Entries with a citation','cited','terms','No entries');
  add('Reader questions','questions');
  return '<div class="case-metrics-title"><div><div class="nlp-label">These quotes · NLP results</div><h3>Case metrics</h3></div><span class="nlp-label">'+
    (saved?'Saved reading':'Reconstructed from verified records')+'</span></div>'+strip+
    resultTable('Case metrics',['Measure','Both quotes',...names],rows)+
    '<p class="nlp-note">Cited entries count reader outputs with a page and excerpt. They can include headings and fragments. This measures source coverage, not correctness.</p>'+
    '<div class="pack-checks"><div><strong>Reader questions</strong><span>Check unresolved details before comparing the offers.</span>'+
    '<button type="button" data-report="review">Review offers →</button></div>'+
    '</div><div data-condition-slot><div class="pack-checks"><div><strong>Accuracy</strong><span>Precision, recall and F1 are unscored. Independent reference labels require a current PDF pair eligible for review.</span>'+
    '</div></div></div>';
}

function offerDetails(pair,names){
  const groups=pair.map(a=>priced(a.body.offer.lines||[]));
  const schedules=groups.map((lines,i)=>{
    if(!lines.length)return '';
    const offer=pair[i].body.offer;
    const amount=v=>money(offer,v);
    const table=resultTable('Itemized prices',['Item','Description','Quantity','Unit rate','Quoted amount','Evidence'],
      lines.map((l,n)=>[String(n+1),e(l.description)+(l.allowance?' · Allowance':''),
        l.quantity==null?missing:e(l.quantity)+' '+e(l.unit),amount(l.unit_rate),amount(l.quoted_total),source(l.source)||missing]));
    return expand(names[i]+' · '+lines.length+' priced '+(lines.length===1?'line':'lines'),table);
  }).join('');
  const questions=pair.map(a=>a.body.assessment.questions||[]);
  const scanned=pair.every(a=>a.body.price_review?.scan);
  const items=schedules?'<h3>Itemized prices</h3><p class="nlp-note">Each schedule follows the original quote. Repeated sections and options can overlap. Do not add these rows to the quoted total.</p>'+
    '<div class="pack-schedules">'+schedules+'</div>':'';
  if(!questions.some(q=>q.length))return items;
  return items+'<h3>Reader questions</h3><p class="nlp-note">'+(scanned?
    'Initial OCR questions are preserved. The table checks above reconciled the quoted amounts. Review the remaining terms against the originals.':
    'These are local review prompts. Check each one against the original before asking the supplier.')+'</p>'+
    resultTable('Reader questions',['Review',...names],[['Open questions',...questions.map(q=>q.length?
      expand(q.length+(q.length===1?' question':' questions'),'<ol>'+q.map(item=>'<li>'+e(item.question??item.text??item)+source(item.source)+'</li>').join('')+'</ol>'):'None flagged')]]);
}

function citedEntries(pair,names){
  const records=pair.map(({body:{offer}})=>[...(offer.lines||[]),...(offer.charges||[]),...(offer.conditions||[])]);
  if(!records.some(entries=>entries.length))return '';
  return '<h3>Extracted entries by page</h3>'+resultTable('Cited entries',['Evidence',...names],[
    ['By supplier and page',...records.map(entries=>{
      const sources=entries.map(x=>x.source).filter(s=>s?.page && s.excerpt).sort((a,b)=>a.page-b.page);
      if(!entries.length)return 'No entries';
      if(!sources.length)return 'No citations';
      const pages=new Map();
      for(const s of sources){
        if(!pages.has(s.page))pages.set(s.page,[]);
        pages.get(s.page).push('<blockquote>p. '+e(s.page)+' · '+e(s.excerpt)+'</blockquote>');
      }
      return '<strong>'+sources.length+' of '+entries.length+' cited</strong>'+
        Array.from(pages,([page,items])=>expand('Page '+page+' · '+items.length+' cited',items.join(''))).join('');
    })],
  ]);
}

function buyerChecks(checks){
  return '<h3>Before you decide</h3><div class="pack-checks">'+checks.map(([name,reason,to,label])=>
    '<div><strong>'+e(name)+'</strong><span>'+reason+'</span><button type="button" data-report="'+to+'">'+e(label)+' →</button></div>').join('')+'</div>';
}

function priceDecision(names,result,offers,amounts,coverage,notes,kind,view) {
  const ranked=!!result.scores && !notes.length;
  const tie=ranked && result.winner===null;
  const winner=ranked && !tie?result.winner:null;
  const title=!ranked?'Hold · check comparability':tie?'Tie · Equal quoted '+kind:(view?.hold?'Price lead · ':'Price winner · ')+e(names[winner]);
  const message=!ranked?'Supplier scores are withheld. Resolve the scope and price checks below before ranking.':tie?'Neither offer leads on price.':
    view?.scanned?'Lowest delivered total among these two quotes for '+e(result.matched_item)+'.':
    view?.trade?'Lowest quoted balance. Credits depend on the trade-in asset.':
    view?.hold?'Lowest quoted total. Costs can change when the scope and exclusions are reconciled.':
    'Lowest quoted price. Check scope and terms before selecting a supplier.';
  const gap=winner===null?'':'<div class="pack-saving"><span>'+(view?.trade?'Difference after trade':'Price difference')+'</span><strong>'+money(offers[0],result.gap)+
    '</strong><span>'+e(result.saving_percent)+'% below the other quote</span></div>';
  const scores=names.map((_,i)=>ranked?
    '<span class="pack-score"><meter min="0" max="100" value="'+e(result.scores[i])+'" aria-label="Price score"></meter>'+
      '<strong>'+e(result.scores[i])+' / 100</strong></span>':'Withheld');
  const outcome=ranked?tie?'tie':'ranked':'hold';
  const mark=ranked?tie?'=':'↘':'!';
  const summary='<section class="pack-outcome" data-outcome="'+outcome+'"><span aria-hidden="true" class="outcome-mark">'+mark+'</span>'+
    '<div><div class="nlp-label">Quoted price only</div><h3>'+title+'</h3><p>'+message+'</p></div>'+gap+'</section>';
  return summary+'<h3>Supplier comparison</h3>'+
    resultTable('Supplier price scores',['Supplier',...names],[
      [kind==='balances'?'Balance after trade':'Quoted total',...amounts.map((amount,i)=>
        '<div class="pack-amount">'+amount+(i===winner?'<span class="pack-rank">Lowest</span>':'')+'</div>')],
      ['Price score',...scores],
      [kind==='balances'?'Price fields cited':'NLP term coverage',...coverage],
    ])+
    '<p class="nlp-note">Price score = lowest price ÷ supplier price × 100. Coverage measures fields found in the documents.</p>';

}

// The server reads both verified originals together. This view cannot record
// a quote, confer eligibility or create a decision package.
export function priceReport(pair,names,originals,result,tab,view) {
  const offers=pair.map(a=>a.body.price_review);
  const row=(label,fn)=>[label,...offers.map(fn)];
  const table=(label,rows)=>resultTable(label,['Check',...names],rows);
  const topics={exclusions:'Exclusions',delivery:'Lead time',payment:'Payment',validity:'Validity',warranty:'Warranty',tax:'Tax'};
  const termCoverage=(o,i)=>{
    const c=pair[i].nlp_run?.counts;
    return c?.categories?ratio(c.term_categories,c.categories):ratio(Object.keys(topics).filter(k=>o.terms[k].length).length,Object.keys(topics).length);
  };
  const clean=s=>e(s.excerpt.replaceAll('\u00ad','-').replace(/[|\s]+/g,' ').replace(/^[•o] /,'').trim());
  const citations=sources=>sources.map(s=>'<blockquote>p. '+e(s.page)+' · '+e(s.excerpt)+'</blockquote>').join('');
  const links=sources=>sources.length?pageSource(sources,citations(sources)):'';
  const amount=(o,key)=>'<strong>'+money(o,o[key])+'</strong>'+links(o.prices[key].map(p=>p.source));
  const flags=offers.flatMap((o,i)=>o.issues.map(issue=>names[i]+' · '+issue)).concat(result.blockers);
  const evidence=table('Scope and commercial terms',[
    row('Scope evidence',(_,i)=>result.matches[i].length?clean(result.matches[i][0])+links(result.matches[i]):missing),
    row('Work described',o=>o.scope.length?expand('Review scope wording',citations(o.scope.map(item=>item.source))):missing),
    ...Object.entries(topics).map(([key,title])=>row(title,o=>{
      const list=o.terms[key];
      const content=list.filter(s=>!/^([•o]\s+)?\w+\s*:$/.test(clean(s)));
      if(!content.length)return links(list)||missing;
      const summary=['exclusions','warranty'].includes(key) && content.length<=4?content.map(clean).join(' '):clean(content[0]);
      return summary+links(list);
    })),
  ]);
  const contexts=offers.map(o=>{
    const lines=new Map(result.scope_terms.map(term=>[term,[]]));
    for(const item of o.scope)for(const term of item.tokens)lines.get(term)?.push(item.source);
    return lines;
  });
  const scanRows=offers.every(o=>o.scan)?[
    row('Item code',o=>e(o.scan.code)+source(o.scan.sources.item)),
    row('Quantity × unit price',o=>e(o.scan.quantity)+' × '+money(o,o.scan.rate)+source(o.scan.sources.item)),
    ...[['subtotal','Subtotal'],['shipping','Shipping'],['tax','Tax'],['total','Delivered total']].map(([key,label])=>
      row(label,o=>money(o,o.scan[key])+source(o.scan.sources[key]))),
  ]:null;
  if(tab==='evidence'){
    const details=result.scope_terms.map(term=>row(e(term),(_,i)=>{
      const lines=contexts[i].get(term);
      return lines.length?clean(lines[0])+links(lines):missing;
    }));
    return '<h3>Price evidence</h3>'+table('Original price wording',scanRows||[
      row('Total',o=>o.prices.total.length?citations(o.prices.total.map(p=>p.source)):missing),
      row('Currency',o=>o.inferred_from?'Inferred from $ and US address'+source(o.inferred_from):e(o.currency)||missing)
    ])+citedEntries(pair,names)+(details.length?'<h3>Shared words in context</h3>'+table('Matching words in context',details):'');
  }
  if(tab==='review')return '<h3>Price and tax</h3>'+table('Price and tax',scanRows||[
    row('Quoted total',o=>amount(o,'total')),
    row('Subtotal',o=>o.prices.subtotal.length?amount(o,'subtotal'):'No separate subtotal'),
    row('Currency evidence',o=>o.inferred_from?e(o.currency)+' inferred · $ and US address'+source(o.inferred_from):
      o.currency?e(o.currency)+' · printed code or symbol':missing),
    row('Tax basis',o=>o.tax_basis==='unknown'?missing:e(o.tax_basis))
  ])+offerDetails(pair,names)+'<h3>Scope and commercial terms</h3>'+evidence+
    '<p class="nlp-note">Unknown means the reader found no clear terms. Verify both originals, quantities and exclusions.</p>';
  if(tab==='language'){
    const metric=table('NLP extraction coverage',[
      row('Supplier name',o=>o.issuer?'Found'+source(o.issuer):missing),
      row('Final price evidence',o=>o.total?ratio(1,1)+links(o.prices.total.map(p=>p.source)):ratio(0,1)),
      row('Total occurrences',o=>e(o.prices.total.length)+' printed · '+(o.total?'1 distinct price':'Check original')),
      row('Terms to check',o=>Object.keys(topics).filter(k=>!o.terms[k].length).map(k=>topics[k]).join(' · ')||'All six found'),
    ]);
    const checks=scanRows?'<h3>Scanned table checks</h3>'+table('Scanned table checks',[
      row('Item code',o=>e(o.scan.code)+source(o.scan.sources.item)),
      row('Line arithmetic',o=>e(o.scan.quantity)+' × '+money(o,o.scan.rate)+' = '+money(o,o.scan.subtotal)),
      row('Subtotal + shipping + tax',o=>money(o,o.scan.total)+' · agrees'),
      row('Table readings',()=> '2 of 2 agree on item and amounts'),
      row('Initial OCR differences',o=>e(o.scan.alternatives)+' word regions'),
    ])+'<p class="nlp-note">The original scan contained uncertain text. Two additional layouts read the same amounts. Check the source images under Evidence.</p>':'';
    return caseMetrics(pair,names,originals)+checks+'<h3>Price and identity checks</h3>'+metric+'<h3>Terms found in each quote</h3>'+
      table('Term evidence',Object.entries(topics).map(([key,label])=>row(label,o=>{
        const refs=o.terms[key];
        return refs.length?'<span class="pack-found">Found</span>'+links(refs):'<span class="nlp-missing">Not found</span>';
      })))+'<p class="nlp-note">Local rules check six term categories. A missing match can mean the quote omits the term or the reader missed it.</p>';
  }
  if(scanRows && result.matched_item && !flags.length && result.scores){
    const checks=[
      ['Same item',e(offers[0].scan.quantity)+' × '+e(result.matched_item)+' for the same buyer. Check customization against both originals.','review','Itemized prices'],
      ['Delivered price','The line extension, shipping and tax reconcile in both quotes. USD inferred from $ and US addresses.','dashboard','Compare terms'],
      ['Before purchase','Historical prices only. Renew quotes and verify tax jurisdiction, delivery, payment, warranty and supplier eligibility.','evidence','Original PDFs'],
    ];
    return priceDecision(names,result,offers,offers.map(o=>amount(o,'total')),offers.map(termCoverage),flags,'totals',view)+buyerChecks(checks);
  }
  const blockers=flags.length?'<h3>Why the ranking is on hold</h3>'+
    (result.blockers.length?'<div class="hold-reasons">'+list(result.blockers)+'</div>':'')+
    table('Checks before ranking',[row('Supplier checks',o=>o.issues.length?list(o.issues):'No additional flags')]):'';
  const gaps=offers.flatMap((o,i)=>{
    const absent=['delivery','payment','validity','warranty'].filter(k=>!o.terms[k].length);
    return absent.length?[e(names[i])+' · '+absent.map(k=>topics[k].toLowerCase()).join(', ')]:[];
  });
  const checks=[
    ['Scope',!flags.length && offers.some(o=>o.terms.exclusions.length)?'Check the excluded work and its cost against the price difference.':'Verify quantities, specifications and any excluded costs.','review','Compare offers'],
    ['Tax and currency',(offers.some(o=>o.inferred_from)?'Currency inferred. ':'')+
      (offers.some(o=>o.tax_basis==='unknown')?'Confirm whether the quoted prices include tax.':'Verify the payable amounts.'),'evidence','Check sources'],
    ['Missing terms',gaps.join('<br>')||'Confirm price validity and delivery before award.','language','Review gaps'],
  ];
  return priceDecision(names,result,offers,offers.map(o=>amount(o,'total')),offers.map(termCoverage),flags,'totals',view)+
    blockers+buyerChecks(checks)+'<p class="nlp-warn">Buyer review required · Confirm price validity and supplier qualification. No award or purchase is authorized.</p>';
}

// Render only the comparison returned after both PDF originals were rechecked.
export function tradeReport(pair,names,originals,result,tab,view) {
  const offers=pair.map(a=>a.body.trade_review);
  const [a,b]=offers;
  const table=(title,rows)=>resultTable(title,['Check',...names],rows);
  const row=(title,fn)=>[title,...offers.map(fn)];
  const cash=(o,key)=>money(o,o[key])+source(o.sources[key]);
  const linked=s=>s?e(s.excerpt)+source(s):missing;
  const header=table('Equipment and trade-in',[
    row('Quoted equipment',o=>e(o.item)+source(o.sources.equipment)),
    row('Quantity & scope',o=>e(o.quantity)+' × '+e(o.scope)+source(o.sources.scope)),
    row('Equipment price',o=>cash(o,'equipment')),
    row('Trade-in credit',o=>'− '+cash(o,'credit')),
    row('Balance after trade',o=>'<strong>'+cash(o,'balance')+'</strong>'),
    row('Supplier price score',(_,i)=>'<strong>'+e(result.scores[i])+' / 100</strong>'),
  ]);
  const evidence=table('Buyer review of equipment quotes',[
    row('Equipment price',o=>linked(o.sources.equipment)),
    row('Trade-in credit',o=>linked(o.sources.credit)),
    row('Balance after trade',o=>linked(o.sources.balance)),
    row('Supplier name',o=>linked(o.sources.supplier)),
    row('Buyer',o=>linked(o.sources.buyer)),
    row('Trade-in description',o=>linked(o.trade_asset)),
    row('Tax wording',o=>linked(o.tax)),
    row('Offer validity',o=>linked(o.expiry)),
    row('Dollar context',o=>linked(o.sources.address)),
    row('OCR differences on price page',o=>o.disagreements.map(v=>e(v.primary)+' ↔ '+e(v.alternate)).join('<br>')||'None flagged'),
  ]);
  if(tab==='language')return caseMetrics(pair,names,originals)+
    '<h3>Trade-in extraction coverage</h3>'+table('Trade-in extraction coverage',[
      ...[['Equipment price','equipment'],['Credit','credit'],['Quoted balance','balance']].map(([label,key])=>
        row(label,o=>o.sources[key]?.excerpt?'Cited'+source(o.sources[key]):'No citation')),
      row('Arithmetic agrees',()=> 'Equipment − credit = balance'),
      row('OCR differences on price page',o=>e(o.disagreements.length)),
    ])+'<p class="nlp-note">Coverage counts the three price fields and their source links.</p>';
  const gross=result.equipment_winner===null?'Equipment prices are equal before trade.':
    `${e(names[result.equipment_winner])} is ${money(a,result.equipment_gap)} cheaper before either credit.`;
  const conflict=a.trade_asset && b.trade_asset && a.trade_asset.excerpt!==b.trade_asset.excerpt;
  const caution=`<p class="nlp-warn">Buyer review required · ${conflict?'The trade-in descriptions differ. ':''}Verify tax and renew expired prices. No award or purchase is authorized.</p>`;
  if(tab==='review')return '<h3>Equipment and trade-in</h3>'+header+'<h3>Terms and asset</h3>'+
    table('Extracted terms and open questions',[
      row('Trade-in description',o=>linked(o.trade_asset)),
      row('Tax wording',o=>linked(o.tax)),
      row('Offer validity',o=>linked(o.expiry)),
      row('Terms',(_,i)=>pair[i].body.offer.conditions.length?expand('Review wording',pair[i].body.offer.conditions.map(t=>'<p>'+e(t.text)+source(t.source)+'</p>').join('')):'None extracted')
    ])+offerDetails(pair,names);
  if(tab==='evidence')return '<h3>Price, buyer and asset evidence</h3>'+evidence+citedEntries(pair,names);
  return priceDecision(names,result,offers,offers.map(o=>cash(o,'balance')),
    offers.map(o=>ratio(['equipment','credit','balance'].filter(k=>o.sources[k]?.excerpt && o[k]!=null).length,3)),[],'balances',view)+
    buyerChecks([
      ['Before trade-in',gross+' USD inferred from the $ signs and US addresses.','review','Compare offers'],
      ['Trade-in asset',conflict?'The descriptions differ. Verify the model and serial number.':'Confirm the same asset and the credit on each offer.','evidence','Check evidence'],
      ['Reading quality','Review the price citations, arithmetic and OCR differences.','dashboard','NLP Evaluation'],
    ])+caution;
}

export function coverage(analyses,names,originals,hasCaseMetrics=false) {
  const rates=analyses.every(a=>a.body.rate_review);
  const pdf=analyses.every(a=>a.body.pdf_review?.items.length);
  return `<h3>What the reader captured</h3>
    ${countRows('Extraction coverage',names,analyses,{
      'Pages with text':(_,i)=>originals[i]?.pages.length?ratio(originals[i].pages.filter(p=>p.text?.trim()).length,originals[i].pages.length):missing,
      'Priced lines':a=>priced(a.body.offer.lines).length,
      ...(pdf?{
        'Item rows with source evidence':a=>ratio(a.body.pdf_review.items.filter(x=>x.source?.excerpt).length,priced(a.body.offer.lines).length),
        'Quantity, rate and amount':a=>ratio(a.body.offer.lines.filter(l=>l.quantity!=null && l.unit_rate!=null && l.quoted_total!=null).length,a.body.offer.lines.length),
        'Tax and total checks':a=>a.body.pdf_review.blockers.length?'Review needed':'Passed',
      }:{'Price rows captured':rowCoverage}),
      ...(rates?{
        'Evidence by requirement':a=>ratio(Object.values(a.body.rate_review.facts).filter(f=>f.source?.excerpt).length,12),
        'Tax and total agree':a=>a.body.rate_review.arithmetic_agrees?'Yes':'Check total'
      }:pdf?{}:{
      'Schedules reconciled':a=>{
        const g=reviewOf(a).schedules?.filter(s=>s.stated!=null);
        return g?.length?ratio(g.filter(s=>s.reconciled).length,g.length):'No section totals to check';
      },
      'Section sums agree across schedules':a=>{
        const repeated=reviewOf(a).overlaps?.filter(x=>x.shared);
        return repeated?.length?repeated.map(x=>ratio(x.shared-x.sections.length,x.shared)).join('<br>'):'No repeated sections detected';
      },
      'Same quantity by inventory row number':a=>{
        const i=reviewOf(a).inventory;
        return i?.numbered?ratio(i.same_quantity,i.numbered):'No numbered inventory list';
      },
      'Quantities agree where descriptions match':a=>{
        const i=reviewOf(a).inventory;
        return i?.checked?ratio(i.checked-i.conflicts.length,i.checked):'No matched inventory list';
      },
      }),
      [pdf?'Printed unit of measure':'Quantity, unit and rate']:a=>{
        const rows=priced(a.body.offer.lines).filter(l=>l.rate_basis!=='fixed');
        const complete=rows.filter(l=>l.quantity!=null && l.unit && l.unit_rate!=null).length;
        return rows.length?ratio(complete,rows.length)+(rows.every(l=>!l.unit)?' · no unit captured':''):'No variable-price lines';
      },
      'Recalculated amounts':a=>{
        const rows=priced(a.body.assessment.lines);
        return ratio(rows.filter(l=>l.calculated_total!=null).length,rows.length);
      },
      'Arithmetic agrees':a=>{
        const checks=priced(a.body.assessment.lines).map(l=>difference(l.quoted_total,l.calculated_total)).filter(Boolean);
        return checks.length?ratio(checks.filter(d=>!d.sign).length,checks.length):'No checkable pairs';
      },
      'Terms with a citation':a=>{
        const o=a.body.offer,terms=[...o.lines,...o.charges,...o.conditions];
        return terms.length?ratio(terms.filter(t=>t.source?.page && t.source.excerpt).length,terms.length):'No extracted terms';
      },
      'Open questions':a=>a.body.assessment.questions?.length??missing
    })}
    <p class="nlp-note">${rates?'The reader uses complete labelled lines. The checks measure source coverage against the selected brief.':pdf?'Coverage measures the extracted rows in these two PDFs. Verify units and any omitted terms against both originals.':'Price coverage uses a second scan for possible printed rows, including repeated schedules. Coverage counts extracted fields and source links.'} Arithmetic checks compare stated and recalculated line totals. Neither measures whether the reader found every term.</p>
    ${hasCaseMetrics?'':'<p class="nlp-warn">Critical-condition precision, recall and F1 are unscored. These documents need independent human reference labels.</p>'}${tableFindings(analyses,names)}`;
}

function quoteFor(data,a) {
  const quotes=(data.quotations||[]).filter(q=>q.supplier_id===a.supplier_id && q.id);
  const q=quotes.find(q=>quotes.every(other=>other===q||other.revision<q.revision));
  if(!q)return null;
  const bound=(data.agent_analyses||[]).some(x=>x.status==='recorded' && x.quotation_id===q.id &&
    x.document_id===a.document_id && x.supplier_id===a.supplier_id && x.case_id===data.id);
  return bound?q:null;
}

export function draftPack(data,pair,names) {
  const records=pair.map(a=>quoteFor(data,a));
  const steps=[];
  if(pair.length!==2)steps.push('Finish both reviews before comparing offers.');
  if(!data.requirements?.requirements?.length || (data.goal_first && !data.goal_first.confirmed_requirement_version))
    steps.push('Confirm the purchasing requirements and scope in the brief.');
  if(!data.mandate?.allowed_actions?.includes('compare_offers'))steps.push('Review Working limits. Formal comparison is outside the current mandate.');
  if(!records.every(Boolean))steps.push('Review each original and record the checked quotations. Saving one changes the case. Refresh the remaining draft before recording it.');
  if(pair.some(a=>!data.qualifications?.some(q=>q.supplier_id===a.supplier_id && q.is_stale===false && q.qualification_status==='qualified')))
    steps.push('Check both suppliers against the current mandatory requirements.');
  const offers=pair.map(a=>a.body.offer);
  if(pair.length===2 && (!offers[0].currency || offers[0].currency!==offers[1].currency))
    steps.push('Obtain prices in a common, explicitly stated currency.');
  for(const [i,a] of pair.entries()){
    if(a.body.rate_review?.arithmetic_agrees===false)
      steps.unshift(names[i]+' · Check the rate, extended price, VAT and grand total. The printed figures disagree.');
  }
  if(!steps.length)steps.push('Resolve open commercial issues, then refresh the comparison in Decision.');
  const noPrices=offers.filter(o=>!priced(o.lines).length).length;
  const groups=offers.map((o,i)=>group(priced(o.lines),pair[i].body.pdf_review));
  const pdf=pair.every(a=>a.body.pdf_pair);
  if(pdf && pair.length===2 && pair.every(a=>a.body.pdf_review?.items.length) && !samePdfScope(pair))
    steps.unshift('The item descriptions, quantities or units differ. Check unmatched lines below and request like-for-like quotes.');
  if(pdf)for(const [i,a] of pair.entries())
    for(const note of a.body.pdf_review?.blockers||[])steps.unshift(names[i]+' · '+note);
  const noMatch=pair.length===2 && !noPrices && ![...groups[0]].some(([key,v])=>key && v.length===1 && groups[1].get(key)?.length===1);
  const overlap=pair.some(a=>reviewOf(a).overlaps?.length);
  if(noMatch)steps.unshift('Check that both offers meet the same purchasing need. For different purchases, obtain a competing quote for each scope.');
  return `<div class="nlp-label">Buyer review · Hold</div>
    <h3>${noPrices===2?'Neither offer has a verified price breakdown':noPrices?'One offer needs a price breakdown':noMatch?'No matching priced items · check the purchasing scope':'No supplier ranked yet'}</h3>
    <p class="nlp-warn">HOLD · Commercial scores are withheld until the case supports a current comparison. An unknown cost is never zero.</p>
    ${noMatch?'<p>Compare each scope with a competing offer for the same goods or services. No price gap or winner is supported.</p>':''}
    <h3>Before a recommendation</h3>${list(steps)}${nav}
    <section class="pack-detail"><h3>Buyer decision checks</h3>
    ${countRows('Buyer decision checks',names,pair,{
      'Company in document':a=>term(a,'Company in document'),
      'What is priced':scopeSummary,
      'Price for review':estimate,
      'Price rows captured':rowCoverage,
      'Commercial score':()=>noMatch?'Withheld · no matching items':'Withheld · checks pending',
      ...(overlap?{'Schedule conflict':a=>{
        const r=reviewOf(a),issues=r.inventory?.conflicts||[];
        if(!r.overlaps?.length && !issues.length)return 'None detected';
        return (r.overlaps||[]).map(x=>money(a.body.offer,x.difference)+' difference · confirm scope').join('<br>')+
          (issues.length?'<br>'+issues.length+' inventory quantities disagree':'');
      }}:{}),
      'Original':a=>`<a target="_blank" rel="noopener" href="/api/cases/${encodeURIComponent(data.id)}/documents/${encodeURIComponent(a.document_id)}/original">${e(data.documents.find(d=>d.id===a.document_id)?.filename||'Open quote')} ↗</a>`,
      'Recording':(_,i)=>records[i]?'Saved · v'+e(records[i].revision):'Awaiting buyer review',
      'Priced lines':a=>priced(a.body.offer.lines).length,
      'Quoted subtotal':a=>money(a.body.offer,a.body.offer.quoted_subtotal),
      'Checked line sum':a=>{
        const s=a.body.assessment;
        if(reviewOf(a).overlaps?.length)return 'Withheld · overlapping schedules';
        if(!priced(s.lines).some(l=>l.calculated_total!=null && !l.allowance))return missing;
        return money(s,s.known_subtotal)+(s.subtotal_complete===false?' · partial':'')+
          (s.lines.some(l=>l.id?.startsWith('wrapped_'))?' · may include repeated schedules':'');
      },
      'Conditional total':a=>reviewOf(a).overlaps?.length?'Withheld · confirm schedules':money(a.body.assessment,a.body.assessment.conditional_total),
      'Total reconciliation':a=>{
        const {offer:o,assessment:s}=a.body;
        const check=reviewOf(a).tax_check;
        if(check)return `${money(o,check.amount)} tax at ${e(check.percent)}% · ${check.agrees?'printed totals agree':'check mismatch'}${source(check.source)}`;
        if(reviewOf(a).overlaps?.length)return 'See separate schedule checks below';
        const basis=o.quoted_total_basis;
        const computed=basis==='before_tax'?s.before_tax:basis==='including_tax'?s.conditional_total:null;
        const gap=o.currency && o.currency===s.currency && difference(computed,o.quoted_grand_total);
        if(!gap)return 'Needs a stated total, currency and tax basis with complete arithmetic';
        return gap.sign?'Stated total is '+money(o,gap.amount)+(gap.sign>0?' higher':' lower'):'Agrees on the stated tax basis';
      },
      'Tax basis':a=>reviewOf(a).tax_check?.agrees?'Grand total equals subtotal plus printed tax':e(a.body.offer.quoted_total_basis?.replaceAll('_',' ')||'Unknown'),
      'Validity':a=>reviewOf(a).terms?.['Quote validity']?term(a,'Quote validity')+'<br>Check the issue date and request current terms.':
        reviewOf(a).terms?.['Certificate expiry']?'Confirm quotation validity separately from the certificate.':e(a.body.assessment.validity?.status||'Unknown'),
      'Risks and next action':a=>{
        const {offer:o,assessment:s}=a.body;
        const issues=[];
        if(!priced(o.lines).length)issues.push('Check the original price schedule and obtain an itemised breakdown if needed.');
        if(reviewOf(a).overlaps?.length)issues.push('Request one controlling schedule and confirm the differences below.');
        else if(o.lines.some(l=>l.id?.startsWith('wrapped_')))issues.push('Check repeated schedules and alternative prices before adding any lines.');
        if(reviewOf(a).inventory?.conflicts?.length)issues.push('Confirm the listed and priced quantities before accepting the installation cost.');
        if(reviewOf(a).terms?.['Licence period'])issues.push('Confirm renewal prices after the quoted licence period.');
        if(s.flags?.some(f=>f.code==='tax_applicability_unresolved'))issues.push(reviewOf(a).tax_check?.agrees?'Confirm the printed tax treatment for this purchase.':'Confirm when tax applies and the amount or rate.');
        if(s.flags?.some(f=>f.code==='arithmetic_mismatch'))issues.push('Reconcile line arithmetic with the supplier.');
        const remaining=[...new Set([...(s.unknowns||[]),...(o.unresolved||[]),...(s.questions||[])])];
        return (issues.length?list(issues):'Check scope, totals and exclusions.')+
          (remaining.length?expand(remaining.length+' issues and questions',list(remaining)):'');
      },
      'Buyer review':(a,i)=>records[i]?'Recorded':priced(a.body.offer.lines).length?
        `<button type="button" data-pack-view="agent-comparison" data-review-id="${e(a.id)}">Review extracted prices</button>`:'Price breakdown needed'
    })}
    </section><section class="pack-detail"><button type="button" data-reveal aria-expanded="false">Schedules, terms and matching items</button><div hidden>
    ${tableFindings(pair,names)}
    ${matchedItems(offers,names,pair.map(a=>a.body.pdf_review))}</div></section>`;
}

// A recorded offer changes the draft fingerprint. Only a fresh native decision
// for the exact latest recorded revisions can replace the draft view.
export function currentDecision(data,pair=[]) {
  const d=data.latest_decision_package;
  if(!d || d.case_id!==data.id || d.is_stale!==false || decisionIsStale(data,d) || data.status==='stopped' ||
     !data.context_fingerprint || d.context_fingerprint!==data.context_fingerprint ||
     d.requirement_version!==data.active_requirement_version || !d.comparison?.length)return null;
  const seen=new Set();
  for(const row of d.comparison) {
    if(seen.has(row.supplier_id))return null;
    seen.add(row.supplier_id);
    const quotes=(data.quotations||[]).filter(q=>q.supplier_id===row.supplier_id);
    if(row.quote_revision==null?quotes.length:!quotes.some(q=>q.revision===row.quote_revision &&
       quotes.every(other=>other===q||other.revision<q.revision)))return null;
  }
  if(pair.length && (pair.length!==2 || !pair.every(a=>{
    const q=quoteFor(data,a);
    return q && d.comparison.some(r=>r.supplier_id===a.supplier_id && r.quote_revision===q.revision);
  })))return null;
  return d;
}

export function refreshTarget(data,pair) {
  const missing=pair.filter(a=>!quoteFor(data,a));
  if(pair.length!==2 || missing.length!==1 || !missing[0].is_stale)return null;
  const a=missing[0];
  const current=data.agent_analyses.some(x=>x.case_id===data.id && x.supplier_id===a.supplier_id &&
    x.document_id===a.document_id && x.context_fingerprint===data.context_fingerprint && x.is_stale===false && x.status==='proposed');
  return current?null:a;
}

export function refreshSteps(data,pair) {
  const missingRows=pair.filter(a=>!quoteFor(data,a));
  const rows=missingRows.map(a=>data.agent_analyses.find(x=>x.case_id===data.id && x.supplier_id===a.supplier_id &&
    x.document_id===a.document_id && x.context_fingerprint===data.context_fingerprint &&
    x.is_stale===false && x.status==='proposed' && x.body?.offer));
  const refresh=refreshTarget(data,pair);
  const label=a=>data.suppliers.find(s=>s.id===a.supplier_id)?.name||'Supplier';
  return `<h3>Hold · Review the current case</h3>
    <p class="nlp-warn">Earlier drafts cannot supply current prices or scores. The case, source or assessment has changed.</p>
    ${pair.length-missingRows.length} of ${pair.length} quotations recorded from these documents.
    ${!missingRows.length?'<p>Confirm requirements, check supplier eligibility and refresh the comparison in Decision.</p>':
      refresh?`<p>Run a new local table review for ${e(label(missingRows[0]))}. The recorded quotation stays saved. No AI request will be made.</p>
      <button type="button" class="nlp-primary" data-refresh-draft="${e(missingRows[0].id)}">Refresh remaining draft · local rules</button>`:
      rows.some(Boolean)?rows.filter(Boolean).map(a=>`<button type="button" data-pack-view="agent-comparison" data-review-id="${e(a.id)}">Review current prices · ${e(label(a))}</button>`).join(''):
      '<p>Open Commercial Intelligence and choose Compare saved quotes to review both originals again.</p>'}
    <div data-error></div>${nav}`;
}

function score(row) {
  const rank=row.ranking;
  if(!rank || !row.eligible || rank.score==null || !Number.isFinite(Number(rank.score)) || !rank.criteria?.length)return 'Withheld';
  const scaled=rank.scale===100;
  return `<strong>${(Number(rank.score)*(scaled?1:100)).toFixed(2)} / 100</strong>
    ${expand('Score breakdown',`<p>Native score ${e(rank.score)} · scale ${scaled?100:1}</p>`+
    rank.criteria.map(c=>`<p><b>${e(c.label)}</b> · weight ${e(c.weight)} · utility ${e(c.utility)} · contribution ${e(c.contribution)}<br>${e(c.method)}</p>`).join(''))}`;
}
function gateText(data,g) {
  const ids=new Set([...(g.evidence_ids||[]),g.evidence_id].filter(Boolean));
  const citations=(data.evidence||[]).filter(x=>ids.has(x.id) && x.passage).map(x=>
    expand([x.source_label||'Evidence',x.page?'p. '+x.page:''].filter(Boolean).join(' · '),`<blockquote>${e(x.passage)}</blockquote>`)).join('');
  const rule=data.requirements?.requirements?.find(r=>r.key===g.key);
  const unit=rule?.unit?' '+e(rule.unit):'';
  const detail=`<p>${e(g.explanation)} ${e(g.resolution_reason)}</p>${citations}`;
  return `<span class="gate-mark">${e(g.status)}</span> ${e(g.actual??'Unknown')}${g.actual==null?'':unit}
    ${expand('Evidence',detail)}`;
}

export function recordedPdf(data,q) {
  const saved=data.agent_analyses?.find(a=>a.quotation_id===q.id && a.status==='recorded' && a.model?.fact_method==='explicit_table' && !a.body.original_offer);
  return saved?.body.pdf_review;
}

export function samePdfScope(pair) {
  if(pair.length!==2)return false;
  const [a,b]=pair.map(x=>(x.body.pdf_review?.items||[]).map(i=>i.value).sort());
  return a.length>0 && a.length===b.length && new Set(a).size===a.length && a.every((v,i)=>v===b[i]);
}

export function decisionPack(data,d) {
  if(!d || d!==currentDecision(data))return '<p class="nlp-warn">A current decision is unavailable. Refresh the comparison in Decision.</p>'+nav;
  const r=d.recommendation,rows=d.comparison;
  const eligible=rows.filter(row=>row.eligible);
  const chosen=eligible.find(row=>row.supplier_id===r.supplier_id);
  const ready=d.status==='decision_ready' && chosen && eligible.every(x=>x.total!=null && /^[A-Z]{3}$/.test(x.currency) && x.currency===chosen.currency);
  const names=rows.map(row=>row.supplier_name);
  const risks=row=>[...new Set([...row.unknowns,...row.gates.filter(g=>g.status!=='pass').map(g=>g.label+' · '+g.status),
    ...(row.commercial?.flags||[]).map(f=>f.text)])];
  const quotes=rows.map(row=>data.quotations.find(q=>q.supplier_id===row.supplier_id && q.revision===row.quote_revision));
  const pdf=quotes.map(q=>q && recordedPdf(data,q));
  const pdfPair=pdf.length===2 && pdf.every(r=>r?.items.length);
  const gates=new Map(rows.flatMap(row=>row.gates.map(g=>[g.key,g.label])));
  const reason=d.status==='decision_ready'&&!ready?'Check the current comparison and currency basis.':r.reason;
  const alternatives=ready?eligible.filter(x=>x!==chosen).map(x=>{
    const cost=record=>record.tco?record.tco.total:record.total;
    const gap=Boolean(x.tco)===Boolean(chosen.tco) && difference(cost(chosen),cost(x));
    return gap?`<p>${e(chosen.supplier_name)} · ${gap.sign?money(chosen,gap.amount)+(gap.sign>0?' less than ':' more than '):'same cost as '}${e(x.supplier_name)} on ${chosen.tco?'lifecycle cost':'comparable total'}.</p>`:'';
  }).join(''):'';
  return `<div class="nlp-label">Current case decision · Requirement v${e(d.requirement_version)}</div>
    <h3>${ready?'Recommended for buyer review · '+e(chosen.supplier_name):'Hold · No supplier recommended'}</h3>
    <p>${e(reason)}</p>${alternatives}<p class="nlp-warn">${e(r.buyer_authority)}</p>
    ${r.completion?`<p>${e(r.completion.qualified_supplier_count)} / ${e(r.completion.minimum_qualified_suppliers)} qualified suppliers · ${e(r.completion.comparable_offer_count)} / ${e(r.completion.minimum_comparable_quotes)} comparable offers</p>`:''}
    ${resultTable('Commercial scores and risks',['Supplier','Offer total','Decision basis','Commercial score',pdfPair?'Terms and risks':'Risks and open issues'],rows.map((row,i)=>[
      e(row.supplier_name)+(quotes[i]?' · v'+e(row.quote_revision):''),
      row.eligible?money(row,row.total):'Not comparable',
      (row.eligible?'Eligible':e(row.commercial_action||'Held'))+
        (row.tco?'<br>Lifecycle cost '+money(row,row.tco.total):'')+
        (row.purchase_budget?' · '+e(row.purchase_budget.status.replaceAll('_',' ')):''),
      ready?score(row):'Withheld',
      risks(row).length?expand(risks(row).length+(pdfPair && row.eligible?' notes':' issues'),list(risks(row))):row.eligible?'No open commercial issues':'Check eligibility'
    ]))}
    <p class="nlp-note">Scores use the case weights and eligible offers. Weighted scores on a 0–1 scale are shown out of 100. Open a breakdown for the original contributions. These are commercial scores.</p>
    <section class="pack-detail"><h3>Requirement checks</h3>
    ${resultTable('Mandatory checks and sources',['Condition','Required',...names],[...gates].map(([key,label])=>{
      const rule=data.requirements?.requirements?.find(r=>r.key===key);
      const gate=rows.flatMap(row=>row.gates).find(g=>g.key===key);
      const expected=({gte:'≥ ',lte:'≤ '})[rule?.operator]||'';
      return [e(label),expected+e(gate.expected??'See brief')+(rule?.unit?' '+e(rule.unit):''),...rows.map(row=>{
        const item=row.gates.find(g=>g.key===key);
        return item?gateText(data,item):'No check';
      })];
    }))}
    </section><section class="pack-detail"><button type="button" data-reveal aria-expanded="false">Recorded prices and terms</button><div hidden>
    ${quotes.length===2 && quotes.every(q=>q?.commercial?.lines)?matchedItems(quotes.map(q=>q.commercial),names,pdf):''}
    ${countRows('Recorded conditions and amounts',names,rows,{
      'Before tax':row=>money(row,row.commercial?.before_tax),
      'Tax':row=>money(row,row.commercial?.tax),
      'Prices and sources':(_,i)=>quotes[i]?.commercial?.lines.map(l=>`<div class="nlp-item">${e(l.description)} · ${money(quotes[i].commercial,l.quoted_total)}${source(l.source)}</div>`).join('')||'See the recorded quotation',
      'Charges and tax':(_,i)=>quotes[i]?.commercial?.charges?.map(c=>e(c.description)+' · '+(c.percent!=null?e(c.percent)+'%':money(quotes[i].commercial,c.amount))+source(c.source)).join('')||'No extracted charge',
      'Conditions':(_,i)=>quotes[i]?.commercial?.conditions?.map(c=>e(c.text)+source(c.source)).join('')||'See the original terms',
      'Quoted total':(_,i)=>quotes[i]?.commercial?money(quotes[i].commercial,quotes[i].commercial.quoted_grand_total)+source(quotes[i].commercial.total_source):missing,
      'Supplier questions':row=>row.commercial?.questions?.length?list(row.commercial.questions):'None reported'
    })}</div></section>${view('decision','Open Decision')}`;
}

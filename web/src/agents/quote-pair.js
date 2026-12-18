import {escapeHtml as e} from '../comparisons/table.js';
import {caseMetrics,coverage,currentDecision,draftPack,matchedItems,money,source,priceReport,tradeReport} from './recommendation-pack.js';
import {resultTable} from './nlp-results.js';
import {quoteOverview} from './condition-review.js';
import {compareTerms,comparisonTable,recommendationStatus} from './quote-terms.js';
import {capabilityOf} from './roles.js';

export const nlpButton = stage=>`<button type="button" class="text-button" data-nlp-results="${stage}">NLP Evaluation</button>`;
const invalid = message=>{throw Error(message);};
const unknown='<span class="nlp-missing">Unknown</span>';
const text=v=>v==null||v===''?unknown:e(v);
const selected=data=>(data.goal_first?.input_manifest?.documents||[]).filter(d=>d.included);
export function savedDocuments(data) {
  return (data?.documents||[]).filter(d=>d.supplier_id && d.extraction_status==='extracted' &&
    (!data.goal_first || selected(data).some(x=>x.id===d.id && x.sha256===d.sha256)));
}
export function quoteControls(data,allowTaskFiles=false) {
  const active=!data || (data.status!=='stopped' && data.goal_first?.permissions?.can_operate!==false);
  const saved=active && savedDocuments(data).length>=2;
  return `<div class="quote-chat-tools">
    ${active?`<label class="quote-attach">＋ Attach quotes<input name="files" type="file" multiple data-quote-files ${allowTaskFiles?'data-task-files':''} aria-label="Attach two quotes" title="Saved before AI review · choose two documents, up to 25 MB each" accept=".pdf,.docx,.xlsx,.csv,.txt,.md,.json,.png,.jpg,.jpeg"></label>
    <button type="button" data-quote-clear hidden>Clear files</button>
    <button type="button" data-quote-compare hidden>Compare quotes →</button>
    ${saved?'<button type="button" data-quote-saved>Compare saved quotes</button>':''}`:''}
    ${nlpButton('comparison')}
    <div data-agent-files aria-live="polite"></div></div>`;
}

export function assertReady(data) {
  const g=data.goal_first;
  if (data.status==='stopped' || g?.permissions?.can_operate===false) invalid('This case is read-only.');
  if (g && (g.control_state!=='active'||g.input_state!=='ready')) invalid('Finish selecting documents and resume this case before starting another comparison.');
}

export async function validateFiles(files) {
  if(files.length!==2) invalid('Select two different quotations, one per supplier.');
  if(files.some(f=>!f.size || f.size>25*1024*1024)) invalid('Choose two nonempty documents of up to 25 MB each.');
  const hash=async file=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer())),n=>n.toString(16).padStart(2,'0')).join('');
  if(await hash(files[0])===await hash(files[1])) invalid('These files have identical content. Select the other supplier’s quote.');
}

// Both suppliers must be resolved before either upload changes the case to awaiting_inputs.
export async function savePair(api,data,files,owners,key,guard) {
  assertReady(data);
  if(files.length!==2 || owners.length!==2) invalid('Choose two documents and confirm both suppliers.');
  const previous=selected(data);
  const manifest=data.goal_first?.input_manifest;
  const skipped=(manifest?.documents||[]).filter(d=>!d.included);
  const failed=manifest?.failed_uploads||[];
  if(previous.length+skipped.length>6) invalid('This case already has more than six document entries. Use a separate case to retain the existing selection.');
  const ids=[];
  for(const owner of owners) {
    guard();
    ids.push(owner.id || (await api.addSupplier(data.id,{name:owner.name})).id);
  }
  if(!ids[0] || !ids[1] || ids[0]===ids[1]) invalid('Choose two distinct suppliers. Use the single-offer review for a revision.');
  const pair=[];
  for(const [i,file] of files.entries()) {
    guard();
    const doc=await api.uploadDocument(data.id,file,{agent:'comparison',supplier_id:ids[i],request_key:key+'-file-'+i});
    if(doc.supplier_id!==ids[i] || doc.extraction_status!=='extracted') invalid(file.name+' could not be read. Check the saved documents in this case. No review started.');
    pair.push(doc);
  }
  guard();
  const fresh=await api.getCase(data.id);
  const g=fresh.goal_first;
  if(data.goal_first && (!g || g.input_version!==data.goal_first.input_version+2 || g.draft_version!==data.goal_first.draft_version ||
      g.input_state!=='awaiting_inputs'||g.control_state!=='active')) invalid('Case inputs changed. Review the saved selection before continuing.');
  return {fresh,pair,documents:[...previous,...pair],skipped,failed};
}

export function checkPair(data,pair) {
  assertReady(data);
  const docs=savedDocuments(data);
  if(pair.length!==2 || pair[0].supplier_id===pair[1].supplier_id || pair[0].sha256===pair[1].sha256 ||
      !pair.every(d=>docs.some(x=>x.id===d.id && x.supplier_id===d.supplier_id && x.sha256===d.sha256)))
    invalid('Choose two distinct, current documents from different suppliers.');
}

export async function reviewPair(api,plan,method,guard,progress) {
  const {fresh,pair,documents,key,instruction,skipped=[],failed=[]}=plan;
  const id=fresh.id,g=fresh.goal_first;
  if(pair.length!==2) invalid('Select exactly two quotes.');
  if(!['deterministic','ai'].includes(method)) invalid('Choose the review method.');
  if(g && documents) {
    guard();
    await api.finalizeGoalInputs(id,{request_key:key+'-inputs',expected_draft_version:g.draft_version,
      expected_input_version:g.input_version,document_ids:[...documents,...skipped].map(d=>d.id),
      ...(skipped.length||failed.length?{skipped_document_ids:skipped.map(d=>d.id),failed_uploads:failed,continue_without_failed:true}:{})});
  }
  let basis;
  for(const [i,doc] of pair.entries()) {
    guard();
    const current=await api.getCase(id);
    checkPair(current,pair);
    if(g && (current.goal_first?.draft_version!==g.draft_version ||
       current.goal_first.input_version!==g.input_version+(documents?1:0))) invalid('The selected inputs changed. Review the current case.');
    if(i && basis!==current.context_fingerprint) invalid('The case changed after the first review. Check the saved results.');
    basis=current.context_fingerprint;
    guard();
    progress(`Reviewing ${i+1} of 2 · ${doc.filename}`);
    await api.analyseAgent(id,'comparison',{supplier_id:doc.supplier_id,document_id:doc.id,instruction,method,request_key:key+'-'+i});
  }
}

// A shared request prefix joins this pair only. Never combine unrelated reviews by date.
export function latestPair(data) {
  const rows=(data?.agent_analyses||[]).filter(a=>capabilityOf(a)==='comparison' && /^pair-[a-f0-9-]{36}-[01]$/.test(a.request_key));
  if(!rows.length) return [];
  const prefix=rows[0].request_key.slice(0,-1);
  return ['0','1'].map(n=>rows.find(a=>a.request_key===prefix+n)).filter(Boolean);
}

export function quoteReply(data) {
  const pair=latestPair(data);
  if(!pair.length)return data.latest_decision_package?'<button type="button" class="button button-secondary" data-quote-open="decision">Recommendation pack →</button>':'';
  const heading=pair.length<2?'One review saved · comparison incomplete':currentDecision(data,pair)?'Current case decision available':pair.some(a=>a.is_stale)?'Earlier comparison · case changed':'Two quotes reviewed';
  return `<div class="quote-chat-reply"><strong>${heading}</strong>
    <span>${pair.map(a=>e(data.suppliers.find(s=>s.id===a.supplier_id)?.name||'Supplier')).join(' · ')}</span>
    <button type="button" data-quote-open="pack">Recommendation pack →</button>
    <button type="button" data-quote-open="review">Compare offers</button></div>`;
}

const itemList=(items,render,empty='Unknown')=>items?.length?items.map(x=>`<div class="nlp-item">${render(x)}</div>`).join(''):`<span class="nlp-missing">${empty}</span>`;

function commercialRows(a) {
  const {offer:o,assessment:s,source_reading_notice:notice,visual_review:visual}=a.body;
  const priced=s.lines.some(line=>line.calculated_total!=null && line.rate_basis!=='component'&&!line.allowance);
  const cost=v=>money(s,v);
  const issues=[...new Set([notice,visual?.notice,...(s.unknowns||[]),...(a.status==='recorded' && a.body.pdf_review && Array.isArray(s.unknowns)?[]:o.unresolved||[])].filter(Boolean))];
  return {
    'Review status':`<b>${e(s.commercial_action==='APPROVE'?'Buyer review required':s.commercial_action||'HOLD')}</b> · ${e(a.status==='recorded'?'Recorded':'Draft')}`,
    'Company in document':o.supplier_name?text(o.supplier_name):s.table_review?.terms?.['Company in document']?.map(t=>e(t.excerpt)+source(t)).join('<br>')||unknown,
    'Currency':text(o.currency)+source(o.currency_source),
    'Extracted total':cost(o.quoted_grand_total)+source(o.total_source),
    'Tax basis':text(o.quoted_total_basis?.replaceAll('_',' ')),
    'Quoted subtotal':cost(o.quoted_subtotal),
    'Line arithmetic · check for repeated schedules':s.table_review?.overlaps?.length?'Withheld · overlapping schedules. See Recommendation pack.':(priced?cost(s.known_subtotal):unknown)+(s.subtotal_complete===false?' · incomplete':''),
    'Category totals':itemList(Object.entries(s.category_totals||{}),([category,total])=>e(category)+' · '+cost(total),'No category totals'),
    'Fees, discounts & tax':itemList(s.charges,c=>`${e(c.kind)} · ${e(c.description)}<br>${c.percent!=null?e(c.percent)+'% · '+text(c.base)+' · '+text(c.base_status):cost(c.amount)} → ${cost(c.calculated_amount)}${source(c.source)}`,'No charges extracted'),
    'Before tax':cost(s.before_tax),'Tax':cost(s.tax),'Conditional total':cost(s.conditional_total),
    'Validity':text(s.validity?.status)+' '+e(s.validity?.effective_valid_until)+' '+e(s.validity?.reason),
    'Items & arithmetic':itemList(s.lines,l=>`<b>${e(l.description)}</b> · ${e(l.category)} · ${e(l.rate_basis?.replaceAll('_',' '))}${l.parent_id?' · Included in '+e(l.parent_id):''}<br>Quantity ${text(l.quantity)} ${e(l.unit)} · Rate ${cost(l.unit_rate)}${l.duration!=null?' · Duration '+e(l.duration):''}<br>${e(l.formula||l.state)} → ${cost(l.calculated_total)} · Quoted ${cost(l.quoted_total)}${l.allowance?' · Allowance':''}${source(l.source)}`,'No priced lines extracted'),
    'Terms & exclusions':itemList(o.conditions,c=>`<b>${e(c.kind)}</b> · ${e(c.text)} ${e(c.trigger)}${source(c.source)}`,'No terms extracted'),
    'Open issues':itemList(issues,e,'None reported'),
    'Flags':itemList(s.flags,f=>`${e(f.severity)} · ${e(f.text)}${source(f.source)}`,'None reported'),
    'Questions':itemList(s.questions,e,'None reported'),
    'Benchmark':text(s.benchmark_status)+itemList(s.benchmarks,b=>`${e(b.line_id)} · ${cost(b.quoted_rate)} vs ${cost(b.benchmark_rate)} · ${e(b.difference_percent)}% · ${e(b.outcome)}`,''),
    'Buyer assumptions':o.buyer_assumptions?e([o.buyer_assumptions.currency,o.buyer_assumptions.delivery_date,o.buyer_assumptions.note].filter(Boolean).join(' · ')):'None entered'
  };
}

function languageRows(a) {
  const {offer:o,assessment:s}=a.body, m=a.model||{};
  return {
    'Reader':a.body.pdf_review?'Local PDF · price columns':a.body.rate_review?'Local rate and service extraction':m.provider==='deterministic_table_extraction'?'Local table rules':e(m.display_name||m.model_id||m.model||m.provider||'Unreported'),
    ...a.body.pdf_review?{'Method':'Header matching and exact decimal checks',
      'Item evidence':a.body.pdf_review.items.map(item=>'<div class="nlp-item">'+e(item.value)+source(item.source)+'</div>').join('')||unknown,
      'Review needed':a.body.pdf_review.blockers.map(e).join('<br>')||'No reader flags'}:a.body.rate_review?{'Method':'Automatic · complete labelled lines',
      'Supplier evidence':Object.entries(a.body.rate_review.facts).map(([k,f])=>`<div class="nlp-item">${e(k)} · ${e(f.value)}${source(f.source)}</div>`).join('')}:{'Method':e([m.fact_method,m.prompt_version].filter(Boolean).join(' · ')||'Unreported')},
    'Company in document':o.supplier_name?text(o.supplier_name):s.table_review?.terms?.['Company in document']?.map(t=>e(t.excerpt)+source(t)).join('<br>')||unknown,
    'Currency':text(o.currency)+source(o.currency_source),
    'Extracted total':money(o,o.quoted_grand_total)+source(o.total_source),
    'Terms found':`${o.lines.length} lines · ${o.charges.length} charges · ${o.conditions.length} conditions`,
    'Open questions':text(s.questions?.length),
    'Prices & quantities':itemList(o.lines,l=>`${e(l.description)} · ${text(l.quantity)} ${e(l.unit)} · ${text(l.unit_rate)} ${e(o.currency)}${source(l.source)}`),
    'Charge wording':itemList(o.charges,c=>`${e(c.description)} · ${c.percent!=null?e(c.percent)+'%':text(c.amount)}${source(c.source)}`),
    'Conditions & triggers':itemList(o.conditions,c=>`${e(c.kind)} · ${e(c.text)}${c.trigger?' · Trigger '+e(c.trigger):''}${source(c.source)}`),
    'Source-linked questions':itemList(o.observations,x=>e(x.dimension)+' · '+e(x.question)+source(x.source)+(x.supporting_sources||[]).map(source).join(''),'None reported'),
    'Unresolved wording':itemList(o.unresolved,e,'None reported')
  };
}

// An index into the original wording. Never use these matches as offer fields or prices.
const topics=[
  ['Total',/\b(?:grand total|total payable|amount due|total including|total incl|total amount)\b|^\s*total\b/i],
  ['Delivery & freight',/\b(?:delivery|deliver|freight|shipping|transport|lead time|dispatch|incoterms?)\b/i],
  ['Payment',/\b(?:payment|payable|advance|deposit|upfront|due on|net \d+)\b/i],
  ['Tax & discounts',/\b(?:tax|vat|discount|rebate|surcharge)\b/i],
  ['Warranty & support',/\b(?:warranty|guarantee|support|maintenance)\b/i],
  ['Validity',/\b(?:validity|valid|expires?|expiry)\b/i],
  ['Specifications',/\b(?:dimensions?|height|width|weight|capacity|payload|reach|specifications?|materials?|model)\b/i],
  ['Scope & exceptions',/\b(?:included?|excludes?|excluded|exclusion|optional|subject to|cancellation|unless)\b/i],
  ['Price & quantity',/\b(?:quantity|qty|rate|price|subtotal|cost|charges?|fees?|minimum order)\b/i],
];
function sourceTopics(originals,columns,compact=false) {
  const groups=originals.map(doc=>{
    const buckets=topics.map(()=>[]);
    for(const page of doc.pages) {
      for(const line of (page.text||'').split(/\r?\n/)){
        topics.forEach(([,pattern],i)=>{
          if(pattern.test(line))buckets[i].push(`<span class="nlp-page">p. ${e(page.page)}</span> ${e(line)}`);
        });
      }
    }
    return buckets;
  });
  const rows=topics.flatMap(([name],i)=>groups.some(g=>g[i].length)?
    [[name,...groups.map(g=>{
      const items=itemList(g[i],line=>line,'No matching line');
      return compact && g[i].length?`<button type="button" data-reveal aria-expanded="false">${g[i].length} matching line${g[i].length===1?'':'s'}</button><div hidden>${items}</div>`:items;
    })]]:[]);
  if(!rows.length)return '';
  return `<h3>Source wording by topic</h3>
    <p class="nlp-note">Local English keyword matches. Check the full text for conditions and surrounding lines. Matches never enter the calculations.</p>
    ${resultTable('Source wording by topic',['Topic',...columns],rows)}`;
}

function pageCount(pages){
  const scans=pages.filter(p=>p.reading?.method==='local_ocr').length;
  return pages.length+(pages.length===1?' page':' pages')+(scans?' · '+scans+' OCR':'');
}

// The dialog reuses the same pair object only after the server rechecks its version.
const readings=new WeakMap();
function termView(verified,pair,originals,comparison){
  if(!verified?.pack_version || verified.pair!==pair || pair.length!==2 || originals.length!==2 ||
     !pair.every(a=>a.status==='proposed' && a.body.pdf_review))return null;
  const hit=readings.get(verified);
  if(hit?.originals===originals && hit.pair===pair && hit.version===verified.pack_version)return hit.view;
  const view=compareTerms(pair,originals,comparison);
  readings.set(verified,{version:verified.pack_version,pair,originals,view});
  return view;
}

export function quoteReport(data,analyses,language=false,originals=[],pack=false,comparison=null,tab=null,verified=null) {
  tab=tab||(language?'language':pack?'pack':'review');
  if(!analyses.length)return '<p>No paired reviews in this case yet. Attach two quotes in chat or open the saved quotation tests.</p>';
  if(analyses.some(a=>a.is_stale!==false || !a.body?.offer || !a.body?.assessment || a.case_id!==data.id))
    return '<p class="nlp-warn">The review is incomplete or no longer current. Check the documents and run a fresh review before comparing figures.</p>';
  const docs=analyses.map(a=>data.documents.find(d=>d.id===a.document_id && d.supplier_id===a.supplier_id));
  if(docs.some(d=>!d))return '<p class="nlp-warn">A source document is unavailable.</p>';
  try {
    if(docs.length===2)checkPair(data,docs);
    else if(docs.length!==1||!savedDocuments(data).includes(docs[0]))invalid('Check the current document selection.');
  } catch(error){return `<p>${e(error.message)}</p>`;}
  const columns=analyses.map(a=>data.suppliers.find(s=>s.id===a.supplier_id)?.name||'Supplier');
  if(originals.length && (originals.length!==docs.length || docs.some((doc,i)=>{
    const file=originals[i];
    return file?.id!==doc.id || file.sha256!==doc.sha256 || file.supplier_id!==doc.supplier_id;
  })))return '<p class="nlp-warn">Source changed. Reopen the comparison.</p>';
  const view=termView(verified,analyses,originals,comparison);
  const status=recommendationStatus(view);
  if(tab==='dashboard')return status+comparisonTable(view,columns,originals,data.id)+quoteOverview(analyses,originals,verified);
  const callout=!view?'':tab==='pack'?status:tab==='review'||tab==='evidence'?
    '<div class="term-jump">'+status+'<button type="button" data-report="dashboard">Compare terms →</button></div>':'';
  const files=tab==='evidence'?`<h3>Original documents</h3>
    <div class="pack-docs">${docs.map((d,i)=>{
      const pages=originals[i]?.pages;
      const meta=pages?pageCount(pages):'';
      return `<article><div class="source-title"><strong>${e(columns[i])}</strong><span class="nlp-page">${meta}</span></div>
        <a target="_blank" rel="noopener" href="/api/cases/${encodeURIComponent(data.id)}/documents/${encodeURIComponent(d.id)}/original">${e(d.filename)} ↗</a>
        ${pages?`<button type="button" data-reveal aria-expanded="false">Read source text</button><div hidden>${pages.map(p=>`<b>Page ${e(p.page)}</b><blockquote>${e(p.text||'No readable text on this page.')}</blockquote>`).join('')}</div>`:''}</article>`;
    }).join('')}</div>`:'';
  const topics=tab==='evidence'?sourceTopics(originals,columns,true):'';
  if(comparison?.basis==='quoted_balance' && analyses.length===2 && originals.length===2 &&
      analyses.every(a=>a.body.trade_review && a.status==='proposed' && a.body.pdf_review)){
    return callout+files+tradeReport(analyses,columns,originals,comparison,tab,view)+topics;
  }
  if(comparison?.basis==='quoted_total' && analyses.length===2 && originals.length===2 &&
      analyses.every(a=>a.body.price_review && a.status==='proposed' && a.body.pdf_review)){
    return callout+files+priceReport(analyses,columns,originals,comparison,tab,view)+topics;
  }
  if(tab==='evidence')return files+topics;
  if(pack)return draftPack(data,analyses,columns);
  const rows=analyses.map((a,i)=>{
    const row=language?languageRows(a):commercialRows(a);
    if(a.body.pdf_review?.items.length){
      const name=columns[i].trim().toLowerCase();
      for(const page of originals[i]?.pages||[]){
        const excerpt=page.text.split('\n').find(line=>/^(?:supplier|vendor|issued by|seller)\s*[:|]/i.test(line) &&
          line.replace(/^[^:|]+[:|]/,'').trim().toLowerCase()===name);
        if(excerpt){
          row['Company in document']=e(columns[i])+source({page:page.page,excerpt});
          break;
        }
      }
    }
    return row;
  });
  const needsText=analyses.some(a=>!a.body.offer.lines.some(l=>l.unit_rate!=null || l.quoted_total!=null));
  const warning=analyses.length!==2?'Only one result is available. The comparison is incomplete.':
    needsText?'At least one file has no priced lines the reader can verify. Check the originals or use a permitted AI review for prose.':
    analyses[0].body.offer.currency!==analyses[1].body.offer.currency?'Currencies differ. No conversion or ranking has been applied.':
    analyses.some(a=>a.body.assessment.commercial_action==='HOLD')?'HOLD · Resolve open terms and check the originals before ranking.':'Review both originals. The case decision applies confirmed requirements and supplier eligibility separately.';
  return `<div class="nlp-label">${language?'These quotes · extraction details':'Side-by-side review · buyer decides'}</div>
    <p class="nlp-warn">${e(warning)}</p>
    ${language?caseMetrics(analyses,columns,originals)+coverage(analyses,columns,originals,analyses.length===2 && originals.length===2):matchedItems(analyses.map(a=>a.body.offer),columns,analyses.map(a=>a.body.pdf_review))}
    <h3>${language?'Reader output':'Commercial checks'}</h3>
    ${resultTable('Offer evidence',['Check',...columns],[
      ...Object.keys(rows[0]).map(label=>[label,...rows.map(r=>r[label])])
    ])}`;
}

import saved from './nlp-saved-tests.js';
import {escapeHtml as e} from '../comparisons/table.js';

const methods = {bm25:'BM25',hybrid:'Hybrid',hybrid_tinybert:'Hybrid + TinyBERT',hybrid_minilm:'Hybrid + MiniLM'};
const fields = {unit_price:'Unit price (AED)', delivery_charge:'Freight (AED)', lead_time_days:'Lead time (days)', minimum_order_quantity:'Minimum order (units)'};
const value = v=>v == null ? '<span class="nlp-missing">Unknown</span>' : e(v);
const percent = n=>Number((n*100).toFixed(1))+'%';
const note = text=>`<p class="nlp-note">${e(text)}</p>`;
export function resultTable(caption, columns, rows, expansions=[]) {
  return `<table class="nlp-table" data-ledger="${e(caption)}"><caption>${e(caption)}</caption><thead><tr>${columns.map(s=>`<th scope="col">${e(s)}</th>`).join('')}</tr></thead><tbody>${rows.map(([label,...cells],i)=>`<tr><th scope="row">${label}</th>${cells.map(s=>`<td>${s}</td>`).join('')}</tr>${expansions[i]?`<tr hidden><td colspan="${columns.length}">${expansions[i]}</td></tr>`:''}`).join('')}</tbody></table>`;
}

function followUp(kind) {
  const search=kind==='search';
  return `<section class="nlp-follow-up"><div class="nlp-label">After submission · 15 December 2026</div>
    <h4>${search?'Search on public data':'AI quotation test on 16 excerpts'}</h4>
    ${resultTable('Follow-up results',search?['What counted as a hit','Hybrid','Hybrid + TinyBERT']:['Outcome','Excerpts'],
      saved.followUp[kind].map(row=>row.map(e)))}
    ${note(search?'Product and supplier hits use different criteria. These results cannot establish supplier qualification.':
      'Eight adapted public excerpts and eight edited versions. Keeping every required term measures the whole excerpt. Field F1 counts individual values.')}
    ${note('Reported on ANLP Presentation slide 12 · SHA-256 '+saved.followUp.sourceHash.slice(0,16))}</section>`;
}

const fieldCount=saved.examples.reduce((n,q)=>n+Object.keys(q.expected).length,0);
const exact=row=>Math.round(row.field_accuracy*fieldCount)+' / '+fieldCount;
const fieldF1=r=>2*r.tp/(2*r.tp+r.fp+r.fn);
const quoteArms=[saved.quotes.direct,saved.quotes.evidence_constrained];
const testLink=(tab,label)=>'<button type="button" data-report="'+tab+'">'+label+' →</button>';

function searchRows(){
  return Object.entries(methods).map(([id,title])=>{
    const scores=saved.search[id];
    const count=saved.queries.filter(q=>q.rankings[id].slice(0,3).includes(q.relevant[0])).length;
    return [title,`<strong>${count} / ${saved.queries.length}</strong>`,scores.document_recall_at_3.toFixed(4),scores.binary_ndcg_at_3.toFixed(4),scores.mrr.toFixed(4)];
  });
}

function fieldComparison(extra=false){
  const measures=extra?[
    ['Unknowns preserved',r=>r.correct_nulls+' / '+r.null_reference_slots],
    ['Values filled in unknown fields',r=>r.unsupported_values_in_null_slots],
    ['Correct / extra / missed',r=>[r.tp,r.fp,r.fn].join(' / ')],
    ['Values flagged by AI review',r=>r.ai_unsupported_non_null_values],
  ]:[
    ['Field accuracy',r=>exact(r)+' · '+percent(r.field_accuracy)],
    ['Precision',r=>percent(r.precision)],
    ['Recall',r=>percent(r.recall)],
    ['Field F1',r=>'<strong>'+percent(fieldF1(r))+'</strong>'],
  ];
  return resultTable(extra?'Field audit':'Quote extraction metrics',['Measure','Direct rules','Constrained rules'],
    measures.map(([label,fn])=>[label,...quoteArms.map(fn)]));
}

function evidenceDetails(){
  const x=saved.execution;
  const gain=saved.search.hybrid.document_recall_at_3-saved.search.bm25.document_recall_at_3;
  return `<section class="nlp-audit"><div class="nlp-columns">
      <section><h4>Field errors and missing values</h4>${fieldComparison(true)}
      ${note('AI review was unblinded. A flagged value can match a disputed reference. The original labels and results are preserved.')}</section>
      <section><h4>Execution and sources · one CPU run</h4>
        <p>${x.rankings} rankings · ${x.differences} paired differences · ${x.encoder_texts} texts encoded · ${x.reranker_pairs} reranker pairs · ${x.rule_outputs} rule outputs</p>
        <p>${x.seconds.toFixed(4)} s elapsed · ${x.calls} external model calls · ${x.downloads} downloads · ${x.blocked} blocked attempts. Local costs were unmeasured.</p>
        <p>Hybrid vs BM25 · ${gain>0?'+':''}${gain.toFixed(2)} mean Recall@3. AI review covered ${x.relevance} relevance judgments and ${x.quotation} field predictions.</p>
        <p class="nlp-label">Source ${e(saved.assessedCommit.slice(0,12))} · Result ${e(saved.resultHash.slice(0,16))}</p>
      </section></div></section>`;
}

// The case slot is filled only by the authorized search or verified quote read.
// The archived study never supplies a default score for a current case.
export function evaluationDashboard(research,hasRun=false,inPack=false){
  const live=`<div class="nlp-dashboard">
    <section class="nlp-live"><div class="nlp-section-title"><h3>${research?'Supplier search':'Quote comparison'} · Case results</h3>
      ${hasRun && !research?'<button type="button" data-report="language">Case metrics →</button>':
        '<span class="nlp-label">'+(hasRun?'Selected run':'No run selected')+'</span>'}</div>
      <div class="nlp-result" aria-live="polite"></div></section>`;
  if(inPack)return live+'</div>';
  return live+`<section class="nlp-submission">
      <div class="nlp-section-title"><h3>Submitted study</h3><span class="nlp-label">10 Dec 2026 · Applied Natural Language Processing</span></div>
      <p class="nlp-boundary">Synthetic examples with author-written labels. These scores apply only to the study data.</p>
      <div class="nlp-columns">
        <section><div class="nlp-section-title"><h4>Document retrieval</h4>${testLink('search','Search tests')}</div>
          ${resultTable('Document retrieval metrics',['Method','Top 3','Recall@3','nDCG@3','MRR'],searchRows())}
          ${note(saved.queries.length+' queries · one reference document each. Higher nDCG and MRR reward earlier matches.')}</section>
        <section><div class="nlp-section-title"><h4>Quote extraction</h4>${testLink('quotes','Quote tests')}</div>
          ${fieldComparison()}
          ${note(saved.examples.length+' quotes · '+fieldCount+' fields. Accuracy counts correct unknowns. Precision, recall and F1 measure stated values.')}</section>
      </div>
      ${evidenceDetails()}
    </section>
    <section class="nlp-later">
      <div class="nlp-section-title"><h3>Follow-up tests</h3><span class="nlp-label">15 Dec 2026 · After submission</span></div>
      <div class="nlp-columns">
        ${resultTable('Follow-up search results',['Public data','Hybrid','Hybrid + TinyBERT'],saved.followUp.search.map(row=>row.map(e)))}
        ${resultTable('Follow-up quote results',['AI quotation test','Excerpts'],saved.followUp.quotes.map(row=>row.map(e)))}
      </div>
      ${note('Product and supplier hits use different criteria. The quote test used eight adapted excerpts and eight edited versions.')}
    </section>
    <section class="nlp-independent"><h3>Independent evaluation pending</h3>
      <p><strong>Supplier Recall@8 and graded nDCG@8</strong> need independent supplier relevance grades. <strong>Critical-condition F1</strong> needs held-out quote families with independently reviewed references.</p>
    </section>
  </div>`;
}

function searchTests() {
  const summary=searchRows();
  const expansions=saved.queries.map(q=>`<p>${e(saved.documents[q.relevant[0]])}</p>${Object.entries(methods).map(([key,label])=>
      `<p><b>${label}</b> · ${q.rankings[key].map(id=>id===q.relevant[0]?`<strong>${e(id)}</strong>`:e(id)).join(' → ')||'No matches'}</p>`).join('')}`);
  const ranks = saved.queries.map(q=>[
    `<button type="button" data-reveal="query" aria-expanded="false">${e(q.text)}</button>`,
    e(q.relevant[0]), ...Object.keys(methods).map(key=>{
      const rank=q.rankings[key].indexOf(q.relevant[0])+1;
      return rank && rank<=3 ? `<strong>${rank}</strong>` : `<span class="nlp-warn">${rank || 'Miss'}</span>`;
    })
  ]);
  return `<h3>Did the expected document appear in the first three?</h3>
    ${note('10 synthetic Dubai photography queries · 10 documents · one reference document per query')}
    ${resultTable('Saved document retrieval results',['Method','Found in top 3','Recall@3','nDCG@3','MRR'],summary)}
    ${note('Recall counts top-three hits. nDCG credits earlier hits. MRR averages reciprocal rank across the full list. Supplier Recall@8 and graded nDCG@8 require labelled suppliers.')}
    ${followUp('search')}
    <section class="nlp-fold"><h4>Models and data sources · submitted study</h4>
      <p>SQLite FTS5 BM25 uses words. Hybrid combines it with MiniLM embeddings. Each reranker reorders the same hybrid candidates.</p>
      ${saved.models.map(({model,revision},i)=>`<p>${i?'Reranker':'Encoder'} · ${e(model)} · <code>${e(revision)}</code></p>`).join('')}
      <p>Source · evaluations/research/supplier-index-fixture.json</p>
    </section>
    <h4>Position of the reference document</h4>
    ${note('Open a query to see the reference passage and all four rankings. Miss means the method did not return the document.')}
    ${resultTable('Reference position by query',['Search query','Reference','BM25','Hybrid','+ TinyBERT','+ MiniLM'],ranks,expansions)}
    <p class="nlp-warn">Disputed label · The exhibition document could also match the business convention query. The original reference stays unchanged.</p>`;
}

function quoteTests() {
  const summary=Object.entries(saved.quotes).map(([key,row])=>[
    key==='direct'?'Direct rules':'Evidence-constrained rules',
    `<strong>${exact(row)} · ${percent(row.field_accuracy)}</strong>`,`${row.correct_nulls} / ${row.null_reference_slots}`,
    percent(row.precision),percent(row.recall),percent(fieldF1(row)),`${row.tp} / ${row.fp} / ${row.fn}`
  ]);
  const examples=saved.examples.map(q=>{
    const cell=(v,expected)=>v===expected?value(v):`<span class="nlp-warn">${value(v)} · ${v===null?'missed':'unsupported'}</span>`;
    const rows=Object.entries(fields).map(([key,label])=>[label,value(q.expected[key]),cell(q.direct[key],q.expected[key]),cell(q.evidence_constrained[key],q.expected[key])]);
    return `<section class="nlp-example"><h4>${e(q.id.toUpperCase())} · Source wording</h4><blockquote>${e(q.text)}</blockquote>
      ${resultTable(q.id+' field results',['Field','Original reference','Direct','Constrained'],rows)}
      ${q.review.length?`<button type="button" data-reveal aria-expanded="false">AI review · ${q.review.length} disputed or unsupported prediction${q.review.length===1?'':'s'}</button><div hidden>
        ${q.review.map(r=>`<p><b>${r.arm==='direct'?'Direct':'Constrained'} · ${e(fields[r.field])}</b></p><blockquote>${e(r.quote)}</blockquote><p>${e(r.reason)}</p>`).join('')}</div>`:''}
      ${q.id==='e4'?'<p class="nlp-warn">Disputed label · 500 units is a condition for ten-day delivery. A general minimum order remains unclear even though both rules matched the reference.</p>':''}</section>`;
  });
  return `<h3>Did the rules preserve missing and stated terms?</h3>
    ${note('5 synthetic furniture quotes · 4 fields each · two deterministic rule sets · no language model')}
    ${resultTable('Saved field results',['Method','Exact fields','Kept unknown','Precision','Recall','Field F1','TP / FP / FN'],summary)}
    ${note('Field F1 is calculated from the saved counts of correct, extra and missed values. Critical-condition F1 still needs independently labelled conditions.')}
    ${followUp('quotes')}
    <section class="nlp-fold"><h4>Rules and data source · submitted study</h4>
      <p>Direct rules take the first AED amount as the unit price and default missing freight to zero. Constrained rules require supporting wording. They missed “AED 950 freight” in E5.</p>
      <p>Source · evaluations/nlp/data/development_fixture.json · extraction subset</p></section>${examples.join('')}`;
}

export function savedReport(kind) {
  return `<section><div class="nlp-label">Saved tests · Applied Natural Language Processing · 10 December 2026</div>
    ${note('Author-written examples and labels. The AI reviewer saw the answers and helped prepare the study. These scores describe this test set only.')}
    ${kind==='search'?searchTests():quoteTests()}
    <footer>Submitted study · Assessed source ${e(saved.assessedCommit.slice(0,12))} · Result SHA-256 ${e(saved.resultHash.slice(0,16))} · No independent or held-out evaluation</footer></section>`;
}

function sourceScores(label,pool) {
  if(pool.status!=='results'||!pool.result_refs?.length)return '';
  const r=pool.retrieval;
  const score=n=>n==null?'—':e(n);
  const rows=pool.result_refs.map((ref,i)=>{
    const forSource=list=>list?.find(item=>item.source_id===ref.source_id);
    return [String(i+1),e(ref.source_id),score(ref.bm25_rank??forSource(r?.lexical)?.bm25_rank),
      score(forSource(r?.vector)?.cosine_similarity),score(forSource(r?.fused)?.rrf_score),
      score(forSource(r?.reranking?.ranked)?.score)];
  });
  return `<section class="nlp-fold"><button type="button" data-reveal aria-expanded="false">${e(label)} · scores for ${rows.length} returned record${rows.length===1?'':'s'}</button><div hidden>
    ${note(pool.query||'')}${note('Rows follow the returned order. Scores use different scales. A dash means the value was unavailable. Shadow scores did not change the order.')}
    ${resultTable('Returned records',['Position','Source ID','BM25','Cosine','RRF','Reranker'],rows)}</div></section>`;
}

// Current public pages are projected separately from the access-bound search ranking.
// Never attach the current public selection to an older search.
function publicFindings(data,runId,overview){
  const online=data?.research_online,run=data?.research,state=run?.state;
  if(!online?.sources?.length || !['completed','partial'].includes(online.status) ||
      data.status==='stopped' || run?.is_stale || state?.directory_invalidated || state?.draft_changed ||
      (runId && runId!==state?.order?.retrieval_action_id))return '';
  const sources=online.sources;
  const excerpt=s=>typeof s.passage==='string' && s.passage.trim();
  const findings=s=>Object.entries(s.fit||{}).filter(([,text])=>typeof text==='string' && text.trim());
  const title='Public evidence · '+(online.status==='partial'?'Partial check':'Completed check');
  if(overview){
    const counts=[['Public leads',sources.length],['With excerpts',sources.filter(excerpt).length],
      ['With extracted details',sources.filter(s=>s.comparison || findings(s).length).length]];
    return '<div class="nlp-public"><strong>'+title+'</strong>'+
      counts.map(([k,v])=>'<span>'+k+' <b>'+v+'</b></span>').join('')+'</div>';
  }
  const rows=sources.map(s=>{
    const fields=findings(s).map(([label,text])=>'<p><strong>'+e(label.replaceAll('_',' '))+'</strong> · '+e(text)+'</p>').join('');
    const source=excerpt(s)?'<button type="button" data-reveal aria-expanded="false">Read excerpt</button><div hidden><blockquote>'+e(s.passage)+'</blockquote></div>':'No excerpt';
    return [e(s.name),e(s.checked_at?.slice(0,10)||'Unknown'),fields||e(s.comparison?.offering||s.scope||'No extracted wording'),source];
  });
  return '<h3>'+title+'</h3>'+note('These public leads are listed in source order. Several records can refer to one company.')+
    resultTable('Public evidence for this case',['Lead','Checked','Extracted wording','Source'],rows);
}

export function supplierResults(data,runId=null,overview=false){
  const pages=publicFindings(data,runId,overview);
  const receipt=searchReceipt(data,runId,overview);
  if(!overview)return receipt+pages;
  return pages+receipt+'<div class="nlp-accuracy"><span><strong>Recall@8 · nDCG@8</strong> Unscored · Independent supplier grades required.</span>'+
    testLink('current','Search details')+'</div>';
}

export function searchReceipt(data,runId=null,overview=false) {
  const run=data?.research,state=run?.state,order=state?.order;
  const current=run?.actions?.find(a=>a.id===order?.retrieval_action_id);
  const earlier=runId && runId!==order?.retrieval_action_id;
  const selected=earlier?run?.actions?.find(a=>a.id===runId && a.kind==='search' && a.status==='completed'):current;
  const result=selected?.result;
  const receipt=result?.retrieval;
  if(earlier && (!receipt?.context_binding || !order?.receipt_current || !current?.result?.retrieval ||
      !order.confirmed_scope_hash || selected.input?.scope_hash!==order.confirmed_scope_hash ||
      JSON.stringify(receipt.context_binding)!==JSON.stringify(current.result.retrieval.context_binding)))
    return note('Earlier search saved. The scope, sources or permissions have changed. Its scores are withheld.');
  const title=`<div class="nlp-label">This search · ${e(run?.status?.replaceAll('_',' ')||'No active search')}</div>`;
  if (result?.retrieval_withheld || state?.directory_invalidated || state?.draft_changed || run?.is_stale || (receipt && !order?.receipt_current))
    return (overview?'':title)+note('Saved ranking withheld. The sources, scope or access have changed.');
  if (!receipt?.pools || order?.receipt_current!==true) return title+note('No current ranking is available. You can inspect the study tables at any time.');
  const names={saved_case:'Saved evidence',internal_directory:'Supplier directory',public_index:'Public index'};
  const statuses={results:'Matches',zero:'No matches',disabled:'Disabled',denied:'Access denied',out_of_scope:'Out of scope',failed:'Failed',blocked:'Blocked'};
  const rows=Object.entries(receipt.pools).map(([id,p])=>{
    const ran=['results','zero'].includes(p.status), r=p.retrieval;
    const detail=[p.reason,r?.fallback_reason,r?.reranking?.reason].filter(Boolean).map(note).join('');
    return [e(names[id]||id),e(statuses[p.status]||p.status)+detail,ran?e(r?.actual_method||'—'):'—',ran?e(r?.reranking?.actual_stage||'—'):'—',
      ran?value(p.records_returned)+(p.cutoff?' · limit reached':''):'—',ran?value(p.known_suppliers):'—',ran?value(p.unknown_identity_records):'—'];
  });
  const collections=resultTable('Current search by collection',['Collection','Status','Method','Reranking','Records','Companies','Unresolved IDs'],rows);
  if(overview)return collections;
  const assessment=state.retrieval_assessment;
  const conditions=assessment && assessment.retrieval_action_id===selected.id?assessment.conditions||[]:[];
  return (earlier?note('Earlier search · Saved scores, read only.'):title)+`<h3>${e(state.goal||data.title)}</h3>`+
    collections+
    note('Records can refer to the same company. Accuracy requires human relevance labels. No saved test score is applied to this search.')+
    Object.entries(receipt.pools).map(([id,p])=>sourceScores(names[id]||id,p)).join('')+
    (conditions.length?resultTable('Coverage of request conditions',['Condition','Coverage','Reason'],conditions.map(c=>[
      e(state.research_conditions?.find(k=>k.key===c.request_key)?.text||c.request_key),e(c.status.replaceAll('_',' ')),e(c.reason)])):'');
}

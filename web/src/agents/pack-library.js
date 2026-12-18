import {escapeHtml as e} from '../comparisons/table.js';
import {capabilityOf} from './roles.js';
import {quoteRuns,when} from './result-history.js';

export function canReadPdfPair(data,rows){
  return rows.length===2 && rows.every(a=>a.body?.pdf_review && a.status==='proposed' &&
    a.model?.fact_method==='explicit_table') && data.documents.length===2 && !data.quotations.length &&
    data.status!=='stopped' && data.goal_first?.control_state==='active' &&
    !data.goal_first.confirmed_requirement_version && data.goal_first.input_state==='ready';
}

// The case list is permission filtered. Load just the commercial cases and keep
// each request intact, including repeat runs on the same two documents.
export async function packIndex(api,active) {
  const cases=await api.listCases();
  const groups=[];
  let unavailable=0;
  for(const item of cases){
    if(!active())break;
    if(!item.agent_jobs?.some(j=>capabilityOf(j)==='comparison' && j.id?.startsWith('analysis_')))continue;
    try{
      const data=await api.getCase(item.id);
      if(data.id!==item.id)throw Error('Case changed');
      const group=quoteRuns(data).filter(r=>r.paired).map(run=>{
        const files=run.rows.map(a=>data.documents.find(d=>d.id===a.document_id)?.filename||'Source unavailable');
        const check=!run.stale && canReadPdfPair(data,run.rows);
        return {caseId:data.id,title:data.title||data.id,files,check,run,basis:data.context_fingerprint};
      });
      if(group.length)groups.push(group);
    }catch{unavailable++;}
  }
  groups.sort((a,b)=>Date.parse(b[0].run.stamp)-Date.parse(a[0].run.stamp));
  return {entries:groups.flat(),cases:groups.length,unavailable};
}

export function packLink({caseId,run}){
  return '/?case='+encodeURIComponent(caseId)+'&amp;view=agent-comparison&amp;pack='+encodeURIComponent(run.id);
}

// Figures come only from the source-verified pair endpoint. Never borrow the
// current verdict for an earlier run or treat a failed read as a zero score.
export function packResult(entry,result){
  const {caseId,basis,run}=entry;
  if(result?.pair?.length!==2 || result.pair.some((a,i)=>a.id!==run.rows[i].id ||
      a.request_key!==run.id+'-'+i || a.case_id!==caseId || a.context_fingerprint!==basis ||
      a.supplier_id!==run.rows[i].supplier_id || a.document_id!==run.rows[i].document_id || a.is_stale!==false))
    return {kind:'unknown',label:'Recheck sources'};
  const comparison=result.comparison;
  if(!comparison)return {kind:'unknown',label:'Review pack'};
  const {scores,winner}=comparison;
  // Keep the same denominators as the pack. A trade schedule has three
  // money fields. A project quote has six term categories.
  const coverage=result.pair.map(({body})=>{
    if(comparison.basis==='quoted_balance'){
      const t=body.trade_review;
      if(!t)return '—';
      const cited=['equipment','credit','balance'].filter(k=>t.sources[k]?.excerpt && t[k]!=null).length;
      return cited+'/3 fields';
    }
    const terms=Object.values(body.price_review?.terms||{});
    return terms.length?terms.filter(list=>list.length).length+'/'+terms.length+' terms':'—';
  });
  if(!scores)return {kind:'hold',label:'On hold',note:'Scores withheld',coverage};
  if(scores.length!==2 || ![0,1,null].includes(winner))return {kind:'unknown',label:'Recheck sources'};
  return {kind:'rank',label:winner===null?'Price tie':run.names[winner],scores,coverage,
    note:!result.saved?'Reconstructed':comparison.basis==='quoted_balance'?'After trade-in':winner===null?'Equal totals':'Lowest price'};
}

const twoLines=items=>items.map(x=>'<span title="'+e(x)+'">'+e(x)+'</span>').join('');
export function packTable(entries){
  return '<table class="library-table" aria-label="Recommendation packs"><thead><tr>'+
    '<th>Case and files</th><th>Run · UAE time</th><th>Suppliers</th><th>Price / 100</th><th>NLP</th><th>Price result</th><th>View</th></tr></thead><tbody>'+
    entries.map(({caseId,title,files,check,run},i)=>{
      const first=caseId!==entries[i-1]?.caseId;
      const incomplete=run.rows.length!==2;
      const state=run.stale?'Case changed':incomplete?'Incomplete pair':run.saved?'Saved results':'Original review';
      const name=title.replace(/^Compare (the |these )?/i,'');
      const label=first?name.charAt(0).toUpperCase()+name.slice(1):'Earlier review';
      return '<tr class="'+(first?'group-start':'earlier')+'"><th scope="row" title="'+e(title+' · '+caseId+' · '+files.join(' / '))+'">'+
        '<span>'+e(label)+'</span><small>'+e(files.map(f=>f.replace(/\.pdf$/i,'')).join(' · '))+'</small></th>'+
        '<td><span>#'+run.number+' · '+e(when(run.stamp).replace(/ \d{4},/,',').replace(' UAE',''))+'</span><small>'+state+'</small></td>'+
        '<td>'+twoLines(run.names)+'</td><td class="library-score">—</td><td class="library-coverage">—</td><td class="library-outcome">'+
        (run.stale?'Case changed':incomplete?'Incomplete':check?'Checking…':'Review only')+'</td>'+
        '<td><a href="'+packLink({caseId,run})+'" target="_blank" rel="noopener" title="Open run '+run.number+' in a new Saqr tab">'+(incomplete?'Review':'Open pack')+' ↗</a></td></tr>';
    }).join('')+'</tbody></table>';
}

export const libraryHeader='<header class="pack-head"><div class="pack-line"><div><div class="nlp-label">Commercial Intelligence</div>'+
  '<h2 id="specialist-results-title">Recommendation packs</h2></div>'+
  '<div class="pack-tools"><span role="status" data-pack-count>Checking case access…</span>'+
  '<button type="button" data-close-results aria-label="Close results">Close ×</button></div></div>'+
  '<div class="library-filters"><input type="search" aria-label="Search packs" placeholder="Find a case, supplier or file">'+
  '<select aria-label="Filter packs"><option value="all">All runs</option><option value="saved">Saved results</option>'+
  '<option value="original">Original reviews</option><option value="rank">Ranked</option><option value="hold">On hold</option></select>'+
  '<span data-pack-progress></span></div></header>';

export async function showLibrary(dialog,api,active){
  const body=dialog.querySelector('.nlp-body');
  const count=dialog.querySelector('[data-pack-count]');
  const progress=dialog.querySelector('[data-pack-progress]');
  const search=dialog.querySelector('input[type=search]'),filter=dialog.querySelector('select');
  let index;
  try{index=await packIndex(api,active);}
  catch{if(active())count.textContent='Unable to load packs. Reopen to retry.';return;}
  if(!active())return;
  const {entries,unavailable}=index;
  body.innerHTML=(unavailable?'<p class="nlp-warn">Some cases could not be checked. Reopen the list to refresh.</p>':'')+
    packTable(entries)+'<p data-no-packs hidden></p>'+
    '<p class="nlp-note">NLP counts term categories or cited trade-in price fields. Original reviews have no stored scores. Saqr reconstructs a comparison only where both originals support it.</p>';
  const rows=Array.from(body.querySelectorAll('tbody tr'));
  const empty=body.querySelector('[data-no-packs]');
  const queue=entries.map((entry,i)=>({entry,i})).filter(({entry:{run}})=>!run.stale && run.rows.length===2);
  // Recheck text PDFs first. Scanned documents can require local OCR.
  queue.sort((a,b)=>Number(!!a.entry.run.rows[0].body.trade_review)-Number(!!b.entry.run.rows[0].body.trade_review));
  let pending=queue.length;
  function apply(){
    const query=search.value.trim().toLowerCase().split(/\s+/);
    let visible=0;
    const shown=new Set();
    entries.forEach(({title,files,caseId,run},i)=>{
      const haystack=[title,caseId,...files,...run.names].join(' ').toLowerCase();
      const kinds=['all',run.saved?'saved':'original',rows[i].dataset.kind];
      rows[i].hidden=!kinds.includes(filter.value)||!query.every(word=>haystack.includes(word));
      if(!rows[i].hidden){visible++;shown.add(caseId);}
    });
    count.textContent=(visible===entries.length?'':visible+' of ')+entries.length+' runs · '+shown.size+(shown.size===1?' case':' cases');
    progress.textContent=pending?'Checking '+pending+' remaining…':'';
    empty.hidden=visible>0;
    empty.textContent=!entries.length?'No paired reviews available.':pending?'Checking the remaining results…':'No matching runs. Try All runs or clear the search.';
  }
  search.oninput=filter.onchange=apply;
  apply();
  for(const {entry,i} of queue){
    if(!active())return;
    const [a,b]=entry.run.rows;
    let outcome;
    try{
      if(entry.check)outcome=packResult(entry,await api.readPdfPair(entry.caseId,a.id,b.id));
      else{
        // Earlier individual readers have no pair score. A current case alone
        // cannot establish that the original reading is still reproducible.
        const checked=await Promise.all([a,b].map(r=>api.readAnalysis(entry.caseId,r.id)));
        const valid=checked.every((r,n)=>r.case_id===entry.caseId && r.id===entry.run.rows[n].id &&
          r.context_fingerprint===entry.basis && r.is_stale===false);
        outcome=valid?{kind:'unknown',label:'Review only'}:{kind:'unknown',label:'Recheck needed',note:'Earlier reading'};
      }
    }
    catch{outcome={kind:'unknown',label:'Recheck sources'};}
    if(!active())return;
    const row=rows[i];
    row.dataset.kind=outcome.kind;
    row.querySelector('.library-outcome').innerHTML='<strong title="'+e(outcome.label)+'">'+e(outcome.label)+'</strong>'+
      (outcome.note?'<small>'+e(outcome.note)+'</small>':'');
    if(outcome.scores)row.querySelector('.library-score').innerHTML=twoLines(outcome.scores);
    if(outcome.coverage)row.querySelector('.library-coverage').innerHTML=twoLines(outcome.coverage);
    pending--;apply();
  }
}

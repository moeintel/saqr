import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

export const searchDefaults = () => ({data_class:'recorded',region:null,stage:null,state:null,case_id:null});
// Same edge-whitespace policy as contracts/search.py; see shared search-normalization fixtures.
const searchEdgeWhitespace = /^[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028-\u2029\u202f\u205f\u3000\ufeff]+|[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028-\u2029\u202f\u205f\u3000\ufeff]+$/g;
export const normalizeSearchQuery = value => String(value ?? '').normalize('NFC').replace(searchEdgeWhitespace,'');
const kinds=['cases','suppliers','quotations','knowledge'];
const labels={cases:'Cases',suppliers:'Suppliers',quotations:'Quotations and replies',knowledge:'Evidence'};
const types={case:'Case',supplier:'Supplier',quotation:'Quotation',reply:'Supplier reply',evidence:'Evidence'};

export function createSavedSearchController({read,onChange=()=>{},delay=320,timeout=15000,schedule=setTimeout,unschedule=clearTimeout}) {
  const state={query:'',scope:searchDefaults(),status:'idle',groups:[],error:null,loadingGroup:null,moreError:null};
  let generation=0,timer=null,abort=null,deadline=null;
  const active=()=>Boolean(normalizeSearchQuery(state.query));
  const emit=()=>onChange(state);
  function cancel({clear=true}={}) {
    generation++;unschedule(timer);unschedule(deadline);timer=deadline=null;abort?.abort();abort=null;
    state.loadingGroup=null;state.moreError=null;
    if(clear){state.groups=[];state.error=null;state.status='idle';}
  }
  function valid() {
    const length=[...normalizeSearchQuery(state.query)].length;
    if(!length){state.status='idle';return false;}
    if(length<2||length>200){state.status='invalid';state.error='Use 2–200 characters after trimming spaces.';return false;}
    return true;
  }
  async function run(group=null) {
    if(group && (!kinds.includes(group)||!state.groups.find(g=>g.kind===group)?.next_cursor))return;
    const previous=state.groups;
    cancel({clear:!group});
    if(!valid()){emit();return;}
    const currentGeneration=generation,query=normalizeSearchQuery(state.query),scope={...state.scope};
    const previousGroup=previous.find(g=>g.kind===group);
    const params={...scope,type:group||'all',limit:5,...(group?{cursor:previousGroup.next_cursor}:{})};
    state.status=group?'loadingMore':'loading';state.loadingGroup=group;state.error=state.moreError=null;emit();
    const controller=new AbortController();abort=controller;
    let timedOut=false;
    const current=()=>generation===currentGeneration && active() && normalizeSearchQuery(state.query)===query && JSON.stringify(state.scope)===JSON.stringify(scope);
    const timeoutPromise=new Promise((_,reject)=>{deadline=schedule(()=>{timedOut=true;controller.abort();reject(Object.assign(new Error('Saved-record search took too long. Retry this query.'),{code:'search_timeout'}));},timeout);});
    try {
      const reply=await Promise.race([read(query,params,{signal:controller.signal}),timeoutPromise]);
      if(!current())return;
      if(!reply||normalizeSearchQuery(reply.query)!==query||JSON.stringify({...searchDefaults(),...reply.scope})!==JSON.stringify(scope)||!Array.isArray(reply.groups))throw Error('The server returned an invalid search response. Retry the search.');
      const unique=new Set();
      for(const g of reply.groups){
        if(!kinds.includes(g.kind)||unique.has(g.kind)||!Array.isArray(g.items)||!Number.isInteger(g.total)||g.total<g.items.length||typeof g.snapshot_key!=='string')throw Error('The server returned an invalid search page. Retry the search.');
        unique.add(g.kind);
        if(g.items.some(item=>!item.key||!item.title||!item.target||!item.target.case_id||!types[item.kind]||item.kind!==item.target.kind))throw Error('The server returned an incomplete search result. Retry the search.');
      }
      if(group) {
        const next=reply.groups.find(g=>g.kind===group);
        if(reply.groups.length!==1||!next||next.snapshot_key!==previousGroup.snapshot_key||next.total!==previousGroup.total)throw Object.assign(Error('Saved records changed. Refresh this search before loading more.'),{code:'search_changed'});
        const seen=new Set(previousGroup.items.map(x=>x.key));
        if(next.items.some(x=>seen.has(x.key))||(!next.items.length&&next.next_cursor))throw Object.assign(Error('This search page changed. Refresh the search.'),{code:'search_changed'});
        state.groups=previous.map(g=>g.kind===group?{...next,items:[...g.items,...next.items]}:g);
      }else {
        if(reply.groups.length!==kinds.length)throw Error('The server returned an incomplete search response. Retry the search.');
        state.groups=reply.groups;
      }
      state.status=state.groups.some(g=>g.total)?'ready':'empty';
    } catch(error) {
      if(!current())return;
      const message=timedOut?'Saved-record search took too long. Retry this query.':error.message||'Saved-record search unavailable.';
      if(group && !['search_changed','search_cursor_invalid'].includes(error.code)){
        state.groups=previous;state.moreError={group,message};state.status='ready';
      }else{state.groups=[];state.error=message;state.status='failed';}
    } finally {
      if(current()){unschedule(deadline);deadline=null;abort=null;state.loadingGroup=null;emit();}
    }
  }
  function change(query,scope=state.scope,{immediate=false,notify=true}={}) {
    cancel();state.query=String(query??'');state.scope={...searchDefaults(),...scope};
    if(valid()){state.status='loading';if(notify)emit();if(immediate)return run();timer=schedule(()=>run(),delay);}
    else if(notify)emit();
  }
  function restore(query,scope) {cancel();state.query=String(query??'');state.scope={...searchDefaults(),...scope};valid();}
  return {state,active,change,restore,submit:()=>run(),more:group=>run(group),cancel};
}

const options=(values,current)=>values.map(([value,label])=>`<option value="${e(value)}"${(current||'')===value?' selected':''}>${e(label)}</option>`).join('');
export function renderSearchFilters(scope) {
  return `<form class="portfolio-filters saved-search-filters" data-search-scope aria-label="Saved-record search filters">
    <label>Data<select name="data_class">${options([['recorded','Recorded records'],['fixture','Labelled fixture']],scope.data_class)}</select></label>
    <label>Search region<select name="region">${options([['','All regions'],['abu_dhabi','Abu Dhabi'],['dubai','Dubai'],['sharjah','Sharjah'],['ajman','Ajman'],['umm_al_quwain','Umm Al Quwain'],['ras_al_khaimah','Ras Al Khaimah'],['fujairah','Fujairah']],scope.region)}</select></label>
    <label>Stage<select name="stage">${options([['','All stages'],['brief','Brief'],['research','Research'],['qualification','Qualification'],['outreach','Outreach & negotiation'],['comparison','Comparison']],scope.stage)}</select></label>
    <label>State<select name="state">${options([['','All states'],['needs_buyer','Needs buyer'],['running','Case processing'],['queued','Queued'],['waiting','Waiting'],['blocked','Blocked'],['ready','Decision ready'],['recorded','Recorded'],['not_started','Not started'],['stopped','Stopped']],scope.state)}</select></label>
  </form>`;
}
export function renderSavedSearchForm(state,inputId='portfolio-search-input',{hero=false}={}) {
  const help=`<span class="saved-search-help"><button type="button" aria-label="About saved-record search" aria-describedby="${e(inputId)}-hint">i</button><span id="${e(inputId)}-hint" class="saved-search-hint" role="tooltip">Searches saved records only. Market discovery remains a controlled case action.</span></span>`;
  const input=`<input id="${e(inputId)}" data-saved-search-input name="q" type="search" value="${e(state.query)}" aria-describedby="${e(inputId)}-hint" placeholder="Case, supplier, quotation or evidence">`;
  const label=`<label for="${e(inputId)}">Search saved sourcing records</label>`;
  const controls='<button type="submit">Search</button><button type="button" data-search-clear>Clear</button>';
  return `<form class="portfolio-search${hero?' centre-hero-search':''}" data-saved-search-form role="search" aria-label="Search saved sourcing records">${hero
    ? `<span class="centre-sr-only">${label}</span><div><span class="centre-search-field">${input}${help}</span>${controls}</div>`
    : `<div class="saved-search-label">${label}${help}</div><div>${input}${controls}</div>`}</form>`;
}
export function renderSavedSearchWorkspace(state,toolbar='') {
  const active=Boolean(normalizeSearchQuery(state.query));
  return `<section class="saved-search-root" data-saved-search aria-label="Search saved sourcing records">
    ${toolbar}
    <div data-search-workspace${active?'':' hidden'}>${renderSearchFilters(state.scope)}<div data-search-results aria-live="polite" aria-atomic="false" aria-busy="${['loading','loadingMore'].includes(state.status)}">${renderSearchResults(state)}</div></div>
  </section>`;
}
export function renderSavedSearch(state,inputId) {
  return renderSavedSearchWorkspace(state,`<div class="page-toolbar">${renderSavedSearchForm(state,inputId)}</div>`);
}
export function renderSearchResults(state) {
  if(!normalizeSearchQuery(state.query))return '';
  if(state.status==='invalid')return `<p role="status">${e(state.error)}</p>`;
  if(state.status==='loading'||state.status==='idle')return '<p role="status">Searching saved records…</p>';
  if(state.status==='failed')return `<div role="alert" class="saved-search-error"><h2 data-search-heading tabindex="-1">Saved-record search unavailable</h2><p>${e(state.error)}</p><button type="button" data-search-retry>Retry this search</button></div>`;
  const scope=state.scope.data_class==='fixture'?'Labelled fixture':'Recorded records';
  if(state.status==='empty')return `<section class="portfolio-search-results"><header><h2 data-search-heading tabindex="-1">No ${state.scope.data_class==='fixture'?'fixture':'recorded'} result</h2></header><p>No permitted saved record matches “${e(normalizeSearchQuery(state.query))}” in these filters. External market discovery was not run.</p></section>`;
  return `<section class="portfolio-search-results"><header><div><span class="eyebrow">${e(scope)}</span><h2 data-search-heading tabindex="-1">Results for “${e(normalizeSearchQuery(state.query))}”</h2></div><small>All saved record types · no model call</small></header>${state.groups.filter(g=>g.total).map(group=>`<section class="saved-search-group" aria-label="${e(labels[group.kind])}"><header><h3>${e(labels[group.kind])} · ${group.total}</h3><span>Showing ${group.items.length} of ${group.total}</span></header>${group.items.map(item=>`<button type="button" class="saved-search-result" data-search-target="${e(JSON.stringify(item.target))}"><span><small>${e(types[item.kind])}${item.revision?` · Revision ${item.revision}`:''}</small><strong>${e(item.title)}</strong><span>${e(item.context)}</span>${item.source_label?`<span>Source: ${e(item.source_label)}</span>`:''}${item.support_state?`<span>Support: ${e(item.support_state.replaceAll('_',' '))}</span>`:''}${item.excerpt?`<span>${e(item.excerpt)}</span>`:''}${item.freshness?`<span class="search-freshness${item.freshness.state!=='valid_until'?' warning':''}">${e(item.freshness.warning|| (item.freshness.valid_until?`Valid until ${item.freshness.valid_until}`:'Validity not recorded — recheck required.'))}</span>`:''}</span><span aria-hidden="true">↗</span></button>`).join('')}${state.moreError?.group===group.kind?`<p role="alert">${e(state.moreError.message)}</p>`:''}${group.next_cursor?`<button type="button" data-search-more="${e(group.kind)}"${state.loadingGroup?' disabled':''}>${state.loadingGroup===group.kind?'Loading more…':state.moreError?.group===group.kind?'Retry loading more':`Show ${Math.min(5,group.total-group.items.length)} more ${e(labels[group.kind].toLowerCase())}`}</button>`:''}</section>`).join('')}</section>`;
}

export function validateRecordTarget(record,target) {
  const unavailable=()=>{throw Object.assign(Error('This record is no longer available. No replacement record was selected.'),{code:'record_unavailable'});};
  if(!record||record.id!==target.case_id||!types[target.kind])return unavailable();
  if(target.kind==='case')return {tab:'desk',supplier:null};
  if(target.kind==='evidence'){
    if(!record.evidence?.some(x=>x.id===target.evidence_id))return unavailable();
    return {tab:'evidence',supplier:null};
  }
  if(!record.suppliers?.some(x=>x.id===target.supplier_id))return unavailable();
  if(target.kind==='quotation'&&!record.quotations?.some(x=>x.id===target.quotation_id&&x.supplier_id===target.supplier_id))return unavailable();
  if(target.kind==='reply'&&!record.messages?.some(x=>x.id===target.message_id&&x.supplier_id===target.supplier_id))return unavailable();
  return {tab:'suppliers',supplier:target.supplier_id};
}
export function recordTargetFromParams(params) {
  const case_id=params.get('case');if(!case_id)return null;
  const present=['evidence','quotation','message'].filter(key=>params.has(key));
  if(present.length>1)throw Error('This record link contains conflicting targets. Open the saved record again.');
  if(present[0]==='evidence')return {kind:'evidence',case_id,evidence_id:params.get('evidence')};
  if(present[0]==='quotation')return {kind:'quotation',case_id,supplier_id:params.get('supplier'),quotation_id:params.get('quotation')};
  if(present[0]==='message')return {kind:'reply',case_id,supplier_id:params.get('supplier'),message_id:params.get('message')};
  return params.has('supplier')?{kind:'supplier',case_id,supplier_id:params.get('supplier')}:null;
}

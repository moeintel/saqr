import {validateHandoffStatus} from './handoff-view.js';

const digest=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
const text=value=>typeof value==='string'&&Boolean(value.trim());
const sections=['journey','ledgers','evidence','gaps'];
export function validateRefactorJourney(value) {
  if(value?.schema_version!=='saqr-refactor-journey-v1'||!text(value.recorded_on)||!digest(value.canonical_ledger_sha256)
    ||!text(value.anchor?.title)||!digest(value.anchor.sha256)||!text(value.scope)
    ||!['phases','editions','ledgers','source_events','evidence','discrepancies','missing_originals'].every(key=>Array.isArray(value[key]))
    ||!value.phases.length||!value.evidence.length||!value.verification?.counts_are_not_test_runs)throw new Error('The saved refactor catalogue is incomplete.');
  const refs=new Set();
  for(const row of value.evidence){if(!digest(row.id)||refs.has(row.id)||!text(row.kind)||!text(row.phase)||!text(row.label)||row.access!=='owner-only')throw new Error('The saved refactor evidence references are invalid.');refs.add(row.id);}
  if(!refs.has(value.anchor.evidence_id))throw new Error('The locked architecture reference is incomplete.');
  for(const [key,id]of [['phases','id'],['editions','id'],['ledgers','sha256']]){
    const ids=new Set();for(const row of value[key]){if(!text(row[id])||ids.has(row[id])||!Array.isArray(row.evidence_ids)||row.evidence_ids.some(ref=>!refs.has(ref)))throw new Error('The saved refactor succession is incomplete.');ids.add(row[id]);}
  }
  for(const row of value.source_events)if(!/^[a-f0-9]{40}$/.test(row.commit)||!text(row.title)||!text(row.commit_timestamp))throw new Error('The recorded source history is incomplete.');
  return value;
}

export function validateOwnerCatalogue(value,expectedDigest,shared) {
  if(value?.schema_version!=='saqr-owner-journey-index-v1'||value.catalogue_sha256!==expectedDigest||!Array.isArray(value.entries))throw new Error('The owner archive does not match this reviewed catalogue.');
  const refs=new Set(shared.evidence.map(row=>row.id)),seen=new Set();
  for(const row of value.entries){if(!refs.has(row.id)||seen.has(row.id)||!digest(row.sha256)||!text(row.name)||!text(row.path)||!text(row.kind)||!text(row.phase)||typeof row.download_allowed!=='boolean')throw new Error('The owner archive references are incomplete.');seen.add(row.id);}
  if(seen.size!==refs.size)throw new Error('The owner archive does not account for every catalogue reference.');
  return new Map(value.entries.map(row=>[row.id,row]));
}

export function refactorSectionTarget(current,key) {
  const index=sections.indexOf(current);if(index<0)return null;
  if(key==='Home')return sections[0];if(key==='End')return sections.at(-1);
  return key==='ArrowLeft'?sections[index-1]??null:key==='ArrowRight'?sections[index+1]??null:null;
}

export async function mountRefactorJourney(host,{section='journey',signal,onNavigate=()=>{}}={}) {
  const owner=host.ownerDocument,win=owner.defaultView;
  const controller=new win.AbortController();signal?.addEventListener('abort',()=>controller.abort(),{once:true});
  const [response,statusResponse,cssResponse]=await Promise.all([
    fetch(new URL('./assets/refactor-journey/catalogue.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
    fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
    fetch(new URL('./refactor-journey-view.css',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
  ]);
  if(!response.ok||!statusResponse.ok||!cssResponse.ok)throw new Error('The saved refactor journey could not be loaded.');
  const raw=await response.text(),catalogue=validateRefactorJourney(JSON.parse(raw));
  const hash=[...new Uint8Array(await win.crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw)))].map(x=>x.toString(16).padStart(2,'0')).join('');
  const status=validateHandoffStatus(await statusResponse.json()),css=await cssResponse.text();
  if(controller.signal.aborted)throw new win.DOMException('Document opening was cancelled.','AbortError');
  const root=host.shadowRoot||host.attachShadow({mode:'open'}),listeners=new win.AbortController();
  const node=(tag,value,className)=>{const n=owner.createElement(tag);if(value!==undefined)n.textContent=value;if(className)n.className=className;return n;};
  const button=(label,action)=>{const b=node('button',label);b.type='button';b.addEventListener('click',action,{signal:listeners.signal});return b;};
  const link=(label,path)=>{const a=node('a',label);a.href=new URL(path,win.location.origin).href;a.target='_blank';a.rel='noopener';return a;};
  const style=node('style');style.textContent=css;
  const article=node('article',undefined,'journey-reader'),header=node('header',undefined,'journey-header'),title=node('h1','Refactor journey');title.tabIndex=-1;
  const titleGroup=node('div');titleGroup.append(node('p','ARCHITECTURE TO IMPLEMENTATION','journey-kicker'),title);header.append(titleGroup);article.append(header,
    node('p','The locked architecture, every located sprint and ledger update, and saved evidence through the recorded local repairs.','journey-intro'));
  const identity=node('dl',undefined,'journey-identity');
  for(const [label,value]of [['Starting authority','32 locked decisions'],['Current published checklist',status.done.length+' Done / '+status.remaining.length+' Remaining'],['Catalogue recorded',catalogue.recorded_on]]){const group=node('div');group.append(node('dt',label),node('dd',value));identity.append(group);}article.append(identity);
  const statusCount=identity.children[1].querySelector('dd'),statusNotice=node('p',undefined,'journey-notice');statusNotice.setAttribute('role','status');statusNotice.hidden=true;article.append(statusNotice);
  const refreshStatus=async()=>{const epoch=++statusEpoch;statusController?.abort();const pending=new win.AbortController();statusController=pending;statusCount.textContent='Loading published checklist…';statusNotice.hidden=true;
    try{const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:pending.signal});if(!response.ok)throw new Error();const latest=validateHandoffStatus(await response.json());if(destroyed||!active||epoch!==statusEpoch||pending.signal.aborted)return;statusCount.textContent=latest.done.length+' Done / '+latest.remaining.length+' Remaining';statusNotice.hidden=latest.canonical_ledger_sha256===catalogue.canonical_ledger_sha256;statusNotice.textContent='A different checklist is published. This catalogue retains its recorded cutoff; read Professor Handoff for the current published position.';}
    catch{if(!destroyed&&active&&epoch===statusEpoch&&!pending.signal.aborted){statusCount.textContent='Unavailable';statusNotice.hidden=false;statusNotice.textContent='Current published counts are withheld because the checklist could not be refreshed. The saved journey remains available.';}}};
  const nav=node('nav',undefined,'journey-tabs');nav.setAttribute('role','tablist');nav.setAttribute('aria-label','Refactor journey registers');
  const bodies=new Map(),tabs=new Map();let current='journey',active=false,destroyed=false,privateEntries=null,ownerController=null,ownerEpoch=0,statusController=null,statusEpoch=0;
  const ownerState=node('p','Raw archive evidence requires its separately configured local owner.','journey-small');
  const library=node('section'),search=node('input'),kind=node('select'),summary=node('p',undefined,'journey-small'),results=node('div');
  let page=0,filtered=[];
  const openArchive=button('Open owner archive',openOwnerArchive);openArchive.title='Read the exact local owner catalogue. Raw files open only when you choose an evidence link.';
  function evidenceLink(id,label='Open evidence'){
    const record=privateEntries?.get(id);if(record?.download_allowed)return link(label,'/api/refactor-journey/evidence/'+id);
    const unavailable=node('span',record?label:'Owner archive','journey-restricted');unavailable.tabIndex=0;unavailable.title=record?(record.body_withheld_reason||'This archived reference is catalogued without a body route.'):'Open the configured owner archive in Evidence library to reach this exact saved record.';return unavailable;
  }
  function refs(parent,ids){const links=node('div',undefined,'journey-links');for(const id of ids){const record=privateEntries?.get(id);links.append(evidenceLink(id,record?.name||'Saved evidence'));}parent.append(links);}
  function renderJourney(){const body=node('div');body.append(node('h2','From the architecture lock'),node('p',catalogue.anchor.date_boundary,'journey-small'));const authority=node('div',undefined,'journey-record');authority.append(node('p',catalogue.anchor.title,'journey-small'),node('code',catalogue.anchor.sha256));refs(authority,[catalogue.anchor.evidence_id]);body.append(authority);
    for(const phase of catalogue.phases){const item=node('section',undefined,'journey-phase'),serial=node('span',String(phase.number).padStart(2,'0'),'journey-serial'),content=node('div');content.append(node('h3',phase.title),node('p',phase.recorded_outcome),node('p',phase.authority,'journey-small'));
      if(phase.snapshot_discrepancy)content.append(node('p','The preserved Sprint 05 index and filemap include earlier identities. Gaps & custody lists each discrepancy separately from the matching final archive.','journey-notice'));
      if(phase.evidence_ids.length){const details=node('details');details.append(node('summary','Saved evidence · '+phase.evidence_ids.length+(phase.evidence_ids.length===1?' reference':' references')));refs(details,phase.evidence_ids);content.append(details);}else content.append(node('p','No standalone export located; see Gaps & custody.','journey-small'));item.append(serial,content);body.append(item);}
    body.append(node('h2','Acceptance, publication and subsequent editions'));
    for(const edition of catalogue.editions){const item=node('details',undefined,'journey-record');item.append(node('summary',edition.id),node('pre',edition.recorded_summary));refs(item,edition.evidence_ids);body.append(item);}
    body.append(node('h2','Merged source history'),node('p','Commit timestamps identify source events, not approval times or current operating acceptance.','journey-small'));
    for(const event of catalogue.source_events){const item=node('div',undefined,'journey-record');item.append(link(event.title,'https://github.com/moeintel/saqr/commit/'+event.commit),node('p',event.commit_timestamp+' · '+event.commit,'journey-meta'));body.append(item);}return body;
  }
  function renderLedgers(){const body=node('div');body.append(node('h2','Original and successor ledgers'),node('p','Identical copies share one byte-version entry. The preserved F01–F56 and 32-decision records are historical; the current complete checklist remains in Professor Handoff.'));
    for(const ledger of catalogue.ledgers){const item=node('details',undefined,'journey-record');item.append(node('summary',ledger.version),node('p',ledger.status||'Dated ledger record.'),node('code',ledger.sha256));refs(item,ledger.evidence_ids);for(const reference of ledger.hash_references||[]){const prior=catalogue.ledgers.find(row=>row.sha256===reference.ledger_sha256);item.append(node('p',reference.field+' · '+(prior?.version||'Declared identity outside this version list'),'journey-small'),node('code',reference.ledger_sha256));if(prior)refs(item,prior.evidence_ids);}if(!ledger.hash_references?.length)item.append(node('p','No predecessor-ledger hash is declared in this file. Recorded version and archive custody are retained without inventing a hash chain.','journey-small'));body.append(item);}return body;
  }
  function renderGaps(){const body=node('div');body.append(node('h2','Completeness and evidence custody'),node('p',catalogue.scope));
    const verified=catalogue.verification;body.append(node('p',verified.archive_reference_checks+' declared archive references match their manifests, including declared aliases. This verifies bytes; it does not approve external sharing.'));
    if(verified.withheld_changed_diagnostics)body.append(node('p',verified.withheld_changed_diagnostics+' ongoing process diagnostic changed after the catalogue cutoff. Its recorded identity remains catalogued; the changing body is withheld and is not a completed test run.','journey-notice'));
    for(const missing of catalogue.missing_originals)body.append(node('p',missing,'journey-notice'));
    body.append(node('h3','Earlier filemap identities'));
    for(const row of catalogue.discrepancies){const item=node('details',undefined,'journey-record');item.append(node('summary',row.phase+' · '+row.name),node('p','Earlier SHA-256: '+row.declared_sha256,'journey-meta'),node('p','Final SHA-256: '+row.final_sha256,'journey-meta'),node('p',row.earlier_bytes_located?'Matching earlier bytes were located and remain preserved.':'Matching earlier bytes were not located in the audited trees. The earlier declared identity is retained explicitly.','journey-small'));if(row.evidence_id)refs(item,[row.evidence_id]);body.append(item);}
    body.append(node('p',verified.source_filemap_results.no_declared_hash+' original filemap records contain no declared hash. They remain metadata-only historical records, not failed digest comparisons.','journey-small'),node('p','Source copies, generated test data and identical log/XML bytes do not count as additional runs. Historical failures and the original unknown operation retain their recorded outcomes.','journey-small'));return body;
  }
  function paintLibrary(){results.replaceChildren();const list=filtered.slice(page*40,page*40+40),table=node('table',undefined,'journey-table'),head=node('thead'),line=node('tr');for(const text of ['Saved record','Type / phase','Identity / access'])line.append(node('th',text));head.append(line);table.append(head);const body=node('tbody');
    for(const shared of list){const own=privateEntries?.get(shared.id),row=node('tr'),name=node('th'),type=node('td',shared.kind.replaceAll('_',' ')+' · '+shared.phase),access=node('td');name.setAttribute('scope','row');name.append(own?evidenceLink(shared.id,own.name):node('span',shared.label));if(own)name.append(node('span',own.path,'journey-path'));access.append(node('code',own?.sha256||shared.id),node('span',own?.access||'Owner-only reference','journey-path'));row.append(name,type,access);body.append(row);}table.append(body);results.append(table);
    summary.textContent=filtered.length+' matching references · '+catalogue.evidence.length+' total catalogue records';position.textContent=filtered.length?String(page*40+1)+'–'+Math.min(page*40+40,filtered.length):'No matches';previous.disabled=page===0;next.disabled=(page+1)*40>=filtered.length;
  }
  function filter(){const query=search.value.trim().toLowerCase();filtered=catalogue.evidence.filter(row=>{const own=privateEntries?.get(row.id);return (!kind.value||row.kind===kind.value)&&(!query||(own?own.name+' '+own.path+' '+own.sha256:row.label+' '+row.id).toLowerCase().includes(query));});page=0;paintLibrary();}
  const controls=node('div',undefined,'journey-search');search.type='search';search.placeholder='Find a sprint, report, ledger or log';search.setAttribute('aria-label','Search journey evidence');kind.setAttribute('aria-label','Evidence type');
  for(const [value,label]of [['','All records'],...Object.keys(catalogue.verification.kinds).map(value=>[value,value.replaceAll('_',' ')])]){const option=node('option',label);option.value=value;kind.append(option);}controls.append(search,kind,openArchive);search.addEventListener('input',filter,{signal:listeners.signal});kind.addEventListener('change',filter,{signal:listeners.signal});
  const pages=node('div',undefined,'journey-pages'),position=node('span',undefined,'journey-meta'),previous=button('Previous',()=>{--page;paintLibrary();}),next=button('Next',()=>{++page;paintLibrary();});pages.append(previous,position,next);
  library.append(node('h2','Every located evidence reference'),ownerState,controls,summary,results,pages);filter();
  async function openOwnerArchive(){if(!active||destroyed)return;const epoch=++ownerEpoch;ownerController?.abort();ownerController=new win.AbortController();openArchive.disabled=true;ownerState.textContent='Opening the configured owner catalogue…';
    try{const response=await fetch('/api/refactor-journey/catalogue',{credentials:'same-origin',cache:'no-store',signal:ownerController.signal});if(!response.ok)throw new Error(response.status===403?'The raw engineering archive is restricted to its local owner.':'The owner archive is not configured for this instance.');const payload=await response.json();if(destroyed||!active||epoch!==ownerEpoch)return;privateEntries=validateOwnerCatalogue(payload,hash,catalogue);ownerState.textContent='Exact owner catalogue opened. Choose a saved record to read its verified bytes.';refreshBodies();filter();}
    catch(error){if(ownerController.signal.aborted||destroyed||!active||epoch!==ownerEpoch)return;privateEntries=null;ownerState.textContent=error.message;filter();}
    finally{if(!destroyed&&epoch===ownerEpoch)openArchive.disabled=false;}}
  function refreshBodies(){bodies.get('journey')?.replaceChildren(renderJourney());bodies.get('ledgers')?.replaceChildren(renderLedgers());bodies.get('gaps')?.replaceChildren(renderGaps());}
  for(const [id,label]of [['journey','Journey'],['ledgers','Ledger lineage'],['evidence','Evidence library'],['gaps','Gaps & custody']]){const b=button(label,()=>go(id));b.id='journey-tab-'+id;b.dataset.journeySection=id;b.setAttribute('role','tab');b.setAttribute('aria-controls','journey-panel-'+id);nav.append(b);tabs.set(id,b);const body=node('section');body.id='journey-panel-'+id;body.setAttribute('role','tabpanel');body.setAttribute('aria-labelledby',b.id);bodies.set(id,body);}
  bodies.get('evidence').append(library);refreshBodies();article.append(nav,...bodies.values());
  const footer=node('p',undefined,'journey-links');footer.append(link('Current Professor Handoff','/src/ai-project/index.html#view=projects&project=professor-handoff&section=checklist'),link('Implementation status','/api/documentation/docs/implementation-status.md'));article.append(footer);
  const notice=node('p',undefined,'journey-notice');article.insertBefore(notice,nav);
  function select(value){const known=sections.includes(value);current=known?value:'journey';notice.hidden=known;notice.textContent=known?'':'That register is unavailable. Journey is shown.';for(const [id,body]of bodies){body.hidden=id!==current;tabs.get(id).setAttribute('aria-selected',String(id===current));tabs.get(id).tabIndex=id===current?0:-1;}}
  function go(value){if(!active)return;select(value);onNavigate(current);tabs.get(current).focus({preventScroll:true});}
  nav.addEventListener('keydown',event=>{const tab=event.target.closest('[data-journey-section]');if(!tab)return;const id=refactorSectionTarget(tab.dataset.journeySection,event.key);if(id){event.preventDefault();event.stopPropagation();go(id);}},{signal:listeners.signal});
  select(section);root.replaceChildren(style,article);
  return {select,focus(){if(active)title.focus({preventScroll:true});},setActive(value){active=Boolean(value)&&!destroyed;if(active){refreshStatus();}else{++statusEpoch;statusController?.abort();statusCount.textContent='Open this view to refresh';statusNotice.hidden=true;++ownerEpoch;ownerController?.abort();privateEntries=null;search.value='';ownerState.textContent='Raw archive evidence requires its separately configured local owner.';openArchive.disabled=false;refreshBodies();filter();}},destroy(){destroyed=true;active=false;controller.abort();ownerController?.abort();statusController?.abort();listeners.abort();root.replaceChildren();}};
}

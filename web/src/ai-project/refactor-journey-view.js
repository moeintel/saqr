import {projectDocumentHash} from './project-document-navigation.js';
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

export function validateJourneyPresentation(value,catalogue) {
  if(value?.schema_version!=='saqr-refactor-presentation-v1'||!text(value.title)||!text(value.intro)
    ||!digest(value.historical_catalogue_sha256)||value.canonical_ledger_sha256!==catalogue.canonical_ledger_sha256
    ||!Array.isArray(value.chapters)||value.chapters.length!==6)throw new Error('The presentation summary is incomplete.');
  const phases=new Set(catalogue.phases.map(row=>row.id)),editions=new Set(catalogue.editions.map(row=>row.id)),seen=new Set(),covered=new Set();
  for(const row of value.chapters){
    if(!text(row.id)||seen.has(row.id)||!['period','label','headline','change','value','proof','limit'].every(key=>text(row[key]))
      ||!Array.isArray(row.technical)||!row.technical.length||row.technical.some(item=>!text(item))
      ||!Array.isArray(row.phase_ids)||new Set(row.phase_ids).size!==row.phase_ids.length||row.phase_ids.some(id=>!phases.has(id)||covered.has(id))
      ||!Array.isArray(row.edition_ids)||row.edition_ids.some(id=>!editions.has(id))
      ||!Array.isArray(row.links)||row.links.some(item=>!text(item.label)||!text(item.href)||!(/^(?:\/(?!\/)|https:\/\/github\.com\/moeintel\/saqr\/)/.test(item.href))))throw new Error('The presentation references are invalid.');
    seen.add(row.id);for(const id of row.phase_ids)covered.add(id);
  }
  if(covered.size!==phases.size)throw new Error('The presentation omits a historical phase.');
  const followup=value.followup;
  if(!/^[a-f0-9]{40}$/.test(followup?.source_commit)||!digest(followup.source_sha256)
    ||!Number.isSafeInteger(followup.ci_run)||![followup.backend_passed,followup.backend_skipped,followup.frontend_passed].every(n=>Number.isSafeInteger(n)&&n>=0))throw new Error('The dated follow-up evidence is incomplete.');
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

export async function mountRefactorJourney(host,{section='journey',embedded=false,signal,onNavigate=()=>{}}={}) {
  const owner=host.ownerDocument,win=owner.defaultView;
  const controller=new win.AbortController();signal?.addEventListener('abort',()=>controller.abort(),{once:true});
  const [response,statusResponse,cssResponse,presentationResponse]=await Promise.all([
    fetch(new URL('./assets/refactor-journey/catalogue.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
    fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
    fetch(new URL('./refactor-journey-view.css',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}),
    fetch(new URL('./assets/refactor-journey/presentation.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:controller.signal}).catch(()=>null),
  ]);
  if(!response.ok||!statusResponse.ok||!cssResponse.ok)throw new Error('The saved refactor journey could not be loaded.');
  const raw=await response.text(),catalogue=validateRefactorJourney(JSON.parse(raw));
  const hash=[...new Uint8Array(await win.crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw)))].map(x=>x.toString(16).padStart(2,'0')).join('');
  const status=validateHandoffStatus(await statusResponse.json()),css=await cssResponse.text();
  let presentation=null;
  if(presentationResponse?.ok){try{presentation=validateJourneyPresentation(await presentationResponse.json(),catalogue);if(presentation.historical_catalogue_sha256!==hash)presentation=null;}catch{presentation=null;}}
  if(controller.signal.aborted)throw new win.DOMException('Document opening was cancelled.','AbortError');
  const root=host.shadowRoot||host.attachShadow({mode:'open'}),listeners=new win.AbortController();
  const node=(tag,value,className)=>{const n=owner.createElement(tag);if(value!==undefined)n.textContent=value;if(className)n.className=className;return n;};
  const button=(label,action)=>{const b=node('button',label);b.type='button';b.addEventListener('click',action,{signal:listeners.signal});return b;};
  const link=(label,path)=>{const a=node('a',label);a.href=new URL(path,win.location.origin).href;a.target='_blank';a.rel='noopener';return a;};
  const style=node('style');style.textContent=css;
  const article=node('article',undefined,'journey-reader'+(embedded?' is-embedded':'')),header=node('header',undefined,'journey-header'),title=node('h1','Refactor journey');title.tabIndex=-1;
  const titleGroup=node('div');title.textContent=presentation?.title||'Refactor journey';titleGroup.append(node('p','SAQR / MY BUILD JOURNEY','journey-kicker'),title);header.append(titleGroup);article.append(header,
    node('p',presentation?.intro||'The locked architecture, every located sprint and ledger update, and saved evidence through the recorded local repairs.','journey-intro'));
  const identity=node('dl',undefined,'journey-identity');
  for(const [label,value]of [['Starting plan','32 design choices'],['Project checklist',status.done.length+' Done / '+status.remaining.length+' Remaining'],['Submission evidence',presentation?.followup?.date||catalogue.recorded_on]]){const group=node('div');group.append(node('dt',label),node('dd',value));identity.append(group);}article.append(identity);
  const statusCount=identity.children[1].querySelector('dd'),statusNotice=node('p',undefined,'journey-notice');statusNotice.setAttribute('role','status');statusNotice.hidden=true;article.append(statusNotice);
  const refreshStatus=async()=>{const epoch=++statusEpoch;statusController?.abort();const pending=new win.AbortController();statusController=pending;statusCount.textContent='Loading published checklist…';statusNotice.hidden=true;
    try{const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:pending.signal});if(!response.ok)throw new Error();const latest=validateHandoffStatus(await response.json());if(destroyed||!active||epoch!==statusEpoch||pending.signal.aborted)return;statusCount.textContent=latest.done.length+' Done / '+latest.remaining.length+' Remaining';statusNotice.hidden=latest.canonical_ledger_sha256===catalogue.canonical_ledger_sha256;statusNotice.textContent='A different checklist is published. This catalogue retains its recorded cutoff; read Professor Handoff for the current published position.';}
    catch{if(!destroyed&&active&&epoch===statusEpoch&&!pending.signal.aborted){statusCount.textContent='Unavailable';statusNotice.hidden=false;statusNotice.textContent='Current published counts are withheld because the checklist could not be refreshed. The saved journey remains available.';}}};
  const nav=node('nav',undefined,'journey-section-links');nav.setAttribute('aria-label','On this page');nav.append(node('span','On this page','journey-small'));
  const bodies=new Map(),bodyContents=new Map(),sectionLinks=new Map();let current='journey',active=false,destroyed=false,privateEntries=null,ownerController=null,ownerEpoch=0,statusController=null,statusEpoch=0;
  const ownerState=node('p','Raw archive evidence requires its separately configured local owner.','journey-small');
  const library=node('section'),search=node('input'),kind=node('select'),summary=node('p',undefined,'journey-small'),results=node('div');
  let page=0,filtered=[];
  const openArchive=button('Open owner archive',openOwnerArchive);openArchive.title='Read the exact local owner catalogue. Raw files open only when you choose an evidence link.';
  function evidenceLink(id,label='Open evidence'){
    const record=privateEntries?.get(id);if(record?.download_allowed)return link(label,'/api/refactor-journey/evidence/'+id);
    const unavailable=node('span',record?label:'Owner archive','journey-restricted');unavailable.tabIndex=0;unavailable.title=record?(record.body_withheld_reason||'This archived reference is catalogued without a body route.'):'Open the configured owner archive in Evidence library to reach this exact saved record.';return unavailable;
  }
  function refs(parent,ids){const links=node('div',undefined,'journey-links');for(const id of ids){const record=privateEntries?.get(id);links.append(evidenceLink(id,record?.name||'Saved evidence'));}parent.append(links);}
  function renderCompleteJourney(){const body=node('div');body.append(node('h2','From the architecture lock'),node('p',catalogue.anchor.date_boundary,'journey-small'));const authority=node('div',undefined,'journey-record');authority.append(node('p',catalogue.anchor.title,'journey-small'),node('code',catalogue.anchor.sha256));refs(authority,[catalogue.anchor.evidence_id]);body.append(authority);
    for(const phase of catalogue.phases){const item=node('section',undefined,'journey-phase'),serial=node('span',String(phase.number).padStart(2,'0'),'journey-serial'),content=node('div');content.append(node('h3',phase.title),node('p',phase.recorded_outcome),node('p',phase.authority,'journey-small'));
      if(phase.snapshot_discrepancy)content.append(node('p','The preserved Sprint 05 index and filemap include earlier identities. Gaps & custody lists each discrepancy separately from the matching final archive.','journey-notice'));
      if(phase.evidence_ids.length){const details=node('details');details.append(node('summary','Saved evidence · '+phase.evidence_ids.length+(phase.evidence_ids.length===1?' reference':' references')));refs(details,phase.evidence_ids);content.append(details);}else content.append(node('p','No standalone export located; see Gaps & custody.','journey-small'));item.append(serial,content);body.append(item);}
    body.append(node('h2','Acceptance, publication and subsequent editions'));
    for(const edition of catalogue.editions){const item=node('details',undefined,'journey-record');item.append(node('summary',edition.id),node('pre',edition.recorded_summary));refs(item,edition.evidence_ids);body.append(item);}
    body.append(node('h2','Merged source history'),node('p','Commit timestamps identify source events, not approval times or current operating acceptance.','journey-small'));
    for(const event of catalogue.source_events){const item=node('div',undefined,'journey-record');item.append(link(event.title,'https://github.com/moeintel/saqr/commit/'+event.commit),node('p',event.commit_timestamp+' · '+event.commit,'journey-meta'));body.append(item);}return body;
  }
  function renderJourney(){
    if(!presentation){const fallback=renderCompleteJourney();fallback.prepend(node('p','The presentation summary is unavailable. The complete saved journey is shown.','journey-notice'));return fallback;}
    const body=node('div'),timeline=node('ol',undefined,'journey-timeline');timeline.setAttribute('aria-label','Engineering timeline');
    for(const [index,row]of presentation.chapters.entries()){
      const stage=node('li',undefined,'journey-stage');stage.id='journey-stage-'+row.id;
      const marker=node('div',undefined,'journey-stage-marker');marker.append(node('span',String(index+1).padStart(2,'0'),'journey-stage-number'),node('p',row.period,'journey-stage-period'),node('strong',row.label,'journey-stage-label'));
      const content=node('section',undefined,'journey-stage-content'),heading=node('h2',row.headline);heading.id='journey-stage-heading-'+row.id;content.setAttribute('aria-labelledby',heading.id);content.append(heading);
      const explanation=node('div',undefined,'journey-explanation'),change=node('div'),result=node('div');change.append(node('h3','What changed'),node('p',row.change));result.append(node('h3','Why it matters'),node('p',row.value));explanation.append(change,result);content.append(explanation);
      const proof=node('div',undefined,'journey-stage-proof');proof.append(node('span','Result','journey-proof-label'),node('p',row.proof));content.append(proof);
      const boundary=node('p',undefined,'journey-boundary');boundary.append(node('strong','Keep in mind · '),owner.createTextNode(row.limit));content.append(boundary);
      if(row.links.length){const links=node('div',undefined,'journey-links');for(const item of row.links)links.append(link(item.label,item.href));content.append(links);}
      const details=node('details',undefined,'journey-chapter-records');details.append(node('summary','Details and saved records'));
      const technical=node('ul',undefined,'journey-technical');for(const item of row.technical)technical.append(node('li',item));details.append(technical);
      for(const id of row.phase_ids){const record=catalogue.phases.find(item=>item.id===id),item=node('div',undefined,'journey-record');item.append(node('h3',record.title),node('p',record.recorded_outcome),node('p',record.authority,'journey-small'));refs(item,record.evidence_ids);details.append(item);}
      for(const id of row.edition_ids){const record=catalogue.editions.find(item=>item.id===id),item=node('details',undefined,'journey-record');item.append(node('summary',record.id),node('pre',record.recorded_summary));refs(item,record.evidence_ids);details.append(item);}
      content.append(details);stage.append(marker,content);timeline.append(stage);
    }
    body.append(timeline);
    const archive=node('details',undefined,'journey-complete-register');archive.append(node('summary','Full saved history · '+catalogue.phases.length+' phases / '+catalogue.editions.length+' editions / '+catalogue.source_events.length+' source updates'),node('p','Archive cutoff: '+catalogue.recorded_on+'. The separate 10 December milestone links its own published source and hosted evidence.','journey-small'),renderCompleteJourney());body.append(archive);return body;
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
  function refreshBodies(){bodyContents.get('journey')?.replaceChildren(renderJourney());bodyContents.get('ledgers')?.replaceChildren(renderLedgers());bodyContents.get('gaps')?.replaceChildren(renderGaps());}
  for(const [id,label]of [['journey','My journey'],['ledgers','Progress records'],['evidence','Saved evidence'],['gaps','Missing records']]){
    const a=node('a',label);a.id='journey-link-'+id;a.href=projectDocumentHash('refactor-journey',id);a.addEventListener('click',event=>{event.preventDefault();go(id);},{signal:listeners.signal});nav.append(a);sectionLinks.set(id,a);
    const body=node(id==='journey'?'section':'details',undefined,id==='journey'?'journey-overview':'journey-inline-register');body.id='journey-panel-'+id;
    if(id==='journey'){bodyContents.set(id,body);}else{
      const count=id==='ledgers'?catalogue.ledgers.length+' versions':id==='evidence'?catalogue.evidence.length.toLocaleString('en')+' references':'Gaps in the saved history';
      body.append(node('summary',label+' · '+count));const contents=node('div',undefined,'journey-register-body');body.append(contents);bodyContents.set(id,contents);
    }
    bodies.set(id,body);
  }
  bodyContents.get('evidence').append(library);refreshBodies();article.append(nav,...bodies.values());
  const footer=node('p',undefined,'journey-links');footer.append(link('Full master checklist','/src/ai-project/index.html#view=projects&project=software-review&topic=handoff-checklist'),link('Implementation status','/api/documentation/docs/implementation-status.md'));article.append(footer);
  const notice=node('p',undefined,'journey-notice');article.insertBefore(notice,nav);
  function select(value){
    const known=sections.includes(value);current=known?value:'journey';notice.hidden=known;notice.textContent=known?'':'That register is unavailable. The complete journey is shown.';
    if(current!=='journey')bodies.get(current).open=true;
    for(const [id,a]of sectionLinks){if(id===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}
  }
  function focusCurrent(){const target=current==='journey'?title:bodies.get(current).querySelector('summary');target.focus({preventScroll:true});if(current!=='journey')bodies.get(current).scrollIntoView({block:'start',behavior:'instant'});}
  function go(value){if(!active)return;select(value);onNavigate(current);focusCurrent();if(current==='journey')bodies.get(current).scrollIntoView({block:'start',behavior:'instant'});}
  select(section);root.replaceChildren(style,article);
  return {select,focus(){if(active)focusCurrent();},setActive(value){active=Boolean(value)&&!destroyed;if(active){refreshStatus();}else{++statusEpoch;statusController?.abort();statusCount.textContent='Open this view to refresh';statusNotice.hidden=true;++ownerEpoch;ownerController?.abort();privateEntries=null;search.value='';ownerState.textContent='Raw archive evidence requires its separately configured local owner.';openArchive.disabled=false;refreshBodies();filter();}},destroy(){destroyed=true;active=false;controller.abort();ownerController?.abort();statusController?.abort();listeners.abort();root.replaceChildren();}};
}

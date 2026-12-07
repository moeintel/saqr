export function validateHandoff(payload) {
  if(payload?.schema_version!=='handoff-reader-v2'||payload.source_path!=='docs/handoff/index.html'
    ||!['source_sha256','guide_sha256'].every(key=>/^[a-f0-9]{64}$/.test(payload[key]))
    ||!['introduction_html','resources_html','preface'].every(key=>typeof payload[key]==='string')
    ||!Array.isArray(payload.sections)||!payload.sections.length
    ||payload.sections.some(item=>typeof item.id!=='string'||!/^[-a-z0-9]+$/.test(item.id)||typeof item.label!=='string'||!item.label.trim()||typeof item.heading!=='string'||typeof item.text!=='string'||!Array.isArray(item.blocks)||!item.blocks.length
      ||item.blocks.some(block=>!['prose','command'].includes(block.type)||typeof block.text!=='string'||!block.text)
      ||item.heading+'\n'+item.blocks.map(block=>block.text).join('')!==item.text)
    ||new Set(payload.sections.map(item=>item.id)).size!==payload.sections.length)throw new Error('The saved handoff guide is incomplete.');
  return payload;
}

// Both display types use text nodes. Source text can never become active document markup.
export function handoffSection(owner,item) {
  const content=owner.createElement('section');content.className='handoff-stage';content.id='handoff-'+item.id;content.setAttribute('aria-labelledby',content.id+'-title');
  const title=owner.createElement('h2');title.id=content.id+'-title';title.tabIndex=-1;title.textContent=item.heading;
  const body=owner.createElement('div');body.className='handoff-stage-body';
  for(const block of item.blocks) {
    const node=owner.createElement(block.type==='command'?'pre':'p');node.className='handoff-'+block.type;
    if(block.type==='command') {const code=owner.createElement('code');code.textContent=block.text;node.append(code);}
    else node.textContent=block.text;
    body.append(node);
  }
  content.append(title,body);return content;
}

export function handoffSectionNavigation(ids,current) {
  const index=ids.indexOf(current);
  return index<0?null:{index,previous:ids[index-1]??null,next:ids[index+1]??null};
}

export function handoffSectionTarget(ids,current,key) {
  if(key==='Home')return ids[0]??null;
  if(key==='End')return ids.at(-1)??null;
  if(!['ArrowLeft','ArrowRight'].includes(key))return null;
  return handoffSectionNavigation(ids,current)?.[key==='ArrowLeft'?'previous':'next']??null;
}

export function handoffLink(value,origin) {
  const url=new URL(value,origin+'/api/documentation/docs/handoff/index.html');
  if(!['http:','https:'].includes(url.protocol))throw new Error('The handoff guide contains an unsupported link.');
  return url.href;
}

export function validateHandoffStatus(value) {
  const text=x=>typeof x==='string'&&Boolean(x.trim()),sha=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
  const rows=(xs,fields)=>Array.isArray(xs)&&xs.every(row=>row&&fields.every(key=>text(row[key])));
  if(value?.schema_version!=='handoff-status-v1'||value.selected_by!=='docs/software-review/content.json'
    ||typeof value.source_path!=='string'||!/^docs\/reference\/[a-z0-9-]+\/status\.json$/.test(value.source_path)
    ||!['source_sha256','selector_sha256','canonical_ledger_sha256'].every(key=>sha(value[key]))
    ||!['date_label','status','verification','comparison_summary','quality_boundary','receiving_machine','deployment_boundary'].every(key=>text(value[key]))
    ||!rows(value.done,['id','item','outcome'])||!rows(value.remaining,['id','item','current','next_action','required_evidence'])
    ||!rows(value.groups,['id','title','missing','impact','next_action'])
    ||!rows(value.areas,['area','status','limit','business_impact','next_action','required_gate_evidence']))throw new Error('Current handoff status is incomplete; its counts and priorities are withheld.');
  const ids=[...value.done,...value.remaining].map(row=>row.id);
  if(new Set(ids).size!==ids.length||new Set(value.groups.map(row=>row.id)).size!==value.groups.length
    ||new Set(value.areas.map(row=>row.area)).size!==value.areas.length)throw new Error('Current handoff status contains duplicate records.');
  return value;
}

// Presentation order only. Every source record, including future unfamiliar IDs, remains visible.
const priorityOrder=['DEP-07','EVAL-01','DEP-05','HISTORICAL-TEST-UNCERTAINTY','DEP-06','RES-01','RES-02','DEP-03'];
const priorityNames={'DEP-07':'Read mixed PDFs and drawings','EVAL-01':'Useful questions and independent accuracy','DEP-05':'Normal image use and the receiving Mac','HISTORICAL-TEST-UNCERTAINTY':'Earlier request completion and billing proof'};
export function handoffPriorityRows(rows) {
  return [...rows].sort((a,b)=>{
    const rank=id=>priorityOrder.includes(id)?priorityOrder.indexOf(id):priorityOrder.length;
    return rank(a.id)-rank(b.id);
  });
}

export function handoffStatusContent(owner,source,origin) {
  const value=validateHandoffStatus(source);
  const node=(tag,text,className)=>{const el=owner.createElement(tag);if(text!==undefined)el.textContent=text;if(className)el.className=className;return el;};
  const field=(parent,label,text)=>{const p=node('p');p.append(node('strong',label+' '),node('span',text));parent.append(p);};
  const disclosure=(parent,title)=>{const detail=node('details',undefined,'handoff-detail');detail.append(node('summary',title));parent.append(detail);return detail;};
  const root=node('div',undefined,'handoff-current');
  root.append(node('p','Reviewed '+value.date_label+' · published source, not a live code audit','meta'));
  const metrics=node('dl',undefined,'handoff-metrics');
  for(const [label,count] of [['Done',value.done.length],['Remaining',value.remaining.length],['Project groups',value.groups.length],['Areas',value.areas.length]]){
    const metric=node('div');metric.append(node('dt',label),node('dd',String(count)));metrics.append(metric);
  }
  root.append(metrics,node('p','The installable demonstration is separate from reliable AI understanding and full project acceptance. Read the open work before making those claims.','handoff-boundary'));
  const remaining=node('section',undefined,'handoff-checklist');remaining.append(node('h3','Next work · in priority order'));
  handoffPriorityRows(value.remaining).forEach((row,index)=>{
    const detail=node('details',undefined,'handoff-detail');detail.setAttribute('data-handoff-remaining',row.id);
    const summary=node('summary');summary.append(node('span',String(index+1).padStart(2,'0'),'handoff-number'),node('span',priorityNames[row.id]||row.item,'handoff-item-title'),node('span','OPEN','handoff-stamp open'));
    detail.append(summary);field(detail,'Current position.',row.current);field(detail,'Next action.',row.next_action);field(detail,'Evidence needed.',row.required_evidence);
    detail.append(node('p',row.id+' · '+row.item,'meta'));remaining.append(detail);
  });
  root.append(remaining);
  const completed=disclosure(root,'Completed software · '+value.done.length+' items');
  for(const row of value.done){const item=node('section',undefined,'handoff-completed-item');item.setAttribute('data-handoff-done',row.id);const heading=node('h4');heading.append(node('span','DONE','handoff-stamp'),node('span',row.item));item.append(heading,node('p',row.outcome));completed.append(item);}
  const groups=disclosure(root,'Full project · '+value.groups.length+' groups and '+value.areas.length+' areas');
  for(const row of value.groups){const detail=disclosure(groups,row.title);detail.setAttribute('data-handoff-group',row.id);field(detail,'Missing.',row.missing);field(detail,'Business impact.',row.impact);field(detail,'Next action.',row.next_action);}
  const areas=disclosure(groups,'All delivery and evaluation areas');
  for(const row of value.areas){const detail=disclosure(areas,row.area);detail.setAttribute('data-handoff-area',row.area);field(detail,'Recorded state.',row.status);field(detail,'Current limit.',row.limit);field(detail,'Business impact.',row.business_impact);field(detail,'Next action.',row.next_action);field(detail,'Evidence needed.',row.required_gate_evidence);}
  const evidence=disclosure(root,'Verification, source and evidence limits');
  for(const [label,text] of [['Software verification.',value.verification],['Actual known-source comparison.',value.comparison_summary],['Quality boundary.',value.quality_boundary],['Receiving machine.',value.receiving_machine],['Deployment.',value.deployment_boundary]])field(evidence,label,text);
  evidence.append(node('p','Status SHA-256 · '+value.source_sha256,'meta'),node('p','Master ledger SHA-256 · '+value.canonical_ledger_sha256,'meta'));
  const links=node('p',undefined,'handoff-source-links');
  for(const [label,path] of [['Full Software Review','/src/ai-project/index.html#view=projects&project=software-review&topic=project'],['Reviewed status source','/api/documentation/'+value.source_path]]){const a=node('a',label);a.href=new URL(path,origin).href;links.append(a);}
  root.append(links);return root;
}

function fragment(markup,owner,origin) {
  const template=owner.createElement('template');template.innerHTML=markup;
  const tags=new Set(['P','H1','H2','A','STRONG','EM','CODE','BR']);
  for(const node of template.content.querySelectorAll('*')) {
    if(!tags.has(node.tagName)||[...node.attributes].some(attr=>!['class','href','title'].includes(attr.name)))throw new Error('The handoff guide contains unsupported document markup.');
    if(node.hasAttribute('href')&&node.tagName!=='A')throw new Error('The handoff guide contains an unsupported link.');
    if(node.tagName==='A') {node.href=handoffLink(node.getAttribute('href'),origin);node.target='_blank';node.rel='noopener';}
  }
  return template.content;
}

// Static source only. Original guide lines are text, never executable command controls.
export async function mountProfessorHandoff(host,{section='status',onNavigate=()=>{},signal}={}) {
  const owner=host.ownerDocument,win=owner.defaultView;
  const [payload,css]=await Promise.all([
    fetch(new URL('./assets/handoff/content.json',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The saved handoff guide could not be loaded.');return validateHandoff(await response.json());}),
    fetch(new URL('./handoff-view.css',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The handoff stylesheet could not be loaded.');return response.text();}),
  ]);
  signal?.throwIfAborted();
  // Validate both source fragments before publishing any part of the guide.
  const intro=fragment(payload.introduction_html,owner,win.location.origin),resources=fragment(payload.resources_html,owner,win.location.origin);
  const root=host.shadowRoot||host.attachShadow({mode:'open'}),listeners=new win.AbortController();
  const style=owner.createElement('style');style.textContent=css;
  const article=owner.createElement('article');article.className='handoff-reader';
  const navigation=owner.createElement('nav');navigation.className='handoff-navigation';navigation.setAttribute('aria-label','Handoff section navigation');
  navigation.innerHTML='<label for="handoff-section">Section</label><select id="handoff-section"></select><div class="handoff-direction"><button type="button" data-direction="previous" aria-label="Previous section">←</button><span data-position aria-live="polite"></span><button type="button" data-direction="next" aria-label="Next section">→</button></div>';
  const selector=navigation.querySelector('select'),previous=navigation.querySelector('[data-direction="previous"]'),next=navigation.querySelector('[data-direction="next"]'),position=navigation.querySelector('[data-position]');
  const notice=owner.createElement('p');notice.className='handoff-route-notice';notice.setAttribute('role','status');notice.hidden=true;
  const preface=owner.createElement('p');preface.className='handoff-preface';preface.textContent=payload.preface;
  const title=owner.createElement('h1');title.textContent='Professor handoff';
  const subtitle=owner.createElement('p');subtitle.className='handoff-subtitle';subtitle.textContent='Current priorities, checked software and the exact installation guide.';
  article.append(title,subtitle,navigation,notice);
  const sections=new Map();
  const statusSection=owner.createElement('section');statusSection.id='handoff-status';statusSection.className='handoff-status';
  const statusHeader=owner.createElement('div');statusHeader.className='handoff-status-header';
  const statusTitle=owner.createElement('h2');statusTitle.textContent='Current priorities';statusTitle.tabIndex=-1;
  const refresh=owner.createElement('button');refresh.type='button';refresh.className='handoff-refresh';refresh.textContent='Refresh status';
  statusHeader.append(statusTitle,refresh);
  const refreshNote=owner.createElement('p');refreshNote.className='handoff-refresh-note';refreshNote.textContent='Reloads the latest published checklist when this tab opens. Source review dates stay visible; refreshing does not audit code or run AI.';
  const statusBody=owner.createElement('div');
  statusSection.append(statusHeader,refreshNote,statusBody);article.append(statusSection);
  const statusOption=owner.createElement('option');statusOption.value='status';statusOption.textContent='Current priorities';selector.append(statusOption);sections.set('status',statusSection);
  const sourceIntro=owner.createElement('details');sourceIntro.className='handoff-source-introduction';
  const introSummary=owner.createElement('summary');introSummary.textContent='Demonstration scope and original guide introduction';sourceIntro.append(introSummary,intro,preface);
  for(const item of payload.sections) {
    const option=owner.createElement('option');option.value=item.id;option.textContent=item.label;selector.append(option);
    const content=handoffSection(owner,item);if(item.id==='install')content.querySelector('.handoff-stage-body').prepend(sourceIntro);article.append(content);sections.set(item.id,content);
  }
  const links=owner.createElement('footer');links.className='handoff-resources';links.append(resources);article.append(links);
  root.replaceChildren(style,article);
  const ids=[...sections.keys()];let current=ids[0],active=false,destroyed=false;
  let statusController=null,statusEpoch=0;
  async function refreshStatus() {
    const epoch=++statusEpoch;statusController?.abort();statusController=new win.AbortController();
    refresh.disabled=true;statusBody.replaceChildren();statusBody.setAttribute('aria-busy','true');
    const loading=owner.createElement('p');loading.setAttribute('role','status');loading.textContent='Loading the current published checklist…';statusBody.append(loading);
    try {
      const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:statusController.signal});
      if(!response.ok)throw new Error('The current published checklist could not be loaded.');
      const record=validateHandoffStatus(await response.json());
      if(destroyed||!active||epoch!==statusEpoch)return;
      statusBody.replaceChildren(handoffStatusContent(owner,record,win.location.origin));
    } catch(error) {
      if(destroyed||!active||epoch!==statusEpoch||statusController.signal.aborted)return;
      const failed=owner.createElement('p');failed.className='handoff-status-error';failed.setAttribute('role','alert');failed.textContent=error.message+' The complete install guide remains below. Use Refresh status to try again; no previous checklist is presented as current.';statusBody.replaceChildren(failed);
    } finally {if(!destroyed&&epoch===statusEpoch){refresh.disabled=false;statusBody.removeAttribute('aria-busy');}}
  }
  refresh.addEventListener('click',refreshStatus,{signal:listeners.signal});
  function measure(){
    if(!active||destroyed||!host.offsetWidth)return;
    const scale=host.getBoundingClientRect().width/host.offsetWidth;
    host.style.setProperty('--handoff-top',Math.max(0,owner.getElementById('workspace-header')?.getBoundingClientRect().bottom||0)/scale+'px');
  }
  function select(value,{scroll=true}={}) {
    const known=sections.has(value);current=known?value:ids[0];
    notice.hidden=known;notice.textContent=known?'':'That section is unavailable. The complete guide is shown from its first section.';
    const state=handoffSectionNavigation(ids,current);selector.value=current;previous.disabled=state.previous===null;next.disabled=state.next===null;
    position.textContent=String(state.index+1).padStart(2,'0')+' / '+ids.length;
    if(active&&scroll)sections.get(current).scrollIntoView({block:'start',behavior:'instant'});
  }
  function go(value){if(active&&value){select(value);onNavigate(current);sections.get(current).querySelector('h2').focus({preventScroll:true});}}
  navigation.addEventListener('change',event=>{if(event.target===selector)go(selector.value);},{signal:listeners.signal});
  navigation.addEventListener('click',event=>{const direction=event.target.closest('[data-direction]')?.dataset.direction;if(direction)go(handoffSectionNavigation(ids,current)?.[direction]);},{signal:listeners.signal});
  navigation.addEventListener('keydown',event=>{
    if(!event.target.closest('button')||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
    event.preventDefault();go(handoffSectionTarget(ids,current,event.key));
  },{signal:listeners.signal});
  const resize=new ResizeObserver(measure);resize.observe(host);const header=owner.getElementById('workspace-header');if(header)resize.observe(header);
  win.addEventListener('resize',measure);select(section,{scroll:false});
  return {
    select,
    setActive(value){const wasActive=active;active=Boolean(value)&&!destroyed;if(active){measure();select(current);if(!wasActive)refreshStatus();}else{++statusEpoch;statusController?.abort();}},
    focus(){if(active)sections.get(current).querySelector('h2').focus({preventScroll:true});},
    destroy(){destroyed=true;active=false;++statusEpoch;statusController?.abort();listeners.abort();resize.disconnect();win.removeEventListener('resize',measure);},
  };
}

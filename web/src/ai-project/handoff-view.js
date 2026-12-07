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
  const copy=value.presentation;
  if(copy!=null){
    const openIds=new Set(value.remaining.map(row=>row.id));
    const actions=xs=>rows(xs,['id','title','missing','impact','next_action'])&&xs.every(row=>Array.isArray(row.source_ids)&&row.source_ids.length&&row.source_ids.every(id=>openIds.has(id)))&&new Set(xs.map(row=>row.id)).size===xs.length;
    if(copy.schema_version!=='handoff-presentation-v1'||copy.source_sha256!==value.source_sha256
      ||!text(copy.headline)||!text(copy.intro)||!rows(copy.verdicts,['title','stamp','text'])
      ||!actions(copy.repairs)||!actions(copy.setup)||!actions(copy.handover))throw new Error('The plain-language summary does not match the current reviewed source.');
  }
  return value;
}

// Presentation order only. Every source record, including future unfamiliar IDs, remains visible.
const priorityOrder=['DEP-07','EVAL-01','DEP-05','HISTORICAL-TEST-UNCERTAINTY','DEP-06','RES-01','RES-02','DEP-03'];
export function handoffPriorityRows(rows) {
  return [...rows].sort((a,b)=>{
    const rank=id=>priorityOrder.includes(id)?priorityOrder.indexOf(id):priorityOrder.length;
    return rank(a.id)-rank(b.id);
  });
}

function handoffNodes(owner) {
  const node=(tag,text,className)=>{const el=owner.createElement(tag);if(text!==undefined)el.textContent=text;if(className)el.className=className;return el;};
  const field=(parent,label,text)=>{const p=node('p');p.append(node('strong',label+' '),node('span',text));parent.append(p);};
  const jump=(label,target,className='handoff-link-button')=>{const button=node('button',label,className);button.type='button';button.setAttribute('data-handoff-target',target);return button;};
  return {node,field,jump};
}

export function handoffOverviewContent(owner,source) {
  const value=validateHandoffStatus(source),{node,jump}=handoffNodes(owner),root=node('div',undefined,'handoff-overview');
  if(!value.presentation){
    root.append(node('h3','The reviewed source has changed'),node('p','The short summary needs review for this version. The full checklist contains the current exact records.'),jump('Read the current checklist','checklist'));return root;
  }
  root.append(node('h3',value.presentation.headline,'handoff-headline'),node('p',value.presentation.intro,'handoff-intro'));
  const cards=node('div',undefined,'handoff-verdicts');
  for(const item of value.presentation.verdicts){const card=node('section',undefined,'handoff-verdict');card.append(node('p',item.stamp,'handoff-stamp'),node('h4',item.title),node('p',item.text));cards.append(card);}
  root.append(cards);
  const choices=node('div',undefined,'handoff-choices');choices.append(jump('1 · See the next actions','actions','handoff-primary'),jump('2 · Install and demonstrate','install'),jump('3 · Read the full checklist','checklist'));root.append(choices);
  root.append(node('p','Research studies, deployment gates and the earlier uncertain request are listed separately in Full checklist.','handoff-small'));return root;
}

export function handoffActionsContent(owner,source) {
  const value=validateHandoffStatus(source),{node,field,jump}=handoffNodes(owner),root=node('div',undefined,'handoff-actions');
  if(!value.presentation){root.append(node('p','The source has changed. Read its current exact next actions in Full checklist.'),jump('Read current next actions','checklist'));return root;}
  for(const [key,title,description] of [['repairs','Software fixes','These are the immediate engineering repairs. They fit the locked architecture.'],['setup','Operating setup','Review capacity and permissions before the exact tested image requests run in the normal app.'],['handover','Submission checks','These are demonstration and evidence checks, separate from software defects.']]){
    if(!value.presentation[key].length)continue;
    const group=node('section',undefined,'handoff-action-group');group.append(node('h3',title),node('p',description,'handoff-small'));
    value.presentation[key].forEach((row,index)=>{
      const card=node('section',undefined,'handoff-action-card');card.setAttribute('data-handoff-action',row.id);
      const heading=node('h4');heading.append(node('span',String(index+1).padStart(2,'0'),'handoff-number'),node('span',row.title));card.append(heading);
      field(card,'What is missing.',row.missing);field(card,'Why it matters.',row.impact);field(card,'Next action.',row.next_action);
      const reference=node('button','Read the original source record →','handoff-link-button');reference.type='button';reference.setAttribute('data-handoff-record-link',row.source_ids[0]);card.append(reference);group.append(card);
    });root.append(group);
  }return root;
}

export function handoffStatusContent(owner,source,origin) {
  const value=validateHandoffStatus(source);
  const {node,field}=handoffNodes(owner);
  const disclosure=(parent,title)=>{const detail=node('details',undefined,'handoff-detail');detail.append(node('summary',title));parent.append(detail);return detail;};
  const root=node('div',undefined,'handoff-current');
  root.append(node('p','Reviewed '+value.date_label+' · published source, not a live code audit','meta'));
  const metrics=node('dl',undefined,'handoff-metrics');
  for(const [label,count] of [['Recorded Done items',value.done.length],['Recorded Remaining items',value.remaining.length]]){
    const metric=node('div');metric.append(node('dt',label),node('dd',String(count)));metrics.append(metric);
  }
  root.append(metrics,node('p','These counts describe checklist entries, not a project-completion percentage or submission approval. The records below retain the full source wording.','handoff-small'));
  const remaining=node('section',undefined,'handoff-checklist');remaining.append(node('h3','All remaining records · full programme'));
  handoffPriorityRows(value.remaining).forEach(row=>{
    const detail=node('details',undefined,'handoff-detail');detail.setAttribute('data-handoff-remaining',row.id);
    const summary=node('summary');summary.append(node('span',row.item,'handoff-item-title'),node('span','OPEN','handoff-stamp open'));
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

// Read-only views share the existing Fall document lifecycle and source projection.
export async function mountProfessorHandoff(host,{section='status',onNavigate=()=>{},signal}={}) {
  const owner=host.ownerDocument,win=owner.defaultView;
  const [payload,css]=await Promise.all([
    fetch(new URL('./assets/handoff/content.json',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The saved handoff guide could not be loaded.');return validateHandoff(await response.json());}),
    fetch(new URL('./handoff-view.css',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The handoff stylesheet could not be loaded.');return response.text();}),
  ]);
  signal?.throwIfAborted();
  const intro=fragment(payload.introduction_html,owner,win.location.origin),resources=fragment(payload.resources_html,owner,win.location.origin);
  const root=host.shadowRoot||host.attachShadow({mode:'open'}),listeners=new win.AbortController();
  const {node}=handoffNodes(owner),style=node('style',css),article=node('article',undefined,'handoff-reader');
  const header=node('header',undefined,'handoff-header'),heading=node('div');heading.append(node('p','SUBMISSION GUIDE','meta'),node('h1','Professor handoff'));
  const refresh=node('button','Refresh status','handoff-refresh');refresh.type='button';refresh.title='Reload the latest published status. This does not run AI or audit code.';
  header.append(heading,refresh);article.append(header,node('p','What works, what to fix next, and how to demonstrate the software.','handoff-subtitle'));
  const date=node('p','Loading reviewed status…','handoff-source-date');article.append(date);
  const tabs=node('nav',undefined,'handoff-tabs');tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','Professor Handoff views');
  const tabDefinitions=[['status','Overview'],['actions','Next actions'],['guide','Install & demo'],['checklist','Full checklist']];
  const views=new Map(),sections=new Map(),bodies=new Map(),buttons=new Map();
  for(const [id,label] of tabDefinitions){
    const tab=node('button',label);tab.type='button';tab.id='handoff-tab-'+id;tab.setAttribute('role','tab');tab.setAttribute('data-handoff-view',id);tab.setAttribute('aria-controls','handoff-panel-'+id);tabs.append(tab);buttons.set(id,tab);
    const view=node('section',undefined,'handoff-view');view.id='handoff-panel-'+id;view.setAttribute('role','tabpanel');view.setAttribute('aria-labelledby',tab.id);view.hidden=true;views.set(id,view);
    if(id!=='guide'){
      const title=node('h2',id==='status'?'Submission overview':id==='actions'?'What to do next':'Complete maintained checklist');title.tabIndex=-1;
      const body=node('div');view.append(title,body);bodies.set(id,body);sections.set(id,view);
    }
  }
  article.append(tabs);
  const notice=node('p',undefined,'handoff-route-notice');notice.setAttribute('role','status');notice.hidden=true;article.append(notice);
  const guide=views.get('guide'),navigation=node('nav',undefined,'handoff-navigation');navigation.setAttribute('aria-label','Handoff guide sections');
  navigation.innerHTML='<label for="handoff-section">Guide section</label><select id="handoff-section"></select><div class="handoff-direction"><button type="button" data-direction="previous" aria-label="Previous guide section">←</button><span data-position aria-live="polite"></span><button type="button" data-direction="next" aria-label="Next guide section">→</button></div>';
  const selector=navigation.querySelector('select'),previous=navigation.querySelector('[data-direction="previous"]'),next=navigation.querySelector('[data-direction="next"]'),position=navigation.querySelector('[data-position]');
  guide.append(navigation);
  const sourceIntro=node('details',undefined,'handoff-source-introduction');sourceIntro.append(node('summary','Original demonstration scope and introduction'),intro,node('p',payload.preface,'handoff-preface'));
  for(const item of payload.sections){
    const option=node('option',item.label);option.value=item.id;selector.append(option);
    const content=handoffSection(owner,item);if(item.id==='install')content.querySelector('.handoff-stage-body').prepend(sourceIntro);guide.append(content);sections.set(item.id,content);
  }
  const links=node('footer',undefined,'handoff-resources');links.append(resources);guide.append(links);
  for(const view of views.values())article.append(view);
  root.replaceChildren(style,article);
  const guideIds=payload.sections.map(item=>item.id);let current='status',lastGuide=guideIds[0],active=false,destroyed=false,statusController=null,statusEpoch=0;
  function measure(){if(active&&!destroyed&&host.offsetWidth){const scale=host.getBoundingClientRect().width/host.offsetWidth;host.style.setProperty('--handoff-top',Math.max(0,owner.getElementById('workspace-header')?.getBoundingClientRect().bottom||0)/scale+'px');}}
  function select(value,{scroll=true}={}){
    const known=sections.has(value);current=known?value:'status';const viewId=guideIds.includes(current)?'guide':current;
    notice.hidden=known;notice.textContent=known?'':'That section is unavailable. Submission overview is shown; the complete guide remains in Install & demo.';
    for(const [id,view] of views){view.hidden=id!==viewId;const tab=buttons.get(id);tab.setAttribute('aria-selected',String(id===viewId));tab.tabIndex=id===viewId?0:-1;}
    for(const id of guideIds)sections.get(id).hidden=id!==current;
    if(viewId==='guide'){lastGuide=current;const state=handoffSectionNavigation(guideIds,current);selector.value=current;previous.disabled=state.previous===null;next.disabled=state.next===null;position.textContent=String(state.index+1).padStart(2,'0')+' / '+guideIds.length;}
    if(active&&scroll)article.scrollIntoView({block:'start',behavior:'instant'});
  }
  function go(value){if(active&&value){select(value);onNavigate(current);sections.get(current).querySelector('h2').focus({preventScroll:true});}}
  tabs.addEventListener('click',event=>{const id=event.target.closest('[data-handoff-view]')?.dataset.handoffView;if(id)go(id==='guide'?lastGuide:id);},{signal:listeners.signal});
  tabs.addEventListener('keydown',event=>{
    const tab=event.target.closest('[data-handoff-view]');if(!tab||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
    event.preventDefault();event.stopPropagation();const ids=tabDefinitions.map(([id])=>id),id=handoffSectionTarget(ids,tab.dataset.handoffView,event.key);if(id){go(id==='guide'?lastGuide:id);buttons.get(id).focus({preventScroll:true});}
  },{signal:listeners.signal});
  navigation.addEventListener('change',event=>{if(event.target===selector)go(selector.value);},{signal:listeners.signal});
  navigation.addEventListener('click',event=>{const direction=event.target.closest('[data-direction]')?.dataset.direction;if(direction)go(handoffSectionNavigation(guideIds,current)?.[direction]);},{signal:listeners.signal});
  navigation.addEventListener('keydown',event=>{if(!event.target.closest('button')||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;event.preventDefault();const id=handoffSectionTarget(guideIds,current,event.key);if(id)go(id);},{signal:listeners.signal});
  article.addEventListener('click',event=>{
    const target=event.target.closest('[data-handoff-target]')?.dataset.handoffTarget;if(target){go(target);return;}
    const id=event.target.closest('[data-handoff-record-link]')?.dataset.handoffRecordLink;
    if(id){go('checklist');const record=[...root.querySelectorAll('[data-handoff-remaining]')].find(item=>item.dataset.handoffRemaining===id);if(record){record.open=true;record.scrollIntoView({block:'nearest'});record.querySelector('summary').focus({preventScroll:true});}}
  },{signal:listeners.signal});
  async function refreshStatus(){
    const epoch=++statusEpoch;statusController?.abort();statusController=new win.AbortController();refresh.disabled=true;date.textContent='Loading reviewed status…';
    for(const body of bodies.values()){const loading=node('p','Loading the current published status…');loading.setAttribute('role','status');body.setAttribute('aria-busy','true');body.replaceChildren(loading);}
    try{
      const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:statusController.signal});if(!response.ok)throw new Error('The current published status could not be loaded.');
      const record=validateHandoffStatus(await response.json());if(destroyed||!active||epoch!==statusEpoch)return;
      // Prepare every view before replacing any current content.
      const content=[handoffOverviewContent(owner,record),handoffActionsContent(owner,record),handoffStatusContent(owner,record,win.location.origin)];
      ['status','actions','checklist'].forEach((id,index)=>bodies.get(id).replaceChildren(content[index]));date.textContent='Source reviewed '+record.date_label;date.title='Review date of the shared published source. A refresh is not a new code audit.';
    }catch(error){
      if(destroyed||!active||epoch!==statusEpoch||statusController.signal.aborted)return;date.textContent='Current status unavailable';
      for(const body of bodies.values()){const failed=node('p',error.message+' Previous status is withheld. Use Refresh status to try again. The saved instructions remain in Install & demo.','handoff-status-error');failed.setAttribute('role','alert');body.replaceChildren(failed);}
    }finally{if(!destroyed&&epoch===statusEpoch){refresh.disabled=false;for(const body of bodies.values())body.removeAttribute('aria-busy');}}
  }
  refresh.addEventListener('click',refreshStatus,{signal:listeners.signal});
  const resize=new ResizeObserver(measure);resize.observe(host);const outerHeader=owner.getElementById('workspace-header');if(outerHeader)resize.observe(outerHeader);win.addEventListener('resize',measure);select(section,{scroll:false});
  return {
    select,
    setActive(value){const wasActive=active;active=Boolean(value)&&!destroyed;if(active){measure();select(current);if(!wasActive)refreshStatus();}else{++statusEpoch;statusController?.abort();}},
    focus(){if(active)sections.get(current).querySelector('h2').focus({preventScroll:true});},
    destroy(){destroyed=true;active=false;++statusEpoch;statusController?.abort();listeners.abort();resize.disconnect();win.removeEventListener('resize',measure);},
  };
}

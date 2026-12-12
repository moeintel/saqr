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

// Reviewed paragraph boundaries are formatting only. Stale or changed text falls
// back to the complete current field; it never publishes an older wording copy.
export function handoffParagraphs(value,id,key,text) {
  const layout=value.presentation?.record_paragraphs;
  const parts=layout?.source_sha256===value.source_sha256?layout.records?.[id]?.[key]:null;
  return Array.isArray(parts)&&parts.length&&parts.every(part=>typeof part==='string'&&part.length)
    &&parts.join(' ')===text?parts:[text];
}

function handoffNodes(owner) {
  const node=(tag,text,className)=>{const el=owner.createElement(tag);if(text!==undefined)el.textContent=text;if(className)el.className=className;return el;};
  const field=(parent,label,text,parts=null)=>{
    if(!parts){const p=node('p');p.append(node('strong',label+' '),node('span',text));parent.append(p);return;}
    const group=node('section',undefined,'handoff-field');group.append(node('strong',label,'handoff-field-label'));
    for(const part of parts)group.append(node('p',part));parent.append(group);
  };
  const jump=(label,target,className='handoff-link-button')=>{const button=node('button',label,className);button.type='button';button.setAttribute('data-handoff-target',target);return button;};
  return {node,field,jump};
}

function handoffTable(owner,caption,headings,rows,className='') {
  const {node}=handoffNodes(owner),table=node('table',undefined,'handoff-table '+className);
  table.append(node('caption',caption));
  const head=node('thead'),line=node('tr');
  for(const text of headings){const th=node('th',text);th.setAttribute('scope','col');line.append(th);}
  head.append(line);table.append(head);
  const body=node('tbody');
  for(const row of rows){const tr=node('tr');if(row.attribute)tr.setAttribute(...row.attribute);
    row.cells.forEach((content,index)=>{const cell=node(index===0?'th':'td');if(index===0)cell.setAttribute('scope','row');
      if(typeof content==='string')cell.textContent=content;else cell.append(content);tr.append(cell);});body.append(tr);}
  table.append(body);return table;
}

function handoffRecordHeading(owner,label,id,stamp='OPEN',serial=null) {
  const {node}=handoffNodes(owner),wrap=node('div',undefined,'handoff-record-heading');
  const badge=node('span',stamp,'handoff-stamp '+(stamp==='OPEN'?'open':'recorded'));
  if(serial!==null){const top=node('div',undefined,'handoff-record-top');top.append(node('span',String(serial).padStart(2,'0'),'handoff-record-serial'),badge);wrap.append(top);}
  else wrap.append(badge);
  wrap.append(node('strong',label));
  if(id)wrap.append(node('span',id,'meta'));return wrap;
}

export function handoffOverviewContent(owner,source) {
  const value=validateHandoffStatus(source),{node,jump}=handoffNodes(owner),root=node('div',undefined,'handoff-overview');
  if(!value.presentation){root.append(node('h3','The reviewed source has changed'),node('p','The short summary needs review for this version. The full checklist contains the current exact records.'),jump('Read the current checklist','checklist'));return root;}
  root.append(node('h3',value.presentation.headline,'handoff-headline'),node('p',value.presentation.intro,'handoff-intro'));
  const rail=node('div',undefined,'handoff-evidence-rail');rail.setAttribute('aria-label','Three distinct evidence positions; these are not a completion percentage');
  value.presentation.verdicts.forEach((item,index)=>{const card=node('section',undefined,'handoff-verdict');card.append(node('span',String(index+1).padStart(2,'0'),'handoff-rail-number'),node('p',item.stamp,'handoff-stamp'),node('h4',item.title),node('p',item.text));rail.append(card);});root.append(rail);
  const route=node('section',undefined,'handoff-route-map');route.setAttribute('aria-label','How to use this handoff');route.append(node('p','YOUR SUBMISSION PATH','handoff-kicker'));
  const steps=node('ol');
  for(const [label,description,target]of [['Check the position','Read what is demonstrated and what remains open.','actions'],['Install & demonstrate','Use the exact software archive and run the fictional walkthrough.','install'],['Keep the evidence limits','Use the complete current checklist when describing the project.','checklist']]){
    const step=node('li');step.append(jump(label,target),node('p',description));steps.append(step);
  }route.append(steps);root.append(route);
  const metrics=node('dl',undefined,'handoff-count-strip');
  for(const [count,label]of [[value.done.length,'recorded Done'],[value.remaining.length,'open records'],[value.groups.length,'project groups'],[value.areas.length,'delivery areas']]){const entry=node('div');entry.append(node('dt',label),node('dd',String(count).padStart(2,'0')));metrics.append(entry);}root.append(metrics);
  root.append(node('p','Checklist counts are not a completion percentage. Research studies, deployment gates and the earlier uncertain request remain in Full checklist.','handoff-small'));return root;
}

export function handoffActionsContent(owner,source) {
  const value=validateHandoffStatus(source),{node,field,jump}=handoffNodes(owner),root=node('div',undefined,'handoff-actions');
  if(!value.presentation){root.append(node('p','The source has changed. Read its current exact next actions in Full checklist.'),jump('Read current next actions','checklist'));return root;}
  root.append(node('p','Use these immediate actions for handover. The full programme remains in the complete checklist.','handoff-intro'));
  for(const [key,title,description]of [['repairs','Software fixes','Immediate engineering repairs within the locked architecture.'],['setup','Operating setup','Current receiving-service permissions and request capacity remain separate from software checks.'],['handover','Submission checks','Receiving-machine and evidence checks; the professor’s Mac remains NOT RUN.']]){
    if(!value.presentation[key].length)continue;
    const group=node('section',undefined,'handoff-action-group');group.append(node('h3',title),node('p',description,'handoff-small'));
    const rows=value.presentation[key].map((row,index)=>{
      const item=handoffRecordHeading(owner,row.title,String(index+1).padStart(2,'0'),'NEXT');
      const position=node('div');field(position,'What is missing.',row.missing);field(position,'Why it matters.',row.impact);
      const action=node('div');action.append(node('p',row.next_action));const reference=node('button','Read full source record →','handoff-link-button');reference.type='button';reference.setAttribute('data-handoff-record-link',row.source_ids[0]);action.append(reference);
      return {attribute:['data-handoff-action',row.id],cells:[item,position,action]};
    });group.append(handoffTable(owner,title,['Action','Current position & impact','Exactly what to do'],rows));root.append(group);
  }return root;
}

export function handoffStatusContent(owner,source,origin) {
  const value=validateHandoffStatus(source),{node,field}=handoffNodes(owner),root=node('div',undefined,'handoff-current');
  root.append(node('p','Reviewed '+value.date_label+' · published source, not a live code audit','meta'));
  const toolbar=node('nav',undefined,'handoff-register-tabs');toolbar.setAttribute('aria-label','Checklist registers');toolbar.setAttribute('role','tablist');
  const registers=[['all','Full series',value.remaining.length+value.done.length],['open','Open records',value.remaining.length],['done','Completed',value.done.length],['groups','Project groups',value.groups.length],['areas','Delivery areas',value.areas.length],['proof','Evidence',null]];
  const panels=new Map(),buttons=new Map();
  for(const [id,label,count]of registers){const button=node('button');button.type='button';button.id='handoff-register-tab-'+id;button.setAttribute('role','tab');button.setAttribute('aria-controls','handoff-register-'+id);button.setAttribute('data-handoff-register',id);button.append(node('span',label));if(count!==null)button.append(node('span',String(count).padStart(2,'0'),'handoff-register-count'));toolbar.append(button);buttons.set(id,button);
    const panel=node('section',undefined,'handoff-register');panel.id='handoff-register-'+id;panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',button.id);panels.set(id,panel);}
  root.append(toolbar,node('p','Each register preserves the complete recorded wording. Counts describe entries, not project completion or approval.','handoff-small'));
  const openCells=(row,serial=null)=>{
    const position=node('div');field(position,'Current position',row.current,handoffParagraphs(value,row.id,'current',row.current));const group=value.groups.find(group=>group.id===row.id);if(group)field(position,'Business impact',group.impact,[group.impact]);
    const action=node('div');field(action,'Next action',row.next_action,handoffParagraphs(value,row.id,'next_action',row.next_action));field(action,'Evidence needed',row.required_evidence,handoffParagraphs(value,row.id,'required_evidence',row.required_evidence));
    return [handoffRecordHeading(owner,row.item,row.id,'OPEN',serial),position,action];
  };
  const doneCells=(row,serial=null)=>{
    const links=node('div',undefined,'handoff-source-links');for(const source of row.evidence||[]){const a=node('a',source.label);a.href=handoffLink(source.href,origin);links.append(a);}
    const position=node('div');field(position,'Recorded outcome',row.outcome,handoffParagraphs(value,row.id,'outcome',row.outcome));
    return [handoffRecordHeading(owner,row.item,row.id,'RECORDED',serial),position,links];
  };
  const orderedOpen=handoffPriorityRows(value.remaining);
  const seriesRows=[...orderedOpen.map((row,index)=>({attribute:['data-handoff-series',row.id],cells:openCells(row,index+1)})),...value.done.map((row,index)=>({attribute:['data-handoff-series',row.id],cells:doneCells(row,orderedOpen.length+index+1)}))];
  panels.get('all').append(node('p','All '+seriesRows.length+' current checklist entries in one numbered series: open work first, followed by recorded work.','handoff-series-note'),handoffTable(owner,'Full series · '+seriesRows.length+' current items',['Item / status','Current position / recorded outcome','Next action / evidence'],seriesRows,'handoff-series-table'));
  const openRows=orderedOpen.map(row=>({attribute:['data-handoff-remaining',row.id],cells:openCells(row)}));
  panels.get('open').append(handoffTable(owner,'All remaining records · full programme',['Open item','Current position & business impact','Next action & required evidence'],openRows));
  const doneRows=value.done.map(row=>({attribute:['data-handoff-done',row.id],cells:doneCells(row)}));
  panels.get('done').append(handoffTable(owner,'Completed software · '+value.done.length+' recorded items',['Recorded item','Outcome & limits','Source evidence'],doneRows));
  const groupRows=value.groups.map(row=>{const position=node('div');field(position,'Missing.',row.missing);field(position,'Business impact.',row.impact);const action=node('div');field(action,'Next action.',row.next_action);if(row.required_gate_evidence)field(action,'Evidence needed.',row.required_gate_evidence);return {attribute:['data-handoff-group',row.id],cells:[handoffRecordHeading(owner,row.title,row.id),position,action]};});
  panels.get('groups').append(handoffTable(owner,'Full project · '+value.groups.length+' open groups',['Project group','What is missing & why it matters','Next action'],groupRows));
  const areaRows=value.areas.map((row,index)=>{const position=node('div');field(position,'State.',row.status);field(position,'Limit.',row.limit);field(position,'Business impact.',row.business_impact);const action=node('div');field(action,'Next action.',row.next_action);field(action,'Evidence needed.',row.required_gate_evidence);return {attribute:['data-handoff-area',row.area],cells:[handoffRecordHeading(owner,row.area,String(index+1).padStart(2,'0'),'RECORDED STATE'),position,action]};});
  panels.get('areas').append(handoffTable(owner,'All delivery and evaluation areas',['Area','Recorded position & impact','Next action & required evidence'],areaRows));
  const proofRows=[['Software verification',value.verification],['Actual known-source comparison',value.comparison_summary],['Quality boundary',value.quality_boundary],['Receiving machine',value.receiving_machine],['Deployment',value.deployment_boundary],['Status SHA-256',value.source_sha256],['Master ledger SHA-256',value.canonical_ledger_sha256]].map(cells=>({cells}));
  panels.get('proof').append(handoffTable(owner,'Verification, source and evidence limits',['Evidence','Recorded scope'],proofRows,'handoff-proof-table'));
  const select=(id,focus=false)=>{for(const [key,panel]of panels){panel.hidden=key!==id;buttons.get(key).setAttribute('aria-selected',String(key===id));buttons.get(key).tabIndex=key===id?0:-1;}if(focus)buttons.get(id).focus();};
  toolbar.addEventListener('click',event=>{const id=event.target.closest('[data-handoff-register]')?.dataset.handoffRegister;if(id)select(id);});
  toolbar.addEventListener('keydown',event=>{const tab=event.target.closest('[data-handoff-register]');if(!tab)return;const id=handoffSectionTarget(registers.map(([id])=>id),tab.dataset.handoffRegister,event.key);if(id){event.preventDefault();event.stopPropagation();select(id,true);}});
  for(const panel of panels.values())root.append(panel);select('all');
  const links=node('p',undefined,'handoff-source-links');for(const [label,path]of [['Full Software Review','/src/ai-project/index.html#view=projects&project=software-review&topic=project'],['Reviewed status source','/api/documentation/'+value.source_path]]){const a=node('a',label);a.href=new URL(path,origin).href;links.append(a);}root.append(links);return root;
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
export async function mountProfessorHandoff(host,{section='status',embedded=false,onNavigate=()=>{},signal}={}) {
  const owner=host.ownerDocument,win=owner.defaultView;
  const [payload,css]=await Promise.all([
    fetch(new URL('./assets/handoff/content.json',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The saved handoff guide could not be loaded.');return validateHandoff(await response.json());}),
    fetch(new URL('./handoff-view.css',import.meta.url),{credentials:'omit',cache:'no-store',signal}).then(async response=>{if(!response.ok)throw new Error('The handoff stylesheet could not be loaded.');return response.text();}),
  ]);
  signal?.throwIfAborted();
  const intro=fragment(payload.introduction_html,owner,win.location.origin),resources=fragment(payload.resources_html,owner,win.location.origin);
  const root=host.shadowRoot||host.attachShadow({mode:'open'}),listeners=new win.AbortController();
  const {node}=handoffNodes(owner),style=node('style',css),article=node('article',undefined,'handoff-reader'+(embedded?' is-embedded':''));
  const header=node('header',undefined,'handoff-header'),heading=node('div');heading.append(node('p','SUBMISSION GUIDE','meta'),node('h1',embedded?'Handoff & demo':'Professor handoff'));
  const refresh=node('button','Refresh status','handoff-refresh');refresh.type='button';refresh.title='Reload the latest published status. This does not run AI or audit code.';
  header.append(heading,refresh);article.append(header,node('p',embedded?'Installation, demonstration instructions and the complete project checklist.':'What works, what to fix next, and how to demonstrate the software.','handoff-subtitle'));
  const date=node('p','Loading reviewed status…','handoff-source-date');article.append(date);
  const tabs=node('nav',undefined,'handoff-tabs');tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','Professor Handoff views');
  const tabDefinitions=embedded?[['guide','Install & demo'],['checklist','Full checklist']]:[['status','Overview'],['actions','Next actions'],['guide','Install & demo'],['checklist','Full checklist']];
  const views=new Map(),sections=new Map(),bodies=new Map(),buttons=new Map();
  for(const [id,label] of tabDefinitions){
    const tab=node('button',label);tab.type='button';tab.id='handoff-tab-'+id;tab.setAttribute('role','tab');tab.setAttribute('aria-label',label);tab.setAttribute('data-handoff-view',id);tab.setAttribute('aria-controls','handoff-panel-'+id);tabs.append(tab);buttons.set(id,tab);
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
    const known=sections.has(value);current=known?value:(embedded?guideIds[0]:'status');const viewId=guideIds.includes(current)?'guide':current;
    notice.hidden=known;notice.textContent=known?'':embedded?'That section is unavailable. Install & demo is shown; the full checklist remains available.':'That section is unavailable. Submission overview is shown; the complete guide remains in Install & demo.';
    for(const [id,view] of views){view.hidden=id!==viewId;const tab=buttons.get(id);tab.setAttribute('aria-selected',String(id===viewId));tab.tabIndex=id===viewId?0:-1;}
    for(const id of guideIds)sections.get(id).hidden=id!==current;
    if(viewId==='guide'){lastGuide=current;const state=handoffSectionNavigation(guideIds,current);selector.value=current;previous.disabled=state.previous===null;next.disabled=state.next===null;position.textContent=String(state.index+1).padStart(2,'0')+' / '+guideIds.length;}
    if(active&&scroll&&!embedded)article.scrollIntoView({block:'start',behavior:'instant'});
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
    if(id){go('checklist');root.querySelector('[data-handoff-register="all"]')?.click();const record=[...root.querySelectorAll('[data-handoff-series]')].find(item=>item.dataset.handoffSeries===id);if(record){record.scrollIntoView({block:'nearest'});record.tabIndex=-1;record.focus({preventScroll:true});}}
  },{signal:listeners.signal});
  async function refreshStatus(){
    const epoch=++statusEpoch;statusController?.abort();statusController=new win.AbortController();refresh.disabled=true;date.textContent='Loading reviewed status…';
    for(const body of bodies.values()){const loading=node('p','Loading the current published status…');loading.setAttribute('role','status');body.setAttribute('aria-busy','true');body.replaceChildren(loading);}
    try{
      const response=await fetch(new URL('./assets/handoff/current-status.json',import.meta.url),{credentials:'omit',cache:'no-store',signal:statusController.signal});if(!response.ok)throw new Error('The current published status could not be loaded.');
      const record=validateHandoffStatus(await response.json());if(destroyed||!active||epoch!==statusEpoch)return;
      // Prepare every view before replacing any current content.
      const builders={status:()=>handoffOverviewContent(owner,record),actions:()=>handoffActionsContent(owner,record),checklist:()=>handoffStatusContent(owner,record,win.location.origin)};
      const content=[...bodies.keys()].map(id=>[id,builders[id]()]);
      for(const [id,view]of content)bodies.get(id).replaceChildren(view);date.textContent='Source reviewed '+record.date_label;date.title='Review date of the shared published source. A refresh is not a new code audit.';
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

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
export async function mountProfessorHandoff(host,{section='install',onNavigate=()=>{},signal}={}) {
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
  article.append(intro,navigation,notice,preface);
  const sections=new Map();
  for(const item of payload.sections) {
    const option=owner.createElement('option');option.value=item.id;option.textContent=item.label;selector.append(option);
    const content=handoffSection(owner,item);article.append(content);sections.set(item.id,content);
  }
  const links=owner.createElement('footer');links.className='handoff-resources';links.append(resources);article.append(links);
  root.replaceChildren(style,article);
  const ids=[...sections.keys()];let current=ids[0],active=false,destroyed=false;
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
    setActive(value){active=Boolean(value)&&!destroyed;if(active){measure();select(current);}},
    focus(){if(active)sections.get(current).querySelector('h2').focus({preventScroll:true});},
    destroy(){destroyed=true;active=false;listeners.abort();resize.disconnect();win.removeEventListener('resize',measure);},
  };
}

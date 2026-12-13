import {initializeReview} from './reader.js';
import {mountRefactorJourney} from '../ai-project/refactor-journey-view.js';
import {mountProfessorHandoff} from '../ai-project/handoff-view.js';
import {journeySection,journeyTopic,handoffSection,handoffTopic} from '../ai-project/project-document-navigation.js';

// A read-only document surface. It makes no case, model or settings request.
export async function mountSoftwareReview(host, {topic='overview', onNavigate=()=>{}, signal}={}) {
  const owner=host.ownerDocument, win=owner.defaultView;
  const [markup, stylesheet]=await Promise.all(['report.html','report.css'].map(async name=>{
    const response=await fetch(new URL(name,import.meta.url),{cache:'no-store',signal});
    if(!response.ok)throw new Error('The saved software review could not be loaded. Retry opening Software review.');
    return response.text();
  }));
  signal?.throwIfAborted();
  const listeners=new win.AbortController();
  const root=host.shadowRoot||host.attachShadow({mode:'open'});
  root.innerHTML='<style>'+stylesheet+'</style>'+markup;
  let active=false, destroyed=false, selected=topic, pending=false;
  let reader;
  const documents=[
    {id:'journey',section:journeySection,topic:journeyTopic,mount:mountRefactorJourney,label:'timeline',article:'.journey-reader'},
    {id:'handoff',section:handoffSection,topic:handoffTopic,mount:mountProfessorHandoff,label:'handoff guide',article:'.handoff-reader'},
  ];
  async function selectDocument(record,value) {
    const section=record.section(value);
    if(section===null){record.reader?.setActive(false);if(record.loading)record.controller?.abort();return;}
    if(record.reader){record.reader.select(section);record.reader.setActive(active);return;}
    if(record.loading&&!record.controller.signal.aborted)return;
    const target=root.querySelector('[data-review-'+record.id+']');
    const controller=new win.AbortController();record.controller=controller;
    const loading=owner.createElement('p');loading.setAttribute('role','status');loading.textContent='Opening the saved '+record.label+'…';target.replaceChildren(loading);
    const task=Promise.resolve().then(()=>record.mount(target,{
      embedded:true,section,signal:controller.signal,
      onNavigate:section=>{if(destroyed||!active||record.section(selected)===null)return;const value=record.topic(section);reader.select(value);onNavigate(value);},
    }));
    record.loading=task;
    try {
      const child=await task;
      if(destroyed||controller.signal.aborted||record.loading!==task){child.destroy();return;}
      record.reader=child;
      const current=record.section(selected);
      if(current!==null)child.select(current);
      child.setActive(active&&current!==null);
      if(active&&current!==null)child.focus();
    } catch(error) {
      if(destroyed||controller.signal.aborted||record.loading!==task)return;
      const notice=owner.createElement('p');notice.setAttribute('role','alert');notice.textContent=error.message;
      const retry=owner.createElement('button');retry.type='button';retry.textContent='Retry opening the '+record.label;retry.addEventListener('click',()=>selectDocument(record,selected));target.replaceChildren(notice,retry);
    } finally {if(record.loading===task)record.loading=null;}
  }
  try {
    reader=initializeReview(root,host,{initialTopic:topic,signal:listeners.signal,onNavigate:value=>{
      selected=value;onNavigate(value);
    },onSelect:value=>{selected=value;for(const record of documents)selectDocument(record,value);},
    articleNode:key=>{const record=documents.find(row=>row.id===key);return record?root.querySelector('[data-review-'+key+']')?.shadowRoot?.querySelector(record.article):null;}});
  } catch(error) {
    for(const record of documents){record.controller?.abort();record.reader?.destroy();}listeners.abort();root.replaceChildren(owner.createElement('slot'));
    throw new Error('The saved review is incomplete. Retry opening Software review.',{cause:error});
  }

  function fit() {
    pending=false;
    if(!active||destroyed||!host.isConnected||!host.offsetWidth)return;
    const bounds=host.getBoundingClientRect(), scale=bounds.width/host.offsetWidth;
    const bottom=parseFloat(win.getComputedStyle(host.parentElement).paddingBottom)||0;
    const height=Math.max(320,(win.innerHeight-bounds.top-12)/scale-bottom);
    const value=height.toFixed(2)+'px';
    if(host.style.getPropertyValue('--review-height')!==value)host.style.setProperty('--review-height',value);
  }
  function scheduleFit(){if(!pending){pending=true;win.requestAnimationFrame(fit);}}
  const resize=new ResizeObserver(scheduleFit);
  resize.observe(owner.getElementById('workspace-header')||host.parentElement);
  resize.observe(host);
  const appearance=new MutationObserver(scheduleFit);
  appearance.observe(owner.documentElement,{attributes:true,attributeFilter:['data-sidebar-mode','data-text-scale','data-visual-style']});
  win.addEventListener('resize',scheduleFit);
  function shortcut(event){
    if(active&&!event.defaultPrevented&&(event.metaKey||event.ctrlKey)&&event.key.toLowerCase()==='k'){
      event.preventDefault();root.querySelector('[data-search-open]').click();
    }
  }
  owner.addEventListener('keydown',shortcut);

  return {
    select(value){selected=value||'overview';reader.select(selected);},
    topic(){return selected;},
    setActive(value){active=Boolean(value);if(active)scheduleFit();else reader.closeSearch();for(const record of documents){record.reader?.setActive(active&&record.section(selected)!==null);if(!active&&record.loading)record.controller?.abort();}},
    focus(){if(active)reader.focus();},
    destroy(){
      destroyed=true;active=false;for(const record of documents){record.controller?.abort();record.reader?.destroy();}listeners.abort();reader.closeSearch();resize.disconnect();appearance.disconnect();
      win.removeEventListener('resize',scheduleFit);owner.removeEventListener('keydown',shortcut);
    },
  };
}

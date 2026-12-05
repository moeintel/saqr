import {initializeReview} from './reader.js';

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
  try {
    reader=initializeReview(root,host,{initialTopic:topic,signal:listeners.signal,onNavigate:value=>{
      selected=value;onNavigate(value);
    }});
  } catch(error) {
    listeners.abort();root.replaceChildren(owner.createElement('slot'));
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
    setActive(value){active=Boolean(value);if(active)scheduleFit();else reader.closeSearch();},
    focus(){if(active)reader.focus();},
    destroy(){
      destroyed=true;active=false;listeners.abort();reader.closeSearch();resize.disconnect();appearance.disconnect();
      win.removeEventListener('resize',scheduleFit);owner.removeEventListener('keydown',shortcut);
    },
  };
}

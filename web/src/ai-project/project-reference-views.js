import {mountOriginalCourseMap} from './course-map-view.js';
import {renderAgentGuide,resolveAgentGuide} from '../agents/guide.js';

const escape=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const route=(section,extra={})=>'#'+new URLSearchParams({view:'projects',project:section,...extra});

export function mountProjectReferenceViews(root) {
  const guideHost=root.querySelector('[data-project-agent-guide]');
  const mapHost=root.querySelector('[data-project-course-map]');
  let guideRoute={group:'team',mode:'explanation'},guideKey='',courseView=null,mapLoading=false;
  function showGuide(params=new URLSearchParams(location.hash.slice(1))) {
    if(params.has('agent')||params.has('mode'))guideRoute=resolveAgentGuide(params);
    const key=guideRoute.group+':'+guideRoute.mode;if(key===guideKey)return;
    guideHost.innerHTML=renderAgentGuide(guideRoute);
    guideHost.querySelector('.agent-guide-breadcrumb')?.remove();
    const disclosure=guideHost.querySelector('.agent-guide-shared');
    if(disclosure){
      const section=document.createElement('section'),summary=disclosure.querySelector('summary'),heading=document.createElement('h3');
      section.className=disclosure.className;heading.textContent=summary.textContent;
      section.append(heading,...[...disclosure.childNodes].filter(node=>node!==summary));disclosure.replaceWith(section);
    }
    for(const link of guideHost.querySelectorAll('[data-agent-guide]')){
      const next=resolveAgentGuide(new URL(link.getAttribute('href'),location.origin).searchParams);
      link.href=route('agents',{agent:next.group,mode:next.mode});
    }
    const reading=guideHost.querySelector('.agent-guide-reading');
    reading.prepend(guideHost.querySelector('.agent-guide-heading'));
    // The existing reader paginates these blocks; original guide sources stay exact.
    for(const section of reading.querySelectorAll(':scope > section'))section.classList.add('body-chapter');
    guideKey=key;
    root._proposalReader?.refresh();
  }
  async function loadMap() {
    if(courseView||mapLoading)return;mapLoading=true;
    mapHost.innerHTML='<p role="status">Loading the current course map…</p>';
    try {
      const replies=await Promise.all(['/course-map.html','/api/documentation/docs/course-map/2026-10-24/map.json'].map(url=>fetch(url,{credentials:'same-origin'})));
      if(replies.some(response=>!response.ok))throw new Error(replies.some(response=>[401,403].includes(response.status))?'Sign in with current workspace access to read the course map.':'The course map could not be loaded.');
      const [source,record]=await Promise.all([replies[0].text(),replies[1].json()]);
      mapHost.replaceChildren();courseView=await mountOriginalCourseMap(mapHost,source,record.rows?.map(row=>row.id));courseView.activate();
    } catch(error) {
      const notice=mapHost.shadowRoot||mapHost;notice.innerHTML=`<p role="alert">${escape(error.message)}</p><button type="button" data-course-retry>Retry loading the course map</button>`;notice.querySelector('[data-course-retry]').addEventListener('click',loadMap);
    } finally {mapLoading=false;}
  }
  guideHost.addEventListener('click',event=>{
    const link=event.target.closest('[data-agent-guide]');
    if(!link||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
    event.preventDefault();history.pushState(null,'',link.getAttribute('href'));showGuide();
    window.scrollTo({top:0,left:0,behavior:'instant'});
  });
  return {activate(section){
    if(section==='agents')showGuide();
    if(section==='course-map'){loadMap();courseView?.activate();}
  }};
}

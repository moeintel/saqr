import {mountOriginalCourseMap} from './course-map-view.js';
import {renderAgentGuide,resolveAgentGuide} from '../agents/guide.js';
import {agentGuide} from '../agents/guide-content.js';
import {agentAvatar} from '../agents/personas.js';

const escape=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const route=(section,extra={})=>'#'+new URLSearchParams({view:'projects',project:section,...extra});

export function renderProjectAgentNavigation(selection,preferences={}) {
  const {group}=resolveAgentGuide(new URLSearchParams({agent:selection.group}));
  const portraits=id=>id==='team'
    ? `<span class="project-agent-team" aria-hidden="true">${['brief','research','qualification','outreach','comparison'].map(stage=>agentAvatar(stage,preferences)).join('')}</span>`
    : agentAvatar(id==='commercial'?'comparison':id,preferences,'compact-photo');
  return `<div class="project-agent-navigation"><nav class="agent-guide-roles" aria-label="Choose a specialist">${Object.entries(agentGuide).map(([id,item],index)=>`<a href="${escape(route('agents',{agent:id}))}" data-agent-guide data-agent-role="${id}"${id===group?' aria-current="page"':''}><span class="project-agent-number" aria-hidden="true">${index?String(index).padStart(2,'0'):''}</span>${portraits(id)}<span class="project-agent-name">${escape(item.name)}</span></a>`).join('')}</nav></div>`;
}

export function mountProjectReferenceViews(root,{preferences=()=>({})}={}) {
  const guideHost=root.querySelector('[data-project-agent-guide]');
  const mapHost=root.querySelector('[data-project-course-map]');
  let guideRoute={group:'team',mode:'explanation'},guideKey='',courseView=null,mapLoading=false;
  function showGuide(params=new URLSearchParams(location.hash.slice(1))) {
    if(params.has('agent')||params.has('mode'))guideRoute=resolveAgentGuide(params);
    const values=preferences();
    // Earlier explanation/architecture URLs now open the same complete guide.
    const key=guideRoute.group+':'+JSON.stringify(values.agent_personas||{});if(key===guideKey)return;
    guideHost.innerHTML=renderAgentGuide({...guideRoute,mode:'explanation'});
    guideHost.querySelector('.agent-guide').classList.add('project-agent-combined');
    guideHost.querySelector('.agent-guide-breadcrumb')?.remove();
    const disclosure=guideHost.querySelector('.agent-guide-shared');
    if(disclosure){
      const section=document.createElement('section'),summary=disclosure.querySelector('summary'),heading=document.createElement('h3');
      section.className=disclosure.className;heading.textContent=summary.textContent;
      section.append(heading,...[...disclosure.childNodes].filter(node=>node!==summary));disclosure.replaceWith(section);
    }
    guideHost.querySelector('.agent-guide-modes').remove();
    guideHost.querySelector('.agent-guide-roles').outerHTML=renderProjectAgentNavigation(guideRoute,values);
    const reading=guideHost.querySelector('.agent-guide-reading');
    const architectureSource=document.createElement('template');
    architectureSource.innerHTML=renderAgentGuide({...guideRoute,mode:'architecture'});
    const architecture=architectureSource.content.querySelector('.agent-guide-architecture');
    const overview=document.createElement('div'),explanation=document.createElement('div');
    overview.className='project-agent-overview';explanation.className='project-agent-explanation';
    explanation.append(reading.querySelector('[aria-labelledby="agent-guide-purpose"]'),reading.querySelector('[aria-labelledby="agent-guide-outputs"]'),reading.querySelector('.agent-guide-authority'),architecture.querySelector('.agent-guide-return'));
    overview.append(explanation,architecture);reading.prepend(overview);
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
    const href=link.getAttribute('href');
    event.preventDefault();history.pushState(null,'',href);showGuide();
    // Retain keyboard position when replacing the selected guide and its controls.
    guideHost.querySelector('.agent-guide-roles [aria-current="page"]')?.focus({preventScroll:true});
    window.scrollTo({top:0,left:0,behavior:'instant'});
  });
  return {activate(section){
    if(section==='agents')showGuide();
    if(section==='course-map'){loadMap();courseView?.activate();}
  }};
}

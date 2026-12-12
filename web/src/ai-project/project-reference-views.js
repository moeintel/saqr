import {ROLE_ROSTER} from '../agents/roles.js';
const guideKey=role=>({lead:'brief',supplier_intelligence:'research',commercial_intelligence:'commercial',supplier_engagement:'outreach'}[role]);
import {mountOriginalCourseMap} from './course-map-view.js?v=20261109-a4-controls';
import {renderAgentGuide,resolveAgentGuide} from '../agents/guide-view.js';
import {agentGuide} from '../agents/guide-content.js';
import {agentPresentation,renderProjectAgentReading} from './agent-presentation.js';
import {agentAvatar} from '../agents/personas.js';

const escape=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const route=(section,extra={})=>'#'+new URLSearchParams({view:'projects',project:section,...extra});

export function renderProjectAgentNavigation(selection,preferences={}) {
  const {group}=resolveAgentGuide(new URLSearchParams({agent:selection.group}));
  const portraits=id=>id==='team'
    ? `<span class="project-agent-team" aria-hidden="true">${ROLE_ROSTER.map(({stage})=>agentAvatar(stage,preferences)).join('')}</span>`
    : agentAvatar(id==='commercial'?'comparison':id,preferences,'compact-photo');
  return `<div class="project-agent-navigation"><nav class="agent-guide-roles" aria-label="Choose a specialist">${[['team',agentGuide.team],...ROLE_ROSTER.map(role=>[guideKey(role.role),role])].map(([id,item],index)=>`<a href="${escape(route('agents',{agent:id}))}" data-agent-guide data-agent-role="${id}"${(id===group||id==='research'&&group==='qualification')?' aria-current="page"':''}><span class="project-agent-number" aria-hidden="true">${index?String(index).padStart(2,'0'):''}</span>${portraits(id)}<span class="project-agent-name">${escape(item.name)}</span></a>`).join('')}</nav></div>`;
}

export function mountProjectReferenceViews(root,{preferences=()=>({})}={}) {
  const guideHost=root.querySelector('[data-project-agent-guide]');
  const guideNavigation=root.querySelector('[data-project-agent-navigation]');
  const mapHost=root.querySelector('[data-project-course-map]');
  let guideRoute={group:'team',mode:'explanation'},guideKey='',courseView=null,mapLoading=false;
  function showGuide(params=new URLSearchParams(location.hash.slice(1))) {
    if(params.has('agent')||params.has('mode'))guideRoute=resolveAgentGuide(params);
    const values=preferences();
    // Earlier explanation/architecture URLs now open the same complete guide.
    const key=guideRoute.group+':'+JSON.stringify(values.agent_personas||{});if(key===guideKey)return;
    guideHost.innerHTML=renderAgentGuide({...guideRoute,mode:'explanation',combined:true});
    for(const link of guideHost.querySelectorAll('.capability-tabs [data-agent-guide]')){
      const selection=resolveAgentGuide(new URL(link.getAttribute('href'),location.href).searchParams);
      link.setAttribute('href',route('agents',{agent:selection.group}));
    }
    guideHost.querySelector('.agent-guide').classList.add('project-agent-combined','agent-presentation-guide');
    guideHost.querySelector('.agent-guide-breadcrumb')?.remove();
    guideHost.querySelector('.agent-guide-roles').remove();
    const reading=guideHost.querySelector('.agent-guide-reading');
    reading.innerHTML=renderProjectAgentReading(guideRoute.group);
    const heading=guideHost.querySelector('.agent-guide-heading');
    const summary=guideHost.querySelector('.agent-guide-heading > p:last-child');
    if(summary)summary.textContent=agentPresentation[guideRoute.group].summary;
    const toolLabel=guideHost.querySelector('.agent-guide-eyebrow');
    if(toolLabel&&['research','qualification'].includes(guideRoute.group))toolLabel.textContent='Supplier Intelligence / '+(guideRoute.group==='research'?'Research':'Qualification');
    reading.prepend(heading);
    const controls=renderProjectAgentNavigation(guideRoute,values);
    if(guideNavigation)guideNavigation.innerHTML=controls;
    else{
      const capabilities=guideHost.querySelector('.capability-tabs');
      if(capabilities)reading.prepend(capabilities);
      reading.insertAdjacentHTML('afterbegin','<div data-project-agent-navigation>'+controls+'</div>');
    }
    // The existing reader paginates these blocks; original guide sources stay exact.
    for(const paragraph of reading.querySelectorAll('[aria-labelledby="agent-guide-status"] > p'))paragraph.dataset.agentStatusCopy='';
    for(const section of reading.querySelectorAll(':scope > section'))section.classList.add('body-chapter');
    guideKey=key;
    root._proposalReader?.refresh();
  }
  async function loadMap() {
    if(courseView||mapLoading)return;mapLoading=true;
    mapHost.innerHTML='<p role="status">Loading the current course map…</p>';
    try {
      const response=await fetch(new URL('./assets/course-map/content.json',import.meta.url),{credentials:'omit'});
      if(!response.ok)throw new Error('The course map could not be loaded.');
      const {html,css,topicIds}=await response.json();
      mapHost.replaceChildren();courseView=await mountOriginalCourseMap(mapHost,html,topicIds,css);courseView.activate();
    } catch(error) {
      const notice=mapHost.shadowRoot||mapHost;notice.innerHTML=`<p role="alert">${escape(error.message)}</p><button type="button" data-course-retry>Retry loading the course map</button>`;notice.querySelector('[data-course-retry]').addEventListener('click',loadMap);
    } finally {mapLoading=false;}
  }
  root.addEventListener('click',event=>{
    const link=event.target.closest('[data-project-agent-navigation] [data-agent-guide], [data-project-agent-guide] .capability-tabs [data-agent-guide]');
    if(!link||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
    const href=link.getAttribute('href');
    const focusSelector=link.closest('.capability-tabs')?'.capability-tabs [aria-current="page"]':'[data-project-agent-navigation] [aria-current="page"]';
    event.preventDefault();history.pushState(null,'',href);showGuide();
    // Wait for the reader to paginate before restoring focus to the embedded controls.
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(root.dataset.activePanel==='agents')root.querySelector(focusSelector)?.focus({preventScroll:true});
    }));
    window.scrollTo({top:0,left:0,behavior:'instant'});
  });
  return {activate(section){
    if(section==='agents')showGuide();
    if(section==='course-map'){loadMap();courseView?.activate();}
  }};
}

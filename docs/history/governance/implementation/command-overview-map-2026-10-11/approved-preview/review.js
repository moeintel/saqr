import {renderSourcingDesk as currentDesk} from './source/baseline-desk.js';
import {renderSourcingDesk as proposedDesk,SCENARIO_CASES} from './source/proposed-desk.js';
import {createMapExperience as currentExperience} from '/src/cases/map-experience.js';
import {createMapExperience as proposedExperience} from './source/proposed-experience.js';
import {createMapViewport} from './viewport.js';
import {escapeHtml as escape} from '/src/comparisons/table.js';
import {workState} from '/src/cases/presentation.js';
import {applyWorkspaceAppearance} from '/src/components/workspace-appearance.js';
const $=id=>document.getElementById(id),root=$('desk-workspace');
let region='all',filter='All',expanded=false,size=null,experience,version,quiet=false;
const viewport=createMapViewport();
const preferences={agent_personas:{brief:'gen-5',research:'gen-11',qualification:'gen-3',outreach:'gen-6',comparison:'gen-9'}};
// Every figure in this review is illustrative. Nothing is fetched from the live API.
const cases=SCENARIO_CASES.slice(0,6).map((item,index)=>({...item,id:'review-'+index,data_label:'development_fixture',execution:{case_processing:['queued','running'].includes(item.run.status),lease_until:new Date(Date.now()+3600000).toISOString()}}));
const activity={items:[{case_id:'review-0',event_type:'brief_updated',case_title:'Two photographers for five hours',created_at:'2026-10-11T07:32:00Z'},{case_id:'review-1',event_type:'research_saved',case_title:'Event dinner, AV and stage',created_at:'2026-10-11T07:18:00Z'},{case_id:'review-2',event_type:'supplier_added',case_title:'Office docking stations',created_at:'2026-10-11T06:54:00Z'}]};
function appearance(){applyWorkspaceAppearance({style:'precision',palette:$('review-palette').value,appearance:$('review-appearance').value,motion:quiet?'quiet':'signature',logo:'watermark-reversed'},document.documentElement,{reduced:matchMedia('(prefers-reduced-motion:reduce)').matches});}
function render(play=false){
 const next=$('review-version').value;
 if(next!==version){experience?.stop();viewport.stop();version=next;experience=(next==='proposed'?proposedExperience:currentExperience)({readSize:()=>size,saveSize:value=>{size=value;return true;}});}
 document.documentElement.dataset.reviewVersion=version;
 const reduced=document.documentElement.classList.contains('reduced-motion');
 const playing=experience.prepareFlight(play,reduced);
 const data=$('review-data').value;
 $('case-count').textContent=data==='saved'?String(cases.length):'0';
 $('new-request').hidden=true;$('sourcing-desk').setAttribute('aria-current','page');
 $('case-list').innerHTML=data==='saved'?cases.map(item=>`<button type="button" data-case="${item.id}"><span class="status-dot ${workState(item).tone}"></span><span><strong>${escape(item.title)}</strong><small>${escape(workState(item).label)} · ${item.suppliers.length} suppliers</small></span></button>`).join(''):'';
 const markup=(version==='proposed'?proposedDesk:currentDesk)(data==='saved'?cases:[],{region,filter,expandedMap:expanded,playFalcon:playing,reducedMotion:reduced,preferences,activity:data==='saved'?activity:null,appearanceMarkup:'<button class="button button-secondary" type="button" data-review-appearance>Appearance⌄</button>'},data==='error'?'Illustrative unavailable state':null);
 root.innerHTML=markup;
 root.querySelector('.command-home').insertAdjacentHTML('afterbegin','<p class="review-case-label">Illustrative cases · layout and controls review</p>');
 experience.connect(root);if(version==='proposed')viewport.connect(root);
 if(expanded)root.querySelector('dialog').showModal();
 root.querySelector('dialog').addEventListener('cancel',event=>{event.preventDefault();expanded=false;render();});
}
for(const id of ['review-palette','review-appearance'])$(id).addEventListener('change',()=>{appearance();render();});
for(const id of ['review-version','review-data'])$(id).addEventListener('change',()=>{if(id==='review-data'){region='all';filter='All';}render();});
$('review-quiet').addEventListener('click',()=>{quiet=!quiet;$('review-quiet').setAttribute('aria-pressed',String(quiet));appearance();render();});
function selectRegion(name){region=name;render();$('review-message').textContent=`${name==='all'?'All regions':name} selected. Overview figures continue to show the entire illustrative portfolio.`;}
root.addEventListener('change',event=>{if(event.target.matches('[data-command-region]'))selectRegion(event.target.value);});
root.addEventListener('keydown',event=>{if(['Enter',' '].includes(event.key)&&event.target.matches('[data-desk-region]')){event.preventDefault();selectRegion(event.target.dataset.deskRegion);}});
root.addEventListener('click',event=>{
 const target=event.target.closest('button,[data-desk-region]');if(!target)return;
 if(target.dataset.deskRegion)selectRegion(target.dataset.deskRegion);
 if(target.dataset.filter){filter=target.dataset.filter;render();}
 if(target.dataset.action==='replay-map-falcon')render(true);
 if(target.dataset.action==='expand-map'){expanded=true;render();}
 if(target.dataset.action==='close-map'){expanded=false;render();}
 if(target.hasAttribute('data-review-appearance'))$('review-palette').focus();
 if(target.hasAttribute('data-desk-agent')||target.hasAttribute('data-agent-info')||target.hasAttribute('data-agent-persona')||['new-request','all-cases'].includes(target.dataset.action)||target.hasAttribute('data-case'))$('review-message').textContent='This preview covers the overview and map. The existing action is retained in Saqr; no case or account data was changed.';
});
// Preview sidebar controls never navigate away or create live work.
document.querySelector('.navigation').addEventListener('click',event=>{event.preventDefault();$('review-message').textContent='Sidebar retained for context. This is a separate review; the application is unchanged.';});
appearance();render(true);

import {renderAgentBadge} from '/src/agents/badges.js';
import {renderEmployeeBadge} from './employee-badges.js';
import {renderCompactBadge} from './compact-badges.js';
import {renderRefinedBadge,renderAgentBadgeDetails} from './refined-badges.js';
import {agentPortfolio} from '/src/cases/desk.js';
import {renderAgentPanel,AGENTS} from '/src/agents/workspace.js';
import {personaDialog} from '/src/agents/personas.js';
import {applyWorkspaceAppearance} from '/src/components/workspace-appearance.js';
const cases=AGENTS.map((a,i)=>({id:`sample-${a.stage}`,title:['Photography brief','Media supplier research','Production company checks','Supplier clarification','Event production offer'][i],status:'active',data_label:'development_fixture',updated_at:'2026-10-10T10:30:00Z',agent_activity:{[a.stage]:{status:['needs_detail','answer_ready','blocked','waiting','needs_buyer'][i],detail:['Delivery date still needs confirmation.','Source-linked findings saved.','Current licence evidence is missing.','Waiting for supplier delivery terms.','Buyer review of cancellation terms.'][i]}}}));
let agents=agentPortfolio(cases);
const health={model_configured:true,search:{configured:true},mailbox:'sandbox'};
const statuses=['Detail needed','Answer saved','Missing evidence','Waiting on supplier','Needs buyer'];
const jobs={brief:'A clear brief and the decisions still needed.',research:'Supplier options, with sources and gaps.',qualification:'Requirement checks, backed by evidence.',outreach:'Supplier requests, replies and revised terms.',comparison:'Comparable offers, costs and conditions.'};
const currentJobs={brief:'Turn your need into clear requirements.',research:'Find suppliers and inspect their sources.',qualification:'Check evidence against your requirements.',outreach:'Prepare supplier questions and replies.',comparison:'Review offers, figures and open conditions.'};
let selected='all',detail=null,preferences={},design='printed',draft='';
const $=id=>document.getElementById(id);
function details(){const el=$('command-agent-details');el.hidden=!detail;el.innerHTML=renderAgentBadgeDetails(detail,{agents,cases,health,healthAt:'2026-10-10T10:30:00Z'});if(detail?.kind==='autonomy'&&['compact','printed'].includes(design))el.insertAdjacentHTML('beforeend','<p class="mode-guide">The three dots represent <strong>preparation / permitted routine work / commercial commitments</strong>. Filled dots summarise the current case scope; the commitment dot stays empty because those decisions remain yours. Work status is separate. These dots do not grant permission or assign a permanent rank.</p>');}
function render(){draft=$('agent-start-message')?.value??draft;$('cards').classList.toggle('compact',['compact','printed'].includes(design));$('cards').classList.toggle('printed',design==='printed');$('cards').classList.toggle('refined',design==='refined');$('cards').classList.toggle('employee',design==='employee');$('roster').innerHTML='<div class="staff-grid">'+agents.map((a,i)=>({current:renderAgentBadge,refined:renderRefinedBadge,employee:renderEmployeeBadge,compact:renderCompactBadge,printed:renderCompactBadge}[design])(a,{preferences,health,selected:selected===a.stage,status:statuses[i],detail},(design==='current'?currentJobs:jobs)[a.stage])).join('')+'</div>';$('workspace-preview').innerHTML=renderAgentPanel([],selected,preferences);if($('agent-start-message'))$('agent-start-message').value=draft;details();}
function appearance(){applyWorkspaceAppearance({style:'precision',palette:$('palette').value,appearance:$('mode').value,textSize:$('text-size').value,motion:$('quiet-preview').getAttribute('aria-pressed')==='true'?'quiet':'signature'},document.documentElement);}
for(const id of ['palette','mode','text-size'])$(id).addEventListener('change',appearance);
$('compare').addEventListener('change',()=>{design=$('compare').value;$('design-label').textContent={current:'Current product design',refined:'Previous · flat preview',employee:'Previous · tall employee badge',compact:'Previous · compact live-work cards',printed:'Proposed · printed specialist cards'}[design];render();});
document.addEventListener('click',event=>{
const t=event.target.closest('button');if(!t)return;
if(t.dataset.deskAgent){selected=t.dataset.deskAgent;render();$('agent-start-heading')?.focus({preventScroll:true});return;}
if(t.dataset.agentInfo){detail=detail?.kind===t.dataset.agentInfo&&detail?.stage===t.dataset.infoAgent?null:{kind:t.dataset.agentInfo,stage:t.dataset.infoAgent};render();$('command-agent-details').querySelector('h3')?.focus({preventScroll:true});return;}
if(t.hasAttribute('data-close-agent-info')){detail=null;render();return;}
if(t.dataset.agentPersona){$('agent-persona-dialog').innerHTML=personaDialog(AGENTS.find(a=>a.stage===t.dataset.agentPersona),preferences).replace('Your choice saves to your personal profile.','Changes apply only to this preview.');$('agent-persona-dialog').showModal();return;}
if(t.dataset.personaChoice){preferences={agent_personas:{...preferences.agent_personas,[t.dataset.personaStage]:t.dataset.personaChoice}};render();$('agent-persona-dialog').close();$('preview-notice').textContent='Avatar changed for this preview. Your saved profile is unchanged.';return;}
if(t.dataset.agentExample){$('agent-start-message').value=t.dataset.agentExample;return;}
if(t.hasAttribute('data-badge-refresh')||t.hasAttribute('data-badge-settings')||t.hasAttribute('data-badge-authority')||t.hasAttribute('data-desk-case')||t.hasAttribute('data-case'))$('preview-notice').textContent='Preview only. In Saqr this opens the existing saved case or Settings control.';
});
document.addEventListener('change',e=>{if(e.target.id==='badge-authority-case'){detail.caseId=e.target.value;details();}});
document.addEventListener('submit',e=>{if(e.target.id==='agent-direct-form'){e.preventDefault();$('preview-notice').textContent='Preview only. The real workspace saves the task in one sourcing case.';}});
let exampleTimer;
const researchCase=cases.find(c=>c.id==='sample-research');
for(const c of cases){c.active_authority_version=1;c.mandate={allowed_actions:['draft_rfq','follow_up','compare_offers'],allowed_recipients:[],max_follow_ups:1,max_negotiation_rounds:0};}
function setSample(status,task){
 clearTimeout(exampleTimer);
 researchCase.status=status==='stopped'?'stopped':'active';
 researchCase.agent_activity.research={status,detail:task||({running:'Reading media suppliers’ websites.',waiting:'Waiting for the next permitted search.',needs_buyer:'Confirm whether travel is included.',answer_ready:'Supplier findings saved with their sources.',stopped:'Research stopped. Saved evidence is retained.'}[status])};
 researchCase.execution={case_processing:status==='running',confirmed_executing_role:status==='running'?'Market Research Agent':null};
 statuses[1]={running:'Working',waiting:'Waiting',needs_buyer:'Needs you',answer_ready:'Answer saved',stopped:'Stopped'}[status];
 $('sample-state').value=status;agents=agentPortfolio(cases);render();
}
$('sample-state').addEventListener('change',()=>setSample($('sample-state').value));
$('quiet-preview').addEventListener('click',()=>{const quiet=$('quiet-preview').getAttribute('aria-pressed')!=='true';$('quiet-preview').setAttribute('aria-pressed',String(quiet));appearance();});
$('play-example').addEventListener('click',()=>{
 const frames=[['running','Searching for media suppliers.'],['running','Reading suppliers’ service pages.'],['running','Checking the brief against the evidence.'],['answer_ready','Supplier findings saved with their sources.']];
 let frame=0;
 function next(){const [status,task]=frames[frame++];setSample(status,task);if(frame<frames.length)exampleTimer=setTimeout(next,2600);}
 next();
});
appearance();setSample('running');

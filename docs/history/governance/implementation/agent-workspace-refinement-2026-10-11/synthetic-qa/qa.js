import {renderAgentBadge,renderAgentBadgeDetails} from '/src/agents/badges.js';
import {SOURCING_AGENTS} from '/src/cases/desk.js';
import {AGENTS,AGENT_PROMPTS,renderAgentConversation,renderAgentLauncher} from '/src/agents/workspace.js';
import {escapeHtml as e} from '/src/comparisons/table.js';
import {agentAvatar,personaDialog} from '/src/agents/personas.js';
import {applyWorkspaceAppearance} from '/src/components/workspace-appearance.js';
const $=id=>document.getElementById(id), health={model_configured:true,search:{configured:true},mailbox:'sandbox'};
let preferences={agent_personas:{brief:'gen-5',research:'gen-11',qualification:'gen-3',outreach:'gen-6',comparison:'gen-9'}},agents=[],records={},detail=null,selected='brief',workspaceMode='new',drafts={},conversationDrafts={};
const statuses={Working:'running','Needs you':'needs_buyer',Waiting:'waiting',Saved:'answer_ready',Stopped:'stopped',Queued:'queued'};
const tasks={brief:'Confirm the event date and access window.',research:'Reading supplier service pages.',qualification:'Waiting for current licence evidence.',outreach:'Supplier questions saved for review.',comparison:'Work stopped. Your offer review is saved.'};
function appearance(){applyWorkspaceAppearance({style:'precision',palette:$('palette').value,appearance:$('appearance').value,textSize:$('textSize').value,motion:$('quiet').getAttribute('aria-pressed')==='true'?'quiet':'signature'},document.documentElement);}
function render(){
 const chosen=$('state').value;records={};
 agents=SOURCING_AGENTS.map((role,i)=>{
  const state=chosen==='Mixed states'?['Needs you','Working','Waiting','Saved','Stopped'][i]:chosen;
  const item={id:'review-'+role.stage,title:'Photography for an evening event',data_label:'development_fixture',status:state==='Stopped'?'stopped':'active',updated_at:'2026-10-10T10:30:00Z',active_authority_version:1,mandate:{allowed_actions:['draft_rfq','compare_offers'],max_follow_ups:0,max_negotiation_rounds:0},execution:{case_processing:state==='Working',confirmed_executing_role:role.name},requirements:{requirements:[{},{},{}]},questions:[{status:'open',supplier_id:null}],suppliers:[{id:'s1'},{id:'s2'},{id:'s3'},{id:'s4'}],research:{is_stale:false,actions:Array.from({length:9},(_,n)=>({kind:'read',status:'completed',result:{sources:[{url:`https://example.test/page-${n+1}`}]}}))},qualifications:[{supplier_id:'s1',is_stale:false,gates:[{status:'pass'}]},{supplier_id:'s2',is_stale:false,gates:[{status:'pass'}]},{supplier_id:'s3',is_stale:false,gates:[{status:'unknown'}]}],messages:[{direction:'outbound',status:'draft'},{direction:'outbound',status:'draft'},{direction:'inbound',status:'needs_review'}],quotations:[{supplier_id:'s1'},{supplier_id:'s2'}],conditions:[{status:'unknown'}]};
  records[item.id]=item;
  const step={status:statuses[state],detail:chosen==='Mixed states'?tasks[role.stage]:state==='Working'?'Working on the current case.':state==='Needs you'?'A buyer decision is needed.':state==='Waiting'?'Waiting for the next permitted step.':state==='Saved'?'The current work has been saved.':state==='Stopped'?'Stopped. The saved evidence is retained.':'Open a workspace to continue.',updated_at:item.updated_at};
  return {...role,current:state==='Ready'?null:{item,step},assignments:state==='Ready'?[]:[{item,step}],unavailable:state==='Unavailable'};
 });
 $('roster').innerHTML=agents.map(a=>renderAgentBadge(a,{preferences,health,record:records[a.current?.item.id],detail,unavailable:a.unavailable,selected:a.stage===selected})).join('').replaceAll('aria-controls="command-agent-panel"','aria-controls="sample-workspace"');
 renderDetails();renderWorkspace();
}
function renderDetails(){const panel=$('command-agent-details');panel.hidden=!detail;panel.innerHTML=renderAgentBadgeDetails(detail,{agents,records,cases:Object.values(records),health,healthAt:'2026-10-10T10:30:00Z',unavailable:$('state').value==='Unavailable'});document.querySelectorAll('[data-agent-info]').forEach(b=>b.setAttribute('aria-expanded',String(b.dataset.infoAgent===detail?.stage&&b.dataset.agentInfo===detail?.kind)));}
for(const id of ['palette','appearance','textSize'])$(id).addEventListener('change',appearance);
$('state').addEventListener('change',()=>{detail=null;render();});$('replay').addEventListener('click',render);
$('quiet').addEventListener('click',()=>{$('quiet').setAttribute('aria-pressed',String($('quiet').getAttribute('aria-pressed')!=='true'));appearance();});
document.addEventListener('click',event=>{
 const b=event.target.closest('button');if(!b)return;
 if(b.dataset.agentInfo){detail={stage:b.dataset.infoAgent,kind:b.dataset.agentInfo,caseId:agents.find(a=>a.stage===b.dataset.infoAgent)?.current?.item.id};renderDetails();$('command-agent-details').querySelector('h3')?.focus({preventScroll:true});}
 if(b.hasAttribute('data-close-agent-info')){detail=null;renderDetails();}
 if(b.dataset.agentPersona){$('agent-persona-dialog').innerHTML=personaDialog(SOURCING_AGENTS.find(a=>a.stage===b.dataset.agentPersona),preferences).replace('Your choice saves to your personal profile.','This preview changes the avatar here only.');$('agent-persona-dialog').showModal();}
 if(b.dataset.personaChoice){preferences={agent_personas:{...preferences.agent_personas,[b.dataset.personaStage]:b.dataset.personaChoice}};render();$('agent-persona-dialog').close();$('review-status').textContent='Avatar changed in this preview only.';}
 if(b.hasAttribute('data-persona-close'))$('agent-persona-dialog').close();
 if(b.dataset.deskAgent){selected=b.dataset.deskAgent==='all'?null:b.dataset.deskAgent;detail=null;workspaceMode='new';render();if(selected)$('agent-start-message')?.focus({preventScroll:true});}
 if(b.hasAttribute('data-new-task')){workspaceMode='new';renderWorkspace();}
 if(b.dataset.agentExample){const input=$('agent-start-message');input.value=b.dataset.agentExample;drafts[selected]={...drafts[selected],description:input.value};input.focus();}
 if(b.hasAttribute('data-preview-tool'))$('review-status').textContent='Existing role tools keep their current behavior. This preview changes their shared workspace frame only.';
 if(b.hasAttribute('data-badge-settings')||b.hasAttribute('data-badge-refresh')||b.hasAttribute('data-badge-authority')||b.hasAttribute('data-case')||b.hasAttribute('data-desk-case'))$('review-status').textContent='Preview only. This action uses the existing destination in Saqr; no live work was started.';
});

const questions={brief:'What do you need to buy?',research:'What would you like to find?',qualification:'What should we check?',outreach:'What should we ask the supplier?',comparison:'What would you like to understand?'};
const sampleReplies={brief:'Two photographers for five hours each. The location and date are still open. Which city will the event be in?',research:'I can look for photographers who cover your event area. Which city should I search in? The date can remain open for an initial market scan.',qualification:'I will compare the supplier evidence with the mandatory requirements. Missing evidence stays visible; it does not become a pass.',outreach:'I can prepare the supplier questions. Delivery dates, scope and any price assumptions need confirmation before you send them.',comparison:'I can help check the offer’s figures and conditions. Open assumptions will stay separate from the supplier’s stated terms.'};
const tools={brief:['Requirements','Open questions'],research:['Research goal & allowance','Searches & sources'],qualification:['Supplier evidence','Requirement checks'],outreach:['Drafts & replies','Contact limits'],comparison:['Upload or choose an offer','Offer review & sources']};
function renderWorkspace(){
 const panel=$('sample-workspace');panel.hidden=!selected;if(!selected){panel.innerHTML='';return;}
 panel.innerHTML=`<header class="command-agent-panel-head"><span><b>Workspace</b> · New task</span><button type="button" data-desk-agent="all" aria-label="Close agent workspace">Close workspace ×</button></header>`+renderAgentLauncher(Object.values(records),selected,preferences,true);
}
document.addEventListener('input',event=>{
 const form=event.target.closest('form');if(form?.id==='agent-direct-form'){drafts[selected]={...drafts[selected],[event.target.name]:event.target.value};}
 if(form?.id==='agent-conversation-form')conversationDrafts[selected]=event.target.value;
});
document.addEventListener('change',event=>{if(event.target.id==='badge-authority-case'){detail.caseId=event.target.value;renderDetails();}});
document.addEventListener('submit',event=>{
 if(['agent-direct-form','agent-launch-form'].includes(event.target.id)){event.preventDefault();workspaceMode='saved';renderWorkspace();$('review-status').textContent='Illustrative conversation only. No case was created and no model or search was called.';}
 if(event.target.id==='agent-conversation-form'){event.preventDefault();$('review-status').textContent='Preview only. Your draft stays here; no message or request was sent.';}
});
appearance();render();

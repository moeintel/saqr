import {renderAgentBadge,renderAgentBadgeDetails,badgeWork} from './review-source/badges.js';
import {agentPortfolio} from '/src/cases/desk.js';
import {AGENTS} from '/src/agents/workspace.js';
import {personaDialog,personaFor} from '/src/agents/personas.js';
import {applyWorkspaceAppearance} from '/src/components/workspace-appearance.js';
import {escapeHtml as e} from '/src/comparisons/table.js';

// Separate design review: deterministic fixture; no API calls or account writes.
const sample={id:'badge-demo-photography',title:'Photography for an evening event',status:'active',data_label:'development_fixture',updated_at:'2026-10-10T10:30:00Z',active_authority_version:1,mandate:{allowed_actions:['draft_rfq','compare_offers'],allowed_recipients:[],max_follow_ups:0,max_negotiation_rounds:0},agent_activity:{brief:{status:'answer_ready',detail:'Brief prepared; event date still open.'},research:{status:'needs_buyer',detail:'Review the goal before searching.'},qualification:{status:'blocked',detail:'Current licence evidence is missing.'},comparison:{status:'answer_ready',detail:'Offer read; travel costs still open.'}}};
// Illustrative saved records only. No production metric contract is added by this review.
Object.assign(sample,{
 requirements:{requirements:[{label:'Two photographers'},{label:'Five hours each'},{label:'Abu Dhabi'}]},
 questions:[{status:'open',supplier_id:null,question:'What is the event date?'}],
 suppliers:['Sample Studio A','Sample Studio B','Sample Studio C','Sample Studio D'].map((name,i)=>({id:`sample-studio-${i+1}`,name})),
 research:{actions:[...Array.from({length:9},(_,i)=>({kind:'read',status:'completed',url:`https://studio.example/source-${i+1}`})),{kind:'read',status:'failed',url:'https://studio.example/unavailable'}]},
 qualifications:[{supplier_id:'sample-studio-1',is_stale:false,gates:[{status:'pass'}]},{supplier_id:'sample-studio-2',is_stale:false,gates:[{status:'pass'}]},{supplier_id:'sample-studio-3',is_stale:false,gates:[{status:'unresolved'}]}],
 messages:[{direction:'outbound',status:'draft'},{direction:'outbound',status:'draft'},{direction:'inbound',status:'needs_review'}],
 quotations:[{id:'sample-offer-1',supplier_id:'sample-studio-1',revision:1},{id:'sample-offer-2',supplier_id:'sample-studio-2',revision:1}],
 conditions:[{status:'unresolved',description:'Travel charges are not confirmed.'}],
});
sample.agent_activity.brief.status='needs_buyer';
sample.agent_activity.outreach={status:'needs_buyer',detail:'Review the draft and supplier reply.'};
for(const activity of Object.values(sample.agent_activity))activity.updated_at=sample.updated_at;
const baseActivity=Object.fromEntries(Object.entries(sample.agent_activity).map(([stage,activity])=>[stage,{...activity}]));
const updatedStages=new Set();
const health={model_configured:true,search:{configured:true},mailbox:'sandbox'};
const state={compact:{selected:null,detail:null,open:null}};
let preferences={agent_personas:{brief:'gen-5',research:'gen-11',qualification:'gen-3',outreach:'gen-6',comparison:'gen-9'}},agents=agentPortfolio([sample]);
const $=id=>document.getElementById(id);
const layouts=['compact'];
const previousMetrics=new Map();
const roleName=stage=>AGENTS.find(a=>a.stage===stage).name;
// Outfit colour families in the approved portraits; display only, never authority or health.
const avatarThemes={'gen-1':'prussian','gen-2':'prussian','gen-3':'slate','gen-4':'prussian','gen-5':'slate','gen-6':'prussian','gen-7':'prussian','gen-8':'slate','gen-9':'slate','gen-10':'oxblood','gen-11':'slate','gen-12':'obsidian','gen-13':'obsidian','gen-14':'copper','gen-15':'obsidian'};
const plugIcon='<svg class="connection-plug" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 2v5m6-5v5M5 7h10v2a5 5 0 0 1-5 5v3m-3-3h3M4 7h12"/></svg>';
const count=(items,test=()=>true)=>Array.isArray(items)?items.filter(test).length:null;
const unique=(items,key,test=()=>true)=>Array.isArray(items)?new Set(items.filter(test).map(item=>item[key])).size:null;
const figure=value=>value===null?'—':String(value);
function metrics(stage){
 const cases=sample,definitions={
  brief:[['requirements','requirements',count(cases.requirements?.requirements),'Requirements saved in the current brief. This does not mean every requirement is confirmed.'],['clarify','to clarify',count(cases.questions,q=>q.status==='open'&&!q.supplier_id),'Open buyer questions. Supplier questions and resolved questions are excluded.']],
  research:[['suppliers','suppliers',unique(cases.suppliers,'id'),'Distinct suppliers retained in this case. Discovery does not establish availability or qualification.'],['pages','pages read',unique(cases.research?.actions,'url',a=>a.kind==='read'&&a.status==='completed'),'Distinct pages successfully read. Failed reads and duplicate URLs are excluded.']],
  qualification:[['checked','checked',unique(cases.qualifications,'supplier_id',q=>!q.is_stale),'Suppliers with a current saved assessment. Historical assessments are excluded; checked does not mean passed.'],['gaps','evidence gap',count(cases.qualifications,q=>!q.is_stale&&q.gates.some(g=>g.status!=='pass')),'Assessed suppliers with at least one unsupported requirement. Multiple gaps for one supplier count once.']],
  outreach:[['drafts','drafts',count(cases.messages,m=>m.direction==='outbound'&&m.status==='draft'),'Saved draft messages awaiting review. A draft is not a sent message.'],['replies','to review',count(cases.messages,m=>m.direction==='inbound'&&m.status==='needs_review'),'Received replies awaiting review. This sample mailbox is test-only.']],
  comparison:[['offers','offers',unique(cases.quotations,'supplier_id'),'Suppliers with a saved offer. Revisions count once; an offer may still be incomplete or unsuitable.'],['terms','open term',count(cases.conditions,c=>c.status==='unresolved'),'Unresolved commercial conditions in the current case. No savings or decision readiness is inferred.']],
 };
 return definitions[stage].map(([key,label,value,meaning])=>({key,label,value,meaning}));
}
function renderMetrics(stage,design){
 const items=metrics(stage),content=items.map(m=>{
  const key=`${stage}:${m.key}`,changed=previousMetrics.has(key)&&previousMetrics.get(key)!==m.value;previousMetrics.set(key,m.value);
  return `<span class="metric-item"><strong class="metric-value${changed?' is-updated':''}" data-metric-key="${m.key}">${figure(m.value)}</strong><span>${e(m.label)}</span></span>`;
 }).join('');
 return `<button type="button" class="badge-metrics" data-agent-info="metrics" data-info-agent="${stage}" aria-controls="details-${design}" aria-expanded="${state[design].detail?.kind==='metrics'&&state[design].detail?.stage===stage}" aria-label="Inspect ${e(roleName(stage))} figures: ${items.map(m=>`${figure(m.value)} ${m.label}`).join(', ')}">${content}</button>`;
}
function metricDetails(stage){return `<header class="detail-head"><div><span class="detail-kicker">${e(roleName(stage))} · sample current case</span><h3 id="badge-details-heading" tabindex="-1">What these figures mean</h3></div><button type="button" data-close-agent-info aria-label="Close agent details">Close ×</button></header><div class="metric-explanations">${metrics(stage).map(m=>`<article><h4><strong>${figure(m.value)}</strong> ${e(m.label)}</h4><p>${e(m.meaning)}</p></article>`).join('')}</div><p class="badge-note">Illustrative records for “${e(sample.title)}”. These are current-case counts, not lifetime totals or performance scores. Missing records show —, rather than a guessed zero. Nothing here starts work or grants permission.</p>`;}
function conciseTask(agent){
 if(sample.status==='stopped')return 'Work stopped';
 const tasks={brief:'Confirm event date',research:'Review research goal',qualification:'Licence evidence missing',outreach:'Review draft and reply',comparison:'Travel costs unresolved'};
 if(agent.stage===$('sample-agent').value){
  const status=sample.agent_activity[agent.stage].status;
  if(status==='running')return {brief:'Reading your request',research:'Reading sources',qualification:'Checking licences',outreach:'Preparing a draft',comparison:'Reviewing terms'}[agent.stage];
  if(status==='waiting')return 'Waiting for next step';
  if(status==='answer_ready')return {brief:'Brief saved',research:'Findings saved',qualification:'Checks saved',outreach:'Draft saved',comparison:'Review saved'}[agent.stage];
 }
 return tasks[agent.stage];
}
function roleIcon(stage){
 const parts={
  brief:'<path d="M6 2.5h9l3 3V21H6z"/><path d="M15 2.5V6h3"/><g class="role-motion write-lines"><path d="M9 10h6M9 14h6M9 18h4"/></g>',
  research:'<circle cx="10" cy="10" r="6.5"/><path d="m15 15 5.5 5.5"/><circle class="role-motion search-arc" cx="10" cy="10" r="3.7" stroke-dasharray="6 17"/>',
  qualification:'<path d="m12 2.5 7.5 3v6.2c0 4.4-3.6 7.7-7.5 9.8-3.9-2.1-7.5-5.4-7.5-9.8V5.5z"/><path class="role-motion evidence-check" d="m8 11.5 2.7 2.7 5.3-5.3"/>',
  outreach:'<path d="M5 3.5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4a2 2 0 0 1-2-2v-10a2 2 0 0 1 3-2z"/><g class="reply-dots" fill="currentColor" stroke="none"><circle class="role-motion" cx="7" cy="10.5" r="1.1"/><circle class="role-motion" cx="11.5" cy="10.5" r="1.1"/><circle class="role-motion" cx="16" cy="10.5" r="1.1"/></g>',
  comparison:'<path d="M12 3v18M7 21h10"/><g class="role-motion offer-balance"><path d="M4 7h16M6 7l-3 7h6zM18 7l-3 7h6z"/></g>',
 };
 return `<span class="activity-icon" aria-hidden="true"><svg viewBox="0 0 24 24" focusable="false" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${parts[stage]}</svg></span>`;
}
function statusIcon(label){
 const paths={Waiting:'<circle cx="6" cy="6" r="4.5"/><path class="state-motion clock-hand" d="M6 3v3l2 1"/>',Saved:'<path class="state-motion saved-check" d="m2 6 2.5 2.5L10 3"/>',Stopped:'<g class="state-motion pause-bars"><path d="M4 2v8M8 2v8"/></g>',Ready:'<circle class="state-motion ready-ring" cx="6" cy="6" r="3.5"/>',Queued:'<g class="state-motion queued-lines"><path d="M2 3h8M2 6h6M2 9h4"/></g>',Unavailable:'<path class="state-motion state-settle" d="M6 2v5m0 2v1"/>','Saved state':'<path class="state-motion state-settle" d="M2 6h8"/>'};
 const content=paths[label]?`<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">${paths[label]}</svg>`:'<i></i><i></i><i></i>';
 return `<span class="state-mark" aria-hidden="true">${content}</span>`;
}
function badge(agent,design){
 const s=state[design],template=document.createElement('template');template.innerHTML=renderAgentBadge(agent,{preferences,health,selected:s.selected===agent.stage,detail:s.detail});
 const card=template.content.firstElementChild;
 card.dataset.avatarTheme=avatarThemes[personaFor(agent.stage,preferences)?.id]||'role';
 const working=badgeWork(agent);
 const body=card.querySelector('.compact-body'),work=card.querySelector('.badge-work'),autonomy=card.querySelector('.badge-autonomy'),tools=card.querySelector('.badge-tools');
 // Read from the existing controls; regroup their presentation without changing permissions.
 const label=work.querySelector('.compact-status strong').textContent.trim(),saved=work.querySelector('time');
 const statusMark=statusIcon(label);
 const line=document.createElement('span');line.className='work-line';line.innerHTML=`<strong class="work-label">${statusMark}<span>${e(label)}</span></strong><span class="compact-task">${e(conciseTask(agent))}</span>`;
 work.replaceChildren(line,saved);work.insertAdjacentHTML('afterbegin',roleIcon(agent.stage));
 const face=card.querySelector('.compact-face'),edit=card.querySelector('.edit-avatar');edit.innerHTML='<span>Edit avatar</span>';face.append(edit);
 const autonomyLabel=autonomy.querySelector(':scope>span:first-child');autonomyLabel.className='autonomy-caption';autonomyLabel.textContent='Autonomy level';
 autonomy.querySelector('strong [aria-hidden]')?.remove();
 autonomy.querySelector('strong').textContent=`${working.mode===null?'—':`L${working.mode}`} · ${working.modeLabel}`;
 autonomy.setAttribute('aria-label',`${agent.name} autonomy level: ${working.mode===null?'not recorded':working.mode}, ${working.modeLabel}. Inspect case-specific working limits. Commercial commitments stay with you.`);
 const autonomyValue=document.createElement('span');autonomyValue.className='autonomy-value';
 autonomyValue.append(autonomy.querySelector('.autonomy-dots'),autonomy.querySelector('strong'));autonomy.append(autonomyValue);
 const footer=document.createElement('div');footer.className='badge-footer';
 footer.append(card.querySelector('.badge-launch'),card.querySelector('.compact-count'));
 const meta=document.createElement('div');meta.className='badge-meta';
 const connections=document.createElement('div');connections.className='badge-connections';
 connections.append(tools);meta.append(autonomy,connections);body.append(meta,footer);
 const toolButtons=[...tools.querySelectorAll('button')],toolNames=toolButtons.map(button=>button.getAttribute('aria-label')),toolButton=toolButtons[0],testOnly=toolNames.some(name=>name.includes('Test only'));
 toolButton.removeAttribute('data-connection');toolButton.innerHTML=`<span class="connection-caption">Connections</span><span class="connection-value">${plugIcon}<span>${toolButtons.length}${testOnly?'<small> · test</small>':''}</span></span>`;
 const countLabel=`${toolButtons.length} connection ${toolButtons.length===1?'type':'types'}`;
 toolButton.setAttribute('aria-label',`Inspect ${agent.name} connections: ${countLabel}. ${toolNames.join('; ')}. Setup is not a connectivity test.`);toolButton.title=`${countLabel}: ${toolNames.join(' · ')}. Inspect setup and working limits; not a live connectivity test.`;tools.replaceChildren(toolButton);
 card.querySelector('.badge-launch>span[aria-hidden]')?.remove();
 if(design==='compact')card.querySelector('.compact-portrait').append(card.querySelector('.compact-title'));
 body.insertAdjacentHTML('afterbegin',renderMetrics(agent.stage,design));
 return card.outerHTML.replaceAll('command-agent-details',`details-${design}`).replaceAll('command-agent-panel',`workspace-${design}`).replaceAll('agent-persona-dialog','badge-avatar-dialog');
}
function render(design){
 const s=state[design];document.querySelector(`[data-roster="${design}"]`).innerHTML='<div class="staff-grid">'+agents.map(a=>badge(a,design)).join('')+'</div>';
 const details=$(`details-${design}`);details.hidden=!s.detail;details.innerHTML=(s.detail?.kind==='metrics'?metricDetails(s.detail.stage):renderAgentBadgeDetails(s.detail,{agents,cases:[sample],health,healthAt:'2026-10-10T10:30:00Z'})).replaceAll('badge-authority-case',`badge-authority-case-${design}`).replaceAll('badge-details-heading',`badge-details-heading-${design}`).replaceAll('badge-details-close',`badge-details-close-${design}`).replaceAll('badge-status-refresh',`badge-status-refresh-${design}`);
 const workspace=$(`workspace-${design}`);workspace.hidden=!s.open;workspace.innerHTML=s.open?`<h3>${roleName(s.open)}</h3><p>In Saqr, this action opens the existing workspace on the same page. That workspace’s design is outside this proposal.</p><button type="button" data-close-placeholder>Close sample note ×</button>`:'';
}
function renderAll(){layouts.forEach(render);}
function appearance(){applyWorkspaceAppearance({style:'precision',palette:$('palette').value,appearance:$('mode').value,textSize:$('text-scale').value,motion:$('motion').getAttribute('aria-pressed')==='true'?'quiet':'signature'},document.documentElement);}
function lettering(){document.documentElement.dataset.agentLettering='lilita';}
function sampleState(value){
 const stage=$('sample-agent').value;
 sample.status=value==='stopped'?'stopped':'active';sample.agent_activity=Object.fromEntries(Object.entries(baseActivity).map(([key,activity])=>[key,{...activity}]));
 const running={brief:'Extracting requirements from your request.',research:'Reading supplier service pages.',qualification:'Checking supplier licence evidence.',outreach:'Preparing a supplier message for review.',comparison:'Comparing offer terms and totals.'};
 const saved={brief:'Brief saved with open questions.',research:'Supplier findings saved with sources.',qualification:'Evidence checks saved; one gap remains.',outreach:'Supplier draft saved for review.',comparison:'Offer review saved; travel costs still open.'};
 sample.agent_activity[stage]={...baseActivity[stage],status:value,detail:{needs_buyer:baseActivity[stage].detail,running:running[stage],waiting:'Waiting for the next permitted step.',answer_ready:saved[stage],stopped:'Stopped; saved evidence is retained.'}[value]};
 sample.execution={case_processing:value==='running',confirmed_executing_role:value==='running'?roleName(stage):null};agents=agentPortfolio([sample]);renderAll();
 $('sample-update').disabled=updatedStages.has(stage);$('sample-update').textContent=updatedStages.has(stage)?'Update shown':'Show saved update';
}
for(const id of ['palette','mode','text-scale'])$(id).addEventListener('change',appearance);
$('sample-agent').addEventListener('change',()=>sampleState($('sample-state').value));
$('sample-state').addEventListener('change',()=>sampleState($('sample-state').value));
$('motion').addEventListener('click',()=>{$('motion').setAttribute('aria-pressed',String($('motion').getAttribute('aria-pressed')!=='true'));appearance();});
$('sample-update').addEventListener('click',()=>{
 const stage=$('sample-agent').value,before=metrics(stage);
 if(stage==='brief')sample.requirements.requirements.push({label:'Delivery in JPEG'});
 if(stage==='research')sample.research.actions.push({kind:'read',status:'completed',url:'https://studio.example/source-10'});
 if(stage==='qualification')sample.qualifications.push({supplier_id:'sample-studio-4',is_stale:false,gates:[{status:'pass'}]});
 if(stage==='outreach')sample.messages.push({direction:'outbound',status:'draft'});
 if(stage==='comparison')sample.quotations.push({id:'sample-offer-3',supplier_id:'sample-studio-3',revision:1});
 updatedStages.add(stage);baseActivity[stage].updated_at='2026-10-10T10:31:00Z';sample.agent_activity[stage].updated_at=baseActivity[stage].updated_at;
 agents=agentPortfolio([sample]);renderAll();$('sample-update').disabled=true;$('sample-update').textContent='Update shown';
 $('preview-status').textContent='Sample saved update: '+metrics(stage).map((m,i)=>`${m.label} ${before[i].value===m.value?'unchanged at '+figure(m.value):'changed from '+figure(before[i].value)+' to '+figure(m.value)}`).join('; ')+'.';
});
document.addEventListener('click',event=>{
 const b=event.target.closest('button');if(!b)return;
 if(b.dataset.personaChoice){const stage=b.dataset.personaStage;preferences={agent_personas:{...preferences.agent_personas,[stage]:b.dataset.personaChoice}};renderAll();$('badge-avatar-dialog').close();document.querySelector(`[data-agent-persona="${stage}"]`)?.focus({preventScroll:true});$('preview-status').textContent='Avatar changed in the preview only.';return;}
 const section=b.closest('[data-design]');if(!section)return;const design=section.dataset.design,s=state[design];
 if(b.dataset.agentPersona){$('badge-avatar-dialog').innerHTML=personaDialog(AGENTS.find(a=>a.stage===b.dataset.agentPersona),preferences).replace('Your choice saves to your personal profile.','Changes apply only to this preview.');$('badge-avatar-dialog').showModal();return;}
 if(b.dataset.agentInfo){s.detail=s.detail?.kind===b.dataset.agentInfo&&s.detail?.stage===b.dataset.infoAgent?null:{kind:b.dataset.agentInfo,stage:b.dataset.infoAgent,caseId:sample.id};s.open=null;render(design);$(`badge-details-heading-${design}`)?.focus({preventScroll:true});return;}
 if(b.hasAttribute('data-close-agent-info')){const old=s.detail;s.detail=null;render(design);section.querySelector(`[data-agent-info="${old.kind}"][data-info-agent="${old.stage}"]`)?.focus({preventScroll:true});return;}
 if(b.dataset.deskAgent){s.selected=b.dataset.deskAgent;s.open=b.dataset.deskAgent;s.detail=null;render(design);return;}
 if(b.hasAttribute('data-close-placeholder')){const role=s.selected;s.open=null;s.selected=null;render(design);section.querySelector(`[data-desk-agent="${role}"]`)?.focus({preventScroll:true});return;}
 if(b.hasAttribute('data-badge-settings')||b.hasAttribute('data-badge-refresh')||b.hasAttribute('data-badge-authority')||b.hasAttribute('data-desk-case'))$('preview-status').textContent='Preview only. The existing settings, refresh and case controls are retained in the application.';
});
document.addEventListener('change',event=>{if(event.target.id?.startsWith('badge-authority-case-')){const design=event.target.closest('[data-design]').dataset.design;state[design].detail.caseId=event.target.value;render(design);}});
appearance();lettering();sampleState($('sample-state').value);

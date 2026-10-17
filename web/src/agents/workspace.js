import {badgeConnections,agentDisplayNumber} from './badges.js?v=20261017-command-final';
import {renderFamilyIcon} from '../icon-library/icons.js';
import {renderWorkingSheet,renderSheetHeader,sheetBack} from './working-sheet.js?v=20261011-icon-placement';
import {researchActionLabel} from './research.js?v=20261011-icon-placement';
import {renderK2Brand} from '../components/k2-brand.js?v=20261011-working-sheet';
import {formatReply, renderPending, renderMessage, renderChatInput, renderConversationHeading, replyWork, renderAgentMethod, renderAgentSetup, renderWorkNavigation} from './conversation.js?v=20261011-icon-placement';
import { agentAvatar, avatarEdit } from './personas.js?v=20261017-command-final';
import { escapeHtml as e } from "../comparisons/table.js?v=20261009-integration-repairs";

export const AGENTS = [
  { stage: "brief", name: "Sourcing Brief Agent", job: "Turn your brief into proposed requirements and identify missing buyer decisions.", documents: "Briefs, specifications and scope documents" },
  { stage: "research", name: "Market Research Agent", job: "Find supplier candidates, show the search terms and sources, and keep what needs checking visible.", documents: "Supplier profiles, catalogues and research evidence" },
  { stage: "qualification", name: "Qualification Agent", job: "Check supplier evidence against the current mandatory requirements.", documents: "Certificates, credentials and capability evidence" },
  { stage: "outreach", name: "Outreach & Negotiation Agent", job: "Interpret correspondence and propose clarification or negotiation questions.", documents: "Supplier replies, RFQs and statements of work" },
  { stage: "comparison", name: "Commercial Intelligence Agent", job: "Read the offer, check its arithmetic and conditions, and identify questions before a commercial decision.", documents: "Commercial offers, price schedules and revised quotations" },
];

const requestIsActive=turn=>turn.status==='pending'&&Date.now()-Date.parse(turn.created_at)<120000;
const conversationTime=value=>{const date=new Date(value);return Number.isNaN(date.valueOf())?'Time unavailable':date.toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'});};
const amount = (value, currency) => value == null ? "Unknown" : `${Number(value).toLocaleString("en-AE", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${e(currency || "currency unknown")}`;
const list = (items) => items?.length ? `<ul>${items.map((text) => `<li>${e(text)}</li>`).join("")}</ul>` : "<p>No items recorded.</p>";
const source = (analysis, location) => location ? `<button class="text-button" type="button" data-analysis-source="${e(analysis.id)}" data-source-page="${location.page}" data-source-excerpt="${e(location.excerpt)}">Source · page ${location.page} ↗</button>` : "";

export const AGENT_PROMPTS = {
  brief: ['Help me write a clear purchasing brief.', 'What details are missing from my request?'],
  research: ['Two photographers for five hours each.', 'Find media production companies in Abu Dhabi.'],
  qualification: ['What evidence should I ask this supplier for?', 'Explain the current supplier checks.'],
  outreach: ['Help me ask a supplier for a quotation.', 'Draft a polite request to clarify delivery.'],
  comparison: ['Help me understand a commercial offer.', 'What costs and conditions should I check?'],
};
const startQuestions={
  brief:'What do you need to buy?',
  research:'What would you like to find?',
  qualification:'What should we check?',
  outreach:'What should we ask the supplier?',
  comparison:'What would you like to understand?',
};
const workspacePortrait=(stage,values)=>`<div class="workspace-portrait">${agentAvatar(stage,values,'workspace-photo')}${avatarEdit(stage,AGENTS.find(item=>item.stage===stage).name)}</div>`;
const shortNames={brief:'Brief',research:'Research',qualification:'Qualification',outreach:'Outreach',comparison:'Commercial'};
const stepNames={brief:'Define',research:'Explore',qualification:'Qualify',outreach:'Engage',comparison:'Decide'};
// Reuse the shared hover, keyboard focus and Escape help behavior.
const agentHelp=(id,label,copy)=>`<span class="saved-search-help agent-context-help"><button type="button" class="agent-help-trigger" aria-label="${e(label)}" aria-describedby="${e(id)}">i</button><span id="${e(id)}" class="saved-search-hint" role="tooltip">${e(copy)}</span></span>`;
export function renderAgentSwitcher(stage, values={}, landing=false) {
  return `<nav class="agent-workspace-nav" aria-label="Choose an agent">${AGENTS.map(item=>`<button type="button" ${landing?`data-desk-agent="${item.stage}"`:`data-view="agent-${item.stage}"`} aria-current="${stage===item.stage?'page':'false'}">${agentAvatar(item.stage,values,'avatar-small')}<span>${shortNames[item.stage]}</span></button>`).join('')}</nav>`;
}
export function conversationState(item,stage,now=Date.now()) {
  const chat=item.conversation_activity?.[stage],work=item.agent_activity?.[stage]||item.run?.steps?.[stage];
  const handover=item.agent_entries?.[stage]?.handovers?.at(-1);
  const stamp=chat?.updated_at||handover?.created_at||item.updated_at;
  if(item.status==='stopped')return {label:'Work stopped',tone:'saved',stamp,started:Boolean(chat)};
  if(chat?.status==='pending')return {label:now-Date.parse(chat.updated_at)<120000?'Preparing a reply':'Reply interrupted',tone:now-Date.parse(chat.updated_at)<120000?'working':'attention',stamp,started:true};
  if(chat?.status==='failed')return {label:'Reply needs attention',tone:'attention',stamp,started:true};
  if(!chat&&handover?.requirement_version&&handover.requirement_version!==item.active_requirement_version)return {label:'Review earlier handover',tone:'attention',stamp,started:false};
  const status=work?.status;
  const working=['running','queued'].includes(status);
  const attention=['needs_buyer','needs_detail','failed','blocked','needs_review','changed','limit','incomplete'].includes(status);
  return {label:working?(status==='queued'?'Queued':'Work in progress'):attention?({changed:'Case changed',limit:'Allowance reached',needs_detail:'A detail will help'}[status]||'Needs you'):status==='paused'?'Paused':chat?'Conversation saved':'No conversation yet',tone:working?'working':attention?'attention':'saved',stamp,started:Boolean(chat)};
}
const recordLabel=item=>item.data_label==='development_fixture'?' · Test data':'';
const caseReference=item=>String(item.id||'').slice(-8).toUpperCase();
function entryLabel(item,stage) {
  const entry=item.agent_entries?.[stage],first=entry?.first;
  const source=key=>shortNames[key]||'another agent';
  if(first?.kind==='workflow_handoff')return `Handed over by ${source(first.source_agent)}`;
  const later=entry?.handovers?.at(-1);
  if(later)return `${first?.kind==='unknown'?'Earlier source unknown':'Started by you'} · later from ${source(later.source_agent)}`;
  return first?.kind==='user_direct_new'?'Started by you':first?.kind==='user_direct_existing'?'You opened this case':'Starting source not recorded';
}
function handoverReady(item,stage) {return !item.conversation_activity?.[stage] && Boolean(item.agent_entries?.[stage]?.handovers?.length);}
const recordMore=(stage,kind,count)=>count>5?`<button type="button" class="agent-record-more" data-agent-more="${kind}" data-record-count="${count}" aria-expanded="false" aria-controls="${stage}-${kind}-records">Show more (${count-5})</button>`:'';
const recordStamp=value=>Date.parse(value)||0;
const hasRoleWork=activity=>activity?.status&&!['pending','standby'].includes(activity.status);
const nextCaseAction={brief:'Continue brief',research:'Review research',qualification:'Review checks',outreach:'Review wording',comparison:'Review offer'};
function activityState(status) {
  const working=['running','queued'].includes(status);
  const labels={running:'Working',queued:'Queued',needs_detail:'A detail will help',needs_buyer:'Needs you',needs_review:'Needs review',failed:'Needs review',blocked:'Blocked',changed:'Case changed',limit:'Allowance reached',incomplete:'Needs review',paused:'Paused',stopped:'Work stopped'};
  return {label:labels[status]||'Saved work',tone:working?'working':['needs_detail','needs_buyer','needs_review','failed','blocked','changed','limit','incomplete'].includes(status)?'attention':'saved',status};
}
// Group by the durable case; no conversation or saved output becomes another case row.
export function agentCaseWork(cases,stage,now=Date.now()) {
  const unique=new Map(cases.filter(item=>item.data_label!=='illustrative_scenario').map(item=>[item.id,item]));
  return [...unique.values()].flatMap(item=>{
    const chat=item.conversation_activity?.[stage],activity=item.agent_activity?.[stage]||item.run?.steps?.[stage];
    const entry=item.agent_entries?.[stage],handover=entry?.handovers?.at(-1);
    const jobs=(item.agent_jobs||[]).filter(job=>job.agent===stage).sort((a,b)=>recordStamp(b.updated_at)-recordStamp(a.updated_at));
    if(!chat&&!jobs.length&&!hasRoleWork(activity)&&!handover&&(!entry?.first||entry.first.kind==='unknown'))return [];
    const events=[];
    if(hasRoleWork(activity))events.push({...activityState(activity.status),stamp:activity.updated_at||item.updated_at});
    if(chat)events.push({...conversationState(item,stage,now),...(chat.is_current===false?{label:'Review earlier context',tone:'attention',status:'changed'}:{status:chat.status}),stamp:chat.updated_at||item.updated_at});
    if(jobs.length)events.push({...activityState(jobs[0].is_current===false?'changed':jobs[0].status),stamp:jobs[0].updated_at});
    if(handoverReady(item,stage))events.push({...conversationState(item,stage,now),label:handover.requirement_version&&handover.requirement_version!==item.active_requirement_version?'Review earlier handover':'Handover ready',stamp:handover.created_at||item.updated_at});
    events.sort((a,b)=>recordStamp(b.stamp)-recordStamp(a.stamp));
    const state=item.status==='stopped'?{label:'Work stopped',tone:'saved',status:'stopped'}:events[0]||{label:'Ready to continue',tone:'saved'};
    const next=state.status==='stopped'?'Review saved work':state.tone==='working'?'View progress':state.status==='needs_detail'?'Answer question':state.status==='changed'?'Review context':state.tone==='attention'?'Review needed':nextCaseAction[stage];
    return [{item,jobs,state,next,stamp:events[0]?.stamp||item.updated_at}];
  }).sort((a,b)=>({attention:0,working:1,saved:2}[a.state.tone]-{attention:0,working:1,saved:2}[b.state.tone])||recordStamp(b.stamp)-recordStamp(a.stamp)||String(a.item.id).localeCompare(String(b.item.id)));
}
function agentCaseRow(record,stage,index) {
  const {item,state,next,stamp,jobs}=record,title=item.title||item.description,helpId=`${stage}-work-${index}-help`;
  const date=new Date(stamp),valid=!Number.isNaN(date.valueOf()),updated=valid?conversationTime(stamp):'Time unavailable';
  const activity=item.agent_activity?.[stage]||item.run?.steps?.[stage];
  const icon=['stopped','paused'].includes(state.status)?'paused':state.tone==='working'?'working':jobs.length||hasRoleWork(activity)?(stage==='comparison'?'commercial':stage):handoverReady(item,stage)?'method':'messages';
  const details=[title,state.label,next,updated,caseReference(item),item.jurisdiction||'Area to confirm',entryLabel(item,stage),item.active_requirement_version?'Brief v'+item.active_requirement_version:'',recordLabel(item).replace(' · ',''),jobs.length?`${jobs.length} saved output${jobs.length===1?'':'s'} inside this case`:'' ].filter(Boolean).join(' · ');
  return `<li class="saved-search-help agent-case-row" data-agent-record-index="${index}" ${index>=5?'hidden':''} data-conversation-title="${e(title+' '+caseReference(item)+' '+jobs.map(job=>job.title).join(' '))}"><button type="button" class="agent-case-choice" data-case="${e(item.id)}" data-view="agent-${stage}" aria-label="${e((item.status==='stopped'?'Review saved case: ':'Continue case: ')+title)}" aria-describedby="${helpId}">${renderFamilyIcon(icon,{size:18})}<span class="agent-case-copy"><strong>${e(title)}</strong></span><span class="agent-case-next">${e(next)}</span><span class="agent-choice-state" data-work-state="${state.tone}" ${item.status==='stopped'?'data-stopped="true"':''}>${e(state.label)}</span><time ${valid?`datetime="${date.toISOString()}"`:''}>${e(updated)}</time><span class="agent-record-arrow" aria-hidden="true">→</span></button><span id="${helpId}" class="saved-search-hint" role="tooltip">${e(details)}</span></li>`;
}
export function renderAgentSavedCases(cases,stage) {
  const records=agentCaseWork(cases,stage);
  return `<section class="agent-conversation-group agent-case-work"><header class="agent-desk-section-head"><div>${renderFamilyIcon('cases',{size:19})}<h3>Your work with this agent</h3>${agentHelp(`${stage}-work-help`,'About your work with this agent','Each case appears once. Its conversations, current work, sources and saved outputs stay together. Opening a case makes no AI request.')}</div><span>${records.length} case${records.length===1?'':'s'}</span></header>${records.length?`<div class="agent-work-list-head" aria-hidden="true"><span></span><span>Case</span><span>Next step</span><span>Status</span><span>Updated</span><span></span></div><ul id="${stage}-work-records" class="agent-work-case-list" aria-label="Your cases with this agent">${records.map((record,index)=>agentCaseRow(record,stage,index)).join('')}</ul>${recordMore(stage,'work',records.length)}`:'<p class="agent-conversation-empty">No work with this agent yet. Start a task or use an existing case.</p>'}</section><p id="agent-conversation-no-match" class="agent-conversation-empty" hidden>No matching case.</p>`;
}
function renderAgentCasePicker(cases,stage) {
  const linked=new Set(agentCaseWork(cases,stage).map(record=>record.item.id));
  const available=[...new Map(cases.filter(item=>item.data_label!=='illustrative_scenario'&&!linked.has(item.id)).map(item=>[item.id,item])).values()].sort((a,b)=>recordStamp(b.updated_at)-recordStamp(a.updated_at));
  return `<section id="agent-existing-case-slot" class="agent-case-picker" aria-labelledby="agent-case-picker-heading" hidden><header class="agent-desk-section-head"><div><h3 id="agent-case-picker-heading">Choose an existing case</h3>${agentHelp(`${stage}-picker-help`,'About choosing a case','Bring this specialist into a saved case. Cases already in Your work with this agent stay in that list.')}</div><button type="button" class="agent-new-close" data-agent-existing="${stage}" aria-label="Close case picker">Close <span aria-hidden="true">×</span></button></header><label class="agent-conversation-search">${renderFamilyIcon('search',{size:18})}<input id="agent-existing-case-search" type="search" placeholder="Find an existing case" aria-label="Find an existing case"></label><section class="agent-conversation-group"><ul id="${stage}-available-records" class="agent-record-list agent-case-list">${available.map((item,index)=>{const title=item.title||item.description,helpId=`${stage}-available-${index}-help`;return `<li class="saved-search-help agent-record-help" data-agent-record-index="${index}" ${index>=5?'hidden':''} data-conversation-title="${e(title+' '+caseReference(item))}"><button type="button" data-case="${e(item.id)}" data-view="agent-${stage}" aria-label="${item.status==='stopped'?'Review saved case':'Open with this agent'}: ${e(title)}" aria-describedby="${helpId}"><i class="agent-record-bullet" aria-hidden="true"></i><span class="agent-record-title">${e(title)}</span>${item.status==='stopped'?'<span class="agent-record-state">Stopped</span>':''}<span class="agent-record-arrow" aria-hidden="true">›</span></button><span id="${helpId}" class="saved-search-hint" role="tooltip">${e(caseReference(item)+' · '+(item.jurisdiction||'Area to confirm')+recordLabel(item))}</span></li>`;}).join('')}</ul>${recordMore(stage,'available',available.length)}</section>${available.length?'':'<p class="agent-conversation-empty">All saved cases are already in your work with this agent.</p>'}<p id="agent-picker-no-match" class="agent-conversation-empty" hidden>No matching case.</p></section>`;
}
export function renderSavedJob(data,jobId) {
  const job=(data.agent_jobs||[]).find(item=>item.id===jobId);
  if(!job)return '<h2>Saved output unavailable</h2><p>The case and its retained records remain available.</p>';
  const header=`<span class="workspace-role" data-saved-job="${e(jobId)}">${e(caseReference(data))} · SAVED OUTPUT</span><h2>${e(job.title)}</h2><p>${e(data.title)} · ${e(conversationTime(job.updated_at))}</p><p class="small-note">${job.is_current===true?'Matches the current case context.':job.is_current===false?'Earlier case context. Review current records before relying on this work.':'The context of this saved pipeline step was not recorded.'}</p>`;
  const draft=(data.drafts||[]).find(item=>item.id===jobId);
  if(draft)return header+`<p>Brief v${e(draft.requirement_version)} · ${e(draft.status)}</p>${draft.body?formatReply(draft.body):'<p>No wording was saved for this request.</p>'}${draft.error?`<p>${e(draft.error)}</p>`:''}<p class="small-note">Saved wording does not confirm requirements or authorize a supplier action.</p>`;
  const analysis=(data.agent_analyses||[]).find(item=>item.id===jobId);
  if(analysis)return header+renderAnalysis(analysis,true);
  const check=(data.qualifications||[]).find(item=>'check:'+item.supplier_id===jobId);
  if(check)return header+`<h3>${e(check.supplier_name)}</h3>${check.gates.map(gate=>`<p><strong>${e(gate.label)}</strong><br>${e({pass:'Meets the requirement',fail:'Does not meet the requirement',unknown:'Evidence needed'}[gate.status]||'Check the saved result')}${gate.evidence_id?` <button type="button" class="text-button" data-evidence="${e(gate.evidence_id)}">View source ↗</button>`:''}</p>`).join('')}`;
  const step=data.run?.steps?.[job.agent];
  return header+`<p>${e(step?.detail||'Open the saved research and sources in this workspace.')}</p>`;
}
function renderSpecialistConnections(stage,health={}) {
  const agent=AGENTS.find(item=>item.stage===stage),connections=badgeConnections(health);
  const keys=stage==='research'?['model','search']:stage==='outreach'?['model','mailbox']:['model'];
  return `<aside class="agent-desk-connections" aria-label="Connections for this agent"><header class="agent-desk-section-head"><div>${renderFamilyIcon('connections',{size:25})}<h3>Connections</h3>${agentHelp(`${stage}-connections-help`,'About agent connections',`Setup is checked when used. Connections do not grant permission to act. Case documents: ${agent.documents}. Saved case & evidence keeps the current brief, sources and history.`)}</div><button type="button" data-badge-popout="connections" data-info-agent="${stage}" aria-haspopup="dialog" aria-controls="agent-badge-popout" aria-expanded="false" aria-label="Inspect agent connections">${renderFamilyIcon('settings',{size:16})}</button></header><ul>${keys.map(key=>{const c=connections[key];return `<li><span>${renderFamilyIcon(key==='search'?'search':key==='mailbox'?'outreach':'messages',{size:24})}</span><div><strong>${e(c.title)}</strong><small data-connection-state="${c.tone}">${e(c.state)}</small></div></li>`;}).join('')}<li><span>${renderFamilyIcon('upload',{size:24})}</span><div><strong>Case documents</strong></div></li><li><span>${renderFamilyIcon('evidence',{size:24})}</span><div><strong>Saved case &amp; evidence</strong></div></li></ul></aside>`;
}
export function renderAgentLobby(cases,stage,values={},health={},{entry='lobby',controls='',caseOpen=false}={}) {
  const agent=AGENTS.find(item=>item.stage===stage);if(!agent)return '';
  const work=agentCaseWork(cases,stage);
  const body=caseOpen?'<div id="agent-new-conversation-slot" hidden></div><div id="agent-existing-case-slot" hidden></div><div id="agent-open-case-slot" class="agent-open-case-slot"></div>':`<div id="agent-new-conversation-slot">${entry==='new'?renderAgentNewConversation(stage):''}</div>${renderAgentCasePicker(cases,stage)}<div class="agent-conversation-toolbar"><label class="agent-conversation-search">${renderFamilyIcon('search',{size:18})}<input id="agent-conversation-search" type="search" placeholder="Find a case in your work" aria-label="Find a case in your work"></label><span>Updated · UAE time</span></div><div class="agent-dashboard-grid"><div class="agent-saved-cases">${renderAgentSavedCases(cases,stage)}</div></div>`;
  return `<section class="agent-conversation-lobby" data-agent-stage="${stage}" aria-label="${e(agent.name)} dashboard"><div class="agent-lobby-masthead">${controls}<header class="agent-lobby-head"><div class="agent-lobby-title"><span class="workspace-role"><span class="agent-rail-number">${String(agentDisplayNumber(stage)).padStart(2,'0')}</span>Sourcing specialist · ${stepNames[stage]}</span><div class="agent-lobby-heading"><h2 id="agent-start-heading" tabindex="-1">${e(agent.name)}</h2>${agentHelp(`${stage}-purpose-help`,`About ${agent.name}`,agent.job)}</div><div class="agent-lobby-summary"><dl class="agent-lobby-metrics"><div><dt>cases</dt><dd>${work.length}</dd></div><div><dt>need you</dt><dd>${work.filter(record=>record.state.tone==='attention').length}</dd></div><div><dt>working</dt><dd>${work.filter(record=>record.state.tone==='working').length}</dd></div></dl><div class="agent-lobby-actions"><button class="button button-primary" type="button" data-agent-new="${stage}" aria-controls="agent-new-conversation-slot" aria-expanded="${!caseOpen&&entry==='new'}">+ Start a task</button><button type="button" class="agent-existing-trigger" data-agent-existing="${stage}" aria-controls="agent-existing-case-slot" aria-expanded="false">Use an existing case</button></div></div></div>${workspacePortrait(stage,values)}${renderSpecialistConnections(stage,health)}</header></div><div class="agent-lobby-sheet">${body}</div></section>`;
}
export function renderAgentPanel(cases, stage, values={}, caseOpen=false,entry='lobby',health={}) {
  const agent=AGENTS.find(item=>item.stage===stage);
  const controls=`<header class="command-agent-panel-head"><span class="agent-panel-label">Specialist workspace</span><button type="button" class="agent-roster-back" data-agent-roster aria-label="Show full five-agent board"><svg class="agent-back-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"/></svg> Full agents view</button>${caseOpen?`<button type="button" class="agent-conversations-back" data-agent-conversations="${stage}">← Your work</button>`:''}<button class="agent-command-back" type="button" data-desk-agent="all" aria-label="Collapse agent workspace"><svg class="agent-back-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 15 6-6 6 6"/></svg><span>Collapse</span></button></header>`;
  return `<section id="command-agent-panel" class="command-agent-panel" data-agent-stage="${agent?.stage||''}" data-entry="${caseOpen?'case':entry==='new'?'new':'lobby'}" ${agent?'':'hidden'} aria-label="Agent workspace">${agent?`<div id="command-agent-content">${renderAgentLobby(cases,stage,values,health,{entry,controls,caseOpen})}</div><div class="workspace-support"><div id="command-agent-context"></div><section id="command-agent-details" class="badge-details workspace-inspector" aria-live="polite" hidden></section></div>`:''}</section>`;
}
const startHelp=stage=>{
  const agent=AGENTS.find(item=>item.stage===stage);
  return agentHelp(`${stage}-start-help`,'About starting a task',`${agent.job} Your request is saved as a case. You confirm the important decisions. ${stage==='research'?'Review the goal before any search starts.':'Suggestions stay separate from confirmed purchasing decisions.'}`);
};
function renderAgentStartControls(stage) {
  return `<form id="agent-direct-form" data-agent="${stage}" class="agent-form agent-composer"><label class="sr-only" for="agent-start-message">What do you need help with?</label><textarea id="agent-start-message" name="description" required minlength="10" maxlength="4000" rows="3" placeholder="Describe it in your own words. Start with what you know."></textarea><div class="agent-composer-footer"><button type="submit" class="button button-primary">Start task →</button></div><p class="form-error" role="alert" hidden></p></form><div class="agent-starters" aria-label="Example requests"><span class="starter-caption">Try a starting point</span>${AGENT_PROMPTS[stage].map(text=>`<button class="text-button" type="button" data-agent-example="${e(text)}">${e(text)}</button>`).join('')}</div>`;
}
export function renderAgentNewConversation(stage) {
  if(!AGENTS.some(agent=>agent.stage===stage))return '';
  return `<section class="agent-launcher agent-new-conversation" aria-labelledby="agent-composer-heading"><header><h3 id="agent-composer-heading" tabindex="-1">${startQuestions[stage]}</h3>${startHelp(stage)}<button type="button" class="agent-new-close" data-agent-new="${stage}" aria-label="Close new conversation">Close <span aria-hidden="true">×</span></button></header>${renderAgentStartControls(stage)}</section>`;
}
export function renderAgentLauncher(cases, stage, values={}, inline=false) {
  const agent=AGENTS.find(item=>item.stage===stage);if(!agent)return '';
  return `<section class="agent-landing agent-launcher focused-launcher${inline?' agent-inline-launcher':''}" aria-label="${e(agent.name)} workspace">${inline?renderAgentSwitcher(stage,values,true):'<header class="agent-landing-top"><button class="text-button" type="button" data-desk-agent="all">← Command</button></header>'+renderAgentSwitcher(stage,values,true)}<div class="workspace-layout">${workspacePortrait(stage,values)}<div class="agent-start workspace-copy"><div class="agent-welcome"><div class="agent-launcher-role"><span class="workspace-role">${e(agent.name)}</span>${startHelp(stage)}</div><${inline?'h2':'h1'} id="agent-start-heading" tabindex="-1">${startQuestions[stage]}</${inline?'h2':'h1'}></div>${renderAgentStartControls(stage)}</div></div></section>`;
}
export function renderAgentHeader(data, stage, values={}, health={}) {
  const agent=AGENTS.find(item=>item.stage===stage), r=data.research;
  const turns=(data.agent_conversations||[]).filter(item=>item.agent===stage);
  const pending=turns.some(requestIsActive);
  const active=data.status!=='stopped'&&(stage==='research'?['queued','running'].includes(r?.status):pending);
  const runningAction=(r?.actions||[]).findLast(action=>action.status==='running');
  const researchWork=r?.status==='queued'?'Research queued':runningAction?researchActionLabel(runningAction):'Researching the market';
  const stopped=data.status==='stopped';
  const title=data.title||data.description||'Untitled case';
  const attention=!stopped&&!active&&(stage==='research'?['needs_detail','failed','unavailable','needs_review','limit'].includes(r?.status):turns.at(-1)?.status==='failed');
  const connected=health.search?.configured??Boolean(health.search?.provider&&health.search.provider!=='unconfigured');
  const connection=stage==='research'?(health.search?.provider==='replay'?'Development replay':connected?'Web search set up':'Saved records available'):health.model_configured?'AI assistance set up':'Saved records available';
  return `<header class="agent-heading agent-focus-heading">${workspacePortrait(stage,values)}<div class="workspace-copy"><span class="workspace-role">${e(agent.name)}</span><h2 id="agent-heading" tabindex="-1">${e(title)}</h2><span class="agent-heading-state" data-work-state="${active?'working':attention?'attention':'saved'}"><i aria-hidden="true"></i>${stopped?'Saved case · work stopped':active?e(stage==='research'?researchWork:replyWork):attention?(stage==='research'&&r?.status==='needs_detail'?'Your input will help':stage==='research'?'Research needs attention':'Reply needs attention'):'Saved to this case'}</span></div>${renderK2Brand(health,{stage,values})}<button type="button" class="agent-connection-pill" data-action="research-connections">${connection}</button></header><div class="agent-brief-strip"><span>${e(stage==='research'?r?.state?.location||'Area not confirmed':data.jurisdiction||'Area not confirmed')} · Brief v${e(data.active_requirement_version||data.requirements?.version||1)}</span><button type="button" class="text-button" data-view="desk">Case overview →</button></div>`;
}
function replyMetadata(turn) {
  const model=turn.model?.model_id||turn.model?.label||'Language assistance';
  const modelName=/k2/i.test(model)?'K2 Horizon':model;
  return `<time datetime="${e(turn.created_at||'')}" title="${e(conversationTime(turn.created_at))}">${e(conversationTime(turn.created_at))}</time><span class="chat-model" title="${e(model)}">${e(modelName)}</span>`;
}
export function renderAgentConversation(data,stage,health={},supplierId=null,values={}) {
  const turns=(data.agent_conversations||[]).filter(item=>item.agent===stage);
  const pending=turns.some(requestIsActive);
  const unavailable=health.model_configured===false, stopped=data.status==='stopped', blocked=stopped||pending||unavailable||turns.length>=20;
  const messages=turns.map((turn,index)=>{
    const key=turn.id||`${stage}-${index}`;
    const supplier=turn.supplier_id?(data.suppliers.find(s=>s.id===turn.supplier_id)?.name||'Supplier'):'';
    const buyer=renderMessage(stage,values,formatReply(turn.message),{buyer:true,label:'You'+(supplier?' · '+supplier:''),metadata:supplier?`<span>About ${e(supplier)}</span>`:'',key:key+'-buyer'});
    if(turn.status==='pending'&&requestIsActive(turn)&&!stopped)return buyer+renderPending(replyWork,stage,values);
    const body=turn.status==='pending'?'<p class="small-note">This saved request has no current reply. Check the case before sending it again.</p>':turn.status==='failed'?`<p class="inline-error">Reply unavailable: ${e(turn.error)} Your message is saved.</p>`:`${formatReply(turn.reply)}${(turn.source_ids||[]).length?`<div class="chat-sources">${turn.source_ids.map((id,index)=>`<button class="text-button" type="button" ${(data.evidence||[]).some(item=>item.id===id)?'data-evidence':'data-document'}="${e(id)}">Source ${index+1} ↗</button>`).join('')}</div>`:''}${turn.is_stale?'<small>Earlier context · review current records before relying on this reply.</small>':''}`;
    return buyer+renderMessage(stage,values,body,{key:key+'-'+turn.status,status:turn.status==='failed'?'failed':turn.status==='pending'?'interrupted':'',metadata:!['pending','failed'].includes(turn.status)?replyMetadata(turn):''});
  }).join('');
  return `<section class="specialist-conversation" aria-label="Agent conversation">${renderConversationHeading(stage)}<div id="agent-conversation-scroll" class="conversation-messages" role="region" aria-label="Saved conversation" tabindex="0">${turns.length?messages:`${renderMessage(stage,values,formatReply(data.description),{buyer:true,label:'Your saved request',key:stage+'-saved-request'})}<div class="conversation-empty"><h3>${e(startQuestions[stage])}</h3><p>Add what you know, ask a question, or use the work beside this conversation.</p></div>`}<div id="agent-pending" hidden></div></div><div class="agent-composer-dock"><form id="agent-conversation-form" data-agent="${stage}" data-supplier="${e(supplierId||'')}" class="agent-composer"><label class="sr-only" for="specialist-message">Message ${e(AGENTS.find(a=>a.stage===stage).name)}</label>${renderChatInput({id:'specialist-message',placeholder:'Message this agent…',disabled:blocked})}<div class="agent-composer-footer"><span>${pending?'Request in progress':stopped?'Saved conversation · work stopped':''}</span><span class="message-budget">${turns.length} / 20</span></div>${unavailable?'<p class="small-note">AI is not connected. Your saved records and role tools remain available beside the conversation.</p>':''}<p class="form-error" role="alert" hidden></p></form></div></section>`;
}
function renderAgentSavedOutputs(data,stage) {
  const jobs=(data.agent_jobs||[]).filter(job=>job.agent===stage);
  if(!jobs.length)return '';
  return `<div class="agent-case-saved-outputs"><h4>Saved outputs</h4><ul>${jobs.map(job=>`<li><button type="button" data-agent-job="${e(job.id)}" aria-label="Review saved work: ${e(job.title)}">${renderFamilyIcon(stage==='comparison'?'commercial':stage,{size:20})}<span><strong>${e(job.title)}</strong><small>${e(conversationTime(job.updated_at))} · ${job.is_current===false?'Earlier context':job.is_current===true?'Current case context':'Context not recorded'}</small></span><span class="agent-record-arrow" aria-hidden="true">→</span></button></li>`).join('')}</ul></div>`;
}
export function renderAgentWorkLayout(data,stage,work,health={},supplierId=null,values={}) {
  const turns=(data.agent_conversations||[]).filter(item=>item.agent===stage);
  const steps=turns.length?`<details id="agent-work-record"><summary>Saved work record · ${turns.length}</summary><ol class="agent-work-record">${turns.slice(-5).map(turn=>`<li data-step-state="${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?'running':'interrupted'):turn.status==='failed'?'failed':'completed'}"><i class="research-step-symbol" aria-hidden="true">${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?'':'—'):turn.status==='failed'?'!':'✓'}</i><div><strong>${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?e(replyWork):'No current reply'):turn.status==='failed'?'Reply needs attention':'Reply saved'}</strong><small>${e(conversationTime(turn.created_at))}${turn.is_stale?' · Earlier context':''}</small></div></li>`).join('')}</ol></details>`:'<details id="agent-work-record"><summary>Saved work record</summary><p class="small-note">No reply has been saved with this agent yet. Your case and evidence remain available.</p></details>';
  const setup=renderAgentSetup(data,stage,health).replace('<section id="agent-setup-controls"','<section data-sheet-view hidden id="agent-setup-controls"').replace('<header class="agent-section-heading">',sheetBack(stage)+'<header class="agent-section-heading">');
  const method=renderAgentMethod(stage,{visual:true}).replace('<section id=', '<section data-sheet-view hidden id=').replace('<header class="agent-section-heading">',sheetBack(stage)+'<header class="agent-section-heading">');
  const record=steps.replace('id="agent-work-record"','id="agent-replies-record" open');
  return `<div class="agent-focus-layout">${renderAgentConversation(data,stage,health,supplierId,values)}<aside id="agent-work-scroll" class="agent-work-column agent-sheet" data-sheet-view="agent-current-work" aria-label="${e(shortNames[stage])} work" tabindex="0">${renderSheetHeader(data,stage,supplierId)}<div class="sheet-viewport"><section id="agent-inline-inspection" class="research-inline-inspection sheet-inspection" aria-label="Source details" hidden><button type="button" class="sheet-back" data-agent-source-close>← Back to work</button><div id="agent-inspection-content"></div></section><div id="agent-work-content">${renderWorkingSheet(data,stage,supplierId)}<section id="agent-work-tools" class="sheet-view sheet-tools" data-sheet-view hidden>${sheetBack(stage)}<h3>Review current work</h3>${work}</section>${setup}${method}<section id="agent-work-record" class="sheet-view sheet-record" data-sheet-view hidden>${sheetBack(stage)}<h3>Saved work</h3>${renderAgentSavedOutputs(data,stage)}${record}</section></div></div>${renderWorkNavigation(stage)}</aside></div>`;
}

export function renderAgentWorkspace(data, stage, supplierId, options={}) {
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent || stage !== "comparison") return "";
  const needsSupplier = true;
  const analyses = (data.agent_analyses || []).filter((item) => item.agent === stage);
  const stopped = data.status === "stopped";
  const focus=(data.agent_conversations||[]).filter(turn=>turn.agent===stage).at(-1)?.message||"";
  return `<div class="content-limit agent-workspace agent-comparison">${renderAgentHeader(data, stage, options.preferences, options.health)}${renderAgentWorkLayout(data,stage,`<div class="agent-grid commercial-grid"><div class="agent-main">
  <form id="agent-document-form" class="agent-document-form editor-section" data-agent="${stage}"><h3>Choose an offer to review</h3><p>${e(agent.documents)}. The document stays attached to this case.</p>
  <label>Supplier${needsSupplier ? " · required" : " · optional"}<select name="supplier_id" ${needsSupplier ? "required" : ""}><option value="">${needsSupplier ? "Choose a supplier" : "Buyer or general case document"}</option>${data.suppliers.map((item) => `<option value="${e(item.id)}" ${item.id === supplierId ? "selected" : ""}>${e(item.name)}</option>`).join("")}<option value="new">Add a supplier</option></select></label>
  <label data-new-supplier hidden>New supplier name<input name="new_supplier_name" maxlength="180"></label>
  <label>Upload a document<input type="file" name="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.md,.json"></label>
  ${data.documents?.length?'<details class="agent-existing-document"><summary>Use a saved document instead</summary>':''}<label ${data.documents?.length?'':'hidden'}>Or use an existing document<select name="document_id"><option value="">Choose a saved document</option>${(data.documents || []).map((item) => `<option value="${e(item.id)}" data-owner="${e(item.supplier_id||'')}" ${item.supplier_id && item.supplier_id!==supplierId?'disabled':''}>${e(item.filename)}${item.supplier_id ? ` · ${e(data.suppliers.find((s) => s.id === item.supplier_id)?.name || "supplier document")}` : ""}</option>`).join("")}</select></label>${data.documents?.length?'</details>':''}
  <p class="small-note">PDF, DOCX, XLSX, CSV or text · maximum 25 MB. Scanned pages need readable text. Workbook formulas use their saved values.</p>
  <details class="agent-review-focus"><summary>Review focus · optional</summary><label>What should the agent pay attention to?<textarea name="instruction" maxlength="4000" rows="2" placeholder="Optional: explain the context or a point to check">${e(focus)}</textarea></label></details>
  <button class="button button-primary" type="submit" ${stopped ? "disabled" : ""}>Review offer</button><button class="text-button" type="submit" data-new-offer-review hidden ${stopped ? "disabled" : ""}>Start a new review</button><p class="small-note" data-offer-review-status aria-live="polite"></p><p class="form-error" role="alert" hidden></p><p class="agent-upload-status" aria-live="polite"></p></form></div>
  <section class="agent-results agent-main"><h3>Offer review and sources</h3>${analyses.length ? analyses.map((analysis) => renderAnalysis(analysis, stopped)).join("") : '<p>Choose an offer to see its scope, checked figures and questions here.</p>'}</section>
  </div><p class="small-note">An offer assessment keeps open questions visible. The buyer retains the purchase decision.</p>
  <button class="text-button" type="button" data-view="desk">Review brief →</button> <button class="text-button" type="button" data-view="suppliers">Open supplier records →</button> <button class="text-button" type="button" data-view="evidence">Open evidence →</button>`,options.health,supplierId,options.preferences)}</div>`;
}

function renderAnalysis(analysis, stopped) {
  const historical = analysis.status !== "recorded" && analysis.is_stale;
  return `<article class="agent-analysis editor-section"><div class="section-heading"><h4>${analysis.status === "recorded" ? "Recorded quotation" : historical ? "Historical proposal · case changed" : "Review proposal"}</h4><small>${e(analysis.created_at)}</small></div><p class="small-note">${e(analysis.model?.provider === "deterministic_table_extraction" ? "Table extraction · review required" : analysis.model?.display_name || analysis.model?.label || analysis.model?.model_id || analysis.model?.model || analysis.model?.provider || "Model attribution unavailable")}</p>${analysis.model?.fact_method === "explicit_table" ? `<p class="small-note">Service rows and supplier conditions are copied from the document. ${analysis.model.provider === "deterministic_table_extraction" ? "Model review is unavailable; review the retained facts and questions." : "The model supplies commercial questions; code checks the figures."}</p>` : ""}<button class="text-button" type="button" data-document="${e(analysis.document_id)}">Open original document text ↗</button>
  ${analysis.body.offer ? renderOffer(analysis, stopped || historical) : `<p>${e(analysis.body.summary)}</p><h4>Source-linked observations</h4>${(analysis.body.facts || []).map((fact) => `<p><strong>${e(fact.label)}:</strong> ${e(fact.value)} ${source(analysis, fact.source)}</p>`).join("")}<h4>Questions to resolve</h4>${list(analysis.body.questions)}`}</article>`;
}

function renderOffer(analysis, disabled) {
  const { offer, assessment } = analysis.body;
  const assumptions = offer.buyer_assumptions;
  const currency = assessment.currency;
  const saved = analysis.status === "recorded";
  return `<p><strong>Supplier stated in document:</strong> ${e(offer.supplier_name || "Unknown")} · <strong>Supplier currency:</strong> ${e(offer.currency || "Unstated")}</p>
  <dl class="brief-facts"><div><dt>Recalculated subtotal</dt><dd>${amount(assessment.known_subtotal, currency)}</dd></div><div><dt>Before additional tax</dt><dd>${amount(assessment.before_tax, currency)}</dd></div><div><dt>Conditional total</dt><dd>${amount(assessment.conditional_total, currency)}</dd></div><div><dt>Proposed action</dt><dd>${e(assessment.commercial_action)} · buyer decides</dd></div></dl>
  <p class="small-note">Quoted total: ${e({before_tax:"before tax",including_tax:"includes tax",unknown:"tax basis unconfirmed"}[offer.quoted_total_basis || "unknown"])}. A conditional total depends on the recorded tax base and charging basis. Open issues prevent automatic comparison.</p>
  <form class="record-offer-form" data-analysis="${e(analysis.id)}"><details class="offer-lines"><summary>Review ${offer.lines.length} service lines and included components</summary><p>Review the charging basis. Supplier quantities, prices and conditions must match the uploaded document; changed supplier facts need a revised document.</p><div class="table-wrap"><table class="record-table"><thead><tr><th>Category / service</th><th>Quantity</th><th>Duration</th><th>Charging basis</th><th>Rate</th><th>Quoted total</th><th>Check / source</th></tr></thead><tbody>${assessment.lines.map((line) => `<tr data-offer-line="${e(line.id)}"><td>${e(line.category)}<br><strong>${e(line.description)}</strong>${line.parent_id ? "<small>Included component · no separate price</small>" : ""}</td>${["quantity", "duration"].map((field) => `<td><input aria-label="${field} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td><select aria-label="Charging basis for ${e(line.description)}" data-offer-field="rate_basis" ${line.parent_id || disabled || saved ? "disabled" : ""}>${["fixed", "quantity", "quantity_duration", "component", "unknown"].map((basis) => `<option value="${basis}" ${basis === line.rate_basis ? "selected" : ""}>${{ fixed: "Fixed amount", quantity: "Quantity × rate", quantity_duration: "Quantity × duration × rate", component: "Included component", unknown: "Unresolved" }[basis]}</option>`).join("")}</select></td>${["unit_rate", "quoted_total"].map((field) => `<td><input aria-label="${field === "unit_rate" ? "Rate" : "Quoted total"} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td>${e(line.formula || line.state)}<br>${line.calculated_total == null ? "" : amount(line.calculated_total, currency)}<br>${source(analysis, line.source)}</td></tr>`).join("")}</tbody></table></div></details>
  <h4>Fees, discounts and tax</h4>${assessment.charges.map((charge) => `<p><strong>${e(charge.description)}:</strong> ${charge.percent != null ? `${e(charge.percent)}% · ${e(charge.base.replaceAll("_", " "))} · ${e(charge.base_status)}` : amount(charge.amount, currency)} → ${amount(charge.calculated_amount, currency)} ${source(analysis, charge.source)}</p>`).join("") || "<p>No charges extracted; confirm completeness.</p>"}
  <details><summary>Commercial conditions</summary>${offer.conditions.map((condition) => `<p>${e(condition.text)} ${source(analysis, condition.source)}</p>`).join("") || "<p>No conditions extracted; confirm completeness.</p>"}</details>
  <h4>Questions and flags</h4>${list(assessment.questions)}<p><strong>Benchmark:</strong> ${e(assessment.benchmark_status)}</p>${assessment.benchmarks.map((item) => `<p>Line ${e(item.line_id)}: ${e(item.difference_percent)}% rate difference. ${e(item.outcome)} <button type="button" class="text-button" data-evidence="${e(item.evidence_id)}">Benchmark source ↗</button></p>`).join("")}
  <fieldset ${disabled || saved ? "disabled" : ""}><legend>Your planning assumptions</legend><p class="small-note">Use these when planning. They stay separate from supplier statements and require supplier confirmation.</p><label>Assumed currency<input name="assumed_currency" aria-label="Assumed currency" maxlength="3" pattern="[A-Za-z]{3}" placeholder="e.g. AED" value="${e(assumptions?.currency || "")}"></label><label>Planned delivery date<input name="assumed_delivery_date" aria-label="Planned delivery date" type="date" value="${e(assumptions?.delivery_date || "")}"></label>${assumptions ? `<p>Buyer assumes: ${e(assumptions.currency || "Currency not set")} · delivery ${e(assumptions.delivery_date || "Date not set")}.</p><p>Buyer note: ${e(assumptions.note)}</p>` : ""}</fieldset>
  ${analysis.status === "recorded" ? '<p>Saved as a versioned quotation. Upload a revision or run a fresh analysis to record a new version.</p><button class="text-button" type="button" data-view="decision">Open commercial decision →</button>' : `<label>Review note<textarea name="review_note" minlength="3" maxlength="1000" required rows="2" placeholder="Confirm what you checked and which questions remain"></textarea></label><button class="button button-primary" type="submit" ${disabled ? "disabled" : ""}>Record reviewed quotation</button><p class="small-note">Recording preserves the source and unresolved questions. It does not approve the offer or send a supplier message. Edits are recalculated when recorded.</p><p class="form-error" role="alert" hidden></p>`}</form>`;
}

export function reviewedOffer(form, analysis) {
  const offer = structuredClone(analysis.body.offer);
  for (const row of form.querySelectorAll("[data-offer-line]")) {
    const line = offer.lines.find((item) => item.id === row.dataset.offerLine);
    for (const input of row.querySelectorAll("[data-offer-field]:not(:disabled)")) line[input.dataset.offerField] = input.value || null;
  }
  const currency = form.querySelector('[name="assumed_currency"]')?.value.trim().toUpperCase() || null;
  const deliveryDate = form.querySelector('[name="assumed_delivery_date"]')?.value || null;
  offer.buyer_assumptions = currency || deliveryDate ? {
    currency, delivery_date: deliveryDate, note: form.querySelector('[name="review_note"]').value.trim(),
  } : null;
  return offer;
}

export function renderWorkFacts(data,stage) {
 const counts=stage==='brief'?[[data.requirements?.requirements?.length||0,'requirements'],[data.documents?.length||0,'documents']]:stage==='qualification'?[[data.suppliers?.length||0,'suppliers'],[data.evidence?.length||0,'sources']]:stage==='outreach'?[[data.suppliers?.length||0,'suppliers'],[data.messages?.length||0,'messages']]:[[data.documents?.length||0,'documents'],[data.agent_analyses?.filter(a=>a.agent===stage).length||0,'reviews']];
 return `<dl class="agent-work-facts" aria-label="Saved case records">${counts.map(([n,label])=>`<div><dt>${label}</dt><dd>${n}</dd></div>`).join('')}</dl>`;
}

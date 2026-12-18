import {quoteControls,quoteReply} from './quote-pair.js';
import {renderResearchEntry} from './research.js?v=20261011-icon-placement';
import {ROLE_CONTRACT} from './role-contract.js';
import {roleLabel,capabilityOf,capabilityTabs} from './roles.js';
import {badgeConnections,agentDisplayNumber} from './badges.js?v=20261017-command-final';
import {renderFamilyIcon} from '../icon-library/icons.js';
import {renderWorkingSheet,renderSheetHeader,sheetBack} from './working-sheet.js?v=20261011-icon-placement';
import {researchActionLabel} from './research.js?v=20261011-icon-placement';
import {renderK2Brand} from '../components/k2-brand.js?v=20261011-working-sheet';
import {tokenDigits,formatTokens} from '../components/token-counts.js';
import {formatReply, renderPending, renderMessage, renderChatInput, renderConversationHeading, replyWork, renderAgentMethod, renderAgentSetup, renderWorkNavigation, renderAssistanceStatus, conversationFailure, chatAction, renderChatChoices, specialistChatEntry, renderSpecialistChatFrame, renderSpecialistChatDetails, renderCaseLimitsLink, renderSpecialistCaseNavigation} from './conversation.js?v=20261011-icon-placement';
import { agentAvatar, avatarEdit } from './personas.js?v=20261017-command-final';
import { decisionIsStale, escapeHtml as e } from "../comparisons/table.js?v=20261009-integration-repairs";
import {supplierThreadParams,visibleThreadSupplier} from '../engage/thread-link.js';
import {commandCaseDestination,currentTitle,decisionState,nextAction} from '../cases/presentation.js';

// Capability desks are distinct tools; the owner roster comes from the shared contract.
export const AGENTS = [
  { stage: "brief", job: "Turn your brief into proposed requirements and identify missing buyer decisions.", documents: "Briefs, specifications and scope documents" },
  { stage: "research", job: "Find supplier candidates, show the search terms and sources, and keep what needs checking visible.", documents: "Supplier profiles, catalogues and research evidence" },
  { stage: "qualification", job: "Check supplier evidence against the current mandatory requirements.", documents: "Certificates, credentials and capability evidence" },
  { stage: "outreach", job: "Interpret correspondence and propose clarification or negotiation questions.", documents: "Supplier replies, RFQs and statements of work" },
  { stage: "comparison", job: "Read the offer, check its arithmetic and conditions, and identify questions before a commercial decision.", documents: "Commercial offers, price schedules and revised quotations" },
].map(item=>({...item,role:ROLE_CONTRACT.capability_owner[item.stage],name:roleLabel(item.stage)}));

export const AGENT_TASKS={brief:'New sourcing case',research:'New research task',qualification:'New supplier review',outreach:'New outreach task',comparison:'New offer review'};

const requestIsActive=turn=>turn.status==='pending'&&Date.now()-Date.parse(turn.created_at)<120000;
const conversationTime=value=>{const date=new Date(value);return Number.isNaN(date.valueOf())?'Time unavailable':date.toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'});};
const amount = (value, currency) => value == null ? "Unknown" : `${new Intl.NumberFormat("en-AE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(value)} ${e(currency || "currency unknown")}`;
const list = (items, references=()=>"") => items?.length ? `<ul>${items.map((text) => `<li>${e(text)}${references(text)}</li>`).join("")}</ul>` : "<p>No items recorded.</p>";
const source = (analysis, location) => location ? `<button class="text-button" type="button" data-analysis-source="${e(analysis.id)}" data-source-page="${location.page}" data-source-excerpt="${e(location.excerpt)}">Source · page ${location.page} ↗</button>` : "";

export const AGENT_PROMPTS = {
  brief: ['Help me write a clear purchasing brief.', 'What details are missing from my request?'],
  research: ['Find suppliers for two R6 Scholar research robot arms.', 'Find robot-arm suppliers that commission equipment in Abu Dhabi.'],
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
  if(first?.kind==='workflow_handoff')return `Handed over by ${source(first.effective_source_capability||first.source_agent)}`;
  const later=entry?.handovers?.at(-1);
  if(later)return `${first?.kind==='unknown'?'Earlier source unknown':'Started by you'} · later from ${source(later.effective_source_capability||later.source_agent)}`;
  return first?.kind==='user_direct_new'?'Started by you':first?.kind==='user_direct_existing'?'You opened this case':'Starting source not recorded';
}
function handoverReady(item,stage) {return !item.conversation_activity?.[stage] && Boolean(item.agent_entries?.[stage]?.handovers?.length);}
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
    const jobs=(item.agent_jobs||[]).filter(job=>capabilityOf(job)===stage).sort((a,b)=>recordStamp(b.updated_at)-recordStamp(a.updated_at));
    const hasNativeEntry=Object.values(item.agent_entries||{}).some(value=>value?.first&&value.first.kind!=='unknown');
    const savedGoal=stage==='brief'&&!hasNativeEntry&&((item.latest_activity?.event_type==='sourcing_goal_saved'&&item.latest_activity.detail?.mode==='goal_first_v1')||Boolean(item.run?.state?.goal_check?.id));
    if(!savedGoal&&!chat&&!jobs.length&&!hasRoleWork(activity)&&!handover&&(!entry?.first||entry.first.kind==='unknown'))return [];
    const events=[];
    if(hasRoleWork(activity))events.push({...activityState(activity.status),stamp:activity.updated_at||item.updated_at});
    if(chat)events.push({...conversationState(item,stage,now),...(chat.is_current===false?{label:'Review earlier context',tone:'attention',status:'changed'}:{status:chat.status}),stamp:chat.updated_at||item.updated_at});
    if(jobs.length)events.push({...activityState(jobs[0].is_current===false?'changed':jobs[0].status),stamp:jobs[0].updated_at});
    if(handoverReady(item,stage))events.push({...conversationState(item,stage,now),label:handover.requirement_version&&handover.requirement_version!==item.active_requirement_version?'Review earlier handover':'Handover ready',stamp:handover.created_at||item.updated_at});
    events.sort((a,b)=>recordStamp(b.stamp)-recordStamp(a.stamp));
    const state=item.status==='stopped'?{label:'Work stopped',tone:'saved',status:'stopped'}:events[0]||(savedGoal?{label:'Request saved',tone:'saved',status:'saved_goal'}:{label:'Ready to continue',tone:'saved'});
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
  return `<li class="saved-search-help agent-case-row" data-agent-record-index="${index}" data-conversation-title="${e(title+' '+caseReference(item)+' '+jobs.map(job=>job.title).join(' '))}"><button type="button" class="agent-case-choice" data-case="${e(item.id)}" data-view="agent-${stage}" aria-label="${e((item.status==='stopped'?'Review saved case: ':'Continue case: ')+title)}" aria-describedby="${helpId}">${renderFamilyIcon(icon,{size:18})}<span class="agent-case-copy"><strong>${e(title)}</strong></span><span class="agent-case-next">${e(next)}</span><span class="agent-choice-state" data-work-state="${state.tone}" ${item.status==='stopped'?'data-stopped="true"':''}>${e(state.label)}</span><time ${valid?`datetime="${date.toISOString()}"`:''}>${e(updated)}</time><span class="agent-record-arrow" aria-hidden="true">→</span></button><span id="${helpId}" class="saved-search-hint" role="tooltip">${e(details)}</span></li>`;
}
export function renderAgentSavedCases(cases,stage) {
  const records=agentCaseWork(cases,stage);
  return `<section class="agent-conversation-group agent-case-work"><header class="agent-desk-section-head"><div>${renderFamilyIcon('cases',{size:19})}<h3>Your work with this agent</h3>${agentHelp(`${stage}-work-help`,'About your work with this agent','Each case appears once. Its conversations, current work, sources and saved outputs stay together. Opening a case makes no AI request.')}</div><span>${records.length} case${records.length===1?'':'s'}</span></header>${records.length?`<div class="agent-work-list-head" aria-hidden="true"><span></span><span>Case</span><span>Next step</span><span>Status</span><span>Updated</span><span></span></div><ul id="${stage}-work-records" class="agent-work-case-list" aria-label="Your cases with this agent">${records.map((record,index)=>agentCaseRow(record,stage,index)).join('')}</ul>`:`<p class="agent-conversation-empty">${stage==='brief'?'No cases with this agent yet. Start a new sourcing case or choose an existing one.':'No tasks with this agent yet. Start a specialist task or choose an existing case.'}</p>`}</section><p id="agent-conversation-no-match" class="agent-conversation-empty" hidden>No matching case.</p>`;
}
function renderAgentCasePicker(cases,stage) {
  const available=[...new Map(cases.filter(item=>item.data_label!=='illustrative_scenario').map(item=>[item.id,item])).values()].sort((a,b)=>recordStamp(b.updated_at)-recordStamp(a.updated_at));
  return `<section id="agent-existing-case-slot" class="agent-case-picker" aria-labelledby="agent-case-picker-heading"><header class="agent-desk-section-head"><div><h3 id="agent-case-picker-heading">Choose an existing case</h3>${agentHelp(`${stage}-picker-help`,'About choosing a case','Choose any saved case, including work already linked to this specialist. Opening a case starts no AI request or sourcing action.')}</div></header><label class="agent-conversation-search">${renderFamilyIcon('search',{size:18})}<input id="agent-existing-case-search" type="search" placeholder="Find an existing case" aria-label="Find an existing case"></label><section class="agent-conversation-group"><ul id="${stage}-available-records" class="agent-record-list agent-case-list">${available.map((item,index)=>{const title=item.title||item.description,helpId=`${stage}-available-${index}-help`;return `<li class="saved-search-help agent-record-help" data-agent-record-index="${index}" data-conversation-title="${e(title+' '+caseReference(item))}"><button type="button" data-case="${e(item.id)}" data-view="agent-${stage}" aria-label="${item.status==='stopped'?'Review saved case':'Open with this agent'}: ${e(title)}" aria-describedby="${helpId}"><i class="agent-record-bullet" aria-hidden="true"></i><span class="agent-record-title">${e(title)}</span>${item.status==='stopped'?'<span class="agent-record-state">Stopped</span>':''}<span class="agent-record-arrow" aria-hidden="true">›</span></button><span id="${helpId}" class="saved-search-hint" role="tooltip">${e(caseReference(item)+' · '+(item.jurisdiction||'Area to confirm')+recordLabel(item))}</span></li>`;}).join('')}</ul></section>${available.length?'':'<p class="agent-conversation-empty">No saved cases yet. Start a task with this specialist when you are ready.</p>'}<p id="agent-picker-no-match" class="agent-conversation-empty" hidden>No matching case.</p></section>`;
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
function renderSpecialistConnection(key, connection) {
  const icon = {search:'search', mailbox:'outreach', model:'messages'}[key];
  const scope=connection.scope||(key==='search'?'Search area open':'');
  return `<li${key==='search'?' data-specialist-search':''}><span>${renderFamilyIcon(icon,{size:24})}</span><div><strong>${e(connection.title)}</strong><small data-connection-state="${connection.tone}">${e(connection.state)}</small>${scope?`<small>${e(scope)}</small>`:''}</div></li>`;
}

export function renderSpecialistSearch(health, researchOnline, record=null) {
  return renderSpecialistConnection('search',badgeConnections({...health,research_online:researchOnline,research_case:record},'research').search);
}

function renderSpecialistConnections(stage,health={}) {
  const agent=AGENTS.find(item=>item.stage===stage),connections=badgeConnections(health,stage);
  const keys=stage==='research'?['model','search']:stage==='outreach'?['model','mailbox']:['model'];
  return `<aside class="agent-desk-connections" aria-label="Connections for this agent"><header class="agent-desk-section-head"><div>${renderFamilyIcon('connections',{size:25})}<h3>Connections</h3>${agentHelp(`${stage}-connections-help`,'About agent connections',`Setup is checked when used. Connections do not grant permission to act. Case documents: ${agent.documents}. Saved case & evidence keeps the current brief, sources and history.`)}</div><button type="button" data-badge-popout="connections" data-info-agent="${stage}" aria-haspopup="dialog" aria-controls="agent-badge-popout" aria-expanded="false" aria-label="Inspect agent connections">${renderFamilyIcon('settings',{size:16})}</button></header><ul>${keys.map(key=>renderSpecialistConnection(key,connections[key])).join('')}<li><span>${renderFamilyIcon('upload',{size:24})}</span><div><strong>Case documents</strong></div></li><li><span>${renderFamilyIcon('evidence',{size:24})}</span><div><strong>Saved case &amp; evidence</strong></div></li></ul></aside>`;
}
export function renderAgentLobby(cases,stage,values={},health={},{entry='lobby',caseOpen=false}={}) {
  const agent=AGENTS.find(item=>item.stage===stage);if(!agent)return '';
  const work=agentCaseWork(cases,stage);
  const attention=work.filter(record=>record.state.tone==='attention').length;
  const goalEntry=health.goal_first_entry===true;
  const starter = goalEntry && stage==='brief' && entry==='new' ? '' :
    renderAgentNewConversation(stage,{goalEntry,allowAttachments:goalEntry&&!health.local_fixture_intake});
  const tabs=goalEntry&&['research','qualification'].includes(stage)?'':capabilityTabs(stage);
  const evaluation=['comparison','research','qualification'].includes(stage)?
    `<button type="button" class="agent-existing-trigger" data-nlp-results="${stage==='comparison'?'comparison':'research'}">NLP Evaluation</button>`:'';
  const body=caseOpen?'<div id="agent-new-conversation-slot" hidden></div><div id="agent-open-case-slot" class="agent-open-case-slot"></div>':entry==='cases'?`${capabilityTabs(stage)}<div id="agent-new-conversation-slot" hidden></div>${renderAgentCasePicker(cases,stage)}`:`${tabs}<div id="agent-new-conversation-slot">${starter}</div>${entry==='new'?'':`<div class="agent-conversation-toolbar"><label class="agent-conversation-search">${renderFamilyIcon('search',{size:18})}<input id="agent-conversation-search" type="search" placeholder="Find a case in your work" aria-label="Find a case in your work"></label><span>Updated · UAE time</span></div><div class="agent-dashboard-grid"><div class="agent-saved-cases">${renderAgentSavedCases(cases,stage)}</div></div>`}`;
  return `<section class="agent-conversation-lobby" data-agent-stage="${stage}" aria-label="${e(agent.name)} dashboard"><div class="agent-lobby-masthead"><header class="agent-lobby-head"><div class="agent-lobby-title"><span class="workspace-role"><span class="agent-rail-number">${String(agentDisplayNumber(stage)).padStart(2,'0')}</span>Sourcing specialist · ${stepNames[stage]}</span><div class="agent-lobby-heading"><h2 id="agent-start-heading" tabindex="-1">${e(agent.name)}</h2>${agentHelp(`${stage}-purpose-help`,`About ${agent.name}`,agent.job)}${evaluation}</div><div class="agent-lobby-summary"><dl class="agent-lobby-metrics"><div><dt>${work.length===1?'case':'cases'}</dt><dd>${work.length}</dd></div><div><dt>${attention===1?'needs you':'need you'}</dt><dd>${attention}</dd></div><div><dt>working</dt><dd>${work.filter(record=>record.state.tone==='working').length}</dd></div></dl><div class="agent-lobby-actions"><button class="button button-primary" type="button" data-agent-new="${stage}" aria-controls="${goalEntry&&stage==='brief'?'sourcing-entry-workspace':caseOpen?'agent-new-conversation-slot':'agent-start-message'}">+ ${AGENT_TASKS[stage]}</button><button type="button" class="agent-existing-trigger" data-agent-existing="${stage}" aria-controls="command-agent-content" ${entry==='cases'?'aria-current="page"':''}>Use an existing case</button>${stage==='comparison'?'<button type="button" class="agent-existing-trigger" data-open-packs>Recommendation packs</button>':''}</div></div></div>${workspacePortrait(stage,values)}${renderSpecialistConnections(stage,health)}</header></div><div class="agent-lobby-sheet">${body}</div></section>`;
}
export function renderAgentPanel(cases, stage, values={}, caseOpen=false,entry='lobby',health={}, {expanded=true}={}) {
  const agent=AGENTS.find(item=>item.stage===stage);
  return `<section id="command-agent-panel" class="command-agent-panel" data-agent-stage="${agent?.stage||''}" data-entry="${caseOpen?'case':['new','cases'].includes(entry)?entry:'lobby'}" ${agent&&expanded?'':'hidden'} aria-label="Agent workspace">${agent?`<header class="command-workspace-heading"><h2 class="command-section-title">Specialist workspace</h2></header><div class="command-workspace-body"><svg class="agent-panel-outline" aria-hidden="true" focusable="false"><rect class="agent-panel-outline-track"/><path class="agent-panel-outline-light" data-outline-side="left" pathLength="1"/><path class="agent-panel-outline-light" data-outline-side="right" pathLength="1"/></svg><div id="command-agent-content">${renderAgentLobby(cases,stage,values,health,{entry,caseOpen})}</div><div class="workspace-support"><div id="command-agent-context"></div><section id="command-agent-details" class="badge-details workspace-inspector" aria-live="polite" hidden></section></div></div>`:''}</section>`;
}
const startHelp=stage=>{
  const agent=AGENTS.find(item=>item.stage===stage);
  return agentHelp(`${stage}-start-help`,'About starting a task',`${agent.job} ${stage==='brief'?'Your first message opens a sourcing case.':'Your first message opens a task with this specialist, backed by the shared case record. Use an existing case to continue related work.'} You confirm the important decisions. ${stage==='research'?'Review the goal before any search starts.':'Suggestions stay separate from confirmed purchasing decisions.'}`);
};
function renderAgentStartControls(stage,{allowAttachments=false,goalEntry=allowAttachments}={}) {
  const examples=`<div class="agent-starters${stage==='research'?' explore-suggestions':''}" aria-label="${stage==='research'&&goalEntry?'Send an example request':'Example requests'}">${AGENT_PROMPTS[stage].map(text=>`<button type="button" data-agent-example="${e(text)}">${e(text)}${stage==='research'&&goalEntry?' <span aria-hidden="true">↗</span>':''}</button>`).join('')}</div>`;
  return `<form id="agent-direct-form" data-agent="${stage}" class="agent-form agent-composer agent-intent-composer">
    <label class="sr-only" for="agent-start-message">${startQuestions[stage]}</label>
    <div class="chat-input-shell agent-start-shell"><textarea id="agent-start-message" name="description" required minlength="10" maxlength="4000" rows="1" placeholder="${startQuestions[stage]} Start with what you know."></textarea>
      <button type="submit" class="chat-send" aria-label="Start task"><svg viewBox="0 0 24 24"
        fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 19V5m-6 6 6-6 6 6"/></svg></button>
    </div>
    <p class="form-error" role="alert" hidden></p>
  </form>${examples}`;
}
export function renderAgentNewConversation(stage,options={}) {
  if(!AGENTS.some(agent=>agent.stage===stage))return '';
  if (options.goalEntry && stage==='research') return renderResearchEntry(options);
  if (options.goalEntry) {
    const chat = `<section class="specialist-conversation" aria-label="${e(roleLabel(stage))} chat">
      ${renderConversationHeading(stage,'',null,{shared:true,subtitle:AGENT_TASKS[stage]})}
      ${specialistChatEntry(stage,{allowAttachments:options.allowAttachments})}
    </section>`;
    return `<section class="agent-workspace specialist-chat-first agent-new-conversation">${renderSpecialistCaseNavigation(stage)}${renderSpecialistChatFrame(chat,renderSpecialistChatDetails(`<h3>Case work</h3>${renderCaseLimitsLink()}`))}</section>`;
  }
  return `<section class="agent-launcher agent-new-conversation agent-start-stable" aria-labelledby="agent-composer-heading"><header><h3 id="agent-composer-heading">${e(startQuestions[stage])}</h3>${startHelp(stage)}</header>${renderAgentStartControls(stage,options)}</section>`;
}
function specialistNextAction(data, stage, supplierId) {
  const action=nextAction(data), decision=decisionState(data);
  const button=(label,attributes)=>`<button type="button" class="agent-next-action" ${attributes}>${e(label)} →</button>`;
  if (data.status==='stopped') return button(action.label,'data-view="evidence"');
  if (action.view==='requirements'||(data.goal_first&&!data.goal_first.confirmed_requirement_version)) {
    return data.goal_first?button('Review the brief','data-goal-action="requirements"'):button(action.label,'data-view="requirements"');
  }
  const destination=commandCaseDestination(stage==='outreach'&&supplierId
    ? {...data,messages:data.messages?.filter(message=>message.supplier_id===supplierId)}
    : data);
  if (destination.view==='engage') {
    const params=new URLSearchParams({...destination,case_id:data.id});
    return `<a class="agent-next-action" href="?${e(params)}" data-open-engage-thread>Review supplier reply →</a>`;
  }
  if (decision.key==='ready') return button('Review decision','data-view="decision"');
  if (stage==='comparison'&&data.latest_decision_package) return button('Review comparison','data-view="decision"');
  if (action.action==='open-workflow'&&!data.goal_first) return button(action.label,'data-action="open-workflow"');
  if (action.view&&action.view!==`agent-${stage}`) {
    return button(action.label,`data-view="${e(action.view)}"${action.supplierId?` data-supplier="${e(action.supplierId)}"`:''}`);
  }
  if (stage==='brief'&&data.goal_first) return button('Review requirements','data-goal-action="requirements"');
  const labels={brief:'Review requirements',research:'Review research',qualification:'Review supplier checks',outreach:'Prepare wording',comparison:'Review an offer'};
  const tools=stage==='research'?'research-work-tools':'agent-work-tools';
  return button(labels[stage],`data-agent-section="${tools}"`);
}

export function renderAgentHeader(data, stage, values={}, health={}, {inlineBrief=false,supplierId=null}={}) {
  const agent=AGENTS.find(item=>item.stage===stage), r=data.research;
  const turns=(data.agent_conversations||[]).filter(item=>capabilityOf(item)===stage);
  const pending=turns.some(requestIsActive);
  const active=data.status!=='stopped'&&(stage==='research'?['queued','running'].includes(r?.status):pending);
  const runningAction=(r?.actions||[]).findLast(action=>action.status==='running');
  const researchWork=r?.status==='queued'?'Research queued':runningAction?researchActionLabel(runningAction):'Researching the market';
  const stopped=data.status==='stopped';
  const title=data.title||data.description||'Untitled case';
  const attention=!stopped&&!active&&(stage==='research'?['needs_detail','failed','unavailable','needs_review','limit'].includes(r?.status):turns.at(-1)?.status==='failed');
  const connected=health.search?.configured??Boolean(health.search?.provider&&health.search.provider!=='unconfigured');
  const search=badgeConnections({...health,research_online:data.research_online},stage).search;
  const connection=stage==='research'?(search.short!=='Web'?search.state:connected?'Web search set up':'Saved records available'):health.model_configured?'AI assistance set up':'Saved records available';
  const tools=inlineBrief?`data-goal-action="ai-status"`:'data-action="research-connections"';
  const confirmedVersion=data.goal_first?.confirmed_requirement_version;
  const requirementVersion=data.active_requirement_version??data.requirements?.version??confirmedVersion;
  const briefState=data.goal_first?(confirmedVersion?`Requirements v${e(requirementVersion)}`:`${data.goal_first.draft_version?`Working v${e(data.goal_first.draft_version)} · `:''}Requirements not confirmed`):`Brief v${e(data.active_requirement_version||data.requirements?.version||1)}`;
  const area=data.goal_first?.context_fields?.research_area;
  const confirmedArea=area?.status==='known'?area.value:null;
  const researchArea=data.research_online?.area;
  const areaLabel=stage==='research'?r?.state?.location||confirmedArea
    :confirmedArea||(stage==='qualification'&&researchArea?`Research area ${researchArea}`:data.jurisdiction);
  const strip=inlineBrief?`<span>Working v${data.goal_first.draft_version}${data.goal_first.confirmed_requirement_version?` · requirements v${data.goal_first.confirmed_requirement_version}`:' · Requirements not confirmed'}</span><button type="button" class="text-button" data-goal-action="details" aria-controls="goal-case-editor">Case details</button>`:null;
  return `<header class="agent-heading agent-focus-heading">${workspacePortrait(stage,values)}<div class="workspace-copy"><span class="workspace-role">${e(agent.name)}</span><h2 id="agent-heading" tabindex="-1">${e(title)}</h2><span class="agent-heading-state" ${!active&&!attention&&!stopped?'hidden':''} data-work-state="${active?'working':attention?'attention':'saved'}"><i aria-hidden="true"></i>${stopped?'Saved case · work stopped':active?e(stage==='research'?researchWork:replyWork):attention?(stage==='research'&&r?.status==='needs_detail'?'Your input will help':stage==='research'?'Research needs attention':'Reply needs attention'):'Saved to this case'}</span></div>${renderK2Brand(health,{stage,values})}<button type="button" class="agent-connection-pill" ${tools}>${connection}</button></header>${capabilityTabs(stage,{caseId:data.id})}<div class="agent-brief-strip">${strip||`<span>${e(areaLabel||'Area not confirmed')} · ${briefState}</span><button type="button" class="text-button" data-view="desk">Case overview →</button>`}${specialistNextAction(data,stage,supplierId)}</div>`;
}
function advisorySource(data,id) {
  if(!data?.goal_first)return null;
  if(id===data.id&&typeof data.goal_first.original_goal==='string')return {title:'Your original request',passage:data.goal_first.original_goal};
  const statement=(data.goal_first.statements||[]).find(item=>item.id===id);
  return statement&&typeof statement.body==='string'?{title:'Your saved message',passage:statement.body}:null;
}
export function renderAdvisorySource(data,id) {
  const source=advisorySource(data,id);if(!source)return null;
  return `<span class="eyebrow">BUYER CONTEXT SOURCE</span><h2>${e(source.title)}</h2><div class="source-passage"><blockquote>${e(source.passage)}</blockquote></div><p class="small-note">Retained buyer wording describes the request. It does not establish supplier capability, commercial terms or permission to act.</p>`;
}
function conversationSource(data,id,index) {
  const attribute=(data.evidence||[]).some(item=>item.id===id)?'data-evidence':(data.documents||[]).some(item=>item.id===id)?'data-document':advisorySource(data,id)?'data-advisory-source':null;
  return attribute?`<button class="text-button" type="button" ${attribute}="${e(id)}">Source ${index+1} ↗</button>`:`<span class="small-note">Source ${index+1} · unavailable in the current view</span>`;
}
export function renderConversationSources(data,ids=[]) {
  return ids.length?`<div class="chat-sources">${ids.map((id,index)=>conversationSource(data,id,index)).join('')}</div>`:'';
}
export function replyUsage(model) {
  if(model?.not_sent===true)return 'No provider request';
  if(model?.input_units==null&&model?.output_units==null)return 'Usage not reported';
  const component=(value,name,direction)=>{
    try {const digits=tokenDigits(value);return digits===null?`${name} not reported`:`${formatTokens(digits)} ${direction}`;}
    catch {return `${name} unavailable`;}
  };
  return component(model?.input_units,'Input','in')+' · '+component(model?.output_units,'Output','out');
}
export function replyMetadata(turn,{missingUsage='Usage not reported'}={}) {
  const model=turn.model?.model_id||turn.model?.label||'Language assistance';
  const modelName=/k2/i.test(model)?'K2 Horizon':model;
  const usage=turn.model?replyUsage(turn.model):missingUsage;
  return `<span class="chat-usage">${e(usage)}</span><time datetime="${e(turn.created_at||'')}" title="${e(conversationTime(turn.created_at))}">${e(conversationTime(turn.created_at))}</time><span class="chat-model" title="${e(model)}">${e(modelName)}</span>`;
}
function supplierReplyChoice(data,supplierId) {
  const target=(data.messages||[]).findLast(m=>m.direction==='inbound'&&m.status==='needs_review'&&(!supplierId||supplierId===m.supplier_id));
  const supplier=target&&data.suppliers.find(s=>s.id===target.supplier_id&&visibleThreadSupplier(data,s));
  return supplier?[{
    title:`Review ${supplier.name}’s reply`,detail:'Open the original supplier conversation',attributes:'data-open-engage-thread',
    href:`?${supplierThreadParams(data.data_label,supplier.id,target.id,data.id)}`,
  }]:[];
}
function currentQualification(data,supplierId) {
  return (data.qualifications||[]).filter(row=>!row.is_stale&&(!supplierId||row.supplier_id===supplierId));
}
function currentComparison(data) {
  const decision=data.latest_decision_package;
  return decision?.recommendation&&!decisionIsStale(data,decision)?decision:null;
}
function comparableCount(decision) {
  const count=decision.recommendation.completion?.comparable_offer_count;
  return Number.isInteger(count)?count:decision.comparison.filter(row=>row.eligible).length;
}
function resultMap(stage,title,rows) {
  if(!rows.length)return '';
  return `<section id="agent-result-map" class="sheet-view chat-result-map" data-sheet-view hidden>${sheetBack(stage)}<h3>${e(title)}</h3><ul class="explore-map">${rows.join('')}</ul></section>`;
}
function mapBranch(label,detail,children) {
  return `<li class="explore-map-lead"><div class="explore-map-root"><strong>${e(label)}</strong><small>${e(detail)}</small></div>${children.length?`<ul class="explore-map-branches">${children.map(content=>`<li>${content}</li>`).join('')}</ul>`:''}</li>`;
}
function gateEvidence(gate) {
  return [...(gate.evidence_ids||[]),...(gate.evidence_id?[gate.evidence_id]:[])];
}
function gateBranch(data,gate) {
  const labels={pass:'Meets requirement',fail:'Does not meet requirement',unknown:'Evidence needed'};
  const ids=[...new Set(gateEvidence(gate))];
  return `<strong>${e(gate.label)}</strong><small>${e(labels[gate.status]||'See current record')}</small>${renderConversationSources(data,ids)}`;
}
function capabilityMap(data,stage,supplierId) {
  if(stage==='qualification'){
    return resultMap(stage,'Supplier evidence map',currentQualification(data,supplierId).map(row=>{
      const needsReview=row.gates.filter(gate=>gate.status!=='pass');
      const branches=needsReview.map(gate=>gateBranch(data,gate));
      const support=[...new Set(row.gates.filter(gate=>gate.status==='pass').flatMap(gateEvidence))];
      if(support.length)branches.push(`<strong>Evidence for met requirements</strong>${renderConversationSources(data,support)}`);
      return mapBranch(row.supplier_name,`${row.gates.length-needsReview.length} of ${row.gates.length} requirements met`,branches);
    }));
  }
  if(stage==='comparison'){
    const decision=currentComparison(data);
    if(!decision)return '';
    return resultMap(stage,'What drove the comparison',decision.comparison.map(row=>{
      const comparable=row.eligible?'Comparable':'Needs review';
      const isVerified=row.eligible||row.purchase_budget?.status==='over_budget';
      const total=isVerified&&row.currency&&row.total!=null
        ? ` · ${row.currency} ${new Intl.NumberFormat('en-AE',{maximumFractionDigits:2}).format(row.total)}` : '';
      const review=(row.gates||[]).filter(gate=>gate.status!=='pass').map(gate=>gateBranch(data,gate));
      for(const reason of row.unknowns||[])review.push(`<span>${e(reason)}</span>`);
      if(row.purchase_budget?.status==='over_budget')review.push('<strong>Above the purchase budget</strong>');
      return mapBranch(row.supplier_name,comparable+total,review);
    }));
  }
  return '';
}
function capabilityChoices(data,stage,supplierId) {
  if(stage==='qualification'){
    return renderChatChoices('What would you like to do?',[
      ...supplierReplyChoice(data,supplierId),
      ...(currentQualification(data,supplierId).length?[{title:'Open supplier evidence map',detail:'See what each supplier still needs to demonstrate',attributes:'data-agent-section="agent-result-map"'}]:[]),
      {title:'Open supplier checks',detail:'Check the Research shortlist or add a known supplier here',attributes:'data-agent-section="agent-work-tools"'},
    ]);
  }
  if(stage==='comparison'){
    const choices=supplierReplyChoice(data,supplierId);
    if(currentComparison(data)?.comparison.length)choices.push({title:'What drove the comparison',detail:'See which offers counted and why',attributes:'data-agent-section="agent-result-map"'});
    if(data.latest_decision_package)choices.push({title:'Open decision',detail:'See the saved offers and buyer decision',attributes:'data-view="decision"'});
    choices.push({title:'Review an offer',detail:'Choose a saved or new offer',attributes:'data-agent-section="agent-work-tools"'});
    return renderChatChoices('What would you like to do?',choices);
  }
  return '';
}
function capabilityUpdate(data,stage,supplierId) {
  if(stage==='qualification'){
    const rows=currentQualification(data,supplierId);
    const supplier = (data.suppliers || []).find(item => item.id === supplierId);
    const handoff = supplier && (data.evidence || []).filter(item => item.supplier_id === supplierId
      && item.scope === 'candidate_only' && item.evidence_status === 'unresolved' && !item.review_resolved);
    if (!rows.length && handoff?.length) {
      const labels = {discovery:'Discovery source',registry_scope:'Listed scope',registry_listing:'Registration',
        registry_location:'Directory address',registry_status:'Status in register',
        registry_detail_address:'Registry contact address',registry_detail_phone:'Listed phone',
        registry_detail_email:'Listed email',registry_detail_website:'Listed website',
        registry_certificate_sector:'Official sector scope'};
      return `<h3>${e(supplier.name)}</h3><p>Lead saved for qualification. Review the evidence before confirming supplier fit.</p>
        <div class="chat-sources">${handoff.map(item => `<button class="text-button" type="button" data-evidence="${e(item.id)}">${e(labels[item.claim_key] || item.source_label)} ↗</button>`).join('')}</div>`;
    }
    if(!rows.length)return '<p>I can check how each supplier fits the confirmed requirements using the evidence saved in this case.</p>';
    return `<h3>Supplier checks saved</h3><p>${rows.length} ${rows.length===1?'supplier checked':'suppliers checked'} against the confirmed requirements.</p>`;
  }
  if(stage==='comparison'){
    const decision=currentComparison(data);
    if(!decision)return `<p>${data.latest_decision_package?'The case changed after the saved comparison. Open Decision to review the latest information.':'Choose an offer to check its figures and terms against this case.'}</p>`;
    const minimum=decision.recommendation.completion?.minimum_comparable_quotes;
    return `<h3>${decision.recommendation.commercial_action==='HOLD'?'Hold for buyer review':'Comparison saved'}</h3><p>${comparableCount(decision)} ${Number.isInteger(minimum)?`of ${minimum} required offers are comparable.`:'comparable offers.'}</p>`;
  }
  return `<h3>${e(startQuestions[stage])}</h3><p>Ask a question about this case or open the current work.</p>${chatAction('Open current work','data-agent-section="agent-work-tools"')}`;
}
export function renderAgentConversation(data,stage,health={},supplierId=null,values={}) {
  const turns=(data.agent_conversations||[]).filter(item=>capabilityOf(item)===stage);
  const pending=turns.some(requestIsActive);
  const readiness=data.ai_assistance;
  const firstRequest=!turns.length&&!(stage==='comparison'&&data.agent_analyses?.length)&&data.goal_first&&data.goal_first.entry_intent==='specialist_task'&&data.agent_entries?.[stage]?.first?.kind==='user_direct_new'?String(data.description||''):'';
  const longRequest=firstRequest.length>4000;
  const stopped=data.status==='stopped', blocked=stopped||pending||turns.length>=20, setupBlocked=readiness?.can_send!==true;
  const messages=turns.map((turn,index)=>{
    const key=turn.id||`${stage}-${index}`;
    const supplier=turn.supplier_id?(data.suppliers.find(s=>s.id===turn.supplier_id)?.name||'Supplier'):'';
    const buyer=renderMessage(stage,values,formatReply(turn.message),{buyer:true,label:'You'+(supplier?' · '+supplier:''),metadata:supplier?`<span>About ${e(supplier)}</span>`:'',key:key+'-buyer'});
    if(turn.status==='pending'&&requestIsActive(turn)&&!stopped)return buyer+renderPending(replyWork,stage,values);
    const body=turn.status==='pending'?'<p class="small-note">This saved request has no current reply. Check the case before sending it again.</p>':turn.status==='failed'?`<p class="inline-error">${e(conversationFailure(turn))}</p>`:`<div data-reply-prose>${formatReply(turn.reply)}</div>${renderConversationSources(data,turn.source_ids||[])}${turn.is_stale?'<small>Earlier context · review current records before relying on this reply.</small>':''}`;
    return buyer+renderMessage(stage,values,body,{key:key+'-'+turn.status,status:turn.status==='failed'?'failed':turn.status==='pending'?'interrupted':'',metadata:turn.status!=='pending'?replyMetadata(turn):''});
  }).join('');
  return `<section class="specialist-conversation texting-conversation" aria-label="Agent conversation">${renderConversationHeading(stage,'',null,{shared:true,subtitle:currentTitle(data)})}<div id="agent-conversation-scroll" class="conversation-messages" role="region" aria-label="Saved conversation" tabindex="0">${turns.length?messages:`${renderMessage(stage,values,formatReply(data.description),{buyer:true,label:'Your saved request',key:stage+'-saved-request'})}${renderMessage(stage,values,capabilityUpdate(data,stage,supplierId),{key:stage+'-current-work'})}`}${capabilityChoices(data,stage,supplierId)}${stage==='comparison'?quoteReply(data):''}${setupBlocked?renderAssistanceStatus(readiness):''}<div id="agent-pending" hidden></div></div><div class="agent-composer-dock"><form id="agent-conversation-form" data-agent="${stage}" data-supplier="${e(supplierId||'')}" class="agent-composer"><label class="sr-only" for="specialist-message">Message ${e(AGENTS.find(a=>a.stage===stage).name)}</label>${renderChatInput({id:'specialist-message',placeholder:setupBlocked?'Write a draft while setup is reviewed…':'Message this agent…',disabled:blocked,sendDisabled:blocked||setupBlocked,value:longRequest?'':firstRequest})}${stage==='comparison'?quoteControls(data):''}<div class="agent-composer-footer"><span>${pending?'Request in progress':stopped?'Saved conversation · work stopped':longRequest?'Your full request is saved above. Write an instruction of up to 4,000 characters.':''}</span><span class="message-budget" title="Up to 20 saved AI turns per capability">${turns.length===20?'Conversation limit reached':''}</span></div><p class="form-error" role="alert" hidden></p></form></div></section>`;
}
function renderAgentSavedOutputs(data,stage) {
  const jobs=(data.agent_jobs||[]).filter(job=>capabilityOf(job)===stage);
  if(!jobs.length)return '';
  return `<div class="agent-case-saved-outputs"><h4>Saved outputs</h4><ul>${jobs.map(job=>`<li><button type="button" data-agent-job="${e(job.id)}" aria-label="Review saved work: ${e(job.title)}">${renderFamilyIcon(stage==='comparison'?'commercial':stage,{size:20})}<span><strong>${e(job.title)}</strong><small>${e(conversationTime(job.updated_at))} · ${job.is_current===false?'Earlier context':job.is_current===true?'Current case context':'Context not recorded'}</small></span><span class="agent-record-arrow" aria-hidden="true">→</span></button></li>`).join('')}</ul></div>`;
}
export function renderAgentWorkLayout(data,stage,work,health={},supplierId=null,values={}) {
  const turns=(data.agent_conversations||[]).filter(item=>capabilityOf(item)===stage);
  const steps=turns.length?`<section data-record-section id="agent-work-record"><h3 class="record-section-heading">Saved work record · ${turns.length}</h3><ol class="agent-work-record">${turns.slice(-5).map(turn=>`<li data-step-state="${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?'running':'interrupted'):turn.status==='failed'?'failed':'completed'}"><i class="research-step-symbol" aria-hidden="true">${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?'':'—'):turn.status==='failed'?'!':'✓'}</i><div><strong>${turn.status==='pending'?(requestIsActive(turn)&&data.status!=='stopped'?e(replyWork):'No current reply'):turn.status==='failed'?'Reply needs attention':'Reply saved'}</strong><small>${e(conversationTime(turn.created_at))}${turn.is_stale?' · Earlier context':''}</small></div></li>`).join('')}</ol></section>`:'<section data-record-section id="agent-work-record"><h3 class="record-section-heading">Saved work record</h3><p class="small-note">No reply has been saved with this agent yet. Your case and evidence remain available.</p></section>';
  const setup=renderAgentSetup(data,stage,health).replace('<section id="agent-setup-controls"','<section data-sheet-view hidden id="agent-setup-controls"').replace('<header class="agent-section-heading">',sheetBack(stage)+'<header class="agent-section-heading">');
  const method=renderAgentMethod(stage,{visual:true}).replace('<section id=', '<section data-sheet-view hidden id=').replace('<header class="agent-section-heading">',sheetBack(stage)+'<header class="agent-section-heading">');
  const record=steps.replace('id="agent-work-record"','id="agent-replies-record" open');
  const details = `<aside data-chat-side-panel id="agent-work-scroll" class="agent-work-column agent-sheet" data-sheet-view="agent-current-work" aria-label="${e(shortNames[stage])} work" tabindex="0">${renderSheetHeader(data,stage,supplierId)}<div class="sheet-viewport"><section id="agent-inline-inspection" class="research-inline-inspection sheet-inspection" aria-label="Source details" hidden><button type="button" class="sheet-back" data-agent-source-close>← Back to work</button><div id="agent-inspection-content"></div></section><div id="agent-work-content">${renderCaseLimitsLink(data)}${renderWorkingSheet(data,stage,supplierId)}${capabilityMap(data,stage,supplierId)}<section id="agent-work-tools" class="sheet-view sheet-tools" data-sheet-view hidden>${sheetBack(stage)}<h3>Review current work</h3>${work}</section>${setup}${method}<section id="agent-work-record" class="sheet-view sheet-record" data-sheet-view hidden>${sheetBack(stage)}<h3>Saved work</h3>${renderAgentSavedOutputs(data,stage)}${record}</section></div></div>${renderWorkNavigation(stage)}</aside>`;
  return renderSpecialistChatFrame(renderAgentConversation(data,stage,health,supplierId,values),details);
}

export function renderAgentWorkspace(data, stage, supplierId, options={}) {
  const agent = AGENTS.find((item) => item.stage === stage);
  if (!agent || stage !== "comparison") return "";
  const needsSupplier = true;
  const analyses = (data.agent_analyses || []).filter((item) => capabilityOf(item) === stage);
  const stopped = data.status === "stopped";
  const focus=(data.agent_conversations||[]).filter(turn=>capabilityOf(turn)===stage).at(-1)?.message||"";
  return `<div class="content-limit agent-workspace agent-comparison specialist-chat-first">${data.goal_first ? renderSpecialistCaseNavigation(stage,data,options.health) : renderAgentHeader(data,stage,options.preferences,options.health)}${renderAgentWorkLayout(data,stage,`<div class="agent-grid commercial-grid"><div class="agent-main">
  <form id="agent-document-form" class="agent-document-form editor-section" data-agent="${stage}"><h3>Choose an offer to review</h3><p>${e(agent.documents)}. The document stays attached to this case.</p>
  <label>Supplier${needsSupplier ? " · required" : " · optional"}<select name="supplier_id" ${needsSupplier ? "required" : ""}><option value="">${needsSupplier ? "Choose a supplier" : "Buyer or general case document"}</option>${data.suppliers.map((item) => `<option value="${e(item.id)}" ${item.id === supplierId ? "selected" : ""}>${e(item.name)}</option>`).join("")}<option value="new">Add a supplier</option></select></label>
  <label data-new-supplier hidden>New supplier name<input name="new_supplier_name" maxlength="180"></label>
  <label>Upload a document<input type="file" name="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.md,.json,.png,.jpg,.jpeg"></label>
  <label>Read PDF pages as images · optional ${agentHelp('pdf-image-pages-help','About page image reading','For a fresh upload, select up to four complete PDF pages to send as images during an AI review. Local OCR remains separate. PNG and JPEG originals are selected automatically. Images are bounded full-page readings; inspect the original for small or unreadable details. Image findings are advisory and cannot create verified prices. Existing saved readings and processing permissions are unchanged; upload again to select pixels.')}<input name="image_pages" aria-label="Read PDF pages as images" maxlength="200" placeholder="For example: 2, 5"></label>
  ${data.documents?.length?'<section data-record-section class="agent-existing-document"><h3 class="record-section-heading">Use a saved document instead</h3>':''}<label ${data.documents?.length?'':'hidden'}>Or use an existing document<select name="document_id"><option value="">Choose a saved document</option>${(data.documents || []).map((item) => `<option value="${e(item.id)}" data-owner="${e(item.supplier_id||'')}" ${item.supplier_id && item.supplier_id!==supplierId?'disabled':''}>${e(item.filename)}${item.supplier_id ? ` · ${e(data.suppliers.find((s) => s.id === item.supplier_id)?.name || "supplier document")}` : ""}</option>`).join("")}</select></label>${data.documents?.length?'</section>':''}
  <p class="small-note">PDF, PNG, JPEG, DOCX, XLSX, CSV or text · maximum 25 MB original. AI image review supports up to four selected complete pages, within its declared image limits. Fallback does not interpret pixels. Review every original; workbook formulas use their saved values.</p>
  <section data-record-section class="agent-review-focus"><h3 class="record-section-heading">Review focus · optional</h3><label>What should the agent pay attention to?<textarea name="instruction" maxlength="4000" rows="2" placeholder="Optional: explain the context or a point to check">${e(focus)}</textarea></label></section>
  <label>Review method ${agentHelp('commercial-question-check-help','About AI question checks','A nonempty AI question batch needs a separate accounted source and usefulness check. Drafting and checking can incur cost even if questions are withheld. This is not independent quality proof. After questions are withheld, deterministic fallback runs only when you select it; a readable successor needs a new upload and review.')}<select name="method"><option value="ai">AI-assisted review</option><option value="deterministic">Deterministic fallback · no AI call</option></select></label>
  <label><input type="checkbox" name="retain_diagnostics"> Keep the returned structured AI draft privately for this review ${agentHelp('offer-diagnostic-help','About private review evidence','Optional. Saves the structured draft even if native validation rejects it. Only current authorized case readers with verified unchanged sources can inspect it. It is not a recorded quotation or financial evidence. Accounting receipts remain metadata-only.')}</label>
  <a class="text-button" data-offer-diagnostic hidden target="_blank" rel="noopener">Inspect private review evidence</a>
  <button class="button button-primary" type="submit" data-submit-offer-review ${stopped ? "disabled" : ""}>Review offer</button><button class="text-button" type="submit" data-new-offer-review hidden ${stopped ? "disabled" : ""}>Start a new review</button><p class="small-note" data-offer-review-status aria-live="polite"></p><a class="text-button" data-offer-review-usage hidden target="_blank" rel="noopener">Review recorded AI usage and costs ↗</a><p class="form-error" role="alert" hidden></p><p class="agent-upload-status" aria-live="polite"></p></form></div>
  <section class="agent-results agent-main"><h3>Offer review and sources</h3>${analyses.length ? analyses.map((analysis) => renderAnalysis(analysis, stopped)).join("") : '<p>Choose an offer to see its scope, checked figures and questions here.</p>'}</section>
  </div><p class="small-note">An offer assessment keeps open questions visible. The buyer retains the purchase decision.</p>
  ${data.completion?.tender_scoring?'<button class="button button-secondary" type="button" data-view="decision">Review tender scoring and comparison →</button>':''}
  <button class="text-button" type="button" data-view="desk">Review brief →</button> <button class="text-button" type="button" data-view="suppliers">Open supplier records →</button> <button class="text-button" type="button" data-view="evidence">Open evidence →</button>`,options.health,supplierId,options.preferences)}</div>`;
}

function renderAnalysis(analysis, stopped) {
  const historical = analysis.status !== "recorded" && analysis.is_stale;
  return `<article class="agent-analysis editor-section" id="review-${e(analysis.id)}"><div class="section-heading"><h4>${analysis.status === "recorded" ? "Recorded quotation" : historical ? "Historical proposal · case changed" : "Review proposal"}</h4><small>${e(analysis.created_at)}</small></div><p class="small-note">${e(analysis.model?.provider === "deterministic_table_extraction" ? "Table extraction · review required" : analysis.model?.display_name || analysis.model?.label || analysis.model?.model_id || analysis.model?.model || analysis.model?.provider || "Model attribution unavailable")}</p>${analysis.body?.source_reading_notice ? `<p class="source-warning" role="status">${e(analysis.body.source_reading_notice)}</p>` : ""}${analysis.model?.fact_method === "explicit_table" ? `<p class="small-note">Service rows and supplier conditions are copied from the document. ${analysis.model.provider === "deterministic_table_extraction" ? (analysis.model.prompt_version === "commercial-deterministic-v1" ? "Deterministic fallback selected; no AI request was sent. Review the retained facts and questions." : "Model review is unavailable; review the retained facts and questions.") : "The model supplies commercial questions; code checks the figures."}</p>` : ""}<button class="text-button" type="button" data-document="${e(analysis.document_id)}">Open original document text ↗</button>
  ${renderVisualReview(analysis)}${analysis.body.offer ? renderOffer(analysis, stopped || historical) : `<p>${e(analysis.body.summary)}</p><h4>Source-linked observations</h4>${(analysis.body.facts || []).map((fact) => `<p><strong>${e(fact.label)}:</strong> ${e(fact.value)} ${source(analysis, fact.source)}</p>`).join("")}<h4>Questions to resolve</h4>${list(analysis.body.questions)}`}</article>`;
}

export function renderVisualReview(analysis) {
  const review=analysis.body?.visual_review;
  if(!review)return '';
  const readings=review.readings||[];
  const status=review.status==='not_read'?'Images not interpreted · fallback selected':'AI image reading · original review required';
  return `<section class="editor-section visual-source-review" aria-label="Original image review"><h3>${e(status)}</h3><p class="source-warning">${e(review.notice)}</p>
    <p>Selected original pages: ${(review.images||[]).map(image=>e(image.page)).join(', ')}. Visual readings stay separate from supplier facts and prices. Item association and responsibility remain unverified.</p>
    ${readings.map(reading=>`<article><h4>Original page ${e(reading.source.page)} · ${e(reading.readability)}</h4>
      ${(reading.observations||[]).map(item=>`<p><strong>${e(item.kind)} · AI interpretation:</strong> ${e(item.observation)}</p>${item.visible_text?`<p>AI reading of visible text · check the original</p><blockquote>${e(item.visible_text)}</blockquote>`:''}`).join('')}
      <button type="button" class="text-button" data-document="${e(reading.source.document_id)}">Inspect original page ${e(reading.source.page)} →</button></article>`).join('')}
    ${!readings.length?'<p>No image meaning was assessed. Missing machine text does not establish a missing supplier term.</p>':''}
    <p><strong>HOLD:</strong> Review complete originals or obtain a readable successor. Automatic checking is not independent accuracy, financial approval or a satisfied prerequisite.</p></section>`;
}

function renderOffer(analysis, disabled) {
  const { offer, assessment } = analysis.body;
  const questionSources = question => (offer.observations || []).filter(item=>item.question===question)
    .flatMap(item=>[item.source,...(item.supporting_sources || [])]).map(location=>source(analysis,location)).join("");
  const subtotalKnown=assessment.subtotal_complete!==false || assessment.lines.some(line=>line.calculated_total!=null && line.rate_basis!=='component' && !line.allowance);
  const assumptions = offer.buyer_assumptions;
  const currency = assessment.currency;
  const saved = analysis.status === "recorded";
  const historicalBenchmark = analysis.is_stale && assessment.benchmarks.length > 0;
  return `<p><strong>Supplier stated in document:</strong> ${e(offer.supplier_name || "Unknown")} · <strong>Supplier currency:</strong> ${e(offer.currency || "Unstated")}</p>
  ${assessment.table_review?.overlaps?.length?'<p class="stale-warning">Overlapping schedules · confirm which prices apply. The line sum is withheld. Check the Recommendation pack for the separate amounts.</p>':''}
  <dl class="brief-facts"><div><dt>${assessment.subtotal_complete===false?'Known line subtotal':'Recalculated subtotal'}</dt><dd>${amount(subtotalKnown?assessment.known_subtotal:null, currency)}</dd></div><div><dt>Before additional tax</dt><dd>${amount(assessment.before_tax, currency)}</dd></div><div><dt>Conditional total</dt><dd>${amount(assessment.conditional_total, currency)}</dd></div><div><dt>Proposed action</dt><dd>${e(assessment.commercial_action)} · buyer decides</dd></div></dl>
  <p class="small-note">Quoted total: ${e({before_tax:"before tax",including_tax:"includes tax",unknown:"tax basis unconfirmed"}[offer.quoted_total_basis || "unknown"])}. A conditional total depends on the recorded tax base and charging basis. Open issues prevent automatic comparison.</p>
  <form class="record-offer-form" data-analysis="${e(analysis.id)}"><section data-record-section class="offer-lines"><h3 class="record-section-heading">Review ${offer.lines.length} service lines and included components</h3><p>Review the charging basis. Supplier quantities, prices and conditions must match the uploaded document; changed supplier facts need a revised document.</p><div class="table-wrap"><table class="record-table"><thead><tr><th>Category / service</th><th>Quantity</th><th>Duration</th><th>Charging basis</th><th>Rate</th><th>Quoted total</th><th>Check / source</th></tr></thead><tbody>${assessment.lines.map((line) => `<tr data-offer-line="${e(line.id)}"><td>${e(line.category)}<br><strong>${e(line.description)}</strong>${line.parent_id ? "<small>Included component · no separate price</small>" : ""}</td>${["quantity", "duration"].map((field) => `<td><input aria-label="${field} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td><select aria-label="Charging basis for ${e(line.description)}" data-offer-field="rate_basis" ${line.parent_id || disabled || saved ? "disabled" : ""}>${["fixed", "quantity", "quantity_duration", "component", "unknown"].map((basis) => `<option value="${basis}" ${basis === line.rate_basis ? "selected" : ""}>${{ fixed: "Fixed amount", quantity: "Quantity × rate", quantity_duration: "Quantity × duration × rate", component: "Included component", unknown: "Unresolved" }[basis]}</option>`).join("")}</select></td>${["unit_rate", "quoted_total"].map((field) => `<td><input aria-label="${field === "unit_rate" ? "Rate" : "Quoted total"} for ${e(line.description)}" data-offer-field="${field}" type="number" step="any" min="0" value="${e(line[field])}" ${line.parent_id || disabled || saved ? "disabled" : ""}></td>`).join("")}<td>${e(line.formula || line.state)}<br>${line.calculated_total == null ? "" : amount(line.calculated_total, currency)}<br>${source(analysis, line.source)}</td></tr>`).join("")}</tbody></table></div></section>
  <h4>Fees, discounts and tax</h4>${assessment.charges.map((charge) => `<p><strong>${e(charge.description)}:</strong> ${charge.percent != null ? `${e(charge.percent)}% · ${e(charge.base.replaceAll("_", " "))} · ${e(charge.base_status)}` : amount(charge.amount, currency)} → ${amount(charge.calculated_amount, currency)} ${source(analysis, charge.source)}</p>`).join("") || "<p>No charges extracted; confirm completeness.</p>"}
  <section data-record-section><h3 class="record-section-heading">Commercial conditions</h3>${offer.conditions.map((condition) => `<p>${e(condition.text)} ${source(analysis, condition.source)}</p>`).join("") || "<p>No conditions extracted; confirm completeness.</p>"}</section>
  <h4>Questions and flags</h4>${list(assessment.questions,questionSources)}${historicalBenchmark?'<p class="stale-warning">Historical benchmark assessment. These retained figures do not authorize a current financial comparison; refresh the comparison against current sources.</p>':''}<p><strong>${historicalBenchmark?'Historical benchmark':'Benchmark'}:</strong> ${e(assessment.benchmark_status)}</p>${assessment.benchmarks.map((item) => `<p>${historicalBenchmark?'Historical line':'Line'} ${e(item.line_id)}: ${e(item.difference_percent)}% rate difference. ${e(item.outcome)} <button type="button" class="text-button" data-evidence="${e(item.evidence_id)}">Benchmark source ↗</button></p>`).join("")}
  <fieldset ${disabled || saved ? "disabled" : ""}><legend>Your planning assumptions</legend><p class="small-note">Use these when planning. They stay separate from supplier statements and require supplier confirmation.</p><label>Assumed currency<input name="assumed_currency" aria-label="Assumed currency" maxlength="3" pattern="[A-Za-z]{3}" placeholder="e.g. AED" value="${e(assumptions?.currency || "")}"></label><label>Planned delivery date<input name="assumed_delivery_date" aria-label="Planned delivery date" type="date" value="${e(assumptions?.delivery_date || "")}"></label>${assumptions ? `<p>Buyer assumes: ${e(assumptions.currency || "Currency not set")} · delivery ${e(assumptions.delivery_date || "Date not set")}.</p><p>Buyer note: ${e(assumptions.note)}</p>` : ""}</fieldset>
  ${analysis.status === "recorded" ? '<p>Saved as a versioned quotation. Upload a revision or run a fresh analysis to record a new version.</p><button class="text-button" type="button" data-view="decision">Open commercial decision →</button>' : `<label>Review note<textarea name="review_note" minlength="3" maxlength="1000" required rows="2" ${disabled || saved ? "disabled" : ""} placeholder="Confirm what you checked and which questions remain"></textarea></label><button class="button button-primary" type="submit" ${disabled || !offer.lines.length ? "disabled" : ""}>Record reviewed quotation</button><p class="small-note">Recording preserves the source and unresolved questions. It does not approve the offer or send a supplier message. Edits are recalculated when recorded.</p><p class="form-error" role="alert" hidden></p>`}</form>`;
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

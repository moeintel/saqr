import {renderOrbitRole} from './role-drawings.js';
import {legacyRoleCapability,ROLE_ROSTER,displayNumber} from './roles.js';
import {renderFamilyIcon} from '../icon-library/icons.js';
import { escapeHtml as e } from '../comparisons/table.js';
import { agentAvatar, avatarEdit, avatarTheme as badgeAvatarTheme } from './personas.js?v=20261017-command-final';
import { currentTitle, label } from '../cases/presentation.js';
import { renderAuthorityForm, AUTHORITY_ACTIONS } from '../cases/authority.js?v=20261017-command-final';

const tools = { brief: ['model'], research: ['model', 'search'], qualification: ['model'], outreach: ['model', 'mailbox'], comparison: ['model'] };
const limits = {
  brief: { can: 'Clarifies your request and proposes requirements.', buyer: 'You confirm requirements and any scope changes.', actions: [] },
  research: { can: 'Prepares a research goal, then searches and reads sources after you start an approved run.', buyer: 'You set the goal and run limits. Availability and price stay unconfirmed until supported.', actions: [] },
  qualification: { can: 'Checks saved evidence against the confirmed requirements and shows unsupported claims.', buyer: 'You decide how to handle a gap or exception.', actions: [] },
  outreach: { can: 'Drafts supplier questions and proposed replies. Routine messages need case permission and an available mailbox.', buyer: 'You keep control of commitments, recipient rules and negotiation limits.', actions: ['draft_rfq', 'sandbox_send', 'clarify_terms', 'follow_up', 'request_revision'] },
  comparison: { can: 'Reads offers, checks figures and identifies missing terms.', buyer: 'You choose the supplier. Awards, purchases, payments and signatures stay yours.', actions: ['compare_offers'] },
};

function casePublicSearch(online, record) {
  if (!online) return null;
  const state = {
    available: record?.goal_first&&online.automatic!==true ? 'Case limits need review'
      : online.max_requests ? 'Public check available' : 'Collection allowance used',
    running: 'Checking public sources',
    completed: 'Public sources checked',
    partial: 'Public check incomplete',
  }[online.status];
  if (!state) return null;
  return {
    title: 'Supplier research', short: 'Index', state, tone: 'limited',
    scope: [(record?.research_web_search?.items||[]).length>1?`${record.research_web_search.items.length} requested items`:online.scope, online.area].filter(Boolean).join(' · '),
    text: 'See the current case’s source checks and any web request approval in Explore.',
  };
}

function caseSavedSearch(record) {
  if (!record) return null;
  const research=record.research, pools=research?.state?.report_retrieval?.pools;
  const checked=pools&&['saved_case','internal_directory','public_index'].every(key=>['zero','results'].includes(pools[key]?.status));
  const state=['queued','running'].includes(research?.status) ? 'Checking saved knowledge'
    : research?.is_stale||research?.state?.draft_changed ? 'Saved check needs review'
    : checked ? 'Saved knowledge checked' : pools ? 'Saved check recorded' : 'Research not started';
  const area=research?.state?.location||record.research_chat?.area;
  return {title:'Supplier research',short:'Index',state,tone:'limited',
    scope:area?`Search area · ${area}`:'Search area open',text:'Sources and Run & usage show this case’s recorded checks and remaining limits.'};
}

// These are setup signals, never connectivity tests or permission grants.
export function badgeConnections(health = {}, stage=null) {
  const setup = (value) => value === true ? 'Configured' : value === false ? 'Not set up' : 'Status unavailable';
  const readiness=health.ai_assistance;
  const ai=stage==='research'&&readiness?.blockers?.[0]?.code==='budget_uncertain' ? null : readiness;
  const search=health.search;
  const local=['local_index','fixture_index'].includes(search?.mode);
  const mailbox = health.mailbox === 'sandbox' ? 'Test only' : 'Status unavailable';
  return {
    model: { title: 'AI assistance', short: 'AI', state: ai?.label || health.execution_blocker?.title || (health.model_configured===true?'Provider set up':setup(health.model_configured)), tone: ai?.can_send===true?'connected':'limited', text: ai?.blockers?.[0]?.detail || health.execution_blocker?.detail || (health.model_configured===false?'No AI provider is connected. You can save your request for later.':'Open the case to check current AI permission and allowance.') },
    search: casePublicSearch(health.research_online,health.research_case) || caseSavedSearch(health.research_case) || (local ? {
      title: 'Supplier research', short: 'Index', tone: 'limited',
      state: search.configured ? (search.mode==='fixture_index'?'Local demo only':'Saved knowledge first') : 'Disabled',
      scope: search.mode==='fixture_index'?'Recorded fixtures only':search.web_discovery_configured
        ? 'Online · within case limits' : search.public_pages_enabled ? 'Supplier pages · within case limits' : 'Online setup required',
      text: 'Research checks saved cases, the supplier directory and the public index first. Online discovery and page checks require current setup, permissions and case limits. The configured pilot topic is not the scope of a new conversation.',
    } : search?.provider==='replay' ? {
      title: 'Search replay', short: 'Replay', state: 'Recorded results only', tone: 'limited',
      text: 'Development replay uses recorded responses. Live web search is off.',
    } : { title: 'Web search', short: 'Web', state: setup(health.search?.configured), tone: health.search?.configured === true ? 'connected' : 'limited', text: health.search?.configured === true ? 'A search service is set up. Each run still needs its approved goal, limits and permitted sources.' : health.search?.configured === false ? 'Live web discovery cannot start until a permitted search service is set up and enabled.' : 'Search setup could not be checked. Open connection settings to inspect it.' }),
    mailbox: { title: 'Supplier email', short: 'Email', state: mailbox, tone: 'limited', text: health.mailbox === 'sandbox' ? 'The current mailbox is a local test environment. It cannot send to real suppliers.' : 'Mailbox setup could not be checked. This badge does not authorize supplier contact.' },
  };
}

const stages = ['brief', 'research', 'qualification', 'outreach', 'comparison'];
export const AGENT_DISPLAY_ORDER=ROLE_ROSTER.map(item=>item.stage);
export const agentDisplayNumber=displayNumber;
const routineActions = { outreach: limits.outreach.actions, comparison: limits.comparison.actions };
const attention = new Set(['needs_buyer', 'needs_detail', 'blocked', 'incomplete', 'failed', 'changed', 'uncertain']);

// Work status and case permission are separate. Neither grants commercial authority.
export function badgeWork(agent, unavailable = false, now = Date.now()) {
  const current = agent.current;
  const status = current?.step.status;
  const execution = current?.item.execution;
  const stopped = status === 'stopped' || current?.item.status === 'stopped';
  const simulation = current?.item.data_label === 'development_fixture';
  const fresh = simulation || Date.parse(execution?.lease_until) > now;
  const executingCapability=execution?.confirmed_executing_capability||legacyRoleCapability[execution?.confirmed_executing_role];
  const matching=executingCapability?(agent.capabilities||[agent.stage]).includes(executingCapability):execution?.confirmed_executing_role===agent.name;
  const working = !unavailable && !stopped && status === 'running'
    && execution?.case_processing === true
    && matching && fresh;
  const needsYou = !unavailable && !stopped && attention.has(status);
  const waiting = !unavailable && !stopped && status === 'waiting';
  const known = Boolean(current?.item.active_authority_version && current?.item.mandate);
  const routine = known && ((working && agent.stage === 'research')
    || (routineActions[agent.stage] || []).some(action => current.item.mandate.allowed_actions?.includes(action)));
  const mode = stopped ? 0 : unavailable || !known ? null : routine ? 2 : 1;
  return {
    working, mode,
    modeLabel: stopped ? 'Paused' : mode === null ? 'By case' : routine ? 'Case limits' : 'Assist',
    label: unavailable ? 'Unavailable' : stopped ? 'Stopped' : working ? 'Working'
      : needsYou ? 'Needs you' : waiting ? 'Waiting' : status === 'queued' ? 'Queued'
      : status === 'running' ? 'Saved state' : current ? 'Saved' : 'Ready',
    task: unavailable ? 'Saved work could not be loaded.' : current?.step.detail || 'Open a workspace to start.',
  };
}

export {avatarTheme as badgeAvatarTheme} from './personas.js?v=20261017-command-final';
const plugIcon=()=>`<span class="connection-plug" aria-hidden="true">${renderFamilyIcon('connections',{size:16})}</span>`;
export function badgeConnectionSummary(stage,health={}) {
 const connections=badgeConnections(health,stage),items=tools[stage].map(key=>connections[key]);
 const states=items.map(c=>`${c.title}: ${c.state}`).join(' · ');
 return {title:`${items.length} connection ${items.length===1?'type':'types'}: ${states}. Setup is not a live connectivity test.`,html:`<span class="connection-caption">Connections</span><span class="connection-value">${plugIcon()}</span>`};
}
const count=(items,test=()=>true)=>Array.isArray(items)?items.filter(test).length:null;
const unique=(items,key,test=()=>true)=>Array.isArray(items)?new Set(items.filter(test).map(item=>item[key]).filter(Boolean)).size:null;
const knownCount=value=>Number.isInteger(value)&&value>=0?value:null;
const figure=value=>value===null?'—':String(value);
export const badgeCaseKey=item=>JSON.stringify([item.id,item.updated_at,item.context_fingerprint,item.active_requirement_version,item.active_authority_version,item.agent_activity,item.latest_activity,item.run]);
// No assignment is a known empty state. Missing assigned records and stale research stay unknown.
export function badgeMetrics(stage,item,unavailable=false) {
 const c=unavailable?null:item;
 const research=c?.research;
 const reads=research===null?[]:Array.isArray(research?.actions)&&!research.is_stale?research.actions.filter(a=>a.kind==='read'&&a.status==='completed').flatMap(a=>a.result?.sources||[]):null;
 const checks=Array.isArray(c?.qualifications)?c.qualifications.filter(q=>q.is_stale===false):null;
 const conditions=checks&&c.qualifications.some(q=>q.is_stale)?null:c?.conditions;
 const definitions={
 brief:[['requirements','requirements',count(c?.requirements?.requirements??c?.current_requirements),'Requirements saved in the current brief. Saved does not mean confirmed.'],['clarify','to clarify',knownCount(c?.open_question_count)??count(c?.questions,q=>q.status==='open'&&!q.supplier_id),'Open buyer questions. Resolved and supplier-specific questions are excluded.']],
 research:[['suppliers','suppliers',knownCount(c?.supplier_count)??unique(c?.suppliers,'id'),'Distinct retained suppliers in this case. Discovery does not establish availability or qualification.'],['pages','pages read',unique(reads,'url'),'Distinct pages returned by successful read actions in the current investigation. Failed reads, search excerpts and duplicate URLs are excluded. Changed investigations show —.']],
 qualification:[['checked','checked',unique(checks,'supplier_id'),'Suppliers with a current saved assessment. Stale checks are excluded; checked does not mean passed.'],['gaps','evidence gap',unique(checks,'supplier_id',q=>Array.isArray(q.gates)&&q.gates.some(g=>g.status!=='pass')),'Currently assessed suppliers with at least one unsupported requirement. Each supplier counts once.']],
 outreach:[['drafts','drafts',count(c?.messages,m=>m.direction==='outbound'&&m.status==='draft'),'Saved outbound draft messages. Drafts are not sent messages.'],['replies','to review',knownCount(c?.replies_needing_review)??count(c?.messages,m=>m.direction==='inbound'&&m.status==='needs_review'),'Received replies awaiting review. Mailbox setup and permission are separate.']],
 comparison:[['offers','offers',unique(c?.quotations,'supplier_id'),'Suppliers with a saved offer. Revisions count once; this does not establish suitability or completeness.'],['terms','open term',count(conditions,c=>['unresolved','unknown','fail'].includes(c.status)),'Saved commercial-condition rows that fail or lack support. This is not a complete-offer verdict. Outdated checks show —.']],
 };
 return definitions[stage].map(([key,label,value,meaning])=>({key,label,value:!unavailable&&item==null?0:value,meaning}));
}
export function renderBadgeMetrics(agent,record,unavailable=false) {
 const items=badgeMetrics(agent.stage,record??agent.current?.item,unavailable);
 return `<button type="button" class="badge-metrics" style="--metric-digits:${Math.max(...items.map(m=>figure(m.value).length))}" data-badge-popout="metrics" data-info-agent="${agent.stage}" aria-controls="agent-badge-popout" aria-haspopup="dialog" aria-expanded="false" aria-label="Inspect ${e(agent.name)} figures: ${items.map(m=>`${figure(m.value)} ${m.label}`).join(', ')}">${items.map(m=>`<span class="metric-item"><strong class="metric-value" data-metric-key="${m.key}">${figure(m.value)}</strong><span>${e(m.label)}</span></span>`).join('')}</button>`;
}

export function renderBadgeMetricsPopout(agent,{record,unavailable=false}={}) {
 if(!agent)return '';
 const item=agent.current?.item,items=badgeMetrics(agent.stage,record??item,unavailable);
 return `<header><div><small>${e(agent.name)}</small><h3 id="badge-popout-heading" tabindex="-1">Figures</h3></div><button type="button" data-close-badge-popout aria-label="Close figures">×</button></header><p class="badge-figure-case" title="${item?'Figures belong to this saved case, not lifetime performance.':'No recorded assignment.'}">${item?e(currentTitle(item)):'No recorded assignment'}</p><ul class="badge-figure-list">${items.map(m=>`<li><strong>${figure(m.value)}</strong><span>${e(m.label)}</span><span class="badge-info" tabindex="0" aria-label="${e(m.meaning)}" title="${e(m.meaning)}">i</span></li>`).join('')}</ul><footer><small>${item?'Current saved case':'No assigned case'}</small><span class="badge-info" tabindex="0" aria-label="Figure availability" title="— means missing or outdated records; zero means a known empty set.">i</span></footer>`;
}

function statusIcon(label){
 const cues={Waiting:['history','clock-hand'],Saved:['complete','saved-check'],Stopped:['paused','pause-bars'],Ready:['working','ready-ring'],Queued:['history','queued-lines'],Unavailable:['warning','state-settle'],'Saved state':['saved','state-settle'],'Needs you':['needs-you','attention-bell']};
 // Editable parts keep status motion distinct from the specialist's working animation.
 const drawings={
  'Needs you':'<g class="status-bell"><path d="M17.5 9a5.5 5.5 0 0 0-11 0c0 5.5-2.5 5.5-2.5 7.5h16c0-2-2.5-2-2.5-7.5Z"/><path d="M10 20a2.2 2.2 0 0 0 4 0"/></g><path class="status-bell-waves" d="m2 8 1 2m19-2-1 2"/><circle class="status-bell-dot" cx="19" cy="4" r="1.4" fill="currentColor" stroke="none"/>',
  Stopped:'<circle class="status-stop-halo" cx="12" cy="12" r="9"/><g class="status-stop-bars"><path d="M8.5 6v12m7-12v12" stroke-width="2.3"/></g>',
  Ready:'<circle class="status-ready-track" cx="12" cy="12" r="8.5"/><g class="status-ready-arcs"><path d="M12 3.5a8.5 8.5 0 0 1 8.5 8.5M12 20.5A8.5 8.5 0 0 1 3.5 12"/></g>',
  Saved:'<circle class="status-save-halo" cx="12" cy="12" r="9"/><path class="status-save-check" pathLength="1" d="m5 12 4.5 4.5L19 7"/>'
 };
 const cue=cues[label];
 const drawing=drawings[label];
 const icon=drawing?`<svg class="status-drawing" data-status-icon="${label.toLowerCase().replace(' ','-')}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${drawing}</svg>`:cue?renderFamilyIcon(cue[0],{size:16}):'';
 const content=cue?`<span class="state-motion ${cue[1]}">${icon}</span>`:'<i></i><i></i><i></i>';
 return `<span class="state-mark" aria-hidden="true">${content}</span>`;
}


const savedWorkTarget=(agent,unavailable=false)=>agent.current?.item?.id&&!unavailable&&agent.current.item.data_label!=='illustrative_scenario'
 ? `data-case="${e(agent.current.item.id)}" data-view="agent-${agent.stage}"`
 : `data-agent-existing="${agent.stage}"`;

export function renderAgentBadge(agent,{preferences={},health={},selected=false,toggle=false,unavailable=false,figuresUnavailable=unavailable,detail=null,record=null}={},job=''){
 const work=badgeWork(agent,unavailable),connection=badgeConnectionSummary(agent.stage,health);
 const open=`data-desk-agent="${agent.stage}" aria-controls="command-agent-panel" aria-current="${selected}"${toggle?` aria-expanded="${selected}"`: ''}`;
 const stamp=agent.current?.step.updated_at||agent.current?.item.updated_at;
 const mode=modeName(work.mode);
 const index=stages.indexOf(agent.stage),step=({brief:"Lead",research:"Explore",comparison:"Compare",outreach:"Engage"})[agent.stage];
 return `<article class="staff-badge${work.working?' is-working':''}" data-agent-stage="${agent.stage}" data-badge-case="${e(agent.current?.item.id||'')}" data-avatar-theme="${badgeAvatarTheme(agent.stage,preferences)}" data-work-state="${work.label}" data-work-updated="${e(stamp||'')}" data-mode="${work.modeLabel}">
 <span class="compact-id" aria-label="Specialist ${agentDisplayNumber(agent.stage)}"><i aria-hidden="true"></i><b>${String(agentDisplayNumber(agent.stage)).padStart(2,'0')}</b></span><span class="number-icon" aria-hidden="true">${renderOrbitRole(index,agent.stage)}</span>
 <div class="compact-face">${agentAvatar(agent.stage,preferences,'compact-photo')}</div>${avatarEdit(agent.stage,agent.name)}
 <div class="badge-name-stack"><h2 class="compact-title" title="${e(job)}">${step}</h2><div class="badge-metric-caption">${renderBadgeMetrics(agent,record,figuresUnavailable)}<p class="badge-caption">${e(agent.name)}</p></div></div>
 ${agent.stage==='brief'?`<div class="lead-commands" role="group" aria-label="Sourcing Lead commands"><p>Brief · Strategy · Coordination</p><div><button type="button" class="lead-command" data-agent-new="brief" aria-label="Start a case with the Lead" aria-describedby="lead-new-hint">Start a case <span aria-hidden="true">＋</span><span class="lead-command-hint" id="lead-new-hint" role="tooltip">Describe the need and choose how to work. Delegation is reviewed separately.</span></button><button type="button" class="lead-command" data-agent-existing="brief" aria-label="Review work with the Lead" aria-describedby="lead-review-hint">Review work <span aria-hidden="true">→</span><span class="lead-command-hint" id="lead-review-hint" role="tooltip">Choose a saved Lead case to review its brief, progress and next step.</span></button></div></div>`:''}
 <div class="badge-detail-row"><button type="button" class="badge-work" ${savedWorkTarget(agent,unavailable)} title="${e(work.task)}" aria-label="Inspect ${e(agent.name)} work: ${e(work.label)}. ${e(work.task)}"><strong class="work-label">${statusIcon(work.label)}<span>${work.label}</span></strong></button><button type="button" class="badge-autonomy" data-badge-popout="autonomy" data-info-agent="${agent.stage}" aria-controls="agent-badge-popout" aria-haspopup="dialog" aria-expanded="false" aria-label="${e(agent.name)} autonomy level: ${mode}. Commercial commitments stay with you. Inspect case-specific working limits."><span class="autonomy-value"><span class="autonomy-dots" aria-hidden="true">${[1,2,3].map(i=>`<i class="${work.mode!==null&&work.mode>=i?'on':''}"></i>`).join('')}</span></span></button></div>
 <div class="badge-tools" aria-label="${e(agent.name)} connections"><button type="button" data-badge-popout="connections" data-info-agent="${agent.stage}" aria-controls="agent-badge-popout" aria-haspopup="dialog" aria-expanded="false" aria-label="Inspect ${e(agent.name)} connections: ${e(connection.title)}">${connection.html}</button></div>
 <span class="badge-rail-state">${statusIcon(work.label)}<span>${e(work.label)}</span></span>
 <button type="button" class="badge-launch" ${open} aria-label="${selected?(toggle?'Close':'Current'):'Open'} ${e(agent.name)} workspace"></button></article>`;
}

const modeName=mode=>mode===null?'Set per case':mode===0?'Paused':mode===1?'Prepare only':'Within limits';
const descriptions={brief:'Proposes requirements. You confirm what is needed.',research:'Searches within the plan and limits you approve.',qualification:'Checks evidence. You decide any exceptions.',outreach:'Prepares messages. Sending needs case permission.',comparison:'Checks offers. Choosing and buying stay with you.'};
export function renderBadgeAutonomyPopout(agent,{unavailable=false,cases=[],caseId=''}={}) {
 if(!agent)return '';
 const work=badgeWork(agent,unavailable);
 return `<header><div><small>${e(agent.name)}</small><h3 id="badge-popout-heading" tabindex="-1">Working limits <span class="badge-mode-hint" title="Limits belong to the case and apply across its specialists. Commercial commitments remain yours.">${modeName(work.mode)}</span></h3></div><button type="button" data-close-badge-popout aria-label="Close working limits">×</button></header><label class="badge-case-choice">Saved case<select data-badge-authority-case ${unavailable?'disabled':''}><option value="">Choose a case</option>${cases.map(c=>`<option value="${e(c.id)}" ${c.id===caseId?'selected':''}>${e(currentTitle(c))}${c.status==='stopped'?' · stopped':''}</option>`).join('')}</select></label><div id="badge-authority-editor" class="badge-control-scroll"><p>${unavailable?'Saved limits could not be loaded.':'Choose a saved case to edit its working limits.'}</p></div>`;
}
export function renderBadgeAuthorityEditor(record,stage) {
 if(!record?.mandate)return '<p class="form-error" role="alert">Working limits are unavailable for this case. Choose another case or reopen this editor.</p>';
 return `<div class="badge-authority-summary"><strong>Version ${e(record.active_authority_version)}</strong><span>${record.status==='stopped'?'Stopped · changes disabled':'Applies to this case'}</span></div>${renderAuthorityForm(record,{id:'badge-authority-form',compact:true,section:stage==='outreach'?'actions':stage==='comparison'?'comparison':'limits'})}<p class="badge-control-feedback" role="status"></p>`;
}
export function renderBadgeConnectionsPopout(agent,{health={},error=null}={}) {
 if(!agent)return '';
 const connections=badgeConnections(health,agent.stage),items=tools[agent.stage].map(key=>connections[key]);
 return `<header><div><small>${e(agent.name)}</small><h3 id="badge-popout-heading" tabindex="-1">Connections <span class="badge-mode-hint">${items.length}</span></h3></div><button type="button" data-close-badge-popout aria-label="Close connections">×</button></header><ul class="badge-connection-list">${items.map(c=>`<li title="${e(c.text)}"><span>${c.title}</span><strong data-connection-state="${c.tone}">${c.state}</strong></li>`).join('')}</ul>${error?`<p class="form-error" role="alert">${e(error)}</p>`:''}<footer><button type="button" class="badge-control-refresh" data-badge-refresh>Refresh status</button><span class="badge-info" tabindex="0" aria-label="About connection setup" title="Setup status, not a live test. Provider credentials are configured outside Saqr; this panel cannot enable a live connection.">i</span></footer>`;
}
export function renderAgentContext(agent,{health={},unavailable=false,detail=null,savedCases=''}={}) {
 if(!agent)return '';
 const work=badgeWork(agent,unavailable),item=unavailable?null:agent.current?.item;
 const connections=badgeConnections(health,agent.stage);
 const button=(kind,text)=>`<button type="button" ${kind==='work'?savedWorkTarget(agent,unavailable):`data-badge-popout="${kind}" data-info-agent="${agent.stage}" data-info-case="${e(item?.id||'')}" aria-haspopup="dialog" aria-controls="agent-badge-popout" aria-expanded="false"`}>${text} →</button>`;
 const stamp=agent.current?.step.updated_at||item?.updated_at;
 return `<section class="workspace-context" aria-label="Selected agent information"><article><h3>${renderFamilyIcon('saved',{size:20})}Saved work</h3><strong>${unavailable?'Saved work unavailable.':item?e(work.task):'No saved task yet.'}</strong><p>${unavailable?'Retry loading saved cases.':item?`${e(currentTitle(item))}<br>Saved ${e(savedTime(stamp))} UAE · ${agent.assignments.length} ${agent.assignments.length===1?'case':'cases'}`:'Start with your request above. Figures stay empty until work is saved.'}</p>${button('work','View saved work')}${savedCases}</article><article><h3>${renderFamilyIcon('locked',{size:20})}Working limits</h3><strong>${modeName(work.mode)} <small>· ${item?'latest saved case':'depends on the case'}</small></strong><p>${descriptions[agent.stage]}</p>${button('autonomy','Review case limits')}</article><article><h3>${renderFamilyIcon('connections',{size:20})}Connection setup</h3><strong>${tools[agent.stage].map(key=>{const c=connections[key];return `${c.short} <span class="connection-state ${c.tone}">${c.state==='Configured'?'set up':c.state.toLowerCase()}</span>`;}).join(' · ')}</strong><p>Setup is shown here. Availability is checked when used.</p>${button('connections','Inspect connections')}</article></section>`;
}


function savedTime(stamp) {
  const date = new Date(stamp);
  return !stamp || Number.isNaN(date.valueOf()) ? 'Time not recorded' : date.toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Dubai' });
}

function authorityContent(stage, cases, caseId) {
  const scope = limits[stage];
  const item = cases.find(c => c.id === caseId);
  const mandate = item?.mandate;
  const stopped = item?.status === 'stopped';
  const line = (title, value) => `<div><span>${e(title)}</span><strong>${e(value)}</strong></div>`;
  let permissions = '<p class="muted">Choose a case to inspect its saved permissions. Each case has its own working limits.</p>';
  if (item) {
    permissions = line('Case permissions', item.active_authority_version ? `Version ${item.active_authority_version}` : 'Version not recorded') + line('Case state', stopped ? 'Stopped — no new actions' : label(item.status || 'unknown'));
    if (!mandate) permissions += '<p class="muted">Saved permissions are unavailable. Open the case controls to inspect them.</p>';
    else {
      for (const action of scope.actions) permissions += line(AUTHORITY_ACTIONS.find(([key]) => key === action)?.[1] || action, stopped ? 'Paused' : (mandate.allowed_actions || []).includes(action) ? 'In case permission' : 'Not permitted');
      if (stage === 'outreach') {
        permissions += line('Follow-ups / revisions', `${mandate.max_follow_ups ?? 'Unknown'} / ${mandate.max_negotiation_rounds ?? 'Unknown'} per supplier`);
        permissions += line('Recipient rule', mandate.allowed_recipients?.length ? `Only: ${mandate.allowed_recipients.join(', ')}` : 'Suppliers added to this case');
      }
    }
    permissions += '<small>Case permission still needs the relevant connection and action checks. Commercial commitments stay with you.</small>';
  }
  return `<div class="detail-columns"><div class="detail-copy"><p>${scope.can}</p><div class="callout">${scope.buyer}</div><p class="muted">The dots describe this saved case: preparation, permitted routine work and commercial decisions. The final dot stays empty because those decisions remain yours. This view explains permission; it does not change it.</p></div><div class="detail-copy"><div class="case-context-label"><label for="badge-authority-case">Inspect a case</label><select id="badge-authority-case"><option value="">Choose a saved case</option>${cases.map(c => `<option value="${e(c.id)}" ${c.id === caseId ? 'selected' : ''}>${e(currentTitle(c))}${c.status === 'stopped' ? ' · stopped' : ''}</option>`).join('')}</select></div><div class="permission-lines">${permissions}</div>${item ? `<button type="button" class="inline-link" data-badge-authority="${e(item.id)}">Review existing case controls →</button>` : ''}</div></div>`;
}

export function renderAgentBadgeDetails(detail, { agents = [], cases = [], health = {}, healthAt = null, error = null, unavailable = false } = {}) {
  const agent = agents.find(a => a.stage === detail?.stage);
  if (!agent || !['autonomy', 'connections', 'work'].includes(detail.kind)) return '';
  const subject = { autonomy: 'What this agent can do', connections: 'Connections', work: 'Recorded work' }[detail.kind];
  let body;
  if (detail.kind === 'autonomy') body = authorityContent(agent.stage, cases, detail.caseId);
  if (detail.kind === 'connections') {
    const connections = badgeConnections(health);
    body = `<div class="connection-list">${tools[agent.stage].map(key => { const c = connections[key]; return `<article class="connection-item"><h4>${e(c.title)}</h4><strong>${e(c.state)}</strong>${c.scope?`<p>${e(c.scope)}</p>`:''}<p>${e(c.text)}</p></article>`; }).join('')}<article class="connection-item"><h4>Case evidence</h4><strong>Saved with the case</strong><p>${agent.stage === 'comparison' ? 'Upload a supplier offer inside the Commercial Intelligence workspace.' : 'Uses the relevant requirements, documents and sources already saved in the case.'}</p></article></div><div class="connection-foot"><span>${error ? e(error) : `Setup checked · ${e(savedTime(healthAt))} UAE time · not a connectivity test`}</span><button type="button" class="inline-link" data-badge-settings>Open connection settings →</button><button type="button" class="inline-link" id="badge-status-refresh" data-badge-refresh>Refresh status</button></div>`;
  }
  if (detail.kind === 'work') body = `<div class="work-list">${unavailable ? '<p class="work-empty">Assignments could not be loaded. Retry loading saved cases before relying on this view.</p>' : agent.assignments.length ? agent.assignments.map(({ item, step }) => `<button type="button" class="work-row" ${item.data_label === 'development_fixture' ? `data-desk-case="${e(item.id)}"` : `data-case="${e(item.id)}" data-view="agent-${agent.stage}"`}><span>${e(currentTitle(item))}<br><small>${e(step.detail || 'Recorded assignment')}</small></span><small>${e(label(step.status))}<br>${e(savedTime(step.updated_at || item.updated_at))}</small></button>`).join('') : '<p class="work-empty">No recorded assignment. Open the workspace to start a focused task.</p>'}</div><p class="badge-note">${agent.assignments.some(({item}) => item.data_label === 'development_fixture') ? 'Illustrative scenario assignments. ' : ''}Dates are the last saved update, in UAE time. A saved state does not mean the agent is currently running.</p>`;
  return `<header class="detail-head"><div><span class="detail-kicker">${e(agent.name)}</span><h3 id="badge-details-heading" tabindex="-1">${subject}</h3></div><button type="button" id="badge-details-close" data-close-agent-info aria-label="Close agent details">Close ×</button></header>${body}`;
}

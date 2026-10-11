import { escapeHtml as e } from '../comparisons/table.js';
import { agentAvatar, personaFor } from './personas.js?v=20261010-badge-journey';
import { currentTitle, label } from '../cases/presentation.js';
import { AUTHORITY_ACTIONS } from '../cases/authority.js';

const tools = { brief: ['model'], research: ['model', 'search'], qualification: ['model'], outreach: ['model', 'mailbox'], comparison: ['model'] };
const limits = {
  brief: { can: 'Clarifies your request and proposes requirements.', buyer: 'You confirm requirements and any scope changes.', actions: [] },
  research: { can: 'Prepares a research goal, then searches and reads sources after you start an approved run.', buyer: 'You set the goal and run limits. Availability and price stay unconfirmed until supported.', actions: [] },
  qualification: { can: 'Checks saved evidence against the confirmed requirements and shows unsupported claims.', buyer: 'You decide how to handle a gap or exception.', actions: [] },
  outreach: { can: 'Drafts supplier questions and proposed replies. Routine messages need case permission and an available mailbox.', buyer: 'You keep control of commitments, recipient rules and negotiation limits.', actions: ['draft_rfq', 'sandbox_send', 'clarify_terms', 'follow_up', 'request_revision'] },
  comparison: { can: 'Reads offers, checks figures and identifies missing terms.', buyer: 'You choose the supplier. Awards, purchases, payments and signatures stay yours.', actions: ['compare_offers'] },
};

// These are setup signals, never connectivity tests or permission grants.
export function badgeConnections(health = {}) {
  const setup = (value) => value === true ? 'Configured' : value === false ? 'Not set up' : 'Status unavailable';
  const mailbox = health.mailbox === 'sandbox' ? 'Test only' : 'Status unavailable';
  return {
    model: { title: 'AI assistance', short: 'AI', state: setup(health.model_configured), tone: health.model_configured === true ? 'connected' : 'limited', text: 'The five specialists use the same AI connection. Setup is recorded; a response still depends on the service being available.' },
    search: { title: 'Web search', short: 'Web', state: setup(health.search?.configured), tone: health.search?.configured === true ? 'connected' : 'limited', text: health.search?.configured === true ? 'A search service is set up. Each run still needs its approved goal, limits and permitted sources.' : health.search?.configured === false ? 'Live web discovery cannot start until a permitted search service is set up and enabled.' : 'Search setup could not be checked. Open connection settings to inspect it.' },
    mailbox: { title: 'Supplier email', short: 'Email', state: mailbox, tone: 'limited', text: health.mailbox === 'sandbox' ? 'The current mailbox is a local test environment. It cannot send to real suppliers.' : 'Mailbox setup could not be checked. This badge does not authorize supplier contact.' },
  };
}

const stages = ['brief', 'research', 'qualification', 'outreach', 'comparison'];
const routineActions = { outreach: limits.outreach.actions, comparison: limits.comparison.actions };
const attention = new Set(['needs_buyer', 'needs_detail', 'blocked', 'incomplete']);

// Work status and case permission are separate. Neither grants commercial authority.
export function badgeWork(agent, unavailable = false, now = Date.now()) {
  const current = agent.current;
  const status = current?.step.status;
  const execution = current?.item.execution;
  const stopped = status === 'stopped' || current?.item.status === 'stopped';
  const simulation = current?.item.data_label === 'development_fixture';
  const fresh = simulation || Date.parse(execution?.lease_until) > now;
  const working = !unavailable && !stopped && status === 'running'
    && execution?.case_processing === true
    && execution?.confirmed_executing_role === agent.name && fresh;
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

// Outfit families are display metadata. They never change authority or connection health.
const avatarThemes={'gen-1':'prussian','gen-2':'prussian','gen-3':'slate','gen-4':'prussian','gen-5':'slate','gen-6':'prussian','gen-7':'prussian','gen-8':'slate','gen-9':'slate','gen-10':'oxblood','gen-11':'slate','gen-12':'obsidian','gen-13':'obsidian','gen-14':'copper','gen-15':'obsidian'};
export const badgeAvatarTheme=(stage,preferences={})=>avatarThemes[personaFor(stage,preferences)?.id]||'role';
const plugIcon='<svg class="connection-plug" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 2v5m6-5v5M5 7h10v2a5 5 0 0 1-5 5v3m-3-3h3M4 7h12"/></svg>';
export function badgeConnectionSummary(stage,health={}) {
 const connections=badgeConnections(health),items=tools[stage].map(key=>connections[key]);
 const states=items.map(c=>`${c.title}: ${c.state}`).join(' · ');
 const note=items.some(c=>c.state==='Test only')?'test':items.some(c=>c.state==='Not set up')?'not set':items.some(c=>c.state==='Status unavailable')?'unknown':'';
 return {title:`${items.length} connection ${items.length===1?'type':'types'}: ${states}. Setup is not a live connectivity test.`,html:`<span class="connection-caption">Connections</span><span class="connection-value">${plugIcon}<span>${items.length}${note?`<small> · ${note}</small>`:''}</span></span>`};
}
const count=(items,test=()=>true)=>Array.isArray(items)?items.filter(test).length:null;
const unique=(items,key,test=()=>true)=>Array.isArray(items)?new Set(items.filter(test).map(item=>item[key]).filter(Boolean)).size:null;
const knownCount=value=>Number.isInteger(value)&&value>=0?value:null;
const figure=value=>value===null?'—':String(value);
export const badgeCaseKey=item=>JSON.stringify([item.id,item.updated_at,item.context_fingerprint,item.active_requirement_version,item.active_authority_version,item.agent_activity,item.latest_activity,item.run]);
// Existing case-view schemas only. Missing collections and outdated research stay unknown.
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
 return definitions[stage].map(([key,label,value,meaning])=>({key,label,value,meaning}));
}
export function renderBadgeMetrics(agent,record,unavailable=false,detail=null) {
 const items=badgeMetrics(agent.stage,record??agent.current?.item,unavailable);
 return `<button type="button" class="badge-metrics" data-agent-info="metrics" data-info-agent="${agent.stage}" aria-controls="command-agent-details" aria-expanded="${detail?.kind==='metrics'&&detail.stage===agent.stage}" aria-label="Inspect ${e(agent.name)} figures: ${items.map(m=>`${figure(m.value)} ${m.label}`).join(', ')}">${items.map(m=>`<span class="metric-item"><strong class="metric-value" data-metric-key="${m.key}">${figure(m.value)}</strong><span>${e(m.label)}</span></span>`).join('')}</button>`;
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

export function renderAgentBadge(agent,{preferences={},health={},selected=false,unavailable=false,figuresUnavailable=unavailable,detail=null,record=null}={},job=''){
 const work=badgeWork(agent,unavailable),connection=badgeConnectionSummary(agent.stage,health);
 const info=kind=>`data-agent-info="${kind}" data-info-agent="${agent.stage}" aria-controls="command-agent-details" aria-expanded="${detail?.stage===agent.stage&&detail.kind===kind}"`;
 const open=`data-desk-agent="${agent.stage}" aria-controls="command-agent-panel" aria-expanded="${selected}"`;
 const stamp=agent.current?.step.updated_at||agent.current?.item.updated_at;
 const mode=modeName(work.mode);
 return `<article class="staff-badge${work.working?' is-working':''}" data-agent-stage="${agent.stage}" data-badge-case="${e(agent.current?.item.id||'')}" data-avatar-theme="${badgeAvatarTheme(agent.stage,preferences)}" data-work-state="${work.label}" data-work-updated="${e(stamp||'')}" data-mode="${work.modeLabel}">
 <div class="compact-portrait"><span class="compact-id" aria-label="Specialist ${stages.indexOf(agent.stage)+1}"><i aria-hidden="true"></i><b>${String(stages.indexOf(agent.stage)+1).padStart(2,'0')}</b></span><div class="compact-face">${agentAvatar(agent.stage,preferences,'compact-photo')}<button type="button" class="edit-avatar" data-agent-persona="${agent.stage}" aria-haspopup="dialog" aria-controls="agent-persona-dialog" aria-label="Edit ${e(agent.name)} avatar" title="Change avatar"><span>Edit avatar</span></button></div><h2 class="compact-title" title="${e(job)}">${e(agent.name)}</h2></div>
 <div class="compact-body">${renderBadgeMetrics(agent,record,figuresUnavailable,detail)}
 <div class="badge-workbar"><button type="button" class="badge-work" ${info('work')} title="${e(work.task)}" aria-label="Inspect ${e(agent.name)} work: ${e(work.label)}. ${e(work.task)}">${roleIcon(agent.stage)}<span class="work-line"><strong class="work-label">${statusIcon(work.label)}<span>${work.label}</span></strong></span></button><button type="button" class="badge-launch" ${open} aria-label="Open ${e(agent.name)} workspace"><span aria-hidden="true">↗</span></button></div>
 <div class="badge-meta"><button type="button" class="badge-autonomy" ${info('autonomy')} title="Prepare / permitted routine work / commercial commitments. Commitments stay with you." aria-label="${e(agent.name)} autonomy level: ${mode}. Commercial commitments stay with you. Inspect case-specific working limits."><span class="autonomy-caption">Autonomy level</span><span class="autonomy-value"><span class="autonomy-dots" aria-hidden="true">${[1,2,3].map(i=>`<i class="${work.mode!==null&&work.mode>=i?'on':''}"></i>`).join('')}</span><strong>${mode}</strong></span></button>
 <div class="badge-connections"><div class="badge-tools" aria-label="${e(agent.name)} connections"><button type="button" ${info('connections')} title="${e(connection.title)}" aria-label="Inspect ${e(agent.name)} connections: ${e(connection.title)}">${connection.html}</button></div></div></div>
 </div></article>`;
}

const modeName=mode=>mode===null?'Set per case':mode===0?'Paused':mode===1?'Prepare only':'Within limits';
const descriptions={brief:'Proposes requirements. You confirm what is needed.',research:'Searches within the plan and limits you approve.',qualification:'Checks evidence. You decide any exceptions.',outreach:'Prepares messages. Sending needs case permission.',comparison:'Checks offers. Choosing and buying stay with you.'};
export function renderAgentContext(agent,{health={},unavailable=false,detail=null,savedCases=''}={}) {
 if(!agent)return '';
 const work=badgeWork(agent,unavailable),item=unavailable?null:agent.current?.item;
 const connections=badgeConnections(health);
 const button=(kind,text)=>`<button type="button" data-agent-info="${kind}" data-info-agent="${agent.stage}" data-info-case="${e(item?.id||'')}" aria-controls="command-agent-details" aria-expanded="${detail?.stage===agent.stage&&detail.kind===kind}">${text} →</button>`;
 const stamp=agent.current?.step.updated_at||item?.updated_at;
 return `<section class="workspace-context" aria-label="Selected agent information"><article><h3><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h5l2 2h7v9H3z"/></svg>Saved work</h3><strong>${unavailable?'Saved work unavailable.':item?e(work.task):'No saved task yet.'}</strong><p>${unavailable?'Retry loading saved cases.':item?`${e(currentTitle(item))}<br>Saved ${e(savedTime(stamp))} UAE · ${agent.assignments.length} ${agent.assignments.length===1?'case':'cases'}`:'Start with your request above. Figures stay empty until work is saved.'}</p>${button('work','View saved work')}${savedCases}</article><article><h3><svg viewBox="0 0 20 20" aria-hidden="true"><path d="m10 2 6 3v5c0 3-3 6-6 8-3-2-6-5-6-8V5z"/><path d="m7 10 2 2 4-4"/></svg>Working limits</h3><strong>${modeName(work.mode)} <small>· ${item?'latest saved case':'depends on the case'}</small></strong><p>${descriptions[agent.stage]}</p>${button('autonomy','Review case limits')}</article><article><h3><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7 2v5m6-5v5M5 7h10v2a5 5 0 0 1-5 5v4M4 7h12"/></svg>Connection setup</h3><strong>${tools[agent.stage].map(key=>{const c=connections[key];return `${c.short} <span class="connection-state ${c.tone}">${c.state==='Configured'?'set up':c.state.toLowerCase()}</span>`;}).join(' · ')}</strong><p>Setup is shown here. Availability is checked when used.</p>${button('connections','Inspect connections')}</article></section>`;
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

export function renderAgentBadgeDetails(detail, { agents = [], cases = [], health = {}, healthAt = null, error = null, unavailable = false, records = {} } = {}) {
  const agent = agents.find(a => a.stage === detail?.stage);
  if (!agent || !['autonomy', 'connections', 'work', 'metrics'].includes(detail.kind)) return '';
  const subject = { autonomy: 'What this agent can do', connections: 'Connections', work: 'Recorded work', metrics: 'Saved figures' }[detail.kind];
  let body;
  if (detail.kind === 'metrics') {
    const current=agent.current?.item, record=records[current?.id]||current;
    body=`<p class="badge-note">${current?`${e(currentTitle(current))} · current saved case`:'No recorded assignment'}. Figures belong to this case, not lifetime performance.</p><div class="metric-explanations">${badgeMetrics(agent.stage,record,unavailable).map(m=>`<article><h4><strong>${figure(m.value)}</strong> ${e(m.label)}</h4><p>${e(m.meaning)}</p></article>`).join('')}</div><p class="badge-note">— means missing or outdated records; zero means a known empty set. No savings, scores or decision readiness are inferred.</p>`;
  }
  if (detail.kind === 'autonomy') body = authorityContent(agent.stage, cases, detail.caseId);
  if (detail.kind === 'connections') {
    const connections = badgeConnections(health);
    body = `<div class="connection-list">${tools[agent.stage].map(key => { const c = connections[key]; return `<article class="connection-item"><h4>${c.title}</h4><strong>${c.state}</strong><p>${c.text}</p></article>`; }).join('')}<article class="connection-item"><h4>Case evidence</h4><strong>Saved with the case</strong><p>${agent.stage === 'comparison' ? 'Upload a supplier offer inside the Commercial Intelligence workspace.' : 'Uses the relevant requirements, documents and sources already saved in the case.'}</p></article></div><div class="connection-foot"><span>${error ? e(error) : `Setup checked · ${e(savedTime(healthAt))} UAE time · not a connectivity test`}</span><button type="button" class="inline-link" data-badge-settings>Open connection settings →</button><button type="button" class="inline-link" id="badge-status-refresh" data-badge-refresh>Refresh status</button></div>`;
  }
  if (detail.kind === 'work') body = `<div class="work-list">${unavailable ? '<p class="work-empty">Assignments could not be loaded. Retry loading saved cases before relying on this view.</p>' : agent.assignments.length ? agent.assignments.map(({ item, step }) => `<button type="button" class="work-row" ${item.data_label === 'development_fixture' ? `data-desk-case="${e(item.id)}"` : `data-case="${e(item.id)}" data-view="agent-${agent.stage}"`}><span>${e(currentTitle(item))}<br><small>${e(step.detail || 'Recorded assignment')}</small></span><small>${e(label(step.status))}<br>${e(savedTime(step.updated_at || item.updated_at))}</small></button>`).join('') : '<p class="work-empty">No recorded assignment. Open the workspace to start a focused task.</p>'}</div><p class="badge-note">${agent.assignments.some(({item}) => item.data_label === 'development_fixture') ? 'Illustrative scenario assignments. ' : ''}Dates are the last saved update, in UAE time. A saved state does not mean the agent is currently running.</p>`;
  return `<header class="detail-head"><div><span class="detail-kicker">${e(agent.name)}</span><h3 id="badge-details-heading" tabindex="-1">${subject}</h3></div><button type="button" id="badge-details-close" data-close-agent-info aria-label="Close agent details">Close ×</button></header>${body}`;
}

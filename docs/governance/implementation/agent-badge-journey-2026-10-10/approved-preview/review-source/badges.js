import { escapeHtml as e } from '/src/comparisons/table.js';
import { agentAvatar } from '/src/agents/personas.js?v=20261010-role-labels';
import { currentTitle, label } from '/src/cases/presentation.js';
import { AUTHORITY_ACTIONS } from '/src/cases/authority.js';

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
    search: { title: 'Web search', short: 'Web', state: setup(health.search?.configured), tone: health.search?.configured === true ? 'connected' : 'limited', text: health.search?.configured === true ? 'A search adapter is configured. Each run still needs its approved goal, limits and permitted sources.' : health.search?.configured === false ? 'Live web discovery cannot start until a permitted search service is set up and enabled.' : 'Search setup could not be checked. Open connection settings to inspect it.' },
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

export function renderAgentBadge(agent,{preferences={},health={},selected=false,unavailable=false,detail=null}={},job=''){
 const connections=badgeConnections(health), work=badgeWork(agent,unavailable);
 const info=kind=>`data-agent-info="${kind}" data-info-agent="${agent.stage}" aria-controls="command-agent-details" aria-expanded="${detail?.stage===agent.stage&&detail.kind===kind}"`;
 const open=`data-desk-agent="${agent.stage}" aria-controls="command-agent-panel" aria-expanded="${selected}"`;
 const stamp=agent.current?.step.updated_at||agent.current?.item.updated_at, date=new Date(stamp);
 const saved=stamp&&!Number.isNaN(date.valueOf())?date.toLocaleString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'}):'—';
 const savedTitle=saved==='—'?'Update time not recorded':`Last saved ${date.toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'})} UAE time`;
 return `<article class="staff-badge${work.working?' is-working':''}" data-agent-stage="${agent.stage}" data-work-state="${work.label}" data-mode="${work.modeLabel}">
  <div class="compact-portrait"><span class="compact-id" aria-label="Specialist ${stages.indexOf(agent.stage)+1}"><i aria-hidden="true"></i><b>${String(stages.indexOf(agent.stage)+1).padStart(2,'0')}</b></span><button type="button" class="edit-avatar" data-agent-persona="${agent.stage}" aria-haspopup="dialog" aria-controls="agent-persona-dialog" aria-label="Edit ${e(agent.name)} avatar" title="Change avatar"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="m3 10 7-7 3 3-7 7-4 1zM9 4l3 3"/></svg></button><div class="compact-face">${agentAvatar(agent.stage,preferences,'compact-photo')}</div></div>
  <div class="compact-body"><h2 class="compact-title" title="${e(job)}">${e(agent.name)}</h2>
   <button type="button" class="badge-work" ${info('work')} title="${e(work.task)}" aria-label="Inspect ${e(agent.name)} work: ${e(work.label)}. ${e(work.task)}"><span class="compact-status"><strong><i aria-hidden="true"></i>${work.label}</strong><time title="${e(savedTitle)}" aria-label="${e(savedTitle)}">${saved}</time></span><span class="compact-task">${e(work.task)}</span></button>
   <button type="button" class="badge-autonomy" ${info('autonomy')} title="Prepare / permitted routine work / commercial commitments. Commitments stay with you." aria-label="${e(agent.name)} autonomy for the current case: ${work.modeLabel}. Commercial commitments stay with you. Inspect working limits."><span>Autonomy</span><span class="autonomy-dots" aria-hidden="true">${[1,2,3].map(i=>`<i class="${work.mode!==null&&work.mode>=i?'on':''}"></i>`).join('')}</span><strong>${work.modeLabel} <span aria-hidden="true">›</span></strong></button>
   <div class="badge-tools" aria-label="${e(agent.name)} connections">${tools[agent.stage].map(key=>{const c=connections[key];return `<button type="button" ${info('connections')} data-connection="${key}" title="${e(c.title)}: ${e(c.state)}" aria-label="${e(c.title)}: ${e(c.state)}"><i class="${c.tone}" aria-hidden="true"></i>${c.short}${c.state!=='Configured'?`<small>${c.state==='Test only'?'test':c.state==='Not set up'?'not set':'unknown'}</small>`:''}</button>`;}).join('')}<span class="compact-count" title="Recorded assignments">${unavailable?'—':agent.assignments.length} ${agent.assignments.length===1?'case':'cases'}</span></div>
   <button type="button" class="badge-launch" ${open}><span data-workspace-label>${selected?'Workspace open':'Open workspace'}</span><span aria-hidden="true">${selected?'↓':'↗'}</span></button>
  </div>
 </article>`;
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
  let permissions = '<p class="muted">Choose a case to inspect its saved permissions. An agent does not have one global permission level.</p>';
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
  return `<div class="detail-columns"><div class="detail-copy"><p>${scope.can}</p><div class="callout">${scope.buyer}</div><p class="muted">Autonomy means permitted actions within a saved case. This screen explains the current limits; it does not grant new permission. The three dots show preparation, permitted routine work and commercial commitments. The commitment dot stays empty because those decisions remain yours.</p></div><div class="detail-copy"><div class="case-context-label"><label for="badge-authority-case">Inspect a case</label><select id="badge-authority-case"><option value="">Choose a saved case</option>${cases.map(c => `<option value="${e(c.id)}" ${c.id === caseId ? 'selected' : ''}>${e(currentTitle(c))}${c.status === 'stopped' ? ' · stopped' : ''}</option>`).join('')}</select></div><div class="permission-lines">${permissions}</div>${item ? `<button type="button" class="inline-link" data-badge-authority="${e(item.id)}">Review existing case controls →</button>` : ''}</div></div>`;
}

export function renderAgentBadgeDetails(detail, { agents = [], cases = [], health = {}, healthAt = null, error = null, unavailable = false } = {}) {
  const agent = agents.find(a => a.stage === detail?.stage);
  if (!agent || !['autonomy', 'connections', 'work'].includes(detail.kind)) return '';
  const subject = { autonomy: 'Working limits', connections: 'Connections', work: 'Recorded work' }[detail.kind];
  let body;
  if (detail.kind === 'autonomy') body = authorityContent(agent.stage, cases, detail.caseId);
  if (detail.kind === 'connections') {
    const connections = badgeConnections(health);
    body = `<div class="connection-list">${tools[agent.stage].map(key => { const c = connections[key]; return `<article class="connection-item"><h4>${c.title}</h4><strong>${c.state}</strong><p>${c.text}</p></article>`; }).join('')}<article class="connection-item"><h4>Case evidence</h4><strong>Saved with the case</strong><p>${agent.stage === 'comparison' ? 'Upload a supplier offer inside the Commercial Intelligence workspace.' : 'Uses the relevant requirements, documents and sources already saved in the case.'}</p></article></div><div class="connection-foot"><span>${error ? e(error) : `Setup snapshot · ${e(savedTime(healthAt))} UAE time · not a connectivity test`}</span><button type="button" class="inline-link" data-badge-settings>Open connection settings →</button><button type="button" class="inline-link" id="badge-status-refresh" data-badge-refresh>Refresh status</button></div>`;
  }
  if (detail.kind === 'work') body = `<div class="work-list">${unavailable ? '<p class="work-empty">Assignments could not be loaded. Retry loading saved cases before relying on this view.</p>' : agent.assignments.length ? agent.assignments.map(({ item, step }) => `<button type="button" class="work-row" ${item.data_label === 'development_fixture' ? `data-desk-case="${e(item.id)}"` : `data-case="${e(item.id)}" data-view="agent-${agent.stage}"`}><span>${e(currentTitle(item))}<br><small>${e(step.detail || 'Recorded assignment')}</small></span><small>${e(label(step.status))}<br>${e(savedTime(step.updated_at || item.updated_at))}</small></button>`).join('') : '<p class="work-empty">No recorded assignment. Open the workspace to start a focused task.</p>'}</div><p class="badge-note">${agent.assignments.some(({item}) => item.data_label === 'development_fixture') ? 'Illustrative scenario assignments. ' : ''}Dates are the last saved update, in UAE time. A saved state does not mean the agent is currently running.</p>`;
  return `<header class="detail-head"><div><span class="detail-kicker">${e(agent.name)}</span><h3 id="badge-details-heading" tabindex="-1">${subject}</h3></div><button type="button" id="badge-details-close" data-close-agent-info aria-label="Close agent details">Close ×</button></header>${body}`;
}

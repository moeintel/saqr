import {escapeHtml as e} from '/src/comparisons/table.js';
import {agentAvatar} from '/src/agents/personas.js';
import {badgeConnections} from '/src/agents/badges.js';
const tools={brief:['model'],research:['model','search'],qualification:['model'],outreach:['model','mailbox'],comparison:['model']};
const stages=['brief','research','qualification','outreach','comparison'];
const routineActions={outreach:['draft_rfq','sandbox_send','clarify_terms','follow_up','request_revision'],comparison:['compare_offers']};
const attention=new Set(['needs_buyer','needs_detail','blocked','incomplete']);
export function compactWork(agent,unavailable=false,now=Date.now()){
 const current=agent.current, status=current?.step.status, execution=current?.item.execution;
 const stopped=status==='stopped'||current?.item.status==='stopped';
 const simulation=current?.item.data_label==='development_fixture';
 const fresh=simulation||Date.parse(execution?.lease_until)>now;
 const working=!unavailable&&!stopped&&status==='running'&&execution?.case_processing===true&&execution?.confirmed_executing_role===agent.name&&fresh;
 const needsYou=!unavailable&&!stopped&&attention.has(status);
 const waiting=!unavailable&&!stopped&&status==='waiting';
 const known=Boolean(current?.item.active_authority_version&&current?.item.mandate);
 const routine=known&&(working||(routineActions[agent.stage]||[]).some(action=>current.item.mandate.allowed_actions?.includes(action)));
 const mode=stopped?0:unavailable||!known?null:routine?2:1;
 return {working,mode,modeLabel:stopped?'Paused':mode===null?'By case':routine?'Case limits':'Assist',tone:needsYou?'attention':working?'working':'quiet',label:unavailable?'Unavailable':stopped?'Stopped':working?'Working':needsYou?'Needs you':waiting?'Waiting':status==='queued'?'Queued':status==='running'?'Saved state':current?'Saved':'Ready',task:unavailable?'Saved work could not be loaded.':current?.step.detail||'Open a workspace to start.'};
}
export function renderCompactBadge(agent,{preferences={},health={},selected=false,unavailable=false,detail=null}={},job=''){
 const connections=badgeConnections(health), work=compactWork(agent,unavailable);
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

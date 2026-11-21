import test from 'node:test';
import assert from 'node:assert/strict';
import { badgeConnections, badgeConnectionSummary, badgeAvatarTheme, badgeMetrics, renderAgentContext, badgeCaseKey, badgeWork, renderAgentBadge, renderAgentBadgeDetails, renderBadgeMetricsPopout, renderBadgeAutonomyPopout, renderBadgeAuthorityEditor, renderBadgeConnectionsPopout, agentDisplayNumber } from '../src/agents/badges.js';
import { agentPortfolio, renderSourcingDesk } from '../src/cases/desk.js';
import { PERSONAS } from '../src/agents/personas.js';

const cases = [{
  id: 'saved-case', title: 'Photography <brief>', status: 'active', category: 'marketing-media',
  jurisdiction: 'Abu Dhabi, UAE', updated_at: '2026-10-10T08:30:00Z',
  active_authority_version: 3, mandate: { allowed_actions: ['draft_rfq', 'follow_up'], allowed_recipients: ['Supplier <A>'], max_follow_ups: 2, max_negotiation_rounds: 0 },
  agent_activity: { outreach: { status: 'running', detail: 'Saved outbound work' } },
}];
const context = (records = cases) => ({ cases: records, agents: agentPortfolio(records) });

test('Lead commands reuse case entry and saved work without granting execution',()=>{
 const agents=agentPortfolio(cases),lead=renderAgentBadge(agents.find(a=>a.stage==='brief'));
 assert.match(lead,/Brief · Strategy · Coordination/);
 assert.equal((lead.match(/class="lead-command"/g)||[]).length,2);
 assert.match(lead,/data-agent-new="brief" aria-label="Start a case with the Lead" aria-describedby="lead-new-hint"/);
 assert.match(lead,/data-agent-existing="brief" aria-label="Review work with the Lead" aria-describedby="lead-review-hint"/);
 assert.match(lead,/Delegation is reviewed separately/);
 assert.doesNotMatch(lead,/data-action="(?:start|delegate|run|send)"/);
 for(const agent of agents.filter(a=>a.stage!=='brief'))assert.doesNotMatch(renderAgentBadge(agent),/lead-command/);
});

test('badge setup signals distinguish configured, not configured and unknown; sandbox is never live', () => {
  assert.equal(badgeConnections().model.state, 'Status unavailable');
  assert.equal(badgeConnections({model_configured:false}).model.state, 'Not set up');
  const configured = badgeConnections({model_configured:true, search:{configured:true}, mailbox:'sandbox', external_actions:'disabled'});
  assert.equal(configured.model.state, 'Provider set up');
  assert.equal(configured.model.tone, 'limited');
  assert.equal(configured.search.state, 'Configured');
  assert.equal(configured.mailbox.state, 'Test only');
  assert.match(configured.mailbox.text, /cannot send to real suppliers/);
  assert.equal(badgeConnections({mailbox:'unrecognized'}).mailbox.state, 'Status unavailable');
});

test('Command badges show role-relevant tools and direct avatar access without nested button cards', () => {
  const html = renderSourcingDesk(cases, { health:{model_configured:true, search:{configured:false}, mailbox:'sandbox'} });
  assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length, 4);
  assert.equal((html.match(/class="avatar-edit-icon"/g)||[]).length, 4);
  assert.equal((html.match(/class="connection-plug"/g)||[]).length, 4);
  assert.equal((html.match(/class="badge-metrics"/g)||[]).length, 4);
  assert.match(html,/Web search: Not set up/);
  assert.match(html,/Supplier email: Test only/);
  assert.match(html, /<article class="staff-badge"/);
  assert.doesNotMatch(html, /<button class="command-agent"/);
  assert.match(html, /Last recorded stage/);
  assert.match(html, /aria-label="Change Supplier Intelligence avatar"/);
});

test('Command presents one set of four specialists before the map in visual and keyboard order', () => {
  for (const view of [{}, {mode:'scenario'}, {loadError:'Saved cases unavailable'}, ...['brief','research','qualification','outreach','comparison'].map(agent => ({agent,mode:'recorded'}))]) {
    const html = renderSourcingDesk(cases, view);
    assert.doesNotMatch(html,/<header class="command-welcome">/);
    const specialists = html.indexOf('<section class="command-specialists"');
    const dashboard = html.indexOf('<div class="command-dashboard">');
    assert.ok(specialists >= 0 && specialists < dashboard);
    assert.equal((html.match(/<section class="command-specialists"/g)||[]).length, 1);
    const aboveMap = html.slice(specialists, dashboard);
    assert.equal((aboveMap.match(/class="staff-badge(?: is-working)?"/g)||[]).length, 4);
    for (const stage of ['brief','research','comparison','outreach']) {
      assert.equal((aboveMap.match(new RegExp(`class="badge-launch"[^>]*data-desk-agent="${stage}"`, 'g'))||[]).length, 1);
    }
    if (view.agent) {
      assert.match(aboveMap, new RegExp(`data-focus-agent="${view.agent}"`));
      assert.match(aboveMap, /class="command-workspace-heading"/);assert.doesNotMatch(aboveMap,/aria-label="Return to Command"/);
    }
    assert.match(aboveMap, /class="command-map-heading"[\s\S]*data-action="expand-map"/);
    assert.match(html.slice(0,specialists), /data-action="all-cases"/);
  }
  const firstVisit = renderSourcingDesk([]);
  assert.match(firstVisit, /No saved cases yet/);
  assert.match(firstVisit, /data-agent-new="brief"/);
  assert.match(firstVisit, /Buyer actions/);
  assert.doesNotMatch(firstVisit, /command-overview-hero/);
});

test('opening one workspace selects exactly its badge without changing figures, authority or actions', () => {
  const agents=agentPortfolio(cases);
  for(const selected of agents) {
    const html=agents.map(agent=>renderAgentBadge(agent,{selected:agent.stage===selected.stage,record:cases[0]})).join('');
    assert.equal((html.match(/class="badge-launch"[^>]*aria-current="true"/g)||[]).length,1);
    const chosen=renderAgentBadge(selected,{selected:true,record:cases[0]});
    const closed=renderAgentBadge(selected,{selected:false,record:cases[0]});
    const stableIds=html=>html.replace(/saqr-family-\d+/g,'saqr-family-ID');
    assert.equal(stableIds(chosen.replace('aria-current="true"','aria-current="false"').replace('aria-label="Current','aria-label="Open')),stableIds(closed));
    for(const selector of ['badge-metrics','badge-work','badge-autonomy','connection-plug','avatar-edit-icon']) assert.equal((html.match(new RegExp(`class="${selector}"`,'g'))||[]).length,4);
    assert.match(chosen,new RegExp(`class="badge-launch"[^>]*aria-label="Current ${selected.name.replace('&','&amp;')} workspace"`));
    assert.doesNotMatch(chosen,/<article[^>]*(?:role="button"|tabindex=)/,'the badge keeps a single native workspace button and independent controls');
  }
});

test('autonomy reads the selected case version, action permissions, recipient scope and limits', () => {
  const html = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context());
  assert.match(html, /Version 3/);
  assert.match(html, /Follow up with suppliers<\/span><strong>In case permission/);
  assert.match(html, /Ask for a revised offer<\/span><strong>Not permitted/);
  assert.match(html, /2 \/ 0 per supplier/);
  assert.match(html, /Only: Supplier &lt;A&gt;/);
  assert.match(html, /does not change it/);
  assert.doesNotMatch(html, /type="checkbox"|type="range"/);
});

test('badge autonomy shows only dots and opens an independently named working-limit popout', () => {
  for(const agent of agentPortfolio(cases)) {
    const html=renderAgentBadge(agent);
    const control=html.match(/<button[^>]*class="badge-autonomy"[\s\S]*?<\/button>/)[0];
    assert.match(control,/data-badge-popout="autonomy"/);
    assert.match(control,new RegExp(`data-info-agent="${agent.stage}"`));
    assert.doesNotMatch(control,/popovertarget=/);
    assert.match(control,/aria-controls="agent-badge-popout" aria-haspopup="dialog" aria-expanded="false"/);
    assert.match(control,/autonomy level:/);
    assert.equal((control.match(/<i class=/g)||[]).length,3);
    assert.doesNotMatch(control,/<strong>|data-agent-info=/);
  }
});

test('working-limit popout keeps case permission in its compact flat header', () => {
  const agent=agentPortfolio(cases).find(a=>a.stage==='outreach');
  const html=renderBadgeAutonomyPopout(agent);
  assert.match(html,/Within limits/);
  assert.match(html,/Commercial commitments remain yours/);
  assert.doesNotMatch(html,/<details|<summary/);
  assert.doesNotMatch(html,/data-badge-authority=|data-case=|href=/);
  assert.match(html,/<select data-badge-authority-case/);
  assert.equal(renderBadgeAutonomyPopout(null),'');
});

test('working-limit popout keeps paused, unset, unavailable and illustrative limits distinct', () => {
  const paused=agentPortfolio([{...cases[0],status:'stopped'}]).find(a=>a.stage==='outreach');
  const html=renderBadgeAutonomyPopout(paused);
  assert.match(html,/Paused/);
  assert.match(renderBadgeAuthorityEditor({...cases[0],status:'stopped'}),/Stopped · changes disabled/);
  assert.doesNotMatch(html,/class="on"/);
  assert.match(renderBadgeAutonomyPopout(agentPortfolio([])[0]),/Set per case/);
  const unavailable=renderBadgeAutonomyPopout(paused,{unavailable:true});
  assert.match(unavailable,/Saved limits could not be loaded/);
  assert.doesNotMatch(unavailable,/data-badge-authority=/);
  const fixture=agentPortfolio([{...cases[0],data_label:'development_fixture'}]).find(a=>a.stage==='outreach');
  assert.doesNotMatch(renderBadgeAutonomyPopout(fixture),/data-badge-authority=/);
});

test('agent identity stays role-based for custom portraits, role symbols and every inspector', () => {
  const agents = agentPortfolio(cases);
  for (const selection of ['gen-7', 'role']) {
    const preferences = {agent_personas:Object.fromEntries(agents.map(agent => [agent.stage,selection]))};
    const html = renderSourcingDesk(cases, {preferences});
    const captions = html.replace(/<[^>]*>/g, ' ');
    for (const persona of PERSONAS) assert.doesNotMatch(captions, new RegExp(`\\b${persona.name}\\b`));
    for (const agent of agents) {
      assert.ok(html.includes(`aria-label="Change ${agent.name.replaceAll('&','&amp;')} avatar"`));
      for (const [kind,heading] of [['work','Recorded work'],['connections','Connections'],['autonomy','What this agent can do']]) {
        const detail = renderAgentBadgeDetails({kind,stage:agent.stage}, {...context(),preferences});
        assert.ok(detail.includes(`id="badge-details-heading" tabindex="-1">${heading}</h3>`));
        for (const persona of PERSONAS) assert.doesNotMatch(detail.replace(/<[^>]*>/g, ' '), new RegExp(`\\b${persona.name}\\b`));
      }
    }
  }
});

test('stopped and unknown case permissions do not become effective authority', () => {
  const stopped = [{...cases[0],status:'stopped'}];
  const html = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context(stopped));
  assert.match(html, /Stopped — no new actions/);
  assert.match(html, /Follow up with suppliers<\/span><strong>Paused/);
  assert.doesNotMatch(html, /In case permission/);
  const missing = [{...cases[0],mandate:undefined,active_authority_version:undefined}];
  const unknown = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context(missing));
  assert.match(unknown, /Saved permissions are unavailable/);
  assert.match(unknown, /Version not recorded/);
  assert.doesNotMatch(unknown, /In case permission/);
});

test('connection inspector reports failed status and keeps configured search wording honest', () => {
  const error = renderAgentBadgeDetails({kind:'connections',stage:'research'}, {...context(),error:'Access unavailable'});
  assert.match(error, /Status unavailable/);
  assert.match(error, /Access unavailable/);
  assert.doesNotMatch(error, /Live web discovery cannot start/);
  const configured = renderAgentBadgeDetails({kind:'connections',stage:'research'}, {...context(),health:{search:{configured:true}}});
  assert.match(configured, /A search service is set up/);
  assert.doesNotMatch(configured, /Live web discovery cannot start/);
  assert.match(configured, /not a connectivity test/);
});

test('recorded work uses saved timestamps, escapes case content and links to the existing agent workspace', () => {
  const html = renderAgentBadgeDetails({kind:'work',stage:'outreach'}, context());
  assert.match(html, /Photography &lt;brief&gt;/);
  assert.match(html, /data-case="saved-case" data-view="agent-outreach"/);
  assert.match(html, /12:30/);
  assert.match(html, /does not mean the agent is currently running/);
  assert.match(renderAgentBadgeDetails({kind:'work',stage:'outreach'}, {...context(),unavailable:true}), /Assignments could not be loaded/);
  assert.equal(renderAgentBadgeDetails({kind:'invalid',stage:'research'}, context()), '');
});

const workNow = Date.parse('2026-10-10T10:30:00Z');
function workExample(stage = 'research', status = 'running') {
  const name = {brief:'Sourcing Lead',research:'Supplier Intelligence',comparison:'Commercial Intelligence'}[stage];
  const item = {status:'active',updated_at:'2026-10-10T10:30:00Z',active_authority_version:1,
    mandate:{allowed_actions:stage==='comparison'?['compare_offers']:[]},
    execution:{case_processing:true,confirmed_executing_role:name,lease_until:'2026-10-10T10:31:00Z'}};
  const current = {item,step:{status,detail:'Checking saved sources.'}};
  return {stage,name,current,assignments:[current]};
}
test('working badge requires a matching role and unexpired execution lease',()=>{
  const agent=workExample();
  assert.equal(badgeWork(agent,false,workNow).working,true);
  agent.current.item.execution.confirmed_executing_role=null;
  assert.equal(badgeWork(agent,false,workNow).working,false);
  agent.current.item.execution.confirmed_executing_role=agent.name;
  agent.current.item.execution.lease_until='2026-10-10T10:29:00Z';
  assert.equal(badgeWork(agent,false,workNow).working,false);
  assert.equal(badgeWork(agent,false,workNow).label,'Saved state');
  delete agent.current.item.execution.lease_until;
  assert.equal(badgeWork(agent,false,workNow).working,false);
  agent.current.item.data_label='development_fixture';
  assert.equal(badgeWork(agent,false,workNow).working,true);
});
test('waiting, saved, human decisions, stopped and unavailable cards never claim execution',()=>{
  for(const status of ['waiting','needs_buyer','needs_detail','blocked','answer_ready','stopped'])
    assert.equal(badgeWork(workExample('research',status),false,workNow).working,false);
  assert.equal(badgeWork(workExample(),true,workNow).working,false);
  const agent=workExample();agent.current.item.status='stopped';
  assert.equal(badgeWork(agent,false,workNow).working,false);
  assert.equal(badgeWork(agent,false,workNow).mode,0);
});
test('scope dots remain separate from work state and never include commercial commitments',()=>{
  for(const status of ['waiting','needs_buyer','answer_ready']){
    const agent=workExample('comparison',status);
    assert.equal(badgeWork(agent,false,workNow).mode,2);
    const html=renderAgentBadge(agent);
    assert.equal((html.match(/<i class="on"><\/i>/g)||[]).length,2);
    assert.match(html,/Commercial commitments stay with you/);
  }
  const agent=workExample('comparison','needs_buyer');agent.current.item.mandate.allowed_actions=[];
  assert.equal(badgeWork(agent,false,workNow).mode,1);
  delete agent.current.item.mandate;assert.equal(badgeWork(agent,false,workNow).mode,null);
  assert.equal(badgeWork(workExample('brief'),false,workNow).mode,1,'brief preparation is not routine supplier work');
});
test('printed cards have one workspace action, ordered identity and escaped current work',()=>{
  const agent=workExample('comparison','needs_buyer');agent.current.step.detail='Check <offer> & terms';
  const html=renderAgentBadge(agent,{},'Compare costs');
  assert.equal((html.match(/data-desk-agent=/g)||[]).length,1);
  assert.match(html,/<b>04<\/b>/);
  assert.match(html,/title="Compare costs"/);
  assert.match(html,/Check &lt;offer&gt; &amp; terms/);
  assert.match(renderAgentContext(agent),/Saved 10 Oct, 14:30 UAE/);
  assert.doesNotMatch(html,/compact-task|badge-footer|<time/);
  assert.doesNotMatch(html,/>SAQR<|class="badge-job"|<offer>/);
});

test('figures use current saved records, exclude failed reads, duplicates, revisions and stale checks',()=>{
 const item={current_requirements:[{},{}],open_question_count:1,supplier_count:3,
  research:{is_stale:false,actions:[
   {kind:'read',status:'completed',result:{sources:[{url:'https://a.example/page'}]}},
   {kind:'read',status:'completed',result:{sources:[{url:'https://a.example/page'}]}},
   {kind:'read',status:'failed',result:{sources:[{url:'https://a.example/failed'}]}},
   {kind:'search',status:'completed',result:{sources:[{url:'https://a.example/excerpt'}]}}]},
  qualifications:[{supplier_id:'a',is_stale:false,gates:[{status:'pass'}]},{supplier_id:'b',is_stale:false,gates:[{status:'unknown'},{status:'fail'}]},{supplier_id:'c',is_stale:true,gates:[{status:'pass'}]}],
  messages:[{direction:'outbound',status:'draft'},{direction:'outbound',status:'sent'},{direction:'inbound',status:'needs_review'}],
  quotations:[{supplier_id:'a',revision:1},{supplier_id:'a',revision:2},{supplier_id:'b',revision:1}],
  conditions:[{status:'pass'},{status:'unknown'},{status:'fail'}]};
 const values=stage=>badgeMetrics(stage,item).map(m=>m.value);
 assert.deepEqual(values('brief'),[2,1]);assert.deepEqual(values('research'),[3,1]);
 assert.deepEqual(values('qualification'),[2,1]);assert.deepEqual(values('outreach'),[1,1]);
 assert.deepEqual(values('comparison'),[2,null],'stale checks cannot support current condition counts');
 item.qualifications.pop();assert.deepEqual(values('comparison'),[2,2]);
 item.research.is_stale=true;assert.deepEqual(values('research'),[3,null]);
 assert.deepEqual(badgeMetrics('research',{supplier_count:0,research:null}).map(m=>m.value),[0,0]);
 assert.deepEqual(badgeMetrics('brief',item,true).map(m=>m.value),[null,null]);
});
test('unassigned agents have zero figures while failed loads and incomplete assigned records stay unknown',()=>{
 for(const stage of ['brief','research','qualification','outreach','comparison']){
  for(const item of [undefined,null])assert.deepEqual(badgeMetrics(stage,item).map(m=>m.value),[0,0]);
  assert.deepEqual(badgeMetrics(stage,undefined,true).map(m=>m.value),[null,null]);
  assert.deepEqual(badgeMetrics(stage,{id:'assigned-but-incomplete'}).map(m=>m.value),[null,null]);
 }
 const agent=agentPortfolio([]).find(a=>a.stage==='outreach');
 const badge=renderAgentBadge(agent),details=renderBadgeMetricsPopout(agent);
 assert.match(badge,/figures: 0 drafts, 0 to review/);
 assert.match(details,/<strong>0<\/strong><span>drafts/);
 assert.match(details,/No recorded assignment/);
 const failed=renderAgentBadge(agent,{unavailable:true});
 assert.match(failed,/figures: — drafts, — to review/);
});
test('avatar colour follows selection without affecting case-specific authority',()=>{
 assert.equal(badgeAvatarTheme('research',{agent_personas:{research:'gen-10'}}),'oxblood');
 assert.equal(badgeAvatarTheme('research',{agent_personas:{research:'gen-14'}}),'copper');
 assert.equal(badgeAvatarTheme('research',{agent_personas:{research:'role'}}),'role');
 const agent=workExample('comparison','needs_buyer');
 for(const selection of PERSONAS.map(p=>p.id)){
  const html=renderAgentBadge(agent,{preferences:{agent_personas:{comparison:selection}}});
  assert.match(html,/autonomy level:/);assert.match(html,/Within limits/);
  assert.equal((html.match(/<i class="on"><\/i>/g)||[]).length,2);
 }
});
test('grouped connections retain setup uncertainty and test-only mailbox after refresh',()=>{
 assert.match(badgeConnectionSummary('research').title,/Status unavailable/);
 assert.match(badgeConnectionSummary('research',{model_configured:true,search:{configured:false}}).title,/Not set up/);
 const mailbox=badgeConnectionSummary('outreach',{model_configured:true,mailbox:'sandbox'});
 assert.match(mailbox.html,/connection-plug/);assert.doesNotMatch(mailbox.html.replace(/<[^>]*>/g,''),/\d|test|unknown/);
 assert.match(mailbox.title,/Test only/);assert.match(mailbox.title,/not a live connectivity test/);
});
test('each saved state has its own cue without granting execution or commitments',()=>{
 for(const [status,cue] of [['waiting','clock-hand'],['answer_ready','saved-check'],['stopped','pause-bars'],['needs_buyer','state-mark']]){
  const agent=workExample('research',status),html=renderAgentBadge(agent);
  assert.match(html,new RegExp(cue));assert.doesNotMatch(html,/staff-badge is-working/);
 }
 const current=workExample('research','needs_buyer');
 const html=renderBadgeMetricsPopout(current);
 assert.match(html,/>Figures<\/h3>/);assert.match(html,/missing or outdated/);
 const item={id:'one',updated_at:'old',context_fingerprint:'a',agent_activity:{research:{updated_at:'first'}}};
 assert.notEqual(badgeCaseKey(item),badgeCaseKey({...item,agent_activity:{research:{updated_at:'second'}}}));
 assert.notEqual(badgeCaseKey(item),badgeCaseKey({...item,context_fingerprint:'changed'}));
});

test('all five figure controls use the anchored panel and retire the full workspace inspector',()=>{
 for(const agent of agentPortfolio(cases)){
  const badge=renderAgentBadge(agent),panel=renderBadgeMetricsPopout(agent);
  assert.match(badge,/class="badge-metrics"[^>]*data-badge-popout="metrics"[^>]*aria-controls="agent-badge-popout"[^>]*aria-haspopup="dialog"/);
  assert.doesNotMatch(badge,/data-agent-info="metrics"/);
  assert.equal(renderAgentBadgeDetails({kind:'metrics',stage:agent.stage},{agents:[agent]}),'');
  assert.equal((panel.match(/<li>/g)||[]).length,2);
  assert.match(panel,/tabindex="0" aria-label=/);assert.match(panel,/data-close-badge-popout/);
  assert.doesNotMatch(panel,/<form|data-desk-agent|data-case=|data-agent-info/);
 }
 const agent=agentPortfolio(cases).find(a=>a.stage==='outreach');
 assert.match(renderBadgeMetricsPopout(agent),/Photography &lt;brief&gt;/);
 assert.match(renderBadgeMetricsPopout(agent,{unavailable:true}),/<strong>—<\/strong>/);
});

test('attention, stopped, ready and saved symbols expose distinct editable parts without changing work state',()=>{
 const examples=[
  [workExample('research','needs_buyer'),'Needs you','status-bell','status-bell-dot'],
  [workExample('research','stopped'),'Stopped','status-stop-bars','status-stop-halo'],
  [{...workExample('research'),current:null,assignments:[]},'Ready','status-ready-track','status-ready-arcs'],
  [workExample('research','answer_ready'),'Saved','status-save-check','pathLength="1"']
 ];
 for(const [agent,label,...parts] of examples){
  const html=renderAgentBadge(agent),status=html.match(/<strong class="work-label">([\s\S]*?)<\/strong>/)?.[1];
  assert.equal(badgeWork(agent,false,workNow).label,label);
  assert.match(html,new RegExp(`data-work-state="${label}"`));
  assert.match(status,/class="status-drawing"[^>]*aria-hidden="true"/);
  for(const part of parts)assert.ok(status.includes(part),`${label} includes ${part}`);
  assert.match(status,new RegExp(`<span>${label}</span>`));
  assert.doesNotMatch(html,/staff-badge is-working/);
 }
});

test('below-chat context identifies saved work, keeps uncertainty and uses existing inspectors',()=>{
 const agent=workExample('research','needs_buyer');
 agent.current.item.id='saved';agent.current.item.title='Photography <request>';
 const html=renderAgentContext(agent,{health:{model_configured:true,search:{configured:false}}});
 assert.match(html,/Photography &lt;request&gt;/);
 assert.match(html,/latest saved case/);assert.match(html,/Prepare only/);
 assert.match(html,/Web <span class="connection-state limited">not set up/);
 assert.match(html,/data-info-case="saved"/);
 assert.match(html,/data-case="saved" data-view="agent-research"/);for(const kind of ['autonomy','connections'])assert.match(html,new RegExp(`data-badge-popout="${kind}"`));assert.doesNotMatch(html,/data-agent-info=/);
 assert.doesNotMatch(html,/L[012] ·|type="checkbox"|data-badge-authority/);
 const unknown=renderAgentContext({...agent,current:null,assignments:[]});
 assert.match(unknown,/No saved task yet/);assert.match(unknown,/Set per case/);
 const failed=renderAgentContext(agent,{unavailable:true});
 assert.match(failed,/Saved work unavailable/);assert.doesNotMatch(failed,/Photography &lt;request&gt;/);
 const email=renderAgentContext({...agent,stage:'outreach'},{health:{mailbox:'sandbox'}});
 assert.match(email,/test only/);
});

test('focused research keeps a stable composer above visible saved conversations',()=>{
 const html=renderSourcingDesk(cases,{agent:'research',mode:'recorded',launchCases:cases});
 assert.match(html,/agent-conversation-lobby/);assert.match(html,/data-agent-new="research"/);
 assert.doesNotMatch(html,/agent-launch-form|<select id="agent-saved-case"/);
 const fresh=renderSourcingDesk(cases,{agent:'research',agentEntry:'new',mode:'recorded',launchCases:cases});
 assert.match(fresh,/agent-direct-form/);assert.match(fresh,/aria-label="Example requests"/);
 const inCase=renderSourcingDesk(cases,{agent:'research',mode:'recorded',agentCase:true,launchCases:cases});
 assert.match(inCase,/agent-conversation-lobby/);assert.match(inCase,/id="agent-open-case-slot"/);assert.doesNotMatch(inCase,/agent-direct-form/);
 assert.match(inCase,/data-agent-existing="research"/);
});

test('plug opens a local popout with its count and setup states, without navigation controls',()=>{
 for(const agent of agentPortfolio(cases)){
  const badge=renderAgentBadge(agent);
  const control=badge.match(/<div class="badge-tools"[\s\S]*?<\/button>/)[0];
  assert.match(control,/data-badge-popout="connections"/);
  assert.match(control,/aria-controls="agent-badge-popout" aria-haspopup="dialog"/);
  assert.doesNotMatch(control,/data-agent-info=| title=/);
  const popout=renderBadgeConnectionsPopout(agent,{health:{model_configured:true,search:{configured:false},mailbox:'sandbox'}});
  assert.match(popout,/id="badge-popout-heading"[^>]*>Connections/);
  assert.match(popout,new RegExp(`class="badge-mode-hint">${['research','outreach'].includes(agent.stage)?2:1}<`));
  assert.doesNotMatch(popout,/<details|<summary/);
  assert.match(popout,/Provider set up/);
  if(agent.stage==='research')assert.match(popout,/Not set up/);
  if(agent.stage==='outreach')assert.match(popout,/Test only/);
  assert.doesNotMatch(popout,/data-badge-settings|data-case=|data-badge-authority|href=/);
 }
 const unknown=renderBadgeConnectionsPopout(agentPortfolio([])[0],{error:'Setup <unavailable>'});
 assert.match(unknown,/Status unavailable/);assert.match(unknown,/Setup &lt;unavailable&gt;/);
 assert.equal(renderBadgeConnectionsPopout(null),'');
});

test('editable working limits reuse the existing versioned form, keeping purchase authority and advanced fields intact',()=>{
 const record={...cases[0],completion:{minimum_qualified_suppliers:2,minimum_comparable_quotes:2}};
 const html=renderBadgeAuthorityEditor(record);
 assert.match(html,/id="badge-authority-form"/);assert.match(html,/Reason for change/);
 assert.match(html,/name="allowed_action"/);assert.match(html,/name="operating_budget"/);
 assert.match(html,/Working-limit sections/);assert.match(html,/Save v4/);
 assert.doesNotMatch(html,/<details|<summary/);assert.match(html,/aria-label="About saving limits"/);
 assert.doesNotMatch(html,/name="purchase_authority"|id="authority-form"/);
 assert.match(renderBadgeAuthorityEditor(null),/Working limits are unavailable/);
 const chooser=renderBadgeAutonomyPopout(agentPortfolio(cases)[0],{cases,caseId:'saved-case'});
 assert.match(chooser,/value="saved-case" selected/);assert.match(chooser,/Photography &lt;brief&gt;/);
 assert.deepEqual(['brief','research','outreach','qualification','comparison'].map(agentDisplayNumber),[1,2,3,2,4]);
});

test('compact working limits retain all fields across four fixed sections without nested disclosure',()=>{
 const record={...cases[0],completion:{minimum_qualified_suppliers:2,minimum_comparable_quotes:2}};
 for(const [stage,active] of [['brief','limits'],['research','limits'],['qualification','limits'],['outreach','actions'],['comparison','comparison']]){
  const html=renderBadgeAuthorityEditor(record,stage);
  assert.equal((html.match(/data-badge-limit-tab=/g)||[]).length,4);
  assert.match(html,new RegExp(`data-badge-limit-tab="${active}"[^>]*aria-pressed="true"`));
  for(const field of ['allowed_action','recipient_mode','allowed_recipients','max_follow_ups','max_negotiation_rounds','minimum_qualified_suppliers','minimum_comparable_quotes','operating_budget','price_weight','tco_years','tco_components','reason'])assert.ok(html.includes(`name="${field}"`),field);
  assert.doesNotMatch(html,/<details|<summary|name="purchase_authority"/);
 }
});


test('condensed status is read-only and retains the full-board inspectors and workspace launcher',()=>{
 for(const agent of agentPortfolio(cases)){
  const html=renderAgentBadge(agent);
  const state=html.match(/<span class="badge-rail-state">([\s\S]*?)<\/span>\s*<button[^>]*class="badge-launch"/)?.[1];
  assert.ok(state,'Every condensed badge has a recorded status');
  assert.doesNotMatch(state,/<button|<a |tabindex=/);
  const work=html.match(/<strong class="work-label">([\s\S]*?)<\/strong>/)[1];
  assert.equal(state.replace(/saqr-family-\d+/g,'saqr-family-ID'),work.replace(/saqr-family-\d+/g,'saqr-family-ID'));
  for(const control of ['badge-work','badge-autonomy','connection-plug','avatar-edit-icon','badge-launch'])
   assert.equal((html.match(new RegExp(`class="${control}"`,'g'))||[]).length,1);
 }
});

test('failed, changed and uncertain native work needs attention rather than appearing saved',()=>{
 for(const status of ['failed','changed','uncertain']) {
  assert.equal(badgeWork({stage:'outreach',current:{step:{status,detail:'Retained native outcome'},item:{}}}).label,'Needs you');
 }
});

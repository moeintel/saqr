import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {AGENTS,conversationState,renderAgentLobby,renderAgentWorkLayout,renderSavedJob} from '../src/agents/workspace.js';
import {renderAgentMethod,renderAgentSetup} from '../src/agents/conversation.js';
import {renderResearch} from '../src/agents/research.js';
import {openWorkSection} from '../src/agents/working-sheet.js';
const data={id:'case',title:'Photography <brief>',description:'Two photographers',status:'active',updated_at:'2026-10-11T08:00:00Z',suppliers:[],documents:[],evidence:[],questions:[],activity:[],requirements:{requirements:[]},mandate:{allowed_actions:[]}};
test('all five agents expose visible case-backed conversation choices, escaped titles and factual counts',()=>{
 for(const agent of AGENTS){
  const cases=[{...data,conversation_activity:{[agent.stage]:{status:'succeeded',updated_at:'2026-10-11T09:00:00Z',turn_count:2}}},{...data,id:'stopped',status:'stopped',agent_activity:{[agent.stage]:{status:'stopped'}}},{...data,id:'other'},{...data,id:'scenario',data_label:'illustrative_scenario'}];
  const html=renderAgentLobby(cases,agent.stage);
  assert.match(html,/Conversations &amp; handovers/);assert.match(html,/Use an existing case/);assert.match(html,/Photography &lt;brief&gt;/);
  assert.ok(html.includes(`data-case="case" data-view="agent-${agent.stage}"`));
  assert.match(html,/<dt>conversations<\/dt><dd>1<\/dd>/);assert.match(html,/<dt>need you<\/dt><dd>0<\/dd>/);
  assert.match(html,/Open with this agent/);assert.doesNotMatch(html,/data-case="scenario"|<select|<details|agent-direct-form/);
 }
});
test('pending, interrupted, failed and stopped conversations keep different truthful states',()=>{
 const now=Date.parse('2026-10-11T09:00:00Z');
 const record={...data,conversation_activity:{brief:{status:'pending',updated_at:'2026-10-11T08:59:30Z'}}};
 assert.equal(conversationState(record,'brief',now).tone,'working');
 assert.equal(conversationState(record,'brief',now+180000).label,'Reply interrupted');
 assert.equal(conversationState({...record,status:'stopped'},'brief',now).tone,'saved');
 assert.equal(conversationState({...data,conversation_activity:{brief:{status:'failed'}}},'brief',now).label,'Reply needs attention');
 assert.equal(conversationState(data,'brief',now).started,false);
});
test('tools come before setup and technical architecture, with saved history last',()=>{
 for(const stage of ['brief','qualification','outreach','comparison']){
  const html=renderAgentWorkLayout({...data,agent_conversations:[{agent:stage,status:'succeeded',message:'Hello',reply:'Saved',created_at:data.updated_at}]},stage,'<section id="current-work">Tool</section>',{model_configured:true});
  const work=html.indexOf('id="current-work"'),setup=html.indexOf('aria-label="Agent setup and working limits"'),method=html.indexOf('Shared technical architecture'),saved=html.indexOf('id="agent-work-record"');
  assert.ok(work<setup&&setup<method&&method<saved);
  assert.match(html,/buyer-avatar/);assert.match(html,/Configure connections/);
 }
 const research=renderResearch({...data,category:'Media'},{});
 assert.ok(research.indexOf('Agent setup and working limits')<research.indexOf('Shared technical architecture'));
 assert.ok(research.indexOf('Shared technical architecture')<research.indexOf('id="research-saved-tools"'));
});
test('architecture describes current business and technical boundaries rather than inferred model power',()=>{
 assert.match(renderAgentMethod('research'),/checks access and allowance before a request/);assert.match(renderAgentMethod('research'),/not a fixed sequence of tool calls/);
 assert.match(renderAgentMethod('research'),/SQLite FTS5\/BM25/);assert.match(renderAgentMethod('research'),/HTTPX\/Trafilatura/);
 assert.match(renderAgentMethod('qualification'),/Deterministic/);assert.match(renderAgentMethod('brief'),/chat reply cannot confirm or change these requirements/);
 const setup=renderAgentSetup(data,'outreach',{model_configured:false,mailbox:'sandbox'});
 assert.match(setup,/Not set up/);assert.match(setup,/Test only/);assert.doesNotMatch(setup,/type="checkbox"|type="password"/);
});
test('local conversation filtering keeps role-specific query state and shows empty results',()=>{
 const choices=[{dataset:{conversationTitle:'Photography'},hidden:false},{dataset:{conversationTitle:'Catering'},hidden:false}];
 const group={hidden:false,querySelectorAll:()=>choices},empty={hidden:true};
 const host={querySelectorAll:s=>s==='[data-conversation-title]'?choices:[group],querySelector:()=>empty};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:()=>null},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[]});
 vm.runInContext(source+'\nthis.h={state,filterAgentConversations};',ctx);ctx.h.state.deskAgent='brief';
 ctx.h.filterAgentConversations({value:'photo',closest:()=>host});assert.equal(choices[0].hidden,false);assert.equal(choices[1].hidden,true);assert.equal(empty.hidden,true);
 ctx.h.filterAgentConversations({value:'missing',closest:()=>host});assert.equal(group.hidden,true);assert.equal(empty.hidden,false);assert.equal(ctx.h.state.agentConversationQueries.brief,'missing');
});
test('workspace shortcuts reveal their section without changing saved work or making a request',async()=>{
 const heading={setAttribute(){},focus(){this.focused=true;}};
 const target={id:'agent-method-brief',hidden:true,tagName:'DETAILS',open:false,getBoundingClientRect:()=>({top:400}),querySelector:()=>heading};
 const pane={id:'agent-work-scroll',dataset:{},scrollTop:20,querySelectorAll:selector=>selector==='[data-sheet-view]'?[target]:[],querySelector:()=>pane};
 const content={hidden:true},inspection={hidden:false,dataset:{source:'saved-source'}};
 const nodes={'agent-method-brief':target,'agent-work-content':content,'agent-inline-inspection':inspection};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],openWorkSection});
 vm.runInContext(source+'\nthis.h={state,contentClick};',ctx);ctx.h.state.current=data;
 const button={dataset:{agentSection:'agent-method-brief'},closest:()=>pane};
 await ctx.h.contentClick({target:{closest:()=>button}});
 assert.equal(target.open,true);assert.equal(content.hidden,false);assert.equal(inspection.hidden,true);assert.equal(inspection.dataset.source,undefined);assert.equal(pane.scrollTop,0);assert.equal(target.hidden,false);assert.equal(pane.dataset.sheetView,target.id);assert.equal(heading.focused,true);
 assert.equal(ctx.h.state.current,data);
 assert.equal(conversationState({...data,conversation_activity:{brief:{updated_at:'2026-10-11T08:00:00Z'}},agent_activity:{brief:{updated_at:'2026-10-11T09:00:00Z'}}},'brief').stamp,'2026-10-11T08:00:00Z');
});

test('brief proposals reveal the editor for review without confirming a new requirement version',async()=>{
 const editor={elements:{unresolved_questions:{},correction_note:{}},dataset:{}};
 const summary={textContent:''},review={open:false,querySelector:()=>summary},work={scrollTop:300},notice={textContent:''},rows={innerHTML:''};
 const nodes={'requirements-form':editor,'agent-requirements-editor':review,'agent-work-scroll':work,'brief-proposal-notice':notice,'requirement-rows':rows};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],FormData:class{get(){return 'Two photographers for five hours each';}},api:{interpretIntake:async()=>({requirements:[{label:'Crew'}],unresolved_questions:[{question:'Which date?'}]})},requirementRow:()=>'<input>',});
 vm.runInContext(source+'\nmutation=async(button,form,operation)=>operation();this.h={state,contentSubmit};',ctx);ctx.h.state.current={...data,active_requirement_version:1};
 const form={id:'agent-brief-form',dataset:{unsaved:'true'},classList:{contains:()=>false}};
 await ctx.h.contentSubmit({preventDefault(){},target:form});
 assert.equal(review.open,true);assert.equal(summary.textContent,'Review proposed requirements');assert.equal(work.scrollTop,0);assert.equal(editor.dataset.unsaved,'true');assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.current.active_requirement_version,1);
 assert.equal(editor.elements.unresolved_questions.value,'Which date?');assert.match(notice.textContent,/save to confirm/);
});

test('returning from Settings restores the agent chooser or unsent new conversation',async()=>{
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:()=>null},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS});
 vm.runInContext(source+"\ncanNavigate=()=>true;showPage=page=>state.page=page;renderDesk=()=>{};updateUrl=()=>{};focusAgentWorkspace=()=>{};this.h={state,returnToSourcing};",ctx);
 for(const entry of ['lobby','new']){
  ctx.h.state.page='settings';ctx.h.state.settingsOrigin={page:'desk',agent:'research',entry};
  ctx.h.state.agentStartDrafts.research={fields:[{value:'Unsent request'}]};
  await ctx.h.returnToSourcing();
  assert.equal(ctx.h.state.page,'desk');assert.equal(ctx.h.state.deskAgent,'research');assert.equal(ctx.h.state.agentEntry,entry);assert.equal(ctx.h.state.agentStartDrafts.research.fields[0].value,'Unsent request');
 }
});


test('setup preserves the real working limits, explicit unknowns and existing controls',()=>{
 for(const agent of AGENTS){
  const unknown=renderAgentSetup(data,agent.stage,{},'<button data-existing-control>Existing control</button>');
  assert.match(unknown,/Status unavailable/);assert.match(unknown,/data-view="authority"/);assert.match(unknown,/data-action="research-connections"/);assert.match(unknown,/data-existing-control/);
  assert.match(unknown,/Purchases, awards, payments and signatures stay with you/);
  assert.match(renderAgentSetup({...data,status:'stopped'},agent.stage,{model_configured:true}),/Work stopped/);
 }
 const actions={...data,mandate:{allowed_actions:['follow_up']}};
 assert.match(renderAgentSetup(actions,'outreach',{mailbox:'sandbox'}),/Routine actions within case limits/);
 assert.match(renderAgentSetup(actions,'brief',{}),/Prepare and review/);
 assert.match(renderAgentSetup({...actions,status:'stopped'},'outreach',{}),/No sourcing work is running/);
 assert.match(renderAgentSetup(data,'research',{model_configured:true,search:{configured:false}}),/Configured[\s\S]*Web search[\s\S]*Not set up/);
});

test('conversation rows retain factual area, time, single case action and safe text',()=>{
 for(const agent of AGENTS){
  const cases=[{...data,jurisdiction:'Abu Dhabi <area>',conversation_activity:{[agent.stage]:{status:'succeeded',updated_at:'2026-10-11T09:00:00Z'}}},{...data,id:'stopped',status:'stopped',agent_activity:{[agent.stage]:{status:'stopped'}}},{...data,id:'other'}];
  const html=renderAgentLobby(cases,agent.stage);
  assert.match(html,/Abu Dhabi &lt;area&gt;/);assert.match(html,/<time>11 Oct, 13:00<\/time>/);
  assert.equal((html.match(/class="agent-conversation-choice"/g)||[]).length,1);
  assert.equal((html.match(/data-case="/g)||[]).length,3);
  assert.match(html,/aria-label="Continue conversation: Photography &lt;brief&gt;"/);
  assert.match(html,/Use an existing case/);assert.match(html,/Area to confirm/);
  assert.doesNotMatch(html,/agent-choice-bottom|SR-014/);
 }
});

test('new inline method targets remain reachable without opening a disclosure',async()=>{
 const heading={setAttribute(){},focus(){this.focused=true;}};
 const target={id:'agent-method-brief',hidden:true,tagName:'SECTION',getBoundingClientRect:()=>({top:400}),querySelector:()=>heading};
 const pane={id:'agent-work-scroll',dataset:{},scrollTop:20,querySelectorAll:selector=>selector==='[data-sheet-view]'?[target]:[],querySelector:()=>pane};
 const nodes={'agent-method-brief':target,'agent-work-content':{hidden:true},'agent-inline-inspection':{hidden:false,dataset:{source:'saved-source'}}};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],openWorkSection});
 vm.runInContext(source+'\nthis.h={state,contentClick};',ctx);ctx.h.state.current=data;
 await ctx.h.contentClick({target:{closest:()=>({dataset:{agentSection:'agent-method-brief'},closest:()=>pane})}});
 assert.equal(pane.scrollTop,0);assert.equal(target.hidden,false);assert.equal(pane.dataset.sheetView,target.id);assert.equal(heading.focused,true);assert.equal(nodes['agent-work-content'].hidden,false);assert.equal(nodes['agent-inline-inspection'].dataset.source,undefined);assert.equal(ctx.h.state.current,data);
});

test('handover, direct starts and saved jobs retain distinct case-linked meanings',()=>{
 const cases=[{...data,id:'case_direct1234',active_requirement_version:2,conversation_activity:{research:{status:'succeeded',updated_at:data.updated_at}},agent_entries:{research:{first:{kind:'user_direct_new'},handovers:[]}},agent_jobs:[{id:'job',agent:'research',title:'Market investigation',status:'complete',updated_at:data.updated_at,is_current:false,requirement_version:1}]},
 {...data,id:'case_handover',agent_entries:{research:{first:{kind:'workflow_handoff',source_agent:'brief'},handovers:[{source_agent:'brief'}]}}}];
 const html=renderAgentLobby(cases,'research',{}, {model_configured:true,search:{configured:false}});
 assert.match(html,/Started by you/);assert.match(html,/Handed over by Brief/);assert.match(html,/Handover ready/);
 assert.match(html,/<dt>conversations<\/dt><dd>1<\/dd>/);assert.match(html,/<dt>saved jobs<\/dt><dd>1<\/dd>/);
 assert.match(html,/Earlier case context<small>Brief v1/);assert.match(html,/RECT1234/);
 assert.match(html,/AI assistance/);assert.match(html,/Configured/);assert.match(html,/Web search/);assert.match(html,/Not set up/);
 assert.doesNotMatch(html,/human name|Start conversation →/);
 const unknown=renderAgentLobby([{...data,conversation_activity:{brief:{status:'succeeded'}}}],'brief');
 assert.match(unknown,/Starting source not recorded/);
});

test('empty dashboards keep their helpful sections when a cleared search is restored',()=>{
 const group={hidden:true,querySelectorAll:()=>[]},empty={hidden:false};
 const host={querySelectorAll:s=>s==='[data-conversation-title]'?[]:[group],querySelector:()=>empty};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:()=>null},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[]});
 vm.runInContext(source+'\nthis.h={state,filterAgentConversations};',ctx);ctx.h.state.deskAgent='research';
 ctx.h.filterAgentConversations({value:'',closest:()=>host});assert.equal(group.hidden,false);assert.equal(empty.hidden,true);
});

test('saved jobs open their retained output and disclose older context without editable purchasing controls',()=>{
 const job={id:'draft-1',agent:'brief',title:'Brief draft',is_current:false,updated_at:data.updated_at};
 const html=renderSavedJob({...data,agent_jobs:[job],drafts:[{id:job.id,body:'<script>unsafe</script> A saved brief.',status:'proposed',requirement_version:1}]},job.id);
 assert.match(html,/Earlier case context/);assert.match(html,/A saved brief/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>|<form|data-action=/);
 const check=renderSavedJob({...data,agent_jobs:[{...job,id:'check:supplier',agent:'qualification'}],qualifications:[{supplier_id:'supplier',supplier_name:'Studio',gates:[{label:'Date',status:'unknown',evidence_id:'source'}]}]},'check:supplier');
 assert.match(check,/Evidence needed/);assert.match(check,/data-evidence="source"/);
 assert.match(renderSavedJob(data,'missing'),/Saved job unavailable/);
});

test('an inspected saved job checks current context again when the case refreshes',()=>{
 const job={id:'draft-1',agent:'brief',title:'Brief draft',is_current:true,updated_at:data.updated_at};
 const record={...data,agent_jobs:[job],drafts:[{id:job.id,body:'Saved wording',status:'proposed',requirement_version:1}]};
 const heading={setAttribute(){},focus(){}},panel={hidden:true},content={innerHTML:'',querySelector:selector=>selector==='[data-saved-job]'?{dataset:{savedJob:job.id}}:heading};
 const nodes={'tab-content':{querySelectorAll:()=>[],querySelector:()=>null},'agent-conversation-scroll':{scrollTop:0,scrollHeight:100,clientHeight:100},'agent-work-scroll':{scrollTop:0},'agent-inline-inspection':panel,'agent-inspection-content':content,'agent-work-content':{hidden:false}};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window:{scrollY:0,scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],renderSavedJob});
 vm.runInContext(source+'\nthis.h={state,openSource,captureView,restoreView};',ctx);
 const h=ctx.h;h.state.current=record;h.openSource(renderSavedJob(record,job.id),null);
 const view=h.captureView();panel.hidden=true;h.state.current={...record,agent_jobs:[{...job,is_current:false}]};h.restoreView(view);
 assert.match(content.innerHTML,/Earlier case context/);assert.match(content.innerHTML,/Saved wording/);assert.doesNotMatch(content.innerHTML,/Matches the current case context/);
});

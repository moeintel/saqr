import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {AGENTS,agentCaseWork,conversationState,renderAgentLobby,renderAgentWorkLayout,renderAgentNewConversation,renderSavedJob} from '../src/agents/workspace.js';
import {renderAgentMethod,renderAgentSetup} from '../src/agents/conversation.js';
import {renderResearch} from '../src/agents/research.js';
import {openWorkSection} from '../src/agents/working-sheet.js';
const data={id:'case',title:'Photography <brief>',description:'Two photographers',status:'active',updated_at:'2026-10-11T08:00:00Z',suppliers:[],documents:[],evidence:[],questions:[],activity:[],requirements:{requirements:[]},mandate:{allowed_actions:[]}};
test('all five agents separate case work from a fixed complete existing-case selection view',()=>{
 for(const {stage} of AGENTS){
  const cases=[{...data,conversation_activity:{[stage]:{status:'succeeded',updated_at:data.updated_at}}},{...data,id:'stopped',status:'stopped',agent_activity:{[stage]:{status:'stopped'}}},{...data,id:'other'},{...data,id:'scenario',data_label:'illustrative_scenario'}];
  const html=renderAgentLobby(cases,stage),selection=renderAgentLobby(cases,stage,{}, {},{entry:'cases'});
  assert.match(html,/<h3>Your work with this agent<\/h3>/);assert.doesNotMatch(html,/id="agent-existing-case-slot"/);
  assert.match(html,/<dt>cases<\/dt><dd>2<\/dd>/);assert.match(html,/<dt>need you<\/dt><dd>0<\/dd>/);
  for(const id of ['case','stopped'])assert.equal((html.match(new RegExp(`data-case="${id}"`,'g'))||[]).length,1);
  assert.doesNotMatch(html,/data-case="other"/);
  for(const id of ['case','stopped','other'])assert.equal((selection.match(new RegExp(`data-case="${id}"`,'g'))||[]).length,1);
  assert.match(selection,/id="agent-existing-case-slot"[^>]*>/);assert.doesNotMatch(selection,/id="agent-existing-case-slot"[^>]* hidden|id="agent-direct-form"|agent-saved-cases|data-case="scenario"/);
  assert.match(selection,/Photography &lt;brief&gt;/);assert.match(selection,/data-agent-existing=/);assert.match(selection,/>\+ New /);
  assert.doesNotMatch(selection,/Close case picker|<details|aria-expanded="true"/);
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
test('conversations, outputs and handovers collapse to one truthful row per case',()=>{
 for(const {stage} of AGENTS){
  const chat={status:'succeeded',updated_at:data.updated_at,is_current:false};
  const cases=[{...data,conversation_activity:{[stage]:chat},agent_jobs:[{id:'output',agent:stage,title:'Saved output',status:'complete',updated_at:data.updated_at}]},
   {...data,id:'stopped',status:'stopped',conversation_activity:{[stage]:chat}},
   {...data,id:'handover',agent_entries:{[stage]:{first:{kind:'workflow_handoff',source_agent:'brief'},handovers:[{source_agent:'brief'}]}}}];
  const html=renderAgentLobby(cases,stage),list=html.match(/<ul[^>]*class="agent-work-case-list"[\s\S]*?<\/ul>/)[0];
  assert.equal((list.match(/class="saved-search-help agent-case-row"/g)||[]).length,3);
  for(const id of ['case','stopped','handover'])assert.equal((list.match(new RegExp(`data-case="${id}"`,'g'))||[]).length,1);
  assert.match(list,/Review earlier context/);assert.match(list,/Work stopped/);assert.match(list,/Handover ready/);
  assert.match(list,/1 saved output inside this case/);assert.doesNotMatch(list,/data-agent-job=|<table|role="tab"/);
 }
});

test('compact case listings use structured columns and icons for the retained work',()=>{
 for(const {stage} of AGENTS){
  const cases=[
   {...data,id:'chat',title:'A long <case> title',conversation_activity:{[stage]:{status:'succeeded',updated_at:data.updated_at}}},
   {...data,id:'output',agent_jobs:[{id:'saved',agent:stage,title:'Saved output',status:'complete',updated_at:data.updated_at}]},
   {...data,id:'working',agent_activity:{[stage]:{status:'running',updated_at:data.updated_at}}},
   {...data,id:'stopped',status:'stopped',conversation_activity:{[stage]:{status:'succeeded',updated_at:data.updated_at}}},
   {...data,id:'handover',agent_entries:{[stage]:{first:{kind:'workflow_handoff',source_agent:'brief'},handovers:[{source_agent:'brief'}]}}},
  ];
  const html=renderAgentLobby(cases,stage);
  assert.match(html,/class="agent-work-list-head" aria-hidden="true"/);
  for(const label of ['Case','Next step','Status','Updated'])assert.ok(html.includes(`<span>${label}</span>`));
  const rows=[...html.matchAll(/<li class="saved-search-help agent-case-row"[\s\S]*?<\/li>/g)].map(match=>match[0]);
  for(const [id,icon] of [['chat','messages'],['output',stage==='comparison'?'commercial':stage],['working','working'],['stopped','paused'],['handover','method']]){
   const row=rows.find(row=>row.includes(`data-case="${id}"`));
   assert.ok(row.includes(`data-family-icon="${icon}"`));
   assert.match(row,/class="agent-case-next"/);assert.doesNotMatch(row,/agent-case-copy[^]*?<small>/);
  }
  const chat=rows.find(row=>row.includes('data-case="chat"'));
  assert.match(chat,/aria-label="Continue case: A long &lt;case&gt; title"/);
  assert.match(chat,/role="tooltip">A long &lt;case&gt; title · Conversation saved/);
 }
});

test('Connections is rendered once in the hero immediately after the avatar for each specialist',()=>{
 for(const agent of AGENTS){
  const html=renderAgentLobby([],agent.stage,{}, {model_configured:true,search:{configured:false}});
  const hero=html.slice(html.indexOf('<header class="agent-lobby-head">'),html.indexOf('<div class="agent-conversation-toolbar">'));
  assert.ok(hero.includes('class="workspace-portrait"'));
  assert.ok(hero.indexOf('class="workspace-portrait"')<hero.indexOf('class="agent-desk-connections"'));
  assert.match(hero,/data-badge-popout="connections"/);assert.ok(hero.includes(`data-info-agent="${agent.stage}"`));assert.match(hero,/Inspect agent connections/);assert.match(hero,/AI assistance/);assert.match(hero,/Provider set up/);
  assert.equal((html.match(/class="agent-desk-connections"/g)||[]).length,1);
  assert.doesNotMatch(html.slice(html.indexOf('<div class="agent-dashboard-grid">')),/agent-desk-connections/);
 }
});
test('routine lobby guidance uses unique accessible help while connection and work states stay visible',()=>{
 for(const agent of AGENTS){
  const cases=[{...data,conversation_activity:{[agent.stage]:{status:'failed',updated_at:data.updated_at}},agent_jobs:[{id:'job',title:'Saved review',agent:agent.stage,status:'needs_buyer',updated_at:data.updated_at}]},{...data,id:'existing'}];
  const html=renderAgentLobby(cases,agent.stage,{}, {model_configured:true,search:{configured:false}});
  const hints=[...html.matchAll(/<span id="([^"]+)" class="saved-search-hint" role="tooltip">([\s\S]*?)<\/span>/g)];
  assert.ok(hints.length>=5);assert.equal(new Set(hints.map(h=>h[1])).size,hints.length);
  for(const [_,id] of hints)assert.ok(html.includes(`type="button" class="agent-help-trigger"`)&&html.includes(`aria-describedby="${id}"`));
  assert.match(html,/class="saved-search-help agent-context-help"/);
  const visible=html.replace(/<span id="[^"]+" class="saved-search-hint" role="tooltip">[\s\S]*?<\/span>/g,'');
  assert.doesNotMatch(visible,/Opening saved work makes no AI request|Setup is checked when used|Chat replies are counted separately|Bring this specialist into a saved case/);
  assert.match(visible,/AI assistance[\s\S]*Provider set up/);assert.match(visible,/Reply needs attention/);assert.match(visible,/<dt>needs you<\/dt><dd>1<\/dd>/);
  assert.match(html,/Connections do not grant permission to act/);assert.ok(html.includes(agent.documents.replaceAll('&','&amp;')));
 }
});
test('new-conversation guidance stays in contextual help and required inputs and errors stay in the form',()=>{
 for(const {stage} of AGENTS){
  const html=renderAgentNewConversation(stage);
  assert.ok(html.includes(`aria-describedby="${stage}-start-help"`));
  assert.match(html,/role="tooltip">[\s\S]*Your first message opens/);
  assert.doesNotMatch(html,/<p class="small-note agent-start-note">|<p>Turn your brief/);
  assert.match(html,/name="description" required minlength="10"/);assert.match(html,/class="form-error" role="alert" hidden/);
  assert.match(html,/type="submit" class="chat-send" aria-label="Start /);if(stage!=='brief')assert.doesNotMatch(html,/Start a sourcing case|New sourcing case/);
 }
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
 const target={id:'agent-method-brief',hidden:true,tagName:'SECTION',getBoundingClientRect:()=>({top:400}),querySelector:()=>heading};
 const pane={id:'agent-work-scroll',dataset:{},scrollTop:20,querySelectorAll:selector=>selector==='[data-sheet-view]'?[target]:[],querySelector:()=>pane};
 const content={hidden:true},inspection={hidden:false,dataset:{source:'saved-source'}};
 const nodes={'agent-method-brief':target,'agent-work-content':content,'agent-inline-inspection':inspection};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],openWorkSection});
 vm.runInContext(source+'\nthis.h={state,contentClick};',ctx);ctx.h.state.current=data;
 const button={dataset:{agentSection:'agent-method-brief'},closest:()=>pane};
 await ctx.h.contentClick({target:{closest:()=>button}});
 assert.equal(target.open,undefined);assert.equal(content.hidden,false);assert.equal(inspection.hidden,true);assert.equal(inspection.dataset.source,undefined);assert.equal(pane.scrollTop,0);assert.equal(target.hidden,false);assert.equal(pane.dataset.sheetView,target.id);assert.equal(heading.focused,true);
 assert.equal(ctx.h.state.current,data);
 assert.equal(conversationState({...data,conversation_activity:{brief:{updated_at:'2026-10-11T08:00:00Z'}},agent_activity:{brief:{updated_at:'2026-10-11T09:00:00Z'}}},'brief').stamp,'2026-10-11T08:00:00Z');
});

test('brief proposals reveal the editor for review without confirming a new requirement version',async()=>{
 const editor={elements:{unresolved_questions:{},correction_note:{}},dataset:{}};
 const summary={textContent:''},review={querySelector:()=>summary},work={scrollTop:300},notice={textContent:''},rows={innerHTML:''};
 const nodes={'requirements-form':editor,'agent-requirements-editor':review,'agent-work-scroll':work,'brief-proposal-notice':notice,'requirement-rows':rows};
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],FormData:class{get(){return 'Two photographers for five hours each';}},api:{interpretIntake:async()=>({requirements:[{label:'Crew'}],unresolved_questions:[{question:'Which date?'}]})},requirementRow:()=>'<input>',});
 vm.runInContext(source+'\nmutation=async(button,form,operation)=>operation();this.h={state,contentSubmit};',ctx);ctx.h.state.current={...data,active_requirement_version:1};
 const form={id:'agent-brief-form',dataset:{unsaved:'true'},classList:{contains:()=>false}};
 await ctx.h.contentSubmit({preventDefault(){},target:form});
 assert.equal(review.open,undefined);assert.equal(summary.textContent,'Review proposed requirements');assert.equal(work.scrollTop,0);assert.equal(editor.dataset.unsaved,'true');assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.current.active_requirement_version,1);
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
 assert.match(renderAgentSetup(data,'research',{model_configured:true,search:{configured:false}}),/Provider set up[\s\S]*Web search[\s\S]*Not set up/);
});

test('case rows retain factual area, time, one action and escaped titles',()=>{
 for(const {stage} of AGENTS){
  const html=renderAgentLobby([{...data,jurisdiction:'Abu Dhabi <area>',conversation_activity:{[stage]:{status:'succeeded',updated_at:'2026-10-11T09:00:00Z'}}},{...data,id:'other'}],stage);
  assert.match(html,/Abu Dhabi &lt;area&gt;/);assert.match(html,/datetime="2026-10-11T09:00:00.000Z"/);assert.match(html,/11 Oct, 13:00/);
  assert.equal((html.match(/data-case="case"/g)||[]).length,1);assert.equal((html.match(/data-case="other"/g)||[]).length,0);
  assert.match(html,/Continue case: Photography &lt;brief&gt;/);assert.doesNotMatch(html,/<brief>|Invalid Date/);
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
 assert.match(html,/<dt>cases<\/dt><dd>2<\/dd>/);assert.equal((html.match(/data-case="case_direct1234"/g)||[]).length,1);
 assert.match(html,/1 saved output inside this case/);assert.match(html,/RECT1234/);
 assert.match(html,/AI assistance/);assert.match(html,/Provider set up/);assert.match(html,/Web search/);assert.match(html,/Not set up/);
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
 assert.match(renderSavedJob(data,'missing'),/Saved output unavailable/);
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


test('new-entry route retains the same compact composer and specialist hero for all five roles',()=>{
 for(const {stage} of AGENTS){
  const closed=renderAgentLobby([],stage),open=renderAgentLobby([],stage,{}, {},{entry:'new'});
  const masthead=html=>html.slice(html.indexOf('<div class="agent-lobby-masthead">'),html.indexOf('<div id="agent-new-conversation-slot">')).replace(/saqr-family-\d+/g,'saqr-family');
  assert.equal(masthead(open).replace('aria-expanded="true"','aria-expanded="false"'),masthead(closed));
  assert.equal((open.match(/class="agent-lobby-sheet"/g)||[]).length,1);
  assert.ok(open.indexOf('class="agent-lobby-sheet"')<open.indexOf('id="agent-new-conversation-slot"'));
  assert.ok(open.indexOf('class="agent-lobby-sheet"')>open.indexOf('class="agent-desk-connections"'));
  assert.equal((closed.match(/id="agent-direct-form"/g)||[]).length,1);
  assert.equal((open.match(/id="agent-direct-form"/g)||[]).length,1);
  assert.ok(open.indexOf('id="agent-new-conversation-slot"')>open.indexOf('class="agent-desk-connections"'));
  assert.doesNotMatch(open,/agent-conversation-toolbar|agent-dashboard-grid/);
  assert.doesNotMatch(open,/aria-label="Close new conversation"/);
  assert.match(renderAgentNewConversation(stage),/name="description" required minlength="10"/);
  assert.doesNotMatch(open,/Task details|name="title"|name="jurisdiction"/);
  const connections=open.slice(open.indexOf('<aside class="agent-desk-connections"'),open.indexOf('</aside>'));
  assert.match(connections,/<li><span><svg[^>]*data-family-icon="messages"/);
  assert.equal((connections.match(/data-family-icon="connections"/g)||[]).length,1);
 }
 assert.equal(renderAgentNewConversation('all'),'');
});

test('saved outputs move inside their case and retain all original output IDs',()=>{
 for(const {stage} of AGENTS){
  const record={...data,agent_jobs:[{id:'job<1',agent:stage,title:'Review <offer>',status:'complete',is_current:false,updated_at:data.updated_at},{id:'job2',agent:stage,title:'Earlier output',status:'complete',updated_at:data.updated_at}]};
  const html=renderAgentLobby([record],stage);
  assert.equal((html.match(/data-case="case"/g)||[]).length,1);assert.doesNotMatch(html,/data-agent-job=/);
  if(stage!=='research'){
   const inside=renderAgentWorkLayout(record,stage,'<p>Current tools</p>',{model_configured:true});
   for(const id of ['job&lt;1','job2'])assert.ok(inside.includes(`data-agent-job="${id}"`));
   assert.match(inside,/Review &lt;offer&gt;/);assert.match(inside,/Earlier context/);assert.match(inside,/Saved outputs/);
  }
 }
});

test('the fixed case selection exposes every loaded case once without a disclosure',()=>{
 for(const {stage} of AGENTS){
  const records=Array.from({length:8},(_,i)=>({...data,id:`case-${i}`,conversation_activity:{[stage]:{status:'succeeded',updated_at:data.updated_at}}}));
  const existing=records.map(item=>({...item,id:'existing-'+item.id,conversation_activity:{}}));
  const html=renderAgentLobby([...records,...existing],stage,{}, {},{entry:'cases'});
  assert.equal((html.match(/data-agent-record-index=/g)||[]).length,16);
  for(const record of [...records,...existing])assert.equal((html.match(new RegExp(`data-case="${record.id}"`,'g'))||[]).length,1);
  assert.doesNotMatch(html,/data-agent-more|Show more|Show less|<details|<li[^>]*hidden|id="agent-direct-form"/);
 }
});

test('case grouping preserves inputs and sorts attention before active and saved work',()=>{
 for(const {stage} of AGENTS){
  const now=Date.parse('2026-10-18T10:00:00Z');
  const cases=[{...data,id:'saved',conversation_activity:{[stage]:{status:'succeeded',updated_at:'2026-10-18T09:58:00Z'}}},
   {...data,id:'same',conversation_activity:{[stage]:{status:'succeeded',updated_at:'2026-10-13T10:00:00Z'}},agent_jobs:[{id:'new-job',agent:stage,title:'New output',status:'needs_buyer',updated_at:'2026-10-14T10:00:00Z'},{id:'old-job',agent:stage,title:'Old output',status:'complete',updated_at:'2026-10-10T10:00:00Z'}]},
   {...data,id:'working',conversation_activity:{[stage]:{status:'pending',updated_at:'2026-10-18T09:59:30Z'}}},
   {...data,id:'unknown-time',updated_at:'not a date',conversation_activity:{[stage]:{status:'succeeded'}}},
   {...data,id:'scenario',data_label:'illustrative_scenario',agent_jobs:[{id:'hidden-job',agent:stage,updated_at:data.updated_at}]}];
  const before=JSON.stringify(cases),records=agentCaseWork(cases,stage,now);
  assert.deepEqual(records.map(record=>record.item.id),['same','working','saved','unknown-time']);
  assert.equal(records[0].jobs.length,2);assert.equal(records[0].state.tone,'attention');assert.equal(records[1].state.tone,'working');
  assert.equal(JSON.stringify(cases),before);
  const html=renderAgentLobby(cases,stage);assert.equal((html.match(/data-case="same"/g)||[]).length,1);
  assert.match(html,/Time unavailable/);assert.doesNotMatch(html,/Invalid Date|datetime="not a date"|hidden-job/);
 }
});

test('all five roles use the approved rail hierarchy while current persona and role-specific connections remain intact',()=>{
 for(const {stage,name} of AGENTS){
  const html=renderAgentLobby([],stage,{agent_personas:{[stage]:'gen-14'}},{model_configured:true,search:{configured:false},mailbox:'sandbox'});
  const hero=html.slice(html.indexOf('<header class="agent-lobby-head">'),html.indexOf('<div class="agent-lobby-sheet"'));
  assert.ok(hero.indexOf('agent-lobby-metrics')<hero.indexOf('data-agent-new='));
  assert.match(hero,/Sourcing specialist · (Define|Explore|Qualify|Engage|Decide)/);assert.match(hero,/saqr-priya-workspace-v2.webp/);
  assert.ok(hero.includes(name.replaceAll('&','&amp;')));assert.match(hero,/Change .* avatar/);
  assert.match(hero,/aria-controls="agent-badge-popout" aria-expanded="false"/);
  assert.equal((hero.match(/<h2 /g)||[]).length,1);
  assert.equal(hero.includes('Web search'),stage==='research');assert.equal(hero.includes('Supplier email'),stage==='outreach');
 }
});

test('Explore distinguishes text intake and local fixture coverage from AI and live web search',()=>{
 const health={goal_first_entry:true,local_fixture_intake:true,model_configured:false,
  search:{provider:'supplier_index',configured:true,mode:'fixture_index',scope:{purchase:'Research robot arms',area:'Abu Dhabi'}}};
 const lobby=renderAgentLobby([],'research',{},health);
 assert.match(lobby,/AI assistance[\s\S]*Not set up/);
 assert.match(lobby,/Supplier research[\s\S]*Local demo only[\s\S]*Recorded fixtures only/);
 assert.doesNotMatch(lobby,/Research robot arms · Abu Dhabi/);
 assert.doesNotMatch(lobby,/Web search|type="file"/);
 const research=renderResearch({...data,research_assistance:{can_send:false}},health);
 assert.match(research,/type="submit" class="button button-primary" disabled>Start research/);
 assert.match(research,/Your request is saved. This local workspace cannot run supplier research/);
});

test('a local buyer can start Explore after the native approval and spending checks',()=>{
 const health={local_fixture_intake:true,model_configured:true,
  search:{configured:true,mode:'local_index',scope:{purchase:'Branded cupcakes',area:'Abu Dhabi'}}};
 const buyerCase={...data,local_research_available:true};
 const blocked=renderResearch({...buyerCase,research_assistance:{can_send:false}},health);
 assert.match(blocked,/Review AI setup to start research/);
 assert.match(blocked,/disabled>Start research/);
 const ready=renderResearch({...buyerCase,research_assistance:{can_send:true}},health);
 assert.match(ready,/button-primary" >Start research/);
 assert.match(ready,/Public index coverage: Branded cupcakes · Abu Dhabi/);
 assert.doesNotMatch(ready,/Research runs are disabled/);
});

test('Explore handles the missing delivery area and bounded approval in the conversation',()=>{
 const chat={original:'suupliers who cell branded cupcake',area:'',reply:null,
  public_scope:{purchase:'Branded cupcakes',area:'Abu Dhabi'},source_mode:'public',purchase:'Branded cupcakes',
  provider:'api.openai.com',model:'gpt-6-luna',cap_aed:'2.00',basis:'a'.repeat(64),blockers:[]};
 const question=renderResearch({...data,research_chat:chat});
 assert.match(question,/Where should the suppliers deliver\?/);
 assert.match(question,/research-chat-reply/);
 assert.match(question,/aria-label="Suggested replies"[\s\S]*form="research-chat-reply" name="suggestion" formnovalidate\s+value="Search saved supplier records across the UAE for now\. The delivery city is still undecided\."[\s\S]*id="research-chat-reply"/);
 assert.match(question,/<aside[^>]*aria-label="Research details"/);
 assert.match(question,/data-agent-section="research-sources" aria-current="page">Sources/);
 assert.doesNotMatch(question,/id="research-start-form"|id="research-prepare-form"|Approve &amp; search/);
 const approval=renderResearch({...data,research_chat:{...chat,area:'Abu Dhabi',reply:'Deliver in Abu Dhabi'}});
 assert.match(approval,/Deliver in Abu Dhabi/);
 assert.match(approval,/Search for suppliers in Abu Dhabi/);
 assert.match(approval,/Saved pages in the approved public supplier index/);
 assert.match(approval,/Up to AED 2.00/);
 const outOfScope=renderResearch({...data,research_chat:{...chat,area:'Abu Dhabi',original:'Branded shirts',purchase:'',source_mode:'saved'}});
 assert.match(outOfScope,/Saved cases and your supplier directory/);
 assert.match(outOfScope,/Public search is unavailable for this request/);
 assert.match(outOfScope,/Check saved records in Abu Dhabi/);
 assert.match(approval,/Approve &amp; search/);
 assert.match(approval,/name="terms" required/);
});

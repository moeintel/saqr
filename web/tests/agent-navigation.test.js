import {ownerOf,capabilityOf,roleLabel} from '../src/agents/roles.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {AGENTS,AGENT_TASKS,renderAgentLobby,agentCaseWork,renderAgentConversation} from '../src/agents/workspace.js';
const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness(nodes={},extra={}){
 const ctx=vm.createContext({ownerOf,capabilityOf,roleLabel,document:{activeElement:null,documentElement:{dataset:{}},getElementById:id=>nodes[id]},window:{scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS,...extra});
 vm.runInContext(source+'\nthis.h={state,syncSourcingEntry,parkSourcingEntry,openNewSourcing,inlineAgentCase,mountAgentCase,activateAgentWorkspace,navigateAiSetup,openCase,startAgentTask,poll,openAgentConversations};',ctx);return ctx;
}
function parent(){return {children:[],append(node){node.parentElement?.children.splice(node.parentElement.children.indexOf(node),1);this.children.push(node);node.parentElement=this;}};}

// Execute the application's real listener and guard; history traversal is queued as in a browser.
function historyHarness({page='case',index=3,accept=false,busy=false,directoryBusy=false}={}){
 const confirmations=[],moves=[],routes=[],pending=[],listeners={};
 const draft={value:'Exact unsent amount AED 9007199254740993.01',files:[{name:'retained.txt'}]};
 const location={href:'http://localhost/?case=same-case&view=agent-research'};
 let cursor=index;
 const window={scrollTo(){},addEventListener:(name,listener)=>{listeners[name]=listener;},confirm:message=>{confirmations.push(message);return accept;}};
 const history={state:{saqrIndex:index},go:delta=>{moves.push(delta);pending.push(cursor+delta);},forward:()=>{moves.push(1);pending.push(cursor+1);}};
 const c=harness({'settings-dialog':{open:false}},{window,history,location,URL,URLSearchParams,routes});
 vm.runInContext(`toast=()=>{};shouldShowIntroduction=()=>false;
  openCaseLocation=params=>routes.push(['case',params.get('case'),params.get('view')]);
  openUsage=()=>routes.push(['usage']);openPortfolio=page=>routes.push([page]);
  openEngage=()=>routes.push(['engage']);openSettings=()=>routes.push(['settings']);
  applyDeskParams=()=>{};openDesk=()=>routes.push(['desk']);
  resolveSettingsRoute=()=>({workspace:'personal',section:'preferences'});`,c);
 Object.assign(c.h.state,{page,current:{id:'same-case'},tab:'agent-research',dirty:true,busy,directory:{busy:directoryBusy},draft});
 const begin=source.indexOf('  window.addEventListener("popstate"');
 const end=source.indexOf('  window.addEventListener("beforeunload"',begin);
 assert.ok(begin>=0&&end>begin,'test must execute the current application history listener');
 vm.runInContext(source.slice(begin,end),c);
 function deliver(target,url=`http://localhost/?entry=${target}`){cursor=target;location.href=url;listeners.popstate({state:{saqrIndex:target}});}
 function settle(){for(let count=0;pending.length;count++){assert.ok(count<5,'history recovery must terminate');const target=pending.shift();deliver(target,target===index?'http://localhost/?case=same-case&view=agent-research':undefined);}}
 return {c,draft,location,confirmations,moves,routes,deliver,settle,get cursor(){return cursor;}};
}

test('rejected indexed Back and Forward restore the same case, draft and URL once on every workspace',()=>{
 for(const page of ['case','settings','desk','engage','cases','suppliers','knowledge','usage'])for(const delta of [-2,-1,1,2]){
  const h=historyHarness({page});h.deliver(3+delta);h.settle();
  assert.deepEqual(h.moves,[-delta],`${page}: recover the exact traversal direction and distance`);
  assert.equal(h.confirmations.length,1,'the recovery event must not prompt again');
  assert.equal(h.cursor,3);assert.equal(h.location.href,'http://localhost/?case=same-case&view=agent-research');
  assert.equal(h.c.h.state.page,page);assert.equal(h.c.h.state.current.id,'same-case');
  assert.equal(h.c.h.state.tab,'agent-research');assert.equal(h.c.h.state.dirty,true);
  assert.equal(h.c.h.state.draft,h.draft);assert.equal(h.draft.value,'Exact unsent amount AED 9007199254740993.01');
  assert.equal(h.draft.files[0].name,'retained.txt');assert.deepEqual(h.routes,[]);
 }
});

test('busy case and directory operations recover history without asking to discard or opening a destination',()=>{
 for(const guard of [{busy:true},{directoryBusy:true}])for(const delta of [-1,1]){
  const h=historyHarness(guard);h.deliver(3+delta);h.settle();
  assert.deepEqual(h.moves,[-delta]);assert.deepEqual(h.confirmations,[]);assert.deepEqual(h.routes,[]);
  assert.equal(h.c.h.state.dirty,true);assert.equal(h.c.h.state.draft,h.draft);
 }
});

test('accepted sequential history uses the existing destinations and index after a rejected transition',()=>{
 const h=historyHarness({accept:true});
 const destinations=[...AGENTS.map(({stage})=>[`?case=same-case&view=agent-${stage}`,['case','same-case',`agent-${stage}`]]),
  ['?view=usage',['usage']],['?view=cases',['cases']],['?view=engage',['engage']],['?view=settings',['settings']],['?view=desk',['desk']]];
 let index=3;
 for(const [query,expected] of destinations){h.deliver(++index,`http://localhost/${query}`);assert.deepEqual(Array.from(h.routes.at(-1)),expected);}
 assert.deepEqual(h.moves,[]);assert.equal(h.confirmations.length,destinations.length);
 // A later busy rejection must restore the most recently accepted index, not the initial one.
 h.c.h.state.busy=true;h.deliver(index-2);h.settle();assert.deepEqual(h.moves,[2]);assert.equal(h.cursor,index);
 assert.equal(h.confirmations.length,destinations.length);
});

test('the same first-message node and selected files survive panel replacement and agent/history navigation',()=>{
 const home=parent(),slot=parent(),desk={hidden:false},input={value:'Unsent office chair request'},files=[{name:'brief.txt'}];
 const host={childElementCount:1,input,files};home.append(host);
 const nodes={'workspace-content':home,'sourcing-entry-workspace':host,'agent-new-conversation-slot':slot,'desk-workspace':desk};const c=harness(nodes);
 Object.assign(c.h.state,{page:'desk',deskMode:'recorded',deskAgent:'brief',agentEntry:'new',agentRosterVisible:false,health:{goal_first_entry:true}});
 c.h.syncSourcingEntry();assert.equal(host.parentElement,slot);assert.equal(host.hidden,false);assert.equal(desk.hidden,false);
 c.h.parkSourcingEntry();const replacement=parent();nodes['agent-new-conversation-slot']=replacement;
 c.h.syncSourcingEntry();assert.equal(host.parentElement,replacement);assert.equal(host.input,input);assert.equal(host.files,files);
 c.h.state.deskAgent='research';c.h.syncSourcingEntry();assert.equal(host.parentElement,home);assert.equal(host.hidden,true);
 c.h.state.deskAgent='brief';c.h.syncSourcingEntry();assert.equal(host.parentElement,replacement);assert.equal(host.input.value,'Unsent office chair request');assert.equal(host.files[0].name,'brief.txt');
});

test('reselecting New sourcing focuses the existing draft without pushing history or clearing context',()=>{
 let focused=0;const c=harness({'goal-input':{focus:()=>focused++}});
 Object.assign(c.h.state,{page:'desk',deskMode:'recorded',deskAgent:'brief',agentEntry:'new',health:{goal_first_entry:true},current:null});
 const epoch=c.h.state.openEpoch;c.h.openNewSourcing();assert.equal(focused,1);assert.equal(c.h.state.openEpoch,epoch);
});

test('all five goal-first conversations mount the original case node in the existing agent panel',()=>{
 const node={id:'saved'},mounted=[];const c=harness({'case-workspace':node,'agent-open-case-slot':{append:n=>mounted.push(n)}});
 for(const {stage} of AGENTS){Object.assign(c.h.state,{page:'case',tab:'agent-'+stage,current:{id:'same-case',goal_first:{}}});assert.equal(c.h.inlineAgentCase(),true);c.h.mountAgentCase();}
 assert.equal(mounted.length,5);assert.ok(mounted.every(n=>n===node));c.h.state.portfolioContext={page:'cases'};assert.equal(c.h.inlineAgentCase(),false);
});

test('switching specialist badges keeps the goal-first case identity without opening another window',async()=>{
 const calls=[];const c=harness({}, {calls});vm.runInContext("openCase=async(id,tab)=>calls.push([id,tab]);",c);
 for(const {stage} of AGENTS.filter(a=>a.stage!=='brief')){Object.assign(c.h.state,{page:'case',tab:'agent-brief',deskAgent:'brief',deskMode:'recorded',current:{id:'same-case',goal_first:{}}});await c.h.activateAgentWorkspace(stage,'badge');}
 assert.deepEqual(JSON.parse(JSON.stringify(calls)),AGENTS.filter(a=>a.stage!=='brief').map(a=>['same-case','agent-'+a.stage]));
});

test('role-specific task actions and existing-case selectors retain their specialist',()=>{
 for(const {stage} of AGENTS){const html=renderAgentLobby([],stage,{}, {goal_first_entry:true});assert.match(html,new RegExp(`data-agent-new="${stage}"`));assert.ok(html.includes(AGENT_TASKS[stage]));if(stage!=='brief')assert.doesNotMatch(html,/New sourcing case|Start a sourcing case/);assert.match(html,new RegExp(`data-agent-existing="${stage}"`));assert.match(html,/id="agent-new-conversation-slot"/);assert.doesNotMatch(html,/<dialog|target="_blank"/);}
 const newBrief=renderAgentLobby([],'brief',{}, {goal_first_entry:true},{entry:'new'});assert.match(newBrief,/id="agent-start-heading"/);assert.doesNotMatch(newBrief,/id="agent-conversation-search"|agent-saved-cases/);
});

test('AI setup destinations use same-tab native settings and the actual goal-first limits editor',async()=>{
 const calls=[];const c=harness({}, {calls});vm.runInContext("openCase=async(id,tab)=>{calls.push(['case',id,tab]);state.tab=tab;};openSettings=async(...args)=>calls.push(['settings',...args]);goalFirst={reviewLimits:()=>calls.push(['inline-limits'])};",c);
 c.h.state.current={id:'saved-case',goal_first:{}};c.h.state.dirty=false;await c.h.navigateAiSetup('budget');await c.h.navigateAiSetup('integrations');await c.h.navigateAiSetup('operations');
 assert.deepEqual(JSON.parse(JSON.stringify(calls)),[['case','saved-case','agent-brief'],['inline-limits'],['settings','administration',true,'saved-case','integrations'],['settings','administration',true,'saved-case','operations']]);
 calls.length=0;c.h.state.current={id:'legacy'};await c.h.navigateAiSetup('budget');assert.deepEqual(JSON.parse(JSON.stringify(calls)),[['case','legacy','authority']]);
});

test('cancelled navigation never opens the limits editor over unsaved work',async()=>{
 let opened=0;const c=harness({}, {called:()=>opened++});vm.runInContext('openCase=async()=>{};goalFirst={reviewLimits:called};',c);Object.assign(c.h.state,{current:{id:'saved',goal_first:{}},tab:'agent-research',dirty:true});await c.h.navigateAiSetup('budget');assert.equal(opened,0);
});

test('legacy overview links normalize a goal-first case to its same-canvas Brief conversation',async()=>{
 const nodes={'workspace-title':{setAttribute(){}}};const c=harness(nodes,{api:{getCase:async id=>({id,goal_first:{}}),getKnowledge:async()=>({candidates:[]})}});
 vm.runInContext("canNavigate=()=>true;showPage=page=>state.page=page;renderCase=()=>{};updateUrl=()=>{};refreshCases=async()=>{};focusAgentWorkspace=()=>{};",c);
 await c.h.openCase('saved-case','desk');assert.equal(c.h.state.tab,'agent-brief');assert.equal(c.h.inlineAgentCase(),true);assert.equal(c.h.state.current.id,'saved-case');
});


test('a native saved goal stays linked from Brief before AI work without inventing a run or legacy assignment',()=>{
 const base={id:'saved-goal',title:'Office chairs',status:'active',updated_at:'2026-10-27T18:00:00Z'};
 for(const proof of [{latest_activity:{event_type:'sourcing_goal_saved',detail:{mode:'goal_first_v1'}}},{run:{status:'queued',stage:'brief',steps:{},state:{goal_check:{id:'native-check'}}}}]){
  const record={...base,...proof};const work=agentCaseWork([record],'brief');assert.equal(work.length,1);assert.equal(work[0].state.label,'Request saved');assert.equal(work[0].state.tone,'saved');assert.equal(work[0].next,'Continue brief');
  for(const role of AGENTS.filter(a=>a.stage!=='brief'))assert.equal(agentCaseWork([record],role.stage).length,0);
 }
 for(const record of [base,{...base,latest_activity:{event_type:'case_created',detail:{}}},{...base,latest_activity:{event_type:'sourcing_goal_saved',detail:{mode:'unknown'}}}])assert.equal(agentCaseWork([record],'brief').length,0);
});

test('a saved independent goal belongs to its recorded specialist rather than the legacy Brief fallback',()=>{
 const record={id:'qualification-case',title:'Check supplier fit',status:'active',
  latest_activity:{event_type:'sourcing_goal_saved',detail:{mode:'goal_first_v1',entry_intent:'specialist_task'}},
  agent_entries:{qualification:{first:{kind:'user_direct_new'},handovers:[]}}};
 assert.equal(agentCaseWork([record],'brief').length,0);
 assert.equal(agentCaseWork([record],'qualification').length,1);
 record.agent_entries.brief={first:{kind:'user_direct_existing'},handovers:[]};
 assert.equal(agentCaseWork([record],'brief').length,1);
});


test('each specialist direct task uses the same goal-first contract and carries its selected files',async()=>{
 for(const {stage} of AGENTS){
  const calls=[],message='Please help with this specialist task.',file={name:'scope.txt',size:10};
  const c=harness({}, {calls,FormData:class{get(k){return k==='description'?message:null;}}});
  vm.runInContext("goalFirst={start:async(...args)=>calls.push(args)};setGoalBusy=value=>state.busy=value;",c);
  c.h.state.health={goal_first_entry:true};const button={isConnected:true,disabled:false};
  await c.h.startAgentTask({dataset:{agent:stage},elements:{files:{files:[file]}}},button);
  assert.equal(calls.length,1);assert.equal(calls[0][0],message);assert.equal(calls[0][1][0],file);assert.equal(calls[0][2],stage);
  assert.equal(calls[0][3],stage==='brief'?'brief_only':'specialist_task');assert.equal(calls[0][4],'specialist');assert.equal(c.h.state.busy,false);assert.equal(button.disabled,false);
 }
});

test('an independent specialist can review its saved first request without inventing a reply',()=>{
 const item={id:'saved',description:'Check this synthetic offer',status:'active',agent_conversations:[],
   goal_first:{entry_intent:'specialist_task'},agent_entries:{comparison:{first:{kind:'user_direct_new'}}}};
 const html=renderAgentConversation(item,'comparison');
 assert.match(html,/>Check this synthetic offer<\/textarea>/);
 assert.match(html,/Your saved request/);
 assert.doesNotMatch(html,/Reply pending/);
});

test('long initial requests remain intact while the specialist instruction stays within its supported bound',()=>{
 const request='A'.repeat(4001)+' END';
 const item={id:'saved',description:request,status:'active',agent_conversations:[],goal_first:{entry_intent:'specialist_task'},agent_entries:{comparison:{first:{kind:'user_direct_new'}}}};
 const html=renderAgentConversation(item,'comparison');
 assert.ok(html.includes(request));
 assert.match(html,/full request is saved above/);
 assert.match(html,/maxlength="4000"[^>]*><\/textarea>/);
});

test('feature-off direct entry preserves the legacy case and does not send when AI is unavailable',async()=>{
 const sent=[],message='Please review this synthetic offer.',field={value:'',defaultValue:'',type:'textarea'};
 const composer={id:'agent-conversation-form',elements:{message:field},dataset:{},querySelectorAll:()=>[field]};
 const nodes={'agent-conversation-form':composer,'tab-content':{querySelectorAll:()=>[]}};
 const c=harness(nodes,{FormData:class{constructor(f){this.f=f;}get(k){return this.f.values[k];}},api:{createCase:async body=>{sent.push(body);return{id:'legacy'};},converse:()=>{throw Error('No provider permission');}}});
 vm.runInContext("openCase=async(id,tab)=>{state.current={id,ai_assistance:{can_send:false}};state.page='case';state.tab=tab;};toast=()=>{};sizeChatInput=()=>{};clearResearchPending=()=>{};showError=e=>{throw e;};",c);
 c.h.state.health={goal_first_entry:false};await c.h.startAgentTask({dataset:{agent:'comparison'},values:{description:message},reset(){}},{isConnected:true});
 assert.equal(sent.length,1);assert.equal(sent[0].entry_capability,'comparison');assert.equal(c.h.state.tab,'agent-comparison');assert.equal(field.value,message);
});

test('optional attachments are available only when the unified entry contract is active',()=>{
 const active=renderAgentLobby([],'comparison',{}, {goal_first_entry:true});
 assert.match(active,/name="description" required minlength="2" maxlength="10000"/);
 assert.match(active,/name="files" type="file" multiple/);
 assert.match(active,/Saved before AI/);
 assert.doesNotMatch(renderAgentLobby([],'comparison',{}, {goal_first_entry:false}),/name="files" type="file"/);
});


test('a changed poll retains the read-only case-details destination without inventing an unsaved edit',async()=>{
 const notice={hidden:true},current={id:'saved',goal_first:{draft_version:1},ai_assistance:{can_send:true}};
 const c=harness({'goal-case-editor':{hidden:false},'refresh-notice':notice},{api:{getCase:async()=>({...current,ai_assistance:{can_send:false}})},goalProjectionSignature:JSON.stringify,goalResearchSignature:JSON.stringify});
 vm.runInContext("sharedSearchVisible=()=>false;renderCase=()=>{throw Error('Must not replace the open read-only destination');};",c);
 Object.assign(c.h.state,{session:{authenticated:true},page:'case',current,dirty:false,busy:false});
 await c.h.poll();assert.equal(c.h.state.current,current);assert.equal(c.h.state.dirty,false);assert.equal(notice.hidden,false);assert.equal(c.h.state.pollFailures,0);
});

test('a changed poll preserves a fixed specialist AI review and its unsubmitted consent',async()=>{
 const notice={hidden:true},current={id:'saved',ai_assistance:{can_send:false}};
 const c=harness({'agent-ai-setup-view':{hidden:false},'refresh-notice':notice},{api:{getCase:async()=>({...current,ai_assistance:{can_send:true}})},goalProjectionSignature:JSON.stringify,goalResearchSignature:JSON.stringify});
 vm.runInContext("sharedSearchVisible=()=>false;renderCase=()=>{throw Error('Must preserve the open permission review');};",c);
 Object.assign(c.h.state,{session:{authenticated:true},page:'case',current,dirty:false,busy:false});
 await c.h.poll();assert.equal(c.h.state.current,current);assert.equal(c.h.state.dirty,false);assert.equal(notice.hidden,false);assert.equal(c.h.state.pollFailures,0);
});

test('existing-case selection is a guarded fixed destination with its own history state and retained draft',async()=>{
 const calls=[],saved={fields:[{name:'description',value:'Keep this exact task'}]},c=harness({}, {calls,saved});
 vm.runInContext("canNavigate=()=>true;saveAgentStartDraft=()=>{state.agentStartDrafts.brief=saved;};showPage=page=>state.page=page;renderDeskAgent=()=>calls.push(['render',state.agentEntry]);updateUrl=()=>calls.push(['url',state.agentEntry]);focusAgentWorkspace=()=>calls.push(['focus',state.agentEntry]);",c);
 Object.assign(c.h.state,{page:'desk',deskMode:'scenario',deskAgent:'brief',agentEntry:'new'});
 await c.h.openAgentConversations('brief',{entry:'cases'});assert.equal(c.h.state.deskMode,'recorded');assert.equal(c.h.state.agentEntry,'cases');assert.equal(c.h.state.agentStartDrafts.brief,saved);assert.deepEqual(JSON.parse(JSON.stringify(calls)),[['render','cases'],['url','cases'],['focus','cases']]);
});

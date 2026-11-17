import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderGoalEntry,SOURCING_EXAMPLES} from '../src/cases/sourcing-entry.js';
import {bindGoalFirst,renderGoalWorkspace} from '../src/cases/goal-first.js';
import {renderBriefDetails,renderGoalInputSettlement} from '../src/cases/brief-chat.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';
import {AGENTS,renderAgentLobby} from '../src/agents/workspace.js';

test('new sourcing belongs to Brief with one form and concrete optional examples',()=>{
  const html=renderGoalEntry();
  assert.match(html,/Sourcing Lead/);
  assert.equal((html.match(/<form\b/g)||[]).length,1);
  assert.equal((html.match(/type="submit"/g)||[]).length,1);
  assert.match(html,/aria-label="Send request"/);
  assert.equal((html.match(/data-entry-example=/g)||[]).length,3);
  assert.doesNotMatch(html,/<dialog|Start a task|name="(?:category|jurisdiction|mandate)"/);
  assert.equal(workspaceHeading({page:'brief-entry'}).title,'Sourcing Lead');
  assert.equal(workspaceHeading({page:'case',tab:'agent-brief',current:{goal_first:{},display_reference:'PR-1'}}).title,'Sourcing Lead');
});

test('examples only draft a first chat message and never create a case by themselves',()=>{
  const html=renderGoalEntry();
  assert.match(html,/role="log" aria-label="Sourcing Lead conversation"/);
  for(const [label] of SOURCING_EXAMPLES)assert.ok(html.includes(label));
  assert.equal((html.match(/data-entry-example=/g)||[]).length,3);
  assert.doesNotMatch(html,/data-entry-case=|Create sourcing brief|brief-entry-recent/);
});

test('Brief creates sourcing cases while specialists keep their own task entry',()=>{
  for(const {stage} of AGENTS){
    const html=renderAgentLobby([],stage,{}, {goal_first_entry:true});
    assert.match(html,new RegExp(`data-agent-new="${stage}"`));
    assert.match(html,new RegExp(`data-agent-existing="${stage}"`));
    assert.equal((html.match(/id="agent-direct-form"/g)||[]).length,1);
    assert.match(html,stage==='research' ? /id="agent-direct-form"[^>]*data-research-entry/ : /id="agent-direct-form"[^>]*data-specialist-entry/);
    if(stage!=='brief')assert.doesNotMatch(html,/New sourcing case|Start a sourcing case/);
  }
  assert.match(renderAgentLobby([],'research'),/id="agent-direct-form"/);
});

function controller(t,{uploadFails=false,createFailsOnce=false,canPrepare=true,onResearchReady}={}) {
  const previous=globalThis.document;
  globalThis.document={createElement:()=>({setAttribute(){},addEventListener(){}}),getElementById:()=>null};
  t.after(()=>{globalThis.document=previous;});
  const events=[],keys=[],bodies=[],caseOpens=[],refreshes=[],data={id:'case-example',brief_assistance:{can_send:canPrepare},goal_first:{draft_version:1,input_version:1}};
  let creates=0;
  const api={
    async createSourcing(body){events.push('create');keys.push(body.request_key);bodies.push(body);if(createFailsOnce&&++creates===1)throw new Error('Connection interrupted');return {id:data.id};},
    async uploadDocument(id,file){events.push('upload');if(uploadFails)throw new Error('Upload interrupted');return {id:'doc-one',extraction_status:'extracted'};},
    async finalizeGoalInputs(id,body){events.push('settle');assert.deepEqual(body.document_ids,['doc-one']);},
    async prepareGoal(){events.push('prepare');},
  };
  const bound=bindGoalFirst({api,getCase:()=>data,openCase:async(id,view,_navigate,_supplier,_target,options)=>{
    events.push('open:'+view);caseOpens.push(options);
  },refresh:async options=>{events.push('refresh');refreshes.push(options);},
    notice:()=>events.push('notice'),onCreated:()=>events.push('created'),onResearchReady});
  return {bound,events,keys,bodies,caseOpens,refreshes};
}

test('entry opens the same Brief case before preparation and has no modal operation',async t=>{
  const {bound,events}=controller(t);
  await bound.start('Example sourcing goal');
  assert.deepEqual(events,['create','open:agent-brief','created','prepare','refresh']);
});

test('optional uploads settle before preparation; a failed upload retains the case and stops preparation',async t=>{
  const files=[{name:'context.txt',size:10,lastModified:1}];
  const good=controller(t);
  await good.bound.start('Example sourcing goal',files);
  assert.deepEqual(good.events,['create','open:agent-brief','created','upload','refresh','settle','refresh','prepare','refresh']);
  const failed=controller(t,{uploadFails:true});
  await failed.bound.start('Example sourcing goal',files);
  assert.deepEqual(failed.events,['create','open:agent-brief','created','upload','refresh','notice']);
});

test('an uncertain create retry retains its key; a new completed case receives a new key',async t=>{
  const {bound,keys}=controller(t,{createFailsOnce:true});
  await assert.rejects(bound.start('Example sourcing goal'),/Connection interrupted/);
  await bound.start('Example sourcing goal');
  assert.equal(keys[0],keys[1]);
  await bound.start('Another sourcing goal');
  assert.notEqual(keys[1],keys[2]);
});


test('unsettled documents can be reviewed in the selected specialist workspace',()=>{
  const data={goal_first:{input_state:'awaiting_inputs'},documents:[{id:'doc',filename:'scope.docx',extraction_status:'failed'}]};
  const html=renderGoalInputSettlement(data,'research');
  assert.match(html,/id="goal-inputs-form" data-agent="research"/);
  assert.match(html,/scope\.docx/);
  assert.match(html,/continue_without_failed/);
  data.goal_first.input_state='ready';assert.equal(renderGoalInputSettlement(data,'research'),'');
});

test('every specialist saves through the same case contract without starting AI automatically',async t=>{
  for(const stage of ['research','qualification','comparison','outreach']){
    const {bound,events,bodies}=controller(t);
    await bound.start('A specialist sourcing request',[],stage,'specialist_task','specialist');
    const expected=['create','open:agent-'+stage,'created'];
    if(stage!=='research')expected.push('refresh');
    assert.deepEqual(events,expected);
    assert.equal(bodies[0].entry_capability,stage);assert.equal(bodies[0].entry_intent,'specialist_task');
  }
});

test('the new Explore task and an accepted local checkpoint defer only the case list',async t=>{
  const {bound,events,caseOpens,refreshes}=controller(t,{onResearchReady:async()=>true});
  await bound.start('A reviewed sourcing request in Abu Dhabi',[],'research','specialist_task','specialist');
  assert.deepEqual(events,['create','open:agent-research','created','refresh']);
  assert.deepEqual(caseOpens,[{deferCaseList:true}]);
  assert.deepEqual(refreshes,[{deferCaseList:true}]);
});
test('invalid attachment selection cannot create a case',async t=>{
  const {bound,events}=controller(t);
  await assert.rejects(bound.start('Example',Array(9).fill({size:1})),/up to 8/);
  await assert.rejects(bound.start('Example',[{size:26*1024*1024}]),/25 MB/);
  assert.deepEqual(events,[]);
});

test('missing local permission keeps the first message and presents inline review rather than a false AI failure',()=>{
  const data={id:'example',status:'active',requirements:{requirements:[]},goal_first:{
    original_goal:'Example unique sourcing request',draft_version:2,control_state:'active',input_state:'ready',facts:[{id:'fact-original',key:'goal',value:'Example unique sourcing request',sources:[{kind:'goal'}]}],questions:[],statements:[],preparations:[],
    progress:{status:'needs_confirmation',label:'Confirm a research scope',detail:'Review scope'},research_scope:{confirmed:false},
  }};
  data.brief_assistance={can_send:false,blockers:[{code:'provider_permission'}],permission_review:{can_approve:true,provider:'fixture.example',model:'fixture',task:'intake',source_digest:'digest',provider_binding:'binding'}};
  const html=renderGoalWorkspace(data);
  assert.equal((html.match(/Example unique sourcing request/g)||[]).length,1);
  assert.match(html,/Allow and prepare brief/);
  assert.match(renderBriefDetails(data,data.goal_first.progress),/data-goal-action="add-fact"/);
  assert.doesNotMatch(html,/AI preparation is unavailable|goal-research-next|Reply setup|Save context ↑/);
  assert.match(html,/aria-label="Send message"/);
  const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');
  assert.doesNotMatch(source,/showModal|createElement\('dialog'\)/);
});

test('first Send with no local permission creates the case but does not record a failed preparation',async t=>{
  const {bound,events}=controller(t,{canPrepare:false});
  await bound.start('Example sourcing goal');
  assert.deepEqual(events,['create','open:agent-brief','created','refresh']);
});

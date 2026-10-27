import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderGoalEntry,renderRecentSourcing} from '../src/cases/sourcing-entry.js';
import {bindGoalFirst,renderGoalWorkspace} from '../src/cases/goal-first.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';
import {AGENTS,renderAgentLobby} from '../src/agents/workspace.js';

test('new sourcing belongs to Brief with one form and concrete optional examples',()=>{
  const html=renderGoalEntry();
  assert.match(html,/Sourcing Brief Agent/);
  assert.equal((html.match(/<form\b/g)||[]).length,1);
  assert.equal((html.match(/type="submit"/g)||[]).length,1);
  assert.match(html,/Create sourcing brief/);
  assert.equal((html.match(/data-entry-example=/g)||[]).length,3);
  assert.doesNotMatch(html,/<dialog|Start a task|name="(?:category|jurisdiction|mandate)"/);
  assert.equal(workspaceHeading({page:'brief-entry'}).title,'Sourcing Brief Agent');
  assert.equal(workspaceHeading({page:'case',tab:'agent-brief',current:{goal_first:{},display_reference:'PR-1'}}).title,'Sourcing Brief Agent');
});

test('recent entry work is bounded, sorted, escaped and excludes fixture records',()=>{
  const html=renderRecentSourcing([
    {id:'fixture',title:'Fixture',data_label:'development_fixture',updated_at:'2026-11-01'},
    ...[1,2,3,4].map(n=>({id:'case'+n,title:n===4?'<script>Title</script>':'Case '+n,updated_at:'2026-10-2'+n})),
  ]);
  assert.doesNotMatch(html,/Fixture|case1|<script>/);
  assert.match(html,/&lt;script&gt;Title/);
  assert.equal((html.match(/data-entry-case=/g)||[]).length,3);
  assert.ok(html.indexOf('case4')<html.indexOf('case3'));
});

test('all specialist new-case actions lead to Brief while existing-case access stays local',()=>{
  for(const {stage} of AGENTS){
    const html=renderAgentLobby([],stage,{}, {goal_first_entry:true});
    assert.match(html,/data-agent-new="brief"/);
    assert.match(html,new RegExp(`data-agent-existing="${stage}"`));
    assert.doesNotMatch(html,/id="agent-direct-form"|Start a task/);
  }
  assert.match(renderAgentLobby([],'research'),/id="agent-direct-form"/);
});

function controller(t,{uploadFails=false,createFailsOnce=false}={}) {
  const previous=globalThis.document;
  globalThis.document={createElement:()=>({setAttribute(){},addEventListener(){}}),getElementById:()=>null};
  t.after(()=>{globalThis.document=previous;});
  const events=[],keys=[],data={id:'case-example',goal_first:{draft_version:1,input_version:1}};
  let creates=0;
  const api={
    async createSourcing(body){events.push('create');keys.push(body.request_key);if(createFailsOnce&&++creates===1)throw new Error('Connection interrupted');return {id:data.id};},
    async uploadDocument(id,file){events.push('upload');if(uploadFails)throw new Error('Upload interrupted');return {id:'doc-one',extraction_status:'extracted'};},
    async finalizeGoalInputs(id,body){events.push('settle');assert.deepEqual(body.document_ids,['doc-one']);},
    async prepareGoal(){events.push('prepare');},
  };
  const bound=bindGoalFirst({api,getCase:()=>data,openCase:async(id,view)=>events.push('open:'+view),refresh:async()=>events.push('refresh'),notice:()=>events.push('notice'),onCreated:()=>events.push('created')});
  return {bound,events,keys};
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

test('invalid attachment selection cannot create a case',async t=>{
  const {bound,events}=controller(t);
  await assert.rejects(bound.start('Example',Array(9).fill({size:1})),/up to 8/);
  await assert.rejects(bound.start('Example',[{size:26*1024*1024}]),/25 MB/);
  assert.deepEqual(events,[]);
});

test('fallback keeps the exact request once and promotes manual brief editing over research',()=>{
  const data={id:'example',status:'active',requirements:{requirements:[]},goal_first:{
    original_goal:'Example unique sourcing request',draft_version:2,control_state:'active',input_state:'ready',facts:[{id:'fact-original',key:'goal',value:'Example unique sourcing request',sources:[{kind:'goal'}]}],questions:[],statements:[],preparations:[{status:'fallback',result:{notice:'Unavailable'}}],
    progress:{status:'needs_confirmation',label:'Confirm a research scope',detail:'Review scope'},research_scope:{confirmed:false},
  }};
  const html=renderGoalWorkspace(data);
  assert.equal((html.match(/Example unique sourcing request/g)||[]).length,1);
  assert.match(html,/AI preparation is unavailable/);
  assert.match(html,/>Add a requirement<\/button>/);
  assert.doesNotMatch(html,/Confirm a research scope|<details class="goal-research-next" open/);
  assert.match(html,/Save context ↑/);
  const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');
  assert.doesNotMatch(source,/showModal|createElement\('dialog'\)/);
});

import {renderWorkspaceHeader,workspaceHeading} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentConversation,renderAgentHeader,renderAgentPanel,AGENTS} from '../src/agents/workspace.js';
import {PERSONAS,personaFor,personaDialog,agentAvatar} from '../src/agents/personas.js';
const data={id:'case',description:'Two photographers for five hours',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],evidence:[],documents:[]};
test('each agent expands a natural-language workspace inside Command with one roster',()=>{
 for(const agent of AGENTS){const html=renderWorkspaceHeader()+renderSourcingDesk([],{agent:agent.stage});assert.match(html,/agent-conversation-lobby/);assert.match(html,/New conversation/);assert.match(html,/command-map-canvas/);assert.match(html,/command-agent-panel/);assert.match(html,/aria-controls="command-agent-panel" aria-expanded="true"/);assert.match(html,/agent-workspace-nav/);assert.equal((html.match(/<h1/g)||[]).length,1);assert.match(html,/class="avatar-edit-icon"/);}
 assert.match(renderSourcingDesk([]),/command-map-canvas/);
});
test('saved conversation escapes content, retains failed turns and identifies earlier context',()=>{
 const html=renderAgentConversation({...data,agent_conversations:[{agent:'brief',message:'<script>x</script>',reply:'A suggestion',source_ids:[],status:'succeeded',is_stale:true,model:{label:'Development replay'},created_at:'today'},{agent:'brief',message:'Retry',status:'failed',error:'No model'}]},'brief');
 assert.match(html,/&lt;script&gt;/);assert.match(html,/Earlier context/);assert.match(html,/Reply unavailable/);assert.match(html,/2 \/ 20/);assert.doesNotMatch(html,/<script>/);
 assert.match(renderAgentConversation({...data,status:'stopped'},'brief'),/disabled/);
});
test('personas remain optional and never replace a specialist role name',()=>{
 assert.equal(PERSONAS.length,15);assert.equal(personaFor('brief').name,'Reem');
 assert.equal(personaFor('brief',{agent_personas:{brief:'role'}}),null);
 const values={agent_personas:{brief:'gen-2'}};
 assert.equal(personaFor('brief',values).name,'Reem');
 assert.match(renderAgentHeader(data,'brief',values),/saqr-reem.webp/);
 assert.match(renderAgentHeader(data,'brief',values),/Sourcing Brief Agent/);
 assert.match(personaDialog(AGENTS[0],values),/data-persona-choice="gen-2"[^>]+aria-pressed="true"/);
});

test('compact avatar edges follow the selected cutout across roles and leave other portraits unchanged',()=>{
 for(const stage of AGENTS.map(agent=>agent.stage)){
  for(const [selection,edge] of [['gen-6','flat'],['gen-7','flat'],['gen-9','flat'],['gen-11','flat'],['gen-5','natural']]){
   const values={agent_personas:{[stage]:selection}};
   const html=agentAvatar(stage,values,'compact-photo');
   assert.match(html,new RegExp(`data-avatar-edge="${edge}"`));
   assert.ok(html.includes(personaFor(stage,values).src));
   const inset=Number(html.match(/--avatar-bottom-inset:([^;"]+)/)?.[1]);
   assert.ok(Number.isFinite(inset)&&inset>=0&&inset<.1);
   if(selection==='gen-6')assert.equal(inset,13/267);
   const leftInset=Number(html.match(/--avatar-left-inset:([^;"]+)/)?.[1]);
   assert.ok(Number.isFinite(leftInset)&&leftInset>0&&leftInset<.1);
   if(selection==='gen-7')assert.equal(leftInset,8/267);
   assert.doesNotMatch(agentAvatar(stage,values,'reply-avatar'),/data-avatar-edge|--avatar-(?:bottom|left)-inset/);
  }
  assert.doesNotMatch(agentAvatar(stage,{agent_personas:{[stage]:'role'}},'compact-photo'),/data-avatar-edge|--avatar-(?:bottom|left)-inset/);
 }
});

test('inline agent panel reuses the saved case host without a second launcher',()=>{
 const html=renderSourcingDesk([],{agent:'research',agentCase:true});
 assert.match(html,/id="command-agent-content"><\/div>/);
 assert.doesNotMatch(html,/agent-direct-form/);
 assert.match(html,/Close agent workspace/);
 assert.match(renderAgentPanel([],'all'),/hidden/);
 const themed=renderAgentPanel([],'brief',{agent_personas:{brief:'gen-2'}});
 assert.match(themed,/saqr-reem.webp/);
 assert.match(themed,/id="agent-start-heading" tabindex="-1"/);
});

test('opening a specialist retains unrelated recorded cases in the Command dashboard',()=>{
 const html=renderSourcingDesk([{...data,title:'Photography',category:'media',supplier_count:0}],{agent:'qualification'});
 assert.match(html,/Browse 1 recorded cases/);
 assert.match(html,/Photography/);
 assert.match(html,/command-map-canvas/);
});


test('five printed badges retain role identity, purpose help and recorded status',()=>{
 const html=renderSourcingDesk([]);
 for(const persona of PERSONAS.filter(item=>item.stage)){
  assert.equal(personaFor(persona.stage).name,persona.name);
  assert.doesNotMatch(html,new RegExp(`>${persona.name}<`));
  assert.match(html,new RegExp(persona.src));
 }
 assert.equal((html.match(/class="specialist-avatar compact-photo"/g)||[]).length,5);
 const captions=[...html.matchAll(/class="badge-caption">([\s\S]*?)<\/p>/g)].map(([,content])=>content.replace(/<[^>]+>/g,''));
 for(const agent of AGENTS)assert.ok(captions.includes(agent.name.replaceAll('&','&amp;')));
 assert.equal((html.match(/class="compact-title" title=/g)||[]).length,5);
 assert.match(html,/Open a workspace to start/);
 assert.doesNotMatch(html,/>(?:AUTONOMY|L3|Idle)</);
});

test('persona choices can cross roles, and discontinued choices use the mapped portrait',()=>{
 assert.equal(personaFor('comparison',{agent_personas:{comparison:'gen-2'}}).name,'Reem');
 assert.equal(personaFor('research',{agent_personas:{research:'gen-20'}}).name,'Emma');
 assert.equal(personaFor('unknown'),null);
 const html=personaDialog(AGENTS[1],{agent_personas:{research:'role'}});
 assert.equal((html.match(/data-persona-choice=/g)||[]).length,16);
 assert.match(html,/data-persona-choice="role"[^>]*aria-pressed="true"/);
 assert.match(html,/Suggested/);
 assert.doesNotMatch(html,/av-gen-/);
});


test('15 portrait choices include Emirati and Levantine men and women',()=>{
 assert.equal(new Set(PERSONAS.map(item=>item.id)).size,15);
 assert.equal(new Set(PERSONAS.map(item=>item.src)).size,15);
 const html=personaDialog(AGENTS[0]);
 for(const detail of ['Emirati man','Emirati woman','Levantine man','Levantine woman'])assert.match(html,new RegExp(detail));
 assert.equal((html.match(/<img /g)||[]).length,15);
 assert.equal((html.match(/aria-pressed="true"/g)||[]).length,1);
 for(const [index,persona] of PERSONAS.entries()){
  assert.ok(html.includes(`<strong>Avatar ${String(index+1).padStart(2,'0')}</strong>`));
  assert.doesNotMatch(html.replace(/<[^>]*>/g,' '),new RegExp(`\\b${persona.name}\\b`));
 }
});

test('every selectable portrait resolves to a local transparent WebP asset',()=>{
 for(const persona of PERSONAS){
  const image=readFileSync(new URL('../'+persona.src.slice(1),import.meta.url));
  assert.equal(image.subarray(0,4).toString(),'RIFF',persona.name);
  assert.equal(image.subarray(8,16).toString(),'WEBPVP8X',persona.name);
  assert.ok(image[20]&0x10,`${persona.name} needs transparent alpha`);
 }
});

import {ownerOf,capabilityOf,roleLabel} from '../src/agents/roles.js';
import {renderWorkspaceHeader,workspaceHeading} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentConversation,renderAgentHeader,renderAgentPanel,AGENTS} from '../src/agents/workspace.js';
import {renderResearch} from '../src/agents/research.js';
import {PERSONAS,personaFor,personaDialog,agentAvatar} from '../src/agents/personas.js';
const data={id:'case',description:'Two photographers for five hours',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],evidence:[],documents:[]};
test('each agent selects its natural-language workspace inside Command with one roster',()=>{
 for(const agent of AGENTS){const html=renderWorkspaceHeader()+renderSourcingDesk([],{agent:agent.stage});assert.match(html,/agent-conversation-lobby/);assert.match(html,/\+ New /);assert.match(html,/command-map-canvas/);assert.match(html,/command-agent-panel/);assert.match(html,/aria-controls="command-agent-panel" aria-current="true"/);assert.doesNotMatch(html,/agent-workspace-nav/);assert.equal((html.match(/class="badge-launch"/g)||[]).length,4);assert.equal((html.match(/<h1/g)||[]).length,1);assert.match(html,/class="avatar-edit-icon"/);}
 assert.match(renderSourcingDesk([]),/command-map-canvas/);
});
test('saved conversation escapes content, retains failed turns and identifies earlier context',()=>{
 const html=renderAgentConversation({...data,agent_conversations:[{agent:'brief',message:'<script>x</script>',reply:'A suggestion',source_ids:[],status:'succeeded',is_stale:true,model:{label:'Development replay'},created_at:'today'},{agent:'brief',message:'Retry',status:'failed',error:'No model'}]},'brief');
 assert.match(html,/&lt;script&gt;/);assert.match(html,/Earlier context/);assert.match(html,/Reply unavailable/);assert.doesNotMatch(html,/Conversation limit reached/);assert.doesNotMatch(html,/<script>/);
 assert.match(renderAgentConversation({...data,status:'stopped'},'brief'),/disabled/);
});
test('personas remain optional and never replace a specialist role name',()=>{
 assert.equal(PERSONAS.length,15);assert.equal(personaFor('brief').name,'Reem');
 assert.equal(personaFor('brief',{agent_personas:{brief:'role'}}),null);
 const values={agent_personas:{brief:'gen-2'}};
 assert.equal(personaFor('brief',values).name,'Reem');
 assert.match(renderAgentHeader(data,'brief',values),/saqr-reem-workspace-v2.webp/);
 assert.match(renderAgentHeader(data,'brief',values),/Sourcing Lead/);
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
 assert.match(html,/id="agent-open-case-slot" class="agent-open-case-slot"><\/div>/);
 assert.doesNotMatch(html,/agent-direct-form/);
 assert.match(html,/class="command-workspace-heading"/);
 assert.match(renderAgentPanel([],'all'),/hidden/);
 const themed=renderAgentPanel([],'brief',{agent_personas:{brief:'gen-2'}});
 assert.match(themed,/saqr-reem-workspace-v2.webp/);
 assert.match(themed,/id="agent-start-heading" tabindex="-1"/);
});

test('opening a specialist retains unrelated recorded cases in the Command dashboard',()=>{
 const html=renderSourcingDesk([{...data,title:'Photography',category:'media',supplier_count:0}],{agent:'qualification'});
 assert.match(html,/Browse 1 recorded cases/);
 assert.match(html,/Photography/);
 assert.match(html,/command-map-canvas/);
});


test('four printed badges retain role identity, purpose help and recorded status',()=>{
 const html=renderSourcingDesk([]);
 for(const persona of PERSONAS.filter(item=>item.stage&&item.stage!=='qualification')){
  assert.equal(personaFor(persona.stage).name,persona.name);
  assert.doesNotMatch(html,new RegExp(`>${persona.name}<`));
  assert.match(html,new RegExp(persona.src));
 }
 assert.equal((html.match(/class="specialist-avatar compact-photo"/g)||[]).length,4);
 const captions=[...html.matchAll(/class="badge-caption">([\s\S]*?)<\/p>/g)].map(([,content])=>content.replace(/<[^>]+>/g,''));
 for(const agent of AGENTS)assert.ok(captions.includes(agent.name.replaceAll('&','&amp;')));
 assert.equal((html.match(/class="compact-title" title=/g)||[]).length,4);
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


test('all five case conversations keep one accessible heading and the existing composer',()=>{
 for(const {stage,name} of AGENTS){
  const html=stage==='research'?renderResearch(data,{model_configured:true}):renderAgentConversation(data,stage,{model_configured:true});
  const title = name.replaceAll("&","&amp;") + ' chat';
  const heading = stage==='research' ? `<h2 id="agent-heading" tabindex="-1">${title}</h2>` : `<h3>${title}</h3>`;
  assert.equal(html.split(heading).length,2);
  if (stage==='research') assert.match(html, /aria-labelledby="agent-heading"/);
  assert.match(html,/texting-conversation/);
  assert.match(html,new RegExp(`aria-describedby="${stage}-conversation-help"`));
  assert.match(html,new RegExp(`id="${stage}-conversation-help" class="saved-search-hint" role="tooltip"`));
  assert.match(html,/Enter sends; Shift\+Enter adds a line/);
  assert.match(html,stage==='research'?/id="research-prepare-form"/:/id="agent-conversation-form"/);
  assert.match(html,/name="message" required minlength="3" maxlength="4000"/);
  assert.equal((html.match(/aria-label="Send message"/g)||[]).length,1);
  assert.doesNotMatch(html,/agent-workspace-nav/);
 }
});


test('a new agent task opts into first-reply titling while an explicit title is preserved',()=>{
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
 const start=source.indexOf('async function startAgentTask(');
 const end=source.indexOf('function toggleAgentStart(',start);
 for(const {stage} of AGENTS)for(const title of ['', 'My chosen title']){
  let submit,payload;
  const ctx=vm.createContext({ownerOf,capabilityOf,roleLabel,$:()=>({addEventListener:(_name,handler)=>submit=handler}),state:{busy:false},handleSavedSearchSubmit:()=>false,
   FormData:class{get(name){return {title,description:'i need 20 laptops 2 mouses and 2 keyboard',jurisdiction:''}[name];}},
   api:{createCase:value=>{payload=value;return {then:()=>({catch:()=>({finally:()=>{}})})};}}});
  vm.runInContext(source.slice(start,end),ctx);
  ctx.startAgentTask({id:'agent-direct-form',dataset:{agent:stage}},{disabled:false});
  assert.equal(payload.auto_title,!title);assert.equal(payload.entry_agent,ownerOf(stage));
  assert.equal(payload.description,'i need 20 laptops 2 mouses and 2 keyboard');
  assert.equal(payload.title,title||payload.description);
 }
});


test('withheld source replies explain the outcome and retain exact recorded usage in chat',()=>{
 const turn={agent:'qualification',id:'turn',message:'What evidence is missing?',status:'failed',error:'The reply cited an unavailable source. Your message is saved; no case facts were changed.',model:{input_units:1965,output_units:976,model_id:'fixture'},created_at:'2026-10-28T00:00:00Z'};
 const before=JSON.stringify(turn);
 const html=renderAgentConversation({...data,agent_conversations:[turn]},'qualification');
 assert.match(html,/source references did not pass validation/);assert.match(html,/1,965 in · 976 out/);
 assert.doesNotMatch(html,/unanswered request may still have a charge|<details|<summary/);
 assert.equal(JSON.stringify(turn),before);
 const unknown=renderAgentConversation({...data,agent_conversations:[{...turn,model:{}}]},'qualification');
 assert.match(unknown,/Usage not reported/);assert.doesNotMatch(unknown,/0 in|0 out/);
 const unsent=renderAgentConversation({...data,agent_conversations:[{...turn,model:{not_sent:true}}]},'qualification');
 assert.match(unsent,/No provider request/);
});

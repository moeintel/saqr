import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {renderAssistant} from '../src/components/assistant-presence.js';
import {renderK2Brand} from '../src/components/k2-brand.js';
import {PERSONAS,avatarTheme,agentAvatar,personaDialog} from '../src/agents/personas.js';
import {badgeAvatarTheme} from '../src/agents/badges.js';
import {AGENTS,renderAgentHeader,renderAgentConversation} from '../src/agents/workspace.js';
import {researchActionLabel,researchStep,renderResearch} from '../src/agents/research.js';
const health={model_configured:true,model:'IFM/K2-Horizon-35B'};
const data={title:'A question',description:'What does a brief include?',status:'active',suppliers:[],evidence:[],documents:[],requirements:{requirements:[]}};
test('all workspace variants follow the selected identity while originals remain in badges, replies and the chooser',()=>{
 assert.equal(new Set(PERSONAS.map(persona=>persona.workspaceSrc)).size,PERSONAS.length);
 for(const persona of PERSONAS){
  assert.ok(persona.workspaceSrc);assert.notEqual(persona.workspaceSrc,persona.src);
  assert.ok(existsSync(new URL(`..${persona.workspaceSrc}`,import.meta.url)),`${persona.name} workspace asset exists`);
  for(const agent of AGENTS){
   const values={agent_personas:{[agent.stage]:persona.id}},before=structuredClone(values);
   const workspace=agentAvatar(agent.stage,values,'workspace-photo');
   assert.ok(workspace.includes(`src="${persona.workspaceSrc}"`));
   assert.match(workspace,/data-avatar-edge="flat" style="--avatar-bottom-inset:0;/);
   for(const context of ['compact-photo','reply-avatar','avatar-small']){
    const html=agentAvatar(agent.stage,values,context);
    assert.ok(html.includes(`src="${persona.src}"`));assert.ok(!html.includes(persona.workspaceSrc));
   }
   const picker=personaDialog(agent,values);
   assert.ok(picker.includes(`src="${persona.src}"`));assert.ok(!picker.includes(persona.workspaceSrc));
   assert.ok(picker.includes(`data-persona-choice="${persona.id}" data-persona-stage="${agent.stage}" aria-pressed="true"`));
   assert.deepEqual(values,before);
  }
 }
 for(const agent of AGENTS){
  const suggested=PERSONAS.find(persona=>persona.stage===(agent.stage==='qualification'?'research':agent.stage));
  assert.ok(agentAvatar(agent.stage,{},'workspace-photo').includes(`src="${suggested.workspaceSrc}"`));
  assert.doesNotMatch(agentAvatar(agent.stage,{agent_personas:{[agent.stage]:'role'}},'workspace-photo'),/<img/);
 }
});
test('every Horizon patch follows the chosen outfit and keeps the actual model separately inspectable',()=>{
 for(const agent of AGENTS)for(const persona of PERSONAS){
  const values={agent_personas:{[agent.stage]:persona.id}},theme=avatarTheme(agent.stage,values);
  assert.equal(theme,badgeAvatarTheme(agent.stage,values));
  const patch=renderK2Brand(health,{stage:agent.stage,values});
  assert.match(patch,/Powered by K2 Horizon/);assert.ok(patch.includes(`data-avatar-theme="${theme}"`));assert.ok(patch.includes(`data-agent-brand="${agent.stage}"`));assert.match(patch,/title="IFM\/K2-Horizon-35B"/);assert.doesNotMatch(patch,/<img/);
 }
 assert.match(renderK2Brand(health,{stage:'brief',values:{agent_personas:{brief:'role'}}}),/data-avatar-theme="role"/);
 assert.doesNotMatch(renderK2Brand({...health,model:'A different runtime'}),/K2 Horizon/);
 assert.doesNotMatch(renderK2Brand({...health,model_configured:false}),/K2 Horizon/);
 assert.doesNotMatch(renderK2Brand({...health,model:'K2"><script>x</script>'},{theme:'"><script>x</script>'}),/<script>/);
});
test('a general question shows reply preparation in every chat, never a guessed specialist task',()=>{
 for(const agent of AGENTS.filter(a=>a.stage!=='research')){
  const turn={agent:agent.stage,message:'What does this mean?',status:'pending',created_at:new Date().toISOString()};
  const header=renderAgentHeader({...data,agent_conversations:[turn]},agent.stage,{},health);
  const chat=renderAgentConversation({...data,agent_conversations:[turn]},agent.stage,health);
  assert.match(header,/Preparing a reply/);assert.match(chat,/Preparing a reply/);
  assert.doesNotMatch(chat,/Shaping your brief|Reviewing recorded|Preparing supplier wording/);
  assert.equal((chat.match(/class="reply-identity"/g)||[]).length,1);
 }
});
test('research heading and saved trace name the recorded request and expose its actual query or URL',()=>{
 for(const [kind,input,label] of [['search',{query:'event companies Abu Dhabi'},'Searching permitted local information'],['read',{url:'https://supplier.example/services'},'Reading a source'],['map',{url:'https://supplier.example'},'Exploring a website'],['model',{task:'research_plan'},'Planning the next research step'],['model',{task:'research_intake'},'Interpreting your research request']]){
  const action={kind,input,status:'running',started_at:'2026-10-11T00:00:00Z',result:{}};
  assert.equal(researchActionLabel(action),label);
  const header=renderAgentHeader({...data,research:{status:'running',actions:[action]}},'research',{},health);
  assert.ok(header.includes(label));const trace=researchStep(action);assert.ok(trace.includes(label));assert.match(trace,/In progress/);
  if(input.query||input.url)assert.ok(trace.includes(input.query||input.url));
  assert.match(researchStep({...action,status:'completed'}),/Saved/);assert.match(researchStep({...action,status:'failed'}),/Needs review/);
 }
});

test('saved reply credit prefers its recorded model identity over a generic display label',()=>{
 const turn={agent:'brief',message:'A question',reply:'A saved answer',status:'succeeded',created_at:'2026-10-11T00:00:00Z',model:{label:'Saved language assistance',model_id:'IFM/K2-Horizon-35B'}};
 const html=renderAgentConversation({...data,agent_conversations:[turn]},'brief',health);
 assert.match(html,/title="IFM\/K2-Horizon-35B"/);assert.match(html,/chat-model[^>]*>K2 Horizon/);
 const different=renderAgentConversation({...data,agent_conversations:[{...turn,model:{label:'Powered by K2',model_id:'Other-runtime'}}]},'brief',health);
 assert.doesNotMatch(different,/Powered by K2 Horizon/);assert.match(different,/Other-runtime/);
});

test('a running research notice follows the actual action even if its earlier queue reason remains saved',()=>{
 const research={status:'running',reason:'Research is queued.',actions:[{kind:'read',status:'running',input:{url:'https://supplier.example'},result:{}}],state:{goal:'Photography',conversation:[],limits:{max_requests:12}},usage:{requests:2}};
 const html=renderResearch({...data,research},health);
 assert.match(html,/Reading a source\. Results appear as they are saved\./);assert.doesNotMatch(html,/Research is queued\./);
 const header=renderAgentHeader({...data,status:'stopped',research},'research',{},health);
 assert.doesNotMatch(header,/data-work-state="working"/);assert.match(header,/Saved case · work stopped/);
 const stopped=renderResearch({...data,status:'stopped',research},health);
 assert.doesNotMatch(stopped,/>Pause research<|>Stop research</);
});

test('the case companions also take their patch colour from their existing clothing',()=>{
 assert.match(renderAssistant({drafts:[]},'mira',health),/data-avatar-theme="emerald"/);
 assert.match(renderAssistant({drafts:[]},'rami',health),/data-avatar-theme="prussian"/);
});

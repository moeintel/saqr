import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {sendOnEnter,renderPending} from '../src/agents/conversation.js';
import {agentAvatar,avatarEdit,replyIdentity} from '../src/agents/personas.js';
import {renderAgentConversation,renderAgentHeader,AGENTS} from '../src/agents/workspace.js';
import {renderResearch} from '../src/agents/research.js';
import {renderK2Brand} from '../src/components/k2-brand.js';
const data={description:'Two photographers for five hours',title:'Photography',status:'active',suppliers:[],evidence:[],documents:[],requirements:{requirements:[]}};
function key(changes={},formId='agent-conversation-form') {
 let sent=0,prevented=0;const button={disabled:false};
 const form={id:formId,querySelector:()=>button,reportValidity:()=>true,requestSubmit:b=>{assert.equal(b,button);sent++;}};
 const event={key:'Enter',target:{tagName:'TEXTAREA',form,disabled:false},preventDefault:()=>prevented++,...changes};
 return {event,form,button,result:()=>({sent,prevented})};
}
test('Enter submits every chat composer once through the existing validated submit path',()=>{
 for(const id of ['agent-direct-form','agent-conversation-form','research-prepare-form','goal-start-form','goal-chat-form']){const k=key({},id);assert.equal(sendOnEnter(k.event),true);assert.deepEqual(k.result(),{sent:1,prevented:1});}
});
test('saved Research Enter submission prevents native navigation before async routing', async () => {
 const app = readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
 const source = app.replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const context = vm.createContext({window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],FormData});
 vm.runInContext(source + `
   state.current = {id:'saved-case',goal_first:{}};
   goalFirst = {submit:async () => false};
   startResearchRequest = async (_form,_button,message) => {this.researchMessage = message;};
   this.submit = contentSubmit;
 `, context);
 const submitEvent = new Event('submit',{cancelable:true});
 const form = {id:'research-fresh-form'};
 Object.defineProperties(submitEvent,{target:{value:form},submitter:{value:{}}});
 context.FormData = class {
   get(name) { assert.equal(name,'message'); return 'hi'; }
 };
 const submission = context.submit(submitEvent);
 assert.equal(submitEvent.defaultPrevented,true);
 await submission;
 assert.equal(context.researchMessage,'hi');
});
test('newline, input composition, shortcuts, non-chat fields and held Enter do not send',()=>{
 for(const changes of [{shiftKey:true},{isComposing:true},{keyCode:229},{ctrlKey:true},{metaKey:true},{repeat:true},{key:'a'}]){const k=key(changes);sendOnEnter(k.event);assert.equal(k.result().sent,0);}
 const k=key({},'agent-brief-form');sendOnEnter(k.event);assert.deepEqual(k.result(),{sent:0,prevented:0});
});
test('busy, disabled and invalid composers cannot send',()=>{
 for(const block of ['busy','input','button','invalid']){const k=key();if(block==='input')k.event.target.disabled=true;if(block==='button')k.button.disabled=true;if(block==='invalid')k.form.reportValidity=()=>false;sendOnEnter(k.event,block==='busy');assert.deepEqual(k.result(),{sent:0,prevented:1});}
});
test('avatar images are passive and only the small icon is an editing control',()=>{
 for(const a of AGENTS){assert.doesNotMatch(agentAvatar(a.stage),/data-agent-persona=|<button/);const icon=avatarEdit(a.stage,a.name);assert.match(icon,/<svg/);assert.match(icon,/aria-label="Change/);assert.doesNotMatch(icon,/>Edit avatar</);}
 const css=readFileSync(new URL('../src/agents/badges.css',import.meta.url),'utf8');assert.doesNotMatch(css,/\.edit-avatar/);
});
test('the chosen portrait follows each agent into its header, replies and real pending request',()=>{
 const values={agent_personas:Object.fromEntries(AGENTS.map(a=>[a.stage,'gen-7']))};
 for(const a of AGENTS){
  const turn={agent:a.stage,message:'Help me clarify this',reply:'A saved reply',status:'succeeded',source_ids:[],created_at:'2026-10-11T00:00:00Z'};
  assert.match(renderAgentHeader(data,a.stage,values),/saqr-maryam-workspace-v2.webp/);
  for(const html of [replyIdentity(a.stage,values),renderPending('Preparing',a.stage,values),renderAgentConversation({...data,agent_conversations:[turn]},a.stage,{},null,values)])assert.match(html,/saqr-maryam.webp/);
 }
 const html=renderResearch({...data,research:{status:'needs_detail',state:{conversation:[{role:'assistant',text:'Which city?'}],limits:{max_requests:12}},actions:[],usage:{requests:1}}},{model_configured:true},values);assert.match(html,/reply-avatar[^]*saqr-maryam.webp/);
});
test('typing has three dots and an honest label, with no simulated reasoning or unsafe markup',()=>{
 const html=renderPending('<script>x</script>','brief');assert.equal((html.match(/<i><\/i>/g)||[]).length,3);assert.match(html,/role="status"/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>/);
 const css=readFileSync(new URL('../src/agents/conversation.css',import.meta.url),'utf8');assert.match(css,/html:not\(\.reduced-motion\).*\.typing-dots i/);assert.match(css,/@media\(prefers-reduced-motion:reduce\).*\.typing-dots i/);
});
test('K2 attribution uses the chosen Horizon patch without claiming a connection when unavailable',()=>{
 assert.match(renderK2Brand({model_configured:true,model:'IFM K2 Horizon'}),/Powered by K2 Horizon/);assert.doesNotMatch(renderK2Brand({model_configured:false}),/<img/);assert.doesNotMatch(renderK2Brand({model_configured:true,model:'Other model'}),/Powered by K2/);
});

test('failed research is visibly attention rather than a misleading saved state',()=>{
 for(const status of ['failed','unavailable','needs_review','limit']){const html=renderAgentHeader({...data,research:{status}},'research');assert.match(html,/data-work-state="attention"/);assert.match(html,/Research needs attention/);}
 const stopped=renderAgentHeader({...data,status:'stopped',research:{status:'failed'}},'research');assert.match(stopped,/Saved case · work stopped/);assert.doesNotMatch(stopped,/data-work-state="attention"/);
});

test('saved K2 replies keep quiet attribution and their saved timestamp',()=>{
 const turn={agent:'brief',message:'A question',reply:'A reply',status:'succeeded',source_ids:[],model:{label:'Powered by K2'},created_at:'2026-10-11T00:00:00Z'};
 const html=renderAgentConversation({...data,agent_conversations:[turn]},'brief');assert.match(html,/class="chat-model"[^>]*>K2 Horizon/);assert.doesNotMatch(html,/>Powered by K2 ·/);assert.match(html,/11 Oct, 04:00/);
});

test('reply attribution is quiet while the header retains its model patch',()=>{
 const turn={agent:'brief',message:'A question',reply:'A reply',status:'succeeded',model:{model_id:'IFM/K2-Horizon-35B'},created_at:'2026-10-11T00:00:00Z'};
 const html=renderAgentConversation({...data,agent_conversations:[turn]},'brief');
 assert.match(html,/chat-caption/);assert.match(html,/title="IFM\/K2-Horizon-35B"/);assert.doesNotMatch(html,/k2-credit/);
 assert.match(renderAgentHeader(data,'brief',{}, {model_configured:true,model:'IFM/K2-Horizon-35B'}),/k2-credit/);
});

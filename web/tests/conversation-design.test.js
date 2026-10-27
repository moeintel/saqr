import test from 'node:test';
import assert from 'node:assert/strict';
import {formatReply,renderMessage,renderChatInput,sizeChatInput,markMessageArrivals,renderPending} from '../src/agents/conversation.js';
import {AGENTS,renderAgentConversation} from '../src/agents/workspace.js';
import {renderResearch} from '../src/agents/research.js';
const data={id:'case',title:'Photography',description:'Two photographers',status:'active',suppliers:[],evidence:[],documents:[],requirements:{requirements:[]}};
test('all five saved reply paths use bubbles, passive selected portraits and a single labelled send control',()=>{
 for(const agent of AGENTS){
  const message={role:'buyer',text:'Need <photography>'};
  const record=agent.stage==='research'?{...data,research:{status:'needs_detail',actions:[],usage:{requests:1},state:{conversation:[message,{role:'saqr',text:'Which city?'}],limits:{max_requests:12}}}}:{...data,agent_conversations:[{id:'turn',agent:agent.stage,status:'succeeded',message:message.text,reply:'Which city?',source_ids:[],created_at:'2026-10-11T00:00:00Z'}]};
  const values={agent_personas:{[agent.stage]:'gen-8'}};
  const html=agent.stage==='research'?renderResearch(record,{model_configured:true},values):renderAgentConversation(record,agent.stage,{model_configured:true},null,values);
  assert.equal((html.match(/class="chat-bubble"/g)||[]).length,2);assert.equal((html.match(/class="chat-send"/g)||[]).length,1);
  assert.match(html,/aria-label="Send message"/);assert.match(html,/rows="1"/);assert.match(html,/saqr-karim.webp/);assert.match(html,/Need &lt;photography&gt;/);assert.doesNotMatch(html,/>Send reply|>Send request/);
 }
});
test('disabled composers preserve validation, safe prefills and the submit arrow',()=>{
 const html=renderChatInput({id:'reply',placeholder:'Message',disabled:true,value:'<script>bad</script>'});
 assert.match(html,/minlength="3" maxlength="4000"/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>/);assert.match(html,/<button[^>]*disabled><svg/);
});
test('input grows with content, caps its height and shrinks again without touching other fields',()=>{
 const input={matches:()=>true,style:{},scrollHeight:32};sizeChatInput(input);assert.equal(input.style.height,'32px');
 input.scrollHeight=250;sizeChatInput(input);assert.equal(input.style.height,'132px');
 input.scrollHeight=32;sizeChatInput(input);assert.equal(input.style.height,'32px');
 const field={matches:()=>false,style:{}};sizeChatInput(field);assert.equal(field.style.height,undefined);
});
test('new arrivals animate once; opening a conversation or refreshing saved history does not',()=>{
 const message=key=>({dataset:{messageKey:key}});const a=message('old'),b=message('new');let nodes=[a];const pane={querySelectorAll:()=>nodes};
 let seen=markMessageArrivals(pane);assert.equal(a.dataset.messageArrival,undefined);
 nodes=[message('old'),b];seen=markMessageArrivals(pane,seen);assert.equal(nodes[0].dataset.messageArrival,undefined);assert.equal(b.dataset.messageArrival,'true');
 nodes=[message('old'),message('new')];markMessageArrivals(pane,seen);assert.ok(nodes.every(n=>!n.dataset.messageArrival));
 const echo=message('saved-buyer');echo.classList={contains:name=>name==='buyer-message'};nodes=[echo];markMessageArrivals(pane,seen);assert.equal(echo.dataset.messageArrival,undefined);
 nodes=[message('different-case')];markMessageArrivals(pane);assert.equal(nodes[0].dataset.messageArrival,undefined);
});
test('pending and failed bubbles keep honest state and source/stale checks remain actionable',()=>{
 const html=renderPending('Preparing a reply','outreach');assert.match(html,/role="status"/);assert.match(html,/chat-bubble agent-typing/);assert.equal((html.match(/<i><\/i>/g)||[]).length,3);
 const failed=renderAgentConversation({...data,agent_conversations:[{agent:'brief',message:'Help',status:'failed',error:'Connection <failed>'}]},'brief');assert.match(failed,/message-failed/);assert.match(failed,/Check saved usage before retrying/);assert.doesNotMatch(failed,/typing-dots/);
 const saved=renderAgentConversation({...data,evidence:[{id:'e'}],documents:[{id:'d'}],agent_conversations:[{agent:'brief',message:'Help',reply:'Saved',status:'succeeded',source_ids:['e','d'],is_stale:true}]},'brief');assert.match(saved,/data-evidence="e"/);assert.match(saved,/data-document="d"/);assert.match(saved,/Earlier context/);
 assert.doesNotMatch(renderMessage('brief',{},formatReply('<svg onload=x>')) ,/<svg onload/);
});

test('supplier-specific messages retain visible supplier context outside the bubble',()=>{
 const html=renderAgentConversation({...data,suppliers:[{id:'s',name:'Studio <A>'}],agent_conversations:[{agent:'outreach',supplier_id:'s',status:'succeeded',message:'Ask about the date',reply:'Draft',source_ids:[]}]},'outreach');
 assert.match(html,/class="chat-caption"><span>About Studio &lt;A&gt;<\/span>/);
});

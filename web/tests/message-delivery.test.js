import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {takeChatDraft,restoreChatDraft,revealReply,renderMessage,renderPending,formatReply} from '../src/agents/conversation.js';
import {renderSpecialistSearch} from '../src/agents/workspace.js';

function composer(value){const field={value,isConnected:true,matches:()=>true,style:{},scrollHeight:30};return {elements:{message:field},dataset:{unsaved:'true'}};}
test('submission clears only the sent wording immediately, and a failed save restores it exactly',()=>{
  const form=composer('  Hello\nEmma 🌙  '),draft=takeChatDraft(form,'Hello\nEmma 🌙');
  assert.equal(form.elements.message.value,'');assert.equal(form.dataset.unsaved,undefined);
  assert.equal(restoreChatDraft(draft,form),true);assert.equal(form.elements.message.value,'  Hello\nEmma 🌙  ');
  const suggestion=composer('My next question');takeChatDraft(suggestion,'Deliver in Dubai');assert.equal(suggestion.elements.message.value,'My next question');
});
test('a failed request never replaces a newer draft or restores into a different screen',()=>{
  const form=composer('First'),draft=takeChatDraft(form,'First');form.elements.message.value='Next';
  assert.equal(restoreChatDraft(draft,form),false);assert.equal(form.elements.message.value,'Next');
  form.elements.message.value='';form.elements.message.isConnected=false;assert.equal(restoreChatDraft(draft,form),false);
});
test('message layout has one shared owner for entry and saved-case screens',()=>{
  const shared=readFileSync(new URL('../src/agents/conversation.css',import.meta.url),'utf8');
  const workspace=readFileSync(new URL('../src/agents/workspace.css',import.meta.url),'utf8');
  // The correspondence reader is a separate supplier-message surface.
  const overrides=readFileSync(new URL('../src/app-consistency.css',import.meta.url),'utf8').split('\n').filter(line=>!line.includes('.engage-reader')).join('\n');
  assert.match(shared,/:is\(\.texting-conversation,\.specialist-entry-chat\) \.conversation-turn/);
  assert.doesNotMatch(overrides,/\.conversation-turn\s*\{|\.buyer-identity\s*\{|\.chat-content\s*\{|\.chat-input-shell(?: textarea)?\s*\{/);
  assert.match(overrides,/\.chat-bubble:has\(> \.research-supplier-comparison\)/);
  assert.doesNotMatch(workspace,/:is\(#research-conversation-scroll[^{}]*\{[^}]*padding:/);
});
test('Connections keeps its search-area row before a case has a scope',()=>{
  const html=renderSpecialistSearch({search:{configured:false}},null);
  assert.match(html,/Search area open/);assert.doesNotMatch(html,/Saved knowledge checked/);
});
function proseFixture({reduced=false}={}){
  const frames=[],nodes=[{data:'Hello 🌙 '},{data:'bold text'},{data:' and <script>plain text</script>.'}],attrs=new Map();let i=0;
  const prose={isConnected:true,dataset:{},setAttribute:(k,v)=>attrs.set(k,v),removeAttribute:k=>attrs.delete(k)};
  prose.ownerDocument={documentElement:{classList:{contains:()=>false}},defaultView:{requestAnimationFrame:fn=>frames.push(fn),matchMedia:()=>({matches:reduced})},createTreeWalker:()=>({nextNode:()=>nodes[i++]||null})};
  return {prose,nodes,frames,attrs,tick:time=>frames.shift()?.(time)};
}
test('progressive text preserves validated formatting nodes, Unicode and the exact complete answer',()=>{
  const f=proseFixture(),original=f.nodes.map(n=>n.data);let progress=0;
  revealReply(f.prose,{onProgress:()=>progress++});assert.ok(f.nodes.every(n=>n.data===''));assert.equal(f.attrs.get('aria-busy'),'true');
  f.tick(0);f.tick(150);const partial=f.nodes.map(n=>n.data).join('');assert.ok(partial.length>0&&partial.length<original.join('').length);assert.ok(partial.includes('🌙'));
  f.tick(2000);assert.deepEqual(f.nodes.map(n=>n.data),original);assert.equal(f.frames.length,0);assert.equal(f.attrs.has('aria-busy'),false);assert.ok(progress>1);
});
test('reduced motion shows the complete reply immediately and detached replies finish without timers',()=>{
  const reduced=proseFixture({reduced:true}),text=reduced.nodes.map(n=>n.data);
  revealReply(reduced.prose);assert.equal(reduced.frames.length,0);assert.deepEqual(reduced.nodes.map(n=>n.data),text);
  const detached=proseFixture(),original=detached.nodes.map(n=>n.data);revealReply(detached.prose);detached.prose.isConnected=false;detached.tick(0);
  assert.equal(detached.frames.length,0);assert.deepEqual(detached.nodes.map(n=>n.data),original);assert.equal(detached.prose.dataset.revealing,undefined);
});
test('the actual Research path moves text to a pending bubble before its unresolved API reply',async()=>{
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  let resolve,reject;
  const response=new Promise((yes,no)=>{resolve=yes;reject=no;});
  const pending={hidden:true,innerHTML:'',replaceChildren(){this.innerHTML='';}},scroll={scrollHeight:100,scrollTop:0};
  const layout={querySelector:selector=>selector==='.conversation-messages'?scroll:pending};
  const form={...composer('How are you?'),id:'agent-direct-form',isConnected:true,closest:()=>layout};
  const context=vm.createContext({window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],
    crypto:{randomUUID:()=> 'one'},researchRequestGoal:()=>'',takeChatDraft,restoreChatDraft,renderMessage,renderPending,formatReply,
    api:{specialistMessage:()=>response}});
  vm.runInContext(source+'\nmutation=async(_b,_f,fn)=>fn();markComposerUnsaved=()=>{};finishResearchReply=()=>{};this.send=startResearchRequest;',context);
  const sent=context.send(form,null,'How are you?');
  assert.equal(form.elements.message.value,'');assert.equal(pending.hidden,false);assert.match(pending.innerHTML,/How are you/);assert.match(pending.innerHTML,/typing-dots/);
  form.elements.message.value='My next question';resolve({conversation:{turns:[]}});await sent;
  assert.equal(form.elements.message.value,'My next question');assert.equal(pending.hidden,true);
  // A separate rejected transport returns the old draft when there is no newer wording.
  const errorResponse=Promise.reject(new Error('No connection'));errorResponse.catch(()=>{});context.api.specialistMessage=()=>errorResponse;
  form.elements.message.value='Try this message';await assert.rejects(context.send(form,null,'Try this message'),/No connection/);
  assert.equal(form.elements.message.value,'Try this message');
});

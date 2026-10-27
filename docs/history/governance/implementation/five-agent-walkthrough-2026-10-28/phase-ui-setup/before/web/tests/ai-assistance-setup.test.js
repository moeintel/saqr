import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAiSetup} from '../src/agents/ai-setup.js';
import {renderAgentConversation} from '../src/agents/workspace.js';
import {renderAssistanceStatus, conversationFailure, sendOnEnter} from '../src/agents/conversation.js';
import {badgeConnections} from '../src/agents/badges.js';

const blocked={can_send:false,label:'AI work paused',blockers:[
  {code:'dispatch_paused',title:'AI work paused',detail:'Review Operations before sending.',action:'operations'},
  {code:'provider_permission',title:'Case data needs approval',detail:'A Data Owner must review this use.',action:'permission'},
],permission_review:{provider:'model.example',model:'test-model',task:'agent_conversation',can_approve:true}};
const data={id:'fixture-case',description:'A constructed request',status:'active',suppliers:[],agent_conversations:[],ai_assistance:blocked};

test('configured provider never overrides a blocked case; draft remains editable',()=>{
  const html=renderAgentConversation(data,'brief',{model_configured:true});
  assert.match(html,/AI work paused/);assert.match(html,/Review AI setup · 2 items/);
  assert.match(html,/class="chat-send"[^>]*disabled/);
  assert.doesNotMatch(html,/<textarea[^>]*disabled/);
  assert.equal(badgeConnections({model_configured:true,ai_assistance:blocked}).model.state,'AI work paused');
  assert.equal(badgeConnections({model_configured:true}).model.tone,'limited');
});

test('unknown setup fails closed while locally checked setup enables send',()=>{
  assert.match(renderAgentConversation({...data,ai_assistance:null},'brief'),/class="chat-send"[^>]*disabled/);
  const ready={can_send:true,label:'Setup checked',blockers:[]};
  assert.doesNotMatch(renderAgentConversation({...data,ai_assistance:ready},'brief'),/class="chat-send"[^>]*disabled/);
  assert.match(renderAssistanceStatus(ready),/not|checked|passed/i);
});

test('Enter cannot bypass a setup-disabled send button',()=>{
  let sent=0,prevented=0;
  const form={id:'agent-conversation-form',querySelector:()=>({disabled:true}),reportValidity:()=>true,requestSubmit:()=>sent++};
  const event={key:'Enter',target:{tagName:'TEXTAREA',form},preventDefault:()=>prevented++};
  assert.equal(sendOnEnter(event),false);assert.equal(sent,0);assert.equal(prevented,1);
});

test('permission form is explicit, scoped and restricted to Data Owners',()=>{
  const html=renderAiSetup(blocked,'Example <case>');
  assert.match(html,/Example &lt;case&gt;/);assert.match(html,/model\.example/);
  assert.match(html,/Approve this use only/);assert.match(html,/type="checkbox" required/);
  assert.doesNotMatch(html,/checked[ =>]|<option[^>]*value="168"/);
  assert.match(html,/does not increase spending limits or start AI work/);
  assert.match(html,/Nothing is sent or resumed automatically/);
  const reader=renderAiSetup({...blocked,permission_review:{...blocked.permission_review,can_approve:false}},'Example');
  assert.doesNotMatch(reader,/<form/);assert.match(reader,/current account cannot approve/);
});

test('known historical setup errors are readable without rewriting the stored error',()=>{
  const turn={error:"Paid model work is blocked by the case operating budget: 'SAQR_MODEL_INPUT_AED_PER_MILLION'."};
  const original=turn.error;
  assert.match(conversationFailure(turn),/AI prices were missing/);
  assert.doesNotMatch(conversationFailure(turn),/SAQR_MODEL_/);
  assert.equal(turn.error,original);
  assert.match(conversationFailure({error:'Unknown provider failure'}),/may still have a charge/);
});

test('draft and retry identity survive setup refresh; other unsaved edits prevent a redraw',async()=>{
  const {readFileSync}=await import('node:fs'),vm=await import('node:vm');
  const form={id:'agent-conversation-form',elements:{message:{value:'Keep this exact wording'}},dataset:{requestKey:'one-request',unsaved:'true'}};
  let otherEdits=[],refreshes=0;
  const nodes={'agent-conversation-form':form,'tab-content':{querySelectorAll:s=>s.includes('data-unsaved')?otherEdits:[],querySelector:()=>null},toast:{}};
  const ctx=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window:{scrollY:0,scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],sizeChatInput(){},setTimeout(){},clearTimeout(){},refreshed(){refreshes++;}});
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nupdateResearchSelection=()=>{};refreshCurrent=async()=>refreshed();this.h={state,captureView,restoreView,refreshAiSetup};',ctx);
  const view=ctx.h.captureView();nodes['agent-conversation-form']={id:form.id,elements:{message:{value:''}},dataset:{}};
  ctx.h.restoreView(view);
  assert.equal(nodes[form.id].elements.message.value,'Keep this exact wording');assert.equal(nodes[form.id].dataset.requestKey,'one-request');assert.equal(nodes[form.id].dataset.unsaved,'true');
  otherEdits=[{id:'requirements-form'}];await ctx.h.refreshAiSetup();assert.equal(refreshes,0);
  otherEdits=[nodes[form.id]];await ctx.h.refreshAiSetup();assert.equal(refreshes,1);
});

test('sign-out invalidates an in-flight setup read and removes private dialog data',async()=>{
  const {bindAiSetup}=await import('../src/agents/ai-setup.js');
  let resolve,opened=0,removed=0,listener;
  const dialog={setAttribute(){},addEventListener(){},remove(){removed++;},showModal(){opened++;},querySelector(){return {focus(){}}}};
  const previous=globalThis.document;
  globalThis.document={createElement:()=>dialog,body:{append(){}},addEventListener:(_name,handler)=>listener=handler,removeEventListener:()=>listener=null};
  try{
    const binding=bindAiSetup({api:{getCase:()=>new Promise(r=>resolve=r)},getCase:()=>data,getTask:()=> 'agent_conversation',onError:()=>assert.fail('late response exposed an error')});
    listener({target:{closest:()=>({})}});binding.destroy();resolve({...data,title:'Private fixture'});
    await new Promise(r=>setImmediate(r));
    assert.equal(opened,0);assert.equal(removed,1);assert.equal(listener,null);assert.equal(dialog.innerHTML,undefined);
  }finally{globalThis.document=previous;}
});

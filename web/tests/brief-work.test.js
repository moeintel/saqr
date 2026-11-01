import test from 'node:test';
import assert from 'node:assert/strict';
import {createBriefWork,renderBriefWork} from '../src/cases/brief-work.js';
import {completeBriefAiStep} from '../src/cases/brief-chat.js';

test('successful feedback is small, keeps only the observed current step and expires',()=>{
  let now=0,tick,cancelled=0,last;const work=createBriefWork({now:()=>now,schedule:fn=>(tick=fn,7),cancel:id=>{assert.equal(id,7);cancelled++;},render:value=>{last=value;}});
  work.begin('case-a');work.step('Saving approval');now=23000;tick();
  assert.equal(last.elapsed,23);assert.deepEqual(last.steps,['Saving approval']);assert.equal(last.caseId,'case-a');
  work.step('Checking current case');work.step('Checking current case');assert.equal(last.steps.length,2);
  work.finish();assert.equal(cancelled,0);assert.equal(last.active,false);
  assert.match(renderBriefWork(last),/>Saved</);assert.doesNotMatch(renderBriefWork(last),/<ol|<section|<time/);
  now=24999;tick();assert.equal(last.active,false);assert.equal(last.elapsed,23);
  now=25000;tick();assert.equal(last,null);assert.equal(cancelled,1);
});
test('failed work remains an attention state and a new operation gets a fresh clock and case',()=>{
  let last;const work=createBriefWork({now:()=>100,schedule:()=>1,cancel:()=>{},render:value=>{last=value;}});
  work.begin('a');work.step('Preparing a reply');work.fail();work.finish();assert.match(renderBriefWork(last),/Step needs attention/);
  work.begin('b');assert.equal(last.failed,false);assert.equal(last.caseId,'b');assert.deepEqual(last.steps,[]);work.finish();
});
test('current work remains escaped without a persistent checklist or elapsed counter',()=>{
  const html=renderBriefWork({active:true,elapsed:9,steps:['Saved','Checking <img src=x onerror=x>']});
  assert.match(html,/data-brief-work-label/);assert.match(html,/typing-dots/);assert.match(html,/&lt;img/);assert.doesNotMatch(html,/<img|<details|<summary|<ol|<time/);assert.match(html,/brief-work-status is-active/);
});

test('a new message cancels the old receipt expiry and failures never fade',()=>{
  let now=0,tick,last,cancelled=0;
  const work=createBriefWork({now:()=>now,schedule:fn=>(tick=fn,1),cancel:()=>cancelled++,render:value=>last=value});
  work.step('First message saved','a');work.finish();
  now=1900;work.begin('b');assert.equal(cancelled,1);work.step('Preparing a reply');
  now=5000;tick();assert.equal(last.active,true);assert.equal(last.caseId,'b');
  work.fail();work.finish();now=90000;work.sync();assert.equal(last.failed,true);assert.equal(last.active,false);
  assert.match(renderBriefWork(last),/Step needs attention/);assert.equal(cancelled,2);
});
test('real approval, fresh-state check and one dispatch advance only at their awaited boundaries',async()=>{
  const digest='a'.repeat(64),binding='b'.repeat(64),steps=[];let approve,read,reply;
  const data={id:'a',goal_first:{statements:[{id:'s',body:'A saved question'}],control_state:'active',input_state:'ready'},ai_assistance:{can_send:true,permission_review:{source_digest:digest,provider_binding:binding,task:'agent_conversation'}}};
  const api={approveProviderData:()=>new Promise(r=>{approve=r;}),getCase:()=>new Promise(r=>{read=r;}),converse:()=>new Promise(r=>{reply=r;})};
  const pending=completeBriefAiStep(api,data,{task:'agent_conversation',sourceDigest:digest,providerBinding:binding,statementId:'s',reason:'Reviewed this authored example for one finite response.',terms:true,requestKey:'intent'},()=>true,label=>steps.push(label));
  assert.deepEqual(steps,['Saving your reviewed AI approval']);approve();await new Promise(r=>setImmediate(r));
  assert.deepEqual(steps,['Saving your reviewed AI approval','Approval saved · checking current case']);read(data);await new Promise(r=>setImmediate(r));
  assert.equal(steps.at(-1),'Preparing your reply');reply({reply:'Saved answer'});await pending;assert.equal(steps.length,3);
});

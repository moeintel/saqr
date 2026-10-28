import test from 'node:test';
import assert from 'node:assert/strict';
import {createBriefWork,renderBriefWork} from '../src/cases/brief-work.js';
import {completeBriefAiStep} from '../src/cases/brief-chat.js';

test('elapsed time never invents stages; finish stops the clock and preserves the observed trail',()=>{
  let now=0,tick,cancelled=0,last;const work=createBriefWork({now:()=>now,schedule:fn=>(tick=fn,7),cancel:id=>{assert.equal(id,7);cancelled++;},render:value=>{last=value;}});
  work.begin('case-a');work.step('Saving approval');now=23000;tick();
  assert.equal(last.elapsed,23);assert.deepEqual(last.steps,['Saving approval']);assert.equal(last.caseId,'case-a');
  work.step('Checking current case');work.step('Checking current case');assert.equal(last.steps.length,2);
  work.finish();assert.equal(cancelled,1);assert.equal(last.active,false);now=90000;work.sync();assert.equal(last.elapsed,23);
  assert.match(renderBriefWork(last),/>Saved</);assert.doesNotMatch(renderBriefWork(last),/ open|aria-current="step"/);
});
test('failed work remains an attention state and a new operation gets a fresh clock and case',()=>{
  let last;const work=createBriefWork({now:()=>100,schedule:()=>1,cancel:()=>{},render:value=>{last=value;}});
  work.begin('a');work.step('Preparing a reply');work.fail();work.finish();assert.match(renderBriefWork(last),/Step needs attention/);
  work.begin('b');assert.equal(last.failed,false);assert.equal(last.caseId,'b');assert.deepEqual(last.steps,[]);work.finish();
});
test('work labels remain escaped and active work has an accessible current stage',()=>{
  const html=renderBriefWork({active:true,elapsed:9,steps:['Saved','Checking <img src=x onerror=x>']});
  assert.match(html,/aria-current="step"/);assert.match(html,/aria-label="Elapsed time"/);assert.match(html,/&lt;img/);assert.doesNotMatch(html,/<img|<details|<summary/);assert.match(html,/class="brief-work-status"/);
});
test('real approval, fresh-state check and one dispatch advance only at their awaited boundaries',async()=>{
  const digest='a'.repeat(64),binding='b'.repeat(64),steps=[];let approve,read,reply;
  const data={id:'a',goal_first:{statements:[{id:'s',body:'A saved question'}],preparations:[{status:'fallback'}],control_state:'active',input_state:'ready'},ai_assistance:{can_send:true,permission_review:{source_digest:digest,provider_binding:binding,task:'agent_conversation'}}};
  const api={approveProviderData:()=>new Promise(r=>{approve=r;}),getCase:()=>new Promise(r=>{read=r;}),converse:()=>new Promise(r=>{reply=r;})};
  const pending=completeBriefAiStep(api,data,{task:'agent_conversation',sourceDigest:digest,providerBinding:binding,statementId:'s',reason:'Reviewed this authored example for one finite response.',terms:true,requestKey:'intent'},()=>true,label=>steps.push(label));
  assert.deepEqual(steps,['Saving your reviewed AI approval']);approve();await new Promise(r=>setImmediate(r));
  assert.deepEqual(steps,['Saving your reviewed AI approval','Approval saved · checking current case']);read(data);await new Promise(r=>setImmediate(r));
  assert.equal(steps.at(-1),'Preparing your reply');reply({reply:'Saved answer'});await pending;assert.equal(steps.length,3);
});

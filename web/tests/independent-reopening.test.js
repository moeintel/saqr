import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {independentWorkReview,renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';
import {api} from '../src/api.js';

const operation=(id,caseId)=>({id,case_id:caseId,kind:'model',state:'uncertain',attempt_id:`attempt-${id}`});
function administration() {
  return {permissions:['release:activate','recovery:run'],runtime_control:{state:'draining',version:9,policy_version:2,active_operations:2,in_flight:2,
    policy:{buyer_active:4,shared_active:8,buyer_pending:10,buyer_calls_24h:20,shared_calls_24h:40,buyer_units_24h:1000,shared_units_24h:2000,drain_seconds:30},
    writer_leases:{case_runs:0,market_research:0,index_jobs:0,embedding_builds:0},
    reservations:{count:2,cutoff:false,notice:'Permitted retained reservations only.',items:[operation('op-z','held-z'),operation('op-a','held-a')]}}};
}
const render=admin=>renderSettingsCenter({section:'operations',roles:['operator','release_owner'],administration:admin,systemRecord:{cases:[]}});
const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const handler=app.slice(app.indexOf('async function handleSettingsAction('),app.indexOf('function handleSettingsFormSubmit('));
function actions(admin=administration(),transport=null) {
  const reviews=[],calls=[];let refreshes=0;
  const state={busy:false,administration:admin};
  const context={state,independentWorkReview,reviewSettingsChange:review=>reviews.push(review),workspaceAi:{refresh:async()=>{refreshes++;}},
    api:{controlRuntime:transport||(async(...args)=>{calls.push(args);return {state:'accepting',version:10};})},toast:()=>assert.fail('Unexpected busy notice')};
  vm.runInNewContext(handler+'this.perform=handleSettingsAction;',context);
  return {state,reviews,calls,get refreshes(){return refreshes;},perform:action=>context.perform({dataset:{settingsAction:action}})};
}
const plain=value=>JSON.parse(JSON.stringify(value));

test('a pre-case hold requires receipt review and cannot reopen independent work',()=>{
  const admin=administration();
  admin.runtime_control.reservations.items[0].case_id=null;
  const html=render(admin);
  assert.match(html,/verify the exact receipt and original process exit/);
  assert.doesNotMatch(html,/data-settings-action="runtime-resume-independent"/);
});

test('Operations offers independent review for the complete retained model set and preserves ordinary reopening',()=>{
  const admin=administration(),before=structuredClone(admin),html=render(admin);
  assert.match(html,/data-settings-action="runtime-resume"[^>]*>Review reopening/);
  assert.match(html,/data-settings-action="runtime-resume-independent"[^>]*>Review independent work/);
  assert.deepEqual(independentWorkReview(admin).uncertainOperationIds,['op-z','op-a']);
  assert.deepEqual(admin,before,'Review does not mutate held operations or policy');
});

test('cutoff, hidden active work, running/non-model work and writer uncertainty hide independent review',()=>{
  const variants=[a=>{a.runtime_control.reservations.cutoff=true;},a=>{a.runtime_control.reservations.count=3;},
    a=>{a.runtime_control.active_operations=3;a.runtime_control.in_flight=3;},a=>{a.runtime_control.reservations.items[0].state='running';},
    a=>{a.runtime_control.reservations.items[0].kind='retrieval';},a=>{a.runtime_control.writer_leases.case_runs=1;a.runtime_control.in_flight=3;},
    a=>{delete a.runtime_control.writer_leases;},a=>{delete a.runtime_control.writer_leases.embedding_builds;},
    a=>{a.runtime_control.reservations.items[1].id='op-z';},a=>{a.runtime_control.in_flight=3;}];
  for(const change of variants) {
    const admin=administration();change(admin);
    assert.equal(independentWorkReview(admin).available,false);
    assert.doesNotMatch(render(admin),/data-settings-action="runtime-resume-independent"/);
    assert.match(render(admin),/data-settings-action="runtime-resume"/,'Strict reopening remains separate');
  }
});

test('release and recovery responsibility, draining state and a known snapshot are required',()=>{
  for(const change of [a=>{a.permissions=['release:activate'];},a=>{a.permissions=['recovery:run'];},a=>{a.runtime_control.state='accepting';},a=>{a.runtime_control.reservations=null;},a=>{delete a.runtime_control.version;}]) {
    const admin=administration();change(admin);assert.equal(independentWorkReview(admin).available,false);
    assert.doesNotMatch(render(admin),/data-settings-action="runtime-resume-independent"/);
  }
  const empty=administration();empty.runtime_control.active_operations=0;empty.runtime_control.in_flight=0;empty.runtime_control.reservations={items:[],count:0,cutoff:false};
  assert.equal(independentWorkReview(empty).available,false,'No retained uncertainty uses ordinary reopening');
});

test('known shared exhaustion explains a separate limits review without changing policy',()=>{
  const admin=administration();admin.runtime_control.policy.shared_active=2;const before=structuredClone(admin),html=render(admin);
  assert.doesNotMatch(html,/data-settings-action="runtime-resume-independent"/);
  assert.match(html,/Retained operations fill the shared active limit/);
  assert.match(html,/Review current limits separately; this action does not change them/);
  assert.deepEqual(admin,before);
});

test('review retains holds and blocked cases and submits only the exact reviewed version and IDs',async()=>{
  const h=actions();await h.perform('runtime-resume-independent');assert.equal(h.calls.length,0);assert.equal(h.reviews.length,1);
  const review=h.reviews[0],dialog=renderSettingsDialog('review',{review});
  assert.match(dialog,/Reopen for independent work/);assert.match(dialog,/accepting for other eligible cases/);
  assert.match(dialog,/2 · op-z, op-a/);assert.match(dialog,/2 · unchanged/);assert.match(dialog,/Still blocked/);
  assert.match(dialog,/Usage, charges and holds/);assert.match(dialog,/Still required; no limit increase/);
  assert.match(dialog,/original-owner exit/);assert.match(dialog,/account\/shared\/24-hour headroom/);assert.match(dialog,/no reconciliation or policy increase/);
  h.state.administration.runtime_control.version=99;h.state.administration.runtime_control.reservations.items[0].id='unreviewed-change';
  await review.operation();assert.equal(h.calls.length,1);assert.equal(h.refreshes,1);
  assert.deepEqual(plain(h.calls[0]),['resume-independent',{expected_version:9,reason:'Release Owner and Operator reviewed independent work with retained uncertain operations in Operations',uncertain_operation_ids:['op-z','op-a']}]);
});

test('a manufactured action cannot bypass incomplete or running reservation review',async()=>{
  for(const change of [a=>{a.runtime_control.reservations.cutoff=true;},a=>{a.runtime_control.reservations.items[0].state='running';},a=>{a.runtime_control.active_operations=3;}]) {
    const admin=administration();change(admin);const h=actions(admin);await assert.rejects(h.perform('runtime-resume-independent'));
    assert.equal(h.reviews.length,0);assert.equal(h.calls.length,0);
  }
});

test('ordinary reopening keeps the existing strict action and payload',async()=>{
  const h=actions();await h.perform('runtime-resume');assert.equal(h.calls.length,0);
  assert.match(h.reviews[0].detail,/refuses reopening while active or uncertain work or writer leases remain/);
  await h.reviews[0].operation();assert.deepEqual(plain(h.calls[0]),['resume',{expected_version:9,reason:'Release Owner reviewed shared dispatch resume in Operations'}]);
});

test('independent confirmation uses the native POST, CSRF and same-origin contract without extra fields',async()=>{
  const oldFetch=globalThis.fetch,oldDocument=globalThis.document,requests=[];globalThis.document={cookie:'saqr_csrf=authored-token'};
  globalThis.fetch=async(path,options)=>{requests.push({path,options});return new Response(JSON.stringify({state:'accepting',version:10}),{status:200,headers:{'Content-Type':'application/json'}});};
  try {
    const h=actions(administration(),api.controlRuntime);await h.perform('runtime-resume-independent');assert.equal(requests.length,0);
    await h.reviews[0].operation();assert.equal(requests.length,1);const {path,options}=requests[0];
    assert.equal(path,'/api/settings/runtime-control/resume-independent');assert.equal(options.method,'POST');assert.equal(options.credentials,'same-origin');assert.equal(options.headers.get('X-CSRF-Token'),'authored-token');
    assert.deepEqual(JSON.parse(options.body),{expected_version:9,reason:'Release Owner and Operator reviewed independent work with retained uncertain operations in Operations',uncertain_operation_ids:['op-z','op-a']});
  } finally {globalThis.fetch=oldFetch;if(oldDocument===undefined)delete globalThis.document;else globalThis.document=oldDocument;}
});

test('a rejected independent reopen is not retried or converted into another control action',async()=>{
  let attempts=0;const h=actions(administration(),async()=>{attempts++;throw new Error('State changed; review current reservations');});
  await h.perform('runtime-resume-independent');await assert.rejects(h.reviews[0].operation(),/State changed/);
  assert.equal(attempts,1);assert.equal(h.refreshes,0);assert.deepEqual(h.state.administration.runtime_control.reservations.items.map(x=>x.id),['op-z','op-a']);
});

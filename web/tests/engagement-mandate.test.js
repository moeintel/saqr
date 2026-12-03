import test from 'node:test';
import assert from 'node:assert/strict';
import {renderEngagement,engagementPayload,engagementPermissionPayload,requestOnly} from '../src/engage/mandate.js';
import {collectionJobPayload} from '../src/settings-definition.js';

test('conversation mandate states exact disclosure scope and keeps supplier delivery disabled',()=>{
  const html=renderEngagement({runs:[],can_control:true,notice:'No purchases permitted'});
  assert.match(html,/Sandbox · no supplier delivery/);
  assert.match(html,/I approve this exact recipient and every complete message/);
  assert.match(html,/name="deadline" required/);
  assert.match(html,/name="max_cost_aed"/);
  assert.match(html,/No other disclosure or commercial commitment/);
  assert.doesNotMatch(renderEngagement({runs:[],can_control:false}),/id="engage-mandate"/);
  assert.match(renderEngagement(null,'Permission <denied>'),/Permission &lt;denied&gt;/);
});

test('retained attachments show exact file paths and native case import without releasing the review hold',()=>{
  const run={id:'run',status:'escalated',reason:'Attachment review required',version:1,turns:[],model_calls:1,total_max_cost_held_aed:'0',
    mandate:{mode:'conversation',recipient:'supplier@example.test',deadline:'2099-12-31T12:00:00Z',max_turns:2,max_model_calls:3,max_cost_aed:'0.2',positions:[]},
    mail_sources:[{id:'source',status:'review_required',review_reason:'Attachment review required',parts:[{path:'2',filename:'offer<script>.txt',size:80,attachment:true}]}]};
  const data={case_id:'case one',supplier_id:'supplier',runs:[run],can_operate:true};
  const html=renderEngagement(data);
  assert.match(html,/cases\/case%20one\/engage\/supplier\/runs\/run\/mail-sources\/source\/parts\/2/);
  assert.match(html,/offer&lt;script&gt;\.txt/);
  assert.match(html,/Add attachment to case/);
  assert.match(html,/conversation remains held/);
  assert.doesNotMatch(renderEngagement({...data,can_operate:false}),/data-mail-import/);
});

test('paused and changed-term controls show the next required buyer decision and retained exact costs',()=>{
  const row={id:'run-one',status:'needs_recheck',reason:'Supplier changed warranty <terms>',version:4,
    model_calls:2,known_cost_aed:'0.00000000000000001',max_cost_held_aed:'0.01',turns:[],
    mandate:{mode:'negotiation',recipient:'fixture@example.test',objective:'Request evidence',deadline:'2099-12-31T12:00:00Z',max_turns:3,max_model_calls:5,max_cost_aed:'0.02',positions:[{subject:'Request',body:'<script>unsafe</script>',purpose:'Evidence',action:'clarify_terms'}]}};
  const html=renderEngagement({runs:[row],can_control:true,can_operate:true});
  assert.match(html,/Recheck current case/);
  assert.match(html,/approve_current_context/);
  assert.match(html,/AED 0\.00000000000000001/);
  assert.match(html,/&lt;script&gt;unsafe&lt;\/script&gt;/);
  assert.doesNotMatch(html,/value="resume"/);
  assert.doesNotMatch(html,/id="engage-mandate"/);
  const paused=renderEngagement({runs:[{...row,status:'paused'}],can_control:true});
  assert.match(paused,/Resume within original limits/);
});

test('mandate payload binds exact text and current context without converting the cost to a float',()=>{
  const values={mode:'negotiation',recipient:'fixture@example.test',objective:'Request complete offer',
    deadline:'2099-12-31T12:00',max_turns:'2',max_model_calls:'3',max_cost_aed:'0.00000000000000001',
    follow_up_after_minutes:'60',approved:'on',action_0:'request_revision',purpose_0:'Better payment terms',subject_0:'Terms request',body_0:'Can you submit a revised offer?'};
  const old=globalThis.FormData;
  globalThis.FormData=class {constructor(){return Object.entries(values);}};
  try {
    const form={querySelectorAll:()=>[{}]};
    const result=engagementPayload(form,{context_fingerprint:'abc'},'request-one');
    assert.equal(result.positions[0].body,requestOnly+'\n\n'+values.body_0);
    assert.equal(result.max_cost_aed,'0.00000000000000001');
    assert.equal(result.approved_context,'abc');
    delete values.approved;
    assert.throws(()=>engagementPayload(form,{},'key'),/Approve the exact/);
  } finally {globalThis.FormData=old;}
});

test('finite price-feed capture uses server limits without enabling live collection',()=>{
  const index={config_id:'cfg',configuration:{},market_feed_limits:{max_requests:3,max_bytes:1048576,seconds:60},
    profiles:[{id:'offline',fixture:true,permission:'permitted',kind:'trusted_hub',market_feed:{format:'json'}}]};
  const fields={source_id:'offline',fixture:'true',max_requests:'3',max_bytes:'1048576'};
  const result=collectionJobPayload(fields,index,'capture');
  assert.equal(result.max_depth,0);assert.equal(result.max_domains,1);assert.equal(result.seconds,60);
  assert.throws(()=>collectionJobPayload({...fields,max_requests:'4'},index,'bad'),/server’s bounded/);
  index.profiles[0].fixture=false;
  assert.throws(()=>collectionJobPayload({...fields,fixture:'false'},index,'live'),/Live collection is disabled/);
});

test('external-service setup stays paused and preserves approved source questions and use limits',()=>{
  const entries=[['approved','on'],['mode','conversation'],['recipient','supplier@example.test'],['deadline','2099-12-31T12:00'],['allow_source_questions','on'],['allow_reply_quotes','on'],['question_topics','scope'],['question_topics','warranty'],['max_uses_0','2'],['body_0','Please explain scope.']];
  const old=globalThis.FormData;
  globalThis.FormData=class {constructor(){return new URLSearchParams(entries);}};
  try {
    const result=engagementPayload({querySelectorAll:()=>[{}]},{model:{kind:'live'},context_fingerprint:'context'},'one');
    assert.equal(result.start_paused,true);
    assert.deepEqual(result.question_topics,['scope','warranty']);
    assert.equal(result.positions[0].max_uses,2);
    entries.splice(entries.findIndex(([k])=>k==='allow_source_questions'),1);
    assert.throws(()=>engagementPayload({querySelectorAll:()=>[]},{},'two'),/Approve source-linked/);
  } finally {globalThis.FormData=old;}
});

test('processing and mail consent bind current service and mandate with literal money and explicit expiry',()=>{
  const values={terms_and_source_rights_confirmed:'on',expires_at:'2099-12-31T12:00',reason:'Fictional provider terms and source use reviewed.',scope:'saved_snapshot',max_operations:'5',max_cost_aed:'0.00000000000000001'};
  const old=globalThis.FormData;
  globalThis.FormData=class {constructor(){return Object.entries(values);}};
  try {
    const data={model:{binding:'ai'},mail_account:{binding:'mail'}},run={plan_digest:'plan'};
    const ai=engagementPermissionPayload({dataset:{engagementPermission:'processing'}},data,run,'one');
    assert.equal(ai.expected_provider_binding,'ai');assert.equal(ai.expected_plan_digest,'plan');
    assert.equal(ai.terms_and_source_rights_confirmed,true);assert.match(ai.expires_at,/Z$/);
    const mail=engagementPermissionPayload({dataset:{engagementPermission:'mailbox'}},data,run,'two');
    assert.equal(mail.expected_binding,'mail');assert.equal(mail.max_operations,5);assert.equal(mail.max_cost_aed,values.max_cost_aed);
    delete values.terms_and_source_rights_confirmed;
    assert.throws(()=>engagementPermissionPayload({dataset:{}},data,run,'three'),/Explicit source/);
  } finally {globalThis.FormData=old;}
});

test('uncertain submission recovery needs native owner-exit proof and Operator case permission',()=>{
  const row={id:'recover',status:'escalated',reason:'Submission unknown',version:7,turns:[],model_calls:1,total_known_cost_aed:null,total_max_cost_held_aed:'0.02',
    mandate:{mode:'conversation',delivery_mode:'approved_mailbox',recipient:'fixture@example.test',objective:'Ask for complete conditions',deadline:'2099-12-31T12:00:00Z',max_turns:2,max_model_calls:3,max_cost_aed:'0.20',positions:[]},
    mail_recovery_permission:{status:'current'},mail_operations:[{id:'original-op',kind:'send',status:'uncertain',reserved_aed:'0.02',owner_exit_confirmed:false}]};
  const base={runs:[row],can_control:true,can_operate:true,can_recover:true};
  assert.match(renderEngagement(base),/previous mail worker has not exited/);
  assert.doesNotMatch(renderEngagement(base),/data-engagement-reconcile=/);
  row.mail_operations[0].owner_exit_confirmed=true;
  const ready=renderEngagement(base);
  assert.match(ready,/data-engagement-reconcile="recover"/);assert.match(ready,/data-operation="original-op" data-version="7"/);
  assert.match(ready,/Uncertain · review required/);assert.match(ready,/Check original sent copy/);
  assert.doesNotMatch(renderEngagement({...base,can_recover:false}),/data-engagement-reconcile=/);
  assert.match(renderEngagement({...base,can_recover:false}),/Operator with current case access/);
  row.mail_operations.push({id:'interrupted-read',kind:'reconcile',original_operation_id:'original-op',status:'uncertain',owner_exit_confirmed:false});
  assert.doesNotMatch(renderEngagement(base),/data-engagement-reconcile=/);
});

test('changed sources while paused require full case recheck before resume',()=>{
  const row={id:'changed',status:'paused',context_changed:true,reason:'Inputs changed',version:3,turns:[],model_calls:1,
    mandate:{mode:'conversation',recipient:'fixture@example.test',deadline:'2099-12-31T12:00:00Z',positions:[]}};
  const html=renderEngagement({runs:[row],can_control:true});
  assert.match(html,/approve_current_context/);assert.match(html,/value="recheck"/);
  assert.doesNotMatch(html,/value="resume"/);
});

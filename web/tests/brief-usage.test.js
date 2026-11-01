import test from 'node:test';
import assert from 'node:assert/strict';
import {renderBriefChat} from '../src/cases/brief-chat.js';
import {replyUsage,replyMetadata} from '../src/agents/workspace.js';

const stamp='2026-10-28T06:30:00Z';
const model=(extra={})=>({attempt_id:'model-exact',model_id:'IFM/K2-Horizon-375B-A23B',input_units:'1508',output_units:'1443',...extra});
const preparation=(extra={})=>({id:'preparation-latest',status:'fallback',error:'The returned proposal was rejected.',created_at:stamp,model:model(),...extra});
function data(preparations=[]){return {id:'case-brief',title:'Office chairs',description:'Source twelve office chairs',status:'active',
  active_requirement_version:1,requirements:{requirements:[]},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],
  mandate:{allowed_actions:[],operating_budget:'0'},completion:{},agent_conversations:[],
  goal_first:{original_goal:'Source twelve office chairs',draft_version:2,input_version:1,confirmed_requirement_version:null,
    authority_state:'unconfigured',control_state:'active',input_state:'ready',facts:[],questions:[],statements:[],preparations}};}
const render=record=>renderBriefChat(record,{status:'needs_review',label:'Review the brief',detail:'Your request is saved.'});

test('packet preparation keeps each exact attempt and incomplete original review visible',()=>{
  const record=data([preparation({batches:[{ordinal:1,status:'accepted'},{ordinal:2,status:'failed'},{ordinal:3,status:'planned'}],
    model:null,model_attempts:[model(),model({input_units:null,output_units:null,created_at:'2026-10-28T06:35:00Z'})]})]);
  const html=render(record);
  assert.match(html,/1\/3 text packets processed · original-file review required/);
  assert.match(html,/1,508 in · 1,443 out/);
  assert.match(html,/Usage not reported/);
  assert.match(html,/datetime="2026-10-28T06:35:00Z"/);
  assert.doesNotMatch(html,/No provider request|3\/3 text packets/);
});

test('a packet preparation owned by this process shows progress without a recovery action',()=>{
  const record=data([preparation({status:'pending'})]);
  record.goal_first.pending_preparation={active_here:true,packet_count:15,accepted_packets:3,can_recover:false};
  const html=render(record);
  assert.match(html,/Preparing your document/);
  assert.match(html,/3 of 15 text packets processed/);
  assert.doesNotMatch(html,/Preparation needs recovery|data-goal-action="recover"/);
});

test('saved documents and a blocked preparation are shown as separate states',()=>{
  const record=data();
  record.documents=[{id:'d1',filename:'<Event>.docx',extraction_status:'extracted'},{id:'d2',filename:'notes.pdf',extraction_status:'unreadable'}];
  record.goal_first.input_manifest={documents:[{id:'d1',included:true},{id:'d2',included:false}]};
  record.brief_assistance={can_send:false,blockers:[{code:'model',title:'AI needs setup',detail:'The model connection is not ready.'}]};
  const html=render(record);
  assert.match(html,/&lt;Event&gt;\.docx · Text extracted/);
  assert.match(html,/notes\.pdf · Text needs attention · Not selected for brief preparation/);
  assert.match(html,/Documents are saved to this case\. AI preparation is a separate step/);
  assert.match(html,/Brief preparation has not started/);
  assert.match(html,/AI needs setup/);
  record.goal_first.input_state='awaiting_inputs';
  assert.doesNotMatch(render(record),/aria-label="Saved documents"/);
});

test('the failed Brief preparation shows exact native reported usage by its result',()=>{
  const record=data([preparation()]),before=JSON.stringify(record),html=render(record);
  assert.match(html,/brief-preparation-error[\s\S]*1,508 in · 1,443 out/);
  assert.equal((html.match(/1,508 in · 1,443 out/g)||[]).length,1);
  assert.match(html,new RegExp(`datetime="${stamp}"`));assert.match(html,/K2 Horizon/);
  assert.doesNotMatch(html,/Usage not reported|No provider request|<dialog|<details/);
  assert.equal(JSON.stringify(record),before);
});

test('stale and successful preparations each retain their own usage caption',()=>{
  for(const status of ['stale','succeeded']){
    const html=render(data([preparation({status,result:{draft_version:2}})]));
    assert.match(html,/1,508 in · 1,443 out/);assert.equal((html.match(/class="chat-usage"/g)||[]).length,1);
    if(status==='succeeded')assert.match(html,/Preparation · Proposal saved<\/span><span class="chat-usage">/);
  }
});

for(const result of [{draft_version:2},{},undefined])test('an earlier or unbound preparation cannot attribute usage to the current manually revised summary: '+JSON.stringify(result),()=>{
  const record=data([preparation({status:'succeeded',result})]);record.goal_first.draft_version=5;
  record.goal_first.facts=[{id:'quantity',key:'quantity',label:'Quantity',role:'buyer_fact',state:'proposed',value:25,sources:[]}];
  const html=render(record),summary=html.match(/<article[^>]*data-message-key="brief:5"[\s\S]*?<\/article>/)?.[0];
  assert.ok(summary);assert.match(summary,/<dd>25<\/dd>/);assert.doesNotMatch(summary,/chat-usage|1,508 in|Preparation · Proposal saved/);
  const earlier=html.match(/<p class="chat-caption" data-preparation-id="preparation-latest">[\s\S]*?<\/p>/)?.[0];
  assert.ok(earlier);assert.match(earlier,/Earlier preparation · Proposal saved/);assert.match(earlier,/1,508 in · 1,443 out/);
  assert.match(earlier,new RegExp(`datetime="${stamp}"`));assert.equal((html.match(/1,508 in · 1,443 out/g)||[]).length,1);
});

test('older failed attempts remain one compact status/time/count line beside the current result',()=>{
  const earlier=preparation({id:'preparation-older',status:'stale',created_at:'2026-10-27T10:00:00Z',model:model({input_units:'1512',output_units:'4096'})});
  const html=render(data([preparation(),earlier]));
  const history=html.match(/<p class="chat-caption" data-preparation-id="preparation-older">[\s\S]*?<\/p>/)?.[0];
  assert.ok(history);assert.match(history,/Earlier preparation · Proposal not applied/);
  assert.match(history,/1,512 in · 4,096 out/);assert.match(history,/datetime="2026-10-27T10:00:00Z"/);
  assert.doesNotMatch(history,/<button|<h[1-6]|<section|<details|<dialog/);
  assert.match(html,/1,508 in · 1,443 out/);
});

test('a missing exact preparation mapping is distinct from an observed attempt with unreported usage',()=>{
  const unlinked=render(data([preparation({model:null})]));
  assert.match(unlinked,/Usage unavailable · no exact model attempt linked/);
  assert.doesNotMatch(unlinked,/Usage not reported|No provider request|0 in|0 out/);
  const observed=render(data([preparation({model:model({input_units:null,output_units:null})})]));
  assert.match(observed,/Usage not reported/);assert.doesNotMatch(observed,/no exact model attempt linked|0 in|0 out/);
});

test('Brief preparation captions preserve partial, zero and arbitrarily large native decimal strings',()=>{
  assert.match(render(data([preparation({model:model({output_units:null})})])),/1,508 in · Output not reported/);
  assert.match(render(data([preparation({model:model({input_units:null})})])),/Input not reported · 1,443 out/);
  assert.match(render(data([preparation({model:model({input_units:'0',output_units:'0'})})])),/0 in · 0 out/);
  assert.match(render(data([preparation({model:model({input_units:'9007199254740993',output_units:'18446744073709551621'})})])),
    /9,007,199,254,740,993 in · 18,446,744,073,709,551,621 out/);
});

test('only exact native not_sent proof produces No provider request',()=>{
  assert.match(render(data([preparation({model:model({not_sent:true})})])),/No provider request/);
  assert.match(render(data([preparation({model:model({not_sent:'true'})})])),/1,508 in · 1,443 out/);
  assert.equal(replyUsage({not_sent:true}),'No provider request');
  assert.match(replyMetadata({created_at:stamp,model:null},{missingUsage:'Exact attribution unavailable'}),/Exact attribution unavailable/);
});

for(const status of ['succeeded','failed'])test(`Brief ${status} chat turns reuse the same exact usage metadata`,()=>{
  const record=data();record.goal_first.statements=[{id:'statement',body:'What still needs evidence?',created_at:stamp}];
  record.agent_conversations=[{id:'turn',agent:'brief',message:'What still needs evidence?',reply:'We can review the required evidence.',
    status,error:status==='failed'?'The reply was withheld.':null,model:model(),created_at:stamp}];
  const html=render(record);assert.match(html,/data-message-key="turn"[\s\S]*1,508 in · 1,443 out/);
  assert.equal((html.match(/class="chat-usage"/g)||[]).length,1);
});

test('pending Brief replies do not present a final usage caption',()=>{
  const record=data();record.goal_first.statements=[{id:'statement',body:'A pending message',created_at:stamp}];
  record.agent_conversations=[{id:'turn',agent:'brief',message:'A pending message',status:'pending',model:{},created_at:stamp}];
  assert.doesNotMatch(render(record),/class="chat-usage"|Usage not reported/);
});

test('native model labels and malformed count values remain escaped or unavailable',()=>{
  const html=render(data([preparation({model:model({model_id:'<script>fixture</script>',input_units:'<script>'})})]));
  assert.match(html,/Input unavailable · 1,443 out/);assert.match(html,/&lt;script&gt;fixture&lt;\/script&gt;/);
  assert.doesNotMatch(html,/<script>/);
});

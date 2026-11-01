import test from 'node:test';
import assert from 'node:assert/strict';
import {renderGoalEntry} from '../src/cases/sourcing-entry.js';
import {renderCaseMode,delegationReview,delegationPayload} from '../src/cases/delegation.js';
const data={id:'case-one',title:'Equipment',status:'active',context_fingerprint:'a'.repeat(64),active_requirement_version:2,active_authority_version:3,requirements:{requirements:[{label:'Units',value:2}]},goal_first:{original_goal:'Find two equipment units',entry_intent:'lead_requested',draft_version:1,input_version:1,control_version:1}};
test('entry requires a deliberate mode and preserves five independently selectable tools',()=>{
 const html=renderGoalEntry();assert.equal((html.match(/name="intent"/g)||[]).length,2);assert.doesNotMatch(html,/checked/);
 for(const tool of ['brief','research','qualification','comparison','outreach'])assert.match(html,new RegExp(`option value="${tool}"`));
 assert.match(html,/review a finite delegation/);assert.match(html,/name="goal"/);
});
test('the mode reflects native delegation rather than which role is open',()=>{
 assert.match(renderCaseMode(data),/Lead preparation · scope not delegated/);
 assert.match(renderCaseMode({...data,goal_first:{...data.goal_first,entry_intent:'specialist_task'}}),/Independent specialists/);
 assert.match(renderCaseMode({...data,goal_first:{...data.goal_first,entry_intent:'brief_only'}}),/Brief only · scope not delegated/);
 assert.match(renderCaseMode({...data,goal_first:{...data.goal_first,coordination:{status:'active',effective_status:'expired'}}}),/Delegation expired/);
 assert.doesNotMatch(renderCaseMode(data,{enabled:false}),/data-case-mode/);
});
test('native case adoption displays exact requirements and binds its source snapshot',()=>{
 const html=renderCaseMode({...data,goal_first:null});assert.match(html,/Units: 2/);assert.match(html,/name="fingerprint" value="a{64}"/);assert.match(html,/data-case-id="case-one"/);assert.match(html,/data-case-adoption hidden/);
 assert.match(renderCaseMode({...data,status:'stopped',goal_first:null}),/data-case-mode="adopt" disabled/);
});
test('active delegation exposes close while an expired one offers an explicit replacement',()=>{
 const parent={status:'active',effective_status:'active',run_id:'old-run',scope:'Review equipment',deadline:new Date().toISOString(),decisions_used:1,max_decisions:2,work_items_used:0,max_work_items:2};
 const active={...data,goal_first:{...data.goal_first,coordination:parent}};
 assert.match(delegationReview(active),/goal-close-delegation-form/);assert.doesNotMatch(delegationReview(active),/goal-delegate-form/);
 const expired={...data,goal_first:{...data.goal_first,coordination:{...parent,effective_status:'expired'}}};
 assert.match(delegationReview(expired),/goal-delegate-form/);assert.match(delegationReview(expired),/history, native Research limits and accounting remain/);
 const values=new FormData();values.append('action','qualify_supplier');values.set('scope','Review these exact requirements');values.set('deadline',new Date(Date.now()+60000).toISOString());values.set('max_decisions','2');values.set('max_work_items','1');
 assert.equal(delegationPayload(expired,values,'replacement').replaces_run_id,'old-run');
});

test('delegation shows the newest admitted decision even when saved keys sort in reverse time',()=>{
 const coordination={status:'active',scope:'Review equipment',deadline:'2026-10-31T16:58:00Z',decisions_used:2,max_decisions:4,work_items_used:3,max_work_items:5,
  decisions:{a_later:{slot:2,status:'reviewed',content:{reason:'Prepare the selected supplier request.'}},z_earlier:{slot:1,status:'reviewed',content:{reason:'Refresh stale qualification first.'}}}};
 const before=JSON.stringify(coordination);
 const html=delegationReview({...data,goal_first:{...data.goal_first,coordination}});
 assert.match(html,/Prepare the selected supplier request/);
 assert.doesNotMatch(html,/Refresh stale qualification first/);
 assert.equal(JSON.stringify(coordination),before);
});

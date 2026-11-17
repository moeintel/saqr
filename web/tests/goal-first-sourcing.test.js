import test from 'node:test';
import assert from 'node:assert/strict';
import {renderGoalEntry,renderGoalWorkspace,goalStatus,goalProjectionSignature,goalResearchSignature} from '../src/cases/goal-first.js';
import {renderBriefDetails} from '../src/cases/brief-chat.js';

function saved(){return {id:'case_fixture',status:'active',active_requirement_version:1,active_authority_version:1,
  mandate:{allowed_actions:[],operating_budget:'0'},completion:{},requirements:{requirements:[]},
  operating_budget:{remaining_aed:'0'},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],
  agent_conversations:[],goal_first:{original_goal:'Buy GPUs in Abu Dhabi',draft_version:1,
    confirmed_requirement_version:null,authority_state:'unconfigured',control_state:'active',input_state:'ready',
    facts:[],questions:[],statements:[],preparations:[]}};}

test('goal entry asks for the goal and optional files without the legacy wizard',()=>{
  const html=renderGoalEntry();
  assert.match(html,/Tell me what you need to source/);assert.match(html,/name="goal"/);
  assert.match(html,/name="files" type="file" multiple/);assert.match(html,/aria-label="Send request"/);
  assert.doesNotMatch(html,/name="(?:category|jurisdiction|title|mandate|operating_budget)"/);
});
test('canonical workspace retains one case and four role links with no live action',()=>{
  const html=renderGoalWorkspace(saved());
  const tools=renderBriefDetails(saved(),goalStatus(saved()));
  assert.match(html,/data-case-id="case_fixture"/);
  assert.equal((tools.match(/data-goal-view="agent-/g)||[]).length,4);
  assert.match(html,/Requirements not confirmed/);assert.match(tools,/Not set/);
  assert.match(html,/aria-label="Send message"/);assert.match(tools,/Add a fact or requirement/);
  assert.equal((html.match(/<aside[^>]*aria-label="Case work"/g)||[]).length,1);
  assert.doesNotMatch(html,/Reply setup|Save context/);
  assert.doesNotMatch(html,/<button[^>]*>Send supplier|<button[^>]*>Purchase|<button[^>]*>Award|data-goal-action="collect"/);
});
test('states come from backend projection and count alone cannot become ready',()=>{
  const data=saved();data.suppliers=[{id:'one'}];
  assert.equal(goalStatus(data).status,'blocked');
  data.goal_first.progress={status:'partial',label:'Partial',detail:'Evidence is incomplete.'};
  assert.deepEqual(goalStatus(data),data.goal_first.progress);
  assert.match(renderGoalWorkspace(data),/Evidence is incomplete/);
});
test('one material question is visible and deferral is only offered where allowed',()=>{
  const data=saved();data.goal_first.questions=[{id:'question_budget',version:1,status:'open',text:'What budget?',reason:'For affordability.',blocks:['check_affordability'],deferrable:true},
    {id:'question_date',version:1,status:'open',text:'Which date?',reason:'For availability.',blocks:['check_availability'],deferrable:false}];
  const html=renderGoalWorkspace(data);assert.match(html,/What budget/);assert.doesNotMatch(html,/Which date/);
  assert.match(html,/Not decided/);assert.match(html,/Needed to check affordability/);
});
test('untrusted goal, reply and provenance values render as text',()=>{
  const data=saved();data.goal_first.original_goal='<img src=x onerror=alert(1)>';
  data.goal_first.statements=[{id:'statement_one',body:'<script>bad()</script>'}];
  const html=renderGoalWorkspace(data);assert.doesNotMatch(html,/<img[^>]*onerror|<script/);
  assert.match(html,/&lt;script&gt;/);
});
test('selected input recovery is visible before preparation and stopped edits disable',()=>{
  const data=saved();data.status='stopped';data.goal_first.input_state='awaiting_inputs';
  const html=renderGoalWorkspace(data);assert.match(html,/Finish adding your documents/);
  assert.match(html,/Continue without the listed failed or skipped files/);
  assert.match(renderBriefDetails(data,goalStatus(data)),/data-goal-action="prepare" disabled/);
});

test('recovery requires proven owner exit and current recovery control',()=>{
  const data=saved();data.goal_first.pending_preparation={id:'preparation_one',owner_exited:false,can_recover:false};
  assert.match(renderGoalWorkspace(data),/has not proven exit/);
  assert.match(renderGoalWorkspace(data),/data-goal-action="recover" disabled/);
  data.goal_first.pending_preparation={id:'preparation_one',owner_exited:true,can_recover:true};
  assert.match(renderGoalWorkspace(data),/data-goal-action="recover" >/);
});
test('research scope is a compact review action and current permission disables editing',()=>{
  const data=saved();data.goal_first.research_scope={confirmed:false};
  assert.match(renderBriefDetails(data,goalStatus(data)),/Review research scope/);
  assert.doesNotMatch(renderGoalWorkspace(data),/id="goal-scope-form"/);
  data.goal_first.permissions={can_operate:false,can_control:false};
  assert.match(renderBriefDetails(data,goalStatus(data)),/data-goal-action="add-fact" disabled/);
});

test('passive readiness timestamps cannot remount an unchanged working editor',()=>{
  const a=saved().goal_first;a.readiness=[{action:'lookup_records',eligible:true,evaluated_at:'earlier'}];
  const b=structuredClone(a);b.readiness[0].evaluated_at='later';
  assert.equal(goalProjectionSignature(a),goalProjectionSignature(b));
  b.readiness[0].eligible=false;
  assert.notEqual(goalProjectionSignature(a),goalProjectionSignature(b));
});

test('report read time cannot replace a goal editor, while changed source expiry still does',()=>{
  const a={report:{request:{as_of:'earlier'},status:'Partial'},state:{sources:[{expired:false}]}};
  const b=structuredClone(a);b.report.request.as_of='later';
  assert.equal(goalResearchSignature(a),goalResearchSignature(b));
  b.state.sources[0].expired=true;
  assert.notEqual(goalResearchSignature(a),goalResearchSignature(b));
});

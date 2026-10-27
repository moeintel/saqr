import test from 'node:test';
import assert from 'node:assert/strict';
import {renderGoalEntry,renderGoalWorkspace,goalStatus} from '../src/cases/goal-first.js';

function saved(){return {id:'case_fixture',status:'active',active_requirement_version:1,active_authority_version:1,
  mandate:{allowed_actions:[],operating_budget:'0'},completion:{},requirements:{requirements:[]},
  operating_budget:{remaining_aed:'0'},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],
  agent_conversations:[],goal_first:{original_goal:'Buy GPUs in Abu Dhabi',draft_version:1,
    confirmed_requirement_version:null,authority_state:'unconfigured',control_state:'active',input_state:'ready',
    facts:[],questions:[],statements:[],preparations:[]}};}

test('goal entry asks for the goal and optional files without the legacy wizard',()=>{
  const html=renderGoalEntry();
  assert.match(html,/What are you sourcing/);assert.match(html,/name="goal"/);
  assert.match(html,/name="files" type="file" multiple/);assert.match(html,/Start sourcing/);
  assert.doesNotMatch(html,/name="(?:category|jurisdiction|title|mandate|operating_budget)"/);
});
test('canonical workspace retains one case and five specialist links with no live action',()=>{
  const html=renderGoalWorkspace(saved());
  assert.match(html,/data-case-id="case_fixture"/);
  assert.equal((html.match(/data-goal-view="agent-/g)||[]).length,5);
  assert.match(html,/No confirmed requirements/);assert.match(html,/unconfigured/);
  assert.match(html,/Context is saved first/);assert.match(html,/Add a fact or constraint/);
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
  assert.match(html,/Not decided/);assert.match(html,/Needed for: Check affordability/);
});
test('untrusted goal, reply and provenance values render as text',()=>{
  const data=saved();data.goal_first.original_goal='<img src=x onerror=alert(1)>';
  data.goal_first.statements=[{id:'statement_one',body:'<script>bad()</script>'}];
  const html=renderGoalWorkspace(data);assert.doesNotMatch(html,/<img|<script/);
  assert.match(html,/&lt;script&gt;/);
});
test('selected input recovery is visible before preparation and stopped edits disable',()=>{
  const data=saved();data.status='stopped';data.goal_first.input_state='awaiting_inputs';
  const html=renderGoalWorkspace(data);assert.match(html,/Finish adding your context/);
  assert.match(html,/Continue without the listed failed or skipped files/);
  assert.match(html,/data-goal-action="prepare" disabled/);
});

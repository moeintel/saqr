import {renderSpecialistCaseNavigation} from '../src/agents/conversation.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderCaseNavigation} from '../src/components/workflow-view.js';

const data={id:'case-one',title:'Equipment',status:'active',context_fingerprint:'a'.repeat(64),
 active_requirement_version:2,active_authority_version:3,requirements:{requirements:[{label:'Units',value:2}]},
 goal_first:{entry_intent:'brief_only',draft_version:2,permissions:{can_control:true}}};

test('the specialist fleet replaces idle mode copy and the duplicate five-stage strip',()=>{
 for(const entry_intent of ['brief_only','lead_requested','specialist_task']) {
  const item={...data,goal_first:{...data.goal_first,entry_intent}};
  assert.equal(renderCaseNavigation(item,{specialist:true}), '');
 }
 assert.equal(renderCaseNavigation({...data,goal_first:{...data.goal_first,coordination:{status:'closed'}}},{specialist:true}),'');
 const records=renderCaseNavigation(data);
 assert.match(records,/aria-label="Case work areas"/);
 assert.equal((records.match(/class="journey-stage/g)||[]).length,5);
});

test('an open delegation retains compact native state and its review action in specialist views',()=>{
 for(const effective_status of ['active','paused','expired','exhausted']) {
  const item={...data,run:{reason:'Review the current recorded supplier gap.'},goal_first:{...data.goal_first,
   coordination:{status:'active',effective_status}}};
  const before=JSON.stringify(item),html=renderCaseNavigation(item,{specialist:true});
  assert.match(html,/case-mode-compact/);
  assert.match(html,/aria-label="Case delegation"/);
  assert.match(html,/data-case-mode="delegation"/);
  assert.match(html,/Review the current recorded supplier gap/);
  assert.doesNotMatch(html,/journey-stage|Case records|class="eyebrow"|Use a specialist/);
  assert.equal(JSON.stringify(item),before);
 }
 const denied={...data,goal_first:{...data.goal_first,permissions:{can_control:false},coordination:{status:'active'}}};
 assert.match(renderCaseNavigation(denied,{specialist:true}),/data-case-mode="delegation" disabled/);
});

test('legacy specialist case adoption retains its exact snapshot without the duplicate strip',()=>{
 const html=renderCaseNavigation({...data,goal_first:null},{specialist:true});
 assert.match(html,/data-case-mode="adopt"/);
 assert.match(html,/data-case-adoption hidden data-case-id="case-one"/);
 assert.match(html,/name="fingerprint" value="a{64}"/);
 assert.match(html,/Units: 2/);
 assert.doesNotMatch(html,/journey-stage|Case work areas/);
 assert.equal(renderCaseNavigation(data,{specialist:true,enabled:false}),'');
});

test('specialist case composition keeps current input and review actions using a stable layout class',()=>{
 const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
 const css=readFileSync(new URL('../src/cases/goal-first.css',import.meta.url),'utf8');
 const consistency=readFileSync(new URL('../src/app-consistency.css',import.meta.url),'utf8');
 assert.match(app,/renderCaseNavigation\(state.current,\{specialist:state.tab.startsWith\('agent-'\)/);
 assert.match(app,/classList.toggle\('goal-specialist-case'/);
 assert.match(app,/insertAdjacentHTML\('afterbegin',renderGoalInputSettlement/);
 const actions=renderSpecialistCaseNavigation('research',{...data,documents:[{id:'doc'}]},{document_coverage_version:2});
 assert.match(actions,/data-goal-action="requirements"[^>]*>Review the brief/);
 assert.match(actions,/data-goal-action="coverage"[^>]*>Review document text/);
 assert.doesNotMatch(renderSpecialistCaseNavigation('research',data,{document_coverage_version:2}),/data-goal-action="coverage"/);
 assert.doesNotMatch(app+css+consistency,/goal-case-return/);
 assert.match(css,/#tab-content.goal-specialist-case/);
 assert.match(consistency,/#tab-content.goal-specialist-case/);
});

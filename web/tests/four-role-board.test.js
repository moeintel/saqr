import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {ROLE_CONTRACT,ROLE_CONTRACT_SHA256} from '../src/agents/role-contract.js';
import {createHash} from 'node:crypto';
import {ROLE_ROSTER,capabilityOf,ownerOf,capabilityTabs} from '../src/agents/roles.js';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {personaFor,personaDialog} from '../src/agents/personas.js';
import {delegationPayload,delegationReview} from '../src/cases/delegation.js';

test('one authored contract supplies the four owners and all five independent specialist tools',async()=>{
 const bytes=await readFile(new URL('../../backend/src/saqr/contracts/agent_roles.json',import.meta.url));
 assert.equal(createHash('sha256').update(bytes).digest('hex'),ROLE_CONTRACT_SHA256);
 assert.deepEqual(JSON.parse(bytes),ROLE_CONTRACT);
 assert.equal(ROLE_ROSTER.length,4);
 assert.equal(ownerOf('research'),ownerOf('qualification'));
 for(const capability of ['brief','research','qualification','outreach','comparison'])assert.ok(ownerOf(capability));
});
test('each capability opens inside one four-card canvas without duplicating cases or map artwork',()=>{
 for(const capability of ['brief','research','qualification','outreach','comparison']){
  const html=renderSourcingDesk([],{mode:'recorded',agent:capability});
  assert.equal((html.match(/class="staff-badge/g)||[]).length,4);
  assert.equal((html.match(/id="command-agent-panel"/g)||[]).length,1);
  assert.equal((html.match(/aria-current="true"/g)||[]).length,1);
  assert.match(html,/agent-orbit-viewport/);
  assert.match(html,/hub-seal/);assert.equal((html.match(/class="orbit-route"/g)||[]).length,4);
 }
});
test('Supplier Intelligence keeps explicit Research and Qualification routes in the same case',()=>{
 const tabs=capabilityTabs('qualification',{caseId:'case-one'});
 assert.match(tabs,/data-view="agent-research"/);
 assert.match(tabs,/data-view="agent-qualification" aria-current="page"/);
 assert.doesNotMatch(tabs,/data-agent-new|new-case/);
 assert.equal(capabilityTabs('brief'),'');
});
test('old and current conversations decode to the same independent capability',()=>{
 assert.equal(capabilityOf({agent:'qualification',role_contract_version:1}),'qualification');
 assert.equal(capabilityOf({agent:'supplier_intelligence',capability:'qualification',role_contract_version:2}),'qualification');
 assert.equal(capabilityOf({agent:'unknown',role_contract_version:1}),null);
});
test('conflicting old SI avatars stay saved until a current owner choice is explicit',()=>{
 const values={agent_personas:{research:'gen-1',qualification:'gen-3'}};
 const before=JSON.stringify(values);
 assert.equal(personaFor('research',values),null);
 assert.equal(personaFor('qualification',values),null);
 assert.match(personaDialog({stage:'research',name:'Supplier Intelligence'},values),/Both are preserved/);
 assert.equal(JSON.stringify(values),before);
 values.agent_personas.supplier_intelligence='gen-6';
 assert.equal(personaFor('research',values).id,'gen-6');
 assert.equal(personaFor('qualification',values).id,'gen-6');
});
const data={active_requirement_version:3,active_authority_version:4,goal_first:{original_goal:'Find qualified suppliers for this request.',draft_version:2,input_version:5,control_version:6}};
test('delegation review requires all finite bounds and selects no work by default',()=>{
 const html=delegationReview(data);
 for(const name of ['scope','deadline','max_decisions','max_work_items'])assert.match(html,new RegExp(`name="${name}"[^>]*required`));
 assert.doesNotMatch(html,/checked|name="deadline"[^>]*value=/);
 const values=new FormData();values.set('deadline',new Date(Date.now()+60000).toISOString());
 assert.throws(()=>delegationPayload(data,values,'one'),/exact specialist work/);
 values.append('action','research');values.set('scope','Research only in this exact scope.');values.set('max_decisions','2');values.set('max_work_items','1');
 const payload=delegationPayload(data,values,'one');
 assert.deepEqual([payload.expected_draft_version,payload.expected_input_version,payload.expected_control_version,payload.expected_native_requirement_version,payload.expected_authority_version],[2,5,6,3,4]);
 assert.equal(payload.max_work_items,1);
 assert.deepEqual(payload.actions,['research']);
});

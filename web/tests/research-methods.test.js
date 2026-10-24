import test from 'node:test';
import assert from 'node:assert/strict';
import {agentConcepts,renderAgentConcept} from '../../docs/history/reviews/2026-10-10-market-research-foundation/settings-proposed/web/src/agents/concepts.js';
import {renderResearchMethods,renderOutreachResearchQuestions} from '../src/agents/research-methods.js';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

const data={status:'active',evidence:[{id:'reply',supplier_id:'s1',evidence_status:'supplier_stated',source_label:'Recorded reply',passage:'Available on the date.'},
  {id:'other',supplier_id:'s2',evidence_status:'supported',source_label:'Other supplier',passage:'Different supplier.'}],
  research:{status:'ready_for_qualification',is_stale:false,state:{scope:'internal_only',sources:[
    {id:'saved',type:'saved_record',title:'Case document',supplier_name:'Known supplier',retrieved_at:'2025-01-01',evidence_status:'supplier_stated'},
    {id:'history',type:'historical_record',title:'Earlier case',supplier_name:'Previous supplier',retrieved_at:'2024-01-01',expired:true}],
    candidates:[{name:'Example <supplier>',questions:[{question:'Are you available?',reason:'Only supplier can confirm.'}],claims:[
      {claim_key:'registration',statement:'Listed in a register',passage:'Register <excerpt>',source_relationship:'third_party_or_record',source_id:'registry'}]}],
    supplier_questions:[{id:'question',supplier_id:'s1',question:'Confirm date?',reason:'Current availability',requirement_version:1,status:'open'},
      {id:'other-q',supplier_id:'s2',question:'Other supplier question?',reason:'Other',requirement_version:1,status:'open'}]}}};

test('preserved 9 October concept snapshot has both saved responses and four reserved explanation slots',()=>{
  assert.equal(agentConcepts.length,5);
  assert.equal(agentConcepts.filter(c=>c.status==='approved').length,1);
  const html=renderAgentConcept(1);
  assert.match(html,/Written concept proposal · full saved response/);
  assert.match(html,/Text visual · full saved response/);
  assert.match(html,/RETURN THE RESEARCH FINDINGS/);
  assert.match(html,/Original snapshot note/);
  for(const i of [0,2,3,4])assert.match(renderAgentConcept(i),/space is reserved/);
});

test('research displays dated internal evidence and claim-specific unknowns safely',()=>{
  const html=renderResearchMethods(data);
  assert.match(html,/no external market search ran/);
  assert.match(html,/Current case evidence · 1/);
  assert.match(html,/Earlier case · 2024-01-01 · Expired/);
  assert.match(html,/Register &lt;excerpt&gt;/);
  assert.match(html,/independent verification remains unresolved/);
  assert.match(html,/data-research-outreach="0"/);
  const first=html.split('data-research-answer="question"')[0].split('<select').at(-1);
  assert.match(first,/value="reply"/);
  assert.doesNotMatch(first,/value="other"/);
});

test('active, changed and stopped research cannot link answers',()=>{
  for(const changes of [{status:'running'},{is_stale:true},{status:'stopped'}]){
    const html=renderResearchMethods({...data,research:{...data.research,...changes}});
    assert.match(html,/data-research-answer="question" disabled/);
  }
});

test('Outreach displays only the selected supplier questions and flags old briefs',()=>{
  const html=renderOutreachResearchQuestions({...data,research:{...data.research,is_stale:true}},'s1');
  assert.match(html,/Confirm date\?/);
  assert.doesNotMatch(html,/Other supplier question/);
  assert.match(html,/earlier brief; reassess/);
});

test('current methods reference and preserved predecessor match their source lock',()=>{
  const lock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.4/SOURCE_LOCK.json',import.meta.url)));
  const hash=path=>createHash('sha256').update(readFileSync(new URL(`../../${path}`,import.meta.url))).digest('hex');
  assert.equal(hash(lock.canonicalPath),lock.canonicalSha256);
  assert.equal(hash(lock.previousReference.path),lock.previousReference.sha256);
  assert.equal(lock.previousReference.sha256,'24587398a7c89275b52ec8f02a00a7acf735e0c074cde8f949be026ab4b19cf9');
});

test('saving and Outreach require current complete review while answer linking stays available',()=>{
 const pending=renderResearchMethods(data);
 assert.match(pending,/data-research-outreach="0" disabled/);
 assert.doesNotMatch(pending,/data-research-answer="question" disabled/);
 const current=renderResearchMethods({...data,research:{...data.research,state:{...data.research.state,review_current:true}}});
 assert.doesNotMatch(current,/data-research-outreach="0" disabled/);
 assert.match(current,/Final text-support review complete/);
 const failed=renderResearchMethods({...data,research:{...data.research,state:{...data.research.state,review:{results:{id:{text_support:'contradicted',reason:'Condition <not met>'}}}}}});
 assert.match(failed,/contradicted/);
 assert.match(failed,/Condition &lt;not met&gt;/);
});

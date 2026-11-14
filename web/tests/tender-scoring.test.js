import test from 'node:test';
import assert from 'node:assert/strict';
import {renderTenderMatrix,tenderAssessmentPayload} from '../src/comparisons/tender.js';
import {renderComparison} from '../src/comparisons/table.js';
import {authorityPayload,renderAuthorityForm} from '../src/cases/authority.js';
import {renderWorkingSheet} from '../src/agents/working-sheet.js';

const policy={criteria:[['understanding',20],['design',15],['venue',20],['team',20],['governance',15],['presentation',10]].map(([key,weight])=>({key,label:key,weight,guidance:'Review exact supporting sources.'})),minimum_technical_score:'75',technical_weight:70,commercial_weight:30,source_note:'Buyer-approved policy'};
const data=()=>({id:'case',status:'active',active_requirement_version:1,active_authority_version:1,context_fingerprint:'a'.repeat(64),completion:{tender_scoring:policy},mandate:{},suppliers:[{id:'supplier',name:'Constructed bidder'}],quotations:[],evidence:[],tender_scoring:{policy,suppliers:[{supplier_id:'supplier',status:'pending',technical_score:null,assessment_id:null,is_stale:false,criteria:policy.criteria.map(c=>({...c,contribution:null}))}]}});

function form({raw='',sources=[],checked=true}={}) {
  const field={dataset:{tenderCriterion:'team'},querySelector(selector){return {value:selector==='[data-tender-score]'?raw:'Reviewed supporting source.'};},querySelectorAll(){return sources.map(s=>({querySelector(selector){return {value:selector==='[data-tender-evidence]'?s.id:s.excerpt};}}));}};
  return {dataset:{tenderSupplier:'supplier',tenderQuotation:'quote',tenderContext:'a'.repeat(64),tenderAssessment:''},querySelectorAll(){return [field];},querySelector(){return {checked};}};
}

test('the complete six-criterion matrix is visible even without an offer or comparison',()=>{
  const d=data(),html=renderComparison(d);
  assert.match(html,/Tender scoring matrix/);assert.match(html,/75 \/ 100/);assert.match(html,/70% technical \/ 30% commercial/);
  for(const c of policy.criteria)assert.match(html,new RegExp(c.label));
  assert.match(html,/Technical Pending/);assert.match(html,/No offer recorded/);assert.match(html,/data-action="compare"/);
  assert.doesNotMatch(html,/data-tender-score|Save reviewed assessment/);
});

test('the visible Commercial work panel opens the same-case scorecard in legacy and goal-first layouts',()=>{
  for(const goal_first of [null,{mode:'goal_first_v1'}]){
    const d={...data(),goal_first};
    const html=renderWorkingSheet(d,'comparison');
    assert.match(html,/data-case="case" data-view="decision">Review tender scoring and comparison/);
    assert.doesNotMatch(html,/\shidden(?:\s|>)/);
    for(const stage of ['brief','qualification','outreach'])assert.doesNotMatch(renderWorkingSheet(d,stage),/Review tender scoring/);
  }
  const d=data();d.completion={};assert.doesNotMatch(renderWorkingSheet(d,'comparison'),/Review tender scoring/);
});

test('blank scores remain null and an explicitly entered zero remains a scored zero',()=>{
  assert.equal(tenderAssessmentPayload(form()).criteria[0].score,null);
  const result=tenderAssessmentPayload(form({raw:'0',sources:[{id:'proof',excerpt:'An exact retained source.'}]}));
  assert.equal(result.criteria[0].score,'0');assert.equal(result.expected_assessment_id,null);
  assert.equal(result.expected_context_fingerprint,'a'.repeat(64));
});

test('the payload requires deliberate review, a valid score and paired exact sources',()=>{
  assert.throws(()=>tenderAssessmentPayload(form({checked:false})),/Confirm your review/);
  assert.throws(()=>tenderAssessmentPayload(form({raw:'80'})),/supporting evidence/);
  for(const raw of ['-1','100.001','NaN','75.0001'])assert.throws(()=>tenderAssessmentPayload(form({raw})),/0 to 100/);
  assert.throws(()=>tenderAssessmentPayload(form({sources:[{id:'proof',excerpt:''}]})),/exact excerpt/);
});

test('an offer exposes six empty score fields without silently prefilling zero',()=>{
  const d=data();d.quotations=[{id:'quote',supplier_id:'supplier',revision:1}];
  const html=renderTenderMatrix(d);
  assert.equal((html.match(/data-tender-score/g)||[]).length,6);
  assert.equal((html.match(/placeholder="Pending"/g)||[]).length,6);
  assert.match(html,/data-tender-quotation="quote"/);
  assert.match(html,/I reviewed these scores/);
  assert.doesNotMatch(html,/data-tender-score[^>]*value="0"/);
});

test('stale scores show re-review, retained values and no current overall score',()=>{
  const d=data();d.quotations=[{id:'quote',supplier_id:'supplier',revision:2}];
  Object.assign(d.tender_scoring.suppliers[0],{is_stale:true,assessment_id:'old-review',assessment:{criteria:[{key:'team',score:'80',rationale:'Earlier buyer assessment.',sources:[{evidence_id:'proof',excerpt:'Exact old source.'}]}]}});
  const html=renderTenderMatrix(d);
  assert.match(html,/Re-review required/);assert.match(html,/They do not count/);assert.match(html,/value="80"/);
  assert.match(html,/Overall Pending/);assert.match(html,/data-tender-assessment="old-review"/);
});

test('a below-threshold technical result has an explicit visible exclusion reason',()=>{
  const d=data();Object.assign(d.tender_scoring.suppliers[0],{status:'fail',technical_score:'74.999'});
  const html=renderTenderMatrix(d);assert.match(html,/Below the technical pass mark of 75 \/ 100/);
  assert.match(html,/excluded from tender ranking/);
});

test('weighted technical precision cannot round a failing score up to the pass mark',()=>{
  const d=data();Object.assign(d.tender_scoring.suppliers[0],{status:'fail',technical_score:'74.9998'});
  const html=renderTenderMatrix(d);assert.match(html,/Technical 74\.9998 \/ 100/);
  assert.doesNotMatch(html,/Technical 75 \/ 100/);
});

test('unrelated working-limit edits preserve the active matrix and hide the legacy price-weight control',()=>{
  const d=data();d.completion.price_weight=1;
  const formData=new FormData();
  for(const [k,v] of Object.entries({recipient_mode:'case',max_follow_ups:'0',max_negotiation_rounds:'0',minimum_qualified_suppliers:'2',minimum_comparable_quotes:'2',reason:'Reviewed limits'}))formData.set(k,v);
  assert.deepEqual(authorityPayload(formData,d).completion.tender_scoring,policy);
  for(const compact of [false,true]){
    const html=renderAuthorityForm(d,{compact,section:'comparison'});
    assert.match(html,/70% technical \/ 30% commercial/);assert.doesNotMatch(html,/name="price_weight"/);
  }
});

test('criterion labels, source excerpts and supplier names are escaped',()=>{
  const d=data();d.suppliers[0].name='<img src=x onerror=bad()>';
  d.completion.tender_scoring={...policy,source_note:'<script>bad()</script>'};
  const html=renderTenderMatrix(d);assert.doesNotMatch(html,/<script>|<img/);assert.match(html,/&lt;script&gt;/);
});

test('score history remains visible with its saved criterion labels and exact excerpts',()=>{
  const d=data();d.tender_scoring.suppliers[0].history=[{id:'old',quotation_id:'quote',created_at:'2026-01-01',reviewed_by:'buyer',assessment:{policy,criteria:[{key:'team',score:'80',rationale:'Reviewed named team.',sources:[{evidence_id:'proof',excerpt:'Exact preserved evidence.'}]}]}}];
  const html=renderTenderMatrix(d);assert.match(html,/Saved assessment history \(1\)/);assert.match(html,/80 \/ 100/);assert.match(html,/Exact preserved evidence/);
});

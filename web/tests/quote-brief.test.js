import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {canConfirm,confirmRates,goal,reviewBrief,suggestIssuer} from '../src/agents/quote-brief.js';
import {coverage} from '../src/agents/recommendation-pack.js';
import {renderComparison} from '../src/comparisons/table.js';

const prefix='pair-00000000-1111-2222-3333-444444444444-';
const files=['cedar-01','falcon-01'].map((id,i)=>new File([
  readFileSync(new URL('../../tests/fixtures/fall-2026-r6-quotes/assets/'+id+'.txt',import.meta.url))
], 'renamed-'+i+'.txt'));
const source={page:1,excerpt:'First <line>'};
function sample(){
  const suppliers=['A','B'].map((name,i)=>({id:'s'+i,name}));
  const documents=suppliers.map((s,i)=>({id:'d'+i,filename:files[i].name,pages:[{text:source.excerpt}],
    sha256:'file-'+i,supplier_id:s.id,extraction_status:'extracted',included:true}));
  const facts=Object.fromEntries('model quantity payload reach sdk warranty location delivery freight installation training vat'
    .split(' ').map(key=>[key,{value:key,source}]));
  const pair=documents.map((doc,i)=>({
    id:'analysis'+i,case_id:'case',capability:'comparison',request_key:prefix+i,
    context_fingerprint:'basis',supplier_id:doc.supplier_id,document_id:doc.id,status:'proposed',is_stale:false,
    model:{fact_method:'quoted_rates_v1'},body:{classroom_pair:true,rate_review:{arithmetic_agrees:true,facts},
      offer:{supplier_name:suppliers[i].name,currency:'AED',lines:[],charges:[{source}],conditions:[],total_source:source},
      assessment:{lines:[],questions:[]}}
  }));
  return {id:'case',suppliers,documents,agent_analyses:pair,quotations:[],context_fingerprint:'basis',
    active_authority_version:1,active_requirement_version:1,mandate:{allowed_actions:[],purchase_authority:false},
    goal_first:{facts:[],permissions:{can_control:true,can_operate:true},original_goal:goal,entry_intent:'specialist_task',
      input_manifest:{documents},control_state:'active',input_state:'ready'}};
}

test('issuer suggestions depend on both original headers, never on the filename',async()=>{
  assert.deepEqual(await Promise.all(files.map(suggestIssuer)),[
    {name:'Cedar Automation Lab',r6:true},{name:'Falcon Lab Robotics',r6:true}]);
  assert.equal(await suggestIssuer(new File(['Just some text'],'cedar-01.txt')),null);
  assert.equal(await suggestIssuer(new File([await files[0].text()],'quote.pdf')),null);
});

test('only a fresh opted-in pair with full linked evidence can offer combined confirmation',()=>{
  const data=sample();
  const pair=data.agent_analyses;
  assert.equal(canConfirm(data,pair),true);
  const preview=reviewBrief(pair,data.documents);
  assert.match(preview,/Confirm &amp; compare/);
  assert.match(preview,/type="checkbox" required/);
  assert.match(preview,/First &lt;line&gt;/);
  assert.doesNotMatch(preview,/type="number"|<line>/);
  const results=coverage(pair,['A','B'],data.documents);
  assert.match(results,/12 \/ 12 · 100%/);
  assert.match(results,/F1 are unscored/);
  for(const change of [
    d=>{d.goal_first.original_goal='Different scope';},d=>{d.goal_first.permissions.can_control=false;},
    d=>{d.quotations.push({});},d=>{d.active_authority_version++;},d=>{d.mandate.allowed_actions.push('purchase');},
    d=>{d.agent_analyses[0].body.classroom_pair=false;},d=>{d.agent_analyses[1].is_stale=true;},
    d=>{d.agent_analyses[1].body.offer.currency='GBP';},d=>{d.suppliers[0].name='different';},
    d=>{d.agent_analyses[1].body.rate_review.arithmetic_agrees=false;},
    d=>{delete d.agent_analyses[0].body.rate_review.facts.reach;}
  ]){
    const changed=sample();change(changed);
    assert.ok(!canConfirm(changed,changed.agent_analyses));
  }
});

test('a replaced analysis stops the workflow before any write',async()=>{
  const data=sample(),pair=structuredClone(data.agent_analyses);
  data.agent_analyses[1].id='other';
  await assert.rejects(confirmRates({getCase:async()=>data},
    {id:data.id,pair,originals:data.documents,basis:data.context_fingerprint},()=>{},()=>{}),/case or quote details changed/);
});

test('Decision folds passes only, keeps unknowns and failures visible and withholds an incomplete score',()=>{
  const gates=['unknown','pass','fail'].map(status=>({status,label:status+' test',evidence_id:status}));
  const decision={status:'incomplete',is_stale:false,requirement_version:1,recommendation:{reason:'Review'},
    comparison:[{supplier_id:'s0',supplier_name:'A',gates,unknowns:[],eligible:false,ranking:{score:'1'}}]};
  const html=renderComparison({...sample(),latest_decision_package:decision});
  assert.match(html,/unknown test.*fail test.*data-decision-rows.*1 \/ 3 passed<\/button><div hidden>\s*.*pass test/s);
  assert.match(html,/data-evidence="pass"/);
  assert.doesNotMatch(html,/Weighted score/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {authorityPayload, renderAuthority} from '../src/cases/authority.js';
import {renderComparison} from '../src/comparisons/table.js';

test('authority edits preserve declared TCO and explicitly accept a zero budget',()=>{
  const data=new FormData();
  for(const [key,value] of Object.entries({recipient_mode:'case',operating_budget:'0',price_weight:'2',max_follow_ups:'1',max_negotiation_rounds:'1',minimum_qualified_suppliers:'1',minimum_comparable_quotes:'1',reason:'Buyer review'}))data.set(key,value);
  const scope={years:3,components:[{key:'maintenance',label:'Maintenance',period:'annual'}]};
  const result=authorityPayload(data,{mandate:{operating_budget:'10'},completion:{tco:scope},active_authority_version:2});
  assert.equal(result.mandate.operating_budget,'0');
  assert.equal(result.completion.price_weight,2);
  assert.deepEqual(result.completion.tco,scope);
  data.set('tco_years','5');data.set('tco_components','maintenance | Maintenance | annual\ndisposal | Disposal | one_time');
  assert.equal(authorityPayload(data,{mandate:{},completion:{},active_authority_version:2}).completion.tco.components.length,2);
  data.set('tco_components','maintenance | Maintenance | monthly');
  assert.throws(()=>authorityPayload(data,{mandate:{},completion:{},active_authority_version:2}),/annual or one_time/);
});

test('comparison exposes weighted contributions and lifecycle source links',()=>{
  const html=renderComparison({status:'active',active_requirement_version:1,requirements:{requirements:[]},quotations:[],latest_decision_package:{status:'decision_ready',is_stale:false,requirement_version:1,recommendation:{supplier_id:'one',supplier_name:'Premium',reason:'Declared weights',buyer_authority:'Buyer chooses'},comparison:[{supplier_id:'one',supplier_name:'Premium',quote_revision:1,gates:[],unknowns:[],eligible:true,total:'110',currency:'AED',ranking:{score:'0.9',criteria:[{label:'Quality',weight:'2',utility:'1',contribution:'0.6',method:'Target met',evidence_id:'quality-source'}]},tco:{years:3,total:'125',method:'Undiscounted',components:[{label:'Maintenance',amount:'5',multiplier:'3',included_in_offer:false,evidence_id:'cost-source'}]}}]}});
  assert.match(html,/Weighted score 0.9000/);
  assert.match(html,/data-evidence="quality-source"/);
  assert.match(html,/data-evidence="cost-source"/);
  assert.match(html,/Lifecycle cost/);
});

test('uncertain spending exposes a buyer reconciliation using reviewed billing evidence',()=>{
  const html=renderAuthority({status:'active',mandate:{operating_budget:'10'},completion:{},evidence:[{id:'billing-source',claim_type:'billing',source_label:'Reviewed invoice',evidence_status:'supported'}],operating_budget:{committed_aed:'2',remaining_aed:'8',needs_reconciliation:true,reservations:[{id:'reserved-call',kind:'draft',status:'uncertain',charged_aed:'2'}]}});
  assert.match(html,/held AED 2/);
  assert.match(html,/data-budget-reservation="reserved-call"/);
  assert.match(html,/value="billing-source"/);
  assert.match(html,/does not retry/);
});


test('unsupported financial history has no fake available total or promoted numeric input',()=>{
  const html=renderAuthority({status:'active',mandate:{operating_budget:1.25},completion:{},evidence:[],
    operating_budget:{accounting_status:'unsupported',committed_aed:null,remaining_aed:null,needs_reconciliation:true,
      reservations:[{id:'old',kind:'model',status:'uncertain',charged_aed:'Infinity'}]}});
  assert.match(html,/Accounting unavailable — review required/);
  assert.match(html,/Available balance unknown/);
  assert.doesNotMatch(html,/AED (?:null|undefined|Infinity|NaN)/);
  assert.match(html,/name="operating_budget" type="text" inputmode="decimal"[^>]*value=""/);
  assert.match(html,/data-budget-reservation="old"/);
});

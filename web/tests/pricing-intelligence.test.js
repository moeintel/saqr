import test from 'node:test';
import assert from 'node:assert/strict';
import {pricingPayload, renderAnalysis} from '../src/cases/pricing.js';

test('analysis selects the exact native revision and conditions without accepting a typed price',()=>{
  const form=new FormData();
  for(const [k,v] of Object.entries({product:'p|2',stage:'quoted',quantity:'10.0',currency:'AED',max_age_days:'90',
    tax_basis:'included',delivery:'included',payment:'invoice',scope:'domestic',timing:'30 days',unit_price:'999'})) form.set(k,v);
  const body=pricingPayload('analysis',form,{catalogue:{products:[{id:'p',version:2,record:{unit:'units'}}]}},'key');
  assert.equal(body.product_version,2);assert.equal(body.unit,'units');assert.equal(body.quantity,'10.0');
  assert.equal(body.stage,'quoted');assert.equal(body.terms.payment,'invoice');
  assert.ok(!('unit_price' in body));assert.ok(!('financial_use_authorized' in body));
  form.set('product','p|1');
  assert.throws(()=>pricingPayload('analysis',form,{catalogue:{products:[{id:'p',version:2,record:{unit:'units'}}]}},'key'),/permitted product revision/);
});

test('analysis exposes ambiguous endpoints, source dates, incomplete sources and exact gap values',()=>{
  const html=renderAnalysis({status:'incomplete_sources',distinct_native_observations:3,supplier_records:1,held_sources:1,
    scope:{stage:'quoted',currency:'AED',unit:'units'},notice:'Historical candidates, no financial authority.',
    trends:[{supplier_id:'supplier-a',status:'ambiguous_endpoint_prices',unit_price_change:null,change_percent:null,
      dates:[{source_date:'2026-11-01',minimum_unit_price:'0.10000000000000001',maximum_unit_price:'0.20000000000000002',observation_ids:['observation-a']}]}],
    negotiation_opportunities:[{supplier_id:'supplier-a',unit_price_gap:'0.10000000000000001',quantity_price_gap:'1.00000000000000010',
      buyer_action:'Ask about the recorded gap.',outcome:'Not a realized saving.',observation_ids:['observation-a'],source_date:'2026-11-01',reference_observation_ids:['reference'],reference_dates:['2026-10-01']}],
    observations:[{case_id:'case-a',evidence_id:'<script>bad()</script>',observation_id:'observation-a',source_date:'2026-11-01',unit_price:'0.10000000000000001'}],
    limitations:['Inspected sample only.']});
  assert.match(html,/analysis is incomplete/);assert.match(html,/Not established/);
  assert.match(html,/0\.10000000000000001/);assert.match(html,/1\.00000000000000010/);
  assert.match(html,/2026-11-01/);assert.match(html,/reference/);assert.match(html,/Inspected sample only/);
  assert.doesNotMatch(html,/<script>/);assert.match(html,/&lt;script&gt;/);
});

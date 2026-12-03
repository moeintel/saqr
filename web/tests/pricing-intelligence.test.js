import test from 'node:test';
import assert from 'node:assert/strict';
import {pricingPayload, renderAnalysis, restorePricingQuery, feedReviewRequestKey} from '../src/cases/pricing.js';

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

test('completed analyses retain exact submitted conditions and copied multiline terms without granting authority',()=>{
  const inputs={terms_observation:'source-one',copied_terms_observation:'source-one',product:'p|2',stage:'quoted',
    quantity:'10.00000000000000001',currency:'USD',max_age_days:'365',tax_basis:'Tax included',delivery:'Delivery included',
    payment:'Payment invoice',scope:'Scope domestic',timing:'Timing 30 days'};
  const fields=Object.fromEntries([...Object.keys(inputs),'other_terms'].map(key=>[key,{value:'',disabled:false}]));
  const notice={textContent:''};
  const form={elements:{namedItem:key=>fields[key]},querySelector:()=>notice};
  const root={querySelector:()=>form};
  const pricing={queryInputs:inputs,history:{observations:[{id:'source-one',record:{terms:{warranty:'First clause\nSecond clause'}}}]}};
  restorePricingQuery(root,pricing);
  assert.equal(fields.currency.value,'USD');
  assert.equal(fields.quantity.value,'10.00000000000000001');
  assert.equal(fields.product.value,'p|2');assert.equal(fields.max_age_days.value,'365');
  assert.equal(fields.other_terms.disabled,true);
  assert.match(notice.textContent,/First clause\nSecond clause/);
  pricing.history.observations=[];restorePricingQuery(root,pricing);
  assert.match(notice.textContent,/no longer available/);
  assert.equal(fields.copied_terms_observation.value,'source-one');
});

test('analysis names only exact known native supplier identities and escapes their labels',()=>{
  const data={status:'analysed',scope:{stage:'quoted',currency:'AED',unit:'units'},trends:[{supplier_id:'known',dates:[]}],
    negotiation_opportunities:[{supplier_id:'unknown',observation_ids:[],reference_observation_ids:[],reference_dates:[]}],observations:[],limitations:[]};
  const html=renderAnalysis(data,[{id:'known',name:'Supplier <A>'},{id:'other',name:'Must not be inferred'}]);
  assert.match(html,/Supplier &lt;A&gt; · known/);
  assert.match(html,/Supplier unknown/);
  assert.doesNotMatch(html,/Must not be inferred|Supplier <A>/);
});

test('identical feed reviews retain one request identity across redraws and refreshes',async()=>{
  const body={request_key:'old-transient-key',index_document_id:'feed-one',expected_content_hash:'a'.repeat(64),
    record_id:'row-1',supplier_id:'supplier-one',reviewed_until:'2099-12-31T12:00:00+00:00',complete_source_reviewed:true};
  const key=await feedReviewRequestKey(body);
  assert.match(key,/^feed-review-[a-f0-9]{64}$/);
  assert.equal(await feedReviewRequestKey({...body,request_key:'new-transient-key'}),key);
  for(const changed of [{expected_content_hash:'b'.repeat(64)},{record_id:'row-2'},{supplier_id:'supplier-two'},
    {reviewed_until:'2099-12-31T13:00:00+00:00'}])assert.notEqual(await feedReviewRequestKey({...body,...changed}),key);
  assert.equal(body.request_key,'old-transient-key');
});

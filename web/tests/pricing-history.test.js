import test from 'node:test';
import assert from 'node:assert/strict';
import {keyValues, pricingPayload, renderPricing} from '../src/cases/pricing.js';

const product={id:'product-a',version:2,record:{identity:'X1',name:'Widget',unit:'units',specifications:{material:'steel'}},source_status:'current_review'};
const source={evidence_id:'evidence-a',source_digest:'a'.repeat(64),text:'Complete source <script>bad()</script>',pages:[{page:1,text:'Complete source'}]};
const pricing={catalogue:{products:[product]},history:{products:[product],observations:[],notice:'Documentary only',can_record:true},source};
function values(changes={}) {
  const data=new FormData();
  for(const [key,value] of Object.entries({product:'product-a|2',stage:'quoted',supplier_id:'supplier-a',source_date:'',quantity:'10.0',
    currency:'AED',unit_price:'0.10000000000000001',tax_basis:'Tax included',delivery:'Delivery included',payment:'Payment invoice',
    scope:'Scope domestic',timing:'Timing 30 days',other_terms:'warranty=Two years',excerpt:'Exact complete source',
    stage_excerpt:'Quotation',price_excerpt:'AED 0.10000000000000001 per units',reviewed_until:'2027-01-01T10:30',complete_review:'on',
    max_age_days:'90',kind:'product',identity:'X1',name:'Widget',unit:'units',specifications:'material=steel',...changes})) data.set(key,value);
  return data;
}

test('form transport preserves exact money, unknown dates, explicit stage and additional terms',()=> {
  const result=pricingPayload('price',values(),pricing,'request-a');
  assert.equal(result.unit_price,'0.10000000000000001');
  assert.equal(result.quantity,'10.0');
  assert.equal(result.source_date,null);
  assert.equal(result.product_version,2);
  assert.equal(result.terms.warranty,'Two years');
  assert.equal(result.source.reviewed_until,'2027-01-01T10:30:00+00:00');
  assert.equal(result.source.source_digest,source.source_digest);
  assert.equal(result.replaces_id,null);
});

test('unknown monetary fields stay null and zero stays an exact known string',()=> {
  const unknown=pricingPayload('price',values({unit_price:'',quantity:'',currency:''}),pricing,'r');
  assert.equal(unknown.unit_price,null);assert.equal(unknown.quantity,null);assert.equal(unknown.currency,null);
  assert.equal(pricingPayload('price',values({unit_price:'0'}),pricing,'r').unit_price,'0');
});

test('comparison binds canonical unit and version and never supplies a price or financial authority',()=> {
  const result=pricingPayload('reuse',values(),pricing,'r');
  assert.equal(result.unit,'units');assert.equal(result.product_id,'product-a');
  assert.equal(result.max_age_days,90);assert.equal(result.quantity,'10.0');
  assert.ok(!('unit_price' in result));assert.ok(!('financial_use_authorized' in result));
});

test('revisions use explicit prior version and identity rather than overwriting old rows',()=> {
  const result=pricingPayload('product',values({revision:'product-a|2'}),pricing,'r');
  assert.equal(result.product_id,'product-a');assert.equal(result.body.expected_version,2);
  assert.deepEqual(result.body.specifications,{material:'steel'});
  assert.equal(pricingPayload('product',values(),pricing,'r').body.expected_version,0);
});

for(const kind of ['price','product']) test(`${kind} requires complete source review`,()=>{
  assert.throws(()=>pricingPayload(kind,values({complete_review:''}),pricing,'r'),/complete source/);
  assert.throws(()=>pricingPayload(kind,values(),{...pricing,source:null},'r'),/complete source/);
});

for(const kind of ['price','reuse']) test(`${kind} rejects stale or unpermitted product selections`,()=> {
  assert.throws(()=>pricingPayload(kind,values({product:'product-a|1'}),pricing,'r'),/currently permitted/);
  assert.throws(()=>pricingPayload(kind,values(),{...pricing,catalogue:{products:[]}},'r'),/currently permitted/);
});

test('material conditions cannot silently overwrite a named term',()=> {
  assert.throws(()=>pricingPayload('price',values({other_terms:'payment=Different'}),pricing,'r'),/named field/);
  assert.throws(()=>keyValues('material=steel\nmaterial=gold'),/distinct/);
  assert.throws(()=>keyValues('Missing value'),/label=value/);
});

test('source inspection and provenance escape supplier text without truncating it',()=> {
  const text=renderPricing({pricing,suppliers:[],evidence:[],status:'draft'});
  assert.ok(text.includes('Complete source &lt;script&gt;bad()&lt;/script&gt;'));
  assert.ok(!text.includes('<script>bad()'));
  assert.ok(text.includes('Inspect the complete source'));
});

test('unknown history remains visible alongside exact amounts and explicit buyer classification',()=> {
  const observation={id:'p1',case_id:'c1',stage:'paid',source_status:'recheck_required',record:pricingPayload('price',values(),pricing,'r')};
  const text=renderPricing({pricing:{...pricing,history:{...pricing.history,observations:[observation]}},suppliers:[],evidence:[]});
  assert.ok(text.includes('Buyer classified: paid'));
  assert.ok(text.includes('0.10000000000000001'));
  assert.ok(text.includes('Source date: Unknown'));
  assert.ok(text.includes('Recheck required'));
});

test('read-only users can inspect sources and search while writes remain disabled',()=> {
  const text=renderPricing({pricing:{...pricing,history:{...pricing.history,can_record:false}},suppliers:[],evidence:[]});
  assert.match(text,/<button type="submit" class="button button-primary" disabled>Save reviewed product revision/);
  assert.match(text,/<button type="submit" class="button button-primary" disabled>Save documentary observation/);
  assert.match(text,/<button type="submit" class="button button-primary" >Find permitted historical candidates/);
});

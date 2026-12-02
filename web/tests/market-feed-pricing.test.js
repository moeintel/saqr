import test from 'node:test';
import assert from 'node:assert/strict';
import {pricingPayload, renderFeeds, populateFeedForms, populateRecordedConditions} from '../src/cases/pricing.js';

const record={record_id:'row-1',record_type:'catalogue_price',supplier_name:'Fictional supplier',
  product_identity:'SKU',product_name:'Widget',unit:'units',specifications:{material:'steel'},
  currency:'AED',quantity:'10',unit_price:'0.10000000000000001',source_date:null,
  price_excerpt:'Price AED 0.10000000000000001 per units.',tax_basis:'included',delivery:null,payment:'invoice',scope:'domestic',timing:'30 days'};
const feed={id:'capture',content_hash:'a'.repeat(64),source_id:'reviewed-feed',source_version:1,
  source_url:'https://prices.example.com/',checked_at:'2026-12-02T10:00:00Z',current_until:'2026-12-03T10:00:00Z',
  text:'Complete <script>bad()</script>',collection_receipt:'job-1',records:[{record,text:'Selected source'}]};
const pricing={catalogue:{products:[]},history:{can_record:true},feeds:{feeds:[]},feed};

test('feed retention binds the inspected capture/hash and requires explicit complete review',()=>{
  const form=new FormData();form.set('record_id','row-1');form.set('supplier_id','native-supplier');form.set('reviewed_until','2026-12-02T11:00');
  assert.throws(()=>pricingPayload('feed-attach',form,pricing,'key'),/complete captured feed/);
  form.set('complete_feed_review','on');
  const body=pricingPayload('feed-attach',form,pricing,'key');
  assert.equal(body.expected_content_hash,feed.content_hash);assert.equal(body.index_document_id,'capture');
  assert.equal(body.reviewed_until,'2026-12-02T11:00:00+00:00');assert.equal(body.complete_source_reviewed,true);
  assert.ok(!('unit_price' in body));
  form.set('record_id','invented');assert.throws(()=>pricingPayload('feed-attach',form,pricing,'key'),/exact record/);
});

test('complete feed stays visible after preview and failure is distinct from an empty inventory',()=>{
  const html=renderFeeds({suppliers:[]},pricing);
  assert.match(html,/<section data-record-section><h4>External benchmark feeds/);assert.match(html,/Complete captured feed/);
  assert.doesNotMatch(html,/<details|<summary/);
  assert.match(html,/Unknown source date/);assert.match(html,/&lt;script&gt;/);assert.doesNotMatch(html,/<script>/);
  const failed=renderFeeds({suppliers:[]},{...pricing,feed:null,feeds:{feeds:[],error:'Permission changed'}});
  assert.match(failed,/Inventory unavailable/);assert.doesNotMatch(failed,/No current captured feed is available/);
});

test('source values prefill proposals without confirming review or guessing dates, terms or equivalence',()=>{
  const fields={};
  function form(name){return {elements:{namedItem:key=>(fields[name+'.'+key]??={value:'',checked:true})}};}
  const forms={product:form('product'),price:form('price')};
  const root={querySelector:s=>forms[s.includes('"product"')?'product':'price']};
  const draft={record,source:{text:'Exact selected record'},reviewed_until:'2026-12-03T10:00:00Z',supplier_id:'supplier',stage_excerpt:'/record_type: catalogue_price'};
  populateFeedForms(root,draft,[{id:'p',version:2,record:{identity:'SKU',name:'Widget',unit:'other-units',specifications:{material:'steel'}}}]);
  assert.equal(fields['price.unit_price'].value,'0.10000000000000001');assert.equal(fields['price.source_date'].value,'');
  assert.equal(fields['price.delivery'].value,'');assert.equal(fields['price.product'].value,'');
  assert.equal(fields['price.complete_review'].checked,false);assert.equal(fields['product.complete_review'].checked,false);
  assert.equal(fields['price.stage'].value,'benchmark');
});

test('copied recorded conditions preserve multiline notes and additional terms in the actual query payload',()=>{
  const conditions={tax_basis:'included',delivery:'included',payment:'invoice',scope:'domestic',timing:'30 days',warranty:'24 months',source_note:'First line\nSecond line'};
  const observation={id:'observation',stage:'benchmark',record:{product_id:'p',product_version:2,quantity:'10',currency:'AED',terms:conditions}};
  const values={terms_observation:{value:'observation'},other_terms:{value:'',disabled:false},copied_terms_observation:{value:''}};
  const notice={textContent:''};
  const form={elements:{namedItem:key=>(values[key]??={value:''})},querySelector:()=>notice};
  const snapshot={history:{observations:[observation]},catalogue:{products:[{id:'p',version:2,record:{unit:'units'}}]}};
  populateRecordedConditions(form,snapshot);
  const data=new FormData();for(const [key,field] of Object.entries(values)) if(!field.disabled)data.set(key,field.value);
  data.set('max_age_days','90');
  const body=pricingPayload('analysis',data,snapshot,'key');
  assert.deepEqual(body.terms,conditions);assert.match(notice.textContent,/Second line/);
  assert.equal(values.other_terms.disabled,true);
  values.terms_observation.value='';populateRecordedConditions(form,snapshot);
  assert.equal(values.copied_terms_observation.value,'');assert.equal(values.other_terms.disabled,false);
});

test('saving a feed price includes every condition and note from the inspected source',()=>{
  const sourceRecord={...record,additional_terms:{warranty:'24 months'},source_note:'First line\nSecond line'};
  const snapshot={catalogue:{products:[{id:'p',version:2,record:{unit:'units'}}]},source:{evidence_id:'source',source_digest:'a'.repeat(64),market_feed:{record:sourceRecord}}};
  const data=new FormData();for(const [key,value]of Object.entries({product:'p|2',complete_review:'on',reviewed_until:'2026-12-03T11:00',excerpt:'Exact record',stage:'benchmark',quantity:'10',currency:'AED',unit_price:'0.10000000000000001',tax_basis:'included',delivery:'included',payment:'invoice',scope:'domestic',timing:'30 days'}))data.set(key,value);
  const body=pricingPayload('price',data,snapshot,'key');
  assert.equal(body.terms.warranty,'24 months');assert.equal(body.terms.source_note,'First line\nSecond line');
});

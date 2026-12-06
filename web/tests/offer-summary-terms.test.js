import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {supplierDetail,renderTab,date} from '../src/cases/workspace.js';

const source={page:1,excerpt:'Complete authored source retained for inspection.'};
const line=(description,quantity,unit,extra={})=>({
  id:description,category:'Authored offer',description,quantity,unit,duration:null,
  rate_basis:'quantity',unit_rate:'100',quoted_total:'20000',parent_id:null,allowance:false,source,...extra,
});
const condition=text=>({kind:'validity',text,percent:null,trigger:null,source});
const quote=(revision,lines,conditions=[],extra={})=>({
  id:'quotation-'+revision,supplier_id:'supplier',revision,created_at:'2026-12-06T00:00:00Z',
  currency:'GBP',unit_price:null,quantity:null,lead_time_days:null,minimum_order_quantity:null,
  delivery_charge:null,valid_until:null,source_evidence_id:'evidence-'+revision,
  commercial:{currency:'GBP',lines,conditions,charges:[],unresolved:[],observations:[],
    quoted_subtotal:'20000',quoted_grand_total:'20000',quoted_total_basis:'unknown'},...extra,
});
function data(quotations) {
  return {id:'authored-case',title:'Authored source summary',description:'An authored offline offer.',
    status:'active',active_requirement_version:1,requirements:{requirements:[]},
    suppliers:[{id:'supplier',name:'Authored supplier',qualification_status:'needs_review'}],
    quotations,evidence:[],questions:[],messages:[],documents:[],drafts:[],activity:[],agent_analyses:[],
    requirement_versions:[{version:1,requirements:[]}],mandate:{allowed_actions:[],allowed_recipients:[]},completion:{}};
}
function currentFacts(html) {
  const result=html.match(/<dl class="quote-facts[^"]*">([\s\S]*?)<\/dl>/);
  assert.ok(result,'Current supplier offer exposes its facts');
  return result[1];
}
function deepFreeze(value) {
  if(value&&typeof value==='object'){Object.freeze(value);Object.values(value).forEach(deepFreeze);}
  return value;
}

test('supplier card exposes retained line facts and complete stated validity without mutating the record',()=>{
  const input=data([quote(1,[line('Chairs','200','each')],[condition('Valid until 2099-12-31 UTC.')])]);
  const before=structuredClone(input);deepFreeze(input);
  const html=supplierDetail(input,'supplier'),facts=currentFacts(html);
  assert.match(facts,/Chairs[^<]*quantity 200[^<]*stated unit each/i);
  assert.match(facts,/Stated validity/);assert.match(facts,/Valid until 2099-12-31 UTC\./);
  assert.doesNotMatch(facts,/<dt>Valid until<\/dt><dd>Not recorded/);
  assert.match(html,/data-evidence="evidence-1"/);
  assert.deepEqual(input,before);
});

test('conditional validity remains complete supplier wording rather than an active parsed expiry',()=>{
  const wording='Valid until 2099-12-31 UTC only if the deposit arrives by return;\notherwise this quotation must be reissued.';
  const facts=currentFacts(supplierDetail(data([quote(1,[line('Equipment','4','set')],[condition(wording)])]),'supplier'));
  for(const part of wording.split('\n'))assert.ok(facts.includes(part));
  assert.doesNotMatch(facts,/Active until|Verified expiry|Offer approved/);
});

test('legacy quantity and valid-until remain visible alongside different structured terms',()=>{
  const facts=currentFacts(supplierDetail(data([quote(1,[line('Panels','200','each')],
    [condition('Valid for 15 days only after written confirmation.')],
    {quantity:'75',valid_until:'2099-01-01T00:00:00Z'})]),'supplier'));
  assert.match(facts,/Panels[^<]*quantity 200/i);
  assert.match(facts,/Recorded quantity: 75 units/);
  assert.match(facts,/Valid for 15 days only after written confirmation\./);
  assert.match(facts,/Recorded valid-until: 2099-01-01T00:00:00Z/);
});

test('duration units are displayed as separate stated fields, never assigned to quantity',()=>{
  const facts=currentFacts(supplierDetail(data([quote(1,[
    line('Lunch for people','170','Day',{duration:'2',rate_basis:'quantity_duration'}),
    line('Site manager','1','Month',{duration:'2',rate_basis:'quantity_duration'}),
  ])]),'supplier'));
  assert.match(facts,/Lunch for people[^<]*quantity 170[^<]*duration 2[^<]*stated unit Day/i);
  assert.match(facts,/Site manager[^<]*quantity 1[^<]*duration 2[^<]*stated unit Month/i);
  assert.doesNotMatch(facts,/170 Day|1 Month/);
});

test('mixed lines and components retain individual quantities with no inferred combined count',()=>{
  const facts=currentFacts(supplierDetail(data([quote(1,[
    line('Complete package','1','kit',{id:'package',rate_basis:'fixed'}),
    line('Included panel',null,null,{rate_basis:'component',parent_id:'package',unit_rate:null,quoted_total:null}),
    line('Sealant','5','litre'),
  ])]),'supplier'));
  assert.match(facts,/Complete package[^<]*quantity 1[^<]*stated unit kit/i);
  assert.match(facts,/Included panel[^<]*component[^<]*quantity not stated/i);
  assert.match(facts,/Sealant[^<]*quantity 5[^<]*stated unit litre/i);
  assert.doesNotMatch(facts,/(?:combined|total) quantity|Included panel[^<]*quantity 1/i);
});

test('legacy-only and missing legacy records remain usable',()=>{
  const legacy={...quote(1,[]),commercial:null,quantity:'7',valid_until:'2099-04-05T00:00:00Z'};
  const facts=currentFacts(supplierDetail(data([legacy]),'supplier'));
  assert.match(facts,/7 units/);assert.ok(facts.includes(date(legacy.valid_until)));
  assert.doesNotMatch(facts,/Recorded valid-until:/);
  const missing=currentFacts(supplierDetail(data([{...legacy,quantity:null,valid_until:null}]),'supplier'));
  assert.match(missing,/Quoted quantity<\/dt><dd>Unknown/);
  assert.match(missing,/Not recorded/);
});

test('an unclassified date-bearing condition is not promoted into quotation expiry',()=>{
  const input=data([quote(1,[line('Equipment','3',null)],
    [{kind:'other',text:'Insurance certificate expires 2099-12-31.',source}])]);
  const html=supplierDetail(input,'supplier'),facts=currentFacts(html);
  assert.match(facts,/Validity not classified/);
  assert.doesNotMatch(facts,/2099-12-31|Verified expiry|Active until/);
  assert.match(html,/data-evidence="evidence-1"/);
});

test('a structured quantity revision is visible even when all legacy scalars are unchanged',()=>{
  const prior=quote(1,[line('Chairs','100','each')]);
  const latest=quote(2,[line('Chairs','200','each')]);
  const input=data([prior,latest]),html=supplierDetail(input,'supplier');
  assert.match(html,/What changed from revision 1/);
  const delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.match(delta,/quantity 100/i);assert.match(delta,/quantity 200/i);
  assert.doesNotMatch(html,/The terms shown here are unchanged/);
  assert.match(renderTab(input,'desk'),/1 recorded commercial field changed/);
});

test('a duration-only revision is visible without changing quantity or financial totals',()=>{
  const prior=quote(1,[line('Lunch','170','Day',{duration:'2',rate_basis:'quantity_duration'})]);
  const latest=quote(2,[line('Lunch','170','Day',{duration:'3',rate_basis:'quantity_duration'})]);
  const input=data([prior,latest]),html=supplierDetail(input,'supplier');
  const delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.match(delta,/duration 2/);assert.match(delta,/duration 3/);
  assert.match(renderTab(input,'desk'),/1 recorded commercial field changed/);
});

test('conditional validity changes appear in supplier and Desk revision summaries',()=>{
  const before='Valid until 2099-12-31 only if the deposit arrives by return.';
  const after='Valid until 2099-12-31 only if written confirmation arrives by return.';
  const input=data([quote(1,[line('Chairs','200','each')],[condition(before)]),
    quote(2,[line('Chairs','200','each')],[condition(after)])]);
  const html=supplierDetail(input,'supplier'),delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.ok(delta.includes(before));assert.ok(delta.includes(after));
  assert.match(renderTab(input,'desk'),/1 recorded commercial field changed/);
});

test('a removed classified validity term is not silently unchanged',()=>{
  const input=data([quote(1,[line('Equipment','3','each')],[condition('Valid for 30 days.')]),
    quote(2,[line('Equipment','3','each')])]);
  const html=supplierDetail(input,'supplier');
  assert.match(html,/What changed from revision 1/);
  assert.match(currentFacts(html),/Validity not classified/);
});

test('unchanged structured summary facts do not invent a revision change',()=>{
  const input=data([quote(1,[line('Equipment','3','each')],[condition('Valid for 30 days.')]),
    quote(2,[line('Equipment','3','each')],[condition('Valid for 30 days.')])]);
  assert.match(supplierDetail(input,'supplier'),/The terms shown here are unchanged/);
});

test('a changed legacy timestamp remains a recorded revision even within the friendly display precision',()=>{
  const prior={...quote(1,[]),commercial:null,quantity:'7',valid_until:'2099-04-05T00:00:00.001Z'};
  const latest={...quote(2,[]),commercial:null,quantity:'7',valid_until:'2099-04-05T00:00:00.002Z'};
  assert.equal(date(prior.valid_until),date(latest.valid_until));
  const input=data([prior,latest]);
  assert.match(supplierDetail(input,'supplier'),/What changed from revision 1/);
  assert.match(renderTab(input,'desk'),/1 recorded commercial field changed/);
});

test('legacy-only quantity revisions retain the existing scalar wording',()=>{
  const prior={...quote(1,[]),commercial:null,quantity:'7'};
  const latest={...quote(2,[]),commercial:null,quantity:'8'};
  const html=supplierDetail(data([prior,latest]),'supplier');
  const delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.match(delta,/<strong>Quoted quantity<\/strong><span>7 → 8<\/span>/);
  assert.doesNotMatch(delta,/Line details/);
});

test('mixed component revisions report changed quantities and units without a combined count',()=>{
  const parent=line('Package','1','kit',{id:'package',rate_basis:'fixed'});
  const child=line('Included panel',null,null,{rate_basis:'component',parent_id:'package',unit_rate:null,quoted_total:null});
  const input=data([quote(1,[parent,child,line('Sealant','5','litre')]),
    quote(2,[parent,{...child,quantity:'2'},line('Sealant','5','tub')])]);
  const html=supplierDetail(input,'supplier'),delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.match(delta,/Included panel[^<]*quantity not stated/i);assert.match(delta,/Included panel[^<]*quantity 2/i);
  assert.match(delta,/stated unit litre/);assert.match(delta,/stated unit tub/);
  assert.doesNotMatch(delta,/(?:combined|total) quantity/i);
});

test('a price-only change in literal line wording is reported as line details, not a changed quantity',()=>{
  const before='Chairs: 200 units GBP 100 GBP 20000';
  const after='Chairs: 200 units GBP 110 GBP 22000';
  const prior=quote(1,[line(before,'200','units')]);
  const latest=quote(2,[line(after,'200','units',{unit_rate:'110',quoted_total:'22000'})]);
  latest.commercial.quoted_subtotal=latest.commercial.quoted_grand_total='22000';
  const html=supplierDetail(data([prior,latest]),'supplier');
  const delta=html.match(/<div class="quote-delta">([\s\S]*?)<\/ul>/)?.[1]||'';
  assert.match(delta,/<strong>Line details<\/strong>/);
  assert.ok(delta.includes(before));assert.ok(delta.includes(after));
  assert.doesNotMatch(delta,/<strong>Quoted quantity<\/strong>/);
});

test('retained descriptions, unit and conditional text are escaped as text',()=>{
  const input=data([quote(1,[line('<img src=x onerror=alert(1)>','2','<each>')],
    [condition('Valid only if <script>alert(1)</script> is not accepted & buyer confirms.')])]);
  const facts=currentFacts(supplierDetail(input,'supplier'));
  assert.match(facts,/&lt;img/);assert.match(facts,/&lt;each&gt;/);assert.match(facts,/&lt;script&gt;/);
  assert.doesNotMatch(facts,/<img|<script/);
});

test('source-sized line/validity wording and exact decimal strings are never truncated or rounded',()=>{
  const description='A'.repeat(995)+' tail';
  const wording='If '.repeat(1330)+' END';
  const quantity='9007199254740993.0100';
  const facts=currentFacts(supplierDetail(data([quote(1,[line(description,quantity,'each')],[condition(wording)])]),'supplier'));
  assert.ok(facts.includes(description));assert.ok(facts.includes(wording));assert.ok(facts.includes(quantity));
  assert.doesNotMatch(facts,/…/);
});

test('the supplier thread identifies its owner using the locked role contract',()=>{
  const contract=JSON.parse(readFileSync(new URL('../../backend/src/saqr/contracts/agent_roles.json',import.meta.url),'utf8'));
  const owner=contract.labels[contract.capability_owner.outreach];
  const html=supplierDetail(data([quote(1,[line('Chairs','200','each')])]),'supplier');
  assert.ok(html.includes(`Thread owner: ${owner.replaceAll('&','&amp;')}`));
  assert.doesNotMatch(html,/Thread owner: Outreach &amp; Negotiation Agent/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderTab} from '../src/cases/workspace.js';
import {renderSupplierShortlist, shortlistStatus, sourceReviewBody} from '../src/agents/supplier-shortlist.js';

const source={id:'page',supplier_id:'chairs',claim_key:'lead_time_days',version:3,scope:'candidate_only',
  review_origin:{},source_uri:'https://example.invalid/terms',observed_at:'2026-12-15T12:00:00Z',passage:'Delivery in <8 days> for 200 chairs.',
  evidence_status:'unresolved',source_label:'Reply & terms'};
const requirement={key:'lead_time_days',label:'Delivery',value:10,mandatory:true,operator:'lte',unit:'days',value_type:'number'};
const data={id:'fictional',title:'200 chairs',description:'Supply 200 office chairs',jurisdiction:'Abu Dhabi',category:'chairs',
  status:'active',context_fingerprint:'f'.repeat(64),active_requirement_version:2,requirements:{requirements:[requirement]},
  suppliers:[{id:'chairs',name:'Chairs <A>'}],evidence:[source],requirements_history:[],requirement_versions:[],
  quotations:[],documents:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[]};
const form={dataset:{reviewSource:'page',reviewVersion:'3',supplier:'chairs',context:data.context_fingerprint,requirements:'2'}};
const values=changes=>new Map(Object.entries({key:'lead_time_days',confirmed:'on',value:'8.000',unit:'day',subject:'offer',
  offer:'q1',quantity:'200',...changes}));
const gate={key:'lead_time_days',label:'Delivery',status:'fail',actual:14,expected:10,evidence_ids:['page','page']};
const checked={supplier_id:'chairs',qualification_status:'failed',gates:[gate]};

test('the two independent tools display the same company once with no automatic verdict',()=>{
  for(const stage of ['agent-research','agent-qualification']){
    const html=renderTab(data,stage,'chairs');
    assert.equal(html.split('id="supplier-shortlist"').length,2);
    assert.equal(html.split('data-shortlist-id="chairs"').length,2);
    assert.match(html,/data-check="Not checked"/);
    assert.match(html,/data-action="qualify"/);
    assert.doesNotMatch(html,/data-check="Pass"/);
  }
  assert.match(renderTab(data,'agent-qualification','chairs'),/Add a supplied candidate/);
});
test('a known supplier opens directly, with the exact requirement and a deduplicated reference',()=>{
  const html=renderSupplierShortlist({...data,qualifications:[checked]},'chairs');
  assert.match(html,/aria-expanded="true" aria-controls="si-company-chairs"/);
  assert.match(html,/Required at most 10 days/); assert.match(html,/Confirmed 14 days/);
  assert.match(html,/data-check="Fail"/); assert.equal(html.split('aria-label="Inspect source ').length,2);
  assert.doesNotMatch(html,/<A>|<8 days>/); assert.match(html,/Reply &amp; terms/);
  assert.match(html,/&lt;8 days&gt;/); assert.match(html,/2026-12-15/);
});
test('a previous result cannot masquerade as a fresh pass',()=>{
  assert.deepEqual([undefined,...['qualified','failed','unknown'].map(qualification_status=>({qualification_status})),
    {qualification_status:'qualified',is_stale:true}].map(shortlistStatus),['Not checked','Pass','Fail','Unknown','Needs recheck']);
  const html=renderSupplierShortlist({...data,qualifications:[{...checked,is_stale:true}]});
  assert.match(html,/Needs recheck/); assert.doesNotMatch(html,/Confirmed 14|data-check="Fail"/);
});
test('a stopped case, absent mandatory conditions and empty supplier lists cannot run checks',()=>{
  for(const extra of [{status:'stopped'},{suppliers:[]},{requirements:{requirements:[]}}])
    assert.match(renderSupplierShortlist({...data,...extra}),/data-action="qualify" disabled/);
});
test('withheld or undated passages cannot present a save action',()=>{
  for(const x of [{review_origin:{blocked:'Unavailable'}},{observed_at:null},{passage:''},{review_resolved:true}])
    assert.doesNotMatch(renderSupplierShortlist({...data,evidence:[{...source,...x}]}),/data-review-source=/);
});
test('the fact is exact, linked to the current version, offer and quantity without copying source words',()=>{
  assert.deepEqual(sourceReviewBody(data,form,values()),{
    operation:'review_source',supplier_id:'chairs',claim_key:'lead_time_days',requirement_version:2,
    expected_context:data.context_fingerprint,source_evidence_id:'page',expected_source_version:3,lead_evidence_id:'page',
    fact:{value:'8.000',unit:'day',subject_kind:'offer',subject_ref:'q1',applies_to_quantity:200}});
});
test('a reviewed fact can be linked by ID without retyping the value or duplicating its passage',()=>{
  const fact={...source,id:'fact',scope:'case',review_origin:null,evidence_status:'supported',value:{value:8,subject_kind:'case'}};
  const input={...data,evidence:[source,fact]};
  assert.match(renderSupplierShortlist(input),/Link existing fact/);
  const body=sourceReviewBody(input,form,values({existing:'fact'}));
  assert.equal(body.existing_fact_id,'fact');assert.ok(!('fact' in body));
  const linked=renderSupplierShortlist({...input,evidence:[{...source,review_resolved:true},{...fact,review_source_ids:['page']}]});
  assert.equal(linked.split('<blockquote>').length,2);assert.match(linked,/Reviewed fact linked/);
});
test('reject stale, unconfirmed and wrong-supplier saves before the network request',()=>{
  for(const changes of [{context:'old'},{requirements:'1'},{reviewVersion:'2'},{supplier:'other'}])
    assert.throws(()=>sourceReviewBody(data,{dataset:{...form.dataset,...changes}},values()));
  assert.throws(()=>sourceReviewBody(data,form,values({confirmed:''})));
  assert.throws(()=>sourceReviewBody({...data,status:'stopped'},form,values()));
  assert.throws(()=>sourceReviewBody({...data,evidence:[source,{...source,id:'other',supplier_id:'other'}]},form,values({existing:'other'})));
});
test('saving single or batch leads keeps the active workspace and restores focus after refresh',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const flow=app.slice(app.indexOf('const saved = await api.saveOnlineLead('),app.indexOf('toast(\'Selected candidates and sources saved.'));
  assert.equal(flow.split('refreshShortlist(').length,3);
  assert.doesNotMatch(flow,/api\.qualify\(|openCase\(/);
  const refresh=app.slice(app.indexOf('async function refreshShortlist'),app.indexOf('async function contentClick'));
  assert.match(refresh,/state.openEpoch===epoch/);assert.match(refresh,/target\?\.focus/);
});

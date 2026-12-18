import test from 'node:test';
import assert from 'node:assert/strict';
import {canConfirm,reviewBrief} from '../src/agents/quote-brief.js';
import {coverage,samePdfScope} from '../src/agents/recommendation-pack.js';

function example() {
  const suppliers=['North','South'].map(name=>({name,id:name}));
  const documents=suppliers.map(s=>({id:'d'+s.id,supplier_id:s.id,filename:s.name+'.pdf',pages:[{page:1,text:'<original>'}]}));
  const pair=documents.map((doc,i)=>{
    const lines=['Pen','Pad'].map((label,j)=>({id:'columns_'+j,description:label,rate_basis:'quantity',
      quantity:'2',unit_rate:'10',quoted_total:'20',calculated_total:'20',source:{excerpt:label+' | 2 | 10 | 20',page:1}}));
    if(i)lines.reverse();
    const items=lines.map(l=>({id:l.id,value:'2 × '+l.description,source:l.source}));
    return {case_id:'c',context_fingerprint:'f',supplier_id:doc.supplier_id,document_id:doc.id,status:'proposed',is_stale:false,
      model:{fact_method:'explicit_table'},body:{pdf_pair:true,pdf_review:{items,blockers:[]},
        offer:{currency:'USD',lines,charges:[],conditions:[],quoted_grand_total:'40'},
        assessment:{lines,questions:[],before_tax:'40',tax:'0'}}};
  });
  const data={id:'c',suppliers,documents,quotations:[],context_fingerprint:'f',active_authority_version:1,
    active_requirement_version:1,mandate:{allowed_actions:[],purchase_authority:false},
    goal_first:{facts:[],permissions:{can_control:true,can_operate:true},original_goal:'Compare <these> offers',
      entry_intent:'specialist_task',control_state:'active',input_state:'ready'}};
  return {pair,data};
}

test('PDF buyer review matches a reordered pair and needs no price fields',()=>{
  const {pair,data}=example();
  assert.ok(samePdfScope(pair) && canConfirm(data,pair));
  const html=reviewBrief(pair,data.documents,data);
  assert.match(html,/2 exact line matches/);
  assert.match(html,/Confirm scope &amp; compare/);
  assert.match(html,/type="checkbox" required/);
  assert.match(html,/&lt;original&gt;/);
  assert.doesNotMatch(html,/type="number"|R6|160,000|<these>/);
  const results=coverage(pair,['North','South'],data.documents);
  assert.match(results,/2 \/ 2 · 100%/);
  assert.match(results,/no unit captured/);
  assert.match(results,/F1 are unscored/);
});

test('PDF comparison stops for different scope, duplicate items, incomplete review or changed authority',()=>{
  for(const change of [
    (a)=>{a.body.pdf_review.items[0].value='3 × Pad';},
    (a)=>{a.body.pdf_review.items[0].value=a.body.pdf_review.items[1].value;},
    (a)=>{a.body.pdf_review.blockers.push('VAT unresolved');},
    (a)=>{a.body.pdf_pair=false;},
    (a)=>{a.body.source_reading_notice='scan';},
    (a)=>{a.body.offer.currency='EUR';},
    (a)=>{a.is_stale=true;},
    (_,d)=>{d.active_authority_version++;},
    (_,d)=>{d.goal_first.permissions.can_control=false;},
    (_,d)=>{d.goal_first.facts.push({});},
  ]) {
    const {pair,data}=example();
    change(pair[1],data);
    assert.ok(!canConfirm(data,pair));
  }
});

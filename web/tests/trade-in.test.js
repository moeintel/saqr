import test from 'node:test';
import assert from 'node:assert/strict';
import {quoteReport} from '../src/agents/quote-pair.js';

function example(){
  const suppliers=['North <Plant>','South'].map((name,i)=>({id:String(i),name}));
  const documents=suppliers.map(s=>({id:'d'+s.id,sha256:s.id,filename:'File '+s.id+'.pdf',
    supplier_id:s.id,extraction_status:'extracted',pages:[{page:1,text:'<source>',reading:{method:'local_ocr'}}]}));
  const data={id:'c',suppliers,documents,quotations:[]};
  const evidence={page:1,excerpt:'<money>'};
  const pair=documents.map((doc,i)=>({case_id:'c',supplier_id:doc.supplier_id,document_id:doc.id,
    status:'proposed',is_stale:false,body:{pdf_pair:true,pdf_review:{items:[]},offer:{conditions:[],charges:[],lines:[]},
      assessment:{questions:['Check asset']},trade_review:{sources:{equipment:evidence,balance:evidence,credit:evidence,
        buyer:evidence,supplier:evidence,address:evidence,scope:evidence},item:'Machine',quantity:'1',scope:'40-inch deck',
        equipment:i?'250.00':'200.00',balance:i?'200.00':'150.00',credit:'50.00',currency:'USD',
        disagreements:[{primary:'1',alternate:'7'}],trade_asset:{page:1,excerpt:'Asset '+i}}}}));
  const result={basis:'quoted_balance',winner:0,scores:['100.00','75.00'],gap:'50.00',saving_percent:'25.00',
    equipment_winner:0,equipment_gap:'50.00'};
  return {data,pair,documents,result};
}
test('native pack renders a price recommendation with original sources, scope and purchase caveats',()=>{
  const {data,pair,documents,result}=example();
  const html=quoteReport(data,pair,false,documents,true,result);
  for(const word of ['Price winner · North &lt;Plant&gt;','75.00 / 100','USD 50.00','USD 150.00',
    'trade-in descriptions differ','No award','&lt;money&gt;','3 / 3 · 100%'])
    assert.ok(html.includes(word),word);
  const evidence=quoteReport(data,pair,false,documents,false,result,'evidence');
  assert.match(evidence,/1 ↔ 7/);
  assert.ok(evidence.includes('/documents/d0/original'));
  assert.doesNotMatch(html,/OCR differences on price page|Read source text|F1/);
  assert.doesNotMatch(html,/<money>|<Plant>|<source>|Confirm scope/);
  assert.match(quoteReport(data,pair,true,documents,false,result),/These quotes · NLP results/);
  assert.match(quoteReport(data,pair,true,documents,false,result),/F1/);
  result.winner=null;
  assert.match(quoteReport(data,pair,false,documents,true,result),/Tie · Equal quoted balances/);
});
test('a saved PDF pair retains verified trade-in scoring without a new brief',()=>{
  const {data,pair,documents,result}=example();
  for(const a of pair)a.body.pdf_pair=false;
  assert.match(quoteReport(data,pair,false,documents,true,result),/75.00 \/ 100/);
  assert.match(quoteReport(data,pair,true,documents,false,result),/Trade-in extraction coverage/);
});
test('stale or substituted documents suppress the price winner',()=>{
  const {data,pair,documents,result}=example();
  const changed=structuredClone(documents);
  changed[0].sha256='invalid';
  assert.match(quoteReport(data,pair,false,changed,true,result),/Source changed/);
  pair[1].is_stale=true;
  assert.doesNotMatch(quoteReport(data,pair,false,documents,true,result),/Price winner|75.00/);
});

test('mower coverage counts cited price fields separately from itemized schedules',()=>{
  const {data,pair,documents,result}=example();
  const read=tab=>quoteReport(data,pair,tab==='language',documents,tab==='pack',result,tab);
  const metrics=read('language');
  assert.match(metrics,/Case metrics.*Both quotes.*6 \/ 6 · 100%/s);
  assert.match(metrics,/OCR pages.*<strong>2 \/ 2 · 100%<\/strong>.*No priced lines.*Reader questions/s);
  assert.doesNotMatch(metrics,/Term coverage|0 \/ 0|Price winner/);
  assert.match(read('review'),/Trade-in description.*Open questions.*Check asset/s);
  assert.match(read('evidence'),/Equipment price.*Trade-in credit.*Balance after trade.*&lt;money&gt;/s);
  assert.match(read('pack'),/Before trade-in.*Compare offers.*Trade-in asset.*Check evidence.*Reading quality/s);
  delete pair[1].body.trade_review.sources.credit;
  assert.match(read('language'),/5 \/ 6 · 83.3%/);
});

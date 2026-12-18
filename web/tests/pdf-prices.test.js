import test from 'node:test';
import assert from 'node:assert/strict';
import {quoteReport} from '../src/agents/quote-pair.js';

function setup(){
  const suppliers=['A <Lab>','B'].map((name,i)=>({id:String(i),name}));
  const documents=suppliers.map(s=>({id:'file'+s.id,sha256:s.id,filename:'Supplier '+s.id+'.pdf',
    supplier_id:s.id,extraction_status:'extracted',pages:[{page:1,text:'<source>',reading:{method:'native_pdf'}}]}));
  const data={id:'c',suppliers,documents,quotations:[]};
  const source={page:1,excerpt:'<printed>'};
  const pair=documents.map((doc,i)=>({case_id:'c',supplier_id:doc.supplier_id,document_id:doc.id,
    status:'proposed',is_stale:false,body:{offer:{},assessment:{},pdf_review:{items:[]},price_review:{
      total:i?'500.00':'550.00',issuer:source,currency:'AED',tax_basis:'unknown',scope:[{source,tokens:['<source>']}],
      prices:{total:[{source}],subtotal:[]},issues:[],
      terms:{delivery:[source],payment:[source],validity:[],warranty:[],exclusions:[source],tax:[]}}}}));
  const result={basis:'quoted_total',scores:['90.91','100.00'],winner:1,gap:'50.00',saving_percent:'9.09',
    blockers:[],matches:[[source],[source]],scope_terms:['<source>']};
  return {data,pair,documents,result};
}

test('price-only recommendation and language views render cited coverage without inferring quality',()=>{
  const {data,pair,documents,result}=setup();
  const report=quoteReport(data,pair,false,documents,true,result);
  for(const s of ['Price winner · B','90.91 / 100','AED 50.00','3 / 6 · 50%','9.09%','Buyer review','&lt;printed&gt;'])
    assert.ok(report.includes(s),s);
  assert.doesNotMatch(report,/<printed>|<source>|<Lab>/);
  const nlp=quoteReport(data,pair,true,documents,false,result);
  assert.match(nlp,/F1 .*unscored/);
  assert.match(nlp,/Warranty · Tax/);
  assert.doesNotMatch(nlp,/Price winner/);
});

test('withheld, tied and stale pairs never claim a price winner',()=>{
  const {data,pair,documents,result}=setup();
  const pack=()=>quoteReport(data,pair,false,documents,true,result);
  result.winner=null;
  result.scores=['100.00','100.00'];
  assert.match(pack(),/Tie · Equal quoted totals/);
  result.scores=null;
  result.blockers=['Check currencies'];
  assert.match(pack(),/Hold · check comparability/);
  assert.doesNotMatch(pack(),/Price winner|100.00/);
  pair[0].is_stale=true;
  assert.doesNotMatch(pack(),/Price score|550.00|Price winner/);
});

test('case metrics sum field counts and expose every priced row, question and citation in its tab',()=>{
  const {data,pair,documents,result}=setup();
  const raw={page:1,excerpt:'<contract>'};
  pair.forEach((a,i)=>{
    const line={id:'item',description:'<cabinet>',quantity:'3',unit:'EA',unit_rate:'11.00',quoted_total:'33.00',source:raw};
    a.body.offer={currency:'AED',lines:i?[]:[line,{...line,description:'second',unit_rate:null,quantity:null}],charges:[],conditions:[]};
    a.body.assessment.questions=i?[]:['Confirm <tax>',{question:'Confirm quantity',source:raw}];
    a.nlp_run={counts:{pages:i?5:1,readable:i?4:1,ocr:i?3:0,priced_lines:i?0:2,complete_lines:i?0:1,
      cited:i?0:2,terms:i?0:2,questions:i?0:2,term_categories:3,categories:6,final_price:1}};
  });
  const render=tab=>quoteReport(data,pair,tab==='language',documents,tab==='pack',result,tab);
  const metrics=render('language');
  for(const value of ['Case metrics','Saved reading','Both quotes','5 / 6 · 83.3%','1 / 2 · 50%','2 / 2 · 100%',
    '6 / 12 · 50%','3 / 6 · 50%','No entries','Reader questions','No priced lines','OCR pages','F1'])assert.ok(metrics.includes(value),value);
  assert.doesNotMatch(metrics,/NaN|undefined|0 \/ 0|Price winner|View study tests/);
  const offers=render('review');
  for(const value of ['2 priced lines','Itemized prices','second','&lt;cabinet&gt;','AED 33.00','Source · page 1',
    '2 questions','Confirm &lt;tax&gt;','Confirm quantity'])assert.ok(offers.includes(value),value);
  assert.doesNotMatch(offers,/<contract>|<cabinet>|<tax>/);
  assert.match(render('evidence'),/2 of 2 cited.*p\. 1 · &lt;contract&gt;/s);
  delete pair[0].nlp_run;
  delete pair[1].nlp_run;
  assert.match(render('language'),/Reconstructed from verified records/);
  assert.doesNotMatch(render('language'),/Saved reading|5 \/ 6 · 83.3%/);
});

test('holds keep supplier issues and shared blockers distinct and show no winner',()=>{
  const {data,pair,documents,result}=setup();
  pair[0].body.price_review.issues=['Check <quote>'];
  const hold={...result,scores:null,winner:null,blockers:['Different scope']};
  const decision=quoteReport(data,pair,false,documents,true,hold,'pack');
  assert.match(decision,/Why the ranking is on hold.*Different scope.*Check &lt;quote&gt;/s);
  assert.doesNotMatch(decision,/Price winner|90.91|<quote>/);
});

test('saved pack keeps supplier order across scores, prices and page disclosures',()=>{
  const {data,pair,documents,result}=setup();
  documents[0].filename='Quote <A>.pdf';
  const render=tab=>quoteReport(data,pair,tab==='language',documents,tab==='pack',result,tab);
  const decision=render('pack');
  assert.match(decision,/Price difference.*AED 50\.00.*Supplier comparison.*A &lt;Lab&gt;.*AED 550\.00.*AED 500\.00.*Lowest/s);
  assert.match(decision,/<meter .*?value="90.91".*<meter .*?value="100.00"/s);
  assert.match(render('review'),/A &lt;Lab&gt;.*AED 550\.00.*AED 500\.00/s);
  const sources=render('evidence');
  assert.match(sources,/Original documents.*A &lt;Lab&gt;.*Quote &lt;A&gt;.pdf.*Read source text.*Page 1.*&lt;source&gt;.*Supplier 1.pdf/s);
  assert.doesNotMatch(sources,/<A>|<source>|<Lab>/);
  assert.doesNotMatch(render('language'),/Price difference|<meter /);
});

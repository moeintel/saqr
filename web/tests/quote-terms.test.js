import test from 'node:test';
import assert from 'node:assert/strict';
import {compareTerms,comparisonTable} from '../src/agents/quote-terms.js';
import {quoteReport} from '../src/agents/quote-pair.js';

const source=excerpt=>({page:2,excerpt});
const row=(view,id)=>view.rows.find(r=>r.id===id);

function example(trade=false){
  const suppliers=['First <Inc>','Second'].map((name,i)=>({id:String(i),name}));
  const documents=suppliers.map(s=>({id:'file'+s.id,sha256:s.id,filename:'File '+s.id+'.pdf',
    supplier_id:s.id,extraction_status:'extracted',pages:[{page:2,text:'',reading:{method:'native_pdf'}}]}));
  const data={id:'c',suppliers,documents,quotations:[]};
  const pair=documents.map((doc,i)=>{
    const total=i?'134.45':'100.00';
    const work=i?'Recharge with new fluid <acid>':'Recharge with recovered fluid and an additional 3 litres';
    const totalRef=source('Total '+total);
    const body={pdf_review:{items:[]},offer:{lines:[],charges:[],conditions:[]},assessment:{questions:[]}};
    if(trade){
      const asset=source('2025 Asset '+(i?'XT75':'XT70')+' - - 123A678');
      const equipment=i?'184.45':'160.00',credit=i?'50.00':'60.00';
      body.trade_review={equipment,credit,balance:total,currency:'USD',scope:'scissor lift',item:'Machine',quantity:'1',
        disagreements:[],trade_asset:asset,sources:{balance:totalRef,scope:source('1 scissor lift'),
          equipment:source('Machine '+equipment),credit:source('Credit '+credit)}};
      doc.pages[0].text=[asset.excerpt,'Warranty','2 years','No rights can be excluded under local law.',
        'Trade In','SN# 123A678','Freight'].join('\n');
    }else{
      body.price_review={total,currency:'AED',tax_basis:'unknown',scope:[{source:source(work),tokens:['recharge']}],
        prices:{total:[{source:totalRef}],subtotal:[]},issues:[],
        terms:{delivery:[],payment:[],warranty:[source('Warranty:')],exclusions:[],tax:[],validity:[]}};
      doc.pages[0].text=[work,totalRef.excerpt,i?'Shipping excluded\nLead time 5 weeks\n50% deposit':'VAT 0.00\nWarranty:'].join('\n');
    }
    return {case_id:data.id,supplier_id:doc.supplier_id,document_id:doc.id,status:'proposed',is_stale:false,body};
  });
  const comparison={winner:0,scores:['100.00','74.38'],gap:'34.45',saving_percent:'25.62',blockers:[],
    ...trade?{basis:'quoted_balance',equipment_winner:0,equipment_gap:'24.45'}:{basis:'quoted_total',scope_terms:['recharge'],matches:[[],[]]}};
  const verified={pair,comparison,pack_version:'v1'};
  const render=(tab,docs=documents)=>quoteReport(data,pair,false,docs,tab==='pack',comparison,tab,verified);
  return {documents,pair,comparison,render,verified};
}

test('separate trade amounts and flag conflicting model codes even when the serial matches',()=>{
  const {documents,pair,comparison,render}=example(true);
  const original=structuredClone({documents,pair,comparison});
  const view=compareTerms(pair,documents,comparison);
  assert.deepEqual(row(view,'asset').codes,['XT70','XT75']);
  assert.deepEqual(['equipment','credit','balance'].map(id=>row(view,id).amount),['24.45','10.00','34.45']);
  assert.equal(row(view,'warranty').cells[0].refs[0].excerpt,'Warranty\n2 years');
  assert.equal(row(view,'exclusions'),undefined);
  assert.match(row(view,'freight').cells[0].text,/verify amounts/);
  for(const tab of ['pack','review','evidence','dashboard'])assert.match(render(tab),/Recommendation on hold.*XT70 vs XT75/s);
  assert.match(render('pack'),/Price lead.*Difference after trade.*USD 34.45.*74.38 \/ 100.*USD 24.45/s);
  assert.doesNotMatch(render('pack'),/Price winner/);
  assert.match(render('dashboard'),/Model conflict.*Extraction coverage.*Unscored/s);
  assert.deepEqual({documents,pair,comparison},original);
  pair[1].body.trade_review.trade_asset=pair[0].body.trade_review.trade_asset;
  assert.equal(row(compareTerms(pair,documents,comparison),'asset').state,'Check identity');
});

test('follow supplier order, escape source text, distinguish gaps, zero tax and conflicting materials',()=>{
  const {documents,pair,comparison,render}=example();
  for(const reversed of [false,true]){
    const order=a=>reversed?[...a].reverse():a;
    const view=compareTerms(order(pair),order(documents),comparison);
    assert.equal(row(view,'material').state,'Reuse vs new');
    assert.match(row(view,'freight').cells[reversed?0:1].text,/Shipping excluded/);
    assert.equal(row(view,'tax').cells[reversed?1:0].text,'VAT 0.00');
    assert.equal(row(view,'tax').state,'One-sided');
    assert.equal(row(view,'payment').state,'One-sided');
    assert.equal(row(view,'delivery').state,'One-sided');
    assert.equal(row(view,'warranty').state,'Unclear');
    const html=comparisonTable(view,['x','y'],order(documents),'c');
    assert.match(html,/file1\/original#page=2/);
    assert.match(html,/&lt;acid&gt;/);
    assert.doesNotMatch(html,/<acid>|NaN|undefined/);
  }
  assert.match(render('dashboard'),/First &lt;Inc&gt;.*Difference.*Buyer action.*Reuse vs new/s);
  assert.match(render('pack'),/Recommendation on hold.*Price lead/s);
  pair[1].body.price_review.scope[0].source.excerpt='Do not recharge with new fluid';
  assert.notEqual(row(compareTerms(pair,documents,comparison),'material').tone,'conflict');
});

test('suppress unverified or changed evidence and never calculate a gap for a withheld ranking',()=>{
  const {documents,pair,comparison,render,verified}=example();
  comparison.scores=null;
  comparison.blockers=['Different currencies'];
  assert.equal(row(compareTerms(pair,documents,comparison),'total').state,'Check basis');
  assert.doesNotMatch(render('pack'),/Price lead|Price winner/);
  const changed=structuredClone(documents);
  changed[0].sha256='other';
  assert.match(render('dashboard',changed),/Source changed/);
  assert.equal(compareTerms(pair,documents.slice().reverse(),comparison),null);
  verified.pack_version=null;
  assert.doesNotMatch(render('dashboard'),/Quote terms side by side/);
  pair[0].is_stale=true;
  assert.equal(compareTerms(pair,documents,comparison),null);
  assert.match(render('dashboard'),/no longer current/);
});

test('matched scan shows a historical price winner, compact page evidence and only this case',()=>{
  const {pair,comparison,render}=example();
  comparison.matched_item='A40ZK';
  for(const a of pair){
    const p=a.body.price_review;
    const item=source('3 A40ZK swivel seats $20.00 $60.00');
    p.scan={code:'A40ZK',quantity:'3',buyer:'parks',rate:'20.00',subtotal:'60.00',tax:'4.50',
      shipping:String(Number(p.total)-64.50),total:p.total,alternatives:5,
      sources:{buyer:source('Bill to: Parks'),item,subtotal:source('Subtotal $60.00'),
        shipping:source('Shipping'),tax:source('Sales tax $4.50'),total:source('Total '+p.total)}};
    p.currency='USD';
    p.scope=[{source:item,tokens:['swivel','seats']}];
  }
  const table=render('dashboard');
  assert.match(table,/3 × A40ZK.*Same code.*Unit price.*Shipping.*USD 4.50.*Quoted total/s);
  assert.match(table,/button class="page-source".*aria-label="Source · page 2".*original#page=2/s);
  assert.match(render('pack'),/Historical price comparison.*Price winner.*among these two quotes/s);
  assert.match(render('language'),/Scanned table checks.*Line arithmetic/);
  for(const tab of ['dashboard','pack','review','evidence','language'])
    assert.doesNotMatch(render(tab),/submitted study|study tests|classroom|on hold|undefined/i);
});

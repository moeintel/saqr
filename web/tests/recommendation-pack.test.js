import test from 'node:test';
import assert from 'node:assert/strict';
import {currentDecision,decisionPack,coverage,matchedItems,refreshSteps,refreshTarget} from '../src/agents/recommendation-pack.js';
import {savedReport} from '../src/agents/nlp-results.js';
import {quoteReply,quoteReport} from '../src/agents/quote-pair.js';
import {renderComparison} from '../src/comparisons/table.js';

const names=['A & B','Second'];
const source={page:3,excerpt:'2 items <clause>'};
const line=(v,extra={})=>({description:'Test device 6',category:'Goods',quantity:'2',unit:'EA',
  rate_basis:'quantity',unit_rate:'12',quoted_total:v,source,...extra});
const offer=(v,extra={})=>({currency:'AED',lines:[line(v,extra)],conditions:[],charges:[]});
const analysis=i=>({id:'a'+i,case_id:'case',status:'proposed',is_stale:false,context_fingerprint:'fp',
  request_key:'pair-00000000-1111-2222-3333-444444444444-'+i,capability:'comparison',
  supplier_id:'s'+i,document_id:'d'+i,body:{offer:offer('24'),assessment:{currency:'AED',lines:[line('24',{calculated_total:'24.00'})],
    flags:[{code:'tax_applicability_unresolved',text:'Tax?'}],unknowns:['Scope unknown'],questions:['Confirm tax?'],commercial_action:'HOLD'}}});
function caseData() {
  const pair=[analysis(0),analysis(1)];
  return {id:'case',context_fingerprint:'fp',active_requirement_version:2,status:'active',
    suppliers:names.map((name,i)=>({id:'s'+i,name})),agent_analyses:pair,
    documents:pair.map((a,i)=>({id:a.document_id,supplier_id:a.supplier_id,filename:'offer'+i+'.pdf',sha256:'sha'+i,extraction_status:'extracted'}))};
}
function ready() {
  const data=caseData();
  const pair=data.agent_analyses;
  pair.forEach((a,i)=>Object.assign(a,{status:'recorded',quotation_id:'q'+i,is_stale:true}));
  data.quotations=pair.map((a,i)=>({id:a.quotation_id,supplier_id:a.supplier_id,revision:1,commercial:offer(i?'28':'24')}));
  data.latest_decision_package={case_id:data.id,is_stale:false,status:'decision_ready',requirement_version:2,context_fingerprint:'fp',
    recommendation:{supplier_id:'s0',reason:'Lowest supported total',buyer_authority:'Buyer approval required'},
    comparison:pair.map((a,i)=>({supplier_id:a.supplier_id,supplier_name:names[i],quote_revision:1,
      currency:'AED',total:i?'28.00':'24.00',eligible:true,gates:[{key:'reach',label:'Reach',actual:910,expected:900,status:'pass',evidence_id:'ev'}],
      ranking:{score:i?'0.857142':'1',criteria:[{label:'Cost',weight:1,utility:1,contribution:'1',method:'Lowest eligible cost'}]},unknowns:[]}))};
  data.evidence=[{id:'ev',passage:'Reach 910 mm <added>',source_label:'Offer 1',page:1}];
  return data;
}

test('chat and Decision expose a hold with the specific evidence still needed',()=>{
  const data=caseData(),pair=data.agent_analyses;
  pair[1].body.offer.lines=[];pair[1].body.assessment.lines=[];
  const pack=quoteReport(data,pair,false,[],true);
  for(const term of ['HOLD','Confirm when tax applies','Review extracted prices','Working limits','mandatory requirements',
    'One offer needs a price breakdown','A &amp; B','Confirm tax?'])assert.ok(pack.includes(term),term);
  assert.doesNotMatch(pack,/Recommended for buyer|\/ 100|<clause>/);
  assert.match(quoteReply(data),/data-quote-open="pack"/);
  assert.match(renderComparison(data,{pairedReviews:2}),/Open recommendation pack/);
  assert.doesNotMatch(renderComparison(data,{pairedReviews:2}),/No comparison yet/);
  assert.match(renderComparison(data),/No comparison yet/);
  pair[0].is_stale=true;
  assert.doesNotMatch(quoteReport(data,pair,false,[],true),/<table|24\.00/);
});

test('unique matching keeps exact decimals, units and printed numbers, excluding duplicates, optional rows and components',()=>{
  const a=offer('9007199254740992.0001'),b=offer('9007199254740992.0003');
  const html=matchedItems([a,b],names);
  assert.match(html,/AED 0\.0002 more/);
  assert.match(html,/Source · page 3/);
  assert.doesNotMatch(html,/<clause>/);
  for(const field of [{unit:null},{unit:'kg'},{quantity:'3'},{rate_basis:'fixed'},{description:'Test device 7'},{allowance:true},{parent_id:'a'},{source:null}]){
    assert.match(matchedItems([a,offer('30',field)],names),/0 exact line matches/);
  }
  assert.doesNotMatch(matchedItems([a,{...b,currency:'GBP'}],names),/0\.0002 more/);
  b.lines.push(b.lines[0]);
  assert.match(matchedItems([a,b],names),/2 unmatched/);
  const raw=v=>offer(v,{id:'wrapped_1_2',description:'1 Device 2 EA AED 12 AED '+v});
  assert.match(matchedItems([raw('24'),raw('25')],names),/AED 1 more/);
  assert.match(matchedItems([raw('24'),offer('25',{id:'wrapped_1_2',description:'1 Device 2 EA AED 12 AED 29'})],names),/0 exact/);
});

test('current decision supplies the winner, cost gap, scaled scores, criterion contributions and escaped citations',()=>{
  const d=ready(),decision=currentDecision(d,d.agent_analyses);
  const html=decisionPack(d,decision);
  for(const term of ['Recommended for buyer review · A &amp; B','AED 4.00 less','100.00 / 100','85.71 / 100','Buyer approval required',
    'Lowest eligible cost','Reach 910 mm &lt;added&gt;','1 exact line matches'])assert.ok(html.includes(term),term);
  decision.comparison[0].ranking={...decision.comparison[0].ranking,scale:100,score:'92.125'};
  assert.match(decisionPack(d,decision),/92\.13 \/ 100/);
  decision.status='incomplete';decision.recommendation={reason:'Price applicability unresolved'};
  assert.doesNotMatch(decisionPack(d,decision),/Recommended for|Score breakdown|92\.13|AED 4\.00 less/);
});

test('no borrowed rankings after a change of source, supplier, case, permissions, revision or requirements',()=>{
  for(const change of [
    d=>{d.latest_decision_package.is_stale=true;},d=>{d.latest_decision_package.case_id='other';},
    d=>{d.context_fingerprint='changed';},d=>{d.active_requirement_version=3;},d=>{d.status='stopped';},
    d=>{d.quotations.push({...d.quotations[0],id:'q3',revision:2});},d=>{d.quotations[0].supplier_id='other';},
    d=>{d.quotations[0].id='new';},d=>{d.agent_analyses[0].quotation_id=null;}
  ]){
    const d=ready();change(d);
    assert.equal(currentDecision(d,d.agent_analyses),null);
  }
  const d=ready(),pair=structuredClone(d.agent_analyses);
  pair[0].document_id='other';
  assert.equal(currentDecision(d,pair),null);
  assert.equal(currentDecision(d,[pair[1]]),null);
});

test('after the first recording only the remaining stale draft can be refreshed',()=>{
  const d=ready(),pair=[...d.agent_analyses];
  d.quotations.pop();pair[1].status='proposed';pair[1].quotation_id=null;
  assert.equal(refreshTarget(d,pair),pair[1]);
  assert.match(refreshSteps(d,pair),/Refresh remaining draft · local rules/);
  d.agent_analyses.unshift({...analysis(1),id:'fresh',request_key:'review-current'});
  assert.equal(refreshTarget(d,pair),null);
  assert.match(refreshSteps(d,pair),/data-review-id="fresh"/);
  assert.doesNotMatch(refreshSteps(d,pair),/data-refresh-draft/);
});

test('coverage is measured on the supplied terms and F1 uses saved synthetic counts only',()=>{
  const pair=[analysis(0),analysis(1)];
  pair[1].body.assessment.lines[0].calculated_total='99';
  const html=coverage(pair,names,[]);
  assert.match(html,/Arithmetic agrees/);assert.match(html,/0 \/ 1 · 0%/);assert.match(html,/1 \/ 1 · 100%/);
  assert.match(html,/F1 are unscored/);assert.doesNotMatch(html,/95\.7%/);
  assert.match(savedReport('quotes'),/85\.7%.*95\.7%.*After submission.*10 \/ 16 \(62\.5%\)/s);
  assert.match(savedReport('search'),/After submission.*327 \/ 500.*CanadaBuys.*13 \/ 20/s);
  assert.match(savedReport('search'),/Supplier Recall@8 and graded nDCG@8 require labelled suppliers/);
});

test('overlapping schedules show their estimate, sources and counts without an award',()=>{
  const d=caseData(),pair=d.agent_analyses;
  const b=pair[1].body;
  b.offer.lines[0].description='Different equipment';
  b.assessment.table_review={
    terms:{Scope:[{page:3,excerpt:'<scope> & terms'}],'Certificate expiry':[source]},
    matched:9,candidates:10,missed:[source],
    schedules:[{start:1,end:1,count:5,amount:'200.00',stated:null},{start:3,end:4,count:4,amount:'160.00',reconciled:true,stated:'160.00',source}],
    overlaps:[{first:1,second:2,difference:'40.00',shared:2,identical:1,sections:[{name:'<bad>',left:'90.00',right:'50.00',pages:[1,3]}]}],
    scenario:{groups:[2],amount:'160.00',with_tax:'176.00',percent:'10'},
    inventory:{checked:4,conflicts:[{item:'5',listed:'22',priced:'34',inventory:source,fee:source}]}
  };
  const pack=quoteReport(d,pair,false,[],true);
  for(const fragment of ['No matching priced items','Provisional','AED 160.00','AED 176.00','AED 40.00','Confirm inventory quantities','&lt;bad&gt;','&lt;scope&gt;','Certificate expiry'])
    assert.ok(pack.includes(fragment),fragment);
  assert.doesNotMatch(pack,/Recommended for|<bad>|<scope>|Score breakdown/);
  const nlp=quoteReport(d,pair,true);
  for(const score of ['9 / 10 · 90%','3 / 4 · 75%','1 / 2 · 50%','F1 are unscored'])assert.ok(nlp.includes(score),score);
  pair[1].is_stale=true;
  assert.doesNotMatch(quoteReport(d,pair,false,[],true),/160\.00|<table/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {historyTable,otherCases,quoteRuns,resultHeader,searchRuns,selectedRun} from '../src/agents/result-history.js';
import {searchReceipt} from '../src/agents/nlp-results.js';

const runKey=n=>'pair-'+String(n).repeat(36);
function example() {
  const row=(n,i,saved)=>({
    capability:'comparison',id:'analysis_'+n+i,supplier_id:String(i),
    created_at:'2026-01-10T00:00:00Z',request_key:runKey(n)+'-'+i,is_stale:false,
    nlp_run:saved?{version:1,first_id:i?'analysis_'+n+'0':null}:null
  });
  return {id:'c',title:'<Buyer>',suppliers:[{id:'0',name:'A & B'},{id:'1',name:'<other>'}],
    agent_analyses:[row(2,1,true),row(2,0,true),row(1,1,false),row(1,0,false)]};
}

test('history groups by request even with identical timestamps and never treats an original review as a saved score',()=>{
  const data=example();
  assert.deepEqual(quoteRuns(data).map(r=>[r.number,r.saved,r.rows.map(a=>a.id)]),[
    [2,true,['analysis_20','analysis_21']],[1,false,['analysis_10','analysis_11']]]);
  assert.equal(selectedRun(data,'comparison').number,2);
  assert.equal(selectedRun(data,'comparison',runKey(1)).number,1);
  assert.equal(selectedRun(data,'comparison','missing'),undefined);
  data.agent_analyses[0].nlp_run.first_id='analysis_10';
  assert.equal(quoteRuns(data)[0].saved,false);
  data.agent_analyses.splice(1,1);
  const history=historyTable(data,'comparison',runKey(2));
  assert.match(history,/Incomplete pair/);
  assert.match(history,/Original review/);
  assert.doesNotMatch(history,/<other>|Saved results/);
  assert.match(history,/A &amp; B/);
});

test('a fixed header separates the case tabs from the study and identifies the selected saved run',()=>{
  const page={stage:'comparison',data:example(),tab:'pack',returnTab:'pack'};
  const header=resultHeader(page);
  assert.match(header,/Run 2.*Saved in case/);
  assert.match(header,/Decision.*Offers.*NLP Evaluation.*Evidence/);
  assert.match(header,/Saved runs/);
  assert.doesNotMatch(header,/Study tests|Submitted study/);
  assert.doesNotMatch(header,/<Buyer>|Quote tests|Search tests/);
  assert.match(resultHeader({...page,runId:runKey(1)}),/No saved metrics/);
  assert.match(resultHeader({...page,tab:'quotes'}),/Back to results.*Quote tests.*Search tests/);
  assert.doesNotMatch(resultHeader({...page,tab:'search'}),/Saved in case|data-report="review"/);
  const cases=otherCases([page.data,{id:'b',title:'<previous>',agent_jobs:[{id:'analysis_1',agent:'comparison'}]}],page.data,'comparison');
  assert.match(cases,/&lt;previous&gt;/);
  assert.doesNotMatch(cases,/case=c|<previous>/);
});

test('search history only reopens results from an authorized and matching scope, with no current assessment borrowed',()=>{
  const makeSearch=id=>({id,kind:'search',status:'completed',input:{scope_hash:'valid'},result:{retrieval:{
    context_binding:{version:2},pools:{public_index:{status:'results',records_returned:1,
      result_refs:[{source_id:'source-'+id,bm25_rank:1}]}}}}});
  const data={research:{state:{order:{retrieval_action_id:'b',confirmed_scope_hash:'valid',receipt_current:true},
    retrieval_assessment:{retrieval_action_id:'b',conditions:[{request_key:'now',status:'supported',reason:'Current finding'}]}},
    actions:[makeSearch('a'),makeSearch('b')]}};
  assert.deepEqual(searchRuns(data).map(a=>a.id),['b','a']);
  assert.match(searchReceipt(data,'a'),/source-a/);
  assert.doesNotMatch(searchReceipt(data,'a'),/source-b|Current finding/);
  for(const change of [
    run=>{run.actions[0].input.scope_hash='wrong';},
    run=>{run.actions[0].result.retrieval.context_binding.version++;},
    run=>{run.actions[0].result={retrieval_withheld:true};},
    run=>{run.state.order.receipt_current=false;},
    run=>{run.state.directory_invalidated=true;}
  ]){
    const copy=structuredClone(data);change(copy.research);
    assert.doesNotMatch(searchReceipt(copy,'a'),/source-a|source-b|Current finding|<table/);
  }
});

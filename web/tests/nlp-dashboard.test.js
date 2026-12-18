import test from 'node:test';
import assert from 'node:assert/strict';
import {savedTests,checkSavedTests} from '../scripts/nlp-results.mjs';
import {evaluationDashboard,supplierResults} from '../src/agents/nlp-results.js';
import {resultHeader} from '../src/agents/result-history.js';
import {quoteReport} from '../src/agents/quote-pair.js';
import {renderAgentLobby} from '../src/agents/workspace.js';

test('the overview reads all submitted methods, error measures and later tests from the pinned evidence',()=>{
  checkSavedTests();
  const study=savedTests();
  const html=evaluationDashboard(false);
  assert.match(html,/No run selected.*Submitted study.*author-written labels.*Recall@3.*nDCG@3.*MRR/s);
  for(const r of Object.values(study.search)){
    for(const n of Object.values(r))assert.ok(html.includes(n.toFixed(4)),String(n));
  }
  for(const group of ['quotes','search']){
    for(const row of study.followUp[group])for(const cell of row)assert.ok(html.includes(cell),cell);
  }
  assert.match(html,/16 \/ 20 · 80%.*19 \/ 20 · 95%.*75%.*91\.7%.*85\.7%.*95\.7%/s);
  assert.match(html,/Unknowns preserved.*4 \/ 8.*8 \/ 8.*Values filled in unknown fields.*>4<.*>0</s);
  assert.match(html,/12 \/ 4 \/ 0.*11 \/ 0 \/ 1.*Values flagged by AI review.*>5<.*>1</s);
  assert.match(html,/40 rankings.*30 paired differences.*1\.3104 s.*100 relevance judgments.*40 field predictions/s);
  assert.match(html,/After submission.*Independent evaluation pending.*Recall@8.*nDCG@8.*Critical-condition F1/s);
  assert.doesNotMatch(html,/undefined|NaN|data-condition-review/);
  assert.match(evaluationDashboard(true,true),/Supplier search · Case results.*Selected run/s);
});

test('both specialist headers and the third pack tab open the dashboard without changing the case identity',()=>{
  for(const stage of ['comparison','research','qualification']){
    const header=renderAgentLobby([],stage,{},{}).split('agent-lobby-summary')[0];
    assert.ok(header.includes('data-nlp-results="'+(stage==='comparison'?stage:'research')+'">NLP Evaluation'));
    assert.match(resultHeader({stage,tab:'dashboard'}),/NLP Evaluation.*Overview.*Quote tests.*Search tests/);
  }
  const rows=[0,1].map(i=>({id:String(i),request_key:'pair-'+'0'.repeat(36)+'-'+i,capability:'comparison',is_stale:false}));
  const data={title:'Case <private>',agent_analyses:rows};
  const header=resultHeader({stage:'comparison',tab:'dashboard',data});
  assert.match(header,/Recommendation pack.*Decision.*Offers.*data-report="dashboard" aria-pressed="true">NLP Evaluation.*Evidence/);
  assert.doesNotMatch(header,/<private>/);
  assert.match(resultHeader({stage:'comparison',tab:'language',data}),/data-report="dashboard" aria-pressed="true"/);
});

function pairData(){
  const docs=[0,1].map(i=>({id:'d'+i,supplier_id:'s'+i,extraction_status:'extracted',sha256:String(i),pages:[]}));
  const rows=docs.map((d,i)=>({case_id:'c',supplier_id:d.supplier_id,document_id:d.id,is_stale:false,
    body:{offer:{lines:[]},assessment:{}},nlp_run:{counts:{pages:2+i,readable:2,cited:1,terms:3,questions:2,priced_lines:i}}}));
  const data={id:'c',documents:docs,suppliers:docs.map(d=>({id:d.supplier_id,name:d.id}))};
  const render=(review,files=docs)=>quoteReport(data,rows,false,files,false,null,'dashboard',{pair:rows,condition_review:review});
  return {render,rows,docs};
}

test('selected case uses pooled counts, separates zero scores from missing labels and fails closed on stale originals',()=>{
  const {render,rows,docs}=pairData();
  const html=render();
  assert.match(html,/Readable pages.*4<small> \/ 5.*Cited entries.*2<small> \/ 6.*Unscored.*Case details/s);
  assert.doesNotMatch(html,/95\.7%|nDCG|100%|NaN/);
  const scores={combined:{precision:0,recall:0.5,f1:null}};
  assert.match(render({stage:'matching',scores}),/Unscored.*Matching in progress/s);
  assert.match(render({stage:'scored',scores}),/Precision 0\.0%.*Recall 50\.0%.*F1 N\/A/s);
  assert.doesNotMatch(render(null,[docs[0],{...docs[1],sha256:'changed'}]),/Readable pages/);
  rows[0].is_stale=true;
  assert.doesNotMatch(render({stage:'scored',scores}),/Readable pages|50\.0%/);
});

test('the current public evidence stays separate from unavailable rankings and from earlier runs',()=>{
  const state={order:{retrieval_action_id:'current',receipt_current:false}};
  const result={retrieval_withheld:true,retrieval:{pools:{public_index:{status:'results',records_returned:23,known_suppliers:2,
    result_refs:[{source_id:'private-source'}],retrieval:{actual_method:'hybrid'}}}}};
  const data={research:{actions:[{id:'current',result}],state},research_online:{status:'partial',
    sources:[{name:'Lead <A>',passage:'<quote>',fit:{printing:'Proof <printed>'}}]}};
  const overview=()=>supplierResults(data,null,true);
  assert.match(overview(),/Partial check.*Public leads.*With excerpts.*ranking withheld.*Recall@8.*Unscored/s);
  assert.doesNotMatch(overview(),/private-source|hybrid|23|Recall@3/);
  const details=supplierResults(data);
  assert.match(details,/Lead &lt;A&gt;.*Proof &lt;printed&gt;.*&lt;quote&gt;/s);
  assert.doesNotMatch(details,/<printed>|<quote>|private-source/);
  assert.doesNotMatch(supplierResults(data,'earlier'),/Public leads|Lead &lt;A&gt;|private-source/);
  result.retrieval_withheld=false;state.order.receipt_current=true;
  assert.match(overview(),/hybrid.*23.*Search details/s);
  assert.match(supplierResults(data),/private-source/);
  state.directory_invalidated=true;
  assert.doesNotMatch(overview(),/private-source|Public leads|hybrid/);
});

test('a specific recommendation keeps the case metrics and leaves study tables on standalone dashboards',()=>{
  const pack=evaluationDashboard(false,true,true);
  assert.match(pack,/Quote comparison.*Case metrics.*nlp-result/s);
  assert.doesNotMatch(pack,/study|submitted|follow-up|independent evaluation pending|classroom|Recall@3|MRR/i);
  for(const research of [false,true])assert.match(evaluationDashboard(research),/Submitted study.*Follow-up tests/s);
});

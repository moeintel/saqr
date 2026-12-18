import test from 'node:test';
import assert from 'node:assert/strict';
import {checkSavedTests,savedTests} from '../scripts/nlp-results.mjs';
import {savedReport,searchReceipt} from '../src/agents/nlp-results.js';
import {checkPair,latestPair,quoteControls,quoteReply,quoteReport,reviewPair,savePair,validateFiles} from '../src/agents/quote-pair.js';
import {renderAgentLobby} from '../src/agents/workspace.js';
import {sendOnEnter} from '../src/agents/conversation.js';

const key='pair-00000000-1111-2222-3333-444444444444';
const owners=[{name:'First & Co'},{name:'Second'}];
const docs=owners.map((_,i)=>({id:'d'+i,filename:'quote'+i+'.pdf',supplier_id:'s'+i,
  sha256:'hash'+i,extraction_status:'extracted',included:true}));
const files=docs.map((d,i)=>new File(['test quote '+i],d.filename));
const noop=()=>{};
function sample() {
  return {id:'case-test',context_fingerprint:'original',documents:docs,
    suppliers:owners.map((o,i)=>({...o,id:'s'+i})),goal_first:{draft_version:1,input_version:3,
      input_manifest:{documents:docs},input_state:'ready',control_state:'active',permissions:{can_operate:true}}};
}
function analysis(i,prefix=key) {
  const line={description:'<script>Item</script>',quantity:'2',unit_rate:'1234567890.1234',
    source:{page:2,excerpt:'A&B'},calculated_total:'2469135780.2468'};
  return {id:'a'+i,case_id:'case-test',supplier_id:'s'+i,document_id:'d'+i,request_key:prefix+'-'+i,
    capability:'comparison',is_stale:false,model:{provider:'deterministic_table_extraction',fact_method:'explicit_table'},
    body:{offer:{lines:i?[]:[line],charges:[],conditions:[],currency:'AED'},
      assessment:{currency:'AED',lines:i?[]:[line],known_subtotal:i?'0.00':line.calculated_total,commercial_action:'HOLD'}}};
}

test('both specialist entries expose NLP results in the local workspace and only Commercial takes a pair',()=>{
  const render=stage=>renderAgentLobby([],stage,{},{goal_first_entry:true,local_fixture_intake:true},{entry:'new'});
  const commercial=render('comparison'),search=render('research');
  assert.match(commercial,/multiple data-quote-files/);
  assert.match(commercial,/data-nlp-results="comparison"/);
  assert.match(search,/data-nlp-results="research"/);
  assert.doesNotMatch(search,/data-quote-files/);
  assert.match(quoteControls(null,true),/data-task-files/);
  assert.match(quoteControls(sample()),/Compare saved quotes/);
  assert.doesNotMatch(quoteControls({...sample(),status:'stopped'}),/data-quote-files/);
  let submitted=0;
  const form={id:'agent-conversation-form',elements:{files:{files}},querySelector:()=>true,requestSubmit:()=>submitted++};
  const event={target:{tagName:'TEXTAREA',form},key:'Enter',preventDefault:noop};
  sendOnEnter(event,true);sendOnEnter(event,false);
  assert.equal(submitted,1);
});

test('validate both originals before a write, including identical content with a different filename',async()=>{
  await validateFiles(files);
  await assert.rejects(validateFiles(files.slice(1)),/two different/);
  await assert.rejects(validateFiles([files[0],new File([files[0]],'copy.txt')]),/identical/);
  await assert.rejects(validateFiles([files[0],new File([],'empty')]),/nonempty/);
  await assert.rejects(validateFiles([files[0],{size:26*1024*1024}]),/25 MB/);
});

test('create both owners before upload, keep prior selection and confirm exact versions before either review',async()=>{
  const prior={id:'prior',sha256:'prior-hash',included:true};
  const data=sample(),calls=[];
  Object.assign(data.goal_first,{input_version:0,input_manifest:{documents:[prior,{id:'excluded',included:false}]}});
  const current=sample();
  Object.assign(current.goal_first,{input_state:'awaiting_inputs',input_version:2});
  const api={
    addSupplier:async(id,owner)=>{calls.push(owner.name);return current.suppliers.find(s=>s.name===owner.name);},
    uploadDocument:async(id,file,options)=>{
      const i=files.indexOf(file);calls.push(file.name);
      assert.equal(options.supplier_id,docs[i].supplier_id);
      assert.equal(options.request_key,key+'-file-'+i);return docs[i];
    },
    getCase:async()=>structuredClone(current),
    finalizeGoalInputs:async(id,body)=>{
      assert.deepEqual(body,{document_ids:['prior','d0','d1','excluded'],skipped_document_ids:['excluded'],
        failed_uploads:[],continue_without_failed:true,request_key:key+'-inputs',expected_draft_version:1,expected_input_version:2});
      calls.push('confirmed');Object.assign(current.goal_first,{input_state:'ready',input_version:3});
    },
    analyseAgent:async(id,stage,body)=>{
      assert.equal(id,data.id);assert.equal(stage,'comparison');
      assert.equal(body.method,'deterministic');assert.equal(body.instruction,'Compare both');
      calls.push(body.request_key);
    }
  };
  const plan=await savePair(api,data,files,owners,key,noop);
  assert.deepEqual(calls,['First & Co','Second','quote0.pdf','quote1.pdf']);
  await reviewPair(api,{...plan,key,instruction:'Compare both'},'deterministic',noop,noop);
  assert.deepEqual(calls.slice(4),['confirmed',key+'-0',key+'-1']);
});

test('a failed upload, changed selection or loss of access cannot issue a second request or retry',async()=>{
  const data=sample(),plan={fresh:data,pair:docs,key};
  let writes=0;
  const api={getCase:async()=>sample(),uploadDocument:async()=>{writes++;throw Error('interrupted');}};
  await assert.rejects(savePair(api,data,files,data.suppliers,key,noop),/interrupted/);
  assert.equal(writes,1);
  assert.throws(()=>checkPair(data,[docs[0],docs[0]]),/distinct/);
  assert.throws(()=>checkPair(data,[docs[0],{...docs[1],sha256:'changed'}]),/current/);
  assert.throws(()=>checkPair({...data,status:'stopped'},docs),/read-only/);
  const changed=sample();changed.context_fingerprint='changed';
  api.getCase=async()=>writes===1?data:changed;
  api.analyseAgent=async()=>{writes++;};
  await assert.rejects(reviewPair(api,plan,'deterministic',noop,noop),/case changed/);
  assert.equal(writes,2);
  api.analyseAgent=async()=>{writes++;throw Error('access denied');};
  await assert.rejects(reviewPair(api,plan,'ai',noop,noop),/access denied/);
  assert.equal(writes,3);
});

test('pairing survives reload without combining earlier drafts, incomplete sources or stale figures',()=>{
  const data=sample(),older=key.replace('1111','2222');
  data.agent_analyses=[analysis(0),analysis(1,older),analysis(0,older)];
  assert.equal(latestPair(data).length,1);
  assert.match(quoteReply(data),/comparison incomplete/);
  assert.match(quoteReport(data,latestPair(data)),/Only one result/);
  data.agent_analyses.unshift(analysis(1));
  const pair=latestPair(data);
  assert.deepEqual(pair.map(a=>a.document_id),['d0','d1']);
  const html=quoteReport(data,pair);
  assert.match(html,/First &amp; Co/);assert.match(html,/AED 1,234,567,890.1234/);
  assert.match(html,/HOLD/);assert.match(html,/no priced lines/);
  assert.doesNotMatch(html,/<script>|AED 0.00/);
  const nlp=quoteReport(data,pair,true);
  assert.match(nlp,/Local table rules/);assert.match(nlp,/A&amp;B/);
  assert.match(nlp,/reference labels/);
  pair[1].is_stale=true;
  assert.doesNotMatch(quoteReport(data,pair),/1,234|<table/);
});

test('saved tests are exact projections of the December diagnostic with query rankings and each field',()=>{
  checkSavedTests();
  const data=savedTests(),search=savedReport('search'),quotes=savedReport('quotes');
  for(const q of data.queries)assert.ok(search.includes(q.text));
  for(const m of data.models)assert.ok(search.includes(m.revision));
  for(const count of [6,8,10,9])assert.ok(search.includes(count+' / 10'));
  for(const total of ['16 / 20','19 / 20','4 / 8','8 / 8'])assert.ok(quotes.includes(total));
  assert.equal((quotes.match(/field results<\/caption>/g)||[]).length,6);
  for(const html of [search,quotes]){
    assert.match(html,/Disputed label/);assert.match(html,/No independent or held-out evaluation/);
  }
});

test('source lines stay verbatim, including qualifiers, without substituting unverified totals',()=>{
  const data=sample(),pair=[analysis(0),analysis(1)];
  const originals=docs.map((d,i)=>({...d,pages:[{page:4,text:i
    ?'Grand total AED 950 if ordered today\nFreight <pending>\nMissing other context'
    :'Total AED 990\nWarranty not stated\nFreight included\nFreight excluded for islands'}]}));
  const html=quoteReport(data,pair,false,originals);
  const evidence=quoteReport(data,pair,false,originals,false,null,'evidence');
  for(const text of ['Total AED 990','Grand total AED 950 if ordered today','Freight &lt;pending&gt;',
    'Warranty not stated','Freight included','Freight excluded for islands','Missing other context','p. 4'])
    assert.ok(evidence.includes(text),text);
  assert.doesNotMatch(html,/Read source text|Source wording by topic/);
  assert.doesNotMatch(evidence,/<pending>/);
  assert.match(html,/Conditional total<\/th><td><span class="nlp-missing">Unknown/);
  assert.doesNotMatch(html,/<pending>/);
  originals[1].sha256='replaced';
  assert.doesNotMatch(quoteReport(data,pair,false,originals,false,null,'evidence'),/950|990|<table/);
  assert.doesNotMatch(quoteReport(data,pair,true,originals),/950|990|<table/);
});

test('only the current authorised receipt shows scores, separates records and identities, and preserves zeros',()=>{
  const result={retrieval:{pools:{
    saved_case:{status:'zero',records_returned:0,known_suppliers:0,unknown_identity_records:0},
    internal_directory:{status:'denied',records_returned:0},
    public_index:{status:'results',records_returned:2,known_suppliers:1,unknown_identity_records:0,
      result_refs:[{source_id:'<page>',bm25_rank:-2},{source_id:'b'}],
      retrieval:{actual_method:'hybrid',reranking:{actual_stage:'shadow',ranked:[{source_id:'b',score:0.43}]},
        vector:[{source_id:'b',cosine_similarity:0.89}]}}
  }}};
  const state={order:{receipt_current:true,retrieval_action_id:'one'},research_conditions:[{key:'cond',text:'Delivery date'}],
    retrieval_assessment:{retrieval_action_id:'one',conditions:[{request_key:'cond',status:'needs_supplier',reason:'Confirm date'}]}};
  const data={research:{state,status:'running',actions:[{id:'one',result}]}};
  const html=searchReceipt(data);
  for(const text of ['Access denied','No matches','<td>0</td>','<td>2</td><td>1</td>','hybrid','shadow','0.43','0.89','&lt;page&gt;','Delivery date','Confirm date'])assert.ok(html.includes(text),text);
  assert.doesNotMatch(html,/<page>|Recall@3/);
  result.retrieval_withheld=true;assert.doesNotMatch(searchReceipt(data),/<table/);
  result.retrieval_withheld=false;state.order.receipt_current=false;
  assert.doesNotMatch(searchReceipt(data),/Delivery date|hybrid/);
  assert.match(searchReceipt(null),/No active search/);
});

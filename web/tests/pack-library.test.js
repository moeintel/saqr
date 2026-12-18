import test from 'node:test';
import assert from 'node:assert/strict';
import {libraryHeader,librarySections,packIndex,packResult,packTable,showLibrary} from '../src/agents/pack-library.js';
import {resultHeader} from '../src/agents/result-history.js';

function fixture(){
  const review=(n,i)=>({id:'analysis_'+n+i,capability:'comparison',case_id:'c',context_fingerprint:'v',
    request_key:'pair-'+String(n).repeat(36)+'-'+i,document_id:'doc'+i,supplier_id:'owner'+i,
    created_at:'2026-12-18T01:00:00Z',is_stale:false,status:'proposed',model:{fact_method:'explicit_table'},
    body:{pdf_review:{},price_review:{terms:{delivery:[],tax:[{excerpt:'Tax'}]}}},
    nlp_run:n===2?{version:1,first_id:i?'analysis_20':null}:null});
  const data={id:'c',title:'<Case>',context_fingerprint:'v',status:'active',quotations:[],
    goal_first:{control_state:'active',input_state:'ready'},
    documents:[{id:'doc0',filename:'a "file".pdf'},{id:'doc1',filename:'file.pdf'}],
    suppliers:[{id:'owner0',name:'A & B'},{id:'owner1',name:'<Plant>'}],
    agent_analyses:[review(2,1),review(2,0),review(1,1),review(1,0)]};
  const cases=['c','single','denied','other'].map(id=>({id,agent_jobs:[{id:'analysis_x',capability:id==='other'?'research':'comparison'}]}));
  const reads=[];
  const api={listCases:async()=>cases,getCase:async id=>{
    reads.push(id);
    if(id==='denied')throw Error('denied');
    if(id==='single')return {...data,id,agent_analyses:[{...review(0,1),request_key:'individual'}]};
    return data;
  }};
  return {api,data,reads};
}

test('packs use authorized case reads and distinct request links even at identical times',async()=>{
  const {api,reads}=fixture();
  const {entries,cases,unavailable}=await packIndex(api,()=>true);
  assert.deepEqual(reads,['c','single','denied']);
  assert.equal(cases,1);
  assert.equal(unavailable,1);
  assert.deepEqual(entries.map(e=>[e.run.number,e.run.saved,e.check]),[[2,true,true],[1,false,true]]);
  const html=packTable(entries);
  for(const e of entries)assert.ok(html.includes('?case=c&amp;view=agent-comparison&amp;pack='+e.run.id+'"'));
  assert.match(html,/A &amp; B/);
  assert.match(html,/&quot;file&quot;/);
  assert.doesNotMatch(html,/<Case>|<Plant>|denied|analysis_x|undefined/);
  assert.match(html,/Saved results.*Original review/s);
  assert.match(resultHeader({stage:'comparison',tab:'pack'}),/data-open-packs/);
  assert.doesNotMatch(resultHeader({stage:'research',tab:'current'}),/data-open-packs/);
});

test('a verified result belongs to this exact run, source pair and case context',async()=>{
  const {api}=fixture();
  const {entries:[entry,old]}=await packIndex(api,()=>true);
  const result={saved:true,pair:entry.run.rows,comparison:{basis:'quoted_total',scores:['100.00','72.00'],winner:0}};
  const outcome=packResult(entry,result);
  assert.equal(outcome.label,'A & B');
  assert.deepEqual(outcome.coverage,['1/2 terms','1/2 terms']);
  assert.deepEqual(outcome.scores,result.comparison.scores);
  assert.equal(packResult(old,result).scores,undefined);
  for(const wrong of [{case_id:'d'},{context_fingerprint:'old'},{document_id:'moved'},{supplier_id:'other'},{is_stale:true}]){
    const mismatch=structuredClone(result);
    Object.assign(mismatch.pair[1],wrong);
    assert.equal(packResult(entry,mismatch).kind,'unknown');
  }
  assert.equal(packResult(entry,{...result,comparison:null}).kind,'unknown');
  assert.equal(packResult(entry,{...result,comparison:{scores:null,winner:null}}).kind,'hold');
  assert.equal(packResult(entry,{...result,saved:false}).note,'Reconstructed');
  assert.equal(packResult(entry,{...result,comparison:{scores:['100','100'],winner:null}}).label,'Price tie');
  const trade=structuredClone(result);
  trade.comparison.basis='quoted_balance';
  for(const row of trade.pair)row.body.trade_review={balance:'100',credit:'0',sources:{balance:{excerpt:'balance'},credit:{excerpt:'credit'}}};
  assert.deepEqual(packResult(entry,trade).coverage,['2/3 fields','2/3 fields']);
});

test('legacy, stale and incomplete reviews stay visible without attempted ranking',async()=>{
  const {api,data}=fixture();
  const stopped=await packIndex(api,()=>false);
  assert.equal(stopped.entries.length,0);
  delete data.agent_analyses[0].body.pdf_review;
  data.agent_analyses[2].is_stale=true;
  const {entries}=await packIndex(api,()=>true);
  assert.ok(entries.every(item=>!item.check));
  assert.match(packTable(entries),/Review only.*Case changed/s);
  data.agent_analyses.shift();
  const next=await packIndex(api,()=>true);
  assert.equal(next.entries[0].check,false);
  assert.match(packTable(next.entries),/Incomplete pair/);
});

test('only complete linked snapshots appear in Saved results, including on-hold pairs',async()=>{
  const {api,data}=fixture();
  const {entries}=await packIndex(api,()=>true);
  const {saved,history}=librarySections(entries);
  assert.deepEqual(saved,[entries[0]]);
  assert.deepEqual(history,[entries[1]]);
  assert.match(packTable(history),/&lt;Case&gt;/);
  assert.doesNotMatch(packTable(saved),/Original review/);
  assert.match(packTable([saved[0],saved[0]]),/Earlier saved run/);
  assert.match(packTable([history[0],history[0]]),/Earlier review/);
  data.agent_analyses[0].nlp_run.first_id='different-analysis';
  assert.equal(librarySections((await packIndex(api,()=>true)).entries).saved.length,0);
  data.agent_analyses.shift();
  const incomplete=librarySections((await packIndex(api,()=>true)).entries);
  assert.equal(incomplete.saved.length,0);
  assert.equal(incomplete.history.length,2);
  assert.deepEqual(librarySections([]),{saved:[],history:[]});
});

// The test fixture has one row in each section. Keep the same controls while
// switching sections, just as the specialist dialog does.
function libraryDialog(){
  function element(dataset={}){
    const children=new Map();
    return {dataset,value:'',setAttribute(name,value){this[name]=value;},
      querySelector(key){
        if(!children.has(key))children.set(key,element());
        return children.get(key);
      }};
  }
  const tabs=['saved','history'].map(section=>({...element({section}),id:'packs-'+section}));
  const filters=['rank','hold'].map(kind=>element({kind}));
  const dialog=element(),row=element();
  dialog.querySelectorAll=key=>key==='[role=tab]'?tabs:filters;
  dialog.querySelector('.nlp-body').querySelectorAll=()=>[row];
  return {dialog,tabs,filters,row,search:dialog.querySelector('input[type=search]'),
    count:dialog.querySelector('[data-pack-count]')};
}

test('the library opens on saved packs, scopes search and outcome counts and defers historical reads',async()=>{
  const {api,data}=fixture();
  const {dialog,tabs,filters,row,search,count}=libraryDialog();
  const requested=[];
  api.readPdfPair=async (id,a,b)=>{
    requested.push(a);
    return {saved:a==='analysis_20',pair:[a,b].map(key=>data.agent_analyses.find(x=>x.id===key)),
      comparison:a==='analysis_20'?{scores:null,winner:null}:{scores:['100','80'],winner:0}};
  };
  await showLibrary(dialog,api,()=>true);
  assert.match(libraryHeader,/role="tab".*Saved results.*role="tab".*History/);
  assert.deepEqual(requested,['analysis_20']);
  assert.equal(tabs[0]['aria-selected'],'true');
  assert.equal(count.textContent,'1 pack · 1 case');
  assert.equal(filters[1].querySelector('span').textContent,1);
  filters[1].onclick();
  assert.equal(filters[1]['aria-pressed'],'true');
  search.value='missing';search.oninput();
  assert.equal(row.hidden,true);
  assert.equal(count.textContent,'0 packs · 0 cases');
  await tabs[1].onclick();
  assert.deepEqual(requested,['analysis_20','analysis_10']);
  assert.equal(search.value,'');
  assert.equal(filters[1]['aria-pressed'],'false');
  assert.equal(count.textContent,'1 review · 1 case');
  assert.equal(tabs[1]['aria-selected'],'true');
  assert.equal(filters[0].querySelector('span').textContent,1);
  await showLibrary(dialog,api,()=>true);
  assert.equal(tabs[0]['aria-selected'],'true');
  assert.equal(requested.at(-1),'analysis_20');
});

test('a late result from Saved results cannot change History',async()=>{
  const {api}=fixture();
  const {dialog,tabs,count}=libraryDialog();
  const started=Promise.withResolvers(),pending=Promise.withResolvers();
  api.readPdfPair=async (id,a)=>{
    if(a==='analysis_20'){started.resolve();return pending.promise;}
    throw Error('Access changed');
  };
  const loading=showLibrary(dialog,api,()=>true);
  await started.promise;
  await tabs[1].onclick();
  pending.reject(Error('Old request'));
  await loading;
  assert.equal(count.textContent,'1 review · 1 case');
  assert.equal(tabs[1]['aria-selected'],'true');
});

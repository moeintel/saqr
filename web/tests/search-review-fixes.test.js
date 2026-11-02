import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {createSavedSearchController,searchDefaults,normalizeSearchQuery,validateRecordTarget,recordTargetFromParams} from '../src/components/saved-search.js';
import {sourceValidityWarning,renderEvidenceSource} from '../src/components/source-inspector.js';
import {workspaceHeading,syncWorkspaceHeader} from '../src/components/workspace-shell.js';
import {escapeHtml} from '../src/comparisons/table.js';
import {date} from '../src/cases/presentation.js';
import {renderTab} from '../src/cases/workspace.js';
import {AGENTS} from '../src/agents/workspace.js';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {renderPortfolioWorkspace} from '../src/portfolio.js';

const normalization=JSON.parse(readFileSync(new URL('../../tests/fixtures/search-normalization.json',import.meta.url)));
const validity=JSON.parse(readFileSync(new URL('../../tests/fixtures/search-validity.json',import.meta.url)));
const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
const loaded={id:'c2',suppliers:[{id:'s2'}],quotations:[],messages:[],evidence:[]};

function navigationHarness(read=async()=>loaded){
  const nodes=new Map();let focused=null;
  const node=id=>{
    if(!nodes.has(id))nodes.set(id,{id,hidden:false,open:false,innerHTML:'',textContent:'',dataset:{},append(child){child.parentElement=this;},setAttribute(){},contains(){return false;},close(){this.open=false;},focus(){focused=id;},querySelector(selector){return selector==='[data-record-unavailable]'?node('unavailable-heading'):selector==='span'?node(id+'-span'):null;}});
    return nodes.get(id);
  };
  const location={href:'http://localhost/?case=c2&supplier=s2&quotation=missing&view=suppliers'};
  const history={state:{},replaceState(_s,_t,url){location.href=new URL(url,location.href).href;},pushState(_s,_t,url){location.href=new URL(url,location.href).href;}};
  const document={getElementById:node,documentElement:{dataset:{}}};
  const context=vm.createContext({document,window:{matchMedia:()=>({matches:false}),scrollTo(){}},history,location,localStorage:{getItem:()=>null},AGENTS,URL,URLSearchParams,createSavedSearchController,searchDefaults,normalizeSearchQuery,validateRecordTarget,recordTargetFromParams,setTimeout,clearTimeout,escape:escapeHtml,workspaceHeading,syncWorkspaceHeader,sourcingDeskHeading:()=>({}),api:{getCase:read,getKnowledge:async()=>({candidates:[]}),listCases:()=>{throw Error('Polling must not replace the unavailable destination');}}});
  vm.runInContext(source+'\nrenderNavigation=()=>{};renderCase=()=>{};renderDesk=()=>{};renderDeskAgent=()=>{};refreshCases=async()=>true;focusAgentWorkspace=()=>{};toast=()=>{};this.h={state,openCaseLocation,poll};',context);
  const h=context.h;h.state.page='case';h.state.current={id:'c1',title:'Previously open case'};
  return {...h,node,location,focus:()=>focused,open:()=>h.openCaseLocation(new URL(location.href).searchParams)};
}

for(const target of ['supplier=missing','supplier=s2&quotation=missing','supplier=s2&message=missing','evidence=missing']) {
  test('missing record history hides the previous case: '+target,async()=>{
    const h=navigationHarness();h.location.href='http://localhost/?case=c2&'+target;
    h.node('evidence-drawer').open=true;
    await h.open();
    assert.equal(h.state.page,'unavailable');assert.equal(h.state.current,null);
    assert.equal(h.node('case-workspace').hidden,true);assert.equal(h.node('secondary-workspace').hidden,false);
    assert.equal(h.node('evidence-drawer').open,false);assert.equal(h.focus(),'unavailable-heading');
    assert.match(h.node('secondary-workspace').innerHTML,/No replacement record was selected/);
    assert.equal(h.node('workspace-title').textContent,'Record unavailable');
    assert.ok(h.location.href.includes('case=c2'),'Failed URL remains explicit and reloadable');
    await h.poll();
  });
}

for(const capability of ['brief','research','qualification','comparison','outreach']) {
  for(const parameter of ['view','tab']) {
    test(`specialist reload/history keeps ${capability} with a selected supplier via ${parameter}`,async()=>{
      const h=navigationHarness();h.location.href=`http://localhost/?case=c2&${parameter}=agent-${capability}&supplier=s2`;
      await h.open();
      assert.equal(h.state.page,'case',h.node('secondary-workspace').innerHTML);
      assert.equal(h.state.tab,`agent-${capability}`);
      assert.equal(h.state.supplier,'s2');
      assert.equal(h.state.recordTarget,null);
      assert.equal(h.state.current.id,'c2');
      assert.equal(new URL(h.location.href).searchParams.get('view'),`agent-${capability}`);
    });
  }
}

for(const [view,tab] of [['desk','desk'],['decision','decision'],['evidence','evidence'],['comparison','decision'],['knowledge','evidence'],['requirements','desk']]) {
  for(const parameter of ['view','tab']) {
    test(`explicit case view ${view} survives reload/history with supplier context via ${parameter}`,async()=>{
      const h=navigationHarness();h.location.href=`http://localhost/?case=c2&${parameter}=${view}&supplier=s2`;
      await h.open();
      assert.equal(h.state.page,'case',h.node('secondary-workspace').innerHTML);
      assert.equal(h.state.tab,tab);assert.equal(h.state.supplier,'s2');
      assert.equal(h.state.recordTarget,null);
    });
  }
}

for(const view of [null,'suppliers','conversations']) {
  test('supplier record links keep their destination: '+view,async()=>{
    const h=navigationHarness();h.location.href='http://localhost/?case=c2&supplier=s2'+(view?'&view='+view:'');
    await h.open();
    assert.equal(h.state.page,'case');assert.equal(h.state.tab,'suppliers');
    assert.equal(h.state.supplier,'s2');assert.equal(h.state.recordTarget.kind,'supplier');
  });
}

test('a specialist URL still rejects a supplier outside the current case',async()=>{
  const h=navigationHarness();h.location.href='http://localhost/?case=c2&view=agent-qualification&supplier=missing';
  await h.open();
  assert.equal(h.state.page,'unavailable');assert.equal(h.state.current,null);
});

for(const target of ['quotation=missing','message=missing']) {
  test('an explicit record target remains validated beside a specialist URL: '+target,async()=>{
    const h=navigationHarness();h.location.href='http://localhost/?case=c2&view=agent-comparison&supplier=s2&'+target;
    await h.open();
    assert.equal(h.state.page,'unavailable');assert.equal(h.state.current,null);
  });
}

test('conflicting target parsing stays inside the navigation error boundary',async()=>{
  const h=navigationHarness();h.location.href='http://localhost/?case=c2&evidence=e2&quotation=q2';
  await assert.doesNotReject(h.open());
  assert.equal(h.state.current,null);assert.equal(h.state.page,'unavailable');
  assert.match(h.node('secondary-workspace').innerHTML,/conflicting targets/);
});
for(const message of ['Case not found','Permission denied','Saved-record server unavailable']) {
  test('missing, revoked or failed destination has a bounded state: '+message,async()=>{
    const h=navigationHarness(async()=>{throw Error(message)});
    await h.open();assert.equal(h.state.current,null);assert.equal(h.state.page,'unavailable');
    assert.ok(h.node('secondary-workspace').innerHTML.includes(message));
  });
}

test('late destination failure cannot hide a newer view',async()=>{
  let reject;const h=navigationHarness(()=>new Promise((_r,no)=>{reject=no}));const work=h.open();
  h.state.openEpoch++;h.state.page='cases';h.state.current=null;h.location.href='http://localhost/?view=cases';
  reject(Error('Old failure'));await work;assert.equal(h.state.page,'cases');
  assert.doesNotMatch(h.node('secondary-workspace').innerHTML,/Requested record is unavailable/);
});
test('edits started during a failing history load survive with the old case URL restored',async()=>{
  let reject;const h=navigationHarness(()=>new Promise((_r,no)=>{reject=no}));const work=h.open();
  h.state.editEpoch++;h.state.dirty=true;reject(Error('Old failure'));await work;
  assert.equal(h.state.current.id,'c1');assert.equal(h.state.dirty,true);assert.equal(h.state.page,'case');
  assert.equal(new URL(h.location.href).searchParams.get('case'),'c1');
});
test('edits started during a successful history load also restore the old URL',async()=>{
  let resolve;const h=navigationHarness(()=>new Promise(done=>{resolve=done}));const work=h.open();
  h.state.editEpoch++;h.state.dirty=true;resolve(loaded);await work;
  assert.equal(h.state.current.id,'c1');assert.equal(h.state.dirty,true);
  assert.equal(new URL(h.location.href).searchParams.get('case'),'c1');
});
test('boot and Back/Forward both use the guarded destination loader',()=>{
  assert.match(source,/else if \(id\) openCaseLocation\(params\)/);
  assert.match(source,/else if \(id\) await openCaseLocation\(params\)/);
});
test('all shared edge-whitespace samples normalize identically and preserve internal characters',()=>{
  for(const cp of normalization.edge_codepoints){const edge=String.fromCodePoint(cp);assert.equal(normalizeSearchQuery(edge+'Café'+edge),'Café');}
  for(const sample of normalization.cases)assert.equal(normalizeSearchQuery(sample.input),sample.expected);
});
test('pasted NEXT LINE and BOM queries accept canonical server replies',async()=>{
  for(const edge of ['\u0085','\ufeff']) {
    let submitted;const c=createSavedSearchController({read:async(query)=>{submitted=query;return{query:'chairs',scope:searchDefaults(),groups:['cases','suppliers','quotations','knowledge'].map(kind=>({kind,items:[],total:0,next_cursor:null,snapshot_key:kind}))};}});
    await c.change(edge+'chairs'+edge,searchDefaults(),{immediate:true});
    assert.equal(submitted,'chairs');assert.equal(c.state.status,'empty');assert.equal(c.state.error,null);
  }
});
test('source inspector follows the same UTC instant, boundary and unknown rules as search',()=>{
  for(const sample of validity.cases){const warning=sourceValidityWarning(sample.value,Date.parse(validity.at_time));
    if(sample.state==='expired')assert.match(warning,/expired/);
    else if(sample.state==='unknown')assert.match(warning,/recheck required/);
    else assert.equal(warning,null);
  }
  const source=renderEvidenceSource({claim_key:'capability',value:'Recorded',source_label:'Original',version:1,passage:'Exact passage',valid_until:null},{});
  assert.match(source,/No expiry supplied; recheck required/);
});

test('whitespace-only queries keep the normal overview visible on every mount',()=>{
  for(const codepoint of normalization.edge_codepoints){
    const state={query:String.fromCodePoint(codepoint),scope:searchDefaults(),status:'idle',groups:[]};
    assert.match(renderSourcingDesk([],{searchState:state}),/data-search-active="false"/);
    for(const page of ['cases','suppliers','quotations','knowledge']){
      const html=renderPortfolioWorkspace(page,{}, {searchState:state,supplierView:'cases'});
      assert.match(html,/data-search-active="false"/);assert.match(html,/data-search-workspace hidden/);
    }
  }
});

test('unreadable legacy validity stays inspectable and UTC legacy display matches its warning',()=>{
  const base={claim_key:'capability',value:'Recorded',source_label:'Original',version:1,passage:'Exact passage'};
  for(const valid_until of ['not-a-date','2026-02-30']){
    const html=renderEvidenceSource({...base,valid_until},{});
    assert.match(html,/Unrecognized date:/);assert.match(html,/Validity could not be read/);assert.match(html,/Exact passage/);
  }
  const html=renderEvidenceSource({...base,valid_until:'2026-10-16T10:00:00'},{});
  assert.ok(html.includes(date(new Date('2026-10-16T10:00:00Z'))));
});

test('evidence register remains renderable before opening a legacy malformed source',()=>{
  const item={id:'e1',claim_key:'capability',value:'Recorded',source_label:'Original',version:1,passage:'Exact passage',evidence_status:'supported',valid_until:'not-a-date'};
  const html=renderTab({id:'c1',title:'Saved case',suppliers:[],evidence:[item],messages:[],quotations:[],drafts:[],conditions:[],questions:[]},'evidence',null);
  assert.match(html,/Validity could not be read; recheck required/);assert.match(html,/data-evidence="e1"/);
});

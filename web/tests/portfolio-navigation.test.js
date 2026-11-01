import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const slice=(start,end)=>app.slice(app.indexOf(start),app.indexOf(end));
const functions=slice('function updateUrl(', 'function openDesk(')+
  slice('async function expandPortfolioRecord(', 'async function openPortfolioTools(')+
  slice('async function openPortfolio(', 'async function openSettings(')+
  slice('async function poll(', 'async function boot(');
const item=(id='record-one')=>({id,case_id:'native-case',title:'Saved record'});

function harness({page='cases',can=true,getCase=async id=>({id}),load}={}){
  const state={page,openEpoch:1,editEpoch:0,dirty:false,busy:false,session:{authenticated:true},nextPollAt:0,current:null,portfolioExpanded:null,portfolioRecordId:'',
    portfolioData:{items:[item()],next_cursor:null},portfolioSummary:{items:[]},portfolioCategory:'',
    portfolioDataClass:'recorded',portfolioRegion:'',portfolioStage:'',portfolioState:'',deskRegion:'all',supplierView:'cases',directory:{dataClass:'recorded'}};
  const historyCalls=[],reads=[],pages=[],focus=[];
  const search={state:{query:''},active(){return Boolean(this.state.query);},async submit(){}};
  const nodes=new Map(),node=id=>{
    if(!nodes.has(id)){const copy={textContent:''};nodes.set(id,{innerHTML:'',hidden:true,copy,focus(){focus.push(id);},scrollIntoView(){},querySelector(){return id==='refresh-notice'?copy:null;}});}
    return nodes.get(id);
  };
  const context={state,URLSearchParams,navigationIndex:0,history:{state:{},pushState(s,t,url){historyCalls.push(['push',url]);},replaceState(s,t,url){historyCalls.push(['replace',url]);}},
    PORTFOLIO_PAGES:new Set(['cases','suppliers','quotations','knowledge']),inlinePortfolioCase:()=>false,
    canNavigate:()=>can,renderPortfolioPage(){},showPage:page=>state.page=page,$:node,window:{scrollTo(){}},toast(){},
    normalizeSearchQuery:value=>String(value||'').trim(),getSavedSearch:()=>search,
    sharedSearchVisible:()=>context.PORTFOLIO_PAGES.has(state.page)&&!(state.page==='suppliers'&&state.supplierView!=='cases'),
    searchScope:()=>({data_class:state.portfolioDataClass,region:state.portfolioRegion,stage:state.portfolioStage,state:state.portfolioState}),
    restoreSearch:query=>search.state.query=query,directoryDefaults:()=>({dataClass:'recorded'}),document:{hidden:false},workspaceAi:null,pollInFlight:false,portfolioRequests:0,refreshCurrent:async()=>{},
    api:{categories:async()=>[],getCase:async id=>{reads.push(id);return getCase(id);}},
    refreshPortfolio:async options=>{pages.push(options);if(load)await load(state,options);else state.portfolioData={items:[item()],next_cursor:null};}};
  vm.runInNewContext(functions+'this.h={updateUrl,expandPortfolioRecord,restorePortfolioRecord,refreshSavedState,openPortfolio,poll};',context);
  return {state,historyCalls,reads,pages,focus,search,node,...context.h};
}

test('each portfolio row pushes its exact selected record and retains current filters',async()=>{
  for(const page of ['cases','suppliers','quotations','knowledge']){
    const h=harness({page});Object.assign(h.state,{portfolioDataClass:'fixture',portfolioRegion:'Dubai',portfolioStage:'research',portfolioState:'waiting',portfolioCategory:'cat-one'});
    await h.expandPortfolioRecord('record-one');
    assert.equal(h.historyCalls.length,1);assert.equal(h.historyCalls[0][0],'push');
    const params=new URLSearchParams(h.historyCalls[0][1]);
    assert.equal(params.get('view'),page);assert.equal(params.get('record'),'record-one');
    for(const [key,value] of Object.entries({data_class:'fixture',region:'Dubai',stage:'research',state:'waiting',category_id:'cat-one'}))assert.equal(params.get(key),value);
    if(page==='suppliers')assert.equal(params.get('supplier_view'),'cases');
    assert.deepEqual(h.reads,['native-case']);
  }
});

test('refresh and history restoration replace their entry without adding another Back step',async()=>{
  for(const page of ['cases','suppliers','quotations','knowledge']){
    const h=harness({page});await h.openPortfolio(page,false,{recordId:'record-one',supplierView:'cases',categoryId:'cat-one',region:'Dubai',stage:'brief',state:'waiting',dataClass:'fixture',mapRegion:'Abu Dhabi'});
    assert.equal(h.state.portfolioExpanded.id,'record-one');assert.equal(h.state.portfolioExpanded.caseData.id,'native-case');
    assert.ok(h.historyCalls.every(([mode])=>mode==='replace'));
    const params=new URLSearchParams(h.historyCalls.at(-1)[1]);assert.equal(params.get('record'),'record-one');assert.equal(params.get('region'),'Dubai');assert.equal(params.get('category_id'),'cat-one');
    assert.equal(h.focus.at(-1),'portfolio-record-heading');
  }
  assert.equal((app.match(/recordId:params.get\('record'\)\|\|''/g)||[]).length,3);
});

test('an exact selected record on a later native page is restored through existing paging',async()=>{
  let count=0;const h=harness({load:async(state,options)=>{
    count++;state.portfolioData=count===1?{items:[item('other')],next_cursor:'page-two'}:{items:[item('other'),item()],next_cursor:null};
  }});
  await h.openPortfolio('cases',false,{recordId:'record-one'});
  assert.equal(h.pages.length,2);assert.equal(h.pages[1].append,true);assert.equal(h.state.portfolioExpanded.id,'record-one');
});

test('automatic restoration stops after five additional pages and keeps a visible exact pending selection',async()=>{
  let count=0;const h=harness({load:async state=>{state.portfolioData={items:[item('other')],next_cursor:'cursor-'+(++count)};}});
  await h.openPortfolio('cases',false,{recordId:'record-one'});
  assert.equal(h.pages.length,6);assert.equal(h.state.portfolioRecordId,'record-one');assert.equal(h.state.portfolioExpanded,null);
  assert.match(h.state.portfolioPageNotice,/selected record is not in the loaded results/);assert.match(h.state.portfolioPageNotice,/Load more/);
  assert.equal(new URLSearchParams(h.historyCalls.at(-1)[1]).get('record'),'record-one');assert.deepEqual(h.reads,[]);
});

test('repeated cursors and missing records do not cause an unlimited fetch or fabricated selection',async()=>{
  const h=harness({load:async state=>{state.portfolioData={items:[item('other')],next_cursor:'same-cursor'};}});
  await h.openPortfolio('cases',false,{recordId:'missing'});
  assert.equal(h.pages.length,2);assert.equal(h.state.portfolioExpanded,null);assert.deepEqual(h.reads,[]);assert.match(h.state.portfolioPageNotice,/selected record/);
});

test('native Load more can finish the retained selection without another automatic page walk',async()=>{
  const h=harness();h.state.portfolioRecordId='record-one';h.state.portfolioData={items:[item()],next_cursor:'next'};
  await h.restorePortfolioRecord('record-one',{maxPages:0});assert.equal(h.pages.length,0);assert.equal(h.state.portfolioExpanded.id,'record-one');assert.ok(h.historyCalls.every(([mode])=>mode==='replace'));
});

test('declined navigation, editing and active search retain their custody without record reads',async()=>{
  const blocked=harness({can:false});blocked.state.dirty=true;await blocked.expandPortfolioRecord('record-one');assert.deepEqual(blocked.reads,[]);assert.equal(blocked.state.portfolioRecordId,'');assert.equal(blocked.state.dirty,true);
  for(const reason of ['editing','search']){
    const h=harness();h.state.portfolioRecordId='record-one';if(reason==='editing')h.state.dirty=true;else h.search.state.query='Retain my query';
    await h.restorePortfolioRecord('record-one');assert.deepEqual(h.reads,[]);assert.equal(h.pages.length,0);assert.equal(h.state.portfolioRecordId,'record-one');
  }
});

test('a late restore page cannot overwrite a newly selected destination or newly started edit',async()=>{
  for(const changed of ['navigation','edit']){
    let release;const h=harness({load:async()=>new Promise(resolve=>release=resolve)});
    h.state.portfolioRecordId='record-one';h.state.portfolioData={items:[],next_cursor:'next'};
    const pending=h.restorePortfolioRecord('record-one');
    if(changed==='navigation'){h.state.openEpoch++;h.state.portfolioRecordId='different';}else{h.state.editEpoch++;h.state.dirty=true;}
    release();await pending;assert.equal(h.state.portfolioExpanded,null);assert.deepEqual(h.reads,[]);assert.equal(h.state.portfolioPageNotice,undefined);
  }
});

test('a failed native restoration page retains the request and the exact native error state',async()=>{
  const h=harness({load:async state=>{state.portfolioError='Access changed';throw Error('Access changed');}});
  h.state.portfolioRecordId='record-one';h.state.portfolioData={items:[],next_cursor:'next'};
  await h.restorePortfolioRecord('record-one');assert.equal(h.state.portfolioRecordId,'record-one');assert.equal(h.state.portfolioError,'Access changed');assert.deepEqual(h.reads,[]);
});

test('automatic polls preserve a selected later-page record and show an honest update hold without rereading',async()=>{
  for(const error of [null,'Case access needs review','pending']){
    const h=harness();h.state.portfolioRecordId='record-one';h.state.portfolioExpanded=error==='pending'?null:{id:'record-one',caseData:{id:'native-case'},error};
    h.state.portfolioData={items:[item('first-page'),item()],next_cursor:'later'};
    await h.poll();await h.poll();
    assert.equal(h.pages.length,0);assert.deepEqual(h.reads,[]);assert.equal(h.state.portfolioRecordId,'record-one');assert.equal(h.state.portfolioExpanded?.id,error==='pending'?undefined:'record-one');assert.equal(h.state.portfolioData.items.length,2);
    assert.equal(h.node('refresh-notice').hidden,false);assert.match(h.node('refresh-notice').copy.textContent,/Automatic updates are paused/);
  }
});

test('explicit saved-state refresh rechecks the list and case and restores the selected record without a new history step',async()=>{
  const h=harness();h.state.portfolioRecordId='record-one';h.state.portfolioExpanded={id:'record-one',error:'Earlier read failed'};
  h.node('refresh-notice').hidden=false;await h.refreshSavedState();
  assert.equal(h.pages.length,1);assert.equal(h.pages[0].preserve,false);assert.deepEqual(h.reads,['native-case']);assert.equal(h.state.portfolioExpanded.caseData.id,'native-case');
  assert.equal(h.node('refresh-notice').hidden,true);assert.ok(h.historyCalls.every(([mode])=>mode==='replace'));
});

import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {renderPortfolioWorkspace} from '../src/portfolio.js';
import {directoryDefaults} from '../src/directory.js';
const application=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const refresh=application.slice(application.indexOf('async function refreshPortfolio('),application.indexOf('async function expandPortfolioRecord('));
function refreshHarness(){
 const state={page:'suppliers',supplierView:'directory',directory:{...directoryDefaults(),dataClass:'recorded'},portfolioDataClass:'fixture',openEpoch:1};
 let reads=0;const context={state,inlinePortfolioCase:()=>false,PORTFOLIO_PAGES:new Set(['suppliers','knowledge','cases']),loadDirectory:async options=>{reads++;return options;},getSavedSearch:()=>{throw Error('Directory must not read saved-case search');}};
 vm.runInNewContext(refresh+'this.refresh=refreshPortfolio;',context);return {state,refresh:context.refresh,reads:()=>reads};
}
test('opening and polling Directory read only its own native directory path',async()=>{
 const h=refreshHarness();await h.refresh({preserve:false});assert.equal(h.reads(),1);assert.equal(h.state.directory.dataClass,'recorded');
 h.state.dirty=true;await h.refresh();assert.equal(h.reads(),1);
 h.state.dirty=false;h.state.directory.busy=true;await h.refresh();assert.equal(h.reads(),1);
});
test('Suppliers defaults to Directory; only explicit Used in cases renders case counts and toolbar',()=>{
 const directory=renderPortfolioWorkspace('suppliers',{data:{total:0,items:[],counts:{supplier_records:0}}});
 assert.match(directory,/data-supplier-view="directory" aria-current="page"/);assert.match(directory,/supplier-directory-query/);
 assert.doesNotMatch(directory,/0 suppliers in this view|No recorded suppliers|portfolio-search-input|portfolio-filters/);
 const used=renderPortfolioWorkspace('suppliers',{data:{total:0,items:[]}},{supplierView:'cases'});
 assert.match(used,/No suppliers linked to your cases/);assert.match(used,/portfolio-search-input/);assert.doesNotMatch(used,/supplier-directory-query/);
});
test('switching supplier views rejects late reads and retains the private directory independently',async()=>{
 const dir={...directoryDefaults(),query:'saved',dataClass:'recorded'};const state={page:'suppliers',supplierView:'cases',openEpoch:5,supplierDirectory:dir,directory:{kind:'Contacts',dataClass:'fixture'},portfolioDataClass:'fixture'};
 let renders=0,reads=0,allowed=true;const code=application.slice(application.indexOf('async function switchSupplierView('),application.indexOf('async function directoryClick('));
 const context={state,canNavigate:()=>allowed,inlinePortfolioCase:()=>false,renderPortfolioPage:()=>renders++,updateUrl:()=>{},refreshPortfolio:async()=>reads++,directoryDefaults};
 vm.runInNewContext(code+'this.switch=switchSupplierView;',context);await context.switch('directory');
 assert.equal(state.openEpoch,6);assert.equal(state.directory,dir);assert.equal(state.directory.query,'saved');assert.equal(state.directory.dataClass,'recorded');assert.equal(reads,1);
 allowed=false;await context.switch('cases');assert.equal(state.supplierView,'directory');assert.equal(reads,1);assert.equal(renders,1);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderDirectory,renderSupplierDirectory,directoryDefaults,directoryPayload} from '../src/directory.js';
const template=JSON.parse(readFileSync(new URL('../../config/internal-directory-template.json',import.meta.url)));
const principal={id:'owner',roles:['buyer']};
test('all 157 template fields use unchanged names and keyboard help',()=>{
 let count=0;
 for(const sheet of template.sheets){
  const html=renderDirectory({...directoryDefaults(),loaded:true,template,kind:sheet.name,editing:{}},{principal});
  for(const f of sheet.fields){assert.ok(html.includes(`data-directory-field="${f.name.replaceAll('&','&amp;')}"`),f.name);count++;}
  assert.match(html,/role="tooltip"/);assert.match(html,/Save record/);
 }
 assert.equal(count,157);
});
test('prices stay exact strings and edited references discard stale bindings',()=>{
 const inputs=[{dataset:{directoryField:'Unit Price'},value:'123.000000000000001'}, {dataset:{directoryField:'Evidence ID'},value:'NEW-EV'}, {dataset:{directoryField:'Valid Until'},value:''}];
 const meta={directory_principals:{value:'owner; reader'},directory_case:{value:''},directory_evidence:{value:''},directory_quotation:{value:'quote-1'}};
 const body=directoryPayload({querySelectorAll:()=>inputs,elements:{namedItem:n=>meta[n]}},{version:4,references:{'Evidence ID':'canonical-old'},fields:{'Evidence ID':'OLD-EV'}},'Offers','fixture');
 assert.equal(body.fields['Unit Price'],'123.000000000000001');assert.equal(body.fields['Valid Until'],null);
 assert.deepEqual(body.references,{});assert.equal(body.data_label,'development_fixture');assert.equal(body.expected_version,4);
});
test('readers inspect without edit controls; fixture state and escaping remain visible',()=>{
 const html=renderDirectory({...directoryDefaults(),loaded:true,template,items:[{id:'x',kind:'Suppliers',reference:'S1',version:1,owner_id:'owner',access_scope:'Restricted',unresolved:[],fields:{'Supplier Name':'<img src=x onerror=alert(1)>'}}]},{principal:{id:'reader',roles:['researcher']},dataClass:'fixture'});
 assert.match(html,/FICTIONAL FIXTURES/);assert.match(html,/&lt;img/);assert.ok(!html.includes('data-directory-action="edit"'));assert.ok(!html.includes('data-directory-action="new"'));
});

import vm from 'node:vm';
const application=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const directoryActions=application.slice(application.indexOf('function directoryContextCurrent('),application.indexOf('function renderPortfolioPage()'));
function actionHarness(api){
 let renders=0;
 const d={...directoryDefaults(),template:{sheets:[]},dataClass:'recorded'};
 const state={directory:d,page:'suppliers',openEpoch:1,portfolioDataClass:'recorded',dirty:false};
 const context={state,api,$:()=>null,inlinePortfolioCase:()=>false,canNavigate:()=>true,portfolioContentFingerprint:JSON.stringify,renderPortfolioPage:()=>renders++,directoryPayload:()=>({kind:'Suppliers'})};
 vm.runInNewContext(directoryActions+'this.load=loadDirectory;this.click=directoryClick;this.submit=directorySubmit;',context);
 return {state,d,load:context.load,click:context.click,submit:context.submit,renders:()=>renders};
}
test('late directory reads cannot mix record types or overwrite a newer selection',async()=>{
 let release;
 const h=actionHarness({directoryRecords:params=>params.kind==='Suppliers'?new Promise(r=>release=r):Promise.resolve({items:[{id:'K'}]}),
 directoryRecord:id=>id==='old'?new Promise(r=>release=r):Promise.resolve({id})});
 const old=h.load();h.d.kind='Knowledge';await h.load();release({items:[{id:'S'}]});await old;
 assert.equal(h.d.items[0].id,'K');
 const first=h.click({dataset:{directoryAction:'inspect',id:'old'}});await h.click({dataset:{directoryAction:'inspect',id:'new'}});release({id:'old'});await first;
 assert.equal(h.d.selected.id,'new');
});
test('navigation and fixture changes fence earlier replies; failed reads clear cached private detail',async()=>{
 let release;const h=actionHarness({directoryRecords:()=>new Promise(r=>release=r)});
 const pending=h.load();h.state.directory={...directoryDefaults()};h.state.portfolioDataClass='fixture';h.state.openEpoch++;release({items:[{id:'real'}]});await pending;
 assert.equal(h.state.directory.items.length,0);assert.equal(h.renders(),1);
 const denied=actionHarness({directoryRecords:()=>Promise.reject(Error('Access changed'))});denied.d.items=[{id:'private'}];denied.d.selected={id:'private'};denied.d.history=[{}];
 await denied.load();assert.equal(denied.d.items.length,0);assert.equal(denied.d.selected,null);assert.equal(denied.d.history,null);
});
test('directory writes serialize and late reads cannot unlock an active write',async()=>{
 let readRelease,writeRelease,calls=0;
 const h=actionHarness({directoryRecord:()=>new Promise(r=>readRelease=r),saveDirectory:()=>{calls++;return new Promise(r=>writeRelease=r);},directoryRecords:()=>Promise.resolve({items:[]})});
 const read=h.click({dataset:{directoryAction:'inspect',id:'old'}});
 const form={matches:q=>q==='[data-directory-form]'};
 const write=h.submit(form);assert.equal(h.d.busy,true);
 readRelease({id:'old'});await read;assert.equal(h.d.busy,true);
 await h.submit(form);assert.equal(calls,1);
 writeRelease({id:'saved',unresolved:[]});await write;assert.equal(h.d.busy,false);assert.equal(h.state.dirty,false);
});
test('superseded knowledge stays inspectable with an explicit research exclusion',()=>{
 const r={id:'old',fields:{Title:'Previous lesson'},kind:'Knowledge',reference:'K1',version:1,owner_id:'owner',access_scope:'Restricted',superseded:true,unresolved:[]};
 const html=renderDirectory({...directoryDefaults(),template,loaded:true,items:[r],selected:r},{principal});
 assert.match(html,/Superseded for research/);assert.match(html,/archiving its replacement does not restore it/);
});

test('an unspecified access scope remains visibly pending even without a broken reference',()=>{
 const r={id:'draft',fields:{Title:'Unshared draft'},kind:'Knowledge',reference:'K1',version:1,owner_id:'owner',access_scope:'Unspecified',permission_resolved:false,unresolved:[]};
 const html=renderDirectory({...directoryDefaults(),template,loaded:true,items:[r]},{principal});
 assert.match(html,/Unspecified · Needs reference\/access review/);
});

const supplierRow={id:'native-example',reference:'EX-001',owner_id:'owner',access_scope:'Restricted',private_to_you:true,kind:'Suppliers',version:1,unresolved:[],fields:{'Supplier Name':'Example Events','Supplier ID':'EX-001','Relationship Status':'Needs review','City':'Dubai','Notes':JSON.stringify({review_items:['Phone missing','<img src=x onerror=alert(1)>']})}};
function supplierState(changes={}){return {...directoryDefaults(),loaded:true,template,items:[supplierRow],total:1,summary:{total_suppliers:61,needs_review:53,private_to_you:true},...changes};}
test('directory-first view shows native totals, one search and saved labels without case zero counts',()=>{
 const html=renderSupplierDirectory(supplierState(),{principal});
 assert.match(html,/Saved suppliers<\/dt><dd>61<\/dd>/);assert.match(html,/aria-label="Needs review: 53">53</);assert.match(html,/Private to you/);
 assert.match(html,/1–1 of 1/);assert.match(html,/Needs review/);
 assert.equal((html.match(/id="supplier-directory-query"/g)||[]).length,1);
 assert.match(html,/<header class="centre-banner"[^>]*>[\s\S]*?<form id="supplier-directory-filter"[^>]*data-directory-filter[\s\S]*?id="supplier-directory-query"[\s\S]*?<\/form>\s*<dl class="centre-metrics"/);
 assert.match(html,/<select form="supplier-directory-filter" name="review"/);
 assert.match(html,/<select form="supplier-directory-filter" name="page_size"/);
 assert.doesNotMatch(html,/Supplier records|Current quotations|NEEDS BUYER|616/);
 const missing={...supplierRow,fields:{'Supplier Name':'Unknown review'}};
 assert.match(renderSupplierDirectory(supplierState({items:[missing]}),{principal}),/data-needs-review="false">Not recorded/);
});
test('loading, denied, no-suppliers and no-matches are distinct; stale counts and private details do not render',()=>{
 const loading=renderSupplierDirectory(supplierState({loaded:false,loading:true}),{principal});
 assert.match(loading,/Loading suppliers/);assert.doesNotMatch(loading,/Saved suppliers<\/dt><dd>61|Example Events|No saved suppliers/);
 const failed=renderSupplierDirectory(supplierState({error:'Access changed',selected:supplierRow}),{principal});
 assert.match(failed,/role="alert"/);assert.match(failed,/Retry/);assert.doesNotMatch(failed,/Saved suppliers<\/dt><dd>61|Needs review: 53|Example Events/);
 assert.match(renderSupplierDirectory(supplierState({total:0,items:[],query:'no match'}),{principal}),/No suppliers match this search/);
 assert.match(renderSupplierDirectory(supplierState({total:0,items:[],summary:{total_suppliers:0,needs_review:0,private_to_you:false}}),{principal}),/No saved suppliers yet/);
});
test('supplier details retain all fields, escape import notes, and never treat city as service proof',()=>{
 const html=renderSupplierDirectory(supplierState({selected:supplierRow}),{principal});
 for(const field of Object.keys(supplierRow.fields))assert.ok(html.includes(field));
 assert.match(html,/Phone missing/);assert.match(html,/&lt;img/);assert.doesNotMatch(html,/<img/);assert.match(html,/name="identity_reviewed" required/);
 assert.match(html,/City · saved address/);assert.match(html,/not service-area proof/);
 assert.match(html,/Qualification remains a separate case decision/);assert.match(html,/Source and all saved fields/);
 const reader=renderSupplierDirectory(supplierState({selected:supplierRow}),{principal:{id:'reader',roles:['researcher']}});
 assert.doesNotMatch(reader,/Edit saved record|data-directory-action="archive"|Add supplier/);
});
test('failed directory reads erase the summary as well as rows and deep selection',async()=>{
 const h=actionHarness({directoryRecords:()=>Promise.reject(Error('Denied'))});
 Object.assign(h.d,supplierState({selected:supplierRow}));await h.load({preserve:true});
 assert.equal(h.d.summary,null);assert.equal(h.d.total,null);assert.equal(h.d.selected,null);assert.equal(h.d.items.length,0);assert.equal(h.d.loading,false);
});
test('directory requests retain their own data class and use the server review filter',async()=>{
 let params;const h=actionHarness({directoryRecords:p=>{params=p;return Promise.resolve({items:[],total:0,summary:{total_suppliers:0,needs_review:0}});}});
 h.state.portfolioDataClass='fixture';h.d.dataClass='recorded';h.d.review='needs_review';await h.load();
 assert.equal(params.data_class,'recorded');assert.equal(params.review,'needs_review');assert.equal(params.limit,50);
});
test('clear resets search, review and pagination; a removed final page returns to page one',async()=>{
 const calls=[];const h=actionHarness({directoryRecords:p=>{calls.push({...p});return Promise.resolve({items:[],total:0,summary:{total_suppliers:0,needs_review:0}});}});
 Object.assign(h.d,{offset:50,query:'old',review:'needs_review'});await h.click({dataset:{directoryAction:'clear'}});
 assert.equal(calls[0].offset,0);assert.equal(calls[0].q,'');assert.equal(calls[0].review,'all');
 h.d.offset=50;await h.load();assert.equal(calls.at(-1).offset,0);assert.equal(h.d.offset,0);
});

test('opening a supplier during a background read cannot strand loading or restore the old list',async()=>{
 let release;const h=actionHarness({directoryRecords:()=>new Promise(r=>release=r),directoryRecord:()=>Promise.resolve({...supplierRow})});
 Object.assign(h.d,supplierState());const background=h.load({preserve:true});assert.equal(h.d.loading,true);
 await h.click({dataset:{directoryAction:'inspect',id:supplierRow.id}});assert.equal(h.d.selected.id,supplierRow.id);assert.equal(h.d.loading,false);
 release({items:[{id:'old-hidden'}],total:1});await background;
 assert.equal(h.d.selected.id,supplierRow.id);assert.equal(h.d.loading,false);assert.equal(h.d.items[0].id,supplierRow.id);
});
test('denied supplier detail reads remove stale private list counts as well as details',async()=>{
 const h=actionHarness({directoryRecord:()=>Promise.reject(Error('Access changed'))});Object.assign(h.d,supplierState({selected:supplierRow}));
 await h.click({dataset:{directoryAction:'inspect',id:supplierRow.id}});
 assert.equal(h.d.items.length,0);assert.equal(h.d.summary,null);assert.equal(h.d.total,null);assert.equal(h.d.loaded,false);assert.equal(h.d.loading,false);
});

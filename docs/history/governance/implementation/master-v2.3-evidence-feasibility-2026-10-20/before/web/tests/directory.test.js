import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderDirectory,directoryDefaults,directoryPayload} from '../src/directory.js';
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
 const context={state,api,$:()=>null,inlinePortfolioCase:()=>false,renderPortfolioPage:()=>renders++,directoryPayload:()=>({kind:'Suppliers'})};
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
 assert.equal(h.state.directory.items.length,0);assert.equal(h.renders(),0);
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

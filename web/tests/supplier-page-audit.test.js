import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {directoryDefaults,renderSupplierDirectory} from '../src/directory.js';
import {normalizeSearchQuery} from '../src/components/saved-search.js';
const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const navigationCode=app.slice(app.indexOf('function canNavigate('),app.indexOf('function applyMotionPreference('));
function navigation(){
 const draft={id:'draft',fields:{'Supplier Name':'Retain unsaved wording'}};
 const state={busy:false,dirty:true,directory:{editing:draft,busy:false}};
 let allowed=false,settingsAllowed=true,confirmations=0;const settings={open:false};
 const context={state,$:id=>id==='settings-dialog'?settings:{open:false},toast:()=>{},closeSettingsDialog:()=>settingsAllowed,closeBadgePopout:()=>true,window:{confirm:()=>{confirmations++;return allowed;}}};
 vm.runInNewContext(navigationCode+'this.navigate=canNavigate;',context);
 return {state,draft,settings,navigate:context.navigate,allow:v=>{allowed=v;},settingsAllow:v=>{settingsAllowed=v;},confirmations:()=>confirmations};
}
test('declining leave retains the directory draft; accepted leave really discards it',()=>{
 const h=navigation();assert.equal(h.navigate(),false);assert.equal(h.state.directory.editing,h.draft);assert.equal(h.state.dirty,true);
 h.allow(true);assert.equal(h.navigate(),true);assert.equal(h.state.directory.editing,null);assert.equal(h.state.dirty,false);
});
test('a later rejected Settings guard cannot discard an accepted supplier draft prematurely',()=>{
 const h=navigation();h.allow(true);h.settings.open=true;h.settingsAllow(false);
 assert.equal(h.navigate(),false);assert.equal(h.state.directory.editing,h.draft);assert.equal(h.state.dirty,true);
});
test('pending directory writes block navigation before asking to discard edits',()=>{
 const h=navigation();h.allow(true);h.state.directory.busy=true;
 assert.equal(h.navigate(),false);assert.equal(h.confirmations(),0);assert.equal(h.state.directory.editing,h.draft);
});
const openCode=app.slice(app.indexOf('async function openPortfolio('),app.indexOf('async function openSettings('));
async function open(options){
 const state={openEpoch:1,page:'cases',directory:directoryDefaults(),portfolioDataClass:'recorded'};let categories=0,reads=0;
 const node={innerHTML:'',querySelector:()=>null,focus:()=>{}};
 const context={state,PORTFOLIO_PAGES:new Set(['cases','suppliers','knowledge']),canNavigate:()=>true,normalizeSearchQuery,directoryDefaults,
 api:{categories:async()=>{categories++;return[];}},toast:()=>{},getSavedSearch:()=>({state:{query:''},active:()=>false}),restoreSearch:()=>{},sharedSearchVisible:()=>state.supplierView==='cases',searchScope:()=>({}),showPage:page=>{state.page=page;},updateUrl:()=>{},$:()=>node,refreshPortfolio:async()=>reads++,window:{scrollTo:()=>{}}};
 vm.runInNewContext(openCode+'this.open=openPortfolio;',context);await context.open('suppliers',false,options);return{state,categories,reads};
}
test('empty or whitespace-only search URLs open Directory without preliminary case/category reads',async()=>{
 for(const query of ['', '  \t\n', '\u00a0\u202f\ufeff']){const h=await open({query});assert.equal(h.state.supplierView,'directory');assert.equal(h.categories,0);assert.equal(h.reads,1);}
});
test('explicit Directory wins over legacy query text; real legacy case searches still load their categories',async()=>{
 const directory=await open({supplierView:'directory',query:'saved case'});assert.equal(directory.state.supplierView,'directory');assert.equal(directory.categories,0);
 const legacy=await open({query:'saved case'});assert.equal(legacy.state.supplierView,'cases');assert.equal(legacy.categories,1);
 const cases=await open({supplierView:'cases',query:' '});assert.equal(cases.state.supplierView,'cases');assert.equal(cases.categories,1);
});
const template=JSON.parse(readFileSync(new URL('../../config/internal-directory-template.json',import.meta.url)));
test('the Needs review shortcut is disabled in an editor and native access/reference warnings remain visible',()=>{
 const r={id:'r',reference:'S-1',kind:'Suppliers',owner_id:'owner',version:1,permission_resolved:false,unresolved:['Missing reference <script>'],fields:{'Supplier Name':'Saved example','Relationship Status':'Known'}};
 const d={...directoryDefaults(),template,loaded:true,total:1,items:[r],selected:r,summary:{total_suppliers:1,needs_review:0,private_to_you:false}};
 const html=renderSupplierDirectory(d,{principal:{id:'owner',roles:['buyer']}});
 assert.match(html,/References or access need review/);assert.match(html,/Missing reference &lt;script&gt;/);assert.doesNotMatch(html,/<script>/);
 const editing=renderSupplierDirectory({...d,editing:r},{principal:{id:'owner',roles:['buyer']}});
 assert.match(editing,/data-directory-action="needs-review"[^>]*disabled/);assert.match(editing,/Save record/);
});

test('supplier reference columns retain every saved category and escape original ERP references',()=>{
 const r={id:'r',reference:'internal',supplier_number:'001<&',categories:['Events','Food, Beverage & Hospitality','Media'],kind:'Suppliers',fields:{'Supplier Name':'Example','City':'Dubai','Country':'UAE','Website':'<script>','Relationship Status':'Needs review'}};
 const html=renderSupplierDirectory({...directoryDefaults(),loaded:true,total:616,offset:100,pageSize:100,sort:'number',direction:'asc',items:[r],summary:{total_suppliers:616,needs_review:616,private_to_you:true}});
 for(const label of ['Supplier number','Supplier name','Categories','City','Country','Website','Review status'])assert.ok(html.includes(label));
 assert.match(html,/001&lt;&amp;/);assert.match(html,/<li>Events<\/li><li>Food, Beverage &amp; Hospitality<\/li><li>Media<\/li>/);
 assert.doesNotMatch(html,/<script>/);assert.match(html,/aria-sort="ascending"/);assert.match(html,/Page 2 of 7/);assert.match(html,/>Next 100<\/button>/);assert.match(html,/<option value="100" selected>/);
});
const actions=app.slice(app.indexOf('function directoryContextCurrent('),app.indexOf('function renderPortfolioPage()'));
test('page size and sort changes reset the offset and go to the server; previous uses selected page size',async()=>{
 const d={...directoryDefaults(),template:{},offset:100};const requests=[];
 const state={directory:d,page:'suppliers',supplierView:'directory',openEpoch:1,portfolioDataClass:'recorded'};
 const context={state,api:{directoryRecords:async p=>{requests.push(p);return{items:[],total:616,next_offset:p.offset+p.limit};}},inlinePortfolioCase:()=>false,canNavigate:()=>true,portfolioContentFingerprint:JSON.stringify,renderPortfolioPage:()=>{}};
 vm.runInNewContext(actions+'this.submit=directorySubmit;this.click=directoryClick;',context);
 await context.submit({matches:s=>s==='[data-directory-filter]',elements:{kind:{value:'Suppliers'},query:{value:' saved '},review:{value:'all'},page_size:{value:'100'}}});
 assert.equal(requests.at(-1).limit,100);assert.equal(requests.at(-1).offset,0);assert.equal(d.query,'saved');
 await context.click({dataset:{directoryAction:'sort',sort:'number'}});assert.equal(requests.at(-1).sort,'number');assert.equal(requests.at(-1).direction,'asc');assert.equal(requests.at(-1).offset,0);
 await context.click({dataset:{directoryAction:'sort',sort:'number'}});assert.equal(requests.at(-1).direction,'desc');
 d.offset=200;await context.click({dataset:{directoryAction:'previous'}});assert.equal(requests.at(-1).offset,100);
});

test('compact supplier rows retain full values for hover, keyboard preview and native Review',()=>{
 const name='A very long saved company name <img src=x onerror=alert(1)>';
 const row={id:'long-row',reference:'R1',supplier_number:'0000123',private_to_you:true,permission_resolved:false,unresolved:['Review reference'],categories:['Events','Food, Beverage & Hospitality','Media'],fields:{'Supplier Name':name,'City':'A long saved city','Country':'United Arab Emirates','Website':'https://example.test/long-saved-reference','Relationship Status':'Needs review'}};
 const html=renderSupplierDirectory({...directoryDefaults(),loaded:true,total:1,items:[row],summary:{total_suppliers:1,needs_review:1,private_to_you:true}});
 assert.match(html,/<colgroup>(<col>){8}<\/colgroup>/);
 assert.match(html,/<section class="supplier-directory-list"/);assert.doesNotMatch(html,/<section class="supplier-list"/);
 assert.match(html,/title="Events; Food, Beverage &amp; Hospitality; Media"/);
 assert.match(html,/aria-describedby="supplier-preview-long-row"/);assert.match(html,/id="supplier-preview-long-row" role="tooltip"/);
 assert.match(html,/Country: United Arab Emirates/);assert.match(html,/Website: https:\/\/example.test\/long-saved-reference/);
 assert.match(html,/aria-label="References or access need review"/);assert.doesNotMatch(html,/<img/);
 const css=readFileSync(new URL('../src/portfolio.css',import.meta.url),'utf8');assert.match(css,/table-layout:fixed/);assert.match(css,/tbody tr\{height:36px/);assert.match(css,/button:focus-visible\+\.supplier-row-preview/);
});

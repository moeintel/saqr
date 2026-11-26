import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderPortfolioWorkspace} from '../src/portfolio.js';
import {renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';
import {settingsPages,searchSettings} from '../src/settings-definition.js';
const caseItem={id:'case-one',case_id:'case-one',title:'Recorded need',display_reference:'PR-032',category:'Legacy text',category_name:'Technology',category_metadata:{name:'Technology',artwork_url:'/src/assets/categories/category-01.png'},buyer_attention:{needs_buyer:true,reason:'A decision is needed'},execution:{label:'Recorded'},updated_at:'2026-10-18'};
const c={id:'case-one',title:'Recorded need',display_reference:'PR-032',description:'Original buyer wording.',category_version:1,requirements:{requirements:[]},suppliers:[],evidence:[],active_requirement_version:1};
const payload={summary:{counts:{},data_class:'recorded'},data:{items:[caseItem],total:1}};

test('rows retain stable references and category names below artwork; selection opens a separate record view',()=>{
 const html=renderPortfolioWorkspace('cases',payload,{expanded:{id:'case-one',caseData:c},roles:['buyer']});
 assert.match(html,/class="centre-banner" data-banner-page="(?:cases|suppliers|quotations|knowledge)"/);assert.match(html,/class="workstreams-table portfolio-register-table"/);
 assert.match(html,/scope="rowgroup"><button type="button" data-workstream-group aria-expanded="true">/);assert.match(html,/data-case-register-view="needs_buyer"/);
 assert.match(html,/popovertarget="portfolio-row-menu-0"/);
 assert.match(html,/PR-032/);assert.match(html,/src="\/src\/assets\/categories\/category-01.png" alt=""><small>Technology/);
 assert.match(html,/data-portfolio-record="case-one" aria-current="true"/);
 assert.doesNotMatch(html,/data-portfolio-record="case-one"[^>]*aria-expanded|portfolio-fold-case-one/);
 assert.ok(html.indexOf('portfolio-selected-record')>html.indexOf('</table>'));
 assert.match(html,/Original buyer wording/);assert.match(html,/data-category-assignment/);
 assert.equal((html.match(/id="portfolio-case-slot"/g)||[]).length,1);
 assert.doesNotMatch(html,/data-case="case-one"|<iframe/);
 assert.doesNotMatch(renderPortfolioWorkspace('cases',payload,{expanded:{id:'case-one',caseData:c},roles:['operator']}),/data-category-assignment/);
});

function ancestorsAt(html,id) {
 const stack=[],voidTags=new Set(['area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr']);
 for(const match of html.matchAll(/<(\/?)([a-z][a-z0-9-]*)\b([^>]*)>/gi)) {
  const [,closing,tag,attributes]=match;
  if(closing){stack.splice(stack.findLastIndex(node=>node.tag===tag));continue;}
  if(attributes.includes(`id="${id}"`))return stack;
  if(!voidTags.has(tag))stack.push({tag,attributes});
 }
 throw new Error(`Missing mount ${id}`);
}

for(const page of ['cases','suppliers','quotations','knowledge']) {
 for(const toolsOpen of [false,true]) {
  test(`${page}: ${toolsOpen?'open':'closed'} case tools retain the full record canvas outside the padded summary`,()=>{
   const item={...caseItem,name:'Supplier',supplier_id:'supplier-one',case_title:c.title,claim_key:'fixture',passage:'Fictional evidence'};
   const html=renderPortfolioWorkspace(page,{...payload,data:{items:[item],total:1}},
    {expanded:{id:item.id,caseData:c},roles:['buyer'],supplierView:'cases',toolsOpen});
   const ancestors=ancestorsAt(html,'portfolio-case-slot');
   assert.ok(ancestors.some(node=>node.attributes.includes('portfolio-selected-record')),'tools stay bound to the selected record');
   assert.ok(!ancestors.some(node=>node.attributes.includes('class="portfolio-fold"')),'summary padding must not constrain the authored case canvas');
   assert.equal((html.match(/id="portfolio-case-slot"/g)||[]).length,1);
   assert.match(html,new RegExp(`<div id="portfolio-case-slot" ${toolsOpen?'':'hidden'}>`));
   assert.match(html,/Original buyer wording|Recorded identity|Recorded terms|Source observation/);
   assert.match(html,/data-portfolio-tools="evidence"/);
   assert.match(html,/data-portfolio-tools="suppliers"/);
  });
 }
}

test('missing categories and logos stay explicit, and record text is escaped',()=>{
 const html=renderPortfolioWorkspace('suppliers',{data:{items:[{id:'s',name:'<script>x</script>',display_reference:'SUP-003'}]}},{supplierView:'cases'});
 assert.match(html,/&lt;script&gt;x/);assert.doesNotMatch(html,/<script>|<img[^>]*logo/);assert.match(html,/SUP-003/);
 const missing=renderPortfolioWorkspace('cases',{data:{items:[{...caseItem,category_metadata:null,category_name:null}]}});
 assert.match(missing,/Legacy text/);assert.doesNotMatch(missing,/category-01.png/);
});

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const expansion=app.slice(app.indexOf('async function expandPortfolioRecord('),app.indexOf('async function openPortfolioTools('));
function harness(fetcher,can=true){
 const state={page:'cases',openEpoch:1,dirty:false,portfolioData:{items:[caseItem,{...caseItem,id:'case-two',case_id:'case-two'}]}};
 let renders=0;
 const context={state,canNavigate:()=>can,inlinePortfolioCase:()=>false,PORTFOLIO_PAGES:new Set(['cases']),renderPortfolioPage:()=>renders++,updateUrl(){},api:{getCase:fetcher},$:()=>({focus(){},scrollIntoView(){}})};
 vm.runInNewContext(expansion+'this.expand=expandPortfolioRecord;',context);return {state,expand:context.expand,renders:()=>renders};
}
test('declining navigation preserves the existing selection and makes no read',async()=>{
 const h=harness(()=>{throw Error('Unexpected read');},false);h.state.dirty=true;h.state.portfolioExpanded={id:'old',draft:'Retain me'};
 await h.expand('case-one');assert.equal(h.state.portfolioExpanded.draft,'Retain me');assert.equal(h.state.dirty,true);assert.equal(h.renders(),0);
});
test('late row reads cannot overwrite the newly selected record',async()=>{
 let release;const h=harness(id=>id==='case-one'?new Promise(r=>release=r):Promise.resolve({id}));
 const first=h.expand('case-one');await h.expand('case-two');release({id:'case-one'});await first;
 assert.equal(h.state.portfolioExpanded.id,'case-two');assert.equal(h.state.portfolioExpanded.caseData.id,'case-two');assert.equal(h.state.portfolioExpanded.loading,false);
});
test('read failures keep the selected record with an honest error',async()=>{
 const h=harness(()=>Promise.reject(Error('No case grant')));await h.expand('case-one');assert.equal(h.state.portfolioExpanded.error,'No case grant');assert.equal(h.state.portfolioExpanded.loading,false);
});
test('Settings has the reviewed hierarchy, contextual help and real category controls',()=>{
 const html=renderSettingsCenter({section:'profile',personal:{values:{}},roles:[]});
 assert.match(html,/id="settings-page-title"[^>]*>Profile &amp; start page<\/h2>/);assert.match(html,/<h3>Your profile<\/h3>/);assert.match(html,/aria-describedby="settings-help-/);assert.match(html,/Context, sources &amp; related settings/);
 const ids=[...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]);assert.equal(new Set(ids).size,ids.length);
 const catalogue=renderSettingsCenter({section:'categories',administration:{},roles:['workspace_admin'],categories:[{id:'c',name:'Shared',usage_count:2}]});
 assert.match(catalogue,/data-settings-action="category-edit"/);assert.match(catalogue,/2 saved cases/);
 assert.match(renderSettingsDialog('category',{category:{id:'c',name:'Shared',usage_count:2}}),/name="artwork"/);assert.doesNotMatch(renderSettingsDialog('category',{category:{id:'c',name:'Shared',usage_count:2}}),/category-remove/);
 assert.equal(Object.keys(settingsPages).length,18);
 assert.deepEqual(searchSettings('source library').flatMap(g=>g.pages),['sources']);
 assert.deepEqual(searchSettings('reading companion').flatMap(g=>g.pages),['comfort']);
});

test('category actions open the existing controlled Settings dialog',async()=>{
 const state={categories:[{id:'shared',name:'Shared category',version:4,usage_count:1}]};
 const dialog={open:false,innerHTML:'',showModal(){this.open=true;}},title={focus(){}};
 const context={state,$:id=>id==='settings-dialog'?dialog:title,renderSettingsDialog};
 const open=app.slice(app.indexOf('function openSettingsDialog('),app.indexOf('function reviewSettingsChange('));
 const action=app.slice(app.indexOf('async function handleSettingsAction('),app.indexOf('function handleSettingsSubmit('));
 vm.runInNewContext('let settingsDialogContext;'+open+action+'this.action=handleSettingsAction;',context);
 await context.action({dataset:{settingsAction:'category-edit',id:'shared'}});
 assert.equal(dialog.open,true);assert.match(dialog.innerHTML,/value="Shared category"/);assert.match(dialog.innerHTML,/data-settings-form="category"/);assert.doesNotMatch(dialog.innerHTML,/category-remove/);
});

test('selecting the current record does not collapse it or discard its draft',async()=>{
 const h=harness(()=>{throw Error('Unexpected read');});h.state.portfolioExpanded={id:'case-one',caseData:c};h.state.dirty=true;
 await h.expand('case-one');assert.equal(h.state.portfolioExpanded.caseData,c);assert.equal(h.state.dirty,true);assert.equal(h.renders(),0);
});

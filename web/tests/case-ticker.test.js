import {sidebarCaseView,renderWorkspaceNavigation} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {currentTitle,workState} from '../src/cases/presentation.js';
import {escapeHtml} from '../src/comparisons/table.js';
const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const navigation=source.slice(source.indexOf('function renderNavigation()'),source.indexOf('\nfunction bindAgentPersonas()'));
const item=(extra={})=>({id:'case-a',title:'Laboratory equipment',category:'Lab equipment',status:'active',jurisdiction:'UAE',data_label:'user_supplied',supplier_count:2,suppliers:[],quotations:[],questions:[],...extra});
const records=count=>Array.from({length:count},(_,i)=>item({id:`case-${i}`,title:`Saved case ${i}`}));
function harness(cases=[]) {
 const nodes={},document={activeElement:null};
 const node=id=>nodes[id]??={hidden:false,attributes:{},setAttribute(k,v){this.attributes[k]=v;},focus(options){this.focused=options;document.activeElement=this;}};
 const list=node('case-list');Object.assign(list,{buttons:[],writes:0,contains(n){return this.buttons.includes(n);},querySelectorAll(){return this.buttons;}});
 const decode=value=>value.replaceAll('&quot;','"').replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&');
 Object.defineProperty(list,'innerHTML',{get(){return this.html||'';},set(html){this.html=html;this.writes++;this.buttons=[...html.matchAll(/data-case="([^"]*)"/g)].map(m=>({dataset:{case:decode(m[1])},closest(){return this;},focus(options){this.focused=options;document.activeElement=this;}}));}});
 const state={cases,page:'desk',sidebarCasesExpanded:false,current:null,loadError:null};
 const context={sidebarCaseView,document,state,PORTFOLIO_PAGES:['cases','suppliers','quotations','knowledge'],inlineAgentCase:()=>false,currentTitle,workState,escape:escapeHtml,$:node};
 vm.runInNewContext(navigation+'\nthis.render=renderNavigation;this.toggle=toggleSidebarCases;',context);
 return {...context,context,nodes,list,more:node('case-list-more'),request:node('new-request')};
}
test('zero through many cases show at most five and disclose the exact remaining count',()=>{
 for(const count of [0,1,5,6,30]) {
  const saved=records(count),before=JSON.stringify(saved),h=harness(saved);h.render();
  assert.equal(h.list.buttons.length,Math.min(count,5));assert.equal(h.nodes['case-count'].textContent,count);
  assert.equal(h.more.hidden,count<=5);assert.equal(h.more.attributes['aria-expanded'],'false');
  if(count>5)assert.equal(h.more.textContent,`Show more (${count-5})`);
  if(!count)assert.match(h.list.innerHTML,/No saved cases yet/);
  assert.equal(JSON.stringify(saved),before);assert.equal(h.request.hidden,false);
 }
});
test('Show more and Show less preserve saved order, case selection and focused disclosure',()=>{
 const h=harness(records(10));h.state.current=h.state.cases[8];h.render();h.more.focus();
 h.toggle();assert.equal(h.list.buttons.length,10);assert.equal(h.more.textContent,'Show less');assert.equal(h.more.attributes['aria-expanded'],'true');assert.equal(h.document.activeElement,h.more);
 assert.deepEqual(h.list.buttons.map(b=>b.dataset.case),h.state.cases.map(c=>c.id));assert.match(h.list.innerHTML,/data-case="case-8"[^>]*aria-current="page"/);
 h.toggle();assert.equal(h.list.buttons.length,5);assert.equal(h.more.attributes['aria-expanded'],'false');assert.equal(h.document.activeElement,h.more);assert.equal(h.state.current.id,'case-8');
 assert.deepEqual(h.list.buttons.map(b=>b.dataset.case),h.state.cases.slice(0,5).map(c=>c.id));
});
test('refresh and navigation retain expansion; five or fewer hide the unneeded control',()=>{
 const h=harness(records(10));h.render();h.toggle();h.state.page='knowledge';h.render();assert.equal(h.list.buttons.length,10);
 h.state.cases=records(12);h.render();assert.equal(h.list.buttons.length,12);assert.equal(h.more.textContent,'Show less');
 h.toggle();h.render();assert.equal(h.list.buttons.length,5);assert.equal(h.more.textContent,'Show more (7)');
 h.toggle();h.state.cases=records(4);h.render();assert.equal(h.list.buttons.length,4);assert.equal(h.more.hidden,true);assert.equal(h.state.sidebarCasesExpanded,false);
 h.toggle();assert.equal(h.state.sidebarCasesExpanded,false);
});
test('original case navigation retains real statuses and escaped titles and IDs',()=>{
 const saved=[item(),item({id:'b',status:'stopped'}),item({id:'c',run:{status:'waiting',stage:'outreach'}}),item({id:'d',run:{status:'running',stage:'research'}}),item({id:'e',run:{status:'blocked',stage:'brief'}}),item({id:'case-" onclick="bad()',title:'<script>bad</script>'})];
 const h=harness(saved);h.render();h.toggle();
 for(const record of saved){assert.ok(h.list.innerHTML.includes(escapeHtml(currentTitle(record))));assert.ok(h.list.innerHTML.includes(escapeHtml(workState(record).label)));}
 assert.equal(h.list.buttons.length,saved.length);assert.doesNotMatch(h.list.innerHTML,/<script>| onclick="|inert|aria-hidden="true"/);
 h.state.loadError='offline';h.render();assert.equal(h.list.buttons.length,saved.length);assert.equal(h.more.textContent,'Show less');
});
test('refresh preserves DOM and focus or restores a reachable control when a case disappears',()=>{
 const h=harness(records(10));h.render();const original=h.list.buttons[1];original.focus();const writes=h.list.writes;h.render();assert.equal(h.list.writes,writes);assert.equal(h.document.activeElement,original);
 h.state.cases[1].title='Changed title';h.render();assert.equal(h.document.activeElement.dataset.case,'case-1');assert.equal(h.document.activeElement.focused.preventScroll,true);
 h.state.cases=h.state.cases.filter(c=>c.id!=='case-1');h.render();assert.equal(h.document.activeElement,h.more);
 h.list.buttons[0].focus();h.state.cases=[];h.render();assert.equal(h.document.activeElement,h.nodes['sourcing-desk']);
});
test('New sourcing request remains visible on Command, specialist and portfolio pages',()=>{
 const h=harness(records(6));
 for(const page of ['desk','case','cases','suppliers','quotations','knowledge','usage','about']){h.state.page=page;h.render();assert.equal(h.request.hidden,false);}
 h.context.inlineAgentCase=()=>true;h.state.page='desk';h.render();assert.equal(h.request.hidden,false);
 assert.match(source,/\$\("new-request"\)\.addEventListener\("click", \(\) => \{ if \(!state.busy\) \$\("request-dialog"\)\.showModal\(\); \}\)/);
});
test('static content-sized list has accessible disclosure and retains theme tokens',()=>{
 const css=readFileSync(new URL('../src/components/case-ticker.css',import.meta.url),'utf8');
 const layout=readFileSync(new URL('../src/workspace-appearance.css',import.meta.url),'utf8');
 const index=renderWorkspaceNavigation();
 assert.match(index,/id="case-list-more"[^>]*aria-controls="case-list"[^>]*aria-expanded="false"/);
 assert.doesNotMatch(index,/case-list-motion/);assert.doesNotMatch(source,/bindSidebarCaseMotion|sidebarCaseMotion/);
 assert.doesNotMatch(navigation,/api\.|fetch\(|setInterval|setTimeout|requestAnimationFrame|persist|savePreference|\.sort\(/);
 assert.match(layout,/\.navigation \.case-list \{\s*flex:0 0 auto;\s*min-height:0;\s*max-height:none;\s*overflow:visible;/);
 assert.match(layout,/\.navigation>\.nav-label \{ margin-top:16px/);
 assert.match(css,/data-sidebar-mode='icons'.*#case-list-more \{ display:none/);assert.match(css,/:focus-visible/);
 assert.match(css,/var\(--white\)/);assert.match(css,/var\(--ink\)/);assert.doesNotMatch(css,/#[a-f\d]{3,8}\b/i);
 assert.match(source,/\$\("case-list-more"\)\.addEventListener\("click", toggleSidebarCases\)/);
});
test('Command retains saved and scenario filters and its inline new-case action',()=>{
 const saved=[item({id:'dubai',title:'Dubai request',location:{region:'dubai'},run:{status:'blocked'}}),item({id:'abudhabi',title:'Abu Dhabi request',location:{region:'abu_dhabi'},run:{status:'waiting'}})];
 const html=renderSourcingDesk(saved,{region:'Dubai',filter:'Needs you'});
 assert.doesNotMatch(html,/case-ticker|pause-case-ticker/);assert.match(html,/Sourcing overview/);assert.match(html,/data-action="new-request"/);assert.match(html,/Dubai request/);assert.doesNotMatch(html,/Abu Dhabi request/);
 const scenario=renderSourcingDesk(saved,{mode:'scenario'});assert.match(scenario,/data-desk-case="scenario-/);assert.doesNotMatch(scenario,/case-ticker/);
});

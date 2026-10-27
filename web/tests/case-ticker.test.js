import {currentCaseView,renderWorkspaceNavigation} from '../src/components/workspace-shell.js';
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
const ids=view=>[...view.markup.matchAll(/data-case="([^"]*)"/g)].map(m=>m[1]);

test('zero through many cases expose every loaded record without mutating input',()=>{
 for(const count of [0,1,5,6,30]) {
  const saved=records(count),before=JSON.stringify(saved),view=currentCaseView(saved);
  assert.equal(ids(view).length,count);assert.equal(view.count,count);
  assert.equal(view.moreHidden,undefined);assert.equal(view.expanded,undefined);
  assert.equal(view.moreText,undefined);
  if(!count)assert.match(view.markup,/No saved cases yet/);
  assert.equal(JSON.stringify(saved),before);
 }
});
test('all loaded cases preserve saved order and current-case selection',()=>{
 const saved=records(10),view=currentCaseView(saved,{currentId:'case-8'});
 assert.deepEqual(ids(view),saved.map(c=>c.id));assert.match(view.markup,/data-case="case-8"[^>]*aria-current="page"/);
 assert.doesNotMatch(source,/data-current-cases-more|currentCasesExpanded/);
});
test('relocated case navigation retains real statuses and escaped titles and IDs',()=>{
 const saved=[item(),item({id:'b',status:'stopped'}),item({id:'c',run:{status:'waiting',stage:'outreach'}}),item({id:'d',run:{status:'running',stage:'research'}}),item({id:'e',run:{status:'blocked',stage:'brief'}}),item({id:'case-" onclick="bad()',title:'<script>bad</script>'})];
 const view=currentCaseView(saved,{expanded:true});
 for(const record of saved){assert.ok(view.markup.includes(escapeHtml(currentTitle(record))));assert.ok(view.markup.includes(escapeHtml(workState(record).label)));}
 assert.equal(ids(view).length,saved.length);assert.doesNotMatch(view.markup,/<script>| onclick="|inert|aria-hidden="true"/);
 assert.equal(currentCaseView(saved,{error:'offline'}).count,saved.length);
});
test('New sourcing request remains visible on Command, specialist and portfolio pages',()=>{
 const nodes={},node=id=>nodes[id]??={setAttribute(){},hidden:false};
 const state={page:'desk'},context={state,PORTFOLIO_PAGES:['cases','suppliers','quotations','knowledge'],inlineAgentCase:()=>false,inlinePortfolioCase:()=>false,sourcingEntryOpen:()=>false,$:node};
 vm.runInNewContext(navigation+'\nthis.render=renderNavigation;',context);
 for(const page of ['desk','case','cases','suppliers','quotations','knowledge','usage','about']){state.page=page;context.render();assert.equal(node('new-request').hidden,false);}
 assert.match(source,/new-request[^\n]*addEventListener[^\n]*openNewSourcing/);
 assert.match(source,/if\(!state.health\?\.goal_first_entry\)\{\$\('request-dialog'\)\.showModal\(\);return;\}/);
 assert.match(source,/state.deskAgent='brief';state.agentEntry='new'/);
});
test('Current cases is a visible navigation list and is absent from the sidebar',()=>{
 const nav=renderWorkspaceNavigation(),html=renderSourcingDesk(records(10));
 assert.doesNotMatch(nav,/Current cases|id="case-list"|id="case-list-more"|case-list-motion/);
 assert.doesNotMatch(html,/id="command-case-list-more"/);
 assert.match(html,/id="command-current-cases" aria-label="Saved sourcing cases"/);
 assert.doesNotMatch(source,/bindSidebarCaseMotion|sidebarCaseMotion|toggleSidebarCases/);
 assert.doesNotMatch(navigation,/api\.|fetch\(|setInterval|setTimeout|requestAnimationFrame|persist|savePreference|\.sort\(/);
 assert.ok(html.indexOf('Recent activity')<html.indexOf('aria-label="Current cases"'));
});
test('Current cases retains the full saved list beside the region-filtered map',()=>{
 const saved=[item({id:'dubai',title:'Dubai request',location:{region:'dubai'},run:{status:'blocked'}}),item({id:'abudhabi',title:'Abu Dhabi request',location:{region:'abu_dhabi'},run:{status:'waiting'}})];
 const html=renderSourcingDesk(saved,{region:'Dubai',filter:'Needs you'});
 assert.doesNotMatch(html,/case-ticker|pause-case-ticker/);assert.match(html,/Sourcing overview/);assert.match(html,/data-action="new-request"/);
 const list=html.match(/id="command-current-cases"[\s\S]*?<\/nav>/)?.[0];
 assert.match(list,/Dubai request/);assert.match(list,/Abu Dhabi request/);
 const scenario=renderSourcingDesk(saved,{mode:'scenario'});assert.match(scenario,/data-desk-case="scenario-/);assert.doesNotMatch(scenario,/case-ticker/);
});

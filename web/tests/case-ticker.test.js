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
 assert.ok(html.indexOf('aria-label="Current cases"')<html.indexOf('Recent activity'));
});
test('Current cases retains the full saved list beside the region-filtered map',()=>{
 const saved=[item({id:'dubai',title:'Dubai request',location:{region:'dubai'},run:{status:'blocked'}}),item({id:'abudhabi',title:'Abu Dhabi request',location:{region:'abu_dhabi'},run:{status:'waiting'}})];
 const html=renderSourcingDesk(saved,{region:'Dubai',filter:'Needs you'});
 assert.doesNotMatch(html,/case-ticker|pause-case-ticker/);assert.match(html,/Your cases/);assert.match(renderWorkspaceNavigation(),/id="new-request"/);
 const list=html.match(/id="command-current-cases"[\s\S]*?<\/nav>/)?.[0];
 assert.match(list,/Dubai request/);assert.match(list,/Abu Dhabi request/);
 const scenario=renderSourcingDesk(saved,{mode:'scenario'});assert.match(scenario,/data-desk-case="scenario-/);assert.doesNotMatch(scenario,/case-ticker/);
});


test('Command supplies all saved cases to the height-fit preview with the full count and All cases destination',()=>{
 for(const count of [0,1,2,3,10,30]){
  const saved=records(count),before=JSON.stringify(saved),html=renderSourcingDesk(saved);
  const list=html.match(/id="command-current-cases"[\s\S]*?<\/nav>/)[0];
  const shown=[...list.matchAll(/data-case="([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(shown,saved.map(c=>c.id));
  assert.match(html,new RegExp(`<span class="count">${count}<\/span>`));
  assert.match(html,/data-action="all-cases"/);
  if(count) assert.ok(html.includes(`View all ${count} cases`));
  assert.equal(JSON.stringify(saved),before);
 }
 const scenario=renderSourcingDesk([],{mode:'scenario'}),list=scenario.match(/id="command-current-cases"[\s\S]*?<\/nav>/)[0];
 assert.equal((list.match(/data-desk-case="scenario-/g)||[]).length,10);
 assert.match(scenario,/View all 10 cases/);
});

test('compact rows use saved references independent of position and retain accessible status and full text',()=>{
 const saved=[item({id:'case-a',display_reference:'PR-207',title:'Long supplier request',status:'stopped'}),item({id:'case-b',display_reference:'PR-042'}),item({id:'case-abcdefgh'})];
 const view=currentCaseView(saved,{compact:true,currentId:'case-b'});
 const references=markup=>[...markup.matchAll(/class="case-preview-reference">([^<]+)</g)].map(m=>m[1]);
 assert.deepEqual(references(view.markup),['PR-207','PR-042','ABCDEFGH']);
 assert.deepEqual(references(currentCaseView([...saved].reverse(),{compact:true}).markup),['ABCDEFGH','PR-042','PR-207']);
 assert.doesNotMatch(view.markup,/<small>|case-preview-number/);
 assert.match(view.markup,/data-case="case-b"[^>]*aria-current="page"/);
 assert.match(view.markup,/aria-label="PR-207 · Long supplier request · [^"]+ · 2 suppliers"/);
 assert.match(view.markup,/role="tooltip"/);
 assert.doesNotMatch(currentCaseView(saved).markup,/case-preview-reference/);
 const unsafe=currentCaseView([item({display_reference:'<bad "reference>'})],{compact:true});
 assert.ok(unsafe.markup.includes('&lt;bad &quot;reference&gt;'));assert.doesNotMatch(unsafe.markup,/<bad/);
 assert.match(currentCaseView([],{compact:true,error:'offline'}).markup,/Saved cases unavailable/);
});


test('All cases opens the complete illustrative list in scenario mode and the portfolio for saved cases',async()=>{
 const fn=source.slice(source.indexOf('function openDeskCases()'),source.indexOf('function renderDesk({ playFalcon'));
 let destination=null,rendered=0,focused=0,scrolled=0,allowed=true;
 const state={deskMode:'scenario',filter:'Needs you',deskRegion:'Dubai',deskAgent:'research'};
 const heading={focus:()=>focused++,scrollIntoView:()=>scrolled++};
 const context={state,openPortfolio:async page=>{destination=page;},showError:()=>{},canNavigate:()=>allowed,renderDesk:()=>rendered++,updateUrl:()=>{},motionIsReduced:()=>true,$:()=>({querySelector:()=>heading})};
 vm.runInNewContext(fn+'\nthis.openCases=openDeskCases;',context);
 context.openCases();assert.equal(destination,null);assert.equal(rendered,1);assert.equal(focused,1);assert.equal(scrolled,1);
 assert.equal(state.filter,'All');assert.equal(state.deskRegion,'all');assert.equal(state.deskAgent,'all');
 allowed=false;context.openCases();assert.equal(rendered,1);
 state.deskMode='recorded';await context.openCases();assert.equal(destination,'cases');assert.equal(rendered,1);
});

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
 assert.match(source,/new-request[^\n]*addEventListener[^\n]*openSidebarSourcing/);
 const sidebarAction=source.slice(source.indexOf('function openSidebarSourcing()'),source.indexOf('function openNewSourcing()'));
 const destinations=[];
 const ctx={state:{page:'desk',deskAgent:'research',agentRosterVisible:false,health:{goal_first_entry:true}},
   inlineAgentCase:()=>ctx.state.page==='case',openResearchDraft:()=>destinations.push('research'),openNewSourcing:()=>destinations.push('brief')};
 vm.runInNewContext(sidebarAction+'\nthis.open=openSidebarSourcing;',ctx);
 ctx.open();
 Object.assign(ctx.state,{page:'case',tab:'agent-research'});ctx.open();
 Object.assign(ctx.state,{page:'cases'});ctx.open();
 Object.assign(ctx.state,{page:'desk',health:{goal_first_entry:false}});ctx.open();
 assert.deepEqual(destinations,['research','research','brief','brief']);
 assert.match(source,/if\(!state.health\?\.goal_first_entry\)\{\$\('request-dialog'\)\.showModal\(\);return;\}/);
 assert.match(source,/state.deskAgent='brief';state.agentEntry='new'/);
});
test('buyer actions stay in Command and the existing sidebar is unchanged',()=>{
 const nav=renderWorkspaceNavigation(),html=renderSourcingDesk([item({open_question_count:1})]);
 assert.doesNotMatch(nav,/Buyer actions|id="case-list"|case-list-motion/);
 assert.match(html,/id="command-current-cases" aria-label="Cases with buyer actions"/);
 assert.doesNotMatch(source,/bindSidebarCaseMotion|sidebarCaseMotion|toggleSidebarCases/);
 assert.doesNotMatch(navigation,/api\.|fetch\(|setInterval|setTimeout|requestAnimationFrame|persist|savePreference|\.sort\(/);
 assert.ok(html.indexOf('Buyer actions')<html.indexOf('Recent activity'));
});
test('Command prioritizes buyer actions and preserves access to the full register',()=>{
 const saved=records(11).map(record=>({...record,open_question_count:1}));
 const decision=item({id:'ready',status:'decision_ready',latest_decision_package:{status:'decision_ready',is_stale:false,comparison:[]}});
 const inactive=item({id:'stopped',status:'stopped',replies_needing_review:3});
 const html=renderSourcingDesk([...saved,decision,inactive],{region:'Dubai',filter:'Needs you'});
 const list=html.match(/id="command-current-cases"[\s\S]*?<\/ul>/)[0];
 assert.equal((list.match(/data-command-handoff/g)||[]).length,6);
 assert.match(list,/Review the brief/);
 assert.match(list,/data-case="ready"[^>]+Review decision/);
 assert.doesNotMatch(list,/data-case="stopped"/);
 assert.match(html,/6 of 12 cases with an action/);
 assert.match(html,/data-action="all-cases">All cases/);
 const scenario=renderSourcingDesk([],{mode:'scenario'}),scenarioList=scenario.match(/id="command-current-cases"[\s\S]*?<\/nav>/)[0];
 assert.equal((scenarioList.match(/data-desk-case="scenario-/g)||[]).length,10);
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

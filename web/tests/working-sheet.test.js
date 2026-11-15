import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {sheetModel,renderWorkingSheet,renderSheetHeader,openWorkSection,workSymbol} from '../src/agents/working-sheet.js';
import {renderTab} from '../src/cases/workspace.js';

const data={id:'c',title:'UI test',description:'Two photographers for five hours each',category:'Media',status:'active',active_requirement_version:2,requirements:{requirements:[]},suppliers:[],documents:[],evidence:[],messages:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[],mandate:{allowed_actions:[]}};
test('all five agents use one sheet with a visible result and hidden retained review controls',()=>{
 for(const stage of ['brief','research','qualification','outreach','comparison']) {
  const html=renderTab(data,'agent-'+stage);
  assert.match(html,/agent-work-column agent-sheet|agent-work-column agent-sheet/);
  assert.match(html,/class="sheet-viewport"/);
  assert.match(html,new RegExp(`id="${stage==='research'?'research':'agent'}-current-work" class="sheet-view sheet-current" data-sheet-view>`));
  assert.match(html,/class="sheet-view sheet-tools" data-sheet-view hidden/);
  assert.match(html,/<section data-sheet-view hidden id="agent-setup-controls"/);
  assert.match(html,/<section data-sheet-view hidden id="agent-method-/);
  assert.match(html,stage==='research'?/aria-label="Research details sections"/:/aria-label="Workspace sections"/);
  assert.equal((html.match(/class="sheet-primary"/g)||[]).length,1);
 }
});
test('summaries use saved requirements, current checks and actual sources without promoting stale results',()=>{
 const requirements=[{key:'crew',label:'Crew <size>',mandatory:true,value:2}];
 const brief=sheetModel({...data,requirements:{requirements},questions:[{status:'resolved'},{status:'open'}]},'brief');
 assert.deepEqual(brief.metrics,[[1,'requirements'],[1,'must-haves'],[1,'open questions']]);
 assert.match(brief.rows[0],/Crew &lt;size&gt;/);
 const qualification=sheetModel({...data,qualifications:[{is_stale:true,gates:[{label:'Old pass',status:'pass'}]},{supplier_name:'Studio',gates:[{label:'Availability',status:'unknown',evidence_id:'e1'},{label:'Area',status:'fail'}]}]},'qualification');
 assert.deepEqual(qualification.metrics,[[0,'meets'],[1,'fails'],[1,'unknown']]);assert.equal(qualification.status,'Blocked');assert.doesNotMatch(qualification.rows.join(''),/Old pass/);assert.match(qualification.rows[0],/data-evidence="e1"/);
 const research=sheetModel({...data,research:{is_stale:true,status:'ready_for_qualification',state:{candidates:[{name:'Studio',source_id:'s1',summary:'A supplier statement',source_type:'page'}],sources:[{id:'s1'}]},usage:{requests:6}}},'research');
 assert.equal(research.status,'Earlier context');assert.equal(research.label,'Review goal and details');assert.match(research.rows[0],/Supplier stated/);assert.match(research.rows[0],/data-research-source="s1"/);
});
test('Qualification asks for confirmation only when the native brief is unconfirmed',()=>{
 const requirements=[{key:'seat',label:'Seat height',mandatory:true,value:44}],record={...data,requirements:{requirements}};
 assert.match(sheetModel({...record,goal_first:{confirmed_requirement_version:2}},'qualification').summary,/Review supplier evidence against your confirmed requirements/);
 assert.match(renderWorkingSheet({...record,goal_first:{confirmed_requirement_version:2}},'qualification'),/class="sheet-summary">Review supplier evidence against your confirmed requirements/);
 assert.doesNotMatch(sheetModel({...record,goal_first:{confirmed_requirement_version:2}},'qualification').summary,/Confirm the case requirements/);
 assert.match(sheetModel({...record,goal_first:{confirmed_requirement_version:null}},'qualification').summary,/Confirm the case requirements/);
 assert.match(sheetModel(record,'qualification').summary,/Review supplier evidence against your confirmed requirements/);
 assert.match(sheetModel(data,'qualification').summary,/Confirm the case requirements/);
});
test('empty Outreach is not saved work and actual messages or selected saved wording retain their state',()=>{
 assert.equal(sheetModel(data,'outreach').status,'Not started');
 assert.match(renderSheetHeader(data,'outreach'),/>Not started<\/span>/);
 assert.equal(sheetModel({...data,suppliers:[{id:'supplier-one'}]},'outreach').status,'Not started');
 const message={supplier_id:'supplier-one',subject:'Saved terms',direction:'outbound',status:'saved'};
 assert.equal(sheetModel({...data,messages:[message]},'outreach').status,'Saved');
 assert.match(renderSheetHeader({...data,messages:[message]},'outreach'),/>Saved<\/span>/);
 assert.equal(sheetModel({...data,messages:[message]},'outreach','supplier-two').status,'Not started');
 assert.equal(sheetModel({...data,messages:[{...message,direction:'inbound',status:'needs_review'}]},'outreach').status,'Needs review');
 for(const status of ['proposed','applied'])for(const surface of ['rfq','clarification']){
  const record={...data,drafts:[{surface,status,supplier_id:'supplier-one',body:'Saved unsent wording'}]};
  assert.equal(sheetModel(record,'outreach','supplier-one').status,'Saved');
  assert.equal(sheetModel(record,'outreach','supplier-two').status,'Not started');
 }
 for(const status of ['failed','generating','discarded'])assert.equal(sheetModel({...data,drafts:[{surface:'rfq',status,body:'Earlier wording'}]},'outreach').status,'Not started');
 assert.equal(sheetModel({...data,drafts:[{surface:'brief',status:'proposed',body:'Unrelated wording'}]},'outreach').status,'Not started');
 assert.equal(sheetModel({...data,status:'stopped'},'outreach').status,'Stopped');
});
test('commercial summaries retain original source locations and do not adopt assumptions as supplier currency',()=>{
 const analysis={id:'a',agent:'comparison',body:{offer:{currency:null,buyer_assumptions:{currency:'AED'},lines:[{description:'Photography',quoted_total:2000,source:{page:2,excerpt:'2 photographers'}}]},assessment:{questions:['Confirm currency'],commercial_action:'HOLD'}}};
 const m=sheetModel({...data,agent_analyses:[analysis]},'comparison');assert.equal(m.status,'Hold');assert.match(m.rows[0],/currency unstated/);assert.match(m.rows[0],/data-analysis-source="a" data-source-page="2"/);
 assert.equal(sheetModel({...data,agent_analyses:[{...analysis,is_stale:true}]},'comparison').metrics[1][0],0);
});
test('a current comparison is visible even if offers were reviewed from supplier replies',()=>{
 const decision={status:'decision_ready',is_stale:false,recommendation:{supplier_name:'Cedar Automation Lab'},
  comparison:[{supplier_name:'Cedar Automation Lab',total:'145950.00',currency:'AED',eligible:true}]};
 const record={...data,latest_decision_package:decision};
 const model=sheetModel(record,'comparison');
 assert.equal(model.status,'Decision ready');
 assert.match(model.summary,/Cedar Automation Lab/);
 assert.match(model.rows[0],/145,950\.00/);
 assert.match(renderWorkingSheet(record,'comparison'),/data-view="decision">Open decision/);
 assert.doesNotMatch(sheetModel({...record,latest_decision_package:{...decision,is_stale:true}},'comparison').summary,/Cedar Automation Lab/);
});
test('research action controls reflect real running work, and stopped records remain reviewable',()=>{
 const r={...data,research:{status:'running',state:{},usage:{requests:2}}};
 assert.match(renderWorkingSheet(r,'research'),/data-research-control="pause"/);
 assert.doesNotMatch(renderWorkingSheet({...r,status:'stopped'},'research'),/data-research-control/);
 assert.match(renderWorkingSheet({...r,status:'stopped'},'research'),/Review saved work/);
 assert.match(renderWorkingSheet(data,'research'),/Live web search is not connected/);
 assert.doesNotMatch(renderWorkingSheet(data,'research',null,{search:{configured:true}}),/Live web search is not connected/);
});
test('switching sheet views preserves form nodes and drafts, clears the old view and focuses the new heading',()=>{
 const draft={value:'Unsent supplier wording'},heading={setAttribute(){},focus(){this.focused=true;}};
 const views=[{id:'agent-current-work',hidden:false,querySelector:()=>heading},{id:'agent-work-tools',hidden:true,querySelector:()=>heading,draft},{id:'agent-setup-controls',hidden:true,querySelector:()=>heading}];
 const button=id=>({dataset:{agentSection:id},setAttribute(key,value){this[key]=value;},removeAttribute(key){delete this[key];}});
 const buttons=[button('agent-current-work'),button('agent-setup-controls')],scroll={scrollTop:64};
 const root={dataset:{},querySelectorAll:s=>s==='[data-sheet-view]'?views:buttons,querySelector:()=>scroll};
 assert.equal(openWorkSection(root,'agent-work-tools'),true);assert.equal(views[0].hidden,true);assert.equal(views[1].hidden,false);assert.equal(buttons[0]['aria-current'],'page');assert.equal(heading.focused,true);
 openWorkSection(root,'agent-setup-controls');openWorkSection(root,'agent-work-tools');
 assert.equal(views[1].draft,draft);assert.equal(draft.value,'Unsent supplier wording');assert.equal(openWorkSection(root,'another-case-control'),false);
});
test('all ten work meanings use the shared generated family with independent filter IDs',()=>{
 const symbols=['method','setup','sources','record','connection','inspect','review','verified','authority','message'];
 const ids=[];
 for(const name of symbols) {
  const svg=workSymbol(name);
  assert.match(svg,/data-family-icon=/);assert.match(svg,/aria-hidden="true"/);
  assert.doesNotMatch(svg,/work-icons|--work-symbol/);
  ids.push(...[...svg.matchAll(/filter id="([^"]+)"/g)].map(m=>m[1]));
 }
 assert.equal(new Set(ids).size,ids.length);
 assert.equal(workSymbol('constructor'),'');assert.equal(workSymbol('\"><script>'),'');
});
test('inline sources preserve the review position before hiding a long work view',()=>{
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 const heading={setAttribute(){},focus(){}},trigger={isConnected:true,focus(){this.focused=true;}};
 const agentScroll={scrollTop:230},researchScroll={scrollTop:180};
 const content=scroll=>({set hidden(value){this.isHidden=value;if(value)scroll.scrollTop=0;},get hidden(){return this.isHidden;}});
 const agentContent=content(agentScroll),researchContent=content(researchScroll);
 const nodes={
  'agent-work-scroll':{querySelector:()=>agentScroll},'research-work-scroll':{querySelector:()=>researchScroll},
  'agent-work-content':agentContent,'research-work-content':researchContent,
  'agent-inline-inspection':{hidden:true},'agent-inspection-content':{innerHTML:'',querySelector:()=>heading},
  'research-inline-inspection':{hidden:true,dataset:{},querySelector:()=>heading},'research-inspection-content':{innerHTML:''},
  'tab-content':{querySelector:()=>trigger},
 };
 const window={scrollY:1400,scrollTo(_x,y){this.scrollY=y;}};
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},window,history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],researchSource:()=>'<h2>Retained source</h2>',CSS:{escape:value=>value}});
 vm.runInContext(source+'\nthis.h={state,openSource,closeAgentSource,openResearchInspection,closeResearchInspection};',ctx);
 ctx.h.openSource('<h2>Offer source</h2>',trigger);assert.equal(agentScroll.scrollTop,0);window.scrollY=40;ctx.h.closeAgentSource();assert.equal(agentScroll.scrollTop,230);assert.equal(trigger.focused,true);assert.equal(window.scrollY,1400);
 ctx.h.state.current={research:{state:{sources:[{id:'s1'}]}}};
 window.scrollY=900;
 assert.equal(ctx.h.openResearchInspection('s1',null),true);assert.equal(researchScroll.scrollTop,0);window.scrollY=60;ctx.h.closeResearchInspection();assert.equal(researchScroll.scrollTop,180);assert.equal(researchContent.hidden,false);assert.equal(window.scrollY,900);
});

test('research sheet explains the saved draft and pending final review',()=>{
 const model=sheetModel({...data,research:{status:'running',state:{phase:'review',candidates:[],findings:[]}}},'research');
 assert.equal(model.status,'Checking evidence');
 assert.match(model.summary,/Every final statement is being checked/);
});

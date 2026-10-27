import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {bindGoalFirst} from '../src/cases/goal-first.js';

function page() {
  const calls=[];
  return {scrollY:1400,calls,scrollTo(x,y){this.scrollY=typeof x==='object'?x.top:y;calls.push(this.scrollY);}};
}
function briefView(t) {
  const previous={document:globalThis.document,window:globalThis.window};
  t.after(()=>Object.assign(globalThis,previous));
  const window=page(),draft={value:'Unsent follow-up',files:[{name:'notes.txt'}]},composer={hidden:false,draft};
  const thread={hidden:false,scrollTop:0,scrollHeight:2000,clientHeight:2000,after(){}};
  const nav={setAttribute(){},removeAttribute(){}},back={setAttribute(){}};
  const main={dataset:{},querySelector:s=>s==='#goal-thread-scroll'?thread:s==='#goal-chat-form'?composer:null,
    querySelectorAll:()=>[],closest:()=>({querySelector:()=>nav})};
  const editor={hidden:true,innerHTML:'',setAttribute(){},addEventListener(){},focus(){},closest:()=>main,
    getBoundingClientRect:()=>({top:460}),querySelector:s=>s==='header [data-goal-editor-close]'?back:null};
  globalThis.window=window;
  globalThis.document={activeElement:{isConnected:true,focus(){}},createElement:()=>editor,
    querySelector:s=>s==='[data-goal-workspace] .goal-main'?main:s==='[data-goal-action="details"]'?nav:s==='#workspace-header'?{getBoundingClientRect:()=>({bottom:114})}:null};
  const data={id:'one',status:'active',requirements:{requirements:[]},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],agent_conversations:[],mandate:{allowed_actions:[],operating_budget:'0'},completion:{},goal_first:{original_goal:'Test chairs',draft_version:1,input_version:1,facts:[],questions:[],preparations:[],statements:[],control_state:'active',input_state:'ready'}};
  const controller=bindGoalFirst({api:new Proxy({},{get(){throw new Error('View navigation must not call native actions');}}),getCase:()=>data,
    isDirty:()=>false,isBusy:()=>false,notice(){},run:async(_button,_form,operation)=>operation()});
  return {window,thread,composer,draft,editor,controller};
}
test('Brief fixed details reveal below the global header and Back restores document reading position',async t=>{
  const h=briefView(t),button={dataset:{goalAction:'details'}};
  await h.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:button}});
  assert.equal(h.thread.hidden,true);assert.equal(h.composer.hidden,true);
  assert.equal(h.window.calls[0],1734);
  h.window.scrollY=80; // A shorter details view can clamp the page position.
  h.controller.closeEditor();
  assert.equal(h.window.scrollY,1400);assert.equal(h.thread.hidden,false);assert.equal(h.composer.hidden,false);
  assert.equal(h.composer.draft,h.draft);assert.equal(h.composer.draft.files[0].name,'notes.txt');
});

function inspectors(kind) {
  const window=page(),work={scrollTop:0},heading={setAttribute(){},focus(){},getBoundingClientRect:()=>({top:460})};
  const panel={hidden:true,dataset:{},querySelector:()=>heading},content={hidden:false},sourceContent={querySelector:()=>heading};
  let focused=0;const trigger={isConnected:true,dataset:{},focus(){focused++;}};
  let currentTrigger=trigger;const selectors=[];
  const nodes={
    'workspace-header':{getBoundingClientRect:()=>({bottom:114})},
    [kind+'-work-scroll']:work,[kind+'-inline-inspection']:panel,
    [kind+'-work-content']:content,[kind+'-inspection-content']:sourceContent,
    'tab-content':{querySelector:selector=>{selectors.push(selector);return currentTrigger;}},
  };
  const context=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window,
    history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],CSS:{escape:x=>x},
    researchSource:()=>'<h2>Exact source</h2>',researchAllowance:()=>'<h2>Allowance</h2>',researchActivity:()=>'<h2>Activity</h2>'});
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nthis.h={state,openSource,closeAgentSource,openResearchInspection,closeResearchInspection};',context);
  context.h.state.current={id:'one'};
  return {...context.h,window,work,panel,content,trigger,selectors,replaceTrigger:value=>currentTrigger=value,focused:()=>focused};
}
for(const kind of ['agent','research'])test(`${kind} source inspection restores the page and refresh never replaces its original return point`,()=>{
  const h=inspectors(kind);
  const open=focus=>kind==='agent'?h.openSource('<h2>Exact source</h2>',focus?h.trigger:null,focus):h.openResearchInspection('exact-id',null,focus);
  const close=()=>kind==='agent'?h.closeAgentSource():h.closeResearchInspection();
  open(true);
  assert.equal(h.window.calls[0],1734);assert.equal(h.content.hidden,true);assert.equal(h.panel.hidden,false);
  h.window.scrollY=100;open(false);
  assert.equal(h.window.scrollY,100);assert.equal(h.window.calls.length,1);
  close();
  assert.equal(h.window.scrollY,1400);assert.equal(h.content.hidden,false);assert.equal(h.panel.hidden,true);assert.equal(h.focused(),1);
});
for(const [key,attribute] of [['agentJob','data-agent-job'],['evidence','data-evidence'],['document','data-document'],['advisorySource','data-advisory-source']])test(`source Back finds the exact ${attribute} trigger after a passive remount`,()=>{
  const h=inspectors('agent');h.trigger.dataset[key]='exact-record';
  h.openSource('<h2>Saved source</h2>',h.trigger);
  let focused=0;h.trigger.isConnected=false;h.replaceTrigger({focus:()=>focused++});
  h.window.scrollY=100;h.openSource('<h2>Refreshed source</h2>',null,false);
  h.closeAgentSource();
  assert.equal(h.window.scrollY,1400);assert.equal(focused,1);assert.equal(h.focused(),0);
  assert.deepEqual(h.selectors,[`[${attribute}="exact-record"]`]);
});
test('source Back never substitutes another control when its exact trigger is unavailable',()=>{
  const h=inspectors('agent');h.trigger.dataset.document='unavailable';h.openSource('<h2>Saved source</h2>',h.trigger);
  h.trigger.isConnected=false;h.replaceTrigger(null);
  assert.doesNotThrow(()=>h.closeAgentSource());assert.equal(h.focused(),0);
  assert.deepEqual(h.selectors,['[data-document="unavailable"]']);assert.equal(h.window.scrollY,1400);
});

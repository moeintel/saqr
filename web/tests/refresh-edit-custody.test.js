import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const source=app.slice(app.indexOf('async function refreshCurrent('),app.indexOf('async function mutation('));
function harness(){
  let release,renders=0,restores=0,caseRefreshes=0;const updates=[],notice={hidden:true,querySelector:()=>copy},copy={textContent:''};
  const field={value:'Earlier wording'},current={id:'case-one',ai_assistance:{can_send:false,label:'Earlier checked AI state'}};
  const state={current,openEpoch:4,editEpoch:2,dirty:false,tab:'agent-brief',portfolioContext:null};
  const tab={querySelectorAll:()=>[],querySelector:()=>null};
  const context={state,sourceReadIntent:0,captureView:()=>({message:field.value}),renderCase:()=>renders++,restoreView:view=>{restores++;field.value=view.message;},
    api:{getCase:()=>new Promise(resolve=>release=resolve),getKnowledge:async()=>({candidates:[]})},inlinePortfolioCase:()=>false,
    updateUrl:mode=>updates.push(mode),refreshCases:async()=>caseRefreshes++,showPage:page=>state.page=page,toast(){},
    $:id=>id==='refresh-notice'?notice:tab};
  vm.runInNewContext(source+'this.h={refreshCurrent,refreshAiSetup};',context);
  return {state,current,field,notice,copy,updates,release:fresh=>release(fresh),renders:()=>renders,restores:()=>restores,caseRefreshes:()=>caseRefreshes,...context.h};
}

test('a newer chat draft typed while native refresh reads are pending is never replaced by the earlier capture',async()=>{
  const h=harness(),pending=h.refreshCurrent();
  h.field.value='The newer draft';h.state.editEpoch++;h.state.dirty=true;
  h.release({id:'case-one',ai_assistance:{can_send:true,label:'Fresh checked state'}});
  assert.equal(await pending,false);assert.equal(h.field.value,'The newer draft');assert.equal(h.state.current,h.current);assert.equal(h.state.current.ai_assistance.can_send,false);
  assert.equal(h.renders(),0);assert.equal(h.restores(),0);assert.equal(h.caseRefreshes(),0);assert.deepEqual(h.updates,[]);
  assert.equal(h.notice.hidden,false);assert.match(h.copy.textContent,/Your newer edits are kept/);
});

test('AI setup refresh cannot clear the dirty hold of a fact editor opened during its pending reads',async()=>{
  const h=harness(),pending=h.refreshAiSetup();
  h.state.editEpoch++;h.state.dirty=true;h.field.value='Current fact edit';
  h.release({id:'case-one',ai_assistance:{can_send:true}});await pending;
  assert.equal(h.state.dirty,true);assert.equal(h.field.value,'Current fact edit');assert.equal(h.renders(),0);assert.equal(h.notice.hidden,false);
});

test('unchanged editing custody publishes the checked native AI state and restores the original draft normally',async()=>{
  const h=harness(),pending=h.refreshCurrent();h.release({id:'case-one',ai_assistance:{can_send:true,label:'Current checked state'}});
  assert.equal(await pending,true);assert.equal(h.state.current.ai_assistance.label,'Current checked state');assert.equal(h.field.value,'Earlier wording');
  assert.equal(h.renders(),1);assert.equal(h.restores(),1);assert.equal(h.caseRefreshes(),1);assert.deepEqual(h.updates,['replace']);
});

test('case or route changes retain their existing late-read guard without editing another destination',async()=>{
  for(const change of ['case','route']){
    const h=harness(),pending=h.refreshCurrent();
    if(change==='case')h.state.current={id:'case-two'};else h.state.openEpoch++;
    h.release({id:'case-one',ai_assistance:{can_send:true}});assert.equal(await pending,false);assert.equal(h.renders(),0);assert.equal(h.notice.hidden,true);
  }
});

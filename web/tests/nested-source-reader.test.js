import test from 'node:test';
import assert from 'node:assert/strict';
import {bindGoalFirst} from '../src/cases/goal-first.js';
import {renderSavedJob,renderAgentWorkspace} from '../src/agents/workspace.js';
import {workingLimitsPanel} from './helpers/working-limits-panel.js';

function saved(){
  const offer={supplier_name:'Authored supplier',currency:null,lines:[],conditions:[],unresolved:[],observations:[]};
  const assessment={currency:null,known_subtotal:'0.00',subtotal_complete:false,before_tax:null,conditional_total:null,commercial_action:'HOLD',lines:[],charges:[],questions:[],benchmarks:[],benchmark_status:'Unverified'};
  return {id:'case',title:'Authored <img src=x onerror="bad()">',status:'active',description:'Authored review',category:'test',jurisdiction:'UAE',active_requirement_version:1,
    requirements:{requirements:[]},requirement_versions:[],questions:[],evidence:[],quotations:[],activity:[],generation_drafts:[],suppliers:[],documents:[{id:'document'}],mandate:{allowed_actions:[],operating_budget:'0'},completion:{},
    agent_jobs:[{id:'review',title:'Saved review',updated_at:'2026-12-07T00:00:00+00:00',is_current:true}],
    agent_analyses:[{id:'review',agent:'comparison',status:'proposed',document_id:'document',created_at:'2026-12-07',model:{provider:'deterministic_table_extraction'},body:{offer,assessment}}],
    goal_first:{draft_version:1,original_goal:'Authored sourcing goal',control_state:'active',input_state:'ready',questions:[],preparations:[],facts:[]}};
}

// Actual editor listeners with a minimal DOM/event surface. No transport/API/server is started.
function inspector(t){
  const priorDocument=globalThis.document,priorWindow=globalThis.window;
  t.after(()=>{globalThis.document=priorDocument;globalThis.window=priorWindow;});
  const listeners=new Map(),delegated=[],notices=[],work=[];let dirty=false,html='',form=null,intents=0;
  const data=saved(),chat={hidden:false,elements:{message:{value:'Retained unsent chat'},files:{files:[]}}};
  const nav={setAttribute(){},removeAttribute(){}},back={setAttribute(){}},thread={hidden:false,scrollTop:0,scrollHeight:100,clientHeight:100,after(){}};
  const main={dataset:{},querySelector:key=>({'#goal-thread-scroll':thread,'#goal-chat-form':chat})[key],querySelectorAll:()=>[chat,form].filter(Boolean),closest:()=>({querySelector:()=>nav})};
  const editor={hidden:true,setAttribute(){},focus(){},closest:()=>main,contains:node=>node===form,
    addEventListener:(kind,listener)=>listeners.set(kind,listener),
    get innerHTML(){return html;},set innerHTML(value){html=value;form=/<form\b/.test(value)?{id:/<form[^>]*id="([^"]+)"/.exec(value)?.[1]||'',elements:{reason:{value:''},terms:{checked:false}}}:null;},
    querySelector:key=>key==='form'?form:key==='header [data-goal-editor-close]'?back:key==='#working-limits-heading'?{focus(){}}:null,
    querySelectorAll:()=>[]};
  const limits=workingLimitsPanel(()=>[chat,form].filter(Boolean));
  globalThis.document={activeElement:{isConnected:true,focus(){}},createElement:()=>editor,querySelector:key=>key==='[data-goal-workspace] .goal-main'?main:key==='#tab-content [data-chat-side-panel]'?limits.pane:key==='[data-goal-action="details"]'?nav:null};
  globalThis.window={scrollY:0,scrollTo(){}};
  const controller=bindGoalFirst({api:new Proxy({},{get(){throw Error('Read-only delegation cannot call the native API itself');}}),getCase:()=>data,
    isBusy:()=>false,isDirty:()=>dirty,setBusy(){},refresh:async()=>{},notice:message=>notices.push(message),onError:error=>{throw error;},run:async(...args)=>work.push(args),
    onSourceIntent:()=>intents++,onEditing:editing=>{if(editing)dirty=true;}});
  function button(dataset,{type='button'}={}){
    const node={dataset,type,form:null,isConnected:true,focus(){},setAttribute(){},disabled:false};
    node.closest=selector=>selector.split(',').some(part=>{
      const match=part.trim().match(/^(button)?\[data-([a-z-]+)\]$/);if(!match)return false;
      const key=match[2].replace(/-([a-z])/g,(_,letter)=>letter.toUpperCase());return Object.hasOwn(dataset,key);
    })?node:null;
    return node;
  }
  async function dispatch(dataset,options={}){
    const control=button(dataset,options),target=options.child?{closest:selector=>control.closest(selector)}:control;
    const event={target,stopped:false,prevented:false,stopPropagation(){this.stopped=true;},preventDefault(){this.prevented=true;}};
    await listeners.get('click')(event);
    if(!event.stopped)delegated.push(control);
    return event;
  }
  const open=()=>controller.inspectSource(renderSavedJob(data,'review'),null,false);
  return {controller,editor,chat,data,delegated,notices,work,dispatch,open,getForm:()=>form,isDirty:()=>dirty,setDirty:value=>{dirty=value;},intents:()=>intents,
    async submit(){const event={target:form,stopped:false,prevented:false,stopPropagation(){this.stopped=true;},preventDefault(){this.prevented=true;}};await listeners.get('submit')(event);return event;}};
}

test('actual saved-job markup has a disabled note while current active review stays editable',()=>{
  const data=saved(),historical=renderSavedJob(data,'review');
  assert.match(historical,/<form class="record-offer-form"/);
  assert.match(historical,/<textarea\b(?=[^>]*name="review_note")(?=[^>]*\bdisabled\b)[^>]*>/);
  assert.match(historical,/<button[^>]*data-document="document"/);
  assert.doesNotMatch(historical,/<img[^>]*onerror/);assert.match(historical,/&lt;img/);
  const active=renderAgentWorkspace(data,'comparison');
  const note=active.match(/<textarea\b[^>]*name="review_note"[^>]*>/)?.[0];
  assert.ok(note);assert.doesNotMatch(note,/\bdisabled\b/);
});

for(const key of ['document','evidence','advisorySource'])test(`read-only saved inspector delegates nested ${key} to its parent exactly once`,async t=>{
  const h=inspector(t);h.open();assert.ok(h.getForm());assert.equal(h.isDirty(),false);
  const event=await h.dispatch({[key]:'current-native-id'},{child:true});
  assert.equal(event.stopped,false);assert.equal(h.delegated.length,1);assert.equal(h.delegated[0].dataset[key],'current-native-id');assert.equal(h.work.length,0);
});

test('a read-only source inspector preserves an unrelated unsent chat dirty hold',async t=>{
  const h=inspector(t);h.setDirty(true);h.open();await h.dispatch({document:'current'});
  assert.equal(h.isDirty(),true);assert.equal(h.chat.elements.message.value,'Retained unsent chat');assert.equal(h.delegated.length,1);
  h.controller.closeEditor();assert.equal(h.isDirty(),true);assert.equal(h.chat.elements.message.value,'Retained unsent chat');
});

test('genuine mounted goal edit owns nested source events even if external dirty state was lost',async t=>{
  const h=inspector(t);h.controller.reviewLimits();const form=h.getForm();form.elements.reason.value='An unsaved edit';h.setDirty(false);
  const event=await h.dispatch({document:'current'});
  assert.equal(event.stopped,true);assert.equal(h.delegated.length,0);assert.equal(h.getForm(),form);assert.equal(form.elements.reason.value,'An unsaved edit');
  assert.equal(h.controller.inspectSource('<h2>Other source</h2>',null,false),true);assert.equal(h.getForm(),form);assert.match(h.notices[0],/Save or close/);
});

for(const dataset of [{view:'decision'},{action:'qualify'},{document:'current',view:'decision'},{document:'current',action:'qualify'},{document:''},{savedJob:'review'},{agentJob:'review'},{}])test(`inspector does not delegate navigation/write/unknown controls ${JSON.stringify(dataset)}`,async t=>{
  const h=inspector(t);h.open();const event=await h.dispatch(dataset);
  assert.equal(event.stopped,true);assert.equal(h.delegated.length,0);assert.equal(h.work.length,0);
});

test('source-marked submit controls and the existing form submit remain stopped',async t=>{
  const h=inspector(t);h.open();const event=await h.dispatch({document:'current'},{type:'submit'});
  assert.equal(event.stopped,true);assert.equal(h.delegated.length,0);
  const submission=await h.submit();assert.equal(submission.stopped,true);assert.equal(submission.prevented,true);assert.equal(h.work.length,0);
});

test('editor-owned close and goal actions are handled once without reaching parent handler',async t=>{
  const h=inspector(t);h.open();const before=h.intents();
  const closed=await h.dispatch({goalEditorClose:''});assert.equal(closed.stopped,true);assert.equal(h.editor.hidden,true);assert.equal(h.intents(),before+1);assert.equal(h.delegated.length,0);
  h.open();const action=await h.dispatch({goalAction:'pause'});
  assert.equal(action.stopped,true);assert.equal(h.work.length,1);assert.equal(h.delegated.length,0);
});

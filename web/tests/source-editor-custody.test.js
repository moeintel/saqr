import {workingLimitsPanel} from './helpers/working-limits-panel.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {bindGoalFirst} from '../src/cases/goal-first.js';
import {renderDocumentSource} from '../src/components/source-inspector.js';

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const start=app.indexOf('  if (button.dataset.document) {'),end=app.indexOf('  const supplierId =',start);
const sourceStart=app.indexOf('function openSource('),sourceEnd=app.indexOf('function closeAgentSource(',sourceStart);
function documentRead(id='document-one'){
  const pending=[],requests=[],opened=[],errors=[],notices=[];
  const context={sourceReadIntent:0,state:{current:{id:'case-one',goal_first:{},documents:[{id}]},openEpoch:7},api:{document:(...args)=>(requests.push(args),new Promise((resolve,reject)=>pending.push({resolve,reject})))},
    goalFirst:{inspectSource:html=>(opened.push({html,caseId:context.state.current?.id}),true)},$:()=>{throw Error('A Brief source must remain in its current inline inspector');},
    renderDocumentSource,showError:error=>errors.push(error),toast:message=>notices.push(message)};
  const toggleStart=app.indexOf('function showChatWork('),toggleEnd=app.indexOf('function captureView(',toggleStart);
  vm.runInNewContext('let sourceReturnChat=false,researchReturnChat=false;'+app.slice(toggleStart,toggleEnd)+app.slice(sourceStart,sourceEnd)+'async function click(button){'+app.slice(start,end)+'}this.click=click;',context);
  return {context,state:context.state,requests,opened,errors,notices,click:(source=id)=>context.click({dataset:{document:source}}),resolve:value=>pending.at(-1).resolve(value),reject:error=>pending.at(-1).reject(error),resolveAt:(index,value)=>pending[index].resolve(value),rejectAt:(index,error)=>pending[index].reject(error),openSource:(html,focus=true)=>context.openSource(html,null,focus),sourceOpened:()=>{context.sourceReadIntent++;},id};
}
const document=id=>({id,filename:'Authored <fixture>',extraction_status:'extracted',extracted_text:'Only <fixture> text & no markup',sha256:'authored-fixture-hash'});

test('a current exact projected document opens through the existing inspector after one native API read',async()=>{
  const h=documentRead('document-"<&'),pending=h.click();
  assert.deepEqual(h.requests,[['case-one',h.id]]);h.resolve(document(h.id));await pending;
  assert.equal(h.opened.length,1);assert.equal(h.opened[0].caseId,'case-one');assert.match(h.opened[0].html,/Authored &lt;fixture&gt;/);assert.match(h.opened[0].html,/text &amp; no markup/);
  assert.doesNotMatch(h.opened[0].html,/<fixture>|<dialog|<details/);assert.equal(h.requests.length,1);assert.deepEqual(h.errors,[]);
});

for(const change of ['case','route','removed-document'])test(`a document success after ${change} cannot publish into the current view`,async()=>{
  const h=documentRead(),pending=h.click();
  if(change==='case')h.state.current={id:'case-two',documents:[{id:h.id}]};
  else if(change==='route')h.state.openEpoch++;
  else h.state.current.documents=[];
  h.resolve(document(h.id));await pending;assert.equal(h.requests.length,1);assert.deepEqual(h.opened,[]);assert.deepEqual(h.errors,[]);assert.deepEqual(h.notices,[]);
});

for(const change of ['case','route','removed-document'])test(`a document error after ${change} cannot replace the new view's error state`,async()=>{
  const h=documentRead(),pending=h.click();
  if(change==='case')h.state.current={id:'case-two',documents:[{id:h.id}]};
  else if(change==='route')h.state.openEpoch++;
  else h.state.current.documents=[];
  h.reject(new Error('Authored old-context failure'));await pending;assert.equal(h.requests.length,1);assert.deepEqual(h.opened,[]);assert.deepEqual(h.errors,[]);assert.deepEqual(h.notices,[]);
});

test('a current native permission failure remains visible without opening document content',async()=>{
  const h=documentRead(),pending=h.click(),error=new Error('Native case read permission denied');h.reject(error);await pending;
  assert.deepEqual(h.errors,[error]);assert.deepEqual(h.opened,[]);assert.equal(h.requests.length,1);
});

for(const returned of ['document-onex',null])test(`a missing or mismatched returned document identity is rejected (${returned})`,async()=>{
  const h=documentRead(),pending=h.click();h.resolve(returned?document(returned):null);await pending;
  assert.deepEqual(h.opened,[]);assert.deepEqual(h.errors,[]);assert.equal(h.notices.length,1);assert.match(h.notices[0],/unavailable in the current case view/);
});

test('an unavailable, near-match or absent-case source is refused before any API request',async()=>{
  for(const current of [{id:'case-one',documents:[{id:'document-onex'}]},{id:'case-one',documents:[]},null]){
    const h=documentRead();h.state.current=current;await h.click();assert.deepEqual(h.requests,[]);assert.deepEqual(h.opened,[]);assert.equal(h.notices.length,1);
  }
});

test('a slower document A cannot replace the later chosen document B in the same case and route',async()=>{
  const h=documentRead();h.state.current.documents.push({id:'document-two'});
  const first=h.click(),second=h.click('document-two');h.resolveAt(1,{...document('document-two'),filename:'Latest chosen document B'});await second;
  h.resolveAt(0,document(h.id));await first;assert.equal(h.requests.length,2);assert.equal(h.opened.length,1);assert.match(h.opened[0].html,/Latest chosen document B/);
});

test('a newly opened synchronous source supersedes a pending document read without an extra API request',async()=>{
  const h=documentRead(),pending=h.click();h.openSource('<h2>Latest buyer source</h2>');h.resolve(document(h.id));await pending;
  assert.equal(h.requests.length,1);assert.equal(h.opened.length,1);assert.match(h.opened[0].html,/Latest buyer source/);
});

test('an old document error stays silent after the user chooses a different current source',async()=>{
  const h=documentRead(),pending=h.click();h.openSource('<h2>Current buyer source</h2>');h.reject(new Error('Old document failure'));await pending;
  assert.equal(h.opened.length,1);assert.deepEqual(h.errors,[]);assert.deepEqual(h.notices,[]);assert.equal(h.requests.length,1);
});

test('a passive source refresh preserves a still-current pending document intent',async()=>{
  const h=documentRead(),pending=h.click();h.openSource('<h2>Passive retained source</h2>',false);h.resolve(document(h.id));await pending;
  assert.equal(h.opened.length,2);assert.match(h.opened[1].html,/Authored &lt;fixture&gt;/);assert.equal(h.requests.length,1);
});

test('a real Research source opening supersedes an earlier pending document without changing case or route',async()=>{
  const h=documentRead(),pending=h.click(),panel={dataset:{},querySelector:()=>null},content={};
  const nodes={'research-inline-inspection':panel,'research-inspection-content':content,'research-work-content':{}};
  Object.assign(h.context,{$:id=>nodes[id],workScroll:()=>({scrollTop:0}),window:{scrollY:0},researchSource:()=>'<h2>Chosen research source</h2>',revealInspectionHeading(){}});
  const start=app.indexOf('function openResearchInspection('),end=app.indexOf('function closeResearchInspection(',start);
  vm.runInNewContext(app.slice(start,end),h.context);assert.equal(h.context.openResearchInspection('research-source'),true);
  h.resolve(document(h.id));await pending;assert.match(content.innerHTML,/Chosen research source/);assert.deepEqual(h.opened,[]);assert.equal(h.requests.length,1);
});

test('Back from the generic source view retires a pending same-case document instead of reopening the view',async()=>{
  const h=documentRead(),panel={hidden:true},content={},work={hidden:false},scroll={scrollTop:20};
  const nodes={'agent-inline-inspection':panel,'agent-inspection-content':content,'agent-work-content':work};
  Object.assign(h.context,{goalFirst:{inspectSource:()=>false},$:id=>nodes[id],workScroll:()=>scroll,window:{scrollY:0,scrollTo(){}},revealInspectionHeading(){},sourceReturnTop:0,sourceReturnPageY:0,sourceReturnFocus:null});
  content.querySelector=()=>null;
  const start=app.indexOf('function closeAgentSource('),end=app.indexOf('function setPendingHeading(',start);vm.runInNewContext(app.slice(start,end),h.context);
  h.openSource('<h2>Source Z</h2>');const pending=h.click();h.context.closeAgentSource();assert.equal(panel.hidden,true);
  h.resolve(document(h.id));await pending;assert.equal(panel.hidden,true);assert.equal(work.hidden,false);assert.match(content.innerHTML,/Source Z/);assert.equal(h.requests.length,1);
});

test('Back from a Research source retires a pending same-case document',async()=>{
  const h=documentRead(),panel={hidden:true,dataset:{},querySelector:()=>null},content={};
  const nodes={'research-inline-inspection':panel,'research-inspection-content':content,'research-work-content':{},'tab-content':{querySelector:()=>null}};
  Object.assign(h.context,{$:id=>nodes[id],workScroll:()=>({scrollTop:0}),window:{scrollY:0,scrollTo(){}},CSS:{escape:value=>value},researchSource:()=>'<h2>Source Z</h2>',revealInspectionHeading(){}});
  const start=app.indexOf('function openResearchInspection('),end=app.indexOf('async function contentClick(',start);vm.runInNewContext(app.slice(start,end),h.context);
  h.context.openResearchInspection('source-z');const pending=h.click();h.context.closeResearchInspection();h.resolve(document(h.id));await pending;
  assert.equal(panel.hidden,true);assert.deepEqual(h.opened,[]);assert.equal(h.requests.length,1);
});

function brief(t,{onSourceIntent=()=>{}}={}){
  const previousDocument=globalThis.document,previousWindow=globalThis.window;t.after(()=>{globalThis.document=previousDocument;globalThis.window=previousWindow;});
  let dirty=false,content='',form=null;const notices=[],files=[{name:'retained.txt'}],chat={hidden:false,elements:{message:{value:'Unsent buyer text'},files:{files}}};
  const data={id:'case-one',goal_first:{draft_version:1,original_goal:'An authored sourcing goal',control_state:'active',input_state:'ready',questions:[],preparations:[],facts:[{id:'fact-one',label:'Buyer context',sources:[{kind:'statement',id:'statement-one',passage:'Authored retained buyer wording'}]}]},mandate:{allowed_actions:[],operating_budget:'0'},completion:{},documents:[],suppliers:[],quotations:[],evidence:[],
    brief_assistance:{can_send:false,blockers:[{code:'provider_permission'}],permission_review:{provider:'fixture',model:'fixture',can_approve:true,source_digest:'a'.repeat(64),provider_binding:'b'.repeat(64)}}};
  const thread={hidden:false,scrollTop:70,scrollHeight:800,clientHeight:200,after(){}},nav={setAttribute(){},removeAttribute(){}},back={setAttribute(){}};
  const main={dataset:{},querySelector:s=>s==='#goal-thread-scroll'?thread:s==='#goal-chat-form'?chat:null,querySelectorAll:()=>[chat,form].filter(Boolean),closest:()=>({querySelector:()=>nav})};
  const limits=workingLimitsPanel(()=>[chat,form].filter(Boolean));
  const editor={hidden:true,setAttribute(){},addEventListener(){},focus(){},closest:()=>main,contains:node=>node===form,
    get innerHTML(){return content;},set innerHTML(value){content=value;const id=/<form id="([^"]+)"/.exec(value)?.[1];form=id?{id,elements:{role:{value:'supplier_requirement'},unknown:{checked:false},reason:{value:''},terms:{checked:false}}}:null;},
    querySelector(s){return s==='form'?form:s==='#goal-fact-form'?(form?.id==='goal-fact-form'?form:null):s==='#working-limits-heading'?{focus(){}}:s==='header [data-goal-editor-close]'?back:s==='input:not([type=hidden])'?{focus(){}}:null;},querySelectorAll:()=>[]};
  globalThis.document={activeElement:{isConnected:true,focus(){}},createElement:()=>editor,querySelector:s=>s==='#tab-content [data-chat-side-panel]'?limits.pane:s==='[data-goal-workspace] .goal-main'?main:s==='[data-goal-action="details"]'?nav:null};
  globalThis.window={scrollY:300,scrollTo(){}};
  const controller=bindGoalFirst({api:new Proxy({},{get(){throw Error('Reading status cannot dispatch native work');}}),getCase:()=>data,isBusy:()=>false,isDirty:()=>dirty,notice:message=>notices.push(message),onSourceIntent,onEditing:value=>{if(value)dirty=true;}});
  const click=action=>controller.click({target:{closest:selector=>selector==='[data-goal-conflict]'?null:{dataset:{goalAction:action}}}});
  return {controller,click,editor,chat,thread,notices,files,getForm:()=>form,setDirty:value=>dirty=value,isDirty:()=>dirty};
}

for(const kind of ['limits','fact','AI-permission'])test(`AI status cannot overwrite a mounted ${kind} form or its draft/checkbox`,async t=>{
  const h=brief(t);
  if(kind==='limits')h.controller.reviewLimits();else await h.click(kind==='fact'?'add-fact':'review-prepare');
  const form=h.getForm(),html=h.editor.innerHTML;assert.ok(form);form.elements.reason.value='An unsaved finite edit';form.elements.terms.checked=true;
  await h.click('ai-status');assert.equal(h.getForm(),form);assert.equal(h.editor.innerHTML,html);assert.equal(form.elements.reason.value,'An unsaved finite edit');assert.equal(form.elements.terms.checked,true);assert.equal(h.isDirty(),true);assert.match(h.notices[0],/Save or close the current edit/);
});

test('AI status protects its mounted editor form even if an external dirty flag was lost',async t=>{
  const h=brief(t);h.controller.reviewLimits();const form=h.getForm();h.setDirty(false);
  await h.click('ai-status');assert.equal(h.getForm(),form);assert.match(h.notices[0],/Save or close the current edit/);
});

test('read-only AI status still opens over an unsent chat draft and Back keeps its wording/files/dirty hold',async t=>{
  const h=brief(t);h.setDirty(true);await h.click('ai-status');assert.match(h.editor.innerHTML,/AI assistance/);assert.equal(h.chat.hidden,true);assert.equal(h.thread.hidden,true);
  h.controller.closeEditor();assert.equal(h.chat.hidden,false);assert.equal(h.thread.hidden,false);assert.equal(h.chat.elements.message.value,'Unsent buyer text');assert.equal(h.chat.elements.files.files,h.files);assert.equal(h.isDirty(),true);assert.deepEqual(h.notices,[]);
});

test('the existing Brief fact-source view supersedes a pending document through its content-free notification',async t=>{
  const h=documentRead(),pending=h.click(),view=brief(t,{onSourceIntent:h.sourceOpened});
  await view.controller.click({target:{closest:selector=>selector==='[data-goal-conflict]'?null:{dataset:{goalSource:'fact-one'}}}});
  h.resolve(document(h.id));await pending;assert.match(view.editor.innerHTML,/Source for Buyer context/);assert.deepEqual(h.opened,[]);assert.equal(h.requests.length,1);
});

test('Back from the Brief source view retires a pending document and preserves the parked chat',async t=>{
  const h=documentRead(),view=brief(t,{onSourceIntent:h.sourceOpened});h.context.goalFirst=view.controller;
  h.openSource('<h2>Source Z</h2>');const pending=h.click();view.controller.closeEditor();assert.equal(view.editor.hidden,true);
  h.resolve(document(h.id));await pending;assert.equal(view.editor.hidden,true);assert.equal(view.chat.hidden,false);assert.equal(view.chat.elements.message.value,'Unsent buyer text');assert.equal(view.chat.elements.files.files,view.files);assert.equal(h.requests.length,1);
});

for(const action of ['ai-status','details'])test(`a later focused Brief ${action} view is not replaced by an earlier pending document`,async t=>{
  const h=documentRead(),view=brief(t,{onSourceIntent:h.sourceOpened});h.context.goalFirst=view.controller;
  const pending=h.click();await view.click(action);const html=view.editor.innerHTML;
  h.resolve(document(h.id));await pending;assert.equal(view.editor.innerHTML,html);assert.match(html,action==='ai-status'?/AI assistance/:/Brief &amp; case details/);assert.equal(h.requests.length,1);assert.deepEqual(h.errors,[]);
});

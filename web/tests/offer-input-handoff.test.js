import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import vm from 'node:vm';

// Actual submit/mutation/retention handlers; only browser surfaces and transport are doubles.
const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness({method='deterministic',refresh,upload,goal={input_state:'ready',control_state:'active'}}={}) {
  const requests=[],uploads=[],refreshes=[],errors=[],notices=[],storage=new Map();
  const elements={supplier_id:{value:'supplier',options:[]},document_id:{value:'',options:[]},instruction:{value:'Keep every condition.\nDo not assume installation responsibility.'},method:{value:method},retain_diagnostics:{value:'on',checked:true},file:{value:{size:10}},image_pages:{value:'2'},new_supplier_name:{value:''}};
  for(const field of ['supplier_id','document_id'])elements[field].add=option=>{elements[field].options.push(option);if(option.selected)elements[field].value=option.value;};
  const primary={dataset:{},disabled:false,isConnected:true,textContent:'Review offer',classList:{contains:()=>false}};
  const fresh={...primary,dataset:{newOfferReview:''},hidden:true};
  const status={textContent:''},uploadStatus={textContent:''},usage={hidden:true},diagnostic={hidden:true};
  const form={id:'agent-document-form',dataset:{unsaved:'true'},isConnected:true,elements,classList:{contains:()=>false},contains:()=>false,querySelectorAll:()=>[],querySelector:selector=>({
    '[data-new-offer-review]':fresh,'[data-submit-offer-review]':primary,'[data-offer-review-status]':status,'.agent-upload-status':uploadStatus,'[data-offer-review-usage]':usage,'[data-offer-diagnostic]':diagnostic,
  })[selector]};
  const host={querySelectorAll:selector=>selector.startsWith('button')?[primary,fresh]:[],querySelector:()=>null};
  let state;
  const context=vm.createContext({document:{getElementById:id=>({'tab-content':host,'agent-document-form':form})[id]},
    window:{sessionStorage:{getItem:key=>storage.get(key)??null,setItem:(key,value)=>storage.set(key,value)},confirm:()=>true},
    history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],crypto:{randomUUID},
    FormData:class{constructor(form){this.values=Object.fromEntries(Object.entries(form.elements).map(([name,field])=>[name,field.value]));}get(key){return this.values[key];}},
    Option:class{constructor(text,value,_default,selected){Object.assign(this,{text,value,selected,dataset:{}});}},
    api:{uploadDocument:async(id,file,options)=>{uploads.push({id,file,options});await upload?.(state);return{id:'uploaded',filename:'authored.pdf'};},
      analyseAgent:async(id,agent,body)=>{requests.push({id,agent,...body});return{id:'analysis'};},
      finalizeGoalInputs:()=>{throw Error('Buyer input selection must never be automated');},controlGoal:()=>{throw Error('Case resume must never be automated');}},
    errors,notices,
    refreshHook:async()=>{refreshes.push({unsaved:form.dataset.unsaved,attempt:storage.get('saqr.offerReview:case')});if(refresh)return refresh(state);state.current.goal_first={...state.current.goal_first,input_state:'awaiting_inputs'};return true;},
  });
  vm.runInContext(source+'\nshowError=error=>errors.push(error.message);refreshCurrent=async()=>refreshHook();toast=message=>notices.push(message);showAgentPending=()=>{};setGoalBusy=()=>{};goalFirst={submit:async()=>false};this.h={state,contentSubmit,restoreOfferReviewForm};',context);
  state=context.h.state;state.current={id:'case',...(goal?{goal_first:goal}:{})};state.page='case';state.tab='agent-comparison';state.dirty=true;
  return {...context.h,context,form,elements,status,uploadStatus,requests,uploads,refreshes,errors,notices,storage,
    submit:()=>context.h.contentSubmit({preventDefault(){},target:form,submitter:primary})};
}

for(const method of ['ai','deterministic'])test(`${method} upload pauses before analysis and retains full saved review`,async()=>{
  const h=harness({method});await h.submit();
  assert.equal(h.uploads.length,1);assert.equal(h.requests.length,0);assert.deepEqual(h.errors,[]);
  assert.equal(h.refreshes.length,1);assert.equal(h.refreshes[0].unsaved,undefined);
  const saved=JSON.parse(h.storage.get('saqr.offerReview:case'));
  assert.match(saved.request_key,/^analysis-/);assert.equal(saved.inputs.document_id,'uploaded');assert.equal(saved.inputs.supplier_id,'supplier');
  assert.equal(saved.inputs.instruction,h.elements.instruction.value);
  assert.equal(saved.inputs.method,method==='deterministic'?'deterministic':undefined);
  assert.equal(saved.inputs.retain_diagnostics,method==='ai'?true:undefined);
  assert.equal(h.elements.file.value,'');assert.equal(h.elements.image_pages.value,'');assert.equal(h.elements.document_id.value,'uploaded');
  assert.equal(h.form.dataset.unsaved,undefined);assert.equal(h.state.dirty,false);
  assert.match(h.status.textContent,/Use these documents/);assert.match(h.status.textContent,/Review offer/);
});

test('explicitly finalized inputs continue the same saved review once without another upload',async()=>{
  const h=harness();await h.submit();const saved=h.storage.get('saqr.offerReview:case');
  assert.equal(h.requests.length,0);
  h.state.current.goal_first.input_state='ready';
  await h.submit();
  assert.equal(h.uploads.length,1);assert.equal(h.requests.length,1);
  assert.equal(h.requests[0].request_key,JSON.parse(saved).request_key);assert.equal(h.storage.get('saqr.offerReview:case'),saved);
  assert.equal(h.requests[0].document_id,'uploaded');assert.equal(h.requests[0].method,'deterministic');
});

for(const kind of ['failed','not-current','case-changed','newer-edits'])test(`refresh ${kind} cannot dispatch after saving an uploaded original`,async()=>{
  const h=harness({refresh:state=>{
    if(kind==='failed')throw Error('Current case read failed');
    if(kind==='not-current')return false;
    if(kind==='case-changed'){state.current={id:'different',goal_first:{input_state:'ready',control_state:'active'}};state.openEpoch++;}
    if(kind==='newer-edits'){state.editEpoch++;state.dirty=true;}
    return true;
  }});
  await h.submit();assert.equal(h.requests.length,0);assert.equal(h.uploads.length,1);
  assert.equal(JSON.parse(h.storage.get('saqr.offerReview:case')).inputs.document_id,'uploaded');
  if(kind==='failed')assert.match(h.errors[0],/Current case read failed/);
  else assert.equal(h.notices.length,0);
  if(kind==='newer-edits')assert.equal(h.state.dirty,true);
});

test('navigation during upload retains original-case input without refreshing or dispatching another case',async()=>{
  const h=harness({upload:state=>{state.current={id:'different'};state.openEpoch++;}});
  await h.submit();assert.equal(h.requests.length,0);assert.equal(h.refreshes.length,0);
  assert.equal(JSON.parse(h.storage.get('saqr.offerReview:case')).inputs.document_id,'uploaded');
  assert.equal(h.storage.has('saqr.offerReview:different'),false);
});

test('paused saved input uses native resume instruction without automatic resume or analysis',async()=>{
  const h=harness({goal:{input_state:'ready',control_state:'paused'},refresh:()=>true});
  h.elements.file.value='';h.elements.image_pages.value='';h.elements.document_id.value='existing';
  await h.submit();assert.equal(h.requests.length,0);assert.equal(h.uploads.length,0);assert.match(h.status.textContent,/Resume this case/);
});

test('non-goal upload keeps existing single-analysis behavior',async()=>{
  const h=harness({goal:null,refresh:()=>true});await h.submit();
  assert.equal(h.uploads.length,1);assert.equal(h.requests.length,1);
});

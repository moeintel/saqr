import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import vm from 'node:vm';
import {renderAgentWorkspace} from '../src/agents/workspace.js';

// Run the actual submit/mutation/click handlers; only browser surfaces and transport are doubles.
function handlers({storage=new Map(),analyse,confirm=true}={}) {
  const requests=[],errors=[],confirmations=[],refreshMarkers=[];
  const elements={supplier_id:{value:'supplier',options:[]},document_id:{value:'document',options:[]},instruction:{value:'Review this offer'},file:{value:''},new_supplier_name:{value:''}};
  for(const name of ['supplier_id','document_id']) elements[name].add=option=>{elements[name].options.push(option);if(option.selected)elements[name].value=option.value;};
  const freshButton={hidden:true,dataset:{newOfferReview:''},classList:{contains:()=>false},textContent:'Start a new review',isConnected:true};
  const status={textContent:''},uploadStatus={textContent:''};
  const form={id:'agent-document-form',dataset:{},contains:()=>false,elements,classList:{contains:()=>false},querySelectorAll:()=>[],querySelector:selector=>({
    '[data-new-offer-review]':freshButton,'[data-offer-review-status]':status,'.agent-upload-status':uploadStatus,
  })[selector]};
  const host={querySelectorAll:()=>[],querySelector:()=>null};
  const ctx=vm.createContext({
    document:{getElementById:id=>({'tab-content':host,'agent-document-form':form})[id]},
    window:{sessionStorage:{getItem:key=>storage.get(key)??null,setItem:(key,value)=>storage.set(key,value)},confirm:message=>{confirmations.push(message);return confirm;}},
    history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],crypto:{randomUUID},
    FormData:class{constructor(form){this.values=Object.fromEntries(Object.entries(form.elements).map(([key,element])=>[key,element.value]));}get(key){return this.values[key];}},
    Option:class{constructor(text,value,_default,selected){Object.assign(this,{text,value,selected,dataset:{}});}},
    api:{analyseAgent:async(id,agent,body)=>{requests.push({id,agent,...body});return analyse?.(body)??{id:'analysis'};},uploadDocument:async()=>({id:'uploaded',filename:'synthetic.txt'}),addSupplier:async()=>({id:'added-supplier',name:'Synthetic supplier'})},
    errors,refreshMarkers,
  });
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nshowError=error=>errors.push(error.message);refreshCurrent=async()=>refreshMarkers.push(document.getElementById("agent-document-form").dataset.unsaved);toast=()=>{};this.h={state,contentSubmit,restoreOfferReviewForm};',ctx);
  ctx.h.state.current={id:'case'};ctx.h.state.page='case';
  return {...ctx.h,form,host,refreshMarkers,elements,status,freshButton,requests,errors,storage,confirmations,ctx,
    submit:({fresh=false}={})=>ctx.h.contentSubmit({preventDefault(){},target:form,submitter:fresh?freshButton:undefined})};
}

test('a saved document review clears its own draft before refresh and retains its retry identity',async()=>{
  const h=handlers();h.form.dataset.unsaved='true';h.state.dirty=true;
  await h.submit();
  assert.deepEqual(h.refreshMarkers,[undefined]);
  assert.equal(h.form.dataset.unsaved,undefined);
  assert.equal(h.state.dirty,false);
  assert.equal(h.requests.length,1);
  assert.ok(h.storage.get('saqr.offerReview:case').includes(h.requests[0].request_key));
});

test('an unsuccessful document review retains its unsaved draft and original request',async()=>{
  const h=handlers({analyse:()=>{throw Error('Uncertain reply; retry this saved request');}});
  h.form.dataset.unsaved='true';h.state.dirty=true;
  await h.submit();
  assert.equal(h.form.dataset.unsaved,'true');
  assert.equal(h.state.dirty,true);
  assert.deepEqual(h.refreshMarkers,[]);
  assert.ok(h.storage.get('saqr.offerReview:case').includes(h.requests[0].request_key));
});

test('a different unsaved form still blocks document review without erasing either draft',async()=>{
  const h=handlers();h.form.dataset.unsaved='true';h.state.dirty=true;
  h.host.querySelectorAll=selector=>selector.includes('[data-unsaved')?[{id:'other-unsaved-form'}]:[];
  await h.submit();
  assert.equal(h.requests.length,0);
  assert.equal(h.form.dataset.unsaved,'true');
  assert.equal(h.state.dirty,true);
});

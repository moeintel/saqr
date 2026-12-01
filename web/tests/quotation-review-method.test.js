import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import vm from 'node:vm';
import {renderAgentWorkspace} from '../src/agents/workspace.js';

// Run the actual submit/mutation/click handlers; only browser surfaces and transport are doubles.
function handlers({storage=new Map(),analyse,confirm=true}={}) {
  const requests=[],errors=[],confirmations=[];
  const elements={supplier_id:{value:'supplier',options:[]},document_id:{value:'document',options:[]},instruction:{value:'Review this offer'},file:{value:''},new_supplier_name:{value:''}};
  elements.method={value:'ai'};
  elements.retain_diagnostics={value:'',checked:false};
  for(const name of ['supplier_id','document_id']) elements[name].add=option=>{elements[name].options.push(option);if(option.selected)elements[name].value=option.value;};
  const freshButton={hidden:true,dataset:{newOfferReview:''},classList:{contains:()=>false},textContent:'Start a new review',isConnected:true};
  const status={textContent:''},uploadStatus={textContent:''};
  const form={id:'agent-document-form',dataset:{},elements,classList:{contains:()=>false},querySelectorAll:()=>[],querySelector:selector=>({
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
    errors,
  });
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nshowError=error=>errors.push(error.message);refreshCurrent=async()=>{};toast=()=>{};this.h={state,contentSubmit,restoreOfferReviewForm};',ctx);
  ctx.h.state.current={id:'case'};ctx.h.state.page='case';
  return {...ctx.h,form,elements,status,freshButton,requests,errors,storage,confirmations,ctx,
    submit:({fresh=false}={})=>ctx.h.contentSubmit({preventDefault(){},target:form,submitter:fresh?freshButton:undefined})};
}

test('deterministic selection uses a distinct retained request without enabling AI diagnostics',async()=>{
  const h=handlers();h.elements.method.value='deterministic';h.elements.retain_diagnostics.value='on';
  await h.submit();
  assert.equal(h.requests[0].method,'deterministic');
  assert.equal(h.requests[0].retain_diagnostics,undefined);
  h.elements.method.value='ai';await h.submit();
  assert.equal(h.requests.length,1);assert.match(h.errors.at(-1),/retained inputs/);
});

test('diagnostic opt-in and method are restored after a reload',async()=>{
  const h=handlers();h.elements.retain_diagnostics.value='on';await h.submit();
  assert.equal(h.requests[0].retain_diagnostics,true);
  const reopened=handlers({storage:h.storage});reopened.restoreOfferReviewForm();
  assert.equal(reopened.elements.method.value,'ai');
  assert.equal(reopened.elements.retain_diagnostics.checked,true);
});


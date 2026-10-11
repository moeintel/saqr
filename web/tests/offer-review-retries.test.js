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

test('a lost response retries the same review and reuses its completed result',async()=>{
  const results=new Map();let work=0,lost=false;
  const h=handlers({analyse:async body=>{
    if(results.has(body.request_key))return results.get(body.request_key);
    const result={id:`analysis-${++work}`};results.set(body.request_key,result);
    if(!lost){lost=true;throw new Error('Response lost after the server saved its result');}
    return result;
  }});
  await h.submit();assert.equal(h.errors.length,1);assert.equal(h.state.busy,false);
  await h.submit();
  assert.equal(h.requests.length,2);assert.equal(work,1);
  assert.equal(h.requests[0].request_key,h.requests[1].request_key);
  assert.equal(h.freshButton.hidden,false);
  assert.match(h.status.textContent,/retries the same review/);
});

test('a browser reload restores retained inputs and retries with the same key',async()=>{
  const storage=new Map();
  const first=handlers({storage,analyse:()=>{throw new Error('Response lost');}});
  await first.submit();
  const reopened=handlers({storage});
  reopened.elements.document_id.value='';reopened.elements.instruction.value='Different default focus';
  reopened.elements.document_id.options=[{dataset:{owner:'supplier'},disabled:true},{dataset:{owner:'another'},disabled:false}];
  reopened.restoreOfferReviewForm();
  assert.equal(reopened.elements.document_id.value,'document');
  assert.equal(reopened.elements.instruction.value,'Review this offer');
  assert.equal(reopened.elements.document_id.options[0].disabled,false);
  assert.equal(reopened.elements.document_id.options[1].disabled,true);
  await reopened.submit();
  assert.equal(reopened.requests[0].request_key,first.requests[0].request_key);
});

for(const field of ['supplier_id','document_id','instruction'])test(`changed ${field} cannot silently replay an older review`,async()=>{
  const h=handlers();await h.submit();
  h.elements[field].value='changed';
  await h.submit();
  assert.equal(h.requests.length,1);assert.match(h.errors.at(-1),/retained inputs/);
});

test('choosing a new file requires a deliberate fresh review before uploading',async()=>{
  const h=handlers();await h.submit();let uploaded=0;
  h.ctx.api.uploadDocument=async()=>{uploaded++;return {id:'new-document'};};
  h.elements.file.value={size:10};
  await h.submit();
  assert.equal(uploaded,0);assert.equal(h.requests.length,1);
  assert.match(h.errors.at(-1),/Start a new review/);
});

test('a deliberate fresh review gets a new key and uses the changed inputs',async()=>{
  const h=handlers();await h.submit();
  h.elements.instruction.value='Check payment terms';
  await h.submit({fresh:true});
  assert.equal(h.requests.length,2);
  assert.notEqual(h.requests[0].request_key,h.requests[1].request_key);
  assert.equal(h.requests[1].instruction,'Check payment terms');
  assert.equal(h.confirmations.length,1);assert.match(h.confirmations[0],/may add cost/);
  await h.submit();assert.equal(h.requests[2].request_key,h.requests[1].request_key);
});

test('cancelling a fresh review leaves the old key and work untouched',async()=>{
  const h=handlers({confirm:false});await h.submit();
  const before=h.storage.get('saqr.offerReview:case');h.state.dirty=true;
  await h.submit({fresh:true});
  assert.equal(h.requests.length,1);assert.equal(h.storage.get('saqr.offerReview:case'),before);
  assert.equal(h.state.dirty,true);assert.equal(h.state.busy,false);
});

test('failed and interrupted reviews retain their keys until a deliberate fresh attempt',async()=>{
  let fail=true;
  const h=handlers({analyse:()=>{if(fail)throw new Error('Request failed or was interrupted');return {id:'analysis'};}});
  await h.submit();await h.submit();
  assert.equal(h.requests[0].request_key,h.requests[1].request_key);
  fail=false;await h.submit({fresh:true});
  assert.notEqual(h.requests[2].request_key,h.requests[0].request_key);
});

test('a second submit while a request is pending cannot start more work',async()=>{
  let finish;
  const h=handlers({analyse:()=>new Promise(resolve=>{finish=resolve;})});
  const pending=h.submit();await h.submit();
  assert.equal(h.requests.length,1);assert.equal(h.state.busy,true);
  finish({id:'analysis'});await pending;assert.equal(h.state.busy,false);
});

test('new supplier and uploaded document identifiers are retained for a retry',async()=>{
  const h=handlers({analyse:()=>{throw new Error('Response lost');}});
  h.elements.supplier_id.value='new';h.elements.new_supplier_name.value='Synthetic supplier';h.elements.document_id.value='';h.elements.file.value={size:10};
  await h.submit();await h.submit();
  assert.equal(h.requests.length,2);
  assert.equal(h.requests[0].supplier_id,'added-supplier');assert.equal(h.requests[0].document_id,'uploaded');
  assert.equal(h.requests[0].request_key,h.requests[1].request_key);
});

for(const failure of ['read','write'])test(`unavailable storage during ${failure} stops work before a provider request`,async()=>{
  const h=handlers();
  h.ctx.window.sessionStorage[failure==='read'?'getItem':'setItem']=()=>{throw new Error('Storage unavailable');};
  await h.submit();
  assert.equal(h.requests.length,0);assert.match(h.errors[0],/storage/i);
});

test('corrupt browser data needs an explicit fresh review rather than silently changing keys',async()=>{
  const h=handlers({storage:new Map([['saqr.offerReview:case','{invalid']])});
  h.restoreOfferReviewForm();assert.equal(h.freshButton.hidden,false);
  await h.submit();assert.equal(h.requests.length,0);
  await h.submit({fresh:true});assert.equal(h.requests.length,1);assert.equal(h.confirmations.length,1);
});

test('different cases retain independent review attempts',async()=>{
  const storage=new Map(),first=handlers({storage}),second=handlers({storage});
  await first.submit();second.state.current={id:'another-case'};await second.submit();
  assert.equal(storage.size,2);assert.notEqual(first.requests[0].request_key,second.requests[0].request_key);
});

test('the fresh review control is explicit and remains disabled for a stopped case',()=>{
  const data={id:'case',title:'Synthetic',status:'stopped',suppliers:[],documents:[],requirements:{requirements:[]},questions:[],evidence:[],quotations:[],agent_analyses:[]};
  const html=renderAgentWorkspace(data,'comparison');
  assert.match(html,/<button[^>]*data-new-offer-review[^>]*disabled[^>]*>Start a new review/);
  assert.match(html,/data-offer-review-status aria-live="polite"/);
});

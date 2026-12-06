import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import vm from 'node:vm';
import {api} from '../src/api.js';
import {renderAgentWorkspace} from '../src/agents/workspace.js';

const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
const withheld=(reason='verification_rejected')=>Object.assign(new Error('The proposed questions were withheld.'),{status:409,code:'commercial_questions_withheld',reviewReason:reason,raw_check:'Do not retain model output'});
function harness({storage=new Map(),analyse=()=>{throw withheld();},confirm=true}={}) {
  const requests=[],errors=[],confirmations=[],uploads=[];
  const elements={supplier_id:{value:'supplier',options:[]},document_id:{value:'document',options:[]},instruction:{value:'Original buyer focus'},method:{value:'ai'},file:{value:''},new_supplier_name:{value:''}};
  elements.document_id.add=option=>{elements.document_id.options.push(option);elements.document_id.value=option.value;};
  const primary={dataset:{},disabled:false,isConnected:true,textContent:'Review offer',classList:{contains:()=>false}};
  const fresh={...primary,dataset:{newOfferReview:''},hidden:true,textContent:'Start a new review'};
  const status={textContent:'',scrolls:0,scrollIntoView(){this.scrolls++;}},usage={hidden:true},uploadStatus={};
  const form={id:'agent-document-form',dataset:{unsaved:'true'},isConnected:true,elements,classList:{contains:()=>false},contains:()=>false,querySelectorAll:()=>[],querySelector:selector=>({
    '[data-new-offer-review]':fresh,'[data-submit-offer-review]':primary,'[data-offer-review-status]':status,'[data-offer-review-usage]':usage,'.agent-upload-status':uploadStatus,
  })[selector]};
  const host={querySelectorAll:selector=>selector.startsWith('button')?[primary,fresh]:[],querySelector:()=>null};
  const context=vm.createContext({document:{getElementById:id=>({'tab-content':host,'agent-document-form':form})[id]},
    window:{sessionStorage:{getItem:key=>storage.get(key)??null,setItem:(key,value)=>storage.set(key,value)},confirm:message=>{confirmations.push(message);return confirm;}},
    history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],crypto:{randomUUID},
    FormData:class{constructor(form){this.values=Object.fromEntries(Object.entries(form.elements).map(([name,field])=>[name,field.value]));}get(key){return this.values[key];}},
    Option:class{constructor(text,value){Object.assign(this,{text,value,dataset:{}});}},
    api:{analyseAgent:async(id,agent,body)=>{requests.push({id,agent,...body});return analyse(body);},uploadDocument:async()=>{uploads.push('uploaded');return {id:'successor',filename:'readable.pdf'};}},errors,
  });
  vm.runInContext(source+'\nshowError=error=>errors.push(error.message);refreshCurrent=async()=>{};toast=()=>{};this.h={state,contentSubmit,restoreOfferReviewForm};',context);
  context.h.state.current={id:'case'};context.h.state.page='case';context.h.state.dirty=true;
  return {...context.h,context,form,elements,primary,fresh,status,usage,requests,errors,confirmations,uploads,storage,submit:({newReview=false}={})=>context.h.contentSubmit({preventDefault(){},target:form,submitter:newReview?fresh:primary})};
}

test('typed withholding freezes the same key, publishes no result and survives reload without dispatch',async()=>{
  const h=harness();await h.submit();
  assert.equal(h.requests.length,1);assert.equal(h.primary.disabled,true);assert.equal(h.status.scrolls,1);assert.equal(h.form.dataset.unsaved,'true');
  assert.match(h.status.textContent,/Questions withheld/);assert.match(h.status.textContent,/did not pass/);assert.match(h.status.textContent,/Deterministic fallback/);
  assert.equal(h.usage.hidden,false);assert.equal(h.usage.href,'/?view=usage&case_id=case');
  const saved=JSON.parse(h.storage.get('saqr.offerReview:case'));
  assert.equal(saved.review_status,'withheld');assert.equal(saved.withheld_reason,'verification_rejected');
  assert.doesNotMatch(JSON.stringify(saved),/Do not retain model output/);
  await h.submit();assert.equal(h.requests.length,1);
  const reloaded=harness({storage:h.storage});reloaded.restoreOfferReviewForm();
  assert.equal(reloaded.primary.disabled,true);await reloaded.submit();assert.equal(reloaded.requests.length,0);
  assert.equal(JSON.parse(h.storage.get('saqr.offerReview:case')).request_key,saved.request_key);
});

test('fallback is explicit, gets a new key and preserves the full earlier input without model output',async()=>{
  const h=harness({analyse:body=>{if(body.method!=='deterministic')throw withheld('source_reading_unresolved');return {id:'fallback'};}});
  await h.submit();const old=JSON.parse(h.storage.get('saqr.offerReview:case'));
  h.elements.method.value='deterministic';await h.submit();assert.equal(h.requests.length,1);
  await h.submit({newReview:true});assert.equal(h.requests.length,2);
  assert.equal(h.requests[1].method,'deterministic');assert.notEqual(h.requests[1].request_key,old.request_key);
  assert.match(h.confirmations[0],/No AI request will be sent/);
  const historical=JSON.parse(h.storage.get('saqr.offerReviewHistory:case:'+old.request_key));
  assert.deepEqual(historical,old);assert.equal(historical.inputs.instruction,'Original buyer focus');
  assert.equal(h.primary.disabled,false);assert.equal(h.state.dirty,false);
});

test('a readable successor is not uploaded until the buyer starts a fresh review',async()=>{
  const h=harness();await h.submit();h.elements.file.value={size:10};
  await h.submit();assert.equal(h.uploads.length,0);assert.equal(h.requests.length,1);
  await h.submit({newReview:true});assert.equal(h.uploads.length,1);assert.equal(h.requests.length,2);
  assert.equal(h.requests[1].document_id,'successor');assert.notEqual(h.requests[1].request_key,h.requests[0].request_key);
  assert.match(h.confirmations[0],/may add cost/);
});

test('cancelled fresh review and failed history storage cannot discard or dispatch another request',async()=>{
  const h=harness({confirm:false});await h.submit();const prior=h.storage.get('saqr.offerReview:case');
  await h.submit({newReview:true});assert.equal(h.requests.length,1);assert.equal(h.storage.get('saqr.offerReview:case'),prior);
  const failing=harness();await failing.submit();const old=failing.storage.get('saqr.offerReview:case');
  failing.context.window.sessionStorage.setItem=()=>{throw Error('Quota');};
  await failing.submit({newReview:true});assert.equal(failing.requests.length,1);assert.equal(failing.storage.get('saqr.offerReview:case'),old);
});

test('untyped and uncertain errors retain their existing same-key retry behavior',async()=>{
  for(const error of [new Error('Response lost'),Object.assign(new Error('Conflict'),{status:409,code:'other_conflict'})]){
    const h=harness({analyse:()=>{throw error;}});await h.submit();await h.submit();
    assert.equal(h.requests.length,2);assert.equal(h.requests[0].request_key,h.requests[1].request_key);
    assert.equal(h.primary.disabled,false);assert.equal(h.status.scrolls,0);assert.equal(JSON.parse(h.storage.get('saqr.offerReview:case')).review_status,undefined);
  }
});

test('API forwards the typed reason only and help explains the separately accounted check',async t=>{
  const previous=globalThis.fetch,priorDocument=globalThis.document;t.after(()=>{globalThis.fetch=previous;globalThis.document=priorDocument;});
  globalThis.document={cookie:''};
  globalThis.fetch=async()=>({ok:false,status:409,json:async()=>({code:'commercial_questions_withheld',reason:'source_reading_unresolved',detail:'Withheld'})});
  await assert.rejects(api.analyseAgent('case','comparison',{}),error=>error.reviewReason==='source_reading_unresolved');
  globalThis.fetch=async()=>({ok:false,status:409,json:async()=>({code:'other_conflict',reason:'private checker body',detail:'Conflict'})});
  await assert.rejects(api.analyseAgent('case','comparison',{}),error=>error.reviewReason===undefined);
  const html=renderAgentWorkspace({id:'case',status:'active',suppliers:[],documents:[],requirements:{requirements:[]},questions:[],evidence:[],quotations:[],agent_analyses:[]},'comparison');
  assert.match(html,/separate accounted source and usefulness check/);assert.match(html,/cost even if questions are withheld/);assert.match(html,/After questions are withheld, deterministic fallback runs only when you select it/);assert.match(html,/data-offer-review-usage hidden target="_blank" rel="noopener"/);
});

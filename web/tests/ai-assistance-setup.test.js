import test from 'node:test';
import assert from 'node:assert/strict';
import {bindAiSetup,renderAiSetup} from '../src/agents/ai-setup.js';
import {renderAgentConversation} from '../src/agents/workspace.js';
import {renderAssistanceStatus, conversationFailure, sendOnEnter} from '../src/agents/conversation.js';
import {badgeConnections} from '../src/agents/badges.js';

const blocked={can_send:false,label:'AI work paused',blockers:[
  {code:'dispatch_paused',title:'AI work paused',detail:'Review Operations before sending.',action:'operations'},
  {code:'provider_permission',title:'Case data needs approval',detail:'A Data Owner must review this use.',action:'permission'},
],permission_review:{provider:'model.example',model:'test-model',task:'agent_conversation',can_approve:true}};
const data={id:'fixture-case',description:'A constructed request',status:'active',suppliers:[],agent_conversations:[],ai_assistance:blocked};

test('configured provider never overrides a blocked case; draft remains editable',()=>{
  const html=renderAgentConversation(data,'brief',{model_configured:true});
  assert.match(html,/AI work paused/);assert.match(html,/Review AI setup · 2 items/);
  assert.match(html,/class="chat-send"[^>]*disabled/);
  assert.doesNotMatch(html,/<textarea[^>]*disabled/);
  assert.equal(badgeConnections({model_configured:true,ai_assistance:blocked}).model.state,'AI work paused');
  assert.equal(badgeConnections({model_configured:true}).model.tone,'limited');
});

test('unknown setup fails closed while locally checked setup enables send',()=>{
  assert.match(renderAgentConversation({...data,ai_assistance:null},'brief'),/class="chat-send"[^>]*disabled/);
  const ready={can_send:true,label:'Setup checked',blockers:[]};
  assert.doesNotMatch(renderAgentConversation({...data,ai_assistance:ready},'brief'),/class="chat-send"[^>]*disabled/);
  assert.match(renderAssistanceStatus(ready),/not|checked|passed/i);
  const setup=renderAiSetup(ready,'An existing case with request history');
  assert.match(setup,/Local setup checks passed\. Checking setup does not contact the receiving service\./);
  assert.doesNotMatch(setup,/The receiving service has not been called/);
});

test('Enter cannot bypass a setup-disabled send button',()=>{
  let sent=0,prevented=0;
  const form={id:'agent-conversation-form',querySelector:()=>({disabled:true}),reportValidity:()=>true,requestSubmit:()=>sent++};
  const event={key:'Enter',target:{tagName:'TEXTAREA',form},preventDefault:()=>prevented++};
  assert.equal(sendOnEnter(event),false);assert.equal(sent,0);assert.equal(prevented,1);
});

test('permission form is explicit, scoped and restricted to Data Owners',()=>{
  const html=renderAiSetup(blocked,'Example <case>');
  assert.match(html,/Example &lt;case&gt;/);assert.match(html,/model\.example/);
  assert.match(html,/Approve this use only/);assert.match(html,/type="checkbox" required/);
  assert.doesNotMatch(html,/checked[ =>]|<option[^>]*value="168"/);
  assert.match(html,/does not increase spending limits or start AI work/);
  assert.match(html,/Nothing is sent or resumed automatically/);
  const reader=renderAiSetup({...blocked,permission_review:{...blocked.permission_review,can_approve:false}},'Example');
  assert.doesNotMatch(reader,/<form/);assert.match(reader,/current account cannot approve/);
});

test('known historical setup errors are readable without rewriting the stored error',()=>{
  const turn={error:"Paid model work is blocked by the case operating budget: 'SAQR_MODEL_INPUT_AED_PER_MILLION'."};
  const original=turn.error;
  assert.match(conversationFailure(turn),/AI prices were missing/);
  assert.doesNotMatch(conversationFailure(turn),/SAQR_MODEL_/);
  assert.equal(turn.error,original);
  assert.match(conversationFailure({error:'Unknown provider failure'}),/may still have a charge/);
});

test('draft and retry identity survive setup refresh; other unsaved edits prevent a redraw',async()=>{
  const {readFileSync}=await import('node:fs'),vm=await import('node:vm');
  const form={id:'research-prepare-form',elements:{message:{value:'Keep this exact wording'},max_requests:{value:'4'},minutes:{value:'2'}},dataset:{requestKey:'one-request',unsaved:'true'}};
  let otherEdits=[],refreshes=0;
  const nodes={[form.id]:form,'tab-content':{querySelectorAll:s=>s.includes('data-unsaved')?otherEdits:[],querySelector:()=>otherEdits.find(node=>node.id===form.id)},toast:{}};
  const ctx=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window:{scrollY:0,scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],sizeChatInput(){},setTimeout(){},clearTimeout(){},refreshed(){refreshes++;}});
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nupdateResearchSelection=()=>{};refreshCurrent=async()=>refreshed();this.h={state,captureView,restoreView,refreshAiSetup};',ctx);
  const view=ctx.h.captureView();nodes[form.id]={id:form.id,elements:{message:{value:''},max_requests:{value:'16'},minutes:{value:'15'}},dataset:{}};
  ctx.h.restoreView(view);
  assert.equal(nodes[form.id].elements.message.value,'Keep this exact wording');assert.equal(nodes[form.id].dataset.requestKey,'one-request');assert.equal(nodes[form.id].dataset.unsaved,'true');
  assert.equal(nodes[form.id].elements.max_requests.value,'4');assert.equal(nodes[form.id].elements.minutes.value,'2');
  otherEdits=[{id:'requirements-form'}];await ctx.h.refreshAiSetup();assert.equal(refreshes,0);
  otherEdits=[nodes[form.id]];await ctx.h.refreshAiSetup();assert.equal(refreshes,1);assert.equal(ctx.h.state.dirty,true);
});

test('sign-out invalidates an in-flight setup read and removes private dialog data',async()=>{
  const {bindAiSetup}=await import('../src/agents/ai-setup.js');
  let resolve,opened=0,removed=0,listener;
  const dialog={setAttribute(){},addEventListener(){},remove(){removed++;},showModal(){opened++;},querySelector(){return {focus(){}}}};
  const previous=globalThis.document;
  globalThis.document={createElement:()=>dialog,body:{append(){}},addEventListener:(_name,handler)=>listener=handler,removeEventListener:()=>listener=null};
  try{
    const binding=bindAiSetup({api:{getCase:()=>new Promise(r=>resolve=r)},getCase:()=>data,getTask:()=> 'agent_conversation',onError:()=>assert.fail('late response exposed an error')});
    listener({target:{closest:()=>({})}});binding.destroy();resolve({...data,title:'Private fixture'});
    await new Promise(r=>setImmediate(r));
    assert.equal(opened,0);assert.equal(removed,1);assert.equal(listener,null);assert.equal(dialog.innerHTML,undefined);
  }finally{globalThis.document=previous;}
});

function fixedSetup(t,{research=false,allowErrors=false}={}) {
  const previousDocument=globalThis.document,previousFormData=globalThis.FormData;
  t.after(()=>{globalThis.document=previousDocument;globalThis.FormData=previousFormData;});
  let selected={...data,title:'Constructed case',ai_assistance:{...blocked,permission_review:{...blocked.permission_review,source_digest:'a'.repeat(64),provider_binding:'b'.repeat(64)}}};
  selected.research_assistance={...selected.ai_assistance,permission_review:{...selected.ai_assistance.permission_review,task:'research_intake'}};
  let task=research?'research_intake':'agent_conversation',listener,form=null,focuses=0,refreshes=0,version=0,refreshOperation=async()=>{};const actions=[],handlers={},errors=[];
  const chatDraft={value:'Keep the unsent message',files:[{name:'unsent.txt'}]},error={hidden:true},heading={focus(){focuses++;}};
  const trigger={dataset:{},isConnected:true,focus(){focuses++;}},nav={value:'page',getAttribute(){return this.value;},setAttribute(_k,v){this.value=v;},removeAttribute(){this.value=null;}};
  const content={hidden:false},inspection={hidden:false},viewport={scrollTop:85,append(node){node.isConnected=true;}};
  const pane={dataset:{sheetView:'agent-saved-work'},querySelector:s=>s==='.sheet-viewport'?viewport:s==='#research-work-content,#agent-work-content'?content:inspection,querySelectorAll:()=>[nav]};
  const view={isConnected:false,hidden:true,setAttribute(){},addEventListener(type,handler){handlers[type]=handler;},remove(){this.isConnected=false;},
    set innerHTML(html){this.html=html;form=html.includes('id="ai-permission-form"')?{elements:{hours:{value:'1'},reason:{value:''},terms:{checked:false}},reportValidity:()=>true}:null;},
    querySelector(s){return s==='h2'?heading:s==='.form-error'?error:s==='#ai-permission-form'?form:s==='[name="reason"]'?form?.elements.reason:null;},
    querySelectorAll(){return form?Object.values(form.elements):[];}};
  globalThis.document={createElement:tag=>{assert.equal(tag,'section');return view;},querySelector:s=>s===(research?'#research-work-scroll':'#agent-work-scroll')?pane:s==='[data-ai-setup]'?trigger:null,
    addEventListener:(_type,handler)=>listener=handler,removeEventListener:()=>listener=null};
  globalThis.FormData=class {constructor(form){this.form=form;}get(name){const field=this.form.elements[name];return name==='terms'?(field.checked?'on':null):field.value;}};
  const api={async getCase(id){actions.push(['read',id]);return structuredClone(selected);},async approveProviderData(id,body){actions.push(['approval',id,body]);selected.ai_assistance={...selected.ai_assistance,can_send:true,blockers:[]};selected.research_assistance={...selected.research_assistance,can_send:true,blockers:[]};}};
  const binding=bindAiSetup({api,getCase:()=>selected,getTask:()=>task,getViewVersion:()=>version,refresh:async()=>{refreshes++;return refreshOperation();},navigate:destination=>actions.push(['navigate',destination]),onError:error=>{errors.push(error);if(!allowErrors)assert.fail(error.message);}});
  const flush=()=>new Promise(resolve=>setImmediate(resolve));
  return {api,binding,actions,view,chatDraft,content,inspection,viewport,pane,nav,error,handlers,errors,
    get form(){return form;},get selected(){return selected;},set selected(value){selected=value;},setTask:value=>task=value,
    interact(){version++;},setRefresh:operation=>refreshOperation=operation,
    refreshes:()=>refreshes,focuses:()=>focuses,async open(){listener({target:{closest:()=>trigger}});await flush();},
    async submit(){await handlers.submit({target:form,preventDefault(){},stopPropagation(){}});},flush};
}

for(const research of [false,true])test(`setup uses the retained ${research?'research':'specialist'} pane, with no modal or composer replacement`,async t=>{
    const h=fixedSetup(t,{research}),draft=h.chatDraft,files=draft.files;
    await h.open();assert.equal(h.binding.isOpen(),true);assert.equal(h.view.id,'agent-ai-setup-view');
    assert.equal(h.content.hidden,true);assert.equal(h.inspection.hidden,true);assert.equal(h.viewport.scrollTop,0);
    assert.equal(h.chatDraft,draft);assert.equal(h.chatDraft.files,files);assert.equal(h.chatDraft.value,'Keep the unsent message');
    assert.deepEqual(h.actions,[['read','fixture-case']]);assert.equal(h.pane.dataset.sheetView,'agent-ai-setup-view');
    assert.equal(h.binding.close(),true);assert.equal(h.content.hidden,false);assert.equal(h.inspection.hidden,false);
    assert.equal(h.viewport.scrollTop,85);assert.equal(h.pane.dataset.sheetView,'agent-saved-work');assert.equal(h.nav.value,'page');
    assert.equal(h.focuses(),2);h.binding.destroy();
});

test('review wording survives reopening only for the exact same case, task, data and service',async t=>{
  const h=fixedSetup(t);await h.open();h.form.elements.reason.value='A retained exact-snapshot review';h.form.elements.terms.checked=true;
  h.binding.close();await h.open();assert.equal(h.form.elements.reason.value,'A retained exact-snapshot review');assert.equal(h.form.elements.terms.checked,true);
  h.binding.close();h.selected.ai_assistance.permission_review.source_digest='c'.repeat(64);await h.open();
  assert.equal(h.form.elements.reason.value,'');assert.equal(h.form.elements.terms.checked,false);assert.equal(h.actions.filter(a=>a[0]==='approval').length,0);
});

test('setup approval keeps the exact native review payload and starts no inference or research',async t=>{
  const h=fixedSetup(t);await h.open();h.form.elements.reason.value='Reviewed the exact fixture case for one advisory use.';h.form.elements.terms.checked=true;
  await h.submit();const approval=h.actions.find(a=>a[0]==='approval');
  assert.deepEqual(approval,['approval','fixture-case',{tasks:['agent_conversation'],hours:1,reason:'Reviewed the exact fixture case for one advisory use.',terms_confirmed:true,expected_source_digest:'a'.repeat(64),expected_provider_binding:'b'.repeat(64)}]);
  assert.equal(h.refreshes(),1);assert.equal(h.binding.isOpen(),false);assert.equal(h.content.hidden,false);assert.equal(h.chatDraft.value,'Keep the unsent message');
  assert.deepEqual(h.actions.map(a=>a[0]),['read','approval']);
});

test('a case or task change withholds late setup reads and prevents stale approval submission',async t=>{
  const h=fixedSetup(t);let resolve;h.api.getCase=()=>new Promise(r=>resolve=r);const pending=h.open();
  h.selected={...h.selected,id:'another-case'};resolve({...data,title:'Withheld private case'});await pending;
  assert.equal(h.binding.isOpen(),false);assert.equal(h.view.html,undefined);
  h.api.getCase=async()=>structuredClone(h.selected);await h.open();h.setTask('research_intake');await h.submit();
  assert.match(h.error.textContent,/case or use changed/);assert.equal(h.actions.filter(a=>a[0]==='approval').length,0);
});

test('setup review input stays separate from native case edits and cannot use an expander',async t=>{
  const h=fixedSetup(t);await h.open();let stopped=0;h.handlers.input({stopPropagation(){stopped++;}});h.handlers.change({stopPropagation(){stopped++;}});
  assert.equal(stopped,2);assert.doesNotMatch(h.view.html,/<details|<summary|<dialog/);assert.match(h.view.html,/Back to work/);
});

test('late approval completion cannot reopen or refresh another selected case',async t=>{
  const h=fixedSetup(t);await h.open();let complete;h.api.approveProviderData=()=>new Promise(resolve=>complete=resolve);
  h.form.elements.reason.value='Reviewed this constructed case for one finite advisory use.';h.form.elements.terms.checked=true;
  const pending=h.submit();h.selected={...h.selected,id:'another-case'};complete();await pending;
  assert.equal(h.refreshes(),0);assert.deepEqual(h.actions,[['read','fixture-case']]);
});

test('a failed approval retains visible review wording and never retries',async t=>{
  const h=fixedSetup(t);await h.open();let attempts=0;
  h.api.approveProviderData=async()=>{attempts++;throw new Error('Connection interrupted; check the saved approval before another deliberate attempt.');};
  h.form.elements.reason.value='Keep this exact approval wording';h.form.elements.terms.checked=true;await h.submit();
  assert.equal(attempts,1);assert.equal(h.binding.isOpen(),true);assert.equal(h.error.hidden,false);
  assert.equal(h.form.elements.reason.value,'Keep this exact approval wording');assert.equal(h.refreshes(),0);
});

test('reopening after fixed work navigation returns to that latest view, not an older one',async t=>{
  const h=fixedSetup(t);await h.open();h.view.hidden=true;h.content.hidden=false;h.inspection.hidden=true;
  h.pane.dataset.sheetView='agent-current-work';h.viewport.scrollTop=17;
  await h.open();h.binding.close();assert.equal(h.pane.dataset.sheetView,'agent-current-work');
  assert.equal(h.viewport.scrollTop,17);assert.equal(h.inspection.hidden,true);assert.equal(h.content.hidden,false);
});

for(const outcome of ['success','error'])test(`typing before the initial setup ${outcome} response keeps chat ownership`,async t=>{
  const h=fixedSetup(t);let resolve,reject;h.api.getCase=()=>new Promise((ok,no)=>{resolve=ok;reject=no;});
  await h.open();h.chatDraft.value='Typed while setup was loading';h.interact();
  if(outcome==='success')resolve(structuredClone(h.selected));else reject(new Error('A stale setup read failed'));
  await h.flush();assert.equal(h.binding.isOpen(),false);assert.equal(h.view.html,undefined);
  assert.equal(h.content.hidden,false);assert.equal(h.chatDraft.value,'Typed while setup was loading');assert.equal(h.focuses(),0);
});

test('Back retires a delayed setup read while preserving exact approval wording for a deliberate reopen',async t=>{
  const h=fixedSetup(t);await h.open();h.form.elements.reason.value='Keep this exact reviewed scope';h.form.elements.terms.checked=true;h.form.elements.hours.value='8';
  let resolve;h.api.getCase=()=>new Promise(ok=>resolve=ok);await h.open();h.binding.close();resolve(structuredClone(h.selected));await h.flush();
  assert.equal(h.binding.isOpen(),false);assert.equal(h.content.hidden,false);
  h.api.getCase=async()=>structuredClone(h.selected);await h.open();
  assert.equal(h.form.elements.reason.value,'Keep this exact reviewed scope');assert.equal(h.form.elements.terms.checked,true);assert.equal(h.form.elements.hours.value,'8');
});

test('setup fields typed during a same-scope read remain exact after that read completes',async t=>{
  const h=fixedSetup(t);await h.open();let resolve;h.api.getCase=()=>new Promise(ok=>resolve=ok);await h.open();
  h.form.elements.reason.value='Review written while checking this same exact scope';h.form.elements.terms.checked=true;h.form.elements.hours.value='24';
  resolve(structuredClone(h.selected));await h.flush();assert.equal(h.binding.isOpen(),true);
  assert.equal(h.form.elements.reason.value,'Review written while checking this same exact scope');assert.equal(h.form.elements.terms.checked,true);assert.equal(h.form.elements.hours.value,'24');
});

for(const outcome of ['success','error'])test(`approval returns once and cannot reclaim chat after a delayed refresh ${outcome}`,async t=>{
  const h=fixedSetup(t);await h.open();h.form.elements.reason.value='Reviewed this exact case, receiving service and use.';h.form.elements.terms.checked=true;
  let resolve,reject;h.setRefresh(()=>new Promise((ok,no)=>{resolve=ok;reject=no;}));const pending=h.submit();await h.flush();
  assert.equal(h.binding.isOpen(),false);assert.equal(h.content.hidden,false);const focusCount=h.focuses();
  h.chatDraft.value='Typed after approval returned to work';h.interact();
  if(outcome==='success')resolve(false);else reject(new Error('A stale refresh failed'));
  await pending;assert.equal(h.binding.isOpen(),false);assert.equal(h.content.hidden,false);assert.equal(h.focuses(),focusCount);
  assert.equal(h.chatDraft.value,'Typed after approval returned to work');assert.deepEqual(h.actions.map(a=>a[0]),['read','approval']);assert.equal(h.errors.length,0);
});

test('Check again returns to work once without another setup read or focus theft',async t=>{
  const h=fixedSetup(t);await h.open();let finish;h.setRefresh(()=>new Promise(ok=>finish=ok));
  const pending=h.handlers.click({target:{closest:()=>({hasAttribute:name=>name==='data-ai-refresh',dataset:{}})},stopPropagation(){}});await h.flush();
  assert.equal(h.binding.isOpen(),false);const focusCount=h.focuses();h.chatDraft.value='A newer message';h.interact();finish();await pending;
  assert.equal(h.focuses(),focusCount);assert.equal(h.chatDraft.value,'A newer message');assert.deepEqual(h.actions,[['read','fixture-case']]);
});

test('a current failed approval still keeps its reason, terms and hours visible without retry',async t=>{
  const h=fixedSetup(t);await h.open();let attempts=0;h.api.approveProviderData=async()=>{attempts++;throw new Error('Approval could not be confirmed');};
  h.form.elements.reason.value='Exact review preserved on failed save';h.form.elements.terms.checked=true;h.form.elements.hours.value='8';await h.submit();
  assert.equal(h.form.elements.reason.value,'Exact review preserved on failed save');assert.equal(h.form.elements.terms.checked,true);assert.equal(h.form.elements.hours.value,'8');
  assert.equal(h.binding.isOpen(),true);assert.equal(h.error.textContent,'Approval could not be confirmed');assert.equal(attempts,1);
});

test('a same-case role or source interaction retires an initial setup read even with the same task',async t=>{
  const h=fixedSetup(t);let resolve;h.api.getCase=()=>new Promise(ok=>resolve=ok);await h.open();h.interact();resolve(structuredClone(h.selected));await h.flush();
  assert.equal(h.binding.isOpen(),false);assert.equal(h.focuses(),0);assert.equal(h.view.html,undefined);
});

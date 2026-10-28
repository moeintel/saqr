import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {bindGoalFirst} from '../src/cases/goal-first.js';

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const source=app.replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
const mark=app.slice(app.indexOf('  const markUnsaved = (event) => {'),app.indexOf('  $("tab-content").addEventListener("input", markUnsaved);'));

function composer(id='goal-chat-form',extras=[]){
  const message={name:'message',id:'draft-message',type:'textarea',value:'',defaultValue:'',readOnly:false,matches:()=>false},controls=[message,...extras];
  const form={id,dataset:{},elements:{message},querySelectorAll:()=>controls};
  for(const field of extras)if(field.name)form.elements[field.name]=field;
  for(const field of controls){field.closest=selector=>selector==='#goal-ai-form,#goal-ai-editor-form'?null:form;field.matches??=()=>false;}
  return form;
}
function harness(id='goal-chat-form',extras=[]){
  const form=composer(id,extras),forms=[form],notices=[],confirmations=[];
  const tab={querySelectorAll:s=>s.includes('data-unsaved')?forms.filter(f=>f.dataset.unsaved==='true'):[],querySelector:()=>null};
  const nodes={'tab-content':tab,'settings-dialog':{open:false},[id]:form};
  const document={getElementById:id=>nodes[id],activeElement:null};
  const window={scrollY:0,scrollTo(){},confirm:text=>(confirmations.push(text),false)};
  const context=vm.createContext({document,window,history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],sizeChatInput(){},updateResearchSelection(){}});
  vm.runInContext(source+'\n'+mark+'\nthis.h={state,mark:markUnsaved,markComposerUnsaved,adoptComposerDraft,captureView,restoreView,canNavigate,openAgentConversations};',context);
  // Replace rendering only; execute the real unsaved/navigation guard.
  context.notices=notices;
  vm.runInContext("toast=message=>notices.push(message);saveAgentStartDraft=()=>{};foldAgentWorkspace=async()=>null;showPage=page=>state.page=page;renderDeskAgent=()=>{};updateUrl=()=>{};focusAgentWorkspace=()=>{};updateResearchSelection=()=>{};",context);
  context.h.state.current={id:'case-one',goal_first:{}};context.h.state.page='case';context.h.state.deskAgent='brief';
  const input=(value,field=form.elements.message)=>{field.value=value;context.h.mark({target:field});};
  return {...context.h,context,form,forms,nodes,document,window,notices,confirmations,input};
}

for(const id of ['goal-chat-form','agent-conversation-form','research-prepare-form'])test(`${id}: type then clear permits real role navigation without an unsaved confirmation`,async()=>{
  const h=harness(id);h.input('A real unsent message');assert.equal(h.state.dirty,true);assert.equal(h.form.dataset.unsaved,'true');
  assert.equal(h.canNavigate(),false);assert.equal(h.confirmations.length,1);
  h.input('');assert.equal(h.state.dirty,false);assert.equal(h.form.dataset.unsaved,undefined);
  await h.openAgentConversations('research');assert.equal(h.state.deskAgent,'research');assert.equal(h.confirmations.length,1);assert.equal(h.state.page,'desk');
});

test('whitespace-only chat input has no new dirty contribution',()=>{
  const h=harness();h.input(' \n  ');assert.equal(h.state.dirty,false);assert.equal(h.form.dataset.unsaved,undefined);assert.equal(h.canNavigate(),true);
});

test('clearing text retains attachments until the actual file selection is also cleared',()=>{
  const file={name:'files',type:'file',files:[{name:'unsent.txt'}]},h=harness('goal-chat-form',[file]);
  h.input('Buyer note');h.input('');assert.equal(h.state.dirty,true);assert.equal(h.form.dataset.unsaved,'true');assert.equal(h.canNavigate(),false);
  file.files=[];h.mark({target:file});assert.equal(h.state.dirty,false);assert.equal(h.form.dataset.unsaved,undefined);
});

for(const name of ['max_requests','minutes'])test(`Research clearing text retains changed ${name} and only its actual reversal releases that contribution`,()=>{
  const limit={name,type:'number',value:'4',defaultValue:'4'},h=harness('research-prepare-form',[limit]);
  h.input('Research message');h.input('8',limit);h.input('');assert.equal(h.state.dirty,true);assert.equal(h.form.dataset.unsaved,'true');
  assert.equal(h.canNavigate(),false);h.input('4',limit);assert.equal(h.state.dirty,false);assert.equal(h.form.dataset.unsaved,undefined);
});

test('unchanged rendered Research limits do not keep an emptied composer dirty',()=>{
  const h=harness('research-prepare-form',[{name:'max_requests',type:'number',value:'4',defaultValue:'4'},{name:'minutes',type:'number',value:'15',defaultValue:'15'}]);
  h.input('A question');h.input('');assert.equal(h.state.dirty,false);assert.equal(h.canNavigate(),true);
});

test('a genuine intervening edit in another form keeps its dirty hold and blocks role navigation',async()=>{
  const h=harness(),other=composer('requirements-form');h.forms.push(other);h.nodes[other.id]=other;
  h.input('Buyer note');other.elements.message.value='A changed requirement';h.mark({target:other.elements.message});
  h.input('');assert.equal(h.form.dataset.unsaved,undefined);assert.equal(other.dataset.unsaved,'true');assert.equal(h.state.dirty,true);
  await h.openAgentConversations('research');assert.equal(h.state.deskAgent,'brief');assert.equal(h.confirmations.length,1);
});

test('a pre-existing unowned dirty hold is never cleared by an empty composer',()=>{
  const h=harness();h.state.dirty=true;h.input('Draft');h.input('');assert.equal(h.state.dirty,true);assert.equal(h.canNavigate(),false);
});

test('a newer genuine edit epoch keeps its dirty hold even without another remaining DOM marker',()=>{
  const h=harness(),other=composer('requirements-form');h.forms.push(other);
  h.input('Draft');other.elements.message.value='Another edit';h.mark({target:other.elements.message});delete other.dataset.unsaved;
  h.input('');assert.equal(h.state.dirty,true);assert.equal(h.canNavigate(),false);
});

test('an active unmarked fact or approval editor remains protected even when its composer is emptied',()=>{
  const h=harness();h.input('Draft');h.nodes['goal-case-editor']={hidden:false,querySelector:()=>({id:'goal-fact-form'})};
  h.input('');assert.equal(h.state.dirty,true);assert.equal(h.canNavigate(),false);
});

test('unsupported forms keep their existing unsaved behavior after their text is cleared',()=>{
  const h=harness('requirements-form');h.input('Changed rule');h.input('');assert.equal(h.state.dirty,true);assert.equal(h.form.dataset.unsaved,'true');
});

test('a failed restored conversation draft preserves its text/request identity and can later be deliberately emptied',()=>{
  const h=harness('agent-conversation-form');h.form.elements.message.value='Retained message after failure';h.form.dataset.requestKey='original-request';h.adoptComposerDraft(h.form,false);
  const view=h.captureView(),replacement=composer('agent-conversation-form');h.nodes[replacement.id]=replacement;h.forms.splice(0,1,replacement);h.state.dirty=false;
  h.restoreView(view);assert.equal(replacement.elements.message.value,'Retained message after failure');assert.equal(replacement.dataset.requestKey,'original-request');assert.equal(replacement.dataset.unsaved,'true');assert.equal(h.state.dirty,true);
  replacement.elements.message.value='';h.mark({target:replacement.elements.message});assert.equal(h.state.dirty,false);assert.equal(replacement.dataset.unsaved,undefined);
});

test('restoration preserves the ownership boundary of a draft captured alongside unrelated edits',()=>{
  const h=harness('agent-conversation-form'),other=composer('requirements-form');h.forms.push(other);
  h.input('Retained message');other.elements.message.value='Unrelated requirement';h.mark({target:other.elements.message});
  const view=h.captureView(),replacement=composer('agent-conversation-form');h.nodes[replacement.id]=replacement;h.forms.splice(0,h.forms.length,replacement);h.state.dirty=false;
  h.restoreView(view);replacement.elements.message.value='';h.mark({target:replacement.elements.message});assert.equal(h.state.dirty,true);assert.equal(h.canNavigate(),false);
});

test('a pending text reply keeps the changed Research limits protected through a passive remount',()=>{
  const max={name:'max_requests',type:'number',value:'4',defaultValue:'4'},h=harness('research-prepare-form',[max]);
  h.input('Research note');h.input('8',max);const view=h.captureView();
  const replacement=composer('research-prepare-form',[{name:'max_requests',type:'number',value:'4',defaultValue:'4'}]);h.nodes[replacement.id]=replacement;h.forms.splice(0,1,replacement);h.state.dirty=false;
  h.restoreView(view);assert.equal(replacement.elements.max_requests.value,'8');replacement.elements.message.value='';h.mark({target:replacement.elements.message});assert.equal(h.state.dirty,true);assert.equal(h.canNavigate(),false);
});

test('real Brief source inspection and Back between typing and clearing preserve the composer ownership',async t=>{
  const h=harness(),previousDocument=globalThis.document,previousWindow=globalThis.window;t.after(()=>{globalThis.document=previousDocument;globalThis.window=previousWindow;});
  const thread={hidden:false,scrollTop:75,scrollHeight:900,clientHeight:200,after(){}},editorForm={},back={setAttribute(){}},nav={setAttribute(){},removeAttribute(){}};
  const main={dataset:{},querySelector:s=>s==='#goal-thread-scroll'?thread:s==='#goal-chat-form'?h.form:null,querySelectorAll:()=>[h.form,editorForm],closest:()=>({querySelector:()=>nav})};
  const editor={hidden:true,innerHTML:'',setAttribute(){},addEventListener(){},focus(){},closest:()=>main,contains:node=>node===editorForm,
    querySelector(s){return s==='form'?(this.innerHTML.includes('<form')?editorForm:null):s==='header [data-goal-editor-close]'?back:null;}};
  h.nodes['goal-case-editor']=editor;h.document.createElement=()=>editor;h.document.activeElement={isConnected:true,focus(){}};h.document.querySelector=s=>s==='[data-goal-workspace] .goal-main'?main:s==='[data-goal-action="details"]'?nav:null;
  globalThis.document=h.document;globalThis.window=h.window;
  const controller=bindGoalFirst({api:new Proxy({},{get(){throw Error('Read-only source inspection cannot dispatch a native request');}}),getCase:()=>h.state.current,isDirty:()=>h.state.dirty,isBusy:()=>false,notice:message=>h.notices.push(message),onEditing:editable=>{if(editable){h.state.dirty=true;h.state.editEpoch++;}}});
  h.input('Unsent source-review note');
  for(let index=0;index<3;index++){controller.inspectSource('<h2>Exact retained source</h2>',h.document.activeElement);controller.closeEditor();assert.equal(h.form.elements.message.value,'Unsent source-review note');}
  h.input('');assert.equal(h.state.dirty,false);await h.openAgentConversations('research');assert.equal(h.state.deskAgent,'research');assert.deepEqual(h.confirmations,[]);
});

test('existing read-only, source-selection and exact AI-consent field exclusions stay untouched',()=>{
  const h=harness();
  for(const target of [{readOnly:true},{matches:()=>true},{matches:()=>false,closest:()=>({id:'goal-ai-editor-form'})}]){
    target.matches??=()=>false;target.closest??=()=>null;h.mark({target});
  }
  assert.equal(h.state.dirty,false);assert.equal(h.state.editEpoch,0);
});

test('the real reload guard prompts for a nonempty draft and stays quiet after its deliberate removal',()=>{
  const h=harness();let unload;
  h.window.addEventListener=(name,handler)=>{assert.equal(name,'beforeunload');unload=handler;};
  const start=app.indexOf('  window.addEventListener("beforeunload"'),end=app.indexOf('\n',start);
  vm.runInContext(app.slice(start,end),h.context);let prevented=0;
  h.input('Retained draft');const first={preventDefault(){prevented++;}};unload(first);assert.equal(prevented,1);assert.equal(first.returnValue,'');
  h.input('');const second={preventDefault(){prevented++;}};unload(second);assert.equal(prevented,1);assert.equal(second.returnValue,undefined);
});

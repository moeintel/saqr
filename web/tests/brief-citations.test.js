import {workingLimitsPanel} from './helpers/working-limits-panel.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderGoalWorkspace,bindGoalFirst} from '../src/cases/goal-first.js';
import {renderAdvisorySource} from '../src/agents/workspace.js';
import {renderDocumentSource,renderEvidenceSource} from '../src/components/source-inspector.js';

// Exact native source identities from the synthetic walkthrough; passages are authored test data.
const caseId='case_840d178a551d4782',statementIds=['statement_ba39adc08a534773','statement_f81ac67836a44176'];
function example(){
  const message='Which details should stay open?';
  return {id:caseId,status:'active',active_requirement_version:2,requirements:{requirements:[]},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],
    mandate:{allowed_actions:[],operating_budget:'0'},completion:{},ai_assistance:{can_send:false},brief_assistance:{can_send:false},
    agent_conversations:[{id:'reply-one',agent:'brief',message,reply:'Keep the budget open until the buyer decides.',status:'succeeded',source_ids:[caseId,...statementIds],created_at:'2026-10-28T00:00:03Z',model:{input_units:4098,output_units:366}}],
    goal_first:{original_goal:'Synthetic chair request <delivery> & assembly.',draft_version:4,input_version:1,confirmed_requirement_version:2,authority_state:'unconfigured',control_state:'active',input_state:'ready',
      facts:[],questions:[],preparations:[{status:'succeeded',created_at:'2026-10-28T00:00:02Z',result:{draft_version:4}}],
      statements:[{id:statementIds[0],body:message,created_at:'2026-10-28T00:00:00Z'},{id:statementIds[1],body:'The budget remains <undecided> & open.',created_at:'2026-10-28T00:00:01Z'}]}};
}

test('Brief retains the exact successful original-goal and two saved-message citations in its chat',()=>{
  const data=example(),before=JSON.stringify(data),html=renderGoalWorkspace(data);
  for(const id of [caseId,...statementIds])assert.match(html,new RegExp(`data-advisory-source="${id}"`));
  assert.equal((html.match(/data-advisory-source=/g)||[]).length,3);
  assert.match(html,/class="chat-sources"/);assert.match(html,/Source 1 ↗/);assert.match(html,/Source 3 ↗/);
  assert.match(html,/4,098 in · 366 out/);assert.equal(JSON.stringify(data),before);
  assert.doesNotMatch(html,/<dialog|<details|<summary|target="_blank"/);
});

test('Brief reuses exact source-kind dispatch and escapes citation attributes without guessing document IDs',()=>{
  const data=example(),evidenceId='evidence-"<&',documentId='document-"<&';
  data.evidence=[{id:evidenceId}];data.documents=[{id:documentId}];data.agent_conversations[0].source_ids=[caseId,statementIds[0],evidenceId,documentId];
  const html=renderGoalWorkspace(data);
  assert.match(html,/data-evidence="evidence-&quot;&lt;&amp;"/);assert.match(html,/data-document="document-&quot;&lt;&amp;"/);
  assert.doesNotMatch(html,/data-document="(?:case_|statement_)/);
  assert.doesNotMatch(html,/data-evidence="evidence-"<|data-document="document-"</);
});

test('removed and near-match Brief sources remain unavailable without fallback links',()=>{
  const data=example();data.goal_first.statements=data.goal_first.statements.slice(0,1);
  data.agent_conversations[0].source_ids=[statementIds[1],statementIds[0]+'x','case_840d178a551d478'];
  const html=renderGoalWorkspace(data);
  assert.equal((html.match(/unavailable in the current view/g)||[]).length,3);
  assert.doesNotMatch(html,/data-advisory-source=|data-document=|data-evidence=/);
});

test('pending and failed Brief replies expose no citations and retain their existing outcome messages',()=>{
  for(const changes of [{status:'pending'},{status:'failed'},{status:'failed',error:'Invalid reply from the configured service'},{status:'succeeded',error:'Publication did not complete'}]){
    const data=example();Object.assign(data.agent_conversations[0],changes);
    const html=renderGoalWorkspace(data);assert.doesNotMatch(html,/class="chat-sources"|data-advisory-source=/);
    if(changes.error){assert.match(html,/Your message and confirmed requirements are saved/);assert.match(html,/no retry starts automatically/);}
  }
});

test('stale Brief replies retain inspectable sources and the earlier-context warning',()=>{
  const data=example();data.agent_conversations[0].is_stale=true;
  const html=renderGoalWorkspace(data);assert.match(html,/data-advisory-source=/);assert.match(html,/Earlier context · review before reuse/);
});

function canvas(t){
  const priorDocument=globalThis.document,priorWindow=globalThis.window;t.after(()=>{globalThis.document=priorDocument;globalThis.window=priorWindow;});
  const data=example(),notices=[],pageCalls=[],holds=[],files=[{name:'unsent.txt'}],draft={value:'Unsent buyer wording',files};
  let focused=0,editorFocused=0,dirty=false;
  const trigger={isConnected:true,focus(){focused++;}},back={setAttribute(){}},form={},composer={hidden:false,draft};
  const thread={hidden:false,scrollTop:91,scrollHeight:800,clientHeight:200,after(node){this.editor=node;}};
  const nav={setAttribute(){},removeAttribute(){}},main={dataset:{},querySelector:s=>s==='#goal-thread-scroll'?thread:s==='#goal-chat-form'?composer:null,querySelectorAll:()=>[composer,form],closest:()=>({querySelector:()=>nav})};
  const limits=workingLimitsPanel(()=>[composer,form]);
  const editor={hidden:true,innerHTML:'',setAttribute(){},addEventListener(){},focus(){editorFocused++;},getBoundingClientRect:()=>({top:420}),contains:node=>node===form,closest:()=>main,
    querySelector(s){return s==='form'?(this.innerHTML.includes('<form')?form:null):s==='#working-limits-heading'?{focus(){}}:s==='header [data-goal-editor-close]'?back:null;}};
  const window={scrollY:1100,scrollTo(_x,y){this.scrollY=y;pageCalls.push(y);}};
  globalThis.document={activeElement:trigger,createElement:()=>editor,querySelector:s=>s==='#tab-content [data-chat-side-panel]'?limits.pane:s==='[data-goal-workspace] .goal-main'?main:s==='#workspace-header'?{getBoundingClientRect:()=>({bottom:114})}:s==='[data-goal-action="details"]'?nav:null};globalThis.window=window;
  const controller=bindGoalFirst({api:new Proxy({},{get(){throw Error('Source inspection cannot dispatch a native action');}}),getCase:()=>data,isBusy:()=>false,isDirty:()=>dirty,notice:message=>notices.push(message),onEditing:value=>holds.push(value)});
  return {controller,data,notices,pageCalls,holds,files,draft,trigger,back,thread,composer,editor,main,window,focused:()=>focused,editorFocused:()=>editorFocused,setDirty:value=>dirty=value};
}

test('Brief source inspection uses the existing fixed view and Back preserves chat, draft, file, focus and page position',t=>{
  const view=canvas(t),originalThread=view.thread,originalComposer=view.composer;
  assert.equal(view.controller.inspectSource(renderAdvisorySource(view.data,caseId),view.trigger),true);
  assert.equal(view.thread.hidden,true);assert.equal(view.composer.hidden,true);assert.equal(view.editor.hidden,false);
  assert.match(view.editor.innerHTML,/Your original request/);assert.match(view.editor.innerHTML,/&lt;delivery&gt; &amp; assembly/);
  assert.doesNotMatch(view.editor.innerHTML,/<dialog|<details|<summary|<delivery>/);assert.equal(view.back.textContent,'← Back to chat');
  view.window.scrollY=250;view.thread.scrollTop=0;view.controller.closeEditor();
  assert.equal(view.thread,originalThread);assert.equal(view.composer,originalComposer);assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);
  assert.equal(view.draft.value,'Unsent buyer wording');assert.equal(view.draft.files,view.files);assert.equal(view.thread.scrollTop,91);assert.equal(view.window.scrollY,1100);assert.equal(view.focused(),1);
  assert.deepEqual(view.holds,[false]);
});

test('all projected source types use the same Brief inspector and passive refresh preserves the original return point',t=>{
  const view=canvas(t),evidence={claim_key:'test',source_label:'Authored fixture',version:1,value:'<unsafe>',evidence_status:'supported',scope:'case',passage:'Only <fixture> text',confidentiality:'case'};
  const bodies=[renderAdvisorySource(view.data,statementIds[1]),renderEvidenceSource(evidence,view.data),renderDocumentSource({filename:'Fixture <file>',extraction_status:'extracted',extracted_text:'Only <fixture>',sha256:'fixture'})];
  view.controller.inspectSource(bodies[0],view.trigger);const calls=view.pageCalls.length,focused=view.editorFocused();
  view.window.scrollY=350;
  for(const body of bodies.slice(1)){assert.equal(view.controller.inspectSource(body,null,false),true);assert.doesNotMatch(view.editor.innerHTML,/<unsafe>|<fixture>|<file>|<dialog/);}
  assert.equal(view.pageCalls.length,calls);assert.equal(view.editorFocused(),focused);view.controller.closeEditor();assert.equal(view.window.scrollY,1100);assert.equal(view.focused(),1);
});

test('Brief source review preserves an unsent chat draft and refuses to replace a currently open edit',t=>{
  const view=canvas(t);view.setDirty(true);
  assert.equal(view.controller.inspectSource('<h2>Retained source</h2>',view.trigger),true);assert.match(view.editor.innerHTML,/Retained source/);view.controller.closeEditor();
  view.setDirty(false);assert.equal(view.controller.reviewLimits(),true);const edit=view.editor.innerHTML;
  assert.equal(view.controller.inspectSource('<h2>Another source</h2>',view.trigger),true);assert.equal(view.editor.innerHTML,edit);assert.match(view.notices[0],/Save or close the current edit/);assert.equal(view.draft.value,'Unsent buyer wording');
});

test('the Brief inspector declines a different specialist canvas without changing its retained view',t=>{
  const view=canvas(t);globalThis.document.querySelector=()=>null;
  assert.equal(view.controller.inspectSource('<h2>Source for another specialist</h2>',view.trigger),false);
  assert.equal(view.editor.hidden,true);assert.equal(view.editor.innerHTML,'');assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);assert.deepEqual(view.pageCalls,[]);
});

test('the shared source opener routes the actual Brief canvas before any global dialog fallback',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8'),start=app.indexOf('function openSource('),end=app.indexOf('function closeAgentSource(',start),calls=[];
  const context={sourceReadIntent:0,state:{current:example(),tab:'agent-brief'},goalFirst:{inspectSource:(...args)=>(calls.push(args),true)},$:()=>{throw Error('Brief must not reach a dialog or another work pane');}};
  vm.runInNewContext(app.slice(start,end)+'this.open=openSource',context);
  const trigger={dataset:{advisorySource:caseId}};context.open('<h2>Original source</h2>',trigger);context.open('<h2>Updated source</h2>',null,false);
  context.state.tab='desk';context.open('<h2>Same Brief canvas through its compatible route</h2>',trigger);
  assert.equal(calls.length,3);assert.equal(calls[0][1],trigger);assert.equal(calls[0][2],true);assert.equal(calls[1][2],false);assert.equal(context.sourceReadIntent,2);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {researchRequestGoal} from '../src/agents/research-discovery.js';
import {renderResearchHistory} from '../src/agents/research-conversation.js';
import {renderSpecialistSearch} from '../src/agents/workspace.js';

const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness(intent,{caseId=null,fail=false,newerDraft=''}={}){
  const sent=[],opened=[],native=[],pending={hidden:true,replaceChildren(){}},pane={scrollTop:0,scrollHeight:100};
  const field={value:'',focus(){}},nextField={value:'',form:{}};
  const form={id:caseId?'research-fresh-form':'agent-direct-form',elements:{message:field},dataset:{},isConnected:true,closest:()=>layout};
  const layout={querySelector:s=>s==='.conversation-messages'?pane:pending};
  const thread={id:'same-thread',case_id:caseId,turns:[]};
  const context=vm.createContext({window:{sessionStorage:{removeItem(){}}},document:{activeElement:{},body:{},querySelector:()=>nextField},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],
    crypto:{randomUUID:()=> 'request'},researchRequestGoal,formatReply:t=>t,renderMessage:()=>'',renderPending:()=>'',
    api:{specialistMessage:async body=>{sent.push(body);field.value=newerDraft;return {intent,reply:'I can help.',conversation:thread};},
      replyToResearchChat:async(_id,body)=>{native.push(body.message);return {};}}});
  vm.runInContext(source+`\nstate.health={model_configured:true};state.current=${JSON.stringify(caseId?{id:caseId,research_chat:{}}:null)};
    state.agentStartDrafts={};researchDraftConversation=${JSON.stringify(thread)};
    mutation=async(_b,_f,fn)=>{try{await fn();}catch(error){this.failed=error.message;}};
    takeChatDraft=()=>({});restoreChatDraft=()=>{};markComposerUnsaved=()=>{};sizeChatInput=()=>{};
    rememberResearchConversation=t=>{researchDraftConversation=t;this.remembered=t.id;};
    finishResearchReply=()=>{this.finished=true;};renderResearchIntakeTurns=()=>{this.historyRestored=true;};
    researchViewport=()=>({});checkSavedResearch=async()=>{this.savedChecked=true;};refreshCurrent=async()=>{};
    goalFirst={start:async(goal,files,stage,intent,origin,callback,conversation)=>{
      opened.push({goal,stage,intent,conversation});if(fail)throw Error('Synthetic case save failed');callback('saved-case');state.current={id:'saved-case'};
    }};this.submit=startResearchRequest;`,Object.assign(context,{opened,fail}));
  return {context,form,sent,opened,native,nextField};
}

for(const message of ['I have upcoming events and we need urgent branded cupcakes, pens, and hsirts',
  'Our office is expanding and we will need shelving', 'There is a launch next month; branded mugs would help']){
  test('semantic sourcing continues without another click: '+message,async()=>{
    assert.equal(researchRequestGoal(message),'');
    const h=harness('sourcing');await h.context.submit(h.form,null,message);
    assert.equal(h.sent.length,1);assert.equal(h.opened.length,1);
    assert.equal(h.opened[0].goal,message);assert.equal(h.opened[0].conversation.conversation_id,'same-thread');
    assert.equal(h.opened[0].conversation.retain_conversation,true);
  });
}
for(const message of ['How r u','hey*','Can we just talk?','Tell me a joke','What is supplier qualification?']){
  test('conversation intent never opens sourcing: '+message,async()=>{
    const h=harness('conversation');await h.context.submit(h.form,null,message);
    assert.equal(h.opened.length,0);assert.equal(h.native.length,0);assert.equal(h.context.finished,true);
  });
}
test('semantic sourcing inside a case reuses that case and its native saved-first path',async()=>{
  const h=harness('sourcing',{caseId:'existing-case'});
  await h.context.submit(h.form,null,'Our office is expanding and we will need shelving');
  assert.equal(h.opened.length,0);assert.equal(h.native.length,1);assert.equal(h.context.savedChecked,true);
});
test('a failed handoff restores saved history for an explicit continuation',async()=>{
  const h=harness('sourcing',{fail:true});await h.context.submit(h.form,null,'Our office is expanding and we will need shelving');
  assert.equal(h.context.failed,'Synthetic case save failed');assert.equal(h.context.historyRestored,true);
});
test('a newer unsent draft survives semantic handoff into the saved case',async()=>{
  const h=harness('sourcing',{newerDraft:'Also keep the delivery flexible'});
  await h.context.submit(h.form,null,'Our office is expanding and we will need shelving');
  assert.equal(h.nextField.value,'Also keep the delivery flexible');
});
test('a direct sourcing request uses the same language interpretation and native entry',async()=>{
  const h=harness('sourcing');await h.context.submit(h.form,null,'I need branded mugs');
  assert.equal(h.sent.length,1);assert.equal(h.opened.length,1);
  assert.equal(h.opened[0].conversation.conversation_id,'same-thread');
});
test('a sourcing turn already attached to the native request is not duplicated in earlier chat',()=>{
  const thread={case_id:'saved',turns:[{id:'hello',message:'Hey',reply:'Hi',status:'succeeded'},
    {id:'source',message:'Office shelving',reply:'I can help.',intent:'sourcing',status:'succeeded'},
    {id:'native',message:'Office shelving',intent:'sourcing',case_context_id:'saved',status:'local'}]};
  const html=renderResearchHistory(thread,{}, {phase:'before'});
  assert.match(html,/Hey/);assert.doesNotMatch(html,/Office shelving|I can help|Continue research/);
});
test('new conversation Connections reflects online setup without inheriting the pilot topic',()=>{
  const health={search:{mode:'local_index',configured:true,web_discovery_configured:true,scope:{purchase:'Branded cupcakes',area:'Abu Dhabi'}}};
  const html=renderSpecialistSearch(health,null);
  assert.match(html,/Saved knowledge first/);assert.match(html,/Online · within case limits/);
  assert.doesNotMatch(html,/Branded cupcakes|Abu Dhabi|Local index only/);
});

test('a pending clarification can be answered immediately after a suggested reply redraws the case',async()=>{
  const fresh={inert:false}, tab={setAttribute(){},querySelector:()=>null,
    querySelectorAll:s=>s.includes('[data-goal-workspace] form')?[fresh]:[]};
  const context=vm.createContext({window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],
    document:{getElementById:id=>id==='tab-content'?tab:id==='research-fresh-form'?fresh:null,querySelector:()=>null},createBriefWork:()=>({begin(){},sync(){},finish(){}})});
  vm.runInContext(source+`
    state.current={id:'research',goal_first:{}};
    state.tab='agent-research';state.busy=false;
    clearResearchPending=clearAgentPending=()=>{};
    this.submit=mutation;
    this.draw=()=>setGoalBusy(state.busy);
  `,context);
  const previous={id:'research-fresh-form',querySelectorAll:()=>[]};
  let during;
  await context.submit(null,previous,async()=>{context.draw();during=fresh.inert;},{conversation:true});
  assert.equal(during,true);
  assert.equal(fresh.inert,false);
});

test('side questions stay before a later setup answer and results on every redraw',()=>{
  const context=vm.createContext({window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[]});
  vm.runInContext(source+'\nthis.order=orderResearchClarifications;',context);
  const setup=message=>({message,case_context_id:'c',status:'local',intent:'sourcing'});
  const thread={case_id:'c',turns:[setup('order'),{id:'q',case_context_id:'c'},setup('Dubai'),{id:'later',case_context_id:'c'}]};
  const moved=[];
  const answers=['order','Dubai'].map(text=>({querySelector:()=>({textContent:text}),before:node=>moved.push([text,node.dataset.messageKey])}));
  const root={querySelectorAll:s=>s==='[data-during-setup]'?[]:answers};
  const transcript={querySelectorAll:()=>['q-buyer','q-reply','later-buyer','later-reply'].map(messageKey=>({dataset:{messageKey}}))};
  context.order(root,transcript,thread);
  assert.deepEqual(moved,[['Dubai','q-buyer'],['Dubai','q-reply']]);
});

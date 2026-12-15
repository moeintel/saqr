import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {takeChatDraft,restoreChatDraft} from '../src/agents/conversation.js';
import {renderResearch,renderResearchEntry,researchProgress} from '../src/agents/research.js';
import {renderResearchHistory,mergeResearchHistory} from '../src/agents/research-conversation.js';
const thread={id:'conversation_0123456789abcdef',case_id:'case',earlier_before:null,turns:[
  {id:'one',message:'How are you?',reply:'Doing well. We can talk here.',status:'succeeded',case_context_id:null},
  {id:'goal',message:'I need flags in Abu Dhabi',intent:'sourcing',reply:null,status:'local',case_context_id:'case'},
  {id:'two',message:'Thanks for the results',reply:'You’re welcome.',status:'succeeded',case_context_id:'case'},
]};
const record={id:'case',title:'Flags',description:'I need flags in Abu Dhabi',goal_first:{},status:'active',
  category:'',jurisdiction:'',requirements:{requirements:[]},suppliers:[],activity:[],specialist_chats:{research:thread}};
test('pre-case history distinguishes an authentication failure from an unsent message',()=>{
  const render=error=>renderResearchHistory({turns:[{id:'one',message:'hi',status:'failed',error}]});
  const denied=render('OpenAI request failed: HTTP 401 (invalid_request_error)');
  assert.match(denied,/Check the configured key/);
  assert.doesNotMatch(denied,/invalid_request_error/);
  const blocked=render('Active or uncertain work occupies the account/shared capacity');
  assert.match(blocked,/never sent to AI/);
  assert.doesNotMatch(blocked,/usage are retained/);
  assert.match(render('OpenAI request failed: HTTP 500'),/did not complete/);
});
test('earlier chat, native request and follow-up appear once around the same saved Research result',()=>{
  const html=renderResearch(record,{goal_first_entry:true});
  const before=html.indexOf('How are you?'),goal=html.indexOf('I need flags in Abu Dhabi'),after=html.indexOf('Thanks for the results');
  assert.ok(before>=0&&goal>before&&after>goal);
  assert.equal((html.split('<aside class="agent-work-column')[0].match(/I need flags in Abu Dhabi/g)||[]).length,1);
  assert.equal((html.match(/data-research-entry>/g)||[]).length,1);
  assert.match(html,/id="research-fresh-form"/);
  assert.doesNotMatch(html,/research-chat-ai|research-prepare-form" class="agent-composer|research-chat-reply" class/);
});
test('new, unfinished and finished cases keep the same composer and explicit sharing notice',()=>{
  const states=[renderResearchEntry(),renderResearch(record,{}),renderResearch({...record,research:{status:'running',usage:{requests:0},state:{goal:'flags',location:'UAE',limits:{max_requests:20},sources:[],candidates:[],findings:[]},actions:[]}},{}),renderResearch({...record,research:{status:'diminishing_returns',usage:{requests:0},state:{goal:'flags',location:'UAE',limits:{max_requests:20},sources:[],candidates:[],findings:[]},actions:[]}}, {})];
  for(const html of states){
    assert.equal((html.match(/class="chat-input-shell"/g)||[]).length,1);
    assert.match(html,/AI replies share your message and recent chat\. Saved-evidence answers stay local/);
    assert.match(html,/class="research-conversation specialist-conversation"/);
  }
});
test('saved history escapes markup, distinguishes failed and pending turns, and offers explicit earlier pages',()=>{
  const html=renderResearchHistory({...thread,earlier_before:'old',turns:[{id:'p',message:'<script>unsafe</script>',status:'pending'},{id:'f',message:'Second',status:'failed'}]});
  assert.match(html,/&lt;script&gt;unsafe/);assert.doesNotMatch(html,/<script>/);
  assert.match(html,/Reply pending/);assert.match(html,/No retry started/);assert.match(html,/data-research-earlier/);
  const merged=mergeResearchHistory(thread,{...thread,earlier_before:null,turns:[{id:'zero',message:'Earlier'},thread.turns[0]]});
  assert.deepEqual(merged.turns.map(turn=>turn.id),['zero','one','goal','two']);
});
test('the actual Research submit keeps native identity and canonical history after a reply',async()=>{
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  const sent=[];const pending={hidden:true,innerHTML:'',replaceChildren(){}};
  const layout={querySelector:()=>pending};pending.scrollHeight=100;
  const form={id:'agent-direct-form',dataset:{},isConnected:true,closest:()=>layout};
  const context=vm.createContext({window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],
    crypto:{randomUUID:()=> 'request'},researchRequestGoal:()=>'',formatReply:text=>text,renderMessage:()=>'',renderPending:()=>'',takeChatDraft,restoreChatDraft,
    api:{specialistMessage:async body=>{sent.push(body);return {conversation:thread};}}});
  vm.runInContext(source+`\nstate.health={model_configured:true};researchDraftConversation={id:'native-id',turns:[]};mutation=async(_b,_f,fn)=>fn();markComposerUnsaved=()=>{};finishResearchReply=(_f,_l,_c,result)=>{this.saved=result.conversation;};this.submit=startResearchRequest;`,context);
  await context.submit(form,null,'Explain BM25');
  assert.equal(sent.length,1);assert.equal(sent[0].conversation_id,'native-id');assert.equal(sent[0].use_model,true);
  assert.equal('history' in sent[0],false);assert.equal(context.saved.id,thread.id);
});

test('a completed reply preserves a newer draft and does not steal focus from the details panel',()=>{
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  const field={value:'A newer unsent message',focus:()=>assert.fail('Do not steal details focus')};
  const scroll={scrollTop:90,scrollHeight:1000,clientHeight:200,querySelectorAll:()=>[]};
  const form={elements:{message:field},querySelector:()=>({hidden:true}),contains:()=>false};
  const context=vm.createContext({window:{},document:{activeElement:{},body:{}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[]});
  vm.runInContext(source+'\nrememberResearchConversation=()=>{};renderResearchIntakeTurns=()=>{};markComposerUnsaved=()=>{};markMessageArrivals=()=>{};sizeChatInput=()=>{};this.finish=finishResearchReply;',context);
  context.finish(form,{querySelector:()=>scroll},'case',{conversation:{...thread,turns:[...thread.turns,{message:field.value}]}});
  assert.equal(field.value,'A newer unsent message');assert.equal(scroll.scrollTop,90);
});

test('ordinary reply admission locks Send while the composer and sources remain usable',async()=>{
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  const send={disabled:false,isConnected:true,classList:{contains:()=>true}},other={disabled:false};
  const field={disabled:false,focus(){}};
  const form={id:'research-fresh-form',contains:()=>true,querySelectorAll:selector=>selector==='button'?[send]:[]};
  const tab={querySelectorAll:selector=>selector==='[data-unsaved="true"]'?[]:[other]};
  const context=vm.createContext({window:{},document:{activeElement:field,body:{},getElementById:id=>id==='tab-content'?tab:null,querySelector:()=>field},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[]});
  vm.runInContext(source+'\nstate.current={goal_first:{}};setGoalBusy=()=>{throw new Error("Chat must not freeze case forms");};clearResearchPending=()=>{};clearAgentPending=()=>{};this.mutate=mutation;',context);
  await context.mutate(send,form,async()=>{assert.equal(send.disabled,true);assert.equal(other.disabled,false);assert.equal(field.disabled,false);},{conversation:true});
  assert.equal(send.disabled,false);
});

test('the active case connections show its own saved check instead of the global pilot',async()=>{
  const {renderSpecialistSearch}=await import('../src/agents/workspace.js');
  const health={search:{configured:true,mode:'local_index',scope:{purchase:'Branded cupcakes',area:'Abu Dhabi'}}};
  const pools=Object.fromEntries(['saved_case','internal_directory','public_index'].map(key=>[key,{status:'zero'}]));
  const current={...record,research:{status:'diminishing_returns',state:{location:'Dubai',report_retrieval:{pools}}}};
  const html=renderSpecialistSearch(health,null,current);
  assert.match(html,/Saved knowledge checked/);assert.match(html,/Search area · Dubai/);assert.doesNotMatch(html,/cupcakes|Abu Dhabi/);
  const denied=renderSpecialistSearch(health,null,{...current,research:{...current.research,state:{...current.research.state,report_retrieval:{pools:{...pools,public_index:{status:'denied'}}}}}});
  assert.match(denied,/Saved check recorded/);assert.doesNotMatch(denied,/Saved knowledge checked/);
});

test('a service acknowledgement stays between the original request and its native question on reopen',()=>{
  const original='Two interpreters tomorrow';
  const acknowledgement='You need two interpreters tomorrow.';
  const question='Which city and hours should I use for 15 December 2026?';
  const turns=[{role:'buyer',text:original},{role:'saqr',text:question}];
  const session={...record,description:original,specialist_chats:{research:{...thread,turns:[
    thread.turns[0],{id:'answer',intent:'sourcing',status:'succeeded',message:original,reply:acknowledgement},
    {...thread.turns[1],message:original},
  ]}}};
  const pending={...session,research_chat:{original,conversation:turns,pending_details:{area:true,hours:true}}};
  const saved={...session,research:{status:'diminishing_returns',actions:[],usage:{requests:0},state:{
    goal:original,location:'Dubai',limits:{max_requests:20},conversation:[...turns,{role:'buyer',text:'Dubai 4–8 pm'}],
    sources:[],candidates:[],findings:[]}}};
  for(const view of [pending,saved,pending]){
    const html=renderResearch(view,{}).split('<aside class="agent-work-column')[0];
    assert.ok(html.indexOf(original)>html.indexOf('How are you?'));
    assert.ok(html.indexOf(acknowledgement)>html.indexOf(original));
    assert.ok(html.indexOf(question)>html.indexOf(acknowledgement));
    assert.equal(html.split(acknowledgement).length,2);
    assert.equal(html.split(original).length,2);
    assert.doesNotMatch(html,/Continue research/);
  }
  assert.equal(turns.length,2);
  const foreign={...pending,specialist_chats:{research:{...session.specialist_chats.research,case_id:'other'}}};
  assert.ok(!renderResearch(foreign,{}).includes(acknowledgement));
});

test('the chat header reports real progress until checks end, including partial results and explicit waits',()=>{
  const stage=(state,starting)=>researchProgress(state,starting);
  const chat={research_chat:{area:'',can_check_saved:false}};
  assert.match(renderResearchEntry(),/data-research-progress data-phase="idle" role="status" aria-live="polite"/);
  assert.deepEqual(stage(chat,true),['waiting','Waiting for your reply']);
  const ready={research_chat:{area:'Dubai',can_check_saved:true}};
  assert.equal(stage(ready)[0],'waiting');
  assert.deepEqual(stage(ready,true),['working','Checking saved records']);
  const online=(status,other={})=>({research_online:{status,...other}});
  const checking=online('running',{checks:[{status:'saved'},{status:'running'},{status:'queued'}]});
  assert.deepEqual(stage({...checking,research_web_search:{status:'completed'}}),['working','Checking pages · 1 of 3 done']);
  assert.equal(stage({status:'stopped',...checking})[0],'attention');
  assert.equal(stage(online('available',{automatic:true}))[0],'working');
  assert.equal(stage(online('available'))[0],'waiting');
  assert.equal(stage(online('completed'))[0],'done');
  for(const status of ['partial','blocked']) assert.equal(stage(online(status))[0],'attention');
  assert.equal(stage({research_web_search:{status:'running'}})[0],'working');
  assert.equal(stage({research_web_search:{status:'failed'}})[0],'attention');
  for(const status of ['queued','running']) assert.equal(stage({research:{status}})[0],'working');
});

test('a saved result does not prompt a new search while supplier pages are still being found',()=>{
  const research={status:'diminishing_returns',usage:{requests:1},actions:[],state:{
    goal:'flags',location:'UAE',limits:{max_requests:20},sources:[],candidates:[{name:'Flag shop',gaps:[]}],findings:[]}};
  const chat=status=>renderResearch({...record,research,local_research_available:true,
    research_web_search:{status,links:[]}},{goal_first_entry:true}).split('<aside class="agent-work-column')[0];
  const active=chat('running');
  assert.match(active,/Finding supplier pages/);
  assert.match(active,/Flag shop/);
  assert.doesNotMatch(active,/Start a fresh search/);
  assert.match(chat('zero'),/Start a fresh search/);
});

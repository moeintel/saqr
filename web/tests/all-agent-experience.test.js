import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {formatReply,renderPending,renderAgentMethod,agentIdentity} from '../src/agents/conversation.js';
import {AGENTS,renderAgentConversation,renderAgentWorkLayout,renderAgentPanel} from '../src/agents/workspace.js';
import {renderSettingsCenter} from '../src/settings-center.js';
const data={id:'case',title:'Event companies',description:'Events companies',status:'active',suppliers:[],evidence:[],documents:[],requirements:{requirements:[]}};
const turn=(status='succeeded',changes={})=>({agent:'brief',message:'What should I check?',reply:'**Next:**\n\n1. Event type\n2. City',status,created_at:new Date().toISOString(),source_ids:[],...changes});
test('every specialist has a clear workspace method and a native architecture destination in Settings',()=>{
 const settings=renderSettingsCenter({section:'architecture',roles:['researcher'],personal:{values:{}},administration:{},academic:{}});
 for(const agent of AGENTS){
  const method=renderAgentMethod(agent.stage);assert.ok(method.includes(agentIdentity[agent.stage].strength.replaceAll('&','&amp;')));assert.match(method,/How it works/);assert.match(method,/Shared technical architecture/);assert.match(method,/How Saqr does it/);assert.equal((method.match(/<li>/g)||[]).length,agent.stage==='research'?5:3);
  if(agent.stage==='research')continue;
  const layout=renderAgentWorkLayout(data,agent.stage,'<form id="role-tool"></form>',{model_configured:true});
  for(const id of ['agent-conversation-scroll','agent-work-scroll','agent-conversation-form','agent-inline-inspection','role-tool'])assert.ok(layout.includes(`id="${id}"`));
  const guideGroup=agent.stage==='comparison'?'commercial':agent.stage==='qualification'?'research':agent.stage;
  assert.ok(settings.includes(`agent=${guideGroup}&amp;mode=architecture`));
 }
 assert.match(renderAgentPanel([],'brief'),/class="agent-command-back"[^>]*data-desk-agent="all"/);assert.match(renderAgentPanel([],'brief'),/agent-back-icon/);assert.match(renderAgentPanel([],'brief'),/Return to Command/);
 assert.doesNotMatch(renderSettingsCenter({section:'architecture',roles:['buyer'],personal:{values:{}}}),/agent-guide-title/);
});
test('formatted replies remain inert and support short paragraphs, emphasis and numbered questions',()=>{
 const html=formatReply('**Scope**\n\n1. <script>alert(1)</script>\n2. `Quoted` & unknown\n\n# Next step');
 assert.match(html,/<strong>Scope<\/strong>/);assert.match(html,/<ol><li>&lt;script&gt;/);assert.match(html,/<code>Quoted<\/code> &amp; unknown/);assert.match(html,/<p>Next step<\/p>/);assert.doesNotMatch(html,/<script>|<h1/);
});
test('request motion is tied to fresh pending work; interrupted and stopped requests do not pretend to run',()=>{
 const running={...data,agent_conversations:[turn('pending')]};
 assert.match(renderAgentConversation(running,'brief',{model_configured:true}),/typing-dots/);
 assert.match(renderAgentConversation(running,'brief',{model_configured:true}),/name="message"[^>]*disabled/);
 const expired={...data,agent_conversations:[turn('pending',{created_at:'2025-01-01T00:00:00Z'})]};
 for(const item of [expired,{...running,status:'stopped'}]){
  const html=renderAgentWorkLayout(item,'brief','',{});assert.doesNotMatch(html,/typing-dots|data-step-state="running"/);assert.match(html,/no current reply/);
 }
 assert.doesNotMatch(renderAgentConversation(expired,'brief',{}),/name="message"[^>]*disabled/);
});
test('failed replies, unavailable models, source citations and the existing allowance stay explicit',()=>{
 const failed=renderAgentConversation({...data,agent_conversations:[turn('failed',{error:'Timeout <error>'})]},'brief',{});assert.match(failed,/Reply unavailable\. Check saved usage before retrying/);assert.match(failed,/Your message is saved/);
 const unavailable=renderAgentConversation(data,'brief',{model_configured:false});assert.match(unavailable,/class="chat-send"[^>]*disabled/);assert.doesNotMatch(unavailable,/name="message"[^>]*disabled/);
 const full=renderAgentConversation({...data,agent_conversations:Array.from({length:20},()=>turn())},'brief',{});assert.match(full,/Conversation limit reached/);assert.match(full,/name="message"[^>]*disabled/);
 const cited=renderAgentConversation({...data,evidence:[{id:'evidence'}],documents:[{id:'document'}],agent_conversations:[turn('succeeded',{source_ids:['evidence','document'],is_stale:true})]},'brief',{});assert.match(cited,/data-evidence="evidence"/);assert.match(cited,/data-document="document"/);assert.match(cited,/Earlier context/);
});
test('generic source inspection and reading position survive refresh without a modal or lost source',()=>{
 const conversation={scrollTop:55,scrollHeight:1000,clientHeight:300},work={scrollTop:120},heading={setAttribute(){},focus(){}};
 const panel={hidden:true},content={innerHTML:'',querySelector:()=>heading};let focused=false;
 const nodes={'tab-content':{querySelectorAll:()=>[],querySelector:()=>null},'agent-conversation-scroll':conversation,'agent-work-scroll':work,'agent-inline-inspection':panel,'agent-inspection-content':content,'agent-work-content':{hidden:false}};
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window:{scrollY:0,scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],CSS:{escape:x=>x}});
 const src=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 vm.runInContext(src+'\nthis.h={state,captureView,restoreView,openSource,closeAgentSource};',ctx);const h=ctx.h;h.state.current=data;
 h.openSource('<h2>Retained source</h2>',{isConnected:true,focus(){focused=true;}});const view=h.captureView();panel.hidden=true;content.innerHTML='';conversation.scrollTop=0;work.scrollTop=0;h.restoreView(view);
 assert.equal(panel.hidden,false);assert.equal(nodes['agent-work-content'].hidden,true);assert.equal(content.innerHTML,'<h2>Retained source</h2>');assert.equal(conversation.scrollTop,55);assert.equal(work.scrollTop,0);
 h.closeAgentSource();assert.equal(panel.hidden,true);assert.equal(nodes['agent-work-content'].hidden,false);
});

test('temporary request status clears without overwriting a newly rendered saved state',()=>{
 const indicator={dataset:{workState:'saved'},lastChild:{textContent:'Saved to this case'}};
 const host={hidden:true},pane={scrollHeight:500,setAttribute(){},removeAttribute(){}};
 const nodes={'agent-pending':host,'agent-conversation-scroll':pane,'tab-content':{querySelector:()=>indicator}};
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},localStorage:{getItem:()=>null},history:{state:{}},window:{},AGENTS:[],renderPending});
 const src=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 vm.runInContext(src+'\nthis.h={showAgentPending,clearAgentPending};',ctx);
 ctx.h.showAgentPending('Preparing a reply');assert.equal(host.hidden,false);assert.equal(indicator.lastChild.textContent,'Preparing a reply');assert.equal(indicator.dataset.workState,'working');
 ctx.h.clearAgentPending();assert.equal(host.hidden,true);assert.equal(indicator.lastChild.textContent,'Saved to this case');assert.equal(indicator.dataset.workState,'saved');
 indicator.lastChild.textContent='Fresh saved state';ctx.h.clearAgentPending();assert.equal(indicator.lastChild.textContent,'Fresh saved state');
});

test('specialist result maps use current evidence and explain unverified offers',()=>{
 const saved={...data,evidence:[{id:'sdk-source'}],qualifications:[
  {supplier_name:'Cedar',gates:[{label:'SDK',status:'pass',evidence_id:'sdk-source'}]},
  {supplier_name:'Falcon',gates:[{label:'SDK',status:'unknown'}]},
  {supplier_name:'Old result',is_stale:true,gates:[]},
 ]};
 const qualification=renderAgentWorkLayout(saved,'qualification','');
 const map=qualification.split('id="agent-result-map"')[1].split('id="agent-work-tools"')[0];
 assert.match(qualification,/data-agent-section="agent-result-map"/);
 assert.match(map,/Cedar[\s\S]*1 of 1 requirements met[\s\S]*data-evidence="sdk-source"/);
 assert.match(map,/Falcon[\s\S]*Evidence needed/);
 assert.doesNotMatch(map,/Old result/);
 const decision={is_stale:false,recommendation:{commercial_action:'HOLD',completion:{comparable_offer_count:1,minimum_comparable_quotes:2}},
  comparison:[{supplier_name:'Cedar',eligible:true,currency:'AED',total:'145950.00',gates:[]},
   {supplier_name:'Falcon',eligible:false,currency:'AED',total:'152250.00',gates:[],purchase_budget:{status:'unverified'},unknowns:['Buyer review pending']}]};
 const comparison=renderAgentWorkLayout({...data,latest_decision_package:decision},'comparison','');
 assert.match(comparison,/1 of 2 required offers are comparable/);
 assert.match(comparison,/145,950[\s\S]*Buyer review pending/);
 assert.doesNotMatch(comparison,/152,250/);
 assert.doesNotMatch(renderAgentWorkLayout({...data,latest_decision_package:{...decision,is_stale:true}},'comparison',''),/id="agent-result-map"/);
});

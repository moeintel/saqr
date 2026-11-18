import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderResearch,researchReply,researchStep,researchPending,researchActionLabel,researchAllowance,syncResearchPlan} from '../src/agents/research.js';
import {renderAgentHeader} from '../src/agents/workspace.js';
const data={id:'case',title:'Event companies',description:'event companies',category:'Unclassified purchasing need',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],activity:[]};
const health={model_configured:true,search:{configured:false,provider:'unconfigured'}};
const research=(status='needs_detail',changes={})=>({status,reason:'Saved research state',request_key:'request',usage:{requests:1},actions:[],state:{goal:'Find event companies',location:'',limits:{max_requests:12},initial_minutes:5,remaining_seconds:300,conversation:[{role:'buyer',text:'event companies'},{role:'saqr',text:'What type of event service?\n\nWhich city?'}],intake:{known_details:[{label:'Buyer request',value:'event companies'}],questions:['What type of event service?','Which city?'],unknowns:['Event service','City']},sources:[],candidates:[],findings:[],...changes}});
test('goal-first research explains its exact native deadline without renewing limits or claiming checkpoint time is available',()=>{
 const deadline='2026-10-28T23:15:00.123456+00:00',record={...data,goal_first:{},research:research('needs_detail',{deadline})};
 const html=renderResearch(record,health);
 assert.match(html,/name="max_requests"[^>]*value="12"/);assert.match(html,/name="minutes"[^>]*value="5"/);assert.match(html,/original research window continues while waiting/);
 assert.match(html,/A reply does not renew this deadline/);assert.ok(html.includes(`<time datetime="${deadline}">`));assert.match(html,/GST<\/time>/);
 assert.match(html,/data-research-detail="allowance"/);assert.doesNotMatch(html,/Waiting for your reply uses no research time|minutes available at last pause|5 minute trial allowance/);
 const allowance=researchAllowance(record);assert.ok(allowance.includes(`<time datetime="${deadline}">`));assert.match(allowance,/GST<\/time>/);assert.match(allowance,/id="research-allowance-form"/);
 assert.match(allowance,/name="additional_minutes"/);assert.match(allowance,/Confirm allowance increase/);
 const legacy=renderResearch({...data,research:record.research},health);
 assert.match(legacy,/Waiting for your reply uses no research time/);assert.match(legacy,/5 minutes available at last pause\/checkpoint/);
 assert.doesNotMatch(researchAllowance({...data,research:record.research}),/Research window deadline/);
});
test('Research interpretation headings do not duplicate mutable limit values while the labeled fields stay exact',()=>{
 for(const goal of [true,false])for(const saved of [false,true]){
  const record={...data,...(goal?{goal_first:{}}:{}),...(saved?{research:research()}:{} )},html=renderResearch(record,health);
  const section=html.match(/id="research-interpretation-allowance"[\s\S]*?<\/section>/)?.[0];assert.ok(section);
  const heading=section.match(/<h3[^>]*>(.*?)<\/h3>/)?.[1];assert.equal(heading,goal?'Case research limits':'Reply allowance');
  assert.doesNotMatch(heading,/\d|requests|minutes/);
  assert.match(section,new RegExp(`name="max_requests"[^>]*value="${saved ? 12 : goal ? 20 : 16}"`));
  assert.match(section,new RegExp(`name="minutes"[^>]*value="${saved ? 5 : goal ? 60 : 15}"`));
 }
});
test('goal-first deadline display uses only native timestamp bytes and leaves a missing deadline unknown',()=>{
 for(const deadline of ['2000-01-01T00:00:00+00:00','2100-01-01T00:00:00+00:00']){
  const html=renderResearch({...data,goal_first:{},research:research('needs_detail',{deadline})},health);
  assert.ok(html.includes(`<time datetime="${deadline}">`));assert.match(html,/GST<\/time>/);assert.doesNotMatch(html,/deadline has expired|deadline is open|minutes available at last pause/);
 }
 const missing=renderResearch({...data,goal_first:{},research:research()},health);
 assert.match(missing,/Research window deadline: Not recorded/);
 const unsafe=renderResearch({...data,goal_first:{},research:research('needs_detail',{deadline:'<script>unsafe</script>'})},health);
 assert.doesNotMatch(unsafe,/<script>/);assert.match(unsafe,/Research window deadline: Not recorded/);
});
test('editing a goal-first plan retains initial-limit labels while the legacy summary stays unchanged',()=>{
 for(const goal of [true,false]){
  const outputs={},fields={location:'Abu Dhabi',depth:'standard',max_requests:'12',minutes:'5',source_mode:'saved'};
  const form={id:'research-start-form',dataset:goal?{researchWindow:'goal-first'}:{},elements:{namedItem:name=>({value:fields[name]})},querySelector:selector=>outputs[selector]??=( {})};
  syncResearchPlan(form);
  assert.equal(outputs['[data-research-plan-summary]'].textContent,goal?'Abu Dhabi · standard depth · 12 total case requests / 5 initial minutes':'Abu Dhabi · standard depth · 12 requests / 5 minutes');
 }
});
test('a short request has a stable conversation and useful summary without blank coverage',()=>{
 const html=renderResearch({...data,research:research()},health);
 for(const id of ['research-conversation-scroll','research-prepare-form','research-work-scroll','research-inline-inspection'])assert.ok(html.includes(`id="${id}"`));
 assert.match(html,/Buyer request<\/dt><dd>event companies/);assert.match(html,/Which city\?/);assert.match(html,/Review saved records/);
 assert.doesNotMatch(html,/A company count alone|Research will retain important gaps|research-coverage/);
 assert.equal((html.match(/id="research-prepare-form"/g)||[]).length,1);
});
test('saved prose is readable and model-supplied markup remains inert',()=>{
 assert.equal(researchReply('First paragraph\n\n- One\n- <script>two</script>'),'<p>First paragraph</p><ul><li>One</li><li>&lt;script&gt;two&lt;/script&gt;</li></ul>');
 assert.match(researchReply('A\nB'),/A<br>B/);assert.doesNotMatch(researchPending('<img onerror=x>'),/<img onerror/);
});
test('research steps display recorded actions rather than invented reasoning or progress percentages',()=>{
 const step=researchStep({kind:'read',status:'running',input:{url:'https://example.com/<source>'},result:{},started_at:'2026-10-11T05:00:00Z'});
 assert.match(step,/data-step-state="running"/);assert.match(step,/Reading a source/);assert.match(step,/example.com\/&lt;source&gt;/);assert.match(step,/In progress/);
 const finished=researchStep({kind:'model',status:'completed',input:{},result:{decision:{rationale:'Inspect relevant service evidence.'}}});
 assert.match(finished,/Saved/);assert.match(finished,/Inspect relevant service evidence/);
 const html=renderResearch({...data,research:{...research('running'),actions:[{request_key:'request',kind:'search',status:'completed',input:{query:'event services Abu Dhabi'},result:{}}]}},health);
 const displayedText=html.replace(/<[^>]*>/g,' ');
 assert.match(html,/Research steps/);assert.match(html,/event services Abu Dhabi/);assert.doesNotMatch(displayedText,/\d+%/);assert.doesNotMatch(html,/Chain of thought/);assert.match(html,/name="message"[^>]*disabled/);assert.match(html,/Pause research/);
});
test('paused research with a request still finishing blocks goal edits and manual searches',()=>{
 const html=renderResearch({...data,research:{...research('paused'),actions:[{request_key:'request',kind:'model',status:'running',input:{},result:{}}]}},health);
 assert.match(html,/name="message"[^>]*disabled/);assert.match(html,/<button[^>]*disabled>Review saved records/);assert.match(html,/<button[^>]*disabled>Search available source/);assert.match(html,/Research is paused. The last request is finishing./);
});
test('saved findings carry sources; stopped and revised findings cannot be handed off',()=>{
 const additions={findings:[{statement:'Supplier <claim>',source_id:'source'}],candidates:[{name:'Example Studio',source_id:'source',summary:'Needs current confirmation',source_type:'page'}]};
 const html=renderResearch({...data,research:research('ready_for_qualification',additions)},health);
 assert.match(html,/Saved research/);assert.match(html,/Supplier &lt;claim&gt;/);assert.match(html,/data-research-source="source"/);
 const stopped=renderResearch({...data,status:'stopped',research:research('stopped',additions)},health);
 assert.doesNotMatch(stopped,/id="research-prepare-form"|data-action="research-handoff"/);assert.match(stopped,/Select Example Studio" disabled/);
 const changed=renderResearch({...data,research:research('prepared',{...additions,draft_changed:true})},health);
 assert.doesNotMatch(changed,/data-action="research-handoff"/);assert.match(changed,/revised goal has not been researched/);
});
test('case headers retain task context without repeating the five-agent switcher',()=>{
 const html=renderAgentHeader({...data,research:research('prepared')},'research',{agent_personas:{research:'gen-8'}},health);
 assert.match(html,/id="agent-heading" tabindex="-1">Event companies<\/h2>/);assert.match(html,/Saved records available/);assert.match(html,/Case overview →/);assert.doesNotMatch(html,/agent-workspace-nav|Choose an agent/);
 assert.match(renderAgentHeader(data,'brief'),/agent-focus-heading/);
});
// Execute real refresh/inspection handlers with small DOM doubles, including scroll reset on remount.
function viewHandlers(){
 const conversation={scrollTop:40,scrollHeight:900,clientHeight:300},work={scrollTop:110};
 const panel={dataset:{},hidden:true,querySelector:()=>({setAttribute(){},focus(){}})};
 const nodes={'tab-content':{querySelectorAll:()=>[],querySelector:()=>null},'research-conversation-scroll':conversation,'research-work-scroll':work,'research-inline-inspection':panel,'research-work-content':{hidden:false},'research-inspection-content':{}};
 const ctx=vm.createContext({document:{getElementById:id=>nodes[id],activeElement:null},window:{matchMedia:()=>({matches:false}),scrollY:20,scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],CSS:{escape:x=>x},researchSource:()=>'<h2>Retained source</h2>',researchAllowance:()=>'<h2>Allowance</h2>',researchActivity:()=>'<h2>Activity</h2>'});
 const src=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 vm.runInContext(src+'\nthis.h={state,captureView,restoreView,openResearchInspection,closeResearchInspection};',ctx);ctx.h.state.current=data;
 return {...ctx.h,nodes,conversation,work,panel};
}
test('refresh retains the reading position and inline source instead of jumping to the latest turn',()=>{
 const h=viewHandlers();h.openResearchInspection('source',null,false);const view=h.captureView();h.conversation.scrollTop=0;h.work.scrollTop=0;h.panel.hidden=true;h.restoreView(view);
 assert.equal(h.conversation.scrollTop,40);assert.equal(h.work.scrollTop,110);assert.equal(h.panel.hidden,false);assert.equal(h.panel.dataset.source,'source');assert.equal(h.nodes['research-work-content'].hidden,true);
 h.closeResearchInspection();assert.equal(h.panel.hidden,true);assert.equal(h.nodes['research-work-content'].hidden,false);
});
test('a reader at the end follows new turns; an unsaved detail form survives remount',()=>{
 const h=viewHandlers();h.conversation.scrollTop=600;h.openResearchInspection(null,'allowance',false);const view=h.captureView();h.nodes['research-inspection-content'].innerHTML='An unsaved allowance reason';h.conversation.scrollHeight=1300;h.restoreView(view);
 assert.equal(h.conversation.scrollTop,1300);assert.equal(h.nodes['research-inspection-content'].innerHTML,'An unsaved allowance reason');
});
test('research motion obeys quiet mode and system reduced motion and uses shared role colours',()=>{
 const css=readFileSync(new URL('../src/agents/conversation.css',import.meta.url),'utf8')+readFileSync(new URL('../src/agents/workspace.css',import.meta.url),'utf8');
 assert.match(css,/html:not\(\.reduced-motion\).*\.typing-dots i/);assert.match(css,/@media\(prefers-reduced-motion:reduce\).*\.agent-workspace/);assert.match(css,/grid-template-rows:minmax\(0,1fr\) auto/);assert.match(css,/--agent-accent:var\(--agent-role/);
});

test('final review is a recorded evidence check rather than another planning action',()=>{
 const action={kind:'model',status:'running',input:{task:'research_review'},result:{}};
 assert.equal(researchActionLabel(action),'Checking final evidence');
 assert.match(researchStep(action),/Checking final evidence/);
});


test('pre-dispatch Research blocks remain visible in the chat without fabricated replies or expanders',()=>{
 const record=research('needs_review',{conversation:[{role:'buyer',text:'Prepare a chair research brief'}]});
 record.reason='Confirm the exact research scope and finite limits first. <script>unsafe</script>';
 const before=JSON.stringify(record);
 const html=renderResearch({...data,research:record},health);
 const chat=html.slice(html.indexOf('id="research-conversation-scroll"'),html.indexOf('id="research-pending"'));
 assert.match(chat,/Confirm the exact research scope and finite limits first/);
 assert.match(chat,/&lt;script&gt;unsafe&lt;\/script&gt;/);
 assert.match(chat,/saved work and usage remain/);
 assert.doesNotMatch(chat,/<details|<summary|<dialog|data-research-control|<script>/);
 assert.equal(JSON.stringify(record),before);
 const active=renderResearch({...data,research:research('running')},health);
 assert.doesNotMatch(active.slice(active.indexOf('id="research-conversation-scroll"'),active.indexOf('id="research-pending"')),/saved work and usage remain/);
});

test('a partial run shows the lead and count in chat, keeping the verbatim source in the record',()=>{
 const record=research('failed',{deadline:'2000-01-01T00:00:00Z',findings:[{statement:'Raw source text stays in the record',source_id:'source'}],sources:[{id:'source',type:'page'}]});
 record.reason='This research action could not be completed.';
 record.report={request:{area:'Abu Dhabi',unknowns:[],allowance:{limits:{max_requests:20}}},review:{status:'incomplete',completed_items:12,total_items:14},
    status:'blocked',suppliers:[{name:'Example Bakery',source_id:'source',origin:'public',status:'Provisional',gaps:['Confirm delivery <terms>'],service_evidence:'Raw source text stays in the record'}],requirements:[],coverage:{activities:[],limitations:[]},recommendation:{},findings:[]};
 record.state.specific_purchase='Branded cupcakes';
 record.state.location='Abu Dhabi';
 const budget={needs_reconciliation:true,reservations:[{status:'uncertain',reserved_aed:'0.065032'}]};
 const assistance={can_send:false,blockers:[{code:'budget_uncertain',title:'Earlier charges need review'}]};
 const html=renderResearch({...data,research:record,local_research_available:true,operating_budget:budget,research_assistance:assistance},{...health,goal_first_entry:true});
 const [chat,work]=html.split('<aside class="agent-work-column');
 assert.match(chat,/Example Bakery/);assert.match(chat,/Source review incomplete · 12 of 14/);
 assert.match(chat,/Branded cupcakes for Abu Dhabi/);
 assert.match(chat,/id="research-fresh-form"[^>]*data-research-entry/);
 assert.match(chat,/aria-label="Send message"/);assert.match(chat,/Ask about these suppliers or enter a new sourcing request/);
 assert.match(chat,/Explore the evidence/);
 assert.match(chat,/Start a fresh search/);
 assert.doesNotMatch(chat,/Raw source text|earlier.*charge|0\.065032/i);
 assert.match(work,/id="research-run-usage"[\s\S]*Earlier AI charge needs review[\s\S]*0\.065032 reserved/);
 assert.match(work,/Raw source text stays in the record/);
 assert.match(work,/class="explore-map-node" data-research-source="source"/);
 assert.match(work,/aria-controls="explore-gaps-0" aria-expanded="false"/);
 assert.match(work,/Confirm delivery &lt;terms&gt;/);
});


test('Explore renders a reviewed choice and its exact passage for an additional purchase',()=>{
  const basis='a'.repeat(64);
  const html=renderResearch({...data,research:research('diminishing_returns'),research_online:{
    scope:'desk lamps',area:'Abu Dhabi',status:'completed',basis,checks:[],
    refinement:{question:'How should the lamp mount?',choice:'clamp-mount',
      options:[{value:'all',label:'Show all leads',count:2},{value:'clamp-mount',label:'Clamp mount',count:1}]},
    sources:[{id:'index_document_aabbccddeeff0011',name:'Example Clamp Supplier',kind:'supplier',
      url:'https://clamp.example.org/lamps',passage:'Desk lamps with an adjustable clamp for shared workstations.',
      checked_at:'2026-11-15T01:00:00Z'}],
  }},health);
  assert.match(html,/How should the lamp mount\?/);
  assert.match(html,/name="choice" value="clamp-mount" required\s+checked/);
  assert.match(html,/Desk lamps with an adjustable clamp for shared workstations/);
  assert.match(html,/data-online-lead="index_document_aabbccddeeff0011"/);
});

test('Research puts limits beside the transcript and ignores an old running row after the run finished',()=>{
 const record=research('answer_ready',{index_only:true,report_retrieval:{pools:{
  saved_case:{status:'zero'},internal_directory:{status:'failed'},public_index:{status:'out_of_scope'},
 }}});
 record.actions=[{request_key:'old-request',kind:'model',status:'running',input:{},result:{}}];
 const [chat,work]=renderResearch({...data,goal_first:{},research:record},health).split('<aside class="agent-work-column');
 assert.doesNotMatch(chat,/Case research limits|Research window deadline|Research is queued|last request is finishing/);
 assert.match(chat,/Saved cases · checked, no matches/);
 assert.match(chat,/Supplier directory · could not check/);
 assert.match(chat,/Public supplier index · outside its reviewed coverage/);
 assert.match(chat,/made no live web requests/);
 assert.match(work,/id="research-run-usage"[\s\S]*Case research limits/);
 assert.match(work,/form="research-prepare-form" name="max_requests"/);
});

test('Earlier online checks and reserved data appear under Run and usage',()=>{
 const online={status:'completed',checks:[],sources:[],run_history:[
  {name:'Earlier supplier',status:'partial',at:'2026-11-15T06:00:00Z',requests:2,
   reason:'Page exceeded the read limit',reserved_bytes:350000},
 ]};
 const [chat,work]=renderResearch({...data,research:research('answer_ready'),research_online:online},health).split('<aside class="agent-work-column');
 assert.doesNotMatch(chat,/Earlier supplier|Page exceeded the read limit|data usage is still reserved/);
 assert.match(work,/id="research-run-usage"[\s\S]*Earlier supplier[\s\S]*Check incomplete[\s\S]*Page exceeded the read limit[\s\S]*Some data usage is still reserved/);
});

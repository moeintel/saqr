import test from 'node:test';
import assert from 'node:assert/strict';
import { AGENTS, renderAgentNewConversation, renderAgentWorkspace, renderAgentPanel, renderAgentSavedCases, renderAgentConversation, renderAgentHeader } from '../src/agents/workspace.js';
import { renderTab } from '../src/cases/workspace.js';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import {renderAgentMethod} from '../src/agents/conversation.js';

const data = {id:'case',title:'Photography',description:'Photograph a two-day conference',category:'event photography services',jurisdiction:'Abu Dhabi, UAE',status:'active',active_requirement_version:1,requirements:{requirements:[]},requirement_versions:[],suppliers:[],documents:[],evidence:[],quotations:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[]};

test('every specialist method names the active proposal and keeps quality claims bounded',()=>{
  for(const {stage} of AGENTS){
    const html=renderAgentMethod(stage);
    assert.match(html,/Fall 2026 Final Proposal/);assert.match(html,/Local checks do not establish live quality/);
    assert.doesNotMatch(html,/Master Proposal v1\.7|Market Research core v1\.2/);
  }
});

test('goal-first specialist headers distinguish working drafts from confirmed requirements',()=>{
  const record={...data,goal_first:{draft_version:4,confirmed_requirement_version:null}};
  for(const {stage} of AGENTS){
    const html=renderAgentHeader(record,stage);
    assert.match(html,/Working v4 · Requirements not confirmed/);assert.doesNotMatch(html,/Brief v1/);
  }
});

test('confirmed goal-first headers report current native requirements and retain recorded fallback',()=>{
  for(const {stage} of AGENTS){
    const confirmed={...data,active_requirement_version:3,goal_first:{draft_version:7,confirmed_requirement_version:2}};
    assert.match(renderAgentHeader(confirmed,stage),/Requirements v3/);assert.doesNotMatch(renderAgentHeader(confirmed,stage),/Requirements not confirmed|Brief v1/);
    const fallback={...confirmed,active_requirement_version:null,requirements:{requirements:[]}};
    assert.match(renderAgentHeader(fallback,stage),/Requirements v2/);
  }
});

test('legacy specialist header version labels remain unchanged',()=>{
  for(const {stage} of AGENTS){
    assert.match(renderAgentHeader({...data,active_requirement_version:5},stage),/Brief v5/);
    assert.doesNotMatch(renderAgentHeader(data,stage),/Working v|Requirements not confirmed/);
  }
});

test('five specialist workspaces expose their own jobs; only commercial uses the offer-upload journey', () => {
  assert.equal(AGENTS.length,5);
  const brief=renderTab(data,'agent-brief');
  assert.match(brief,/Help me build the brief/);
  assert.match(brief,/Save new requirement version/);
  const research=renderTab(data,'agent-research');
  assert.match(research,/Live web search is not connected/);
  assert.match(research,/Search terms/);
  assert.match(research,/Add a supplier you already know/);
  const qualification=renderTab(data,'agent-qualification');
  assert.match(qualification,/Check current suppliers/);
  const outreach=renderTab(data,'agent-outreach');
  assert.match(outreach,/Add the supplier/);
  const populated=renderTab({...data,suppliers:[{id:"s",name:"Example",website:"https://example.com"}]},"agent-outreach");
  assert.match(populated,/data-open-engage-thread>Open supplier thread/);
  for(const html of [brief,research,qualification,outreach]) assert.doesNotMatch(html,/agent-document-form/);
  assert.match(renderAgentWorkspace(data,'comparison'),/agent-document-form/);
});

test('agents start a new task separately from visible saved-case choices', () => {
  assert.doesNotMatch(renderAgentNewConversation('research'),/agent-launch-form/);
  assert.match(renderAgentSavedCases([{...data,conversation_activity:{research:{status:'succeeded'}}}],'research'),/data-case="case" data-view="agent-research"/);
  assert.doesNotMatch(renderAgentNewConversation('research'),/option value="case"/);
  assert.match(renderAgentNewConversation('research'),/agent-direct-form/);
  assert.match(renderAgentNewConversation('research'),/shared case record/);
});

test('Outreach starter wording excludes private case text and keeps applied wording', () => {
  const record = {...data, description:'Robot arms. Internal budget AED 160,000. Buyer-only note.',
    suppliers:[{id:'supplier',name:'Example'}]};
  const html = renderTab(record,'agent-outreach','supplier');
  const starter = html.match(/<textarea id="accepted-rfq-supplier"[^>]*>(.*?)<\/textarea>/s)?.[1];
  assert.match(starter,/itemized quotation/i);
  assert.doesNotMatch(starter,/160,000|Buyer-only note/);
  assert.match(html,/Request wording — starter wording/);
  assert.match(html,/Starter wording · no draft applied/);
  const applied = renderTab({...record,drafts:[{surface:'rfq',supplier_id:'supplier',status:'applied',
    body:'Buyer-approved quotation request.',requirement_version:1}]},'agent-outreach','supplier');
  assert.match(applied,/Request wording — accepted text/);
  assert.match(applied,/id="accepted-rfq-supplier"[^>]*>Buyer-approved quotation request\./);
});

test('goal-first Research offers one review window and shows saved limits on later turns', async () => {
  const {renderResearch} = await import('../src/agents/research.js');
  const record = {...data,goal_first:{draft_version:1}};
  const fresh = renderResearch(record);
  assert.match(fresh,/name="minutes"[^>]*max="60"[^>]*value="60"/);
  assert.match(fresh,/name="max_requests"[^>]*value="20"/);
  const research = {status:'prepared',actions:[],usage:{requests:1},state:{initial_minutes:15,
    limits:{max_requests:16},conversation:[],coverage:[],gaps:[],sources:[],candidates:[]}};
  const saved = renderResearch({...record,research});
  assert.match(saved,/name="minutes"[^>]*value="15" readonly/);
  assert.match(saved,/name="max_requests"[^>]*value="16" readonly/);
});

test('each live agent dashboard retains its task controls, examples and saved-case continuation', () => {
  const questions=['What do you need to buy?','What would you like to find?','What should we check?','What should we ask the supplier?','What would you like to understand?'];
  const cases=[{...data,title:'Photography <brief>'},{...data,id:'stopped',status:'stopped'},{...data,id:'illustrative',data_label:'illustrative_scenario'}];
  for(const [index,agent] of AGENTS.entries()) {
    const html=renderAgentPanel(cases,agent.stage,{agent_personas:{[agent.stage]:'gen-5'}},false,'new');
    assert.ok(html.includes(questions[index]));
    assert.match(html,/specialist-avatar workspace-photo/);
    assert.match(html,/id="agent-start-heading" tabindex="-1"/);
    assert.ok(html.includes(`data-agent-persona="${agent.stage}"`));
    assert.match(html,/id="agent-direct-form"/);
    assert.match(html,/name="description" required minlength="10" maxlength="4000"/);
    assert.doesNotMatch(html,/agent-task-details|name="title"|name="jurisdiction"/);
    assert.equal((html.match(/<textarea/g)||[]).length,1);
    assert.equal((html.match(/data-agent-example=/g)||[]).length,2);
    const continuation=renderAgentSavedCases(cases.map(item=>({...item,conversation_activity:{[agent.stage]:{status:'succeeded'}}})),agent.stage);
    assert.doesNotMatch(continuation,/<select|<details/);
    assert.match(continuation,/data-case="case"/);
    assert.match(continuation,/Photography &lt;brief&gt;/);
    assert.doesNotMatch(continuation,/data-case="illustrative"/);
    assert.match(continuation,/data-case="stopped"/);assert.match(continuation,/Review saved case/);
    assert.equal((continuation.match(/data-case="case"/g)||[]).length,1);
  }
  assert.match(renderAgentPanel([],'research'),/class="command-workspace-heading"/);
  assert.doesNotMatch(renderAgentPanel([],'research'),/Workspace<\/b> · New task/);
  assert.match(renderAgentPanel([],'research',{},true),/command-agent-context/);
  assert.doesNotMatch(renderAgentPanel([],'research'),/Return to Command|Close workspace|command-agent-panel-head/);
});

test('the saved shared frame retains every role tool and conversation controls', () => {
  for(const agent of AGENTS) {
    const html=renderTab(data,`agent-${agent.stage}`);
    assert.match(html,/specialist-avatar workspace-photo/);
    assert.ok(html.includes(`Change ${agent.name.replaceAll('&','&amp;')} avatar`));
    assert.match(html,/id="agent-heading" tabindex="-1"/);
    assert.match(html,/Case overview →/);
    assert.match(html,agent.stage==='research'?/id="research-prepare-form"/:/id="agent-conversation-form"/);
  }
  const turn={agent:'brief',message:'Need <photography>',reply:'Check <date>',status:'completed',source_ids:['source'],is_stale:true,model:{label:'Recorded model'},created_at:'2026-10-10T10:30:00Z'};
  const html=renderAgentConversation({...data,evidence:[{id:'source'}],agent_conversations:[turn]},'brief',{model_configured:true});
  assert.match(html,/Need &lt;photography&gt;/);assert.match(html,/Check &lt;date&gt;/);
  assert.match(html,/data-evidence="source"/);assert.match(html,/Earlier context/);
  assert.match(html,/title="Recorded model"/);assert.match(html,/<time[^>]*>10 Oct, 14:30<\/time>/);
  for(const caseData of [{...data,status:'stopped'},{...data,agent_conversations:[{...turn,status:'pending',created_at:new Date().toISOString()}]},{...data,agent_conversations:Array(20).fill(turn)}]) {
    assert.match(renderAgentConversation(caseData,'brief',{model_configured:true}),/class="chat-send"[^>]*disabled/);
  }
  assert.match(renderAgentConversation(data,'brief',{model_configured:false}),/AI status needs checking/);
  assert.match(renderAgentConversation({...data,agent_conversations:[{...turn,status:'failed',error:'Unavailable <retry>'}]},'brief'),/Reply unavailable\.[\s\S]*Your message is saved/);
});

test('research shows retained query and source while candidate claims remain unqualified', () => {
  const html=renderTab({...data,activity:[{id:'search',event_type:'market_search_completed',detail:{query:'photography Abu Dhabi',provider:'ReplaySearchAdapter',candidates:[{name:'Example <supplier>',passage:'Offers photography',source_label:'Directory',source_uri:'https://example.test'}]}}]},'agent-research');
  assert.match(html,/photography Abu Dhabi/);
  assert.match(html,/Example &lt;supplier&gt;/);
  assert.match(html,/Add candidate with source/);
});

test('current source is locked while earlier approved versions remain byte-preserved', () => {
  const lock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.3/SOURCE_LOCK.json',import.meta.url)));
  const hash=(path)=>createHash('sha256').update(readFileSync(new URL(`../../${path}`,import.meta.url))).digest('hex');
  assert.equal(hash(lock.canonicalPath),lock.canonicalSha256);
  assert.equal(hash(lock.previousReference.path),lock.previousReference.sha256);
  assert.equal(lock.previousReference.sha256,'5121ed8283a7283a5fb4e1929c04048ad0e5fb2001b47a46b34b772962e97a68');
  const earlier=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.2/SOURCE_LOCK.json',import.meta.url)));
  assert.equal(hash(earlier.previousReference.path),earlier.previousReference.sha256);
});

test('qualification never presents earlier passed gates as a current assessment', () => {
  const html = renderTab({ ...data, qualifications:[{supplier_id:'s',supplier_name:'Synthetic supplier',is_stale:true,gates:[{label:'Quantity',expected:200,actual:200,status:'pass'}]}], latest_decision_package: { is_stale: true, comparison: [
    { supplier_name: 'Synthetic supplier', supplier_id: 's', gates: [{ label: 'Quantity', expected: 200, actual: 200, status: 'pass' }] },
  ] } }, 'agent-qualification');
  assert.doesNotMatch(html, /Meets requirement/);
  assert.match(html, /Earlier checks remain in the saved case history/);
});

test('commercial review distinguishes buyer planning context from supplier facts', () => {
  const analysis={id:'a',agent:'comparison',status:'recorded',created_at:'today',model:{provider:'deterministic_table_extraction'},body:{
    offer:{supplier_name:'Synthetic supplier',currency:null,lines:[],conditions:[],buyer_assumptions:{currency:'AED',delivery_date:'2027-05-14',note:'Buyer supplied this planning context'}},
    assessment:{currency:'AED',known_subtotal:'100',before_tax:'100',conditional_total:'105',commercial_action:'HOLD',lines:[],charges:[],questions:['Supplier must confirm delivery'],benchmarks:[],benchmark_status:'No verified comparable benchmark available'},
  }};
  const html=renderAgentWorkspace({...data,agent_analyses:[analysis]},'comparison');
  assert.match(html,/Supplier currency:<\/strong> Unstated/);
  assert.match(html,/Buyer assumes: AED · delivery 2027-05-14/);
  assert.match(html,/105.00 AED/);
  assert.match(html,/fieldset disabled/);
  assert.match(html,/Buyer supplied this planning context/);
});

test('buyer review adds assumptions without editing supplier currency or delivery evidence', async () => {
  const {reviewedOffer}=await import('../src/agents/workspace.js');
  const values={'assumed_currency':'aed','assumed_delivery_date':'2027-05-14','review_note':'Buyer planning; supplier must confirm'};
  const form={querySelectorAll:()=>[],querySelector:(selector)=>({value:values[selector.match(/name="(.+?)"/)[1]]})};
  const original={currency:null,currency_source:null,lines:[],conditions:[]};
  const result=reviewedOffer(form,{body:{offer:original}});
  assert.equal(result.currency,null);
  assert.deepEqual(result.conditions,[]);
  assert.deepEqual(result.buyer_assumptions,{currency:'AED',delivery_date:'2027-05-14',note:values.review_note});
  assert.equal(original.buyer_assumptions,undefined);
});

test('buyer assumption labels follow the offer into supplier, decision and portfolio views', async () => {
  const {renderPortfolioWorkspace}=await import('../src/portfolio.js');
  const {valueText}=await import('../src/cases/presentation.js');
  const commercial={currency:null,quoted_grand_total:'100',lines:[{rate_basis:'fixed'},{rate_basis:'component'}],charges:[],conditions:[],buyer_assumptions:{currency:'AED',delivery_date:'2027-05-14',note:'Buyer planning'}};
  const quote={id:'q',supplier_id:'s',case_id:'case',revision:1,currency:'AED',created_at:'2026-10-09T00:00:00Z',commercial,terms:{}};
  const supplier={id:'s',name:'Synthetic supplier',case_id:'case',latest_quotation:quote,pending_replies:0};
  const comparison={supplier_id:'s',supplier_name:supplier.name,quote_revision:1,eligible:false,unknowns:['Supplier confirmation required'],gates:[],total:'105',currency:'AED'};
  const caseData={...data,messages:[],outbox:[],drafts:[],mandate:{allowed_actions:["compare_offers"]},completion:{minimum_comparable_quotes:1},suppliers:[supplier],quotations:[quote],evidence:[{id:'e',supplier_id:'s',claim_key:'quotation',source_label:'Synthetic source',version:1,value:commercial,evidence_status:'supplier_stated',scope:'quotation'}],latest_decision_package:{status:'needs_review',is_stale:false,requirement_version:1,comparison:[comparison],recommendation:{reason:'Hold for confirmation'}}};
  const views=[renderTab(caseData,'suppliers','s'),renderTab(caseData,'decision'),renderTab(caseData,'desk'),renderPortfolioWorkspace('suppliers',{data:{items:[supplier]}},{supplierView:'cases'}),renderPortfolioWorkspace('quotations',{data:{items:[{...quote,item_type:'quotation',supplier_name:supplier.name}]}})];
  for(const html of views){assert.match(html,/Buyer assumes AED/);assert.match(html,/Buyer plans delivery 2027-05-14/);}
  assert.equal(valueText(commercial),'1 priced service entries · 1 included components · 0 charges · 0 conditions · Currency unstated');
  assert.doesNotMatch(views[0],/rate basis:/);
});

test('research preserves incomplete outcomes, exact sources and usage without inventing a cost', async()=>{
  const {renderResearch,researchSource,researchAllowance}=await import('../src/agents/research.js');
  const research={status:'paused',requirement_version:1,reason:'Buyer paused',usage:{requests:5,model_units:450,tool_credits:2,cost_aed:null,estimated:true},actions:[],state:{goal:'Find event suppliers',location:'Abu Dhabi',depth:'standard',remaining_seconds:120,limits:{max_requests:64,max_model_units:1152000,max_tool_credits:128,max_cost_aed:null},plan:['Event scope'],coverage:[],gaps:['Date unconfirmed'],sources:[{id:'source',title:'Supplier site',url:'https://example.com',type:'page',text:'Dinner <script> is supplier stated',retrieved_at:'2026-10-09T00:00:00Z'}],candidates:[{name:'Example <events>',website:'https://example.com',source_id:'source',passage:'Dinner <script>',summary:'Scope needs checking',fit:'partial',evidence_state:'supplier_stated'}]}};
  const html=renderResearch({...data,research});
  assert.match(renderResearch({...data,jurisdiction:'Buyer location requires confirmation'}),/name="location" minlength="2" maxlength="160" value=""/);
  assert.match(html,/Paused/);assert.match(html,/Date unconfirmed/);assert.match(html,/Example &lt;events&gt;/);assert.match(html,/max="200"/);
  const source=researchSource({...data,research},'source');
  assert.match(source,/Dinner &lt;script&gt;/);assert.match(source,/not independent confirmation/);
  const allowance=researchAllowance({...data,research});
  assert.match(allowance,/does not start it automatically/);assert.match(allowance,/Unavailable/);assert.doesNotMatch(allowance,/0 AED/);
  const stale=renderResearch({...data,research:{...research,status:'changed',is_stale:true}});
  assert.doesNotMatch(stale,/data-action="research-handoff"/);
  assert.doesNotMatch(html,/data-action="research-handoff"/);
  assert.match(html,/complete final evidence review/);
  assert.match(renderResearch({...data,research:{...research,state:{...research.state,review_current:true}}}),/data-action="research-handoff"/);
  const stopped=renderResearch({...data,research:{...research,status:'stopped'}});
  assert.doesNotMatch(stopped,/data-action="research-handoff"/);
  assert.match(stopped,/disabled>Search available source/);
  assert.match(stopped,/aria-label="Select Example &lt;events&gt;" disabled/);
});

test('research conversation keeps region suggestions separate and exposes a reviewed media goal',async()=>{
  const {renderResearch}=await import('../src/agents/research.js');
  const health={model_configured:true,search:{provider:'replay',configured:true},regionSuggestion:'Dubai',research_categories:['Marketing & Media','Events & Hospitality']};
  const empty=renderResearch({...data,jurisdiction:'Unconfirmed'},health);
  assert.match(empty,/Command map suggestion: Dubai/);
  assert.match(empty,/name="location"[^>]*value=""/);
  assert.match(empty,/Hypothetical \/ development replay/);
  assert.match(empty,/Reply allowance/);
  const research={status:'prepared',reason:'Review before searching',usage:{requests:2},actions:[],state:{goal:'Two photographers for five hours each at a university event',location:'Abu Dhabi',mode:'suppliers',category_group:'Marketing & Media',specific_purchase:'Event photography',initial_minutes:5,remaining_seconds:299.5,limits:{max_requests:12},conversation:[{role:'buyer',text:'two photographers for five hours each'}],intake:{known_details:[{label:'Crew',value:'two photographers'}],unknowns:['Event date']},coverage:[],gaps:[],sources:[],candidates:[]}};
  const html=renderResearch({...data,research,jurisdiction:'Unconfirmed'},health);
  assert.match(html,/<h3>Review, then start<\/h3>/);
  assert.match(html,/>Marketing &amp; Media<\/option>/);
  assert.match(html,/<dt>Crew<\/dt><dd>two photographers<\/dd>/);
  assert.match(html,/5 minutes available/);
  assert.match(html,/Event date/);
  assert.doesNotMatch(html,/Command map suggestion/);
});

test('revising a researched goal makes earlier findings review-only until another investigation',async()=>{
  const {renderResearch}=await import('../src/agents/research.js');
  const research={status:'prepared',usage:{requests:7},actions:[],state:{draft_changed:true,goal:'Research a changed request',location:'Abu Dhabi',limits:{max_requests:12},remaining_seconds:200,conversation:[],coverage:[],gaps:[],sources:[],candidates:[{name:'Earlier supplier',source_id:'old',passage:'Earlier scope',summary:'Earlier finding',source_type:'page'}]}};
  const html=renderResearch({...data,research},{model_configured:true});
  assert.match(html,/revised goal has not been researched/);
  assert.doesNotMatch(html,/data-action="research-handoff"/);
});

test('the purchasing requirement summary preserves minimum, maximum and inclusion rules',()=>{
 const html=renderTab({...data,requirements:{requirements:[
 {key:'crew',label:'Photographers',value:2,operator:'gte',mandatory:true},
 {key:'delivery',label:'Delivery',value:7,unit:'days',operator:'lte',mandatory:true},
 {key:'scope',label:'Scope',value:'Edited images',operator:'contains',mandatory:false}
 ]}},'agent-brief');
 assert.match(html,/<dd>At least 2<\/dd>/);assert.match(html,/<dd>At most 7 days<\/dd>/);assert.match(html,/<dd>Includes Edited images<\/dd>/);assert.match(html,/Must-have/);assert.match(html,/Preference/);
});

test('routine saved headers stay quiet while work and attention remain visible',()=>{
  for(const stage of ['brief','qualification','comparison','outreach']){
    const idle=renderAgentHeader({...data,agent_conversations:[]},stage);
    assert.match(idle,/<span class="agent-heading-state" hidden data-work-state="saved"/);
    const failed=renderAgentHeader({...data,agent_conversations:[{agent:stage,status:'failed'}]},stage);
    assert.match(failed,/<span class="agent-heading-state"  data-work-state="attention"/);
  }
});

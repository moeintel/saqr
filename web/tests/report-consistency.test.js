import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearchReport} from '../src/agents/research-report.js';
import {researchModeHelp,syncResearchPlan,renderResearch} from '../src/agents/research.js';
import {readFileSync} from 'node:fs';
const report={version:3,status:'Partial',review:{status:'incomplete',reason:'Complete review is unfinished.'},request:{goal:'Photography',area:'Dubai',target:5,source_mode:'saved',brief_version:2,as_of:null,allowance:{limits:{max_requests:16},automatic_public:false},unknowns:[]},suppliers:[{reference:'42',name:'Studio',origin:'public',reason:'Public source retrieved.',proposed_summary:'Dubai coverage remains unconfirmed <proposal>.',summary_review_status:'provisional',service_evidence:'Exact UAE text.',area:'Dubai · Unreviewed — coverage is not established',status:'Public lead — needs evidence review',gaps:['Coverage'],ranking:'Not qualification',source_id:'one'}],requirements:[{requirement:'Serve Dubai',status:'unreviewed',reason:'Complete review is unfinished.',proposed_status:'supported',proposed_reason:'UAE-wide wording',review_status:'provisional',sources:['one'],owner:'public_source'}],coverage:{checkpoint:{pools:{}},activities:[],limitations:[]},recommendation:{next_step:'Review gaps.',reason:'One public candidate; review unfinished.',handover_available:false}};
test('unreviewed summaries and coverage are explicit proposals, never verified matches',()=>{
 const html=renderResearchReport(report);
 assert.match(html,/Provisional report — review needed/);assert.match(html,/>Unreviewed</);assert.match(html,/Unreviewed model proposal/);
 assert.match(html,/&lt;proposal&gt;/);assert.doesNotMatch(html,/<proposal>/);
 assert.doesNotMatch(html,/Verified|>Supported<|>Potential fit</);assert.match(html,/Handover is blocked/);
 assert.equal((html.match(/<h3>/g)||[]).length,5);
});
test('a reviewed Partial report distinguishes text support from supplier qualification',()=>{
 const html=renderResearchReport({...report,review:{status:'reviewed',reason:'Text support is not independent verification.'},suppliers:[{...report.suppliers[0],summary_review_status:'reviewed'}],requirements:[{...report.requirements[0],status:'supported',owner:'none',review_status:'reviewed'}]});
 assert.match(html,/Text-support review complete/);assert.match(html,/Reviewed interpretation/);assert.match(html,/>Text-supported</);assert.match(html,/Evidence review/);
 assert.doesNotMatch(html,/Unreviewed model proposal/);assert.match(html,/Handover is blocked/);
});
test('saved/private/case setup never advertises an available crawl quota',()=>{
 for(const mode of ['saved','private','case']){
  assert.doesNotMatch(researchModeHelp(mode),/200|64 MiB|20 new domains|three pages/);
  assert.match(researchModeHelp(mode),/No (new |public discovery or )?website reads|No public discovery/);
 }
 for(const mode of ['all','public']){assert.match(researchModeHelp(mode),/ceilings/);assert.match(researchModeHelp(mode),/remaining quotas/);}
});
test('live setup summary follows edited time, count, source choice and text without HTML injection',()=>{
 const fields={goal:{value:'<not HTML>'},location:{value:'Dubai'},depth:{value:'standard'},max_requests:{value:'12'},minutes:{value:'10'},source_mode:{value:'saved'}};
 const nodes=Object.fromEntries(['[data-research-plan-goal]','[data-research-plan-summary]','[data-research-mode-help]'].map(k=>[k,{textContent:''}]));
 const form={id:'research-start-form',elements:{namedItem:n=>fields[n]},querySelector:n=>nodes[n]};syncResearchPlan(form);
 assert.equal(nodes['[data-research-plan-summary]'].textContent,'Dubai · standard depth · 12 requests / 10 minutes');
 assert.equal(nodes['[data-research-plan-goal]'].textContent,'<not HTML>');
 assert.doesNotMatch(nodes['[data-research-mode-help]'].textContent,/200|64 MiB/);
 fields.minutes.value='7';fields.source_mode.value='public';syncResearchPlan(form);
 assert.match(nodes['[data-research-plan-summary]'].textContent,/7 minutes/);assert.match(nodes['[data-research-mode-help]'].textContent,/200 HTTP/);
 assert.doesNotThrow(()=>syncResearchPlan(null));
});
test('report tables can scroll with keyboard without compressing prose into single words',()=>{
 const css=readFileSync(new URL('../src/styles.css',import.meta.url),'utf8');
 const html=renderResearchReport(report);
 assert.match(html,/role="region" tabindex="0" aria-label="Scrollable research table"/);
 assert.match(css,/unified-research-report table\{min-width:720px/);assert.match(css,/min-width:960px/);
 assert.match(css,/overflow-x:auto;overscroll-behavior-x:contain/);
});
test('confirmed buyer facts stay visible with origin and explicit unknown state; values stay escaped',()=>{
 const html=renderResearchReport({...report,request:{...report.request,confirmed_facts:[{label:'Budget <label>',value:'not confirmed <value>',role:'buyer_unknown'},{label:'Research mode',value:'Saved only',role:'research_instruction'}]}});
 assert.match(html,/Budget &lt;label&gt; · Not confirmed by buyer/);assert.match(html,/not confirmed &lt;value&gt;/);assert.match(html,/Research instruction/);assert.match(html,/Buyer-provided; not supplier evidence/);
 assert.doesNotMatch(html,/<label>|<value>/);assert.match(html,/Handover is blocked/);
});
test('historical reports without typed buyer facts retain their existing five-section rendering',()=>{
 const html=renderResearchReport(report);assert.equal((html.match(/<h3>/g)||[]).length,5);assert.doesNotMatch(html,/Buyer-provided; not supplier evidence/);
});

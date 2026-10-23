import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {renderResearchReport} from '../src/agents/research-report.js';
const check={requirement_key:'req:crew_count',label:'Crew <minimum>',mandatory:true,operator:'gte',expected:2,unit:'photographers',actual:1,actual_unit:'photographers',status:'fail',reason:'Recorded crew is below the confirmed minimum.',fact_refs:['fact<one>'],source_refs:['native'],subject_kind:'item',subject_ref:'offer<one>',exclusion_applied:true};
const report={status:'Partial',request:{goal:'Event photography',area:'Dubai',target:5,source_mode:'saved',brief_version:1,as_of:null,allowance:{limits:{max_requests:16},automatic_public:false},unknowns:[]},suppliers:[{reference:'0007',name:'Example Studio',origin:'private',reason:'Saved service clue',service_evidence:'Exact source evidence',area:'Unknown',status:'Possible lead — needs review',gaps:['Confirm availability'],ranking:'Not qualification',source_id:'s',requirement_checks:[{...check,status:'unknown',actual:null,reason:'No comparable native fact.'}]}],requirements:[],coverage:{checkpoint:{pools:{}},activities:[],limitations:[]},recommendation:{next_step:'Review the gaps',reason:'Incomplete evidence',handover_available:false},requirement_screening:{status:'current',reason:'Current native checks',excluded_sources:1,excluded:[{pool:'saved_case',source_ref:'native<one>',checks:[check]}],exclusions_cutoff:false}};
test('requirement checks retain rule, reference, unknown and exact evidence without certification',()=>{
 const html=renderResearchReport(report);
 assert.match(html,/Requirement checks \(1\)/);assert.match(html,/At least 2 photographers/);assert.match(html,/Must-have/);assert.match(html,/Unknown/);
 assert.match(html,/fact&lt;one&gt;/);assert.doesNotMatch(html,/<minimum>|<one>|Verified supplier/);
 assert.equal((html.match(/<h3>/g)||[]).length,5);assert.match(html,/Handover is blocked/);
});
test('bounded exclusions count evidence records and expose reasons separately',()=>{
 const html=renderResearchReport(report);
 assert.match(html,/1 evidence records excluded/);assert.match(html,/Records are not distinct suppliers/);assert.match(html,/Excluded matches and reasons/);
 assert.match(html,/native&lt;one&gt;/);assert.match(html,/Recorded crew is below/);
 assert.doesNotMatch(html,/<one>/);
 const cutoff=renderResearchReport({...report,requirement_screening:{...report.requirement_screening,exclusions_cutoff:true}});
 assert.match(cutoff,/bounded list is partial/);
});
test('incomplete and stale screening show the decision and withhold cached private actuals',()=>{
 const html=renderResearchReport({...report,suppliers:[{...report.suppliers[0],requirement_checks:[{...check,actual:'PRIVATE_ACTUAL_CANARY'}]}],requirement_screening:{status:'needs_review',reason:'Current access <changed>',excluded_sources:null,excluded:[]}});
 assert.match(html,/role="alert"/);assert.match(html,/Current access &lt;changed&gt;/);assert.match(html,/Current requirement checks are unavailable/);
 assert.doesNotMatch(html,/PRIVATE_ACTUAL_CANARY|evidence records excluded|native&lt;one&gt;/);
});
test('literal zero and false remain facts, not missing values',()=>{
 const html=renderResearchReport({...report,suppliers:[{...report.suppliers[0],requirement_checks:[{...check,expected:false,actual:false,unit:null,actual_unit:null,operator:'equals',status:'pass'},{...check,expected:0,actual:0,unit:null,actual_unit:null,status:'pass'}]}]});
 assert.match(html,/Equals false/);assert.match(html,/>false</);assert.match(html,/At least 0/);assert.match(html,/>0</);
});
test('no formal must-haves cannot be presented as fully checked free text',()=>{
 const html=renderResearchReport({...report,requirement_screening:{status:'current',confirmed_rules:0,confirmed_must_haves:0,excluded_sources:0,excluded:[]}});
 assert.match(html,/No formal must-haves were confirmed/);assert.match(html,/Free-text needs remain subject to evidence review/);
 assert.doesNotMatch(html,/0 evidence records excluded/);
});
test('current architecture follows the locked style and four authorized concept views changed',()=>{
 const root=new URL('../../',import.meta.url),read=p=>readFileSync(new URL(p,root),'utf8');
 const data=JSON.parse(read('docs/governance/implementation/requirement-screening-2026-10-21/CONCEPT_SYNC.json'));
 const successor=JSON.parse(read('docs/governance/implementation/report-consistency-2026-10-22/CONCEPT_SYNC.json'));
 const validationRepair=JSON.parse(read('docs/governance/implementation/market-validation-repairs-2026-10-22/CONCEPT_SYNC.json'));
 const correctionPacking=JSON.parse(read('docs/governance/implementation/market-correction-packing-2026-10-22/CONCEPT_SYNC.json'));
 const freshSaved=JSON.parse(read('docs/governance/implementation/fresh-saved-validation-2026-10-22/CONCEPT_SYNC.json'));
 const findingIdentity=JSON.parse(read('docs/governance/implementation/finding-identity-feedback-2026-10-22/CONCEPT_SYNC.json'));
 const longSource=JSON.parse(read('docs/governance/implementation/long-source-review-2026-10-22/CONCEPT_SYNC.json'));
 const scanRepair=JSON.parse(read('docs/governance/implementation/scan-response-repair-2026-10-22/CONCEPT_SYNC.json'));
 const coverageRepair=JSON.parse(read('docs/governance/implementation/open-coverage-repair-2026-10-22/CONCEPT_SYNC.json'));
 const completionRepair=JSON.parse(read('docs/governance/implementation/research-completion-repair-2026-10-22/CONCEPT_SYNC.json'));
 const agentRepair=JSON.parse(read('docs/governance/implementation/agent-completion-repair-2026-10-22/CONCEPT_SYNC.json'));
 const answerPhase=JSON.parse(read('docs/governance/implementation/ifm-answer-phase-2026-10-22/CONCEPT_SYNC.json'));
 const draftLatency=JSON.parse(read('docs/governance/implementation/ifm-draft-latency-2026-10-22/CONCEPT_SYNC.json'));
 const ifmGateway=JSON.parse(read('docs/governance/implementation/ifm-gateway-repair-2026-10-22/CONCEPT_SYNC.json'));
 const ifmLocal=JSON.parse(read('docs/governance/implementation/ifm-local-json-schema-2026-10-22/CONCEPT_SYNC.json'));
 const savedCompletion=JSON.parse(read('docs/governance/implementation/saved-research-completion-2026-10-22/CONCEPT_SYNC.json'));
 const concepts=JSON.parse(read('five-agents-concepts.html').match(/<script[^>]*id="concept-pages"[^>]*>([\s\S]*?)<\/script>/)[1]);
 assert.equal(data.other_eight_exact,true);assert.equal(data.changed.length,4);
 for(const [name,page] of Object.entries(concepts.pages)){
  const hash=createHash('sha256').update(page.html).digest('hex');
  assert.equal(successor.before[name],data.after[name],name+' exact screening predecessor');
  assert.equal(validationRepair.before[name],successor.after[name],name+' exact report-review predecessor');
  assert.equal(correctionPacking.before[name],validationRepair.after[name],name+' exact validation predecessor');
  assert.equal(freshSaved.before[name],correctionPacking.after[name],name+' exact correction predecessor');
  assert.equal(findingIdentity.before[name],freshSaved.after[name],name+' exact fresh validation predecessor');
  assert.equal(longSource.before[name],findingIdentity.after[name],name+' exact finding identity predecessor');
  assert.equal(scanRepair.before[name],longSource.after[name],name+' exact long-source predecessor');
  assert.equal(coverageRepair.before[name],scanRepair.after[name],name+' exact scan-format predecessor');
  assert.equal(completionRepair.before[name],coverageRepair.after[name],name+' exact uncertainty predecessor');
  assert.equal(agentRepair.before[name],completionRepair.after[name],name+' exact completion predecessor');
  assert.equal(answerPhase.before[name],agentRepair.after[name],name+' exact evidence-role predecessor');
  assert.equal(draftLatency.before[name],answerPhase.after[name],name+' exact answer-phase predecessor');
  assert.equal(ifmGateway.before[name],draftLatency.after[name],name+' exact draft-latency predecessor');
  assert.equal(ifmLocal.before[name],ifmGateway.after[name],name+' exact gateway predecessor');
  assert.equal(savedCompletion.before[name],ifmLocal.after[name],name+' exact full-schema predecessor');
  assert.equal(hash,savedCompletion.after[name],name);
  if(data.changed.includes(name))assert.match(page.html,/id="requirement-screening"/);
  else assert.equal(hash,data.before[name],name+' preserved exactly');
 }
 const svg=read('docs/reviews/2026-10-21-requirement-screening-implementation/architecture.svg');
 assert.match(svg,/Public discovery and crawling/);assert.match(svg,/IMPLEMENTED/);assert.match(svg,/#f3f0e8/);assert.match(svg,/qualification/);
});

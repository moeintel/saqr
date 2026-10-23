import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const text=readFileSync(new URL('../../five-agents-concepts.html',import.meta.url),'utf8');
const payload=JSON.parse(text.match(/<script type="application\/json" id="concept-pages">([\s\S]*?)<\/script>/)[1]);
const receipt=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/completion-audit-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const activation=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/market-research-activation-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const unified=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/unified-research-v2-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const repair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/public-findings-fix-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const evidence=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/evidence-correction-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const reportRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/report-issues-fix-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const screening=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/requirement-screening-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const consistency=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/report-consistency-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const validationRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/market-validation-repairs-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const correctionPacking=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/market-correction-packing-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const freshSaved=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/fresh-saved-validation-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const findingIdentity=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/finding-identity-feedback-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const longSource=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/long-source-review-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const scanRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/scan-response-repair-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const coverageRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/open-coverage-repair-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const completionRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/research-completion-repair-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const agentRepair=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/agent-completion-repair-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const answerPhase=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/ifm-answer-phase-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
const draftLatency=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/ifm-draft-latency-2026-10-22/CONCEPT_SYNC.json',import.meta.url),'utf8'));
test('completion audit updates only research/team references and preserves the other eight pages',()=>{
 assert.deepEqual(new Set(receipt.changed_views),new Set(['research/explanation','research/map','team/explanation','team/map']));
 assert.equal(Object.keys(payload.pages).length,12);
 for(const [key,page] of Object.entries(payload.pages)){
  const digest=createHash('sha256').update(page.html).digest('hex');
  assert.equal(activation.before[key],receipt.after[key],key+' original completion checkpoint retained');
  assert.equal(unified.before[key],activation.after[key],key+' activation checkpoint retained');
  assert.equal(repair.before[key],unified.after[key],key+' original unified v2 checkpoint retained');
  assert.equal(evidence.before[key],repair.after[key],key+' exact earlier public-finding repair retained');
  assert.equal(reportRepair.before[key],evidence.after[key],key+' exact evidence correction predecessor retained');
  assert.equal(screening.before[key],reportRepair.after[key],key+' approved report repair predecessor retained');
  assert.equal(consistency.before[key],screening.after[key],key+' exact requirement screening predecessor');
  assert.equal(validationRepair.before[key],consistency.after[key],key+' exact report-review predecessor');
  assert.equal(correctionPacking.before[key],validationRepair.after[key],key+' exact validation repair predecessor');
  assert.equal(freshSaved.before[key],correctionPacking.after[key],key+' exact correction predecessor');
  assert.equal(findingIdentity.before[key],freshSaved.after[key],key+' exact fresh validation predecessor');
  assert.equal(longSource.before[key],findingIdentity.after[key],key+' exact finding identity predecessor');
   assert.equal(scanRepair.before[key],longSource.after[key],key+' exact long-source predecessor');
   assert.equal(coverageRepair.before[key],scanRepair.after[key],key+' exact scan-format predecessor');
   assert.equal(completionRepair.before[key],coverageRepair.after[key],key+' exact uncertainty predecessor');
   assert.equal(agentRepair.before[key],completionRepair.after[key],key+' exact completion predecessor');
   assert.equal(answerPhase.before[key],agentRepair.after[key],key+' exact evidence-role predecessor');
   assert.equal(draftLatency.before[key],answerPhase.after[key],key+' exact answer-phase predecessor');
   assert.equal(digest,draftLatency.after[key],key+' IFM draft deadline successor');
  if(receipt.changed_views.includes(key)){
   assert.match(page.html,/id="completion-audit-2026-10-21"/);assert.match(page.html,/616 suppliers remain private and Needs review/);
   assert.match(page.html,/Ten invented requests and twenty fictional suppliers/);
   assert.match(page.html,/reranking and live operations stay off/);
   assert.match(page.html,/id="market-research-activation-2026-10-21"/);
   assert.match(page.html,/BM25 \+ vector search \+ TinyBERT are activated/);assert.match(page.html,/Current implementation · audited unified research v2/);assert.match(page.html,/id="public-findings-fixed-2026-10-21"/);assert.match(page.html,/id="evidence-correction-2026-10-21"/);assert.match(page.html,/id="report-issues-fixed-2026-10-21"/);
  } else {assert.equal(digest,receipt.before[key],key+' preserved');assert.doesNotMatch(page.html,/id="completion-audit-2026-10-21"/);}
 }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {agentGuide} from '../src/agents/guide-content.js';
import {agentPresentation,renderProjectAgentReading} from '../src/ai-project/agent-presentation.js';

const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root));
const json=name=>JSON.parse(read(name));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const review=json('docs/agents-presentation/RECONCILIATION.json');

test('the two-page presentation retains four roles and separate Supplier Intelligence tools',()=>{
  const contract=json('backend/src/saqr/contracts/agent_roles.json');
  assert.equal(Object.keys(contract.roles).length,4);
  assert.deepEqual(contract.roles.supplier_intelligence,['research','qualification']);
  assert.deepEqual(Object.keys(agentPresentation).sort(),Object.keys(agentGuide).sort());
  for(const [group,item] of Object.entries(agentGuide)){
    const html=renderProjectAgentReading(group);
    assert.equal((html.match(/data-agent-reading-page=/g)||[]).length,2,group);
    assert.equal((html.match(/<figure\b/g)||[]).length,1,group);
    assert.ok(html.includes((agentPresentation[group].boundary||item.boundary).replaceAll('&','&amp;')),'original buyer authority: '+group);
    const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
    assert.equal(new Set(ids).size,ids.length,group+' duplicate target');
    assert.doesNotMatch(html,/<form\b|<iframe\b|<details\b|<script\b/);
  }
});

test('How it works and the complete workflow are on page one; built/open evidence is on page two',()=>{
  for(const group of Object.keys(agentPresentation)){
    const html=renderProjectAgentReading(group),cut=html.indexOf('data-agent-reading-page="2"');
    const first=html.slice(0,cut),second=html.slice(cut);
    for(const id of ['purpose','outputs','authority','method','map-title'])assert.ok(first.includes('id="agent-guide-'+id+'"'),group+' first page '+id);
    for(const id of ['status','return-title','questions','example'])assert.ok(second.includes('id="agent-guide-'+id+'"'),group+' second page '+id);
    assert.match(second,/Built/);
    assert.match(second,/Still open/);
    assert.doesNotMatch(second,/id="agent-guide-method"/);
  }
});

test('supplier search, qualification and live engagement remain distinct',()=>{
  const research=renderProjectAgentReading('research');
  for(const value of ['BM25','local vectors','RRF','TinyBERT','BM25/off','Rank evidence if enabled','Check public sources if allowed','Private supplier text and derived private names stay local'])assert.ok(research.includes(value));
  assert.match(research,/branches do not imply parallel work/);
  assert.match(research,/not supplier qualification or an accepted handoff/);
  assert.match(research,/Money conditions stay unknown in Research and never exclude a supplier/);
  assert.match(research,/Expired, undated or unverified quotations stay historical/);
  const qualification=renderProjectAgentReading('qualification');
  assert.match(qualification,/pass, fail or unknown/);
  assert.match(qualification,/complete supporting sources/);
  assert.match(qualification,/suitability, offer comparability and buyer approval remain separate/);
  const outreach=renderProjectAgentReading('outreach');
  assert.match(outreach,/wider conversation runs and sending remain blocked/);
  assert.match(outreach,/uncertain sends are never resent automatically/);
  assert.match(outreach,/original message, deadline, allowance and uncertain charges/);
  assert.match(renderProjectAgentReading('commercial'),/a tie for the highest score needs the buyer to choose/);
});

test('presentation evidence retains exact dated receipts and open master dispositions',()=>{
  const receipt=json('docs/assessments/ai_in_production/final-submission-2026-12-10/hosted-ci.json').latest_pass;
  const status=json('web/src/ai-project/assets/handoff/current-status.json');
  assert.equal(receipt.run_id,review.assessed_ci_run);
  assert.equal(receipt.source_commit,review.assessed_ci_source);
  assert.equal(receipt.conclusion,'success');
  assert.equal(receipt.backend.passed,review.assessed_ci_backend);
  assert.equal(receipt.backend.skipped,review.assessed_ci_skipped);
  assert.equal(receipt.frontend.passed,review.assessed_ci_frontend);
  assert.equal(status.canonical_ledger_sha256,review.master_ledger_sha256);
  assert.equal(status.done.length,review.master_done);
  assert.equal(status.remaining.length,review.master_remaining);
  for(const group of Object.keys(agentPresentation)){
    const html=renderProjectAgentReading(group);
    assert.match(html,/10 December Linux run: 5,668 application and 1,645 interface tests passed/);
    assert.match(html,/separate 8 December images passed 107 text-reading checks/);
    assert.match(html,/Master checklist: 14 Done \/ 8 Remaining/);
    assert.match(html,/Local passes do not prove independent accuracy, target-machine readiness or faculty acceptance/);
  }
});

test('all 139 reviewed code anchors and every claim-source identity remain exact',()=>{
  assert.equal(review.code_anchors.length,139);
  assert.equal(new Set(review.code_anchors.map(a=>a.decision)).size,32);
  for(const [path,expected] of Object.entries(review.reviewed_claim_sources))assert.equal(sha(read(path)),expected,path+' needs fresh source review');
  for(const anchor of review.code_anchors){
    const line=read(anchor.path).toString().split('\n')[anchor.line-1];
    assert.ok(line.includes(anchor.needle),anchor.path+':'+anchor.line);
  }
  assert.equal(sha(read('docs/refactor-journey/catalogue.json')),review.historical_catalogue_sha256);
  assert.equal(review.preservation.original_shared_agent_guides_unchanged,false);
  assert.equal(review.preservation.shared_guide_predecessor,review.source_base_commit);
  for (const path of ['web/src/agents/guide-content.js','web/src/agents/guide-architecture.js','web/src/agents/supplier-shortlist.js'])
    assert.equal(sha(read(path)),review.reviewed_claim_sources[path]);
  const research=renderProjectAgentReading('research');
  assert.match(research,/shortlist/i);
  assert.match(research,/Select “Check all” here to run Qualification/);
  assert.doesNotMatch(research,/transfer to Qualification|search again explicitly/i);
  assert.match(renderProjectAgentReading('qualification'),/known supplier or the Research shortlist/i);
  assert.match(renderProjectAgentReading('qualification'),/shortlist/i);
  assert.equal(review.preservation.locked_proposal_and_protocols_unchanged,true);
});

test('invalid group input stays in the read-only team guide',()=>{
  for(const group of ['<script>alert(1)</script>','unknown',null])assert.equal(renderProjectAgentReading(group),renderProjectAgentReading('team'));
});

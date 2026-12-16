import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {renderProjectAgentReading} from '../src/ai-project/agent-presentation.js';

const read=path=>readFileSync(new URL('../../'+path,import.meta.url));
const json=path=>JSON.parse(read(path));
const sha=path=>createHash('sha256').update(read(path)).digest('hex');
const deck=json('docs/exports/supplier-intelligence/PRESENTATION.json');
const workspace=read('web/src/ai-project/project-workspace.js').toString();

test('one optional implementation explanation sits outside the proposal reader and offers its own current deck',()=>{
  assert.equal(workspace.split('id="implementation-practice"').length,2);
  assert.match(workspace,/aria-expanded="false" aria-controls="implementation-practice"/);
  assert.ok(workspace.indexOf('id="implementation-practice"')<workspace.indexOf('window.MAAI_PROJECT_PRESENTATION.completeProposal(i,'));
  assert.ok(workspace.includes('href="'+deck.file.slice(3)+'" download="Saqr_Fall_2026.pptx"'));
  assert.notEqual(deck.file,deck.previous.file);
});
test('both editable presentations and the two brand assets retain their precise identities',()=>{
  for(const record of [deck,deck.previous])assert.equal(sha(record.file),record.sha256);
  for(const [asset,hash] of Object.entries(deck.assets))assert.equal(sha(asset),hash);
  assert.equal(deck.slides.length,8);
  deck.slides.forEach((slide,i)=>{
    assert.equal(slide.number,i+1);assert.ok(slide.title && slide.notes.length && slide.sources.length);
  });
  assert.match(deck.slides[6].title,/category matches/);
  assert.match(JSON.stringify(deck.slides[5]),/83,200/);
});
test('the agent pages preserve two entry points and identify their shared shortlist',()=>{
  for(const group of ['research','qualification']){
    const html=renderProjectAgentReading(group);
    assert.match(html,/shortlist/i);assert.match(html,/qualification/i);
    assert.equal(html.split('data-agent-reading-page=').length,3);
  }
  assert.match(read('web/src/ai-project/course-map-view.js').toString(),/200/);
});
test('current source references supplement the dated audit and the selected master remains unchanged',()=>{
  const review=json('web/src/software-review/evidence/supplier-intelligence-alignment.json');
  const report=read('web/src/software-review/report.html').toString();
  assert.match(report,/supplier-intelligence-alignment\.json"[^>]*>Current source checks/);
  assert.match(report,/alignment-audit\.json"[^>]*>Read the dated source audit/);
  assert.equal(review.source_base,deck.source_base);
  assert.equal(review.bindings.length,380);assert.equal(review.shortlist.length,6);
  const handoff=json('web/src/ai-project/assets/handoff/current-status.json');
  assert.equal(sha(handoff.source_path),handoff.source_sha256);
  assert.equal(sha(handoff.selected_by),handoff.selector_sha256);
  assert.equal(handoff.canonical_ledger_sha256,'7478d2e5aae2ffa560d61d5bd37f76cf53385d4685e04397cfdaa8ea73ed5c40');
  assert.deepEqual([handoff.done.length,handoff.remaining.length],[14,8]);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const text=readFileSync(new URL('../../five-agents-concepts.html',import.meta.url),'utf8');
const payload=JSON.parse(text.match(/<script type="application\/json" id="concept-pages">([\s\S]*?)<\/script>/)[1]);
const receipt=JSON.parse(readFileSync(new URL('../../docs/governance/implementation/completion-audit-2026-10-21/CONCEPT_SYNC.json',import.meta.url),'utf8'));
test('completion audit updates only research/team references and preserves the other eight pages',()=>{
 assert.deepEqual(new Set(receipt.changed_views),new Set(['research/explanation','research/map','team/explanation','team/map']));
 assert.equal(Object.keys(payload.pages).length,12);
 for(const [key,page] of Object.entries(payload.pages)){
  const digest=createHash('sha256').update(page.html).digest('hex');
  assert.equal(digest,receipt.after[key],key+' exact current view');
  if(receipt.changed_views.includes(key)){
   assert.match(page.html,/id="completion-audit-2026-10-21"/);assert.match(page.html,/616 suppliers remain private and Needs review/);
   assert.match(page.html,/Ten invented requests and twenty fictional suppliers/);
   assert.match(page.html,/reranking and live operations stay off/);
  } else {assert.equal(digest,receipt.before[key],key+' preserved');assert.doesNotMatch(page.html,/id="completion-audit-2026-10-21"/);}
 }
});

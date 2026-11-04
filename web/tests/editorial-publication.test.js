import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const root=new URL('../../',import.meta.url);
const read=path=>readFileSync(new URL(path,root));
const json=path=>JSON.parse(read(path));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const assets='web/src/ai-project/assets/publication-v3.1-r3/';

test('approved editorial publication preserves the master, preview and predecessor custody',()=>{
  const lock=json('docs/governance/reference-v3.1-publication-r3/SOURCE_LOCK.json');
  assert.equal(sha(read(lock.canonicalPath)),lock.canonicalSha256);
  assert.equal(sha(read(lock.unchangedCanonicalLock.path)),lock.unchangedCanonicalLock.sha256);
  for(const [path,digest] of Object.entries(lock.approvedPreviewSources))assert.equal(sha(read(path)),digest,path);
  for(const [path,digest] of Object.entries(lock.retainedPredecessors))assert.equal(sha(read(path)),digest,path);
  const approval=json(lock.approvalRecord);assert.equal(approval.answer,'Approve both editions (Recommended)');
});

test('editorial downloads match checked 13/17-page exports and all six exact diagrams',()=>{
  const record=json('docs/exports/reference-v3.1-r3/EXPORT.json'),checks=json('docs/exports/reference-v3.1-r3/CHECKS.json');
  assert.equal(checks.status,'passed');assert.equal(checks.six_original_diagrams_exact,true);
  for(const [name,count] of [['proposal',13],['assignment',17]]){
    assert.equal(record.papers[name].pages,count);assert.equal(checks.papers[name].pages,count);
    assert.equal(sha(read(record.papers[name].pdf.path)),record.papers[name].pdf.sha256);
  }
  for(const item of [record.bundle,record.source_bundle])assert.equal(sha(read(item.path)),item.sha256);
  const names=[...read(assets+'assignment.html').toString().matchAll(/src="diagrams\/([^"]+)"/g)].map(m=>m[1]);
  assert.equal(names.length,6);
  for(const name of names)assert.equal(sha(read(assets+'diagrams/'+name)),sha(read('docs/design/manzoor-feedback-2026-11-03/figures/assignment/'+name)));
});

test('both native readers carry the approved explicit page plan and one copy of every source block',()=>{
  for(const [name,count,blocks] of [['proposal',13,115],['assignment',17,118]]){
    const html=read(assets+name+'.html').toString();
    const plan=JSON.parse(html.match(/<script[^>]+id="page-plan"[^>]*>([\s\S]*?)<\/script>/)[1]);
    assert.equal(plan.length,count);assert.equal(plan[0].class,'cover');
    const ids=[...html.matchAll(/data-source-block="([^"]+)"/g)].map(m=>m[1]);
    assert.equal(ids.length,blocks);assert.equal(new Set(ids).size,blocks);
    const preview=read('docs/design/editorial-publications-2026-11-04/'+name+'.html').toString();
    assert.deepEqual(plan,JSON.parse(preview.match(/<script[^>]+id="page-plan"[^>]*>([\s\S]*?)<\/script>/)[1]));
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const root=new URL('../../',import.meta.url);
const read=path=>readFileSync(new URL(path,root));
const json=path=>JSON.parse(read(path));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const assets='web/src/ai-project/assets/publication-v3.1-r2/';

test('publication r2 extends the exact v3.1 Master and preserves both previous PDFs',()=>{
  const lock=json('docs/governance/reference-v3.1-publication-r2/SOURCE_LOCK.json');
  assert.equal(sha(read(lock.canonicalPath)),lock.canonicalSha256);
  assert.equal(sha(read(lock.unchangedCanonicalLock.path)),lock.unchangedCanonicalLock.sha256);
  assert.equal(sha(read(lock.runtimePagination.path)),lock.runtimePagination.sha256);
  const before=json(lock.exports.retained_previous),after=json(lock.exports.current_edition);
  assert.equal(after.papers.proposal.pages,17);assert.equal(after.papers.assignment.pages,20);
  for(const record of [before,after])for(const paper of Object.values(record.papers))assert.equal(sha(read(paper.pdf.path)),paper.pdf.sha256);
});

test('the restored covers retain the original composition and all six diagram sources',()=>{
  const original=read('web/src/ai-project/assets/proposal-artwork/reference-v2.9/cover-v2.9.svg').toString();
  assert.equal(read(assets+'assignment-cover.svg').toString(),original.replace('>PROJECT PROPOSAL<','>AIP ASSIGNMENT #2<').replace('SAQR — Project Proposal','SAQR — AIP Assignment #2'));
  assert.match(read(assets+'proposal.html').toString(),/src="\.\.\/proposal-artwork\/reference-v2\.9\/cover-v2\.9\.svg"/);
  const names=[...read(assets+'assignment.html').toString().matchAll(/src="diagrams\/([^"]+)"/g)].map(m=>m[1]);
  assert.equal(names.length,6);
  for(const name of names)assert.equal(sha(read(assets+'diagrams/'+name)),sha(read('docs/design/manzoor-feedback-2026-11-03/figures/assignment/'+name)));
});

test('historical publication bundles remain sealed and the current loader opens the successor',()=>{
  const record=json('docs/exports/reference-v3.1-r2/EXPORT.json'),checks=json('docs/exports/reference-v3.1-r2/CHECKS.json');
  assert.equal(checks.status,'passed');assert.equal(checks.bundle_relative_references_resolve,true);
  for(const item of [record.bundle,record.source_bundle])assert.equal(sha(read(item.path)),item.sha256);
  const loader=read('web/src/ai-project/assignment-view.js').toString();
  assert.doesNotMatch(loader,/publication-v3\.1-r3\/paginate\.js/);
  assert.match(loader,/fall-2026-v0\.10-architecture-r1-reader\/proposal\.html/);
});

import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
const readFileSync=historicalSnapshot('readBeforeMasterMapAlignment');
const root=new URL('../../',import.meta.url);
const gov='docs/governance/implementation/source-truth-reconciliation-2026-10-24/';
const app='web/src/ai-project/';
const read=name=>readFileSync(new URL(name,root));
const json=name=>JSON.parse(read(name));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('approved reconciliation keeps exact predecessors, reviewed patches and every protected source',()=>{
  const scope=json(gov+'SCOPE.json'),approval=json(gov+'APPROVAL.json');
  for(const [name,digest] of Object.entries(approval.approved_patches))assert.equal(hash(read(gov+name)),digest,name);
  for(const [name,entry] of Object.entries(scope.files)){
    assert.equal(hash(read(name)),entry.after,name+' approved successor');
    assert.equal(hash(read(gov+'before/'+name)),entry.before,name+' exact predecessor');
  }
  for(const [name,digest] of Object.entries(scope.new_files))assert.equal(hash(read(name)),digest,name+' new verification source');
  for(const [name,digest] of Object.entries(json(gov+'BASELINE.json').protected))assert.equal(hash(read(name)),digest,name+' protected bytes');
  const approved=json(gov+'APPROVED_FILES.json');
  assert.equal(Object.keys(approved).length,22);
  for(const [name,entry] of Object.entries(approved))assert.equal(hash(read(name)),entry.proposed_sha256,name+' exact reviewed diff');
});

test('browser reference links follow the canonical context while the complete Master remains exact',()=>{
  const context=vm.createContext({window:{}});
  vm.runInContext(read(app+'project-data.js').toString(),context);
  const catalogue=JSON.parse(JSON.stringify(context.window.MAAI_PROJECTS));
  const canonical=json(app+'PROJECTS/REQUIREMENTS/project-context.json');
  const normalize=value=>JSON.parse(JSON.stringify(value).replaceAll('/src/ai-project/','/'));
  assert.deepEqual(normalize(catalogue.links),canonical.links);
  const lock=json('docs/governance/reference-v2.6/SOURCE_LOCK.json');
  const reader=json(lock.readerProjection.path);
  const active=catalogue.ideas.find(idea=>idea.slug===catalogue.projectFocus.id&&idea.collection==='current');
  assert.equal(active.completeProposal.sourceMarkdown,read(lock.canonicalPath).toString());
  assert.deepEqual(active.completeProposal.sections,reader.sections);
  assert.deepEqual(active.completeProposal.technicalNotes,reader.technicalNotes);
});

test('new documentation links resolve and the optional download and map routes remain exact',()=>{
  const scope=json(gov+'SCOPE.json');
  for(const [name,entry] of Object.entries(scope.files)){
    if(entry.category!=='documentation')continue;
    const before=new Set(read(gov+'before/'+name).toString().split('\n'));
    for(const line of read(name).toString().split('\n')){
      if(before.has(line))continue;
      for(const [,target] of line.matchAll(/\[[^\]\n]*\]\(([^)\n]+)\)/g)){
        const url=new URL(target,new URL(name,root));
        if(url.protocol==='file:')assert.ok(existsSync(url),name+' new link '+target);
      }
    }
  }
  const name=app+'project-workspace.js';
  const before=read(gov+'before/'+name).toString(),after=read(name).toString();
  assert.equal(after.match(/const implementationPdf=.*;/)[0],before.match(/const implementationPdf=.*;/)[0]);
  assert.equal(after.match(/href="http:\/\/127\.0\.0\.1:51283\/course-map[^"\s]*"/)[0],before.match(/href="http:\/\/127\.0\.0\.1:51283\/course-map[^"\s]*"/)[0]);
});

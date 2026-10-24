import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
const readFileSync=historicalSnapshot('readBeforeNativeAgentGuide');
const root=new URL('../../',import.meta.url),gov='docs/governance/implementation/course-runtime-completion-2026-10-24/',review='docs/reviews/2026-10-24-course-runtime-completion/';
const read=p=>readFileSync(new URL(p,root)),json=p=>JSON.parse(read(p)),hash=b=>createHash('sha256').update(b).digest('hex');

test('historical runtime implementation retains exact predecessors and protects approved proposals and choices',()=>{
 const scope=json(gov+'SCOPE.json');assert.equal(scope.authorization,'fic all radically');
 for(const [p,v] of Object.entries(scope.files)){
  assert.equal(hash(read(p)),v.after,p+' current runtime source');
  assert.equal(hash(read(gov+'before/'+p)),v.before,p+' retained predecessor');
 }
 for(const [p,v] of Object.entries(scope.new_files))assert.equal(hash(read(p)),v,p+' exact new implementation');
 for(const [p,v] of Object.entries(json(review+'PROTECTED.json')))assert.equal(hash(read(p)),v,p+' protected authority');
});

test('execution successor preserves the same 30 requirements and admits no fabricated external result',()=>{
 const current=json(review+'execution.json'),prior=json('docs/reviews/2026-10-24-course-implementation-audit/execution.json');
 assert.equal(current.items.length,30);assert.deepEqual(current.items.map(i=>[i.id,i.requirement]),prior.items.map(i=>[i.id,i.requirement]));
 assert.equal(current.all_course_work_complete,false);assert.equal(current.new_external_runs,0);assert.equal(current.private_runtime_activated,false);
 assert.equal(current.counts.complete,15);assert.equal(current.counts.resources_required,9);
 const status=read('docs/implementation-status.md').toString();
 assert.match(status,/course-runtime-completion/);assert.match(status,/private running instance was not migrated/);assert.match(status,/deferred by Moe/);
});

test('only the four approved team and research concept views change',()=>{
 const record=json(review+'CONCEPT_VIEWS.json');
 assert.deepEqual(record.changed.sort(),['team/explanation','team/map','research/explanation','research/map'].sort());
 assert.equal(Object.keys(record.after).length,12);
 const bundle=read('five-agents-concepts.html').toString();
 const pages=JSON.parse(bundle.match(/<script type="application\/json" id="concept-pages">([\s\S]*?)<\/script>/)[1]).pages;
 for(const [key,value] of Object.entries(pages))assert.equal(hash(value.html),record.after[key],key+' actual current view');
 for(const key of Object.keys(record.before))if(!record.changed.includes(key))assert.equal(record.before[key],record.after[key],key);
});

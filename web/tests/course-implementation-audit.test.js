import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
const readFileSync=historicalSnapshot('readBeforeCourseRuntime');
const root=new URL('../../',import.meta.url);
const review='docs/reviews/2026-10-24-course-implementation-audit/';
const governance='docs/governance/implementation/course-implementation-audit-2026-10-24/';
const read=p=>readFileSync(new URL(p,root));
const json=p=>JSON.parse(read(p));
const hash=x=>createHash('sha256').update(x).digest('hex');
const audit=json(review+'audit.json');

test('course audit preserves exact predecessors, current successors and all protected decisions',()=>{
  const scope=json(governance+'SCOPE.json');
  for(const [p,entry] of Object.entries(scope.files)){
    assert.equal(hash(read(p)),entry.after,p+' successor');
    assert.equal(hash(read(governance+'before/'+p)),entry.before,p+' predecessor');
  }
  for(const [p,digest] of Object.entries(json(review+'PROTECTED.json')))assert.equal(hash(read(p)),digest,p);
  for(const [p,digest] of Object.entries(audit.source_hashes))assert.equal(hash(read(p)),digest,p);
});

test('all 98 course rows and all 80 personal decisions retain their exact mapping and percentages',()=>{
  const original=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json').rows;
  const trace=json('docs/reviews/2026-10-23-course-plan-self-audit/traceability-98.json');
  assert.equal(audit.rows.length,98);
  assert.deepEqual(audit.rows.map(r=>r.id),original.map(r=>r.id));
  for(const [i,r] of audit.rows.entries()){
    assert.equal(r.mapped_choice,trace[i].mappedChoice);
    assert.deepEqual(r.original_percentages_unchanged,original[i].rowCoverage.percentages);
    assert.equal(r.mapped_action_unchanged,trace[i].mappedAction);
    assert.equal(r.deliberate_omission_unchanged,trace[i].mappedOmission);
  }
  const personal=new Map(audit.rows.flatMap(r=>r.personal_choices.map(c=>[c.id,c.value])));
  const saved=json('docs/reviews/2026-10-23-master-course-adoption/decision-reconciliation.json').rows;
  assert.equal(personal.size,80);
  assert.deepEqual([...personal].sort(),saved.map(c=>[c.id,c.savedValue]).sort());
});

test('execution successor changes only the delivered NLP tool slice and never claims whole-course completion',()=>{
  const current=json(review+'execution.json');
  const old=json('docs/reviews/2026-10-23-course-plan-execution/execution.json');
  assert.equal(current.items.length,30);
  for(const [i,item] of current.items.entries()){
    if(item.id==='N02.2'){assert.equal(item.state,'partial');assert.equal(old.items[i].state,'not_implemented');}
    else assert.deepEqual(item,old.items[i]);
  }
  assert.equal(current.all_course_work_complete,false);
  assert.equal(audit.all_adopted_work_complete,false);
  assert.equal(current.new_external_runs,0);
});

test('the current status points to the dated audit while retaining explicit runtime and research gaps',()=>{
  const status=read('docs/implementation-status.md').toString();
  assert.ok(status.includes('reviews/2026-10-24-course-implementation-audit/index.html'));
  assert.ok(status.includes('The adopted course work is not all implemented.'));
  assert.ok(status.includes('nine implementation-open slices'));
  assert.ok(status.includes('deferred by Moe'));
  assert.equal(audit.independent_quality_established,false);
  assert.equal(audit.private_runtime_data_read,false);
});

test('NLP review corrects stale status metadata without changing any proposal content or exports',()=>{
  const p='docs/reviews/2026-10-24-applied-nlp-feedback/proposal-draft.json';
  const current=json(p),before=json(governance+'before/'+p);
  assert.match(current.metrics_status,/Adopted bounded protocol/);
  assert.match(current.metrics_status,/independent review and held-out execution remain pending/);
  assert.match(current.pdf_status,/synchronized and verified as two A4 pages/);
  current.metrics_status=before.metrics_status;
  current.pdf_status=before.pdf_status;
  assert.deepEqual(current,before);
});

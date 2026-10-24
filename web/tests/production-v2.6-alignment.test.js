import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const root=new URL('../../',import.meta.url);
const gov=new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/',root);
const review=new URL('docs/reviews/2026-10-23-course-plan-self-audit/',root);
const app=new URL('web/src/ai-project/',root);
const read=(p,base=root)=>readFileSync(new URL(p,base),'utf8');
const json=(p,base=root)=>JSON.parse(read(p,base));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const approval=json('APPROVAL.json',gov);
const current=json('PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json',app);
const previous=json(current.predecessor);

test('historical approval snapshot: the Production companion is exactly the fourteen approved wording edits',()=>{
  assert.equal(approval.userAnswer,'Ok');
  for(const [path,digest] of Object.entries(approval.review))assert.equal(hash(readFileSync(new URL(path,review))),digest,path);
  const label=json('LABEL_ADDENDUM.json',gov);
  for(const [path,digest] of Object.entries(approval.approvedContent)){
    if(path===label.path){
      const prepared=read('proposed-files/'+path,review);
      assert.equal(hash(prepared),digest);
      assert.equal(label.before,digest);
      assert.equal(prepared.split(label.replacement.before).length,label.replacement.occurrences+1);
      assert.equal(read(path),prepared.replaceAll(label.replacement.before,label.replacement.after));
      assert.equal(hash(read(path)),label.after);
    }else assert.equal(hash(readFileSync(new URL(path,root))),digest,path);
  }
  assert.deepEqual(current,json('proposed-production.json',review));
  const expected=new Map(previous.sections.map(s=>[s.number,s.html]));
  const changes=json('proposal-changes.json',review);
  assert.equal(changes.length,14);
  for(const change of changes){
    const before=expected.get(change.section);
    if(change.before){
      assert.equal(before.split(change.before).length,2,change.id);
      expected.set(change.section,before.replace(change.before,change.after));
    }else expected.set(change.section,before+'\n'+change.after);
  }
  assert.deepEqual(current.sections.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11]);
  for(const section of current.sections)assert.equal(section.html,expected.get(section.number),section.title);
  for(const n of [2,4,7,10])assert.deepEqual(current.sections[n-1],previous.sections[n-1]);
  assert.equal(current.courseQuestion,previous.courseQuestion);
  assert.equal(current.referencesHtml,previous.referencesHtml);
});

test('historical approval snapshot: the locked Master, prior source, mapping and preference controllers remain exact',()=>{
  for(const [path,digest] of Object.entries(json('protected-hashes.json',review)))assert.equal(hash(readFileSync(new URL(path,root))),digest,path);
  assert.equal(hash(read(current.predecessor)),current.predecessorSha256);
  assert.equal(hash(read(current.alignedMaster)),current.alignedMasterSha256);
  const unchanged=json('PROTECTED_INVENTORY.json',gov);
  const changed=json('APPROVED_CHANGED_FILES.json',gov);
  for(const [path,digest] of Object.entries(unchanged)){
    assert.equal(hash(readFileSync(new URL(path,root))),changed[path]||digest,path);
  }
});

test('historical approval snapshot: the audited plan traces every course row and preserves the approved study',()=>{
  const traced=json('traceability-98.json',review);
  const original=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json').rows;
  assert.equal(traced.length,98);
  assert.equal(new Set(traced.map(row=>row.id)).size,98);
  assert.deepEqual(traced.map(row=>row.id),original.map(row=>row.id));
  for(const [index,row] of traced.entries()){
    assert.equal(row.mappedChoice,original[index].fields.choice);
    assert.ok(row.reason);
  }
  const plan=json('audited-plan.json',review);
  const old=json('docs/reviews/2026-10-23-course-implementation-plan/plan.json');
  assert.equal(plan.phases.length,10);
  assert.equal(plan.phases.reduce((n,p)=>n+p.slices.length,0),30);
  assert.deepEqual(plan.approvedStudy,old.approvedStudy);
  assert.deepEqual(plan.targets,old.targets);
  assert.deepEqual(plan.budget,old.budget);
  assert.deepEqual(plan.mapping,old.mapping);
  assert.equal(traced.find(row=>row.id==='03.04').treatment,'deferred_extra_experiment');
  for(const id of ['N10.02','12.04'])assert.equal(traced.find(row=>row.id===id).treatment,'later_product_stage');
});

test('historical approval snapshot: the live reader uses the aligned companion while the Master stays the main submission',()=>{
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',search:''}});
  for(const path of ['project-data.js','sourcing-production-data.js'])vm.runInContext(read(path,app),context);
  context.window.matchMedia=()=>({matches:true});
  vm.runInContext(read('project-presentation.js',app),context);
  context.window.MAAI_SOURCING_APPENDIX={render:()=>'',contents:()=>''};
  vm.runInContext(read('project-workspace.js',app),context);
  const data=context.window.MAAI_PRODUCTION_PROPOSAL;
  assert.equal(data.source,'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json');
  assert.equal(hash(read(data.source,app)),data.sourceHash);
  assert.equal(JSON.stringify(data.sections),JSON.stringify(current.sections));
  const html=context.window.MAAI_PROJECT_WORKSPACE.render({section:'production-proposal'});
  for(const section of current.sections)assert.ok(html.includes(section.html),section.title);
  assert.match(html,/Course companion aligned to Master v2.6/);
  assert.match(html,/Explore the course companion/);
  assert.doesNotMatch(html,/Explore the previous course draft/);
  assert.match(html,/Read the preserved earlier course draft/);
  assert.match(html,/80 GiB/);
  assert.match(html,/26 material statements/);
  assert.match(html,/two-GPU class comparison/);
  const main=context.window.MAAI_PROJECT_WORKSPACE.render({section:'implementation'});
  assert.match(main,/Master Proposal · AI in Production/);
  assert.match(main,/data-master-version="2.6"/);
});

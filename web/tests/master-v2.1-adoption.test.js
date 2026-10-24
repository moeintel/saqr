import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {inspectPreservation} from './helpers/preservation.js';
import {localLoginSuccessors} from './helpers/local-login-successor.js';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const root=new URL('../../',import.meta.url);
const courseAlignment=new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/',root);
const app=new URL('web/src/ai-project/',root);
const gov=new URL('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/',root);
const read=(p,base=root)=>readFileSync(new URL(p,base),'utf8');
const json=(p,base=root)=>JSON.parse(read(p,base));
const hash=b=>createHash('sha256').update(b).digest('hex');
const same=(a,b,label)=>assert.equal(JSON.stringify(a),JSON.stringify(b),label);
const lock=json('docs/governance/reference-v2.1/SOURCE_LOCK.json');
const successor=new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/',root);

function load(before=false){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  const source=name=>before&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(name)?read('before/web/src/ai-project/'+name,gov):['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app);
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(source(name),context);
  context.window.matchMedia=()=>({matches:true});
  vm.runInContext(source('project-workspace.js'),context);
  const catalog=context.window.MAAI_PROJECTS;
  return {context,idea:catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current'),workspace:context.window.MAAI_PROJECT_WORKSPACE,production:context.window.MAAI_PRODUCTION_PROPOSAL};
}

test('historical approval snapshot: Master v2.1 applies exactly fourteen approved source replacements plus version metadata',()=>{
  const changes=json('docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/changes.json');
  let expected=read(changes.source);
  assert.equal(hash(expected),changes.sourceSha256);
  assert.equal(changes.changes.length,14);
  for(const c of changes.changes){
    assert.equal(expected.split(c.before).length-1,1,c.id);
    expected=expected.replace(c.before,c.after);
  }
  expected=expected.replace('**Reference version:** 2.0 · 19 October 2026.','**Reference version:** 2.1 · 19 October 2026.')
    .replace('**Reference control:** Active Master approved by the user; v1.10 archived with its original bytes.','**Reference control:** Active Master approved by the user; v2.0 archived with its original bytes. Master v1.10 remains archived.');
  assert.equal(read(lock.canonicalPath),expected);
  assert.equal(hash(expected),lock.canonicalSha256);
  assert.equal(read('PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md',app),expected);
});

test('historical approval snapshot: every approved v2.1 HTML replacement reaches its preserved reader without rewriting other section markup',()=>{
  const original=json('web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.json');
  const expected=structuredClone(original.sections);
  const edits=json('PROJECTION_REPLACEMENTS.json',gov);
  assert.equal(edits.length,14);
  for(const c of edits){
    const section=expected[c.section-1];
    assert.equal(section.html.split(c.before).length-1,1,c.id);
    section.html=section.html.replace(c.before,c.after);
  }
  const reader=json(lock.readerProjection.path);
  assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
  same(reader.sections,expected,'only approved fragments change');
  assert.equal(reader.referencesHtml,original.referencesHtml);
  const {idea,workspace}=load();
  same(idea.completeProposal.sections,reader.sections,'catalogue reader');
  assert.equal(idea.completeProposal.sourceMarkdown,read(lock.canonicalPath));
  assert.equal(idea.completeProposal.sourceHash,lock.canonicalSha256);
  const html=workspace.render({section:'implementation'});
  assert.match(html,/data-master-version="2.1"/);
  for(const section of reader.sections)assert.ok(html.includes(`id="proposal-section-${section.number}"`));
  for(const text of ['Proposed buyer baseline:','Proposed scoring protocol:','Proposed semester milestones','Proposed privacy and data-handling policy:'])assert.ok(html.includes(text),text);
  assert.match(html,/Archived Master v2.0/);assert.match(html,/Archived Master v1.10/);
  assert.match(html,/PREVIOUS PDF/);assert.match(html,/PREVIOUS PPT/);
});

test('historical approval snapshot: the v2.0 source, projection and lock are archived with original bytes',()=>{
  const archive=json('docs/reference/archive/v2.0/ARCHIVE.json');
  assert.equal(archive.status,'archived');
  for(const p of [archive.archiveCopy,archive.retainedVersionedPath])assert.equal(hash(readFileSync(new URL(p,root))),archive.sha256,p);
  assert.equal(hash(readFileSync(new URL(archive.readerProjection.path,root))),archive.readerProjection.sha256);
  assert.equal(hash(readFileSync(new URL(archive.sourceLock,root))),archive.preservedLockSha256);
  assert.equal(hash(readFileSync(new URL('docs/reference/archive/v2.0/SOURCE_LOCK.json',root))),archive.preservedLockSha256);
  assert.equal(archive.replacedBy.path,lock.canonicalPath);
  assert.equal(archive.replacedBy.sha256,lock.canonicalSha256);
});

test('historical approval snapshot: all course bodies, independent questions and academic learning content remain unchanged',()=>{
  const before=load(true),current=load();
  for(const key of Object.keys(before.idea).filter(k=>k!=='completeProposal'))same(current.idea[key],before.idea[key],key);
  same(current.workspace.academicPlan(current.idea),before.workspace.academicPlan(before.idea),'academic plan');
  same(current.production.sections,before.production.sections,'eleven Production sections');
  for(const key of Object.keys(before.production).filter(k=>!['methodsReference','referencesHtml','sourceHash'].includes(k)))same(current.production[key],before.production[key],key);
  const original=read('before/docs/assessments/ai_in_production/proposal-draft.md',gov);
  assert.equal(read('before/docs/assessments/ai_in_production/proposal-draft.md',courseAlignment),original.replaceAll('SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md','SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md').replaceAll('[Master Proposal v2.0]','[Master Proposal v2.1]'));
});

test('historical approval snapshot: historical v2.1 Settings changes only the approved current-reference path and source hash',()=>{
  const previous=json('docs/reference/archive/v2.0/ARCHIVE.json');
  const before=read('before/web/src/settings-definition.js',gov);
  const expected=before.replace(previous.retainedVersionedPath,lock.canonicalPath).replace(previous.sha256,lock.canonicalSha256);
  assert.equal(read('before/web/src/settings-definition.js',successor),expected);
});

test('historical approval snapshot: assets, layout, old exports, concepts and locked historical sources retain exact bytes',()=>{
  const protectedFiles=json('PRESERVATION_BASELINE.json',gov);
  assert.ok(Object.keys(protectedFiles).some(p=>p.endsWith('.pptx')));
  assert.ok(Object.keys(protectedFiles).some(p=>p.endsWith('.pdf')));
  const review=json('docs/governance/implementation/reranking-tinybert-audit-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(hash(readFileSync(new URL('PRESERVATION_BASELINE.json',gov))),review.baseline_sha256);
  const navigation=json('docs/governance/implementation/ai-project-consolidation-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(navigation.baseline_sha256,review.baseline_sha256);
  const revision=json('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(revision.baseline_sha256,review.baseline_sha256);
  const latest=json('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(latest.baseline_sha256,review.baseline_sha256);
  const editorial=json('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(editorial.baseline_sha256,review.baseline_sha256);
  const simpleExample=json('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(simpleExample.baseline_sha256,review.baseline_sha256);
  const courseAdoption=json('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/SNAPSHOT_SUCCESSORS.json');
  assert.equal(courseAdoption.baseline_sha256,review.baseline_sha256);
  const benchmark=json('docs/governance/implementation/dubai-photography-benchmark-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(benchmark.baseline_sha256,review.baseline_sha256);
  const fourWay=json('docs/governance/implementation/four-way-benchmark-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(fourWay.baseline_sha256,benchmark.baseline_sha256);
  for(const [path,entry] of Object.entries(fourWay.successors))assert.equal(entry.previous_approved_hash,benchmark.successors[path]?.after,path+' four-way approved predecessor');
  const fourWayAudit=json('docs/governance/implementation/four-way-benchmark-audit-2026-10-20/SNAPSHOT_SUCCESSORS.json');
  assert.equal(fourWayAudit.baseline_sha256,fourWay.baseline_sha256);
  for(const [path,entry] of Object.entries(fourWayAudit.successors))assert.equal(entry.previous_approved_hash,fourWay.successors[path]?.after,path+' four-way audit predecessor');
  const result=inspectPreservation(protectedFiles,localLoginSuccessors(protectedFiles,{...review.successors,...navigation.successors,...revision.successors,...latest.successors,...editorial.successors,...simpleExample.successors,...courseAdoption.successors,...benchmark.successors,...fourWay.successors,...fourWayAudit.successors}),p=>hash(readFileSync(new URL(p,root))));
  assert.deepEqual(result.mismatches,[]);
});

test('historical approval snapshot: reranking remains planned and its approved Master passages remain unchanged',()=>{
  const old=read(lock.previousReference.path),current=read(lock.canonicalPath);
  for(const [start,end] of [['### Planned reranking stage','## 8.'],['### Planned reranking comparison','## 10.']]){
    const excerpt=s=>s.slice(s.indexOf(start),s.indexOf(end,s.indexOf(start)));
    assert.equal(excerpt(current),excerpt(old));
  }
  const paragraph=s=>s.split('\n\n').find(p=>p.startsWith('The parallel reranking plan is the next proposed'));
  assert.equal(paragraph(current),paragraph(old));
  assert.equal(json(lock.readerProjection.path).rerankingStatus,'planned');
  assert.match(load().workspace.render({section:'implementation'}),/Reranking remains planned in the approved proposal/);
});

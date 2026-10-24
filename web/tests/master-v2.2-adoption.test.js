import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import {localLoginExpected} from './helpers/local-login-successor.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const root=new URL('../../',import.meta.url);
const courseAlignment=new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/',root);
const app=new URL('web/src/ai-project/',root);
const gov=new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/',root);
const successor=new URL('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/',root);
const read=(path,base=root)=>readFileSync(new URL(path,base),'utf8');
const json=(path,base=root)=>JSON.parse(read(path,base));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const lock=json('docs/governance/reference-v2.2/SOURCE_LOCK.json');
const same=(a,b,label)=>assert.equal(JSON.stringify(a),JSON.stringify(b),label);
function load(before=false){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    const previous=before&&name!=='sourcing-reference-appendix.js';
    vm.runInContext(previous?read('before/web/src/ai-project/'+name,gov):[
      'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js'
    ].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app),context);
  }
  const catalog=context.window.MAAI_PROJECTS;
  return {context,workspace:context.window.MAAI_PROJECT_WORKSPACE,idea:catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current'),production:context.window.MAAI_PRODUCTION_PROPOSAL};
}

test('historical approval snapshot: v2.2 applies exactly seven approved body replacements and two cover metadata edits',()=>{
  const approved=json('docs/reviews/2026-10-20-master-clarifications/changes.json');
  let expected=read(approved.source);
  assert.equal(hash(expected),approved.sourceSha256);
  assert.equal(approved.groups.length,4);assert.equal(approved.changes.length,7);
  for(const c of [...approved.changes,...approved.administrativeMetadata]){
    assert.equal(expected.split(c.before).length-1,1,c.id);expected=expected.replace(c.before,c.after);
  }
  assert.equal(read(lock.canonicalPath),expected);
  assert.equal(hash(expected),approved.proposedPostApprovalSha256);
  assert.equal(hash(expected),lock.canonicalSha256);
  assert.equal(read('PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md',app),expected);
});

test('historical approval snapshot: preserved v2.2 reader and all thirteen sections use exactly the approved HTML fragments',()=>{
  const old=json('web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.json');
  const expected=structuredClone(old.sections),edits=json('PROJECTION_REPLACEMENTS.json',gov);
  for(const c of edits){const section=expected[c.section-1];assert.equal(section.html.split(c.before).length-1,1,c.id);section.html=section.html.replace(c.before,c.after);}
  const reader=json(lock.readerProjection.path),current=load();
  same(reader.sections,expected,'approved fragments only');assert.equal(reader.referencesHtml,old.referencesHtml);
  same(current.idea.completeProposal.sections,reader.sections,'active catalogue');
  assert.equal(current.idea.completeProposal.sourceMarkdown,read(lock.canonicalPath));
  assert.equal(current.idea.completeProposal.sourceHash,lock.canonicalSha256);
  assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
  const html=current.workspace.render({section:'implementation'});
  assert.match(html,/data-master-version="2.2"/);assert.match(html,/Master v2.2 · Not submitted/);
  for(const section of reader.sections)assert.ok(html.includes(`id="proposal-section-${section.number}"`));
  for(const version of ['2.1','2.0','1.10'])assert.ok(html.includes('Archived Master v'+version));
  assert.equal(reader.rerankingStatus,'planned');
});

test('historical approval snapshot: v2.1 source, projection and lock are archived with their original exact bytes',()=>{
  const record=json('docs/reference/archive/v2.1/ARCHIVE.json');
  for(const path of [record.archiveCopy,record.retainedVersionedPath])assert.equal(hash(readFileSync(new URL(path,root))),record.sha256,path);
  assert.equal(hash(readFileSync(new URL(record.readerProjection.path,root))),record.readerProjection.sha256);
  for(const path of [record.sourceLock,'docs/reference/archive/v2.1/SOURCE_LOCK.json'])assert.equal(hash(readFileSync(new URL(path,root))),record.preservedLockSha256,path);
  assert.equal(record.replacedBy.path,lock.canonicalPath);assert.equal(record.replacedBy.sha256,lock.canonicalSha256);
});

test('historical approval snapshot: course questions, academic plan, NLP and appendix remain unchanged',()=>{
  const before=load(true),current=load();
  for(const key of Object.keys(before.idea).filter(k=>k!=='completeProposal'))same(current.idea[key],before.idea[key],key);
  same(current.workspace.academicPlan(current.idea),before.workspace.academicPlan(before.idea),'academic plan');
  same(current.production.sections,before.production.sections,'eleven preserved course sections');
  for(const key of Object.keys(before.production).filter(k=>!['methodsReference','referencesHtml','sourceHash'].includes(k)))same(current.production[key],before.production[key],key);
  assert.equal(read('before/docs/assessments/ai_in_production/proposal-draft.md',courseAlignment),read('before/docs/assessments/ai_in_production/proposal-draft.md',gov));
  const expected=read('before/web/src/settings-definition.js',gov).replace('docs/reference/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md',lock.canonicalPath).replace(lock.previousReference.sha256,lock.canonicalSha256);
  assert.equal(read('before/web/src/settings-definition.js',successor),expected);
});

test('historical approval snapshot: dated v2.2 professor review retains original Before and exact v2.2 After wording',()=>{
  const folder='docs/reviews/2026-10-19-ai-in-production-revision/';
  const old=json('before/'+folder+'exact-feedback-comparison.json',gov),current=json('before/'+folder+'exact-feedback-comparison.json',successor);
  const html=read('before/'+folder+'index.html',successor);
  assert.equal(current.comparisons.length,8);assert.equal(current.pendingClarifications.length,0);
  for(const [index,c] of current.comparisons.entries()){
    assert.equal(c.beforeHtml,old.comparisons[index].beforeHtml);
    assert.equal(c.beforeTextSha256,old.comparisons[index].beforeTextSha256);
    assert.ok(html.includes(c.beforeHtml));assert.ok(html.includes(c.afterHtml));
    assert.equal(c.afterProvenance.masterSha256,lock.canonicalSha256);
    assert.equal(c.afterProvenance.version,'2.2');
  }
  const article=s=>s.match(/<article\b[\s\S]*?<\/article>/)[0];
  assert.equal(article(html),article(read('before/'+folder+'index.html',gov)));
  assert.equal((html.match(/class="adopted-change"/g)||[]).length,18);
  assert.match(html,/14 earlier changes \+ 4 clarifications applied/);
});

test('historical approval snapshot: protected assets, exports, historical locks and the other chat’s work retain exact bytes',()=>{
  const latest=json('APPROVED_CHANGED_FILES.json',successor);
  const benchmark=json('docs/governance/implementation/dubai-photography-benchmark-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  const fourWay=json('docs/governance/implementation/four-way-benchmark-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  const fourWayAudit=json('docs/governance/implementation/four-way-benchmark-audit-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  for(const manifest of ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']){
    for(const [path,digest] of Object.entries(json(manifest,gov))){
      const approved=latest[path]||digest,next=benchmark[path];
      if(next)assert.equal(next.previous_approved_hash,approved,path+' exact approved predecessor');
      const last=fourWay[path],prior=next?.after||approved;
      if(last)assert.equal(last.previous_approved_hash,prior,path+' four-way approved predecessor');
      const audit=fourWayAudit[path],approvedBeforeAudit=last?.after||prior;
      if(audit)assert.equal(audit.previous_approved_hash,approvedBeforeAudit,path+' exact audit predecessor');
      assert.equal(hash(readFileSync(new URL(path,root))),localLoginExpected(path,audit?.after||approvedBeforeAudit),path);
    }
  }
});

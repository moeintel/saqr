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
const gov=new URL('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/',root);
const successor=new URL('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/',root);
const read=(p,b=root)=>readFileSync(new URL(p,b),'utf8');
const json=(p,b=root)=>JSON.parse(read(p,b));
const hash=b=>createHash('sha256').update(b).digest('hex');
const lock=json('docs/governance/reference-v2.3/SOURCE_LOCK.json');
const same=(a,b,label)=>assert.equal(JSON.stringify(a),JSON.stringify(b),label);
function load(before=false){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const n of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    vm.runInContext(before&&n!=='sourcing-reference-appendix.js'?read('before/web/src/ai-project/'+n,gov):[ 'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js' ].includes(n)?read('before/web/src/ai-project/'+n,successor):read(n,app),context);
  }
  const catalog=context.window.MAAI_PROJECTS;
  return {context,workspace:context.window.MAAI_PROJECT_WORKSPACE,idea:catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current'),production:context.window.MAAI_PRODUCTION_PROPOSAL};
}

test('historical approval snapshot: v2.3 applies exactly the approved thirteen body replacements and two cover edits',()=>{
  const approved=json('docs/reviews/2026-10-20-master-evidence-feasibility/changes.json');
  let expected=read(approved.sourcePath);assert.equal(hash(expected),approved.sourceSha256);
  assert.equal(approved.replacements.length,13);assert.equal(approved.metadataEdits.length,2);
  for(const c of [...approved.replacements,...approved.metadataEdits]){
    assert.equal(expected.split(c.before).length-1,1,c.id);expected=expected.replace(c.before,c.after);
  }
  assert.equal(read(lock.canonicalPath),expected);assert.equal(hash(expected),approved.proposedSha256);
  assert.equal(hash(expected),lock.canonicalSha256);
  assert.equal(read('PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md',app),expected);
  assert.equal(read('docs/reviews/2026-10-20-master-evidence-feasibility/proposed-master-v2.3.txt'),expected);
});

test('historical approval snapshot: preserved v2.3 reader contains only approved HTML replacements and current source metadata',()=>{
  const old=json('web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.json');
  const expected=structuredClone(old.sections);
  for(const c of json('PROJECTION_REPLACEMENTS.json',gov)){
    const s=expected[c.section-1];assert.equal(s.html.split(c.before).length-1,1,c.id);s.html=s.html.replace(c.before,c.after);
  }
  const reader=json(lock.readerProjection.path),current=load();
  same(reader.sections,expected,'only approved fragments');assert.equal(reader.referencesHtml,old.referencesHtml);
  same(reader.sections[11],old.sections[11],'Master NLP section unchanged');same(reader.sections[12],old.sections[12],'Master roadmap unchanged');
  same(current.idea.completeProposal.sections,reader.sections,'active catalogue');
  assert.equal(current.idea.completeProposal.sourceMarkdown,read(lock.canonicalPath));
  assert.equal(current.idea.completeProposal.sourceHash,lock.canonicalSha256);
  assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
  const html=current.workspace.render({section:'implementation'});
  assert.match(html,/data-master-version="2.3"/);assert.match(html,/Master v2.3 · Not submitted/);
  for(const s of reader.sections)assert.ok(html.includes(`id="proposal-section-${s.number}"`));
  for(const v of ['2.2','2.1','2.0','1.10'])assert.ok(html.includes('Archived Master v'+v));
  assert.equal(reader.rerankingStatus,'planned');
});

test('historical approval snapshot: v2.2 archive preserves exact original source, reader and source lock bytes',()=>{
  const a=json('docs/reference/archive/v2.2/ARCHIVE.json');
  for(const p of [a.archiveCopy,a.retainedVersionedPath])assert.equal(hash(readFileSync(new URL(p,root))),a.sha256,p);
  assert.equal(hash(readFileSync(new URL(a.readerProjection.path,root))),a.readerProjection.sha256);
  for(const p of [a.sourceLock,'docs/reference/archive/v2.2/SOURCE_LOCK.json'])assert.equal(hash(readFileSync(new URL(p,root))),a.preservedLockSha256,p);
  assert.equal(a.replacedBy.path,lock.canonicalPath);assert.equal(a.replacedBy.sha256,lock.canonicalSha256);
});

test('historical approval snapshot: course questions, academic plan, NLP, appendix and non-Master project data are preserved',()=>{
  const before=load(true),current=load();
  for(const key of Object.keys(before.idea).filter(k=>k!=='completeProposal'))same(current.idea[key],before.idea[key],key);
  same(current.workspace.academicPlan(current.idea),before.workspace.academicPlan(before.idea),'academic plan');
  same(current.production.sections,before.production.sections,'eleven course sections');
  for(const key of Object.keys(before.production).filter(k=>!['methodsReference','referencesHtml','sourceHash'].includes(k)))same(current.production[key],before.production[key],key);
  const coursePath='docs/assessments/ai_in_production/proposal-draft.md';
  assert.equal(hash(read('before/'+coursePath,courseAlignment)),json('PROTECTED_FILES.json',gov)[coursePath]);
  const old=json('before/web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json',gov),context=json('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');
  same(context.links.filter(x=>x.label!=='Master Proposal'),old.links.filter(x=>x.label!=='Master Proposal'),'other reference links');
  const expected=read('before/web/src/settings-definition.js',gov).replace('docs/reference/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md',lock.canonicalPath).replace(lock.previousReference.sha256,lock.canonicalSha256);
  assert.equal(read('before/web/src/settings-definition.js',successor),expected);
});

test('historical approval snapshot: dated professor After excerpts use v2.3 while original Before and history remain exact',()=>{
  const f='docs/reviews/2026-10-19-ai-in-production-revision/';
  const old=json('before/'+f+'exact-feedback-comparison.json',gov),now=json('before/'+f+'exact-feedback-comparison.json',successor);
  const html=read('before/'+f+'index.html',successor),previous=read('before/'+f+'index.html',gov);
  assert.equal(now.comparisons.length,8);
  for(const [i,c] of now.comparisons.entries()){
    assert.equal(c.beforeHtml,old.comparisons[i].beforeHtml);assert.equal(c.beforeTextSha256,old.comparisons[i].beforeTextSha256);
    assert.ok(html.includes(c.beforeHtml));assert.ok(html.includes(c.afterHtml));
    assert.equal(c.afterProvenance.masterSha256,lock.canonicalSha256);assert.equal(c.afterProvenance.version,'2.3');
  }
  const article=s=>s.match(/<article\b[\s\S]*?<\/article>/)[0];assert.equal(article(html),article(previous));
  const history=previous.slice(previous.indexOf('<h2>Four clarifications applied in Master v2.2</h2>'),previous.indexOf('<section id="panel-sources"'));
  assert.ok(html.includes(history),'all dated before/after records preserved');
  assert.equal(html.slice(html.indexOf('<script')),previous.slice(previous.indexOf('<script')),'interaction script unchanged');
  assert.equal((html.match(/class="adopted-change"/g)||[]).length,31);
  assert.deepEqual(now.comparisons[5].afterSections,[6,11]);
});

test('historical approval snapshot: approval artifacts stay exact, with no runtime or other-chat changes',()=>{
  const benchmark=json('docs/governance/implementation/dubai-photography-benchmark-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  const fourWay=json('docs/governance/implementation/four-way-benchmark-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  const fourWayAudit=json('docs/governance/implementation/four-way-benchmark-audit-2026-10-20/PARALLEL_WORK_SUCCESSORS.json').successors;
  for(const name of ['changes.json','scope.json','proposed-master-v2.3.txt','master-v2.2-to-v2.3.diff','sample-run-release-manifest.json','source-ledger.json','buyer-situation-provenance.json']){
    const p='docs/reviews/2026-10-20-master-evidence-feasibility/'+name;
    assert.equal(read(p),read('before/'+p,gov),name);
  }
  for(const manifest of ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']){
    for(const [p,digest] of Object.entries(json(manifest,gov))){
      const next=benchmark[p];
      if(next)assert.equal(next.previous_approved_hash,digest,p+' exact approved predecessor');
      const last=fourWay[p],prior=next?.after||digest;
      if(last)assert.equal(last.previous_approved_hash,prior,p+' four-way approved predecessor');
      const audit=fourWayAudit[p],approvedBeforeAudit=last?.after||prior;
      if(audit)assert.equal(audit.previous_approved_hash,approvedBeforeAudit,p+' exact audit predecessor');
      assert.equal(hash(readFileSync(new URL(p,root))),localLoginExpected(p,audit?.after||approvedBeforeAudit),p);
    }
  }
  const manifest=json('docs/reviews/2026-10-20-master-evidence-feasibility/sample-run-release-manifest.json');
  assert.equal(manifest.status,'TEMPLATE_NOT_EXECUTED');assert.equal(manifest.actual_run_id,null);
});

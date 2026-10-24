import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const root=new URL('../../',import.meta.url);
const gov=new URL('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/',root);
const app=new URL('web/src/ai-project/',root);
const read=(path,base=root)=>readFileSync(new URL(path,base),'utf8');
const json=(path,base=root)=>JSON.parse(read(path,base));
const hash=value=>createHash('sha256').update(value).digest('hex');
const same=(a,b,label)=>assert.equal(JSON.stringify(a),JSON.stringify(b),label);
const lock=json('docs/governance/reference-v2.6/SOURCE_LOCK.json');
const source=read(lock.canonicalPath);
const alignment=new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/',root);
function alignmentExpected(path,previous){
  const entry=json('APPROVED_SUCCESSORS.json',alignment).successors[path];
  if(!entry)return previous;
  assert.equal(entry.before,previous,path+' approved companion predecessor');
  return entry.after;
}
function load(before=false,atAdoption=false){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    vm.runInContext(before&&name!=='sourcing-reference-appendix.js'?read('before/web/src/ai-project/'+name,gov):atAdoption&&['sourcing-production-data.js','project-workspace.js'].includes(name)?read('before/web/src/ai-project/'+name,alignment):read(name,app),context);
  }
  const catalogue=context.window.MAAI_PROJECTS;
  return {idea:catalogue.ideas.find(i=>i.slug===catalogue.projectFocus.id&&i.collection==='current'),workspace:context.window.MAAI_PROJECT_WORKSPACE,production:context.window.MAAI_PRODUCTION_PROPOSAL};
}

test('historical approval snapshot: v2.6 is exactly the approved patch plus the three disclosed activation labels',()=>{
  const folder='docs/reviews/2026-10-23-master-course-adoption/';
  const changes=json(folder+'changes.json'),approval=json('APPROVED_SCOPE.json',gov);
  assert.equal(approval.userAnswer,'Approve draft and required synchronization');
  assert.equal(hash(read(folder+'changes.json')),approval.review.changesSha256);
  assert.equal(hash(read(folder+'scope.json')),approval.review.scopeSha256);
  let expected=read(changes.sourcePath);
  assert.equal(hash(expected),changes.sourceSha256);
  assert.equal(changes.changes.length,19);
  for(const item of changes.changes){assert.equal(expected.split(item.before).length,2,item.id);expected=expected.replace(item.before,item.after);}
  assert.equal(expected,read(folder+'proposed-master-v2.6.md'));
  for(const item of changes.activationMetadata){assert.equal(expected.split(item.before).length,2);expected=expected.replace(item.before,item.after);}
  assert.equal(source,expected);assert.equal(hash(source),lock.canonicalSha256);assert.equal(hash(source),approval.activeMaster.sha256);
});

test('historical approval snapshot: v2.5 source, reader and lock retain their exact approved bytes',()=>{
  const archive=json(lock.archiveRecord);
  for(const path of [archive.archiveCopy,archive.retainedVersionedPath])assert.equal(hash(read(path)),archive.sha256,path);
  assert.equal(hash(read(archive.readerProjection.path)),archive.readerProjection.sha256);
  assert.equal(hash(read(archive.sourceLock)),archive.preservedLockSha256);
  assert.equal(hash(read('docs/reference/archive/v2.5/SOURCE_LOCK.json')),archive.preservedLockSha256);
  const oldLock=json(archive.sourceLock);assert.equal(hash(read(oldLock.readerProjection.path)),oldLock.readerProjection.sha256);
});

test('historical approval snapshot: the active reader contains all thirteen sections, all six notes and the approved complete source',()=>{
  const reader=json(lock.readerProjection.path),current=load(),full=current.idea.completeProposal;
  assert.equal(reader.sections.length,13);assert.equal(reader.technicalNotes.length,6);
  same(full.sections,reader.sections);same(full.technicalNotes,reader.technicalNotes);
  assert.equal(full.technicalNotesHtml,reader.technicalNotesHtml);assert.equal(full.referencesHtml,reader.referencesHtml);
  assert.equal(full.sourceMarkdown,source);assert.equal(full.sourceHash,lock.canonicalSha256);
  const html=current.workspace.render({section:'implementation'});
  const projected=text=>text.replace(/\bid="([^"]+)"/g,'id="master-v2-$1"').replace(/href="#([^"]+)"/g,'href="#master-v2-$1"').replaceAll('href="/docs/',`href="${new URL('docs/',full.referenceBaseURL).href}`);
  assert.match(html,/data-master-version="2.6"/);assert.match(html,/Master v2.6 · Not submitted/);
  for(const section of reader.sections)assert.ok(html.includes(projected(section.html)),section.title);
  for(const note of reader.technicalNotes)assert.ok(html.includes(projected(note.html)),note.letter);
  assert.ok(html.includes(projected(reader.referencesHtml)));
  for(const v of ['2.5','2.4','2.3','2.2','2.1','2.0','1.10'])assert.ok(html.includes('Archived Master v'+v));
  assert.match(reader.rerankingStatus,/implemented-local-trial/);
});

test('historical approval snapshot: the research questions, study counts and separate course bodies retain their meaning',()=>{
  const prior=load(true),current=load(false,true);
  for(const key of Object.keys(prior.idea).filter(k=>k!=='completeProposal'))same(current.idea[key],prior.idea[key],key);
  same(current.workspace.academicPlan(current.idea),prior.workspace.academicPlan(prior.idea),'Academic plan');
  same(current.production.sections,prior.production.sections,'eleven-section course body');
  for(const key of Object.keys(prior.production).filter(k=>!['methodsReference','referencesHtml','sourceHash'].includes(k)))same(current.production[key],prior.production[key],key);
  const old=read('docs/reference/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md');
  for(const question of old.match(/^\*\*(?:AI in Production question|ACC question|Later specialization question):\*\*.*$/gm))assert.ok(source.includes(question));
  for(const count of ['**40 episodes: 12 development, 8 validation and 20 held out**','**20 cases × 4 variants × 3 repeats = 240 runs**','**repeat 1 for every case/variant: 20 × 4 = 80 existing outputs**'])assert.ok(source.includes(count));
  const previousSettings=read('before/web/src/settings-definition.js',gov);
  assert.equal(read('web/src/settings-definition.js'),previousSettings.replace(lock.previousReference.path,lock.canonicalPath).replace(lock.previousReference.sha256,lock.canonicalSha256));
  const checklist='docs/assessments/ai_in_production/requirements-checklist.md';
  assert.equal(read('before/'+checklist,alignment).split('\n').slice(1).join('\n'),read('before/'+checklist,gov).split('\n').slice(1).join('\n'));
});

test('historical approval snapshot: eight professor After projections use the exact new reader while Before, feedback and history stay exact',()=>{
  const folder='docs/reviews/2026-10-19-ai-in-production-revision/';
  const before=json('before/'+folder+'exact-feedback-comparison.json',gov),after=json(folder+'exact-feedback-comparison.json'),reader=json(lock.readerProjection.path);
  const html=read(folder+'index.html'),oldHtml=read('before/'+folder+'index.html',gov);
  assert.equal(after.comparisons.length,8);
  for(const [index,item] of after.comparisons.entries()){
    for(const key of ['beforeHtml','beforeTextSha256','comment','afterSections','afterTechnicalNotes'])same(item[key],before.comparisons[index][key],key);
    assert.equal(item.afterProvenance.version,'2.6');assert.equal(item.afterProvenance.masterSha256,lock.canonicalSha256);
    for(const n of item.afterSections)assert.ok(item.afterHtml.includes(reader.sections[n-1].html));
    for(const letter of item.afterTechnicalNotes)assert.ok(item.afterHtml.includes(reader.technicalNotes.find(n=>n.letter===letter).html));
    assert.ok(html.includes(item.afterHtml));
  }
  assert.equal(html.match(/<article\b[\s\S]*?<\/article>/)[0],oldHtml.match(/<article\b[\s\S]*?<\/article>/)[0]);
  assert.equal(html.slice(html.indexOf('<script')),oldHtml.slice(oldHtml.indexOf('<script')));
  const start=oldHtml.indexOf('<h2>Simpler hypothetical example applied in Master v2.5</h2>'),end=oldHtml.indexOf('<section id="panel-sources"');
  assert.ok(html.includes(oldHtml.slice(start,end)));
  same(json(folder+'consistency-audit.json').comments,json('before/'+folder+'consistency-audit.json',gov).comments,'original feedback and judgments');
});

test('historical approval snapshot: readiness excerpts remain verbatim with the original judgments and Before evidence',()=>{
  const folder='docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/';
  const before=json('before/'+folder+'review.json',gov),after=json(folder+'review.json'),html=read(folder+'index.html');
  assert.equal(after.activeMaster.sha256,lock.canonicalSha256);
  for(const [index,row] of after.rows.entries()){
    for(const key of ['professorComment','beforeHtml','beforeTextSha256','judgement','beforeMeeting','later','gate'])same(row[key],before.rows[index][key],key);
    for(const excerpt of row.afterExcerpts){assert.ok(source.includes(excerpt.markdown));assert.equal(excerpt.sourceSha256,lock.canonicalSha256);}
    assert.ok(html.includes(row.afterHtml));
  }
});

test('historical approval snapshot: saved decisions and the accepted table remain exact; concurrent work matches its separate authority',()=>{
  const before=json('BEFORE.json',gov);
  for(const [path,digest] of Object.entries(before)){
    if(path.startsWith('docs/reviews/2026-10-22-combined-course-plan/')||path==='ai-production-course-plan.html')assert.equal(hash(readFileSync(new URL(path,root))),digest,path);
  }
  const concurrent=json('CONCURRENT_WORK.json',gov),external=json('CONCURRENT_SUCCESSORS_SNAPSHOT.json',gov);
  assert.equal(concurrent.masterAdoptionRuntimeWrites,0);
  assert.equal(hash(read('CONCURRENT_SUCCESSORS_SNAPSHOT.json',gov)),concurrent.snapshotSha256);
  assert.equal(hash(read(concurrent.sourceApproval)),concurrent.approvalSha256);
  assert.equal(hash(read(concurrent.sourceAddendum)),concurrent.sourceAddendumSha256);
  for(const [path,digest] of Object.entries(json('PARALLEL_WORK_BASELINE.json',gov))){
    const recorded=concurrent.parallelSuccessors[path];
    if(recorded){assert.equal(recorded.before,digest);assert.equal(recorded.after,external.successors[path]?.after||external.new_files[path]);}
    assert.equal(hash(readFileSync(new URL(path,root))),alignmentExpected(path,recorded?.after||digest),path);
  }
  for(const [path,entry] of Object.entries(concurrent.sharedDocuments)){
    assert.equal(hash(read(entry.adoptedCopy)),entry.adoptedSha256);
    assert.equal(hash(read(path)),alignmentExpected(path,entry.currentSha256));
    assert.equal(entry.currentSha256,external.successors[path].after);
    assert.ok(read(path).includes('SAQR_MASTER_PROPOSAL_V2_6_2026-10-23'));
  }
  const decisions=json('docs/reviews/2026-10-23-master-course-adoption/decision-reconciliation.json');
  assert.equal(decisions.rows.filter(row=>row.selected).length,24);assert.equal(decisions.rows.filter(row=>!row.selected).length,56);
  for(const id of ['01.02','01.04'])assert.equal(decisions.rows.find(row=>row.id===id).savedValue,'later');
  assert.match(source,/If the memory mechanism cannot be varied independently, do not claim an isolated PagedAttention effect/);
  assert.match(source,/independent sourcing-quality promotion/);
});

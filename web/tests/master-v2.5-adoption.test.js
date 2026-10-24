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
const gov=new URL('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/',root);
const successor=new URL('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/',root);
const read=(p,b=root)=>readFileSync(new URL(p,b),'utf8');
const json=(p,b=root)=>JSON.parse(read(p,b));
const hash=b=>createHash('sha256').update(b).digest('hex');
const lock=json('docs/governance/reference-v2.5/SOURCE_LOCK.json');
const same=(a,b,label)=>assert.equal(JSON.stringify(a),JSON.stringify(b),label);
function load(before=false){
  const c=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    vm.runInContext(before&&name!=='sourcing-reference-appendix.js'?read('before/web/src/ai-project/'+name,gov):[ 'project-data.js','sourcing-production-data.js','project-presentation.js','project-workspace.js' ].includes(name)?read('before/web/src/ai-project/'+name,successor):read(name,app),c);
  }
  const catalogue=c.window.MAAI_PROJECTS;
  return {idea:catalogue.ideas.find(i=>i.slug===catalogue.projectFocus.id&&i.collection==='current'),workspace:c.window.MAAI_PROJECT_WORKSPACE,production:c.window.MAAI_PRODUCTION_PROPOSAL};
}

test('historical approval snapshot: v2.5 is exactly the approved two-paragraph example and cover changes',()=>{
  const folder='docs/reviews/2026-10-20-simple-commencement-example/';
  const approval=json(folder+'changes.json'),source=read(lock.canonicalPath);
  assert.equal(source,read(folder+'proposed-master-v2.5.md'));
  assert.equal(hash(source),approval.proposedSha256);assert.equal(hash(source),lock.canonicalSha256);
  let expected=read(approval.sourcePath);
  assert.equal(hash(expected),approval.sourceSha256);
  assert.equal(approval.bodyReplacements.length,2);assert.equal(approval.metadataEdits.length,2);
  for(const c of [...approval.bodyReplacements,...approval.metadataEdits]){
    assert.equal(expected.split(c.before).length,2);expected=expected.replace(c.before,c.after);
  }
  assert.equal(source,expected,'all remaining Master wording is preserved');
  for(const name of ['changes.json','scope.json','proposed-master-v2.5.md','master-v2.4-to-proposed-v2.5.diff'])assert.equal(read(folder+name),read('before/'+folder+name,gov),name);
});

test('historical approval snapshot: the preserved v2.5 reader renders all thirteen sections, six technical notes, references and archive links',()=>{
  const reader=json(lock.readerProjection.path),current=load(),full=current.idea.completeProposal;
  assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
  assert.equal(reader.sections.length,13);assert.equal(reader.technicalNotes.length,6);
  same(full.sections,reader.sections);same(full.technicalNotes,reader.technicalNotes);
  assert.equal(full.technicalNotesHtml,reader.technicalNotesHtml);assert.equal(full.referencesHtml,reader.referencesHtml);
  assert.equal(full.sourceMarkdown,read(lock.canonicalPath));assert.equal(full.sourceHash,lock.canonicalSha256);
  const html=current.workspace.render({section:'implementation'});
  const projected=text=>text.replace(/\bid="([^"]+)"/g,'id="master-v2-$1"').replace(/href="#([^"]+)"/g,'href="#master-v2-$1"').replaceAll('href="/docs/',`href="${new URL('docs/',full.referenceBaseURL).href}`);
  assert.match(html,/data-master-version="2.5"/);assert.match(html,/Master v2.5 · Not submitted/);
  for(const s of reader.sections)assert.ok(html.includes(projected(s.html)),s.title);
  for(const note of reader.technicalNotes){
    assert.ok(html.includes(projected(note.html)),note.letter+' full note');
    assert.ok(html.includes(`id="master-v2-technical-note-${note.letter}"`));
  }
  for(const n of [14,15])assert.ok(html.includes(`href="#proposal-section-${n}"`),'rail destination '+n);
  assert.ok(html.includes('Technical notes'));assert.ok(html.includes(projected(reader.referencesHtml)));
  for(const v of ['2.4','2.3','2.2','2.1','2.0','1.10'])assert.ok(html.includes('Archived Master v'+v));
  assert.equal(reader.rerankingStatus,'planned');
});

test('historical approval snapshot: v2.4 source, reader and source lock remain exact in their archive and original paths',()=>{
  const a=json(lock.archiveRecord);
  for(const path of [a.archiveCopy,a.retainedVersionedPath])assert.equal(hash(readFileSync(new URL(path,root))),a.sha256,path);
  assert.equal(hash(readFileSync(new URL(a.readerProjection.path,root))),a.readerProjection.sha256);
  for(const path of [a.sourceLock,'docs/reference/archive/v2.4/SOURCE_LOCK.json'])assert.equal(hash(readFileSync(new URL(path,root))),a.preservedLockSha256,path);
  assert.equal(a.replacedBy.path,lock.canonicalPath);assert.equal(a.replacedBy.sha256,lock.canonicalSha256);
});

test('historical approval snapshot: course, Academic plan, NLP, Supporting and Settings behavior retain their prior text',()=>{
  const previous=load(true),current=load();
  for(const key of Object.keys(previous.idea).filter(k=>k!=='completeProposal'))same(current.idea[key],previous.idea[key],key);
  same(current.workspace.academicPlan(current.idea),previous.workspace.academicPlan(previous.idea),'academic body');
  same(current.production.sections,previous.production.sections,'eleven course sections');
  for(const key of Object.keys(previous.production).filter(k=>!['methodsReference','referencesHtml','sourceHash'].includes(k)))same(current.production[key],previous.production[key],key);
  const beforeSettings=read('before/web/src/settings-definition.js',gov);
  assert.equal(read('before/web/src/settings-definition.js',successor),beforeSettings.replace(lock.previousReference.path,lock.canonicalPath).replace(lock.previousReference.sha256,lock.canonicalSha256));
  assert.equal(hash(read('before/docs/assessments/ai_in_production/proposal-draft.md',courseAlignment)),json('PROTECTED_FILES.json',gov)['docs/assessments/ai_in_production/proposal-draft.md']);
});

test('historical approval snapshot: preserved v2.5 professor After excerpts contain the exact active sections and relevant retained notes',()=>{
  const folder='docs/reviews/2026-10-19-ai-in-production-revision/';
  const previous=json('before/'+folder+'exact-feedback-comparison.json',gov),current=json('before/'+folder+'exact-feedback-comparison.json',successor);
  const html=read('before/'+folder+'index.html',successor),oldHtml=read('before/'+folder+'index.html',gov),reader=json(lock.readerProjection.path);
  assert.equal(current.comparisons.length,8);
  for(const [i,c] of current.comparisons.entries()){
    assert.equal(c.beforeHtml,previous.comparisons[i].beforeHtml);assert.equal(c.beforeTextSha256,previous.comparisons[i].beforeTextSha256);
    assert.ok(html.includes(c.afterHtml));assert.equal(c.afterProvenance.version,'2.5');assert.equal(c.afterProvenance.masterSha256,lock.canonicalSha256);
    for(const n of c.afterSections)assert.ok(c.afterHtml.includes(reader.sections[n-1].html),`comment ${i+1} section ${n}`);
    for(const letter of c.afterTechnicalNotes)assert.ok(c.afterHtml.includes(reader.technicalNotes.find(n=>n.letter===letter).html),letter);
  }
  const article=s=>s.match(/<article\b[\s\S]*?<\/article>/)[0];assert.equal(article(html),article(oldHtml));
  assert.equal(html.slice(html.indexOf('<script')),oldHtml.slice(oldHtml.indexOf('<script')));
  const start=oldHtml.indexOf('<h2>Full editorial rewrite applied in Master v2.4</h2>'),end=oldHtml.indexOf('<section id="panel-sources"');
  assert.ok(html.includes(oldHtml.slice(start,end)),'dated v2.3 and earlier records');
});

test('historical approval snapshot: all protected originals and other-chat implementation files remain unchanged',()=>{
  for(const name of ['PROTECTED_FILES.json','PARALLEL_WORK_BASELINE.json']){
    for(const [path,digest] of Object.entries(json(name,gov)))assert.equal(hash(readFileSync(new URL(path,root))),localLoginExpected(path,digest),path);
  }
  const source=read(lock.canonicalPath);
  assert.ok(source.includes('Reranking remains planned in the Master.'));
  assert.ok(source.includes('BM25 stays default and live controls stay disabled.'));
});

test('historical approval snapshot: the readiness review uses exact v2.5 excerpts and retains every prior judgement',()=>{
  const folder='docs/reviews/2026-10-20-master-v2.4-manzoor-readiness/';
  const before=json('before/'+folder+'review.json',gov),after=json('before/'+folder+'review.json',successor),source=read(lock.canonicalPath),html=read('before/'+folder+'index.html',successor);
  assert.equal(after.activeMaster.sha256,lock.canonicalSha256);
  for(const [i,r] of after.rows.entries()){
    for(const key of ['professorComment','beforeHtml','beforeTextSha256','judgement','beforeMeeting','later','gate'])same(r[key],before.rows[i][key],key);
    for(const e of r.afterExcerpts){assert.ok(source.includes(e.markdown));assert.equal(e.sourceSha256,lock.canonicalSha256);}
    assert.ok(html.includes(r.afterHtml));
  }
  const audit=json('docs/reviews/2026-10-19-ai-in-production-revision/consistency-audit.json');
  assert.equal(audit.comments[0].status,'Buyer evidence pending');
  assert.ok(audit.comments[0].provides.includes(json('docs/reviews/2026-10-20-simple-commencement-example/changes.json').professorResponse.after));
});

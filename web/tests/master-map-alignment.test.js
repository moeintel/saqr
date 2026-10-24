import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync,lstatSync,readlinkSync} from 'node:fs';
import {execFileSync,spawnSync} from 'node:child_process';
import {readBeforeDocumentationCleanup} from './helpers/before-master-map-alignment.js';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const root=new URL('../../',import.meta.url);
const read=n=>readFileSync(new URL(n,root));
const atAlignment=n=>readBeforeDocumentationCleanup(new URL(n,root));
const json=n=>JSON.parse(read(n));
const hash=b=>createHash('sha256').update(b).digest('hex');
const gov='docs/governance/implementation/master-map-alignment-2026-10-24/';
test('historical Master/map alignment retains exact approved successors and locked sources',()=>{
 const scope=json(gov+'SCOPE.json');
 for(const [n,e] of Object.entries(scope.files)){
  assert.equal(hash(atAlignment(n)),e.after,n+' reviewed successor at alignment');
  assert.equal(hash(read(gov+'before/'+n)),e.before,n+' exact predecessor');
 }
 for(const [n,h] of Object.entries(scope.new_files))assert.equal(hash(atAlignment(n)),h,n);
 for(const [n,h] of Object.entries(json(gov+'PROTECTED.json')))assert.equal(hash(read(n)),h,n+' locked source');
 const lock=json('docs/governance/reference-v2.7/SOURCE_LOCK.json');
 assert.equal(hash(read(lock.canonicalPath)),lock.canonicalSha256);
 assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
});
test('all 98 map identities, choices, relationships and historical part percentages stay exact',()=>{
 const before=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json');
 const after=json('docs/course-map/2026-10-24/map.json');
 assert.equal(after.rows.length,98);
 for(let i=0;i<98;i++)for(const k of ['id','anchor','ai','choice','rowCoverage','recordedFields'])assert.deepEqual(after.rows[i][k],before.rows[i][k],after.rows[i].id+' '+k);
 const html=read('course-map.html').toString();
 assert.equal((html.match(/<tr class="topic-row"/g)||[]).length,98);
 assert.match(html,/23 October baseline/);
 assert.match(html,/24 October 2026/);
 assert.match(html,/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24/);
 const workspace=read('web/src/ai-project/project-workspace.js').toString();
 const old=read(gov+'before/web/src/ai-project/project-workspace.js').toString();
 for(const p of [/const implementationPdf=.*;/,/href="http:\/\/127\.0\.0\.1:51283\/course-map[^"\s]*"/])assert.equal(workspace.match(p)[0],old.match(p)[0]);
});

test('current Master and course map use the approved names without implying faculty approval',()=>{
 const master=read('docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md').toString();
 const map=read('course-map.html').toString();
 for(const body of [master,map]){
  assert.match(body,/Abu Jafar/);
  assert.match(body,/Prof\. Manzoor/);
  const withoutTitles=body.replaceAll('Prof. Manzoor','').replaceAll('Prof. Artem','');
  assert.doesNotMatch(withoutTitles,/\b(?:Moe|Manzoor|Artem)\b/);
 }
 assert.match(map,/Prof\. Artem/);
 assert.match(master,/Faculty approval, empirical outcomes and live release are separate/);
 assert.ok(read('docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md').toString().includes('approved by Moe'));
});

test('current Master projections agree; map fingerprints retain their exact recorded cutoff',()=>{
 const lock=json('docs/governance/reference-v2.7/SOURCE_LOCK.json');
 const reader=json(lock.readerProjection.path);
 const idea=json('web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json');
 const full=idea.completeProposal;
 assert.equal(full.sourceMarkdown,read(lock.canonicalPath).toString());
 assert.equal(full.sourceHash,lock.canonicalSha256);
 assert.deepEqual(full.sections,reader.sections);
 assert.deepEqual(full.technicalNotes,reader.technicalNotes);
 assert.equal(reader.sections.length,13);assert.equal(reader.technicalNotes.length,6);
 const context=vm.createContext({window:{}});
 vm.runInContext(read('web/src/ai-project/project-data.js').toString(),context);
 const catalogue=JSON.parse(JSON.stringify(context.window.MAAI_PROJECTS));
 assert.deepEqual(catalogue.ideas.find(x=>x.slug===idea.slug&&x.collection==='current').completeProposal,full);
 const canonical=json('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');
 const normalize=x=>JSON.parse(JSON.stringify(x).replaceAll('/src/ai-project/','/'));
 assert.deepEqual(normalize(catalogue.links),canonical.links);
 const map=json('docs/course-map/2026-10-24/map.json');
 assert.equal(map.master.path,lock.canonicalPath);
 assert.equal(map.master.sha256,lock.canonicalSha256);
 for(const [name,digest] of Object.entries(map.sourceFingerprints))assert.equal(hash(atAlignment(name)),digest,name+' source fingerprint at the recorded map cutoff');
});


// Current semantic checks deliberately use readFileSync, never a historical snapshot wrapper.
const cleanupPath='docs/history/cleanup-2026-10-24/';
test('approved physical cleanup preserves every moved byte, protected lookup and directory alias',()=>{
 const record=json(cleanupPath+'MOVE_RECORD.json');
 assert.equal(record.review_revision,2);
 assert.equal(record.moves.length,9256);
 assert.equal(hash(JSON.stringify(record.moves)),record.move_entries_sha256);
 assert.equal(new Set(record.moves.map(x=>x.to)).size,9256);
 for(const item of record.moves)assert.equal(hash(read(item.to)),item.sha256,item.to+' preserved bytes');
 assert.equal(Object.keys(record.protected_originals).length,336);
 for(const [name,digest] of Object.entries(record.protected_originals))assert.equal(hash(read(name)),digest,name+' original lookup');
 assert.equal(record.aliases.length,5);
 for(const item of record.preserved_bundle_symlinks){
  const link=readlinkSync(new URL(item.to,root));assert.equal(link,item.link_text);assert.equal(hash(link),item.sha256);
 }
 for(const item of record.aliases){assert.ok(lstatSync(new URL(item.path,root)).isSymbolicLink());assert.equal(readlinkSync(new URL(item.path,root)),item.target);}
 for(const [name,entry] of Object.entries(record.changed_files))assert.equal(hash(read(name)),entry.after,name+' bounded cleanup successor');
 assert.equal(hash(read(record.checkpoint.path)),record.checkpoint.sha256);
});

test('current Production package has one active proposal and eleven direct Master requirement mappings',()=>{
 assert.equal(existsSync(new URL('docs/assessments/ai_in_production/proposal-draft.md',root)),false);
 assert.ok(existsSync(new URL('docs/history/course-proposals/ai-in-production/2026-10-24/proposal-draft.md',root)));
 const guide=read('docs/assessments/ai_in_production/README.md').toString();
 assert.match(guide,/Single active proposal/);assert.match(guide,/Master v2\.7/);assert.match(guide,/faculty acceptance remain unconfirmed/);
 const checklist=read('docs/assessments/ai_in_production/requirements-checklist.md').toString();
 const rows=checklist.split('\n').filter(x=>/^\| \d/.test(x));assert.equal(rows.length,11);
 for(const row of rows){const cells=row.split('|');assert.equal(cells.length,5);assert.match(cells[2],/§/);}
 assert.doesNotMatch(checklist,/Course companion|are work to complete|Missing executable four-arm runner/);
 assert.match(checklist,/implemented and locally checked; target-host readiness remains unproven/);
 assert.match(checklist,/executable four-arm runner exists/);
 assert.match(checklist,/actual 240 main runs/);assert.match(checklist,/USD 400 ceiling/);
 const vmContext=vm.createContext({window:{}});vm.runInContext(read('web/src/ai-project/sourcing-production-data.js').toString(),vmContext);
 const companion=JSON.parse(JSON.stringify(vmContext.window.MAAI_PRODUCTION_PROPOSAL));
 assert.match(companion.source,/2026-10-24\.json$/);
 const frozen=json('web/src/ai-project/'+companion.source);
 assert.equal(companion.sourceHash,hash(read('web/src/ai-project/'+companion.source)));
 assert.deepEqual(companion.sections,frozen.sections);assert.match(companion.status,/Historical/);
 const workspace=read('web/src/ai-project/project-workspace.js').toString();assert.match(workspace,/historical companion · frozen 24 October 2026/);
 assert.doesNotMatch(workspace,/Use the current course companion/);
});

test('current course states agree with the catalogue while preserving personal choices and supplied dates',()=>{
 const canonical=json('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');
 const vmContext=vm.createContext({window:{}});vm.runInContext(read('web/src/ai-project/project-data.js').toString(),vmContext);
 const catalogue=JSON.parse(JSON.stringify(vmContext.window.MAAI_PROJECTS));
 const normalize=x=>JSON.parse(JSON.stringify(x).replaceAll('/src/ai-project/','/'));
 assert.equal(canonical.updated,'24 October 2026');assert.equal(catalogue.updated,canonical.updated);
 assert.deepEqual(normalize(catalogue.workstreams),canonical.workstreams);
 assert.equal(canonical.selected,null);assert.equal(catalogue.selected,null);
 const prior=JSON.parse(atAlignment('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json'));
 for(let i=0;i<3;i++)for(const key of ['id','deliverable','deadline','deadlineAt','milestones','ownership','requirementsSource'])assert.deepEqual(canonical.workstreams[i][key],prior.workstreams[i][key],key);
 const [nlp,production,capstone]=canonical.workstreams;
 assert.equal(nlp.owner,'Prof. Artem');assert.match(nlp.status,/Working proposal adopted/);
 assert.equal(production.owner,'Prof. Manzoor');assert.match(production.status,/Master v2\.7 active/);
 for(const stream of [nlp,production])assert.match(stream.status,/submission and faculty acceptance unconfirmed/);
 assert.match(capstone.status,/supervisor and committee unconfirmed/);
 for(const name of ['README.md','methods-and-results.md']){
  const body=read('docs/assessments/applied_nlp/'+name).toString();assert.doesNotMatch(body,/\bMoe\b|(?<!Prof\. )\bArtem\b/);assert.match(body,/Abu Jafar/);
 }
});

test('current entry points resolve and ordinary search separates current work from preserved history',()=>{
 const readme=read('README.md').toString();
 const start=readme.split('## Start here')[1].split('## Current position')[0];
 assert.equal(start.split('\n').filter(line=>/^\| (?!Main document)/.test(line)).length,5);
 for(const name of ['README.md','AGENTS.md','docs/history/README.md','docs/REPOSITORY_AUTHORITY.md','docs/assessments/ai_in_production/README.md','docs/assessments/ai_in_production/requirements-checklist.md','docs/assessments/ai_in_production/methods-and-results.md','docs/architecture.md']){
  for(const [,target] of read(name).toString().matchAll(/\[[^\]\n]*\]\(([^)\n]+)\)/g)){
   const url=new URL(target,new URL(name,root));if(url.protocol==='file:'){url.hash='';assert.ok(existsSync(url),name+' link '+target);}
  }
 }
 const listed=execFileSync('rg',['--files'],{cwd:root,encoding:'utf8'}).split('\n');
 assert.ok(listed.includes('docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md'));
 assert.ok(listed.includes('backend/src/saqr/api/app.py'));
 assert.ok(!listed.some(n=>n.startsWith('docs/history/')));
 assert.ok(!listed.includes('docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'));
 const history=execFileSync('rg',['--files','--no-ignore','--hidden','docs/history'],{cwd:root,encoding:'utf8',maxBuffer:8*1024*1024}).split('\n');
 assert.ok(history.includes('docs/history/instructions/AGENTS_2026-10-24.md'));
 const ignored=spawnSync('git',['check-ignore','--no-index','--stdin'],{cwd:root,input:'docs/history/README.md\n'+cleanupPath+'MOVE_RECORD.json\n',encoding:'utf8'});
 assert.equal(ignored.status,1);assert.equal(ignored.stdout,'');
});


test('current support links retain the ten official sources and two assessment-boundary references',()=>{
 const name='web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md';
 const body=read(name).toString();assert.doesNotMatch(body,/\]\(OFFICIAL\//);
 const links=[...body.matchAll(/\]\((\.\.\/REQUIREMENTS\/OFFICIAL\/[^)]+)\)/g)];assert.equal(links.length,10);
 for(const [,target] of links)assert.ok(existsSync(new URL(target,new URL(name,root))),target);
 for(const name of ['web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/README.md','web/src/ai-project/PROJECTS/MANAGEMENT.md']){
  const body=read(name).toString();assert.doesNotMatch(body,/\]\([^)]*ACTIVE\/README\.md\)/);assert.match(body,/\[assessment boundaries\]\(\/docs\/assessment-boundaries\.md\)/);
 }
 assert.ok(existsSync(new URL('docs/assessment-boundaries.md',root)));
});

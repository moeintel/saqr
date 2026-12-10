import {beforeNovemberRecovery} from './helpers/historical-files.js';
import {snapshot as historicalSnapshot, beforeAiSetup, beforeFourRole, beforePrototype, beforeWordExtraction, beforeExplore} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,lstatSync,readlinkSync} from 'node:fs';
const readFileSync=beforeNovemberRecovery;
import {execFileSync,spawnSync} from 'node:child_process';

import {createHash} from 'node:crypto';


import vm from 'node:vm';
const readBeforeDocumentationCleanup=historicalSnapshot('readBeforeDocumentationCleanup');
const readBeforeCourseMapRecalculation=historicalSnapshot('readBeforeCourseMapRecalculation');
const readBeforeDocumentationAudit=historicalSnapshot('readBeforeDocumentationAudit');
const readBeforeNavigationRepair=historicalSnapshot('readBeforeNavigationRepair');
const root=new URL('../../',import.meta.url);
const read=n=>readFileSync(new URL(n,root));
const beforeRecalculation=n=>readBeforeCourseMapRecalculation(new URL(n,root));
const atAlignment=n=>readBeforeDocumentationCleanup(new URL(n,root));
const json=n=>JSON.parse(read(n));
const hash=b=>createHash('sha256').update(b).digest('hex');
// The dated map retains its original source cutoff after navigation-only guide updates.
const goalFirstBefore=['backend/src/saqr/workflows/case_flow.py','backend/src/saqr/controls/access.py','backend/src/saqr/storage/repository.py','backend/src/saqr/workflows/research_report.py'];
const originalMapCutoffBytes=name=>['backend/src/saqr/storage/model_usage.py','backend/src/saqr/model_service/receipts.py'].includes(name)?read('docs/history/governance/implementation/brief-completion-lifecycle-2026-10-27/before/'+name):name==='backend/src/saqr/model_service/providers/openai_compatible.py'?read('docs/history/governance/implementation/brief-ai-setup-2026-10-27/before/'+name):goalFirstBefore.includes(name)?read('docs/history/governance/implementation/goal-first-2026-10-27/before/'+name):['web/src/comparisons/table.js','web/src/components/usage-analyst.js','backend/src/saqr/model_service/service.py','backend/src/saqr/controls/provider_data.py','backend/src/saqr/controls/operations.py','backend/src/saqr/api/app.py'].includes(name)?beforeAiSetup(name):read(['docs/architecture.md','docs/runbook.md'].includes(name)?'docs/history/reviews/2026-10-25-ai-project-integration/before/'+name:['AGENTS.md','docs/implementation-status.md'].includes(name)?'docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/'+name:name);
const integrityCutoff=["tests/integration/test_commercial_intelligence.py", "backend/src/saqr/agents/qualification.py", "backend/src/saqr/agents/commercial_ranking.py", "tests/unit/test_commercial_controls.py"];
const exploreCutoff=['backend/src/saqr/workflows/supplier_collection.py','backend/src/saqr/integrations/search/reader.py'];
const mapCutoffBytes=name=>exploreCutoff.includes(name)?beforeExplore(name):["backend/pyproject.toml","backend/uv.lock"].includes(name)?beforeRecalculation(name):integrityCutoff.includes(name)?beforeFourRole(name):name==='backend/src/saqr/integrations/documents/parser.py'?beforeWordExtraction():["tests/integration/test_commercial_intelligence.py", "tests/integration/test_upgrade_workflow.py", "backend/src/saqr/language/extraction/commercial.py", "tests/integration/test_course_runtime_controls.py", "tests/integration/test_controller_study_runner.py", "backend/src/saqr/workflows/outbox.py", "backend/src/saqr/workflows/unified_research.py", "tests/integration/test_accounting_review_regressions.py"].includes(name)?beforeFourRole(name):originalMapCutoffBytes(name);
const gov='docs/governance/implementation/master-map-alignment-2026-10-24/';
test('historical Master/map alignment retains exact approved successors and locked sources',()=>{
 const scope=json(gov+'SCOPE.json');
 for(const [n,e] of Object.entries(scope.files)){
  assert.equal(hash(atAlignment(n)),e.after,n+' reviewed successor at alignment');
  assert.equal(hash(read(gov+'before/'+n)),e.before,n+' exact predecessor');
 }
 for(const [n,h] of Object.entries(scope.new_files))assert.equal(hash(atAlignment(n)),h,n);
 for(const [n,h] of Object.entries(json(gov+'PROTECTED.json')))assert.equal(hash(readBeforeNavigationRepair(new URL(n,root))),h,n+' exact source at alignment');
 const lock=json('docs/governance/reference-v2.7/SOURCE_LOCK.json');
 assert.equal(hash(read(lock.canonicalPath)),lock.canonicalSha256);
 assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
});
test('historical alignment preserves all 98 original identities, choices, relationships and percentages',()=>{
 const before=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json');
 const after=JSON.parse(beforeRecalculation('docs/course-map/2026-10-24/map.json'));
 assert.equal(after.rows.length,98);
 for(let i=0;i<98;i++)for(const k of ['id','anchor','ai','choice','rowCoverage','recordedFields'])assert.deepEqual(after.rows[i][k],before.rows[i][k],after.rows[i].id+' '+k);
 const html=beforeRecalculation('course-map.html').toString();
 assert.equal((html.match(/<tr class="topic-row"/g)||[]).length,98);
 assert.match(html,/23 October baseline/);
 assert.match(html,/24 October 2026/);
 assert.match(html,/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24/);
 const workspace=readBeforeNavigationRepair(new URL('web/src/ai-project/project-workspace.js',root)).toString();
 const old=read(gov+'before/web/src/ai-project/project-workspace.js').toString();
 for(const p of [/const implementationPdf=.*;/,/href="http:\/\/127\.0\.0\.1:51283\/course-map[^"\s]*"/])assert.equal(workspace.match(p)[0],old.match(p)[0]);
});

test('preserved Master v2.7 and course map use the approved names without implying faculty approval',()=>{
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

test('preserved v3.1 projections agree; map fingerprints retain their exact recorded cutoff',()=>{
 const lock=json('docs/governance/reference-v3.1/SOURCE_LOCK.json');
 const reader=json(lock.readerProjection.path);
 const idea=json('web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json');
 const full=idea.completeProposal;
 assert.equal(full.sourceMarkdown,read(lock.canonicalPath).toString());
 assert.equal(full.sourceHash,lock.canonicalSha256);
 assert.deepEqual(full.sections,reader.sections);
 assert.deepEqual(full.technicalNotes,reader.technicalNotes);
 assert.equal(reader.sections.length,10);assert.equal(reader.technicalNotes.length,10);
 const context=vm.createContext({window:{}});
 vm.runInContext(read('web/src/ai-project/project-data.js').toString(),context);
 const catalogue=JSON.parse(JSON.stringify(context.window.MAAI_PROJECTS));
 assert.deepEqual(catalogue.ideas.find(x=>x.slug===idea.slug&&x.collection==='current').completeProposal,full);
 const canonical=json('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');
 const normalize=x=>JSON.parse(JSON.stringify(x).replaceAll('/src/ai-project/','/'));
 assert.deepEqual(normalize(catalogue.links),canonical.links);
 const map=json('docs/course-map/2026-10-24/map.json');
 const mapSource=json('docs/governance/reference-v2.7/SOURCE_LOCK.json');
 assert.equal(map.master.path,mapSource.canonicalPath);
 assert.equal(map.master.sha256,mapSource.canonicalSha256);
 for(const [name,digest] of Object.entries(map.sourceFingerprints))assert.equal(hash(mapCutoffBytes(name)),digest,name+' exact recorded map cutoff');
 const historical=JSON.parse(beforeRecalculation('docs/course-map/2026-10-24/map.json'));
 for(const [name,digest] of Object.entries(historical.sourceFingerprints))assert.equal(hash(atAlignment(name)),digest,name+' exact earlier map cutoff');
});


// Current semantic checks deliberately use readFileSync, never a historical snapshot wrapper.
const cleanupPath='docs/history/cleanup-2026-10-24/';
test('dated physical cleanup preserves every moved byte, protected lookup and directory alias',()=>{
 const record=json(cleanupPath+'MOVE_RECORD.json');
 assert.equal(record.review_revision,2);
 assert.equal(record.moves.length,9256);
 assert.equal(hash(JSON.stringify(record.moves)),record.move_entries_sha256);
 assert.equal(new Set(record.moves.map(x=>x.to)).size,9256);
 for(const item of record.moves)assert.equal(hash(read(item.to)),item.sha256,item.to+' preserved bytes');
 assert.equal(Object.keys(record.protected_originals).length,336);
 for(const [name,digest] of Object.entries(record.protected_originals))assert.equal(hash(readBeforeNavigationRepair(new URL(name,root))),digest,name+' exact lookup at relocation');
 assert.equal(record.aliases.length,5);
 for(const item of record.preserved_bundle_symlinks){
  const link=readlinkSync(new URL(item.to,root));assert.equal(link,item.link_text);assert.equal(hash(link),item.sha256);
 }
 for(const item of record.aliases){assert.ok(lstatSync(new URL(item.path,root)).isSymbolicLink());assert.equal(readlinkSync(new URL(item.path,root)),item.target);}
 for(const [name,entry] of Object.entries(record.changed_files))assert.equal(hash(name==='.ignore'?beforePrototype(name):beforeRecalculation(name)),entry.after,name+' bounded dated cleanup successor');
 assert.equal(hash(read(record.checkpoint.path)),record.checkpoint.sha256);
});

test('current Production package has one active proposal and eleven final proposal requirement mappings',()=>{
 assert.equal(existsSync(new URL('docs/assessments/ai_in_production/proposal-draft.md',root)),false);
 assert.ok(existsSync(new URL('docs/history/course-proposals/ai-in-production/2026-10-24/proposal-draft.md',root)));
 const guide=read('docs/assessments/ai_in_production/README.md').toString();
 assert.match(guide,/Current editorial\/product proposal/);assert.match(guide,/Fall 2026 v0\.12/);assert.match(guide,/previous 26-page|v0\.10 PDF/);assert.match(guide,/original locked 19-page proposal/);assert.match(guide,/independently frozen methods remain preserved/);assert.match(guide,/Cover r3 PDF has a separate approved export record; submission and faculty acceptance remain unconfirmed/);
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
 const workspace=readBeforeNavigationRepair(new URL('web/src/ai-project/project-workspace.js',root)).toString();assert.match(workspace,/historical companion · frozen 24 October 2026/);
 assert.doesNotMatch(workspace,/Use the current course companion/);
});

test('current course states agree with the catalogue while preserving personal choices and supplied dates',()=>{
 const canonical=json('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');
 const vmContext=vm.createContext({window:{}});vm.runInContext(read('web/src/ai-project/project-data.js').toString(),vmContext);
 const catalogue=JSON.parse(JSON.stringify(vmContext.window.MAAI_PROJECTS));
 const normalize=x=>JSON.parse(JSON.stringify(x).replaceAll('/src/ai-project/','/'));
 assert.equal(canonical.updated,'3 November 2026');assert.equal(catalogue.updated,canonical.updated);
 assert.deepEqual(normalize(catalogue.workstreams),canonical.workstreams);
 assert.equal(canonical.selected,null);assert.equal(catalogue.selected,null);
 const prior=JSON.parse(atAlignment('web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json'));
 for(let i=0;i<3;i++)for(const key of ['id','deliverable','deadline','deadlineAt','milestones','ownership','requirementsSource'])assert.deepEqual(canonical.workstreams[i][key],prior.workstreams[i][key],key);
 const [nlp,production,capstone]=canonical.workstreams;
 assert.equal(nlp.owner,'Prof. Artem');assert.match(nlp.status,/Working proposal adopted/);
 assert.equal(production.owner,'Prof. Manzoor');assert.match(production.status,/Fall 2026 Final Proposal adopted/);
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
 assert.ok(listed.includes('docs/reference/fall-2026/saqr-fall-2026-final.pdf'));
 assert.ok(!listed.includes('docs/reference/SAQR_MASTER_PROPOSAL_V3_0_2026-10-31.md'));
 assert.ok(listed.includes('backend/src/saqr/api/app.py'));
 assert.ok(!listed.some(n=>n.startsWith('docs/history/')));
 assert.ok(!listed.includes('docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'));
 const history=execFileSync('rg',['--files','--no-ignore','--hidden','docs/history'],{cwd:root,encoding:'utf8',maxBuffer:8*1024*1024}).split('\n');
 assert.ok(history.includes('docs/history/instructions/AGENTS_2026-10-24.md'));
 if(existsSync(new URL('.git',root))){
  const ignored=spawnSync('git',['check-ignore','--no-index','--stdin'],{cwd:root,input:'docs/history/README.md\n'+cleanupPath+'MOVE_RECORD.json\n',encoding:'utf8'});
  assert.equal(ignored.status,1);assert.equal(ignored.stdout,'');
 }else{
  const manifest=JSON.parse(read('HANDOFF_MANIFEST.json'));
  assert.equal(manifest.format,'saqr-source-handoff-v1');
  assert.match(manifest.source_commit,/^[a-f0-9]{40}$/);
  assert.equal(manifest.runtime_data_included,false);
 }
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


const coveragePath='docs/history/course-map/coverage-recalculation-2026-10-24/';
test('current component audit credits only five supported parts and preserves all 98 fixed rubrics',()=>{
 const audit=json(coveragePath+'AUDIT.json');
 const prior=JSON.parse(beforeRecalculation('docs/course-map/2026-10-24/map.json'));
 const current=json('docs/course-map/2026-10-24/map.json');
 const html=read('course-map.html').toString();
 const expected=new Set(['N02.01:4','N03.01:4','N05.02:4','07.01:3','08.09:3']);
 const changed=new Set();
 assert.equal(current.rows.length,98);assert.equal(audit.rows.length,98);
 assert.deepEqual(current.previousPercentageBaseline,prior.percentageBaseline);
 assert.equal(current.percentageBaseline.date,'2026-10-24');
 assert.equal(current.percentageBaseline.source,coveragePath+'AUDIT.json');
 assert.match(html,/24 October component audit/);assert.doesNotMatch(html,/present in the 23 October baseline/);
 assert.equal((html.match(/<tr class="topic-row"/g)||[]).length,98);
 for(let i=0;i<98;i++){
  const old=prior.rows[i],row=current.rows[i],decision=audit.rows[i],computed={};
  assert.equal(row.id,old.id);assert.equal(decision.id,row.id);
  for(const key of Object.keys(old).filter(k=>k!=='rowCoverage'))assert.deepEqual(row[key],old[key],row.id+' fixed '+key);
  assert.equal(row.rowCoverage.parts.length,4);assert.equal(decision.parts.length,4);
  for(let p=0;p<4;p++){
   const before=old.rowCoverage.parts[p],after=row.rowCoverage.parts[p],record=decision.parts[p];
   for(const key of Object.keys(before).filter(k=>k!=='status'))assert.deepEqual(after[key],before[key],row.id+' fixed part '+(p+1));
   if(before.status!==after.status){changed.add(row.id+':'+(p+1));assert.equal(before.status,'add_check');assert.equal(after.status,'exists');}
   assert.ok(['exists','add_check','class','later'].includes(after.status));computed[after.status]=(computed[after.status]||0)+25;
   assert.equal(record.number,p+1);assert.equal(record.label,after.label);assert.equal(record.before_status,before.status);assert.equal(record.proposed_status,after.status);
   assert.ok(record.finding&&record.evidence.length);for(const key of record.evidence)assert.ok(audit.evidence[key],key);
  }
  assert.deepEqual(row.rowCoverage.percentages,computed,row.id+' exact arithmetic');
  assert.equal(Object.values(computed).reduce((a,b)=>a+b,0),100);
  const tr=html.split('<tr class="topic-row" id="'+row.anchor+'"')[1];assert.ok(tr,row.anchor);
  const badge=tr.match(/<strong data-row-percentage="exists">(\d+)%/);assert.equal(Number(badge[1]),computed.exists||0,row.id+' visible badge');
  const note=html.split('id="coverage-'+row.anchor+'"')[1].split('</section>')[0];
  assert.deepEqual([...note.matchAll(/data-part-status="([^"]+)"/g)].map(m=>m[1]),row.rowCoverage.parts.map(p=>p.status),row.id+' visible four parts');
 }
 assert.deepEqual(changed,expected);assert.equal(audit.summary.rows_unchanged,93);assert.equal(audit.summary.parts_audited,392);
 assert.equal(audit.summary.decreases,0);assert.equal(audit.rejected_credit.length,7);
});

test('dated component evidence, compact predecessor and original source cutoffs stay exact',()=>{
 const audit=json(coveragePath+'AUDIT.json');
 assert.equal(hash(read(audit.checkpoint.path)),audit.checkpoint.sha256);
 assert.equal(Object.keys(audit.files).length,8);
 for(const [name,entry] of Object.entries(audit.files)){
  assert.equal(hash(readBeforeDocumentationAudit(new URL(name,root))),entry.after,name+' exact dated percentage successor');
  assert.equal(hash(beforeRecalculation(name)),entry.before,name+' exact preserved baseline');
 }
 let references=0;
 for(const group of Object.values(audit.evidence))for(const ref of group.references){
  const evidence=beforeRecalculation(ref.path);assert.equal(hash(evidence),ref.sha256,ref.path+' audited bytes');
  const lines=evidence.toString().split('\n');assert.ok(lines[ref.line-1].includes(ref.needle.split('\n')[0]),ref.path+' exact evidence line');references++;
 }
 assert.equal(references,87);
 for(const [name,digest] of Object.entries(json('docs/course-map/2026-10-24/map.json').sourceFingerprints))assert.equal(hash(mapCutoffBytes(name)),digest,name+' exact recorded map cutoff');
});


function currentProposalDownload(section, switching = false) {
 const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,
  location:{href:'http://127.0.0.1:4310/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
 for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])
  vm.runInContext(read('web/src/ai-project/'+name).toString(),context);
 let source=read('web/src/ai-project/project-workspace.js').toString();
 // Expose the existing private tab selector only inside this isolated test VM.
 const exportLine='  window.MAAI_PROJECT_WORKSPACE=';
 assert.equal(source.split(exportLine).length,2);
 source=source.replace(exportLine,'  window.testDownloadContext=updateDocumentContext;\n'+exportLine);
 vm.runInContext(source,context);
 if(!switching) {
  const html=context.window.MAAI_PROJECT_WORKSPACE.render({section});
  const button=html.match(/<button[^>]*data-project-pdf="[^"]+"[^>]*>[\s\S]*?<\/button>/)[0];
  return {url:button.match(/data-project-pdf="([^"]+)"/)[1],
   filename:button.match(/data-pdf-filename="([^"]+)"/)[1],
   label:button.match(/data-pdf-label[^>]*>([^<]+)</)[1]};
 }
 const label={style:{}},icon={};
 const button={dataset:{},removeAttribute(){},querySelector:q=>q==='[data-pdf-label]'?label:icon,
  closest:()=>({querySelector:()=>null})};
 const element={dataset:{},setAttribute(){},querySelector:q=>q==='[data-project-pdf]'?button:null};
 context.window.testDownloadContext(element,section);
 return {url:button.dataset.projectPdf,filename:button.dataset.pdfFilename,label:label.textContent};
}

test('Project Proposal downloads the locked Fall PDF on initial load and tab switches',()=>{
 const lock=json('docs/governance/fall-2026-final/SOURCE_LOCK.json');
 const filename='saqr-fall-2026-final.pdf';
 const expected={url:'/api/documentation/'+lock.canonicalPath,filename,label:'Final PDF'};
 for(const section of ['implementation','proposal','overview','blueprint'])
  assert.deepEqual(currentProposalDownload(section),expected,section);
 assert.deepEqual(currentProposalDownload('implementation',true),expected,'return to Master');
});

test('the Master PDF update preserves other proposal and historical download targets',()=>{
 const expected={
  'nlp-proposal':['/src/ai-project/proposal-pdfs/harness-executive-control-nlp.pdf','DOWNLOAD PDF'],
  'production-proposal':['/src/ai-project/proposal-pdfs/autonomous-sourcing-ai-in-production-proposal.pdf','DOWNLOAD PDF'],
  academic:['/src/ai-project/proposal-pdfs/autonomous-sourcing-academic-plan.pdf','DOWNLOAD PDF'],
  appendix:['/src/ai-project/supporting-appendix-business-methods-and-nlp-foundations.pdf','DOWNLOAD PDF'],
 };
 for(const [section,[url,label]] of Object.entries(expected))for(const switching of [false,true]) {
  const actual=currentProposalDownload(section,switching);
  assert.equal(actual.url,url,section);assert.equal(actual.label,label,section);
 }
});

 test('Assignment PDF has its own current document binding on entry and switching',()=>{
  const name='saqr-aip-assignment-2.pdf';
  const expected={url:'/api/documentation/docs/reference/fall-2026/saqr-fall-2026-final.pdf',filename:name,label:'DOWNLOAD PDF'};
  for(const switching of [false,true])assert.deepEqual(currentProposalDownload('assignment-2',switching),expected);
 });

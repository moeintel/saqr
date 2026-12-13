import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {mkdtemp,writeFile,mkdir,readFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {publishRefactorJourney} from '../scripts/refactor-journey.mjs';
import {validateJourneyPresentation} from '../src/ai-project/refactor-journey-view.js';
import {normalizeTileOrder} from '../src/ai-project/tile-order.js';
const root=new URL('../../',import.meta.url),read=path=>readFileSync(new URL(path,root),'utf8');
const catalogue=JSON.parse(read('docs/refactor-journey/catalogue.json'));
const presentation=JSON.parse(read('docs/refactor-journey/presentation.json'));
test('six presentation milestones account for every preserved phase exactly once',()=>{
 assert.equal(validateJourneyPresentation(presentation,catalogue),presentation);
 assert.deepEqual(presentation.chapters.flatMap(row=>row.phase_ids),catalogue.phases.map(row=>row.id));
 assert.equal(presentation.historical_catalogue_sha256,createHash('sha256').update(read('docs/refactor-journey/catalogue.json')).digest('hex'));
 assert.equal(read('docs/refactor-journey/presentation.json'),read('web/src/ai-project/assets/refactor-journey/presentation.json'));
});
test('missing phases, duplicate milestones, unknown editions and unsafe links cannot publish',()=>{
 const missing=structuredClone(presentation);missing.chapters[1].phase_ids.pop();
 const repeatedPhase=structuredClone(presentation);repeatedPhase.chapters[0].phase_ids.push(repeatedPhase.chapters[0].phase_ids[0]);
 const duplicate=structuredClone(presentation);duplicate.chapters[1].id=duplicate.chapters[0].id;
 const edition=structuredClone(presentation);edition.chapters[0].edition_ids.push('invented');
 const unsafe=structuredClone(presentation);unsafe.chapters[0].links.push({label:'unsafe',href:'javascript:alert(1)'});
 for(const value of [missing,repeatedPhase,duplicate,edition,unsafe])assert.throws(()=>validateJourneyPresentation(value,catalogue),/invalid|omits/);
});
test('the follow-up points to the exact saved successful CI release without changing the master',()=>{
 const followup=presentation.followup,source=read(followup.source_path),receipt=JSON.parse(source).attempts.at(-1);
 assert.equal(createHash('sha256').update(source).digest('hex'),followup.source_sha256);
 assert.equal(receipt.run_id,followup.ci_run);assert.equal(receipt.source_commit,followup.source_commit);assert.equal(receipt.conclusion,'success');
 assert.equal(receipt.backend.passed,followup.backend_passed);assert.equal(receipt.backend.skipped,followup.backend_skipped);assert.equal(receipt.frontend.passed,followup.frontend_passed);
 assert.equal(presentation.canonical_ledger_sha256,catalogue.canonical_ledger_sha256);
});
test('publishing rejects a different archive identity and preserves the exact vertical summary',async()=>{
 const fixture=await mkdtemp(join(tmpdir(),'saqr-vertical-journey-'));
 try{
  await mkdir(join(fixture,'docs/refactor-journey'),{recursive:true});
  await writeFile(join(fixture,'docs/refactor-journey/catalogue.json'),read('docs/refactor-journey/catalogue.json'));
  const wrong=structuredClone(presentation);wrong.historical_catalogue_sha256='0'.repeat(64);
  await writeFile(join(fixture,'docs/refactor-journey/presentation.json'),JSON.stringify(wrong));
  await assert.rejects(publishRefactorJourney(join(fixture,'published'),{root:fixture}),/identity mismatch/);
  await writeFile(join(fixture,'docs/refactor-journey/presentation.json'),read('docs/refactor-journey/presentation.json'));
  await publishRefactorJourney(join(fixture,'published'),{root:fixture});
  assert.equal(await readFile(join(fixture,'published/presentation.json'),'utf8'),read('docs/refactor-journey/presentation.json'));
 }finally{await rm(fixture,{recursive:true,force:true});}
});
test('moving ANLP Submission to Assignments preserves relative saved choices in both groups without mutating storage',()=>{
 const saved=Object.freeze(['agents','anlp-final-report','implementation','course-map','software-review','refactor-journey','professor-handoff','assignment-3','nlp-proposal','assignment-2']);
 const defaults=['implementation','agents','course-map','software-review','refactor-journey','professor-handoff','nlp-proposal','anlp-final-report','assignment-2','assignment-3'];
 const next=normalizeTileOrder(saved,defaults,['nlp-proposal','anlp-final-report','assignment-2','assignment-3']);
 assert.deepEqual(next,['agents','implementation','course-map','software-review','refactor-journey','professor-handoff','anlp-final-report','assignment-3','nlp-proposal','assignment-2']);
 assert.equal(saved[1],'anlp-final-report');
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {normalizeTileOrder} from '../src/ai-project/tile-order.js';

const root=new URL('../../',import.meta.url);
const bytes=path=>readFileSync(new URL(path,root));
const read=path=>bytes(path).toString('utf8');
const hash=value=>createHash('sha256').update(value).digest('hex');
const articles=value=>value.match(/<article\b(?=[^>]*class="sheet(?:\s|"))[\s\S]*?<\/article>/g);

test('Cover r2 expands author identity while retaining the quotation, other pages and original artwork',()=>{
  const record=JSON.parse(read('docs/exports/fall-2026-v0.12-cover-r2/READER.json'));
  const previous=read('web/src/ai-project/assets/fall-2026-v0.12-cover-r1-reader/proposal.html');
  const current=read(record.native_reader.path),before=articles(previous),after=articles(current);
  assert.equal(before.length,19);assert.equal(after.length,19);
  assert.deepEqual(after.slice(2),before.slice(2));
  assert.equal(after[1],before[1].replace('<figcaption>Abu Jafar</figcaption>','<figcaption>Mohammad Abu Jafar</figcaption>'));
  assert.equal(after[0],before[0].replace('Abu Jafar','Mohammad Abu Jafar'));
  const cover=read(record.cover.path),old=read(record.cover.previous_cover);
  const payloads=value=>[...value.matchAll(/data:(?:image|font)[^"']+/g)].map(x=>x[0]);
  assert.deepEqual(payloads(cover),payloads(old));
  assert.match(cover,/>Mohammad Abu Jafar</);assert.equal(record.cover.research_subtitle,'Autonomous Supply Market Research and Commercial Sourcing');
  assert.equal(record.cover.proposed_paragraph,JSON.parse(read('docs/exports/fall-2026-v0.12-cover-r1/READER.json')).cover.proposed_paragraph);
  assert.equal(hash(current),record.native_reader.sha256);assert.equal(hash(cover),record.cover.sha256);
  assert.equal(hash(read(record.wording_source.path)),record.wording_source.sha256);
  assert.equal(hash(read(record.predecessor.record)),record.predecessor.record_sha256);
  assert.equal(record.pdf_generated,false);
});

test('ANLP submission adds the full academic identity and preserves every scientific and evidence paragraph',()=>{
  const old=JSON.parse(read('docs/assessments/applied_nlp/final-report-2026-12-08/report.json'));
  const source='docs/assessments/applied_nlp/submission-2026-12-09/report.json';
  const paper=JSON.parse(read(source)),record=JSON.parse(read('docs/assessments/applied_nlp/submission-2026-12-09/SOURCE.json'));
  assert.equal(paper.student,'Mohammad Abu Jafar');assert.equal(paper.professor,'Artem Shelmanov');assert.equal(paper.course,'Applied Natural Language Processing');
  assert.match(paper.pages[0].html,/<p class="student">Mohammad Abu Jafar<\/p><p class="course">Applied Natural Language Processing<\/p><p class="instructor">Professor Artem Shelmanov<\/p>/);
  assert.equal(paper.pages[0].html.split('</header>')[1],old.pages[0].html.split('</header>')[1]);
  assert.deepEqual(paper.pages.slice(1),old.pages.slice(1));
  assert.equal(paper.assessed_code_commit,old.assessed_code_commit);
  assert.equal(paper.main_pages,4);assert.deepEqual(paper.pages.map(x=>x.kind),['main','main','main','main','references','appendix']);
  assert.equal(hash(read(source)),record.source_sha256);assert.equal(hash(read(record.reader)),record.reader_sha256);
  assert.equal(record.student,paper.student);assert.equal(record.professor,paper.professor);assert.equal(record.course,paper.course);
  const paperHash=hash(JSON.stringify(paper.pages));assert.equal(record.paper_sha256,paperHash);
  if(paper.pdf){
    assert.equal(paper.pdf.filename,'Saqr_ANLP_Submission_Mohammad_Abu_Jafar.pdf');
    assert.equal(paper.pdf.paper_sha256,paperHash);assert.equal(paper.pdf.pages,6);assert.equal(paper.pdf.main_pages,4);
    assert.equal(hash(bytes('web/src/ai-project/assets/anlp-submission-2026-12-09/'+paper.pdf.filename)),paper.pdf.sha256);
  }else assert.equal(record.pdf_generated,false);
});

test('returning the proposal to Assignments preserves saved relative choices and every destination',()=>{
  const defaults=['implementation','anlp-final-report','agents','course-map','software-review','refactor-journey','professor-handoff','nlp-proposal','assignment-2','assignment-3'];
  const saved=Object.freeze(['agents','nlp-proposal','implementation','course-map','software-review','refactor-journey','anlp-final-report','professor-handoff','assignment-3','assignment-2']);
  const group=['nlp-proposal','assignment-2','assignment-3'];
  const result=normalizeTileOrder(saved,defaults,group);
  assert.deepEqual(result.slice(0,7),saved.filter(id=>!group.includes(id)));
  assert.deepEqual(result.slice(7),saved.filter(id=>group.includes(id)));
  assert.equal(new Set(result).size,10);assert.equal(saved[1],'nlp-proposal');
});

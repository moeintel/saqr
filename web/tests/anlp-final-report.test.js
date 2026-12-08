import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {projectDocumentHash,projectDocumentSelection} from '../src/ai-project/project-document-navigation.js';
import {normalizeTileOrder} from '../src/ai-project/tile-order.js';
import {mountAnlpFinalReport} from '../src/ai-project/anlp-final-report-view.js';

const root=new URL('../../',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');
const report=JSON.parse(read('docs/assessments/applied_nlp/final-report-2026-12-08/report.json'));
const stored=JSON.parse(read('evaluations/nlp/results/development_results.json'));
const fixture=JSON.parse(read('evaluations/nlp/data/development_fixture.json'));
const html=read('web/src/ai-project/assets/anlp-final-report-2026-12-08/report.html');
const css=read('web/src/ai-project/assets/anlp-final-report-2026-12-08/publication.css');
test('the report keeps four main pages and reports the exact authored-fixture evidence',()=>{
  assert.deepEqual(report.pages.map(p=>p.kind),['main','main','main','main','references','appendix']);
  assert.equal(report.pages[0].html.includes('<h1>'+report.title+'</h1>'),true);
  assert.match(report.pages[0].html,/class="student">Abu Jafar/);
  const headings=[...report.pages.map(p=>p.html).join('').matchAll(/<h2>(\d+)\. ([^<]+)<\/h2>/g)].map(m=>m[2]);
  assert.deepEqual(headings,['Motivation and objectives','Deliverables','Methods and implementation','Evaluation and results','Conclusion','References']);
  const table=html.match(/<table id="retrieval-results">([\s\S]*?)<\/table>/)[1];
  for(const name of ['lexical','concept','hybrid']){
    assert.ok(table.includes(stored.retrieval[name].recall_at_3.toFixed(4)));
    assert.ok(table.includes(stored.retrieval[name].mean_reciprocal_rank.toFixed(4)));
  }
  assert.deepEqual([fixture.documents.length,fixture.queries.length,fixture.extraction.length],[6,4,5]);
  const table2=html.match(/<table id="extraction-results">([\s\S]*?)<\/table>/)[1];
  assert.match(table2,/16 \/ 20/);assert.match(table2,/19 \/ 20/);
  assert.ok(table2.includes(stored.extraction.direct.field_accuracy.toFixed(4)));
  assert.ok(table2.includes(stored.extraction.evidence_constrained.field_accuracy.toFixed(4)));
  assert.match(html,/office-furniture/);assert.match(html,/not independently reviewed/);
  assert.match(html,/none of those planned quality comparisons has an observed result/);
  const record=JSON.parse(read('docs/assessments/applied_nlp/final-report-2026-12-08/SOURCE.json'));
  assert.equal(record.reader_sha256,createHash('sha256').update(html).digest('hex'));
  assert.equal(record.assessed_code_commit,'834551dc179c46a27b777c332d401aeaad0e14f1');
  assert.ok(html.includes('https://github.com/moeintel/saqr/tree/'+record.assessed_code_commit));
  assert.equal(record.pdf_generated,Boolean(report.pdf));
  if(report.pdf){
    const bytes=readFileSync(new URL('web/src/ai-project/assets/anlp-final-report-2026-12-08/'+report.pdf.filename,root));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),report.pdf.sha256);
    assert.equal(bytes.length,report.pdf.bytes);assert.ok(bytes.length<100000000);
    assert.equal(report.pdf.pages,6);assert.equal(report.pdf.main_pages,4);
    assert.match(html,/data-report-pdf/);
  }else assert.equal(html.includes('data-report-pdf'),false);
});
test('the academic style uses exact A4, margins and required type rather than the proposal cover design',()=>{
  assert.match(css,/width:210mm;height:297mm;padding:25mm/);
  assert.match(css,/font-family:"Times New Roman",Times,serif;font-size:12pt/);
  assert.match(css,/line-height:1\.15;text-align:justify/);
  assert.match(css,/p\{margin:0 0 6pt;text-indent:0\}/);
  assert.match(css,/font-size:16pt;line-height:1\.15;font-weight:700;text-align:center/);
  assert.match(css,/h2\{font-size:14pt/);assert.match(css,/h3\{font-size:12pt/);
  assert.match(css,/margin:12pt 0 6pt/);assert.match(css,/font-size:10\.5pt;line-height:1/);
  assert.match(css,/right:25mm;bottom:12\.5mm/);
  assert.equal((html.match(/class="sheet"/g)||[]).length,6);
  assert.equal(html.includes('proposal-cover'),false);
});
test('the report has its own deep links and older saved tab orders retain all existing choices',()=>{
  assert.equal(projectDocumentHash('anlp-final-report','submission'),'#view=projects&project=anlp-final-report&section=submission');
  assert.equal(projectDocumentSelection('anlp-final-report',new URLSearchParams('project=anlp-final-report')),'report');
  const old=['implementation','agents','course-map','software-review','refactor-journey','professor-handoff','nlp-proposal','assignment-2','assignment-3'];
  const current=[...old.slice(0,7),'anlp-final-report',...old.slice(7)];
  const result=normalizeTileOrder(old,current,['nlp-proposal','anlp-final-report','assignment-2','assignment-3']);
  assert.deepEqual(result.filter(x=>x!=='anlp-final-report'),old);
  assert.equal(new Set(result).size,10);
  assert.match(read('web/src/ai-project/project-workspace.js'),/data-project-anlp-final-report/);
});
test('an unavailable static report rejects before touching a host or any case API',async()=>{
  const original=globalThis.fetch;const requests=[];
  try{
    globalThis.fetch=async url=>{requests.push(String(url));return {ok:false};};
    await assert.rejects(mountAnlpFinalReport({}),/could not be opened/);
    assert.equal(requests.length,1);
    assert.match(requests[0],/assets\/anlp-final-report-2026-12-08\/report\.html$/);
    assert.ok(!requests[0].includes('/api/'));
  }finally{globalThis.fetch=original;}
});

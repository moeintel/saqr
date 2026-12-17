import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {courseEvidence as topics, courseSources as sources} from '../src/ai-project/course-map-evidence.js';
import {courseApplicationSections, validateCourseMapRows} from '../src/ai-project/course-map-view.js';

const read = path => readFileSync(new URL('../../'+path, import.meta.url), 'utf8');
const original = JSON.parse(read('docs/course-map/2026-10-24/map.json'));
const bundle = JSON.parse(read('web/src/ai-project/assets/course-map/content.json'));
const hash = file => createHash('sha256').update(read(file)).digest('hex');

test('the dated source and October scores remain intact alongside the new reading', () => {
  assert.equal(hash('course-map.html'), 'a9bac2af6aa8109a599c9b293c1efc4308a20f60a091b7c93237b28420ee924b');
  assert.equal(hash('docs/course-map/2026-10-24/map.json'), '7c74e468d0a90812ebfa910cf01414d96731303920e48eb3be4caf3f8b8f583a');
  assert.equal(bundle.html, read('course-map.html'));
  validateCourseMapRows(Object.keys(topics), bundle.topicIds);
  assert.equal(original.rows.length,98);
  assert.equal(original.rows.flatMap(row => row.rowCoverage.parts).length,392);
  assert.equal(original.rows.filter(row=>row.course==='nlp').length,47);
  assert.equal(original.rows.filter(row=>row.course==='production').length,51);
  assert.equal(new Set(original.rows.flatMap(row=>row.course==='nlp'?row.ai:[row.id])).size,80);
});

test('each topic has an explanation, evidence boundary, next check and deliberate exclusion', () => {
  for (const row of original.rows) {
    const t = topics[row.id];
    assert.ok(sources[t.source], row.id);
    assert.ok(['app','later','class','plan'].includes(t.kind));
    assert.equal(t.questions.length,row.course==='nlp' && row.ai.length ? 2 : 1,row.id);
    assert.ok(t.questions.every(question => question.endsWith('?')));
    for(const field of ['now','checked','learned','gap','action','done','leave','why','revisit']){
      assert.ok(t[field].trim(),row.id+' '+field);
      assert.doesNotMatch(t[field],/five (roles|business agents|sourcing roles)|five-agent|<[^>]+>/i);
    }
  }
  assert.equal(new Set(Object.values(topics).map(t=>t.action)).size,98);
});

test('evidence paths stay within the existing application or approved documentation', () => {
  const published = JSON.parse(read('backend/src/saqr/api/documentation-files.json'));
  for(const {href} of Object.values(sources)){
    if(href.startsWith('#')) {
      assert.match(href,/^#view=projects&project=(anlp-presentation&section=(report|slides)|software-review&topic=(handoff|journey))$/);
    } else if(href.startsWith('/src/')) {
      assert.ok(read('web'+href).length);
    } else {
      assert.ok(published[href.slice(1)],href);
    }
  }
});

test('active search, earlier comparisons and independent evaluation stay distinct', () => {
  assert.match(topics['N02.02'].now,/BM25/);
  assert.match(topics['N02.02'].checked,/7 of 20.*13.*16/);
  assert.match(topics['N07.03'].now,/reranking off/);
  assert.match(topics['N07.03'].checked,/0\.446 to 0\.443/);
  assert.match(topics['N07.01'].checked,/500 Amazon.*289.*327/);
  const pilot = JSON.parse(read('evaluations/nlp/results/diagnostic-pilot-2026-12-10/result.json'));
  const numbers = ['bm25','hybrid','hybrid_tinybert','hybrid_minilm'].map(m=>pilot.retrieval_summary[m].document_recall_at_3*10);
  for (const number of numbers) assert.ok(topics['N07.05'].checked.includes(String(number)));
  assert.equal(pilot.formal_RES_02_closed,false);
  assert.match(topics['N09.01'].checked,/zero study episodes/);
  assert.match(topics['N11.02'].now,/permission/);
});

test('quotation, image, commercial and deployment claims retain their limits', () => {
  assert.match(topics['N05.03'].checked,/16 inputs.*14 drafts.*10.*Four of eight/);
  assert.match(topics['N12.02'].learned,/answer key/);
  const local = JSON.parse(read('web/src/software-review/evidence/dep07-local-2026-12-08.json')).qualified_scope;
  assert.equal(local.verification_ocr_pdf_source_authority.passed,107);
  for(const text of local.identical_fixture.retained_fields)assert.ok(topics['N13.03'].checked.includes(text));
  assert.match(topics['12.03'].now,/eligible offers/);
  assert.match(topics['12.04'].now,/disabled/);
  assert.match(topics['06.02'].checked,/remain open/);
});

test('all topics read in four sections with each piece of evidence and each decision exactly once', () => {
  for (const [id, topic] of Object.entries(topics)) {
    const sections = courseApplicationSections(id);
    assert.deepEqual(sections.map(section => section.lines.length), [1,3,2,3], id);
    const lines = sections.flatMap(section => section.lines);
    assert.deepEqual(lines.map(([field]) => field),
      ['now','gap','gain','cost','action','done','leave','why','revisit'], id);
    assert.deepEqual(lines.map(([,text]) => text), [topic.now, topic.checked, topic.learned,
      topic.gap, topic.action, topic.done, topic.leave, topic.why, topic.revisit], id);
    assert.equal(sections[3].title, 'What I left out', id);
  }
  assert.equal(courseApplicationSections('N01.01')[3].lines[2][2], 'Rule to keep');
  assert.equal(courseApplicationSections('N02.02')[3].lines[2][2], 'When to reconsider');
});

test('the four cards show the key points and keep all supporting details under the right controls', () => {
  for (const [id, topic] of Object.entries(topics)) {
    const cards = courseApplicationSections(id);
    assert.deepEqual(cards.map(card => card.lines.find(([key]) => key === card.lead)?.[1]),
      [topic.now, topic.learned, topic.action, topic.leave], id);
    assert.deepEqual(cards.map(card => card.summary),
      [undefined, 'Checks and limits', 'How I’ll know', 'Why I left it out'], id);
    assert.deepEqual(cards.map(card => card.lines.filter(([key]) => key !== card.lead).map(([,text]) => text)),
      [[], [topic.checked, topic.gap], [topic.done], [topic.why, topic.revisit]], id);
  }
});

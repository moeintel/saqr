import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const root = new URL('../../', import.meta.url);
const read = path => readFileSync(new URL(path, root));
const lock = JSON.parse(read('docs/governance/master-2026-11-08/SOURCE_LOCK.json'));

test('consolidated Master and its original architecture bind the reader to the locked edition', () => {
  for (const file of [lock.canonical, lock.architecture, lock.reader, lock.reader.stylesheet,
    lock.previousSourceLock, lock.priorPublicationLock]) {
    assert.equal(createHash('sha256').update(read(file.path)).digest('hex'), file.sha256, file.path);
  }
  const reader = read(lock.reader.path).toString();
  const [, template] = reader.match(/<template id="document-source">([\s\S]*?)<\/template>/);
  const [, plan] = reader.match(/<script id="page-plan" type="application\/json">([\s\S]*?)<\/script>/);
  const pages = JSON.parse(plan);
  assert.equal(pages.length, lock.reader.sheets);
  assert.deepEqual(pages.flatMap(page => page.parts.map(part => part.section)),
    [...template.matchAll(/<section id="([^"]+)">/g)].map(match => match[1]));
  assert.equal([...template.matchAll(/<h2>\d+\./g)].length, lock.reader.sections);
  assert.equal([...template.matchAll(/<table /g)].length, lock.reader.tables);
  assert.equal([...template.matchAll(/<img src="architecture\.png"/g)].length, 1);
  assert.equal(pages.at(-1).parts[0].section, 'architecture-image');
});

test('the architecture edition replaces only the final proposal page', () => {
  const previous = read(lock.reader.path).toString();
  const path = 'web/src/ai-project/assets/master-2026-11-08-architecture/proposal.html';
  const next = read(path).toString();
  const contents = html => html.slice(html.indexOf('<template id="document-source">'), html.indexOf('<section id="architecture-'));
  assert.equal(contents(next), contents(previous));
  const pages = html => JSON.parse(html.match(/<script id="page-plan" type="application\/json">([\s\S]*?)<\/script>/)[1]);
  const plan = pages(next);
  assert.equal(plan.length, lock.reader.sheets);
  assert.deepEqual(plan.slice(0, -1), pages(previous).slice(0, -1));
  assert.deepEqual(plan.at(-1).parts, [{section: 'architecture-map'}]);
  assert.match(next, /href="\.\.\/master-2026-11-08\/architecture\.png"/);
  assert.match(next, /href="\.\.\/master-2026-11-08\/SAQR08112026\.docx"/);
});

test('the illustrated cover uses the exact prior artwork outside the numbered pages', () => {
  const base = 'web/src/ai-project/assets/';
  const reader = read(base+'master-2026-11-08-architecture/proposal.html').toString();
  const [, cover] = reader.match(/<template id="proposal-cover-source">([\s\S]*?)<\/template>/);
  const [, coverPath] = cover.match(/<img src="\.\.\/([^"]+)"/);
  const prior = JSON.parse(read(base+'publication-v3.1-r3/COVER_RENDER.json')).covers.proposal;
  assert.equal(base+coverPath, prior.source);
  assert.equal(createHash('sha256').update(read(prior.source)).digest('hex'), prior.source_sha256);
  assert.match(cover, /class="sheet cover" id="proposal-cover"/);
  assert.doesNotMatch(cover, /class="folio"/);
});

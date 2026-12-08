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

test('the approved reader retains the proposal body and puts the existing map inside Section 4', () => {
  const base = 'web/src/ai-project/assets/';
  const previous = read(base+'master-2026-11-08-architecture/proposal.html').toString();
  const edition = base+'master-2026-11-09-reader/';
  const current = read(edition+'proposal.html').toString();
  const body = html => html.slice(html.indexOf('<section id="executive-summary">'), html.indexOf('<section id="architecture-map"'));
  const diagram = html => html.slice(html.indexOf('<div class="saqr-map">'), html.indexOf('</template>',html.indexOf('<div class="saqr-map">')));
  const pages = html => JSON.parse(html.match(/<script id="page-plan" type="application\/json">([\s\S]*?)<\/script>/)[1]);
  assert.equal(body(current), body(previous));
  assert.equal(diagram(current), diagram(previous));
  assert.doesNotMatch(current, /id="word-cover"/);
  assert.match(current, /href="\.\.\/master-2026-11-08\/SAQR08112026\.docx"/);
  assert.match(current, /class="architecture-title">4\. System Architecture <span>Execution map/);
  assert.match(current, /<img src="cover\.svg"/);
  const plan = pages(current);
  const original = pages(previous);
  assert.equal(plan.length, original.length-1);
  const summary = plan[0].parts;
  assert.ok([summary[0],...summary[1].columns.flat()].every(part=>part.section==='executive-summary'));
  assert.deepEqual([...summary[0].blocks,...summary[1].columns.flat().flatMap(part=>part.blocks)],[0,1,2,3,4,5,6]);
  const mapIndex=plan.findIndex(page=>page.parts[0].section==='architecture-map');
  assert.equal(plan[mapIndex-1].parts[0].section,'system-architecture');
  assert.equal(plan[mapIndex+1].parts[0].section,'system-architecture-model');
  assert.deepEqual(plan.slice(1).filter((_,index)=>index+1!==mapIndex),original.slice(2,-1));

  const oldCover = read(base+'proposal-artwork/reference-v2.9/cover-v2.9.svg').toString();
  assert.equal(read(edition+'cover.svg').toString(),oldCover
    .replace('>Prof. Artem<','>Prof. Artem Shelmanov<')
    .replace('>Prof. Manzoor<','>Prof. Manzoor Khan<'));
});

test('the editorial proposal keeps the numbered contents and research pages in sync', () => {
  const base = 'web/src/ai-project/';
  const route = 'master-2026-11-09-editorial/proposal.html';
  const proposal = read(base+'assets/'+route).toString();
  const prior = read(base+'assets/master-2026-11-09-reader/proposal.html').toString();

  const [, pagePlan] = proposal.match(/<script id="page-plan" type="application\/json">([\s\S]*?)<\/script>/);
  const plan = JSON.parse(pagePlan);
  assert.equal(plan.length, 13);
  assert.deepEqual(plan[0].parts.map(part=>part.section), ['author-note','proposal-contents']);
  assert.equal(plan[0].title, 'Opening note and contents');
  assert.match(proposal, /<div class="author-quote-label">Opening note<\/div>/);

  const roles = proposal.match(/<section id="product-scope">([\s\S]*?)<\/section>/)[1];
  assert.equal([...roles.matchAll(/<strong>Supplier Intelligence<\/strong>/g)].length, 1);
  assert.match(roles, /<td rowspan="2"><strong>Supplier Intelligence<\/strong><\/td><td><strong>2\. Research<\/strong>[\s\S]*?<\/tr><tr><td><strong>3\. Qualification<\/strong>/);

  const contents = proposal.match(/<section id="proposal-contents">([\s\S]*?)<\/section>/)[1];
  const pages = [...contents.matchAll(/href="#page-(\d+)"/g)].map(match=>Number(match[1]));
  assert.deepEqual(pages, [2,3,4,5,8,9,10,11,12,13]);
  assert.equal(plan[5].parts[0].section, 'architecture-map');
  assert.match(JSON.stringify(plan[8]), /academic-research-nlp.+academic-research-production/);
  const map = html => html.match(/<div class="saqr-map">[\s\S]*?<\/template>/)[0];
  assert.equal(map(proposal), map(prior));
  assert.match(proposal, /<\/template>\s*<main[^>]*><\/main>\s*<details class="proposal-source-notes">/);
});

test('the approved reader keeps delivery and conclusion on the same closing page', () => {
  const base = 'web/src/ai-project/';
  const route = 'fall-2026-approved-reader/proposal.html';
  const proposal = read(base+'assets/'+route).toString();
  const finalRoute = 'fall-2026-final-reader/proposal.html';
  const currentRoute = 'fall-2026-v0.10-architecture-r1-reader/proposal.html';
  const loadedRoute='fall-2026-v0.12-cover-r1-reader/proposal.html';
  assert.ok(read(base+'assignment-view.js').toString().includes(loadedRoute));
  assert.ok(read(base+'project-presentation.js').toString().includes('/assets/'+loadedRoute));
  const current = read(base+'assets/'+currentRoute).toString();
  assert.equal([...current.matchAll(/<article class="sheet\b/g)].length, 26);
  // Revised diagram labels retain declared canonical provenance, not a false
  // claim that the new label is verbatim adopted manuscript text.
  assert.equal(new Set([...current.matchAll(/data-(?:source-id|original-source-id)="([^"]+)"/g)].map(match => match[1])).size, 483);
  assert.match(current, /id="proposal-cover"/);
  assert.match(current, /class="preview-index"/);
  assert.doesNotMatch(current, /ADOPTED SOURCE \/ DESIGN REVIEW/);
  const final = read(base+'assets/'+finalRoute).toString();
  assert.equal([...final.matchAll(/<article class="sheet\b/g)].length, 19);
  assert.match(final, /id="annex-7"/);
  assert.match(final, /R6 Scholar/);
  assert.doesNotMatch(final, /127\.0\.0\.1:4363/);
  assert.equal([...proposal.matchAll(/<article class="sheet\b/g)].length, 12);
  const closingPage = proposal.match(/<article [^>]*id="page-11"[\s\S]*?<\/article>/)[0];
  assert.match(closingPage, /id="budget-delivery"[\s\S]*id="delivery-priorities"[\s\S]*id="conclusion"/);
  assert.match(closingPage, /11 <span class="edition">\/ 11<\/span>/);
  assert.match(proposal, /href="#conclusion"><span class="contents-section">10<\/span>[\s\S]*?<span class="sr-only">Page <\/span>11<\/span>/);
});

test('Architecture r1 changes only approved page 8 while preserving the archived reader and deep links',()=>{
  const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
  const archive='web/src/ai-project/assets/fall-2026-v0.10-reader/proposal.html';
  const next='web/src/ai-project/assets/fall-2026-v0.10-architecture-r1-reader/proposal.html';
  const previous=read(archive).toString(),current=read(next).toString();
  assert.equal(digest(read(archive)),'ee8cff0dcb3634861d4f6c2030a461b8888ceb9280c4b6361a9f0391b944ba6b');
  const page=(body,id)=>{const at=body.indexOf(`id="${id}"`),start=body.lastIndexOf('<article',at),end=body.indexOf('<article class="sheet',at);return body.slice(start,end<0?body.indexOf('</main>',at):end);};
  const rebase=body=>body.replaceAll('../fall-2026-v0.10-reader/assets/','assets/');
  for(let n=1;n<=26;n++){
    const id=n===1?'proposal-cover':'v010-page-'+String(n).padStart(2,'0');
    if(n!==8)assert.equal(rebase(page(current,id)),page(previous,id),'Unchanged page '+n);
  }
  const revised=page(current,'v010-page-08');
  const approved=rebase(revised).replace(/(data-original-source-id="b\d+") id="source-b\d+"/g,'$1');
  assert.equal(digest(approved),'e9838a49623fff66a45b7674da2ef92a34d94b5524281c4d920488e1b40dc5fd');
  for(const id of [...page(previous,'v010-page-08').matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]))assert.ok(current.includes(`id="${id}"`),id);
  assert.equal([...revised.matchAll(/<svg\b/g)].length,53);
  assert.match(current,/Archived v0\.10 PDF/);
  assert.match(current,/Architecture r1 source and export record/);
  const authority=current.split('id="publication-source-notes"')[1];
  assert.match(authority,/fall-2026-architecture-r1\/APPROVAL\.json/);
  assert.match(authority,/original v0\.10 publication record/);
  assert.doesNotMatch(authority,/href="[^"]*fall-2026-successor-v0\.10\/EXPORT\.json"/);
  assert.doesNotMatch(authority,/publication record<\/a> and its actual receipt govern this reader/);
});

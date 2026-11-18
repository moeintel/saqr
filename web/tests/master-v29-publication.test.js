import {beforePrototype,beforeNovemberRecovery} from './helpers/historical-files.js';
import test from 'node:test';
import {beforeFallCourseMap} from './helpers/historical-files.js';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const root=new URL('../../',import.meta.url);
const read=n=>readFileSync(new URL(n,root),'utf8');
const json=n=>JSON.parse(read(n));
const hash=n=>createHash('sha256').update(readFileSync(new URL(n,root))).digest('hex');
const governance='docs/governance/reference-v2.9/';
const lock=json(governance+'SOURCE_LOCK.json');
const reader=json(lock.readerProjection.path);
test('v2.9 publishes approved wording with only declared label and figure expansion',()=>{
 let expected=read(governance+'APPROVED.md').replace('Project proposal · Master v2.9 · Editorial draft for approval','Project proposal · Master v2.9 · 26 October 2026').replace('This draft restructures the approved v2.8 proposal.','This approved revision restructures the preserved v2.8 proposal.');
 for(const f of json(governance+'ARTWORK.json'))expected=expected.replace('{{figure:'+f.key+'}}',`<figure id="fig-${f.number}"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/${f.key}.svg" alt="${f.caption}"><figcaption>Figure ${f.number}. ${f.caption}</figcaption></figure>`);
 assert.equal(read(lock.canonicalPath),expected);
 assert.equal(hash(lock.canonicalPath),lock.canonicalSha256);
 assert.equal(hash(lock.approvedReview.path),lock.approvedReview.sha256);
 assert.equal(hash(lock.readerProjection.path),lock.readerProjection.sha256);
 for(const [n,h] of Object.entries(lock.design))assert.equal(hash(n),h,n);
});
test('v2.9 preserves all older sources, locks, exports, course choices and NLP protocol',()=>{
 for(const [n,h] of Object.entries(json(governance+'PROTECTED.json'))){
  const digest=createHash('sha256').update(n==='course-map.html'?beforeFallCourseMap():beforeNovemberRecovery(new URL(n,root))).digest('hex');
  assert.equal(digest,h,n);
 }
 const map=json('docs/course-map/2026-10-24/map.json');assert.equal(map.rows.length,98);
 const topics=new Set([...reader.pages.join('').matchAll(/project=course-map(?:&amp;|&)course=(?:nlp|production)(?:&amp;|&)topic=([^"&]+)/g)].map(m=>m[1]));
 assert.equal(topics.size,26);for(const id of topics)assert.ok(map.rows.some(r=>r.id===id),id);
});
test('native v2.9 uses the frozen 50-page edition, including all diagrams and internal destinations',()=>{
 const context={window:{},URL};for(const n of ['project-data.js','project-presentation.js'])vm.runInNewContext(n==='project-data.js'?beforePrototype('web/src/ai-project/'+n).toString():read('web/src/ai-project/'+n),context);
 const idea=context.window.MAAI_PROJECTS.ideas.find(i=>i.slug==='harness-executive-control'&&i.collection==='current');
 assert.deepEqual(JSON.parse(JSON.stringify(idea.completeProposal.pages)),reader.pages);
 assert.equal(reader.pages.length,50);assert.equal(reader.sections.length,10);assert.equal(reader.technicalNotes.length,10);
 const html=reader.pages.join('');assert.equal((html.match(/<figure /g)||[]).length,12);
 for(const entry of reader.contents){assert.ok(reader.pages[entry.page-1].includes('id="'+entry.id+'"'));assert.ok(html.includes('data-proposal-jump="'+entry.number+'"'));}
 for(const [,id] of html.matchAll(/data-publication-anchor="([^"]+)"/g))assert.ok(html.includes('id="'+id+'"'),id);
 assert.doesNotMatch(html,/Draft for approval|Editorial draft|127\.0\.0\.1:6198/);
 assert.match(html,/cover-v2\.9\.svg/);
 const workspace=read('web/src/ai-project/project-workspace.js');assert.match(workspace,/data-fixed-publication/);
 assert.match(read('web/src/ai-project/project-body.js'),/if\(root\.querySelector\('\[data-fixed-publication\]'\)\)return/);
});
test('v2.9 export matches the locked source, A4 geometry and every reviewed page',()=>{
 const record=json('docs/exports/reference-v2.9/EXPORT.json'),checks=json(record.page_checks);
 assert.equal(record.pdf_sha256,hash(record.pdf));assert.equal(record.canonical_sha256,lock.canonicalSha256);
 assert.equal(record.pages,50);assert.deepEqual(record.paper_mm,[210,297]);assert.equal(record.substantive_wording_changes_after_approval,0);
 assert.equal(checks.checks.length,50);assert.equal(checks.course_topics,26);assert.equal(checks.all_expected_urls_preserved,true);
 for(const page of checks.checks){assert.equal(page.a4,true);assert.equal(page.ordered_text_blocks_complete,true);assert.equal(page.body_pixels_match_reviewed_export,true);assert.deepEqual(page.out_of_bounds,[]);}
 const publisher=json('backend/src/saqr/api/documentation-files.json');const alias='web/src/ai-project/proposal-pdfs/reference-v2.9/'+record.pdf.split('/').at(-1);
 assert.equal(publisher[alias],record.pdf);assert.equal(hash(alias),record.pdf_sha256);
});
test('editable v2.9 UI preserves every page body while refining cover and running headers',()=>{
 const context={window:{},URL};for(const n of ['project-data.js','project-presentation.js'])vm.runInNewContext(n==='project-data.js'?beforePrototype('web/src/ai-project/'+n).toString():read('web/src/ai-project/'+n),context);
 const idea=context.window.MAAI_PROJECTS.ideas.find(i=>i.slug==='harness-executive-control'&&i.collection==='current');
 const before=JSON.stringify(idea.completeProposal);
 const html=context.window.MAAI_PROJECT_PRESENTATION.completeProposal(idea,{inlineDocument:true});
 assert.equal(JSON.stringify(idea.completeProposal),before);
 assert.match(html,/cover-v2\.9-ui\.svg/);
 assert.doesNotMatch(html,/AI in Production · Prof\. Manzoor<br\/>One product, two phases/);
 assert.match(html,/Evidence cutoff: 24 October 2026\./);
 assert.equal((html.match(/class="publication-page-frame"/g)||[]).length,50);
 assert.equal((html.match(/class="publication-running-brand"/g)||[]).length,50);
 assert.doesNotMatch(html,/SAQR \/ Project proposal/);
 for(const page of reader.pages.slice(2))assert.ok(html.includes(page.replace('<span>SAQR / Project proposal</span>','<span class="publication-running-brand"><img src="/src/assets/saqr-detailed-relief-ring-free.png" alt="" aria-hidden="true">Saqr</span>')));
 for(const entry of reader.contents)assert.ok(html.includes(`data-proposal-jump="${entry.number}" href="#${entry.id}"`));
 const cover=read('web/src/ai-project/assets/proposal-artwork/reference-v2.9/cover-v2.9-ui.svg');
 assert.match(cover,/>Professor Artem Shelmanov</);assert.match(cover,/>Professor Manzoor Khan</);
 assert.match(cover,/id="project-title-1"[^>]+filter="url\(#saqr-wordmark-depth\)"/);
 assert.match(cover,/font-variation-settings:'wght' 500/);
 assert.match(cover,/id="project-title-1"[^>]*>Saqr</);
 const embedded=cover.match(/font-family:'CoverWordmark';src:url\(data:[^,]+,([^\)]+)/)[1];
 assert.equal(createHash('sha256').update(Buffer.from(embedded,'base64')).digest('hex'),hash('web/src/assets/fonts/Cinzel-Variable.ttf'));
 const contents=context.window.MAAI_PROJECT_PRESENTATION.proposalContents(idea);
 assert.equal((contents.match(/data-proposal-supplement/g)||[]).length,11);
 for(const entry of reader.contents)assert.ok(contents.includes(`href="#${entry.id}" data-proposal-jump="${entry.number}"`));
});

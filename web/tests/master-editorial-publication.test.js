import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import {beforeNovemberRecovery} from './helpers/historical-files.js';
import test from 'node:test';
import {beforeFallCourseMap} from './helpers/historical-files.js';
import assert from 'node:assert/strict';
const readFileSync=beforeNovemberRecovery;
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const root=new URL('../../',import.meta.url);
const read=n=>readFileSync(new URL(n,root),'utf8');
const json=n=>JSON.parse(read(n));
const hash=s=>createHash('sha256').update(s).digest('hex');
const gov='docs/governance/implementation/master-editorial-v2.8-2026-10-25/';
const lock=json('docs/governance/reference-v2.8/SOURCE_LOCK.json');

test('published v2.8 preserves the exact approved adaa8c76 wording, with only publication metadata normalized',()=>{
 const patch=read(gov+'APPROVED.patch'),approved=read(gov+'APPROVED.md'),published=read(lock.canonicalPath);
 assert.equal(hash(patch),'adaa8c769ca57cff9a31ab9d88bf103ff26d98faa6f250871c663bc4ca91948e');
 assert.equal(hash(approved),'f718fe3e32abdb64788029fe0312c465e86a1fa97c9ee388a57ccd99f14d817e');
 // Independently replay the reviewed unified diff against its locked predecessor.
 const before=read(lock.previousReference.path).split('\n');
 const output=[];let cursor=0;
 for(const line of patch.split('\n').slice(2)){
  const hunk=line.match(/^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@/);
  if(hunk){const start=Number(hunk[1])-1;output.push(...before.slice(cursor,start));cursor=start;continue;}
  if(line.startsWith(' ')){assert.equal(before[cursor++],line.slice(1));output.push(line.slice(1));}
  else if(line.startsWith('-'))assert.equal(before[cursor++],line.slice(1));
  else if(line.startsWith('+'))output.push(line.slice(1));
 }
 output.push(...before.slice(cursor));assert.equal(output.join('\n'),approved);
 const body=s=>s.slice(s.indexOf('## 1.'));
 assert.equal(body(published),body(approved));assert.equal(hash(body(published)),lock.approvedBodySha256);
 assert.equal(hash(published),lock.canonicalSha256);
 assert.equal(published,approved.replace('# Saqr Master Proposal — proposed editorial revision','# Saqr Master Proposal').replace('**Review status:** Editorial draft for Abu Jafar’s approval, based on Master v2.7 (24 October 2026). The approved source and lock remain unchanged. Submission, faculty acceptance and live release are unconfirmed.','**Reference version:** 2.8 · 25 October 2026.\n\n**Approval status:** Editorial revision approved by Abu Jafar in patch adaa8c76. Master v2.7 and all earlier sources and locks remain unchanged. Submission, faculty acceptance and live release are unconfirmed.').replace('This draft grants no operational or spending authority.','This revision grants no operational or spending authority.'));
});

test('v2.8 protected evidence and academic sources remain byte-exact; current checklist labels have separate tests',()=>{
 for(const [name,digest] of Object.entries(json(gov+'PROTECTED.json'))){
  const bytes=name==='course-map.html'?beforeFallCourseMap():name==='docs/assessments/applied_nlp/requirements-checklist.md'?historicalSnapshot('readBeforeCourseAudit')(new URL(name,root)):readFileSync(new URL(name,root));assert.equal(hash(bytes),digest,name);
 }
 assert.equal(json('docs/course-map/2026-10-24/map.json').rows.length,98);
});

test('every approved course link resolves to the correct preserved course topic',()=>{
 const source=read(lock.canonicalPath),map=json('docs/course-map/2026-10-24/map.json');
 const links=[...source.matchAll(/\]\((\/src\/ai-project\/index\.html#view=projects&project=course-map&course=(nlp|production)&topic=([^)]+))\)/g)];
 assert.equal(links.length,29);assert.equal(new Set(links.map(m=>m[3])).size,26);
 for(const [,url,course,id] of links){assert.ok(map.rows.some(row=>row.id===id),url);assert.equal(course,id.startsWith('N')?'nlp':'production',url);}
});

test('preserved v3.1 Markdown and projections agree while the final PDF owns the download',()=>{
 const currentLock=json("docs/governance/reference-v3.1/SOURCE_LOCK.json");
 const reader=json(currentLock.readerProjection.path),context={window:{}};
 vm.runInNewContext(read('web/src/ai-project/project-data.js'),context);
 const idea=context.window.MAAI_PROJECTS.ideas.find(i=>i.slug==='harness-executive-control'&&i.collection==='current');
 const predecessor={window:{}};vm.runInNewContext(read(gov+'before/web/src/ai-project/project-data.js'),predecessor);
 const unchanged=c=>{const x=JSON.parse(JSON.stringify(c));delete x.updated;delete x.links[0].label;delete x.links[0].href;delete x.links[0].note;delete x.workstreams[1].ask;delete x.workstreams[1].status;const idea=x.ideas.find(i=>i.slug==='harness-executive-control'&&i.collection==='current');delete idea.completeProposal;delete idea.accStudy;delete idea.name;delete idea.title;delete idea.question;delete idea.thesis;delete idea.research.title;delete idea.academicReference;delete idea.courses.production.question;delete idea.courses.production.build;return x;};
 assert.deepEqual(unchanged(context.window.MAAI_PROJECTS),unchanged(predecessor.window.MAAI_PROJECTS),'unrelated catalogue records, choices and link targets remain exact');
 assert.equal(idea.completeProposal.referenceVersion,'3.1');assert.equal(reader.version,'3.1');
 assert.equal(idea.completeProposal.sourceMarkdown,read(currentLock.canonicalPath));
 assert.equal(read('web'+idea.completeProposal.source),read(currentLock.canonicalPath));
 assert.equal(hash(read(currentLock.readerProjection.path)),currentLock.readerProjection.sha256);
 assert.deepEqual(JSON.parse(JSON.stringify(idea.completeProposal.sections)),reader.sections);
 assert.equal(idea.completeProposal.sections.length,10);assert.equal(idea.completeProposal.technicalNotes.length,10);
 assert.match(idea.completeProposal.exportStatus,/Approved v3\.1 proposal/);
 const workspace=read('web/src/ai-project/project-workspace.js');
 assert.match(workspace,/Download Fall 2026 Final Proposal · 19 A4 pages/);
 assert.match(workspace,/\/api\/documentation\/docs\/reference\/fall-2026\/saqr-fall-2026-final\.pdf/);
 assert.equal(json('backend/src/saqr/api/documentation-files.json')[currentLock.canonicalPath],currentLock.canonicalPath);
});


test('approved 33-page v2.8 export binds the current source and cover without replacing earlier editions',()=>{
 const record=json('docs/exports/reference-v2.8/EXPORT.json');
 assert.equal(record.pages,33);assert.deepEqual(record.paper_mm,[210,297]);
 assert.equal(hash(read(record.canonical)),record.canonical_sha256);
 assert.equal(hash(readFileSync(new URL(record.pdf,root))),record.pdf_sha256);
 assert.equal(hash(read(record.latest_cover)),record.latest_cover_sha256);
 assert.equal(record.source_wording_changes,0);assert.equal(record.course_map_links_preserved,29);
 const publisher=json('backend/src/saqr/api/documentation-files.json');
 const alias='web/src/ai-project/proposal-pdfs/reference-v2.8/'+record.pdf.split('/').pop();
 assert.equal(publisher[alias],record.pdf);assert.equal(hash(readFileSync(new URL(alias,root))),record.pdf_sha256);
 assert.equal(publisher[record.pdf],record.pdf);
 const previous=json('docs/exports/reference-v2.7/EXPORT.json');
 assert.equal(hash(readFileSync(new URL(previous.pdf,root))),previous.pdf_sha256);
 assert.equal(record.source_lock_unchanged,true);
});

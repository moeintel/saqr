import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const read=p=>readFileSync(new URL('../../'+p,import.meta.url),'utf8');
const sha=s=>createHash('sha256').update(s).digest('hex');
const record=JSON.parse(read('docs/exports/fall-2026-v0.12/READER.json'));
const source=read(record.wording_source.path),page=read(record.native_reader.path);
const decode=s=>s.replace(/&#x([\da-f]+);/gi,(_,n)=>String.fromCodePoint(parseInt(n,16))).replace(/&#(\d+);/g,(_,n)=>String.fromCodePoint(Number(n))).replaceAll('&nbsp;',' ').replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&quot;','"').replaceAll('&amp;','&');
const norm=s=>s.replaceAll(' | ',' ').replaceAll('’',"'").replace(/[–−]/g,'-').replace(/\s+/g,'').toLowerCase();
test('the clean reader contains every current paragraph in19 A4 pages without status furniture',()=>{
 assert.equal(sha(source),record.wording_source.sha256);assert.equal(sha(page),record.native_reader.sha256);
 assert.deepEqual(record.source_blocks.map(x=>x.text),source.trim().split('\n\n').slice(1));
 assert.equal((page.match(/<article\b[^>]*class="sheet(?: |")/g)||[]).length,19);
 assert.match(page,/data-reader-mode="a4"/);
 assert.doesNotMatch(page,/proposal-flow-sheet|proposal-reading-state|current-software-status|proposal-source-notes|PUBLISHED CHECKLIST|Reading this proposal|Dubai event photography/);
 const rendered=norm(decode(page.replace(/<[^>]*>/g,' ')));
 for(const row of record.source_blocks){assert.equal(sha(row.text),row.sha256);assert.ok(rendered.includes(norm(row.text)),row.id+' missing or changed');}
 assert.equal(record.native_reader.proposal_pages,12);assert.equal(record.native_reader.annexes,7);assert.equal(record.pdf_generated,false);
});
test('A4 restoration preserves the exact study methods, acceptance targets and budget',()=>{
 const old=read('docs/reference/fall-2026-successor-v0.11/proposal.txt');
 const sections=[['Applied NLP methods','6.1 A. Applied NLP | MAAI7601','NLP study readiness','6.2 B. AI in Production | MAAI7501'],['Production methods','6.2 B. AI in Production | MAAI7501','Production study readiness','7. Success Measures and Current Evidence'],['Targets','7. Success Measures and Current Evidence','7.1 Evidence already available','7.1 Evidence already available'],['Budget and delivery plan','9. Financial Feasibility and Delivery Plan','10. Conclusion','10. Conclusion']];
 for(const [name,start,oldEnd,newEnd] of sections){const a=old.slice(old.indexOf(start),old.indexOf(oldEnd,old.indexOf(start))),b=source.slice(source.indexOf(start),source.indexOf(newEnd,source.indexOf(start)));assert.equal(b,a,name);assert.equal(sha(b),record.preserved_methods.find(x=>x.section===name).sha256);}
});
test('the previous flow source and every retained architecture figure remain exact',()=>{
 const prior=JSON.parse(read('docs/exports/fall-2026-v0.11/READER.json'));
 assert.equal(sha(read(prior.wording_source.path)),prior.wording_source.sha256);const old=read(prior.native_reader.path);assert.equal(sha(old),prior.native_reader.sha256);
 const at=old.lastIndexOf('<section',old.indexOf('id="architecture-map"'));const tokens=/<\/?section\b[^>]*>/g;tokens.lastIndex=at;let depth=0,end;
 for(let m;(m=tokens.exec(old));){depth+=m[0].startsWith('</')?-1:1;if(depth===0){end=tokens.lastIndex;break;}}
 const architecture=old.slice(at,end);assert.equal(sha(architecture),record.architecture.figure_sha256);assert.ok(page.includes(architecture));
 const figures=old.match(/<figure\b[\s\S]*?<\/figure>/g);assert.equal(figures.length,6);
 for(const [i,figure]of figures.entries()){assert.ok(page.includes(figure));assert.equal(sha(figure),record.retained_annex_figures[i].sha256);}
});

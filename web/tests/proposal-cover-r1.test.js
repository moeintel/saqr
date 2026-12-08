import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

const root=new URL('../../',import.meta.url),read=p=>readFileSync(new URL(p,root),'utf8');
const hash=s=>createHash('sha256').update(s).digest('hex');
const record=JSON.parse(read('docs/exports/fall-2026-v0.12-cover-r1/READER.json'));
const before=read('web/src/ai-project/assets/fall-2026-v0.12-reader/proposal.html');
const after=read(record.native_reader.path),cover=read(record.cover.path);
test('the cover successor preserves all 18 non-cover pages and the exact canonical source',()=>{
  const sheets=s=>s.match(/<article\b(?=[^>]*class="sheet(?:\s|"))[\s\S]*?<\/article>/g);
  assert.equal(sheets(before).length,19);assert.equal(sheets(after).length,19);
  assert.deepEqual(sheets(after).slice(1),sheets(before).slice(1));
  assert.equal(hash(read(record.wording_source.path)),record.wording_source.sha256);
  assert.equal(hash(after),record.native_reader.sha256);assert.equal(hash(cover),record.cover.sha256);
  assert.equal(hash(read(record.inherited_source_blocks.record)),record.inherited_source_blocks.sha256);
  assert.equal(record.inherited_source_blocks.count,343);assert.equal(record.native_reader.pages,19);
  assert.equal(hash(read(record.cover.previous_cover)),record.cover.previous_sha256);
  assert.equal(hash(read(record.cover.recovered_paragraph_source)),record.cover.recovered_source_sha256);
});
test('the recovered mission has only the buyer-mandate addition and full faculty names fit without reducing type',()=>{
  assert.equal(record.cover.proposed_paragraph,record.cover.recovered_paragraph.replace('autonomously,','autonomously within the buyer’s mandate,'));
  assert.deepEqual(record.cover.full_names,['Prof. Artem Shelmanov','Prof. Manzoor Ahmed Khan']);
  for(const name of record.cover.full_names)assert.ok(cover.includes(name));
  for(const id of ['cover-product-title-1','cover-product-title-2',...Array.from({length:8},(_,i)=>'cover-mission-line-'+(i+1))]){
    const text=cover.match(new RegExp('<(?:[A-Za-z_][\\w.-]*:)?text\\b[^>]*id="'+id+'"[^>]*>'))[0];assert.match(text,/x="59"/);
  }
  for(const id of ['professor-artem-full-name','professor-manzoor-full-name']){
    const text=cover.match(new RegExp('<(?:[A-Za-z_][\\w.-]*:)?text\\b[^>]*id="'+id+'"[^>]*>'))[0];assert.match(text,/font-size="17"/);
  }
  const oldCover=read(record.cover.previous_cover);
  const imageData=s=>[...s.matchAll(/(?:href|xlink:href)="(data:image[^\"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(imageData(cover),imageData(oldCover));
  assert.equal(record.normal_restart_required,false);assert.equal(record.pdf_generated,false);
});

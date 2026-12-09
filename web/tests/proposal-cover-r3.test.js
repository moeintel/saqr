import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const root=new URL('../../',import.meta.url);
const bytes=p=>readFileSync(new URL(p,root));
const read=p=>bytes(p).toString();
const sha=p=>createHash('sha256').update(bytes(p)).digest('hex');
const record=JSON.parse(read('docs/exports/fall-2026-v0.12-cover-r3/READER.json'));
test('approved Cover r3 preserves every other A4 page and all artwork payloads',()=>{
  const articles=s=>s.match(/<article\b(?=[^>]*class="sheet(?:\s|"))[\s\S]*?<\/article>/g);
  const previous=JSON.parse(read(record.predecessor.record));
  const before=articles(read(previous.native_reader.path)),after=articles(read(record.native_reader.path));
  assert.equal(after.length,19);assert.deepEqual(after,before);
  assert.equal(record.non_cover_pages.length,18);assert.ok(record.non_cover_pages.every(p=>p.exact));
  const payloads=s=>[...s.matchAll(/data:(?:image|font)[^"']+/g)].map(m=>m[0]);
  assert.deepEqual(payloads(read(record.cover.path)),payloads(read(previous.cover.path)));
  for(const entry of [record.native_reader,record.cover,record.stylesheet,record.wording_source])assert.equal(sha(entry.path),entry.sha256);
  assert.equal(sha(record.predecessor.record),record.predecessor.record_sha256);
  assert.equal(record.pdf_generated,false);assert.equal(record.normal_restart_required,false);
});
test('the cover has only the approved burgundy paragraph and every current reader opens it',()=>{
  const svg=read(record.cover.path);
  assert.doesNotMatch(svg,/id="cover-(?:product-title|research-subtitle)-/);
  const lines=[...svg.matchAll(/<ns0:text\b([^>]*id="cover-mission-line-[1-4]"[^>]*)>([^<]*)<\/ns0:text>/g)];
  assert.equal(lines.length,4);
  for(const [i,line] of lines.entries()){
    assert.match(line[1],/x="59"/);assert.match(line[1],/font-size="25"/);assert.match(line[1],/fill="#742d3e"/);
    assert.match(line[1],new RegExp('y="'+(772+i*39)+'"'));
  }
  assert.equal(lines.map(m=>m[2]).join(' '),record.cover.proposed_paragraph);
  for(const name of ['Mohammad Abu Jafar','Prof. Artem Shelmanov','Prof. Manzoor Ahmed Khan'])assert.ok(svg.includes('>'+name+'<'));
  for(const p of ['web/src/ai-project/assignment-view.js','web/src/ai-project/project-presentation.js','web/src/ai-project/project-workspace.js'])assert.match(read(p),/fall-2026-v0\.12-cover-r3-reader/);
  const metadata=JSON.parse(read(record.static_metadata));assert.equal(metadata.canonical_record_sha256,sha(metadata.canonical_record));assert.equal(metadata.cover_sha256,sha(record.cover.path));
});

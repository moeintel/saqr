import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const root=new URL('../../',import.meta.url),read=p=>readFileSync(new URL(p,root));
const hash=p=>createHash('sha256').update(read(p)).digest('hex');
test('the current proposal PDF matches its exact approved reader and preserves the previous download',()=>{
  const record=JSON.parse(read('docs/exports/fall-2026-v0.12-cover-r3/EXPORT.json'));
  assert.equal(record.pdf.pages,19);assert.equal(record.pdf.format,'A4');
  for(const source of [record.pdf,record.reader_record,record.native_reader,record.cover,record.previous_download])assert.equal(hash(source.path),source.sha256);
  assert.equal(read(record.pdf.path).subarray(0,5).toString(),'%PDF-');
  assert.equal(record.rendering.page_checks.length,19);assert.ok(record.rendering.page_checks.every(p=>p.exact_browser_pixels_embedded));
  assert.ok(record.rendering.selectable_source_words>6000);assert.equal(record.rendering.links_preserved,27);
  assert.equal(record.normal_restart_required,false);assert.equal(record.canonical_manuscript_changed,false);assert.equal(record.master_ledger_changed,false);
});

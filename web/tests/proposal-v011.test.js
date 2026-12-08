import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const read=p=>readFileSync(new URL('../../'+p,import.meta.url),'utf8'),sha=s=>createHash('sha256').update(s).digest('hex');
const record=JSON.parse(read('docs/exports/fall-2026-v0.11/READER.json'));
const html=read(record.native_reader.path),source=read(record.wording_source.path);
const decode=s=>s.replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&#x27;',"'").replaceAll('&quot;','"').replaceAll('&amp;','&');
test('the new flow reader projects every approved paragraph once without changing its wording',()=>{
 assert.equal(sha(html),record.native_reader.sha256);assert.equal(sha(source),record.wording_source.sha256);
 assert.deepEqual(record.source_blocks.map(row=>row.text),source.trim().split('\n\n').slice(1));
 const blocks=[...html.matchAll(/<(h[23]|p|tr) id="(v011-block-\d+)" data-source-block="\d+">([\s\S]*?)<\/\1>/g)];
 const plain=record.source_blocks.filter(row=>!row.original_figure_source_id);assert.equal(blocks.length,plain.length);assert.equal(new Set(blocks.map(row=>row[2])).size,blocks.length);
 for(const [index,match]of blocks.entries()){
  const text=match[1]==='tr'?[...match[3].matchAll(/<t[hd](?: [^>]*)?>([\s\S]*?)<\/t[hd]>/g)].map(m=>decode(m[1])).join(' | '):decode(match[3]);
  assert.equal(text,plain[index].text,match[2]);assert.equal(sha(text),plain[index].sha256);
 }
 for(const row of record.source_blocks.filter(row=>row.original_figure_source_id)){
  const pattern=new RegExp('<saqr-source[^>]*data-source-id="'+row.original_figure_source_id+'"[^>]*>([\\s\\S]*?)<\\/saqr-source>','g');
  const text=[...html.matchAll(pattern)].map(match=>decode(match[1])).join('');assert.equal(text,row.text,row.id);assert.equal(sha(text),row.sha256);
 }
 assert.equal(record.retained_annex_figures.length,6);
 const prior=read(record.architecture.source_reader);
 for(const figure of record.retained_annex_figures){const id=figure.blocks[0].original_source_id,at=prior.indexOf('data-source-id="'+id+'"'),start=prior.lastIndexOf('<figure',at),end=prior.indexOf('</figure>',at)+9,markup=prior.slice(start,end);assert.equal(sha(markup),figure.markup_sha256);assert.ok(html.includes(markup));}
 assert.equal((html.match(/class="proposal-flow-heading"/g)||[]).length,17);
 assert.match(html,/<td rowspan="2">Supplier Intelligence<\/td>/);
 assert.match(html,/data-reader-mode="flow"/);assert.equal(record.pdf_generated,false);
});
test('approved architecture markup and predecessor source remain exact and explicitly separate',()=>{
 const prior=read(record.architecture.source_reader);assert.equal(sha(prior),record.architecture.source_sha256);
 const target=html.indexOf('id="architecture-map"'),at=html.lastIndexOf('<section',target);assert.ok(target>=0&&at>=0);
 const end=html.indexOf('</section></div></div></div>',at);assert.ok(end>at);
 const figure=html.slice(at,end+'</section>'.length);assert.equal(sha(figure),record.architecture.figure_sha256);assert.ok(prior.includes(figure));
 const lock=JSON.parse(read('docs/governance/fall-2026-successor-v0.11/SOURCE_LOCK.json'));
 assert.equal(sha(read('docs/reference/fall-2026-successor-v0.10/proposal.txt')),lock.predecessorSourceSha256);
 assert.equal(lock.current_pdf,null);assert.match(html,/Previous approved PDF/);
});

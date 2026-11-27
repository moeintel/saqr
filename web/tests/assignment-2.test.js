import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';

const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root),'utf8');
const digest=value=>createHash('sha256').update(value).digest('hex');
const assets='web/src/ai-project/assets/assignment-2/';

test('Assignment 2 direct entry selects its own native panel without a Master download',()=>{
  const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('web/src/ai-project/'+name),context);
  const workspace=context.window.MAAI_PROJECT_WORKSPACE;
  assert.equal(workspace.sectionId('assignment-2'),'assignment-2');
  const html=workspace.render({section:'assignment-2'});
  assert.match(html,/id="sourcing-tab-assignment-2"[^>]*aria-selected="true"/);
  assert.match(html,/id="sourcing-panel-assignment-2"[^>]*data-sourcing-panel="assignment-2"\s*>/);
  assert.doesNotMatch(html,/data-download-group hidden/);
  const header=html.slice(0,html.indexOf('</header>'));
  assert.match(header,/data-project-pdf="\/api\/documentation\/docs\/reference\/fall-2026-successor-v0\.10\/saqr-fall-2026-v0\.10-architecture-r1\.pdf"/);
  assert.doesNotMatch(header,/data-project-pdf="[^"]*master/);
  assert.match(html,/data-assignment-document/);
  assert.doesNotMatch(html,/<iframe/);
  assert.equal((html.match(/aria-selected="true"/g)||[]).length,1);
  assert.equal(workspace.sectionId('unrecognized'),'implementation');
});

test('compact layout retains every approved body block and all six exact diagrams',()=>{
  const record=JSON.parse(read(assets+'SOURCE.json'));
  const sections=[...read(assets+'index.html').matchAll(/<section\b[\s\S]*?<\/section>/g)].map(m=>m[0]).join('');
  const blocks=[...sections.matchAll(/<(p|tr|h2|h3|figcaption|pre)\b[^>]*>[\s\S]*?<\/\1>/g)].map(m=>digest(m[0])).sort();
  assert.deepEqual(blocks,record.semantic_blocks);
  assert.deepEqual([...sections.matchAll(/<svg\b[\s\S]*?<\/svg>/g)].map(m=>digest(m[0])).sort(),record.svg_hashes);
  assert.equal(record.svg_hashes.length,6);
  const lock=JSON.parse(read('docs/governance/reference-v3.0/SOURCE_LOCK.json'));
  assert.equal(digest(read(lock.canonicalPath)),record.proposal_sha256);
  assert.equal(record.proposal_sha256,lock.canonicalSha256);
});

test('document loading uses local modules without weakening frame policy',()=>{
  const html=read(assets+'index.html');
  assert.match(html,/<script type="module" src="paginate.js"><\/script>/);
  assert.doesNotMatch(html,/<script>(?!\s*<\/script>)/);
  assert.doesNotMatch(html,/(?:src|href)=["']https?:\/\//);
  assert.match(read('backend/src/saqr/api/app.py'),/frame-ancestors 'none'/);
  assert.match(read('backend/src/saqr/api/app.py'),/\["X-Frame-Options"\] = "DENY"/);
});

 test('approved Assignment PDF and successor bundle match the export record',()=>{
  const record=JSON.parse(read('docs/exports/assignment-2-v10/EXPORT.json'));
  for(const key of ['pdf','bundle'])assert.equal(digest(readFileSync(new URL(record[key].path,root))),record[key].sha256);
  assert.equal(record.pages,14);
  const source=JSON.parse(read(assets+'SOURCE.json'));
  assert.equal(source.pdf.sha256,record.pdf.sha256);
  assert.equal(source.bundle.sha256,record.bundle.sha256);
  assert.match(read(assets+'index.html'),/href="saqr-assignment-2-submission-v10.zip"/);
 });

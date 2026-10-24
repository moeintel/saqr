import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {relative} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=new URL('../../',import.meta.url);
const reportURL=new URL('docs/reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html',root);

test('historical discovery edition links resolve through exact approved relocations and retains five live gates',()=>{
 const html=readFileSync(reportURL,'utf8');
 for(const [,value] of html.matchAll(/href="([^"]+)"/g)){
  assert.doesNotMatch(value,/[<>\n]/,'No template replacement inside an href');
  const link=new URL(value,reportURL);
  if(link.protocol==='file:'){
   link.hash='';link.search='';
   const name=relative(fileURLToPath(root),fileURLToPath(link)).split('\\').join('/');
   const move=JSON.parse(readFileSync(new URL('docs/history/cleanup-2026-10-24/MOVE_RECORD.json',root))).moves.find(item=>item.from===name);
   const target=move?new URL(move.to,root):link;
   assert.ok(existsSync(target),value);
   if(move)assert.equal(createHash('sha256').update(readFileSync(target)).digest('hex'),move.sha256);
  }
 }
 assert.equal((html.match(/class="gate"/g)||[]).length,5);
 assert.match(html,/cannot automatically prove independent quality/);
 assert.match(html,/Common Crawl remains an external public dataset/);
 assert.match(html,/Merging this change does not deploy it/);
});

test('historical concept predecessor retains four revised views and eight exact preserved views',()=>{
 const html=readFileSync(new URL('docs/history/prototypes/five-agents-concepts.html',root),'utf8');
 const pages=JSON.parse(html.match(/<script[^>]*type="application\/json"[^>]*>([\s\S]*?)<\/script>/)[1]).pages;
 const preserved=JSON.parse(readFileSync(new URL('docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/CONCEPT_VIEWS_PRESERVED.json',root)));
 assert.equal(Object.keys(preserved).length,8);
 const clarification=JSON.parse(readFileSync(new URL('docs/governance/implementation/outreach-design-clarification-2026-10-19/APPROVED_SCOPE.json',root)));
 const adopted=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/CONCEPT_SOURCE_REFERENCES.json',root)));
 for(const [key,hash] of Object.entries(preserved)){
  const expected=adopted[key]||(key.startsWith('outreach/')?clarification.conceptViewsAfter[key]:hash);
  assert.equal(createHash('sha256').update(pages[key].html).digest('hex'),expected,key);
 }
 for(const key of ['research/map','research/explanation','team/map','team/explanation'])assert.match(pages[key].html,/Old live manual jobs cannot resume/);
});

test('current operator instructions require no manual archive selection or individual job launch',()=>{
 const readme=readFileSync(new URL('README.md',root),'utf8');
 assert.doesNotMatch(readme,/Archive jobs require a frozen Common Crawl input manifest|collection CLI requires an explicit saved job ID/);
 assert.match(readme,/runbook/);
 const runbook=readFileSync(new URL('docs/runbook.md',root),'utf8');
 assert.match(runbook,/Collection `--mode collection`/);
 assert.match(runbook,/original finite job bounds/);
 assert.match(runbook,/existing.*services|existing API\/worker services/);
 assert.match(runbook,/does not supervise.*or prove cancellation.*remote request/);
 const cfg=JSON.parse(readFileSync(new URL('config/supplier-index-pilot.example.json',root)));
 for(const key of ['enabled','public_read','collection','live_approved'])assert.equal(cfg[key],false);
 assert.equal(cfg.automatic_discovery.enabled,false);
});

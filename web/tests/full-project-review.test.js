import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const root=new URL('../../',import.meta.url);
const read=p=>readFileSync(new URL(p,root),'utf8');
const selected=JSON.parse(read('docs/software-review/content.json')).payload.current_status_path;
const status=JSON.parse(read(selected));
const previous=JSON.parse(read(status.previous_edition.path));
const earlier=JSON.parse(read('docs/reference/fall-2026-software-status-2026-12-06-v6/status.json'));
const dated7Dec=JSON.parse(read('docs/reference/fall-2026-software-status-2026-12-07/status.json'));
const datedV2=JSON.parse(read('docs/reference/fall-2026-software-status-2026-12-06-v2/status.json'));
const report=read('web/src/software-review/report.html');
const source=JSON.parse(report.match(/<script id="source-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
test('full-project topic uses the same current repairs, seven gaps and17 delivery areas as the downloaded proposal status',()=>{
 assert.deepEqual(source.currentStatus,status);
 assert.ok(status.repairs.length>0);assert.equal(previous.edition,'software-status-2026-12-07-v2');assert.equal(dated7Dec.edition,'software-status-2026-12-07');assert.equal(earlier.edition,'software-status-2026-12-06-v6');assert.equal(datedV2.edition,'software-status-2026-12-06-v2');assert.equal(datedV2.previous_edition.closed_repairs.length,13);assert.equal(status.remaining_groups.length,7);assert.equal(status.delivery_areas.length,17);
 assert.ok(report.includes('data-sprint="'+status.current_sprint.id+'"'));
 assert.match(report,/data-topic="project"/);assert.match(report,/data-page="project"/);
 for(const x of status.remaining_groups)assert.ok(report.includes(x.id));
 assert.match(read('web/src/software-review/reader.js'),/key:'project'/);
});
test('GPU is an unfinished locked requirement rather than excluded from the full-project review',()=>{
 const row=source.data.rows.find(r=>r.number===30);
 assert.equal(row.verdict,'deployment-open');assert.match(row.difference,/bounded MoVA application profile/);
 assert.match(row.code_bullets.join(' '),/Missing/);assert.match(row.proposal_bullets.join(' '),/two same-host A100/);
 assert.match(datedV2.previous_edition.closed_repairs.find(x=>x.id==='DEP-01').remaining,/Exact-image qualification remains open/);
 assert.match(status.quality_boundary,/independent/i);
});

test('current reconciliation is visible and retains the original proposed resource gate',()=>{
 const path=status.all_tab_reconciliation.path;
 const record=JSON.parse(read(path));
 assert.deepEqual(record.findings.map(x=>x.id),['T1','T2','T3','T4','T5','T6','S1','S2','S3','G1','G2','G3']);
 assert.equal(status.all_tab_reconciliation.path,path);
 assert.equal(record.master_reference.public_projection,status.current_sprint.receipt);
 assert.equal(record.master_reference.current.canonical_ledger_sha256,status.current_sprint.canonical_ledger_sha256);
 assert.equal(record.master_reference.current.canonical_edition,'editions/2026-12-08-res02-local-binding');
 assert.equal(record.master_reference.dated_before_handoff_restart_reference.current.canonical_edition,'editions/2026-12-07-offer-reading-completeness-v2');
 assert.equal(record.master_reference.dated_predecessor_reference.dated_v3_predecessor_reference.current.canonical_ledger_sha256,'16291151cdb1cdc3bdd9b6a32c0e5d2af7e20ea9534c6ea7ac35f7092cbe734f');
 assert.ok(read('README.md').includes('[export record](docs/exports/fall-2026-status-2026-12-07-v3/EXPORT.json)'));assert.match(read('README.md'),/exact dated predecessors; they do not contain this new reader or later checklist/);
 assert.ok(read('docs/REPOSITORY_AUTHORITY.md').includes('[current recovery sprint projection](history/reviews/2026-12-08-res02-local-binding/sprint.json)'));

 assert.ok(report.includes('/api/documentation/'+path));
 assert.match(read(selected.replace('status.json','index.html')),/All-tab reconciliation/);
 assert.equal(record.original_product_resource_gate.initial_requests_per_quotation,1);
 assert.equal(record.original_product_resource_gate.maximum_seconds,60);
 assert.equal(record.original_product_resource_gate.maximum_booked_model_cost_aed,'0.10');
 assert.ok(source.originalIntent.proposed_gates.some(x=>x.pilot.includes('One initial request per document')));
 assert.match(source.data.rows.find(x=>x.number===20).difference,/does not meet the original proposed one-request/);
 assert.ok(status.current_sprint.current_done.length<=4);
});

test('Full project renders every maintained all-tab finding without changing the locked comparison',()=>{
 const record=JSON.parse(read(status.all_tab_reconciliation.path));
 const table=report.match(/<section class="article-section" id="project-reconciliation">([\s\S]*?)<\/section>/)?.[1];
 assert.ok(table);
 assert.equal((table.match(/data-reconciliation-finding=/g)||[]).length,12);
 const escape=value=>value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');
 for(const finding of record.findings){
  assert.ok(table.includes('data-reconciliation-finding="'+finding.id+'"'));
  for(const key of ['title','difference_from_locked_or_current_presentation','business_impact','bounded_resolution'])assert.ok(table.includes(escape(finding[key])));
 }
 assert.equal(source.data.rows.length,32);
 assert.equal(source.data.rows.reduce((count,row)=>count+row.source_record.locked_exact_cells.length,0),192);
});

test('current reading-package actions do not inherit earlier full-source install claims',()=>{
 const actions=source.context.actions;
 assert.equal(actions[0].stamp,'RECEIVING MAC · UNVERIFIED');
 assert.match(actions[0].text,/Earlier preparer-Mac checks apply only to the exact source archive/);
 assert.match(actions[0].links[1].text,/Earlier preparer-Mac/);
 assert.equal(actions[3].stamp,'READING ZIP · NOT AN INSTALLER');
 assert.match(actions[3].text,/for reading, not software installation/);
 assert.match(actions[3].links[0].text,/reading ZIP/);
 assert.match(actions[3].links[0].href,/status-2026-12-07-v3\/saqr-proposal-and-current-status\.zip$/);
 assert.doesNotMatch(actions[0].text,/fresh macOS install\/demo have been checked locally/);
 const published=JSON.parse(read('backend/src/saqr/api/documentation-files.json'));
 for(const path of ['docs/handoff/README.txt','docs/handoff/LICENSES.json','docs/handoff/ACCURACY_REVIEW.json'])assert.equal(published[path],path);
});

test('historical reconciliation links require separately verified exact blobs',()=>{
 const record=JSON.parse(read(status.all_tab_reconciliation.path));
 const links=record.findings.flatMap(x=>x.original_source_links);
 assert.equal(links.length,42);
 assert.equal(links.filter(x=>x.status==='verified_committed_blob').length,40);
 assert.equal(links.filter(x=>x.status==='uncommitted_working_copy').length,2);
 assert.ok(report.includes('docs/history/governance/applied-nlp-r6-2026-11-17/APPROVAL.json#L2'));
 assert.ok(report.includes('docs/history/reviews/2026-10-09-integration-repairs/before/web/src/ai-project/sourcing-reference-appendix.js#L2'));
 assert.match(report,/Working-copy observation:/);
 const base='https://github.com/moeintel/saqr/blob/40af74693a6248b1e66c6dc3aeebeb91021c4eda/';
 assert.ok(!report.includes('href="'+base+'backend/src/saqr/language/extraction/commercial.py#L18"'));
 assert.ok(!report.includes('href="'+base+'backend/src/saqr/storage/repository.py#L2479"'));
});

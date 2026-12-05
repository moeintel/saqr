import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const root=new URL('../../',import.meta.url);
const read=p=>readFileSync(new URL(p,root),'utf8');
const status=JSON.parse(read('docs/reference/fall-2026-software-status-2026-12-06-v2/status.json'));
const report=read('web/src/software-review/report.html');
const source=JSON.parse(report.match(/<script id="source-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
test('full-project topic uses the same current repairs, seven gaps and17 delivery areas as the downloaded proposal status',()=>{
 assert.deepEqual(source.currentStatus,status);
 assert.equal(status.repairs.length,3);assert.equal(status.previous_edition.closed_repairs.length,13);assert.equal(status.remaining_groups.length,7);assert.equal(status.delivery_areas.length,17);
 assert.ok(report.includes('data-sprint="'+status.current_sprint.id+'"'));
 assert.match(report,/data-topic="project"/);assert.match(report,/data-page="project"/);
 for(const x of status.remaining_groups)assert.ok(report.includes(x.id));
 assert.match(read('web/src/software-review/reader.js'),/key:'project'/);
});
test('GPU is an unfinished locked requirement rather than excluded from the full-project review',()=>{
 const row=source.data.rows.find(r=>r.number===30);
 assert.equal(row.verdict,'deployment-open');assert.match(row.difference,/bounded MoVA application profile/);
 assert.match(row.code_bullets.join(' '),/Missing/);assert.match(row.proposal_bullets.join(' '),/two same-host A100/);
 assert.match(status.previous_edition.closed_repairs.find(x=>x.id==='DEP-01').remaining,/Exact-image qualification remains open/);
 assert.match(status.quality_boundary,/independent/i);
});

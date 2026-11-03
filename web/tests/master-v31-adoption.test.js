import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root));
const json=name=>JSON.parse(read(name));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('v3.1 adoption binds both approved papers and preserves the secondary ACC question',()=>{
 const lock=json('docs/governance/reference-v3.1/SOURCE_LOCK.json');
 const approval=json(lock.approvalRecord),exports=json(lock.exports.current_edition);
 assert.equal(lock.referenceVersion,'3.1');
 for(const [path,digest] of Object.entries(approval.approved_preview_sources))assert.equal(hash(read(path)),digest);
 const context={window:{}};vm.runInNewContext(read('web/src/ai-project/project-data.js').toString(),context);
 const idea=context.window.MAAI_PROJECTS.ideas.find(i=>i.collection==='current'&&i.slug==='harness-executive-control');
 assert.equal(idea.name,'Saqr');assert.equal(idea.completeProposal.sourceHash,lock.canonicalSha256);
 assert.match(read(lock.previousReference.path).toString(),new RegExp(idea.accStudy.question.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')));
 assert.equal(exports.papers.proposal.pages,17);assert.equal(exports.papers.assignment.pages,25);
 for(const paper of Object.values(exports.papers))assert.equal(hash(read(paper.pdf.path)),paper.pdf.sha256);
});

test('all six revised Assignment diagrams retain the original source bytes',()=>{
 const approved='docs/design/manzoor-feedback-2026-11-03/figures/assignment/';
 const assets='web/src/ai-project/assets/publication-v3.1/';
 const html=read(assets+'assignment.html').toString();
 const names=[...html.matchAll(/src="diagrams\/([^"]+)"/g)].map(x=>x[1]);
 assert.equal(new Set(names).size,6);
 for(const name of names)assert.equal(hash(read(assets+'diagrams/'+name)),hash(read(approved+name)));
});

test('publication resolves measured evidence fields from the approved preview',()=>{
 const text=read('web/src/ai-project/assets/publication-v3.1/assignment.html').toString();
 assert.doesNotMatch(text,/\{\{[A-Z_]+\}\}/);
 const manifest=json('docs/design/manzoor-rubric-previews/evidence/current/MANIFEST.json');
 for(const run of manifest.runs)assert.ok(text.includes(String(run.pytest_seconds)));
 assert.ok(text.includes(`Python ${manifest.environment.python}`));
});

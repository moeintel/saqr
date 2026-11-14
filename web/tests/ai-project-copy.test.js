import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import {renderWorkspaceNavigation} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {projectEntryPath, projectReturnPath} from '../src/ai-project/navigation.js';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const bundle = new URL('../src/ai-project/', import.meta.url);
const approved = JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.6/ACTIVE_COPY_MANIFEST.json', import.meta.url)));
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.7/SOURCE_LOCK.json', import.meta.url))).activeCopies.files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.8/SOURCE_LOCK.json', import.meta.url))).activeCopies.files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.10/SOURCE_LOCK.json', import.meta.url))).activeCopies.files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/academic-production-tab-sync-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/fixed-project-header-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/fixed-header-full-rail-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/rail-legibility-desktop-fit-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/semantic-project-body-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/ai-project-consolidation-2026-10-20/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.2-clarifications-2026-10-20/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.5-simple-example-2026-10-20/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
Object.assign(approved.files, JSON.parse(readFileSync(new URL('../../docs/governance/implementation/production-v2.6-alignment-2026-10-23/ACTIVE_COPY_MANIFEST.json', import.meta.url))).files);
const snapshot = JSON.parse(readFileSync(new URL('../../docs/governance/implementation/ai-project-copy-2026-10-08/SNAPSHOT.json', import.meta.url)));
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

test('historical approval snapshot: the independent bundle contains every controlled source, style, asset and export', () => {
  for (const [path, file] of Object.entries(snapshot.files)) {
    const bytes = readFileSync(new URL(path, bundle));
    if (approved.files[path]) { assert.equal(hash(bytes), approved.files[path].sha256, path); continue; }
    assert.equal(hash(bytes), file.sha256, path);
    if (!file.transformations.length) assert.equal(hash(bytes), file.source_sha256, path);
    else {
      const restored = bytes.toString().replaceAll(snapshot.runtime_prefix+'/index.html#view=projects', '/#view=projects').replaceAll(snapshot.runtime_prefix+'/', '/');
      assert.equal(hash(restored), file.source_sha256, `Only local URL relocation is permitted: ${path}`);
    }
  }
});

test('historical approval snapshot: copied data retains the approved Master, all five documents and independent course bodies', () => {
  const context = {window:{}};vm.createContext(context);
  vm.runInContext(readFileSync(new URL('project-data.js', bundle), 'utf8'), context);
  const catalog = context.window.MAAI_PROJECTS;
  const project = catalog.ideas.find(idea => idea.slug===catalog.projectFocus.id && idea.collection==='current');
  const originalMaster = readFileSync(new URL('../../docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md', import.meta.url));
  assert.equal(project.completeProposal.sourceMarkdown, originalMaster.toString());
  assert.equal(project.completeProposal.referenceVersion,'2.6');
  assert.equal(project.completeProposal.sections.length,13);
  const roles=project.completeProposal.sections.find(section=>section.number===4).html;
  for(const role of ['Sourcing Brief Agent','Market Research Agent','Qualification Agent','Outreach &amp; Negotiation Agent','Commercial Intelligence Agent'])assert.ok(roles.includes(role),role);
  assert.equal(project.completeProposal.technicalNotes.length,6);
  assert.equal(project.academicReference.learningMap.rows.length,14);
  assert.match(project.completeProposal.exportStatus,/prior approved versions/);
  assert.equal(project.completeProposal.blocks.filter(block=>block.kind==='heading'&&block.level===2).length, 15);
  assert.equal(snapshot.tabs.length, 5);
  for (const [,number,title] of snapshot.tabs) assert.ok(readFileSync(new URL('project-workspace.js', bundle),'utf8').includes(title), number);
  assert.deepEqual(Array.from(catalog.workstreams, stream=>stream.id), ['nlp','production','capstone']);
  const source=readFileSync(new URL('PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md',bundle));
  assert.equal(hash(source),hash(originalMaster));
});

test('historical approval snapshot: active source lock includes the component core while preserving prior approved bytes',()=>{
  const lock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.5/SOURCE_LOCK.json',import.meta.url)));
  for(const item of [{path:lock.canonicalPath,sha256:lock.canonicalSha256},lock.componentCore,lock.previousReference]){
    assert.equal(hash(readFileSync(new URL('../../'+item.path,import.meta.url))),item.sha256);
  }
  const core=readFileSync(new URL('../../'+lock.componentCore.path,import.meta.url),'utf8');
  assert.match(core,/new location policy remains a separate proposal/i);
  assert.match(core,/not yet implemented/);
  assert.match(core,/Marketing & Media is the user-selected first pilot category/);
});

test('historical approval snapshot: project entry and return preserve the originating case or Settings page', () => {
  for (const origin of ['/?view=case&id=case_123&tab=evidence&supplier=supplier_9','/?view=settings&workspace=academic&section=sources','/?view=desk&region=Sharjah']) {
    const entry = new URL(projectEntryPath(origin), 'https://saqr.local');
    assert.equal(entry.pathname, '/src/ai-project/index.html');
    assert.equal(entry.searchParams.get('return'), origin);
    assert.equal(projectReturnPath(entry.searchParams.get('return')), origin);
    assert.equal(entry.hash, '#view=projects&project=implementation');
  }
  for (const unsafe of [null, '//example.com', 'https://example.com', '/src/private', '/\\example.com', 'javascript:alert(1)']) assert.equal(projectReturnPath(unsafe), '/?view=desk');
});

test('historical approval snapshot: entry loads only local project modules and the five preserved PDF targets are real exports', () => {
  const html=readFileSync(new URL('index.html',bundle),'utf8');
  assert.doesNotMatch(html,/4173|4326|AIBrain_2026_Fall|experience\.js|learning-engine\.js/);
  for(const [,path] of html.matchAll(/(?:src|href)="([^"#][^"]+)"/g)) {
    if(path.startsWith('/'))continue;
    assert.ok(readFileSync(new URL(path.split('?')[0],bundle)).length, path);
  }
  for (const path of ['proposal-pdfs/autonomous-market-research-and-supplier-sourcing-full.pdf','proposal-pdfs/autonomous-sourcing-academic-plan.pdf','proposal-pdfs/autonomous-sourcing-ai-in-production-proposal.pdf','proposal-pdfs/harness-executive-control-nlp.pdf','supporting-appendix-business-methods-and-nlp-foundations.pdf']) assert.equal(readFileSync(new URL(path,bundle)).subarray(0,5).toString(),'%PDF-');
  assert.equal(readFileSync(new URL('autonomous-sourcing-presentation.pptx',bundle)).subarray(0,2).toString(),'PK');
});


test('historical approval snapshot: AI project frame has the same workspace destinations and current reference without changing documents',()=>{
  const html=readFileSync(new URL('index.html',bundle),'utf8');
  for(const view of ['desk','cases','suppliers','engage','knowledge','settings']) assert.ok(renderWorkspaceNavigation({project:true}).includes('/?view='+view),view);
  assert.match(renderWorkspaceNavigation({project:true}),/\/\?view=engage&amp;folder=quotations/);
  assert.match(html,/aria-label="Saqr navigation"/);
  assert.match(renderWorkspaceNavigation({project:true}),/data-sidebar-toggle/);
  assert.match(html,/Reference 2.6/);
  assert.doesNotMatch(html,/reference-v14|Reference 1.4/);
  const shell=readFileSync(new URL('../components/workspace-shell.css',bundle),'utf8');
  assert.match(shell,/@media print\{#workspace-header,#workspace-navigation,\.project-contextbar\{display:none!important/);
});

test('historical approval snapshot: current methods metadata matches the current master and component lock',()=>{
  const lock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v2.6/SOURCE_LOCK.json',import.meta.url)));
  const context=vm.createContext({window:{}});
  vm.runInContext(readFileSync(new URL('sourcing-production-data.js',bundle),'utf8'),context);
  const reference=context.window.MAAI_PRODUCTION_PROPOSAL.methodsReference;
  assert.equal(reference.version,lock.referenceVersion);
  assert.equal(reference.source,lock.canonicalPath);
  assert.equal(reference.sha256,lock.canonicalSha256);
  assert.equal(reference.componentSource,lock.componentCore.path);
  assert.equal(reference.componentSha256,lock.componentCore.sha256);
  for(const item of [lock.previousReference,lock.previousComponentCore])assert.equal(hash(readFileSync(new URL('../../'+item.path,import.meta.url))),item.sha256);
});

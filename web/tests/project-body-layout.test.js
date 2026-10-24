import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
// Dated approval evidence uses exact preserved pre-cleanup bytes.
// Actual current files are checked independently in whole-system-cleanup.test.js.
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';

const readFileSync=historicalSnapshot('readBeforeWholeSystemCleanup');
const root=new URL('../../',import.meta.url);
const record=new URL('docs/governance/implementation/semantic-project-body-2026-10-19/',root);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('historical approval snapshot: the body layout preserves every protected proposal, header/rail style, image and export byte',()=>{
  const protectedFiles=JSON.parse(readFileSync(new URL('PROTECTED_FILES.json',record)));
  const adopted=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/APPROVED_CHANGED_FILES.json',root)));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/ai-project-consolidation-2026-10-20/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/APPROVED_CHANGED_FILES.json',root))));
  Object.assign(adopted,JSON.parse(readFileSync(new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/APPROVED_CHANGED_FILES.json',root))));
  for(const [path,digest] of Object.entries(protectedFiles))assert.equal(hash(readFileSync(new URL(path,root))),adopted[path]||digest,path);
});

test('historical approval snapshot: the approved shared body resources remain complete and load before the workspace mounts',()=>{
  const manifest=JSON.parse(readFileSync(new URL('ACTIVE_COPY_MANIFEST.json',record)));
  const widthCorrection=JSON.parse(readFileSync(new URL('docs/governance/implementation/project-reading-width-correction-2026-10-19/ACTIVE_COPY_MANIFEST.json',root)));
  Object.assign(manifest.files,widthCorrection.files);
  const compactSizing=JSON.parse(readFileSync(new URL('docs/governance/implementation/compact-project-sizing-2026-10-19/ACTIVE_COPY_MANIFEST.json',root)));
  Object.assign(manifest.files,compactSizing.files);
  const topHeader=JSON.parse(readFileSync(new URL('docs/governance/implementation/top-project-header-compact-explore-2026-10-19/ACTIVE_COPY_MANIFEST.json',root)));
  Object.assign(manifest.files,topHeader.files);
  const adopted=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json',root)));
  Object.assign(manifest.files,adopted.files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/ai-project-consolidation-2026-10-20/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/ACTIVE_COPY_MANIFEST.json',root))).files);
  Object.assign(manifest.files,JSON.parse(readFileSync(new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/ACTIVE_COPY_MANIFEST.json',root))).files);
  const app=new URL('web/src/ai-project/',root);
  for(const [path,file] of Object.entries(manifest.files))assert.equal(hash(readFileSync(new URL(path,app))),file.sha256,path);
  const html=readFileSync(new URL('index.html',app),'utf8');
  assert.match(html,/<link rel="stylesheet" href="project-body\.css">/);
  assert.ok(html.indexOf('src="project-workspace.js')<html.indexOf('src="project-body.js'));
  assert.ok(html.indexOf('src="project-body.js')<html.indexOf('type="module" src="boot.js'));
});

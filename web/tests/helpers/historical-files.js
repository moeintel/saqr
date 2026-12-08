// Test-only direct references to exact historical inputs. No predecessor imports.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const packed=readFileSync(new URL('../fixtures/historical-files.json.gz',import.meta.url));
assert.equal(hash(packed),'745125685ada02a7224e70871ac1a11c7be6709b3e332445d656a8d311700be5','exact reviewed historical input map');
const data=JSON.parse(gunzipSync(packed));
// Exact predecessors for dated evidence; current behavior tests read the live source.
const setupPacked=readFileSync(new URL('../fixtures/ai-setup-predecessors.json.gz',import.meta.url));
assert.equal(hash(setupPacked),'acc12e6a196d919f1caca502f1ee5b2ea886c31461bd7bfde02bc7866ea53717','exact AI setup predecessors');
const setupPredecessors=JSON.parse(gunzipSync(setupPacked));
// Four-role refactor predecessors. Historical tests keep exact original inputs.
const fourRolePacked=readFileSync(new URL('docs/history/governance/four-role-refactor/PREDECESSORS.json.gz',root));
assert.equal(hash(fourRolePacked),'b4f7839051754a25c5f3fd448d60542b36754db6766df10db9e964e029e13fec','four-role baseline archive');
const fourRoleBefore=JSON.parse(gunzipSync(fourRolePacked)).files;
// The approved integrity repair changes live behavior, never dated test inputs.
const integrityPacked=readFileSync(new URL('docs/history/governance/integrity-remediation-2026-11-01/PREDECESSORS.json.gz',root));
assert.equal(hash(integrityPacked),'b10c049eeab7cdf2907f21f37550554b1a541d57a514cea183841dbc6df9fc03','exact pre-remediation archive');
const integrityBefore=JSON.parse(gunzipSync(integrityPacked)).files;
// Approved November recovery preserves exact pre-recovery bytes for dated assertions.
const novemberPacked=readFileSync(new URL('docs/history/governance/branch-reconciliation-2026-11-19/PREDECESSORS.json.gz',root));
assert.equal(hash(novemberPacked),'29c4a7d9529f3a42ebb6fe057e845fc48dbc5e9d09e15e2445d56b1b29310746','exact November recovery predecessors');
const novemberBefore=JSON.parse(gunzipSync(novemberPacked)).files;
// Exact test predecessors for dated assertions; current behavior uses live tests.
const moneyPacked=readFileSync(new URL('../fixtures/exact-money-test-predecessors.json.gz',import.meta.url));
assert.equal(hash(moneyPacked),'13aa12defed73e8ada4b8c7ec21a7fcb829b9276b0bd95577c4ec2d4adedc5b1','exact pre-money test inputs');
const moneyBefore=JSON.parse(gunzipSync(moneyPacked)).files;
// Dated checks retain exact test sources before R5 fixture synchronization.
const r5TestsPacked=readFileSync(new URL('../fixtures/r5-test-contract-predecessors.json.gz',import.meta.url));
assert.equal(hash(r5TestsPacked),'4abeeceebf92d3fa7b2ecae5f3b127b304b9a67a8e72933bc8ee7aa5cadd5bde','exact pre-R5 test inputs');
const r5TestsBefore=JSON.parse(gunzipSync(r5TestsPacked)).files;
// Exact RES-02 predecessors retain dated audits and require the reviewed current bytes.
const roleBindingPacked=readFileSync(new URL('../fixtures/res02-role-binding-predecessors.json',import.meta.url));
assert.equal(hash(roleBindingPacked),'26b2ac2bd93ba538b2485fe6267784f7d713dd9dd745ae349bc55536f1468633','exact RES-02 role-binding predecessors');
const roleBindingBefore=JSON.parse(roleBindingPacked).files;
export function roleBindingPredecessor(key,current){
 const entry=roleBindingBefore[key];if(!entry)return undefined;
 assert.equal(hash(current),entry.successor_sha256,key+' exact reviewed RES-02 successor');
 const bytes=Buffer.from(entry.base64,'base64');
 assert.equal(hash(bytes),entry.sha256,key+' exact pre-RES-02 historical input');
 return bytes;
}
function readBeforeRoleBinding(path,key,options){
 const current=readFileSync(path,...options);
 const bytes=roleBindingPredecessor(key,Buffer.isBuffer(current)?current:Buffer.from(current));
 if(!bytes)return current;
 const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
 return encoding?bytes.toString(encoding):bytes;
}
export function beforeNovemberRecovery(path,...options){
 const key=relative(fileURLToPath(root),path instanceof URL?fileURLToPath(path):resolve(path)).split('\\').join('/');
 if(key==='backend/src/saqr/storage/case_measurements.py'||key==='deploy/README.md'){
  const bytes=readRetained(key,retainedInputs[key]);
  const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;return encoding?bytes.toString(encoding):bytes;
 }
 const entry=novemberBefore[key];
 if(!entry)return readBeforeRoleBinding(path,key,options);
 const bytes=Buffer.from(entry.base64,'base64');assert.equal(hash(bytes),entry.sha256,key+' exact pre-recovery input');
 const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;return encoding?bytes.toString(encoding):bytes;
}
const readBeforeFourRole=(path,key,options)=>{
 const entry=fourRoleBefore[key]||integrityBefore[key]||novemberBefore[key]||moneyBefore[key]||r5TestsBefore[key];if(!entry)return readBeforeRoleBinding(path,key,options);
 const bytes=Buffer.from(entry.base64,'base64');assert.equal(hash(bytes),entry.sha256,key+' exact four-role predecessor');
 const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;return encoding?bytes.toString(encoding):bytes;
};
// End four-role predecessors.
const containers=new Map(),payloads=new Map();
// Dated source cutoffs retain the exact parser that preceded Word run repair.
export function beforeWordExtraction(){
 const file='docs/history/governance/word-extraction-2026-11-01/before/backend/src/saqr/integrations/documents/parser.py.gz';
 const bytes=gunzipSync(readFileSync(new URL(file,root)));
 assert.equal(hash(bytes),'705087151f789e7604107986e3a0e5988ad7b8de28cc27ca5f77c4ffa301eea1','exact historical document parser');
 return bytes;
}
// These formerly unchanged inputs now have a navigation successor.
export function beforeFallCourseMap(){
 const path='docs/history/governance/fall-2026-final/before/course-map.html.gz';
 const bytes=gunzipSync(readFileSync(new URL(path,root)));
 assert.equal(hash(bytes),'2192fc0f7e58928e5e57e2ef4cb81c5f6b4cf4ebdf69544cbc0c4df1d5607267','exact course map before Fall proposal alignment');
 return bytes;
}
// Explore changed these live modules. Dated checks retain their exact bytes from 2b170e44.
const explorePredecessors={
  'web/src/components/source-inspector.js': {file:'docs/history/governance/explore-4363/before/web/src/components/source-inspector.js.gz',sha256:'62bc3f6a2e48e975aafa6e2822d8d09a273ad5e0120ee148639867f9e1b375d9',gzip:true},
  'tests/security/test_local_identity.py': {file:'docs/history/governance/explore-4363/before/tests/security/test_local_identity.py.gz',sha256:'4a3096397aac71cd2ca017763920a192ba91ac2eb6baa3572766015db0ea0ccb',gzip:true},
  'tests/security/test_supplier_index_access.py': {file:'docs/history/governance/explore-4363/before/tests/security/test_supplier_index_access.py.gz',sha256:'593faa2aa4bb1439659c2d9a3097d6210748d3da09d43a19e41a1bdc3043f3bc',gzip:true},
  'backend/src/saqr/workflows/supplier_collection.py': {file:'docs/history/governance/explore-4363/before/backend/src/saqr/workflows/supplier_collection.py.gz',sha256:'2f867f400ef6789ad63b204166710c20db6238d5b0e515cd3f7a2d9c5b57e643',gzip:true},
  'backend/src/saqr/contracts/supplier_index.py': {file:'docs/history/governance/explore-4363/before/backend/src/saqr/contracts/supplier_index.py.gz',sha256:'a3e4e35902e733ff24cee8907f5d500211b1661e8d661e1b8b521e432635b10d',gzip:true},
  'backend/src/saqr/integrations/search/reader.py': {file:'docs/history/governance/explore-4363/before/backend/src/saqr/integrations/search/reader.py.gz',sha256:'988883bc9ee2d153061b04d116a9b94775b475c2bcbc3b88cd8e4277c2ad9768',gzip:true},
};
const retainedInputs={
  // Dated adoption assertions keep the exact pre-repair identity file; live guards have focused tests.
  'backend/src/saqr/controls/identity.py': {file:'docs/history/reviews/2026-12-05-six-repairs/before/backend/src/saqr/controls/identity.py',sha256:'99cf892f7f5ab87a447819d98fd999ff5756d6a9aad2948b1967d00f1614b96c'},
  // C04 changes export identification only; dated adoption tests retain original checklist bytes.
  'docs/assessments/applied_nlp/requirements-checklist.md': {file:'web/tests/fixtures/post-merge-nlp-checklist-predecessor.md.gz',sha256:'a461c516df08c361f70a84e2b885010ab9f4d39eb5f5f346a295f1eaa827fa44',gzip:true},
  // Only dated deployment-guide assertions retain the pre-R5 exact bytes.
  'deploy/README.md': {file:'web/tests/fixtures/r5-deploy-readme-predecessor.md.gz',sha256:'63554fde6b894fe2924de3021b07fbc5e016591d74cbbe317cb83c55f0343f89',gzip:true},
  // R5 changes the live reader; dated evidence retains its original exact bytes.
  'backend/src/saqr/storage/case_measurements.py': {file:'web/tests/fixtures/r5-case-measurements-predecessor.py.gz',sha256:'c737b00684f02c62d0fc1c85ced987e2851394b54d9acc02e4e229958ab68053',gzip:true},
  // Current directory regressions have a successor; dated snapshots retain their original.
  'tests/integration/test_internal_directory.py': {file:'web/tests/fixtures/directory-money-test-predecessor.py.gz',sha256:'c10665f1dce47ab4de2e8b0c04d2b30ff26a03e5f1d5568c905f37c9bf22f06d',gzip:true},
  // Directory exact-string admission has a successor; dated audits retain its exact original.
  'backend/src/saqr/contracts/directory.py': {file:'web/tests/fixtures/directory-money-predecessor.py.gz',sha256:'2bfe0367346a7110a0ea43131f005bd9a5310efcf3b2308b3979180257bd253a',gzip:true},
  // The exact-money successor changes this live form; dated audits keep its exact predecessor.
  'web/src/requests/form.js': {file:'web/tests/fixtures/exact-money-form-predecessor.js.gz',sha256:'03feafd9183a2a929c452f46cc1edda8ea930babda4b095daa4e5a7a6dbe9f1d',gzip:true},
  // Confirmed workspace bootstrap extends the worker; dated audits retain its exact input.
  'backend/src/saqr/worker.py': {file:'docs/history/governance/confirmed-workspace-recovery-2026-11-20/before/backend/src/saqr/worker.py.gz',sha256:'ca681fd4dc1e968f30e21ff323ffcd4edc23f65c742ce40b57433f4cc60541f7',gzip:true},
  ...explorePredecessors,
  // Dated cleanup audits retain the exact launcher before checkout identification.
  'justfile': {file:'docs/history/governance/canonical-dev-checkout-2026-11-20/before/Justfile',sha256:'ab803718bf02b8678a9f130105a56a8ae27156afeb349aaf5cdc6263aa475e64'},
  'Justfile': {file:'docs/history/governance/canonical-dev-checkout-2026-11-20/before/Justfile',sha256:'ab803718bf02b8678a9f130105a56a8ae27156afeb349aaf5cdc6263aa475e64'},
  'backend/src/saqr/workflows/unified_retrieval.py': {
    file:'docs/history/governance/implementation/report-consistency-2026-10-22/before/backend/src/saqr/workflows/unified_retrieval.py',
    sha256:'465a3632fbb2d1b1af8843f30f7a266855936240998b0ae89bafc287d1677017',
  },
  'web/src/components/saved-search.js': {file:'docs/history/governance/portfolio-centre-2026-11-12/before/saved-search.js',sha256:'2ea8aaf606bede3e41b7dce288dc95b239a7aa6002a488b4fe25844f717640a1'},
  'web/tests/directory.test.js': {file:'docs/history/governance/portfolio-centre-2026-11-12/before/directory.test.js',sha256:'62ae1514087b17e7c1abe6c546ff4ebb94d623d461dfe132db223441539f4ef9'},
  // The approved sidebar rename preserves the exact test input used by dated audits.
  'web/tests/sidebar-layout.test.js': {file:'docs/history/governance/capstone-autopilot-2026-11-04/sidebar-layout-before.test.js.gz',sha256:'eb12c04230efc1d1fe47f5e49c03e62d7ceb3c1f51f246051ab67c33191a1cef',gzip:true},
  'course-map.html': {file:'docs/history/governance/fall-2026-final/before/course-map.html.gz',sha256:'2192fc0f7e58928e5e57e2ef4cb81c5f6b4cf4ebdf69544cbc0c4df1d5607267',gzip:true},
  'tests/integration/test_research_methods.py': {file:'docs/history/governance/fall-2026-final/before/tests/integration/test_research_methods.py.gz',sha256:'d58879ad13efe68f194d558894b3f05f99348ff25f3b5cb96b7ce38e03c4d7dd',gzip:true},
  'deploy/requirements.lock': {file:'docs/history/governance/fall-2026-final/before/deploy/requirements.lock.gz',sha256:'553595604baecaf2d54d7e126600cadff7d045f4b47b2a6fbb2610e6be064fbe',gzip:true},
  'course-map.html': {file:'docs/history/governance/fall-2026-final/before/course-map.html.gz',sha256:'2192fc0f7e58928e5e57e2ef4cb81c5f6b4cf4ebdf69544cbc0c4df1d5607267',gzip:true},
  'web/tests/directory.test.js': {file:'docs/history/governance/portfolio-centre-2026-11-12/before/directory.test.js',sha256:'62ae1514087b17e7c1abe6c546ff4ebb94d623d461dfe132db223441539f4ef9'},
  // Currency validation declares an existing dependency; dated audits retain the exact old configuration.
  'backend/pyproject.toml': {file:'docs/history/governance/deployed-contract-audit-2026-11-02/before/backend/pyproject.toml.gz',sha256:'b6508ae6b0f1c0491e8bba2f8decd565efbea3d7c46bcb4a53729bcc61c76b7d',gzip:true},
  'backend/uv.lock': {file:'docs/history/governance/deployed-contract-audit-2026-11-02/before/backend/uv.lock.gz',sha256:'c64ba323ab80582c6d88d5ea5affb8a48224f44ea1e4a8c8f74480e77347718a',gzip:true},
  // The r5 actor-bound setup has a successor; dated approvals read its exact predecessor.
  'tests/integration/test_saved_search.py': {file:'docs/history/governance/integrity-final-user-journeys-2026-11-01/before/tests/integration/test_saved_search.py.gz',sha256:'f07edbccfbe4214cd0f4951e3e41675ef22535fa8118025029d9ce34302243c9',gzip:true},
  'web/src/agents/guide-architecture.js': {file:'docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/agents/guide-architecture.js',sha256:'796d5823f0cff026962e52b771b47f7960e57d0190dc45466a09e00cd853732c'},
  'web/tests/command-search.test.js': {file:'docs/history/governance/command-case-rail-2026-10-30/command-search-before.test.js',sha256:'06f681aebdf356e1cac5b8512248eec9a490dd7da93286eb1b910b05d1c60e2b'},
  // The case rail retires overview-only CSS; dated audits keep the exact controller stylesheet.
  'web/src/components/workspace-controls.css': {file:'docs/history/governance/command-case-rail-2026-10-30/workspace-controls-before.css',sha256:'c62adb55f8f745a4d6586586299db33445ae80685c50373ef20a204fb9be5d75'},
  // Command copy has an approved successor; dated audits retain the exact test input.
  'web/tests/workspace-controls.test.js': {file: 'docs/history/governance/implementation/master-v2.2-clarifications-2026-10-20/before/web/tests/workspace-controls.test.js', sha256: 'eca285613fa4bff486639b035153cd2834aefef64adb5b8b54dff5aff231bf73'},
  // The data-only preparation transport has a successor; dated approvals keep exact prior bytes.
  'backend/src/saqr/model_service/providers/transport.py': {file: 'docs/history/governance/implementation/brief-completion-2026-10-28/phase-preparation-tool/before/backend/src/saqr/model_service/providers/transport.py', sha256: '9cdbba42049d2369059a6c7b7668292468b9ac6ff0a7e620ee66940943db6873'},
  // Known-failure accounting has a tested successor; dated audits keep the exact old expectation.
  'tests/integration/test_complete_source_review.py': {file: 'docs/history/governance/implementation/five-agent-reliability-2026-10-28/phase-research-failure-accounting/complete-source-compatibility/before/tests/integration/test_complete_source_review.py', sha256: 'eb5c51de37c57862193105608df14ac36cbf7a94d18ce1240ca6f31a7f4d5684'},
  // Versioned Research intake has an approved successor; dated snapshots retain exact v2 bytes.
  'backend/src/saqr/workflows/research_intake.py': {file: 'docs/history/governance/implementation/five-agent-reliability-2026-10-28/phase-research-intake-json/before/backend/src/saqr/workflows/research_intake.py', sha256: '0fbf10d039aeb677dd0b1af282b15a11174d7c2f1e516cccd7eacb953dcefb76'},
  'tests/integration/test_request_candidate_contract.py': {file: 'docs/history/governance/implementation/five-agent-reliability-2026-10-28/phase-research-intake-json/before/tests/integration/test_request_candidate_contract.py', sha256: '77fcee97735a31ca03b5c3dc07578b6b5c6f0da2620a7ca5e739a72135099787'},
  "web/tests/working-sheet.test.js": {"file":"docs/history/governance/implementation/five-agent-walkthrough-2026-10-28/phase-page-scroll/before-working-sheet/web/tests/working-sheet.test.js","sha256":"53a462580eb6bbaf57b174e81336a909597146bfb0167998a51fad4706a0fddf"},
  'web/tests/research-experience.test.js': {file: 'docs/history/governance/implementation/five-agent-walkthrough-2026-10-28/phase-research-chat/before/web/tests/research-experience.test.js', sha256: '4bee287792e16e96a13290200c0c707e572bbcd5e2bedf66559bd557792f8f92'},
  // Advisory citation guidance has a tested successor; dated approvals keep exact inputs.
  'tests/integration/test_agent_conversations.py': {file: 'docs/history/governance/implementation/five-agent-walkthrough-2026-10-28/phase-citation-guidance/before/tests/integration/test_agent_conversations.py', sha256: 'fc2eb6d98394c08c3e374496d31457eb35d02f06830d61c12d93253d7eeed5b5'},
  "web/tests/agent-orbit.test.js": {file: "docs/history/governance/implementation/core-truthfulness-2026-10-28/phase-2-navigation/before/web/tests/agent-orbit.test.js", sha256: "34f012580b03d46e3ba0c8750099e01845c23fadf40cc1b46324b0c8b2d9aa5c"},
  // Current navigation uses selection rather than expansion; dated approvals retain exact predecessor bytes.
  "web/src/agents/orbit.css": {file: "docs/history/governance/implementation/core-truthfulness-2026-10-28/phase-2-navigation/before/web/src/agents/orbit.css", sha256: "4194d4018485d30f83fb683b10e21f0922931197afef3f90509df63c0d21e529"},
  "web/src/agents/orbit.js": {file: "docs/history/governance/implementation/core-truthfulness-2026-10-28/phase-2-navigation/before/web/src/agents/orbit.js", sha256: "3db82ed9d78f63df2780533e1dfad68367b796e97111dbf5cec048bc966ddc71"},
  "web/src/agents/badges.css": {file: "docs/history/governance/implementation/core-truthfulness-2026-10-28/phase-2-navigation/before/web/src/agents/badges.css", sha256: "55f943207a43be0b8e7b04e10cd226ea0c58762c31ef93a631a6461b2ca07cfa"},
  // Inline navigation extends the current DOM harness; dated evidence keeps its original input.
  'web/tests/search-review-fixes.test.js': {file: 'docs/history/governance/implementation/agent-inline-navigation-2026-10-27/before/web/tests/search-review-fixes.test.js', sha256: 'abbf0b48474835b78164091a3c81af557b000a2039138c9ba3b1e99ca11af776'},
  'web/tests/usage-analyst.test.js': {file: 'docs/history/governance/implementation/brief-completion-lifecycle-2026-10-27/before/web/tests/usage-analyst.test.js', sha256: '0a7bcc453e9287ee12e6be9e921cc9df38ac1c448e999711e9921e797471a034'},
  // Completed Brief accounting has an approved successor; dated audits retain their exact inputs.
  'backend/src/saqr/storage/model_usage.py': {file: 'docs/history/governance/implementation/brief-completion-lifecycle-2026-10-27/before/backend/src/saqr/storage/model_usage.py', sha256: 'fcecb4693e557b283c8c944c7de34d6fe72989f3f8411125e597942751b78c4e'},
  'backend/src/saqr/model_service/receipts.py': {file: 'docs/history/governance/implementation/brief-completion-lifecycle-2026-10-27/before/backend/src/saqr/model_service/receipts.py', sha256: '824aac02dd9c08b9323225b0edac55691d0ace6a0b8ad208e1a9b190df605e56'},
  // Compact desktop successors preserve the exact inputs of dated reader audits.
  'web/src/ai-project/host.css': {file: 'docs/history/governance/implementation/brief-four-gaps-2026-10-27/before/web/src/ai-project/host.css', sha256: '42616d9656f5636cd948dbf43ec4a0d07a923a1cf30c19d6e097337ab92df859'},
  'web/src/ai-project/viewer-shell.css': {file: 'docs/history/governance/implementation/brief-four-gaps-2026-10-27/before/web/src/ai-project/viewer-shell.css', sha256: 'f0c7e4e74b36d17e2365fa0d5928d2fd86e7dd2f7331481338b6d69d4fa79738'},

  // Chat keyboard coverage has an approved goal-first successor; preserve the dated input.
  "web/tests/chat-polish.test.js": {
  "file": "docs/history/governance/implementation/brief-ai-setup-2026-10-27/before-chat-entry/web/tests/chat-polish.test.js",
  "sha256": "449144b12abca8ba7b127a85b03ce3be472e376b4df626b81effde4d06007adf"
},
  // The approved Brief transport successor preserves this exact dated provider input.
  "backend/src/saqr/model_service/providers/openai_compatible.py": {
  "file": "docs/history/governance/implementation/brief-ai-setup-2026-10-27/before/backend/src/saqr/model_service/providers/openai_compatible.py",
  "sha256": "1bb202f39548144372a95d014ec69f0e0882075402f5dc1804f4a56313900244"
},
  "web/tests/map-experience.test.js": {
    "file": "web/tests/fixtures/map-experience-test-before-printed-map.js",
    "sha256": "b2dfdea5b0e99118d3431580b8be42877f3829c6387a4864759b2bf7892cbdc6"
  },
  "web/src/cases/map-experience.js": {
    "file": "web/tests/fixtures/map-experience-before-printed-map.js",
    "sha256": "0bae29ffc39d0f6c0b389549652f42bafff4431f465159dd17d12e551ac2a5f1"
  },
  // The approved printed map supersedes these sources; dated audits keep their exact bytes.
  "web/src/cases/desk.js": {
    "file": "web/tests/fixtures/desk-before-printed-map.js",
    "sha256": "6745d4dfb4d15dae336b629f597bde19f9253a797632c96dba28656447cdb5bf"
  },
  "web/src/workspace-appearance.css": {
    "file": "web/tests/fixtures/workspace-appearance-before-printed-map.css",
    "sha256": "dc2bcab6ac30c44439d6024e8502bc734cd5353354d60232431cf2594df1766e"
  },
  // The fixed A4 reader has a separately approved successor; dated checks retain their exact input.
  "web/src/ai-project/project-body.js": {
    "file": "web/tests/fixtures/project-body-before-33-a4.js",
    "sha256": "004f29d5291be19cf36e1d4aae233e47e345bd235586d3dd33203b0c73e1042b"
  },
  "web/src/ai-project/sourcing-production-data.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/sourcing-production-data.js",
    "sha256": "6528c1824700be33090d4580f026f3de32d92d9517c1c242d51d577c319a7afb"
  },
  "web/tests/integration-repairs.test.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/tests/integration-repairs.test.js",
    "sha256": "0ed5dbafea56a5b38e6da125347ff33fc9662c739dcd458f9a69f3c248dc0963"
  },
  "web/tests/project-reference-views.test.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/tests/project-reference-views.test.js",
    "sha256": "cabe33ff216478a54aaacf48aac94d6f36a6570ca103de4947b1278b882af57f"
  },
  "web/tests/master-map-alignment.test.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/tests/master-map-alignment.test.js",
    "sha256": "ad7c52c2ecbd95063c82622b99aed01dfdcaa6f0b5ffe72be5191105094deb1a"
  },
  // Exact predecessor inputs for the approved v2.8 publication.
  "README.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/README.md",
    "sha256": "27c1843b22ae144b6e8e2b585f9fd5f6a9f283993a6c3510f94571ce5ade84ab"
  },
  "AGENTS.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/AGENTS.md",
    "sha256": "f2f4fa7b2bdc972668f2fc9bb914e8974663bb0f84ace7cf9ccf04f22787fcda"
  },
  "docs/REPOSITORY_AUTHORITY.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/REPOSITORY_AUTHORITY.md",
    "sha256": "7961869c140f261c428df1e227aa4ec6bddec5d00b9f88a67b627672697168b9"
  },
  "docs/architecture.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/architecture.md",
    "sha256": "3e9730c8b09e88fa77fb8f77bedd5f547a07ddcd73fc346c2a0463d07b119698"
  },
  "docs/implementation-status.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/implementation-status.md",
    "sha256": "901bdf53b7f15eeb5fc24a2afc88281a683824e7c0e00c5ba832c7b67b4df005"
  },
  "docs/runbook.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/runbook.md",
    "sha256": "3db13db815a2667cb8f5140d5cde58636f25551a1c6c443d1068f756a59ce7a8"
  },
  "docs/exports/README.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/exports/README.md",
    "sha256": "c24c874e195d54c908254f3c87d67f5d1825852fd80c8863dd6a62c91ddd93ed"
  },
  "docs/assessments/ai_in_production/README.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/assessments/ai_in_production/README.md",
    "sha256": "9f48a6b323dc90e27ca2ea9ea9d5d170ed295496c8e6a1f8a170ea6e1e137d86"
  },
  "docs/assessments/ai_in_production/methods-and-results.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/assessments/ai_in_production/methods-and-results.md",
    "sha256": "330579dd33e3b1be50ebaccaaab467e72aa75558c1d0cda3b2549e5c90e4e216"
  },
  "docs/assessments/ai_in_production/requirements-checklist.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/docs/assessments/ai_in_production/requirements-checklist.md",
    "sha256": "865b2bf052532aa6fd6a1fc2b60ea637075888070700f1a161ee4d6d774b65af"
  },
  "backend/src/saqr/api/documentation-files.json": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/backend/src/saqr/api/documentation-files.json",
    "sha256": "2a32427a781c9e72b99c617481a3a1b41092df821077739fef64194d2b960963"
  },
  "web/src/settings-definition.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/settings-definition.js",
    "sha256": "26304213d4c703b478abbd7ff51422ae11606177f983e08f6a5228dfa049c7b7"
  },
  "web/src/ai-project/project-data.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/project-data.js",
    "sha256": "6eddb2e741ed7b9537ff962c2583acad35999a1a0bdd226709c755f86c69339b"
  },
  "web/src/ai-project/project-workspace.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/project-workspace.js",
    "sha256": "8c50fcac0ad04d99c52f62e82b75a2a5506598c335868ecfbdf8f9d5764153be"
  },
  "web/src/ai-project/README.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/README.md",
    "sha256": "948a7d669c4d6a90f8171b95410a38e5926948ceae30bcc925d6c70e204b9247"
  },
  "web/src/ai-project/project-presentation.js": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/project-presentation.js",
    "sha256": "37649cc4137ebd276f2c775f3f8299d144d92ffa953c97a4a8264a50ecbcc84a"
  },
  "web/src/ai-project/PROJECTS/MANAGEMENT.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/PROJECTS/MANAGEMENT.md",
    "sha256": "bbd3267405c623f5f95fc4cb1a33f6b74abca59859ca1b04cae729a00cfe4e87"
  },
  "web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json",
    "sha256": "0143d503b83fbb59343f8739db01d218a180b03c4e05d2b99e73263744306fc7"
  },
  "web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md",
    "sha256": "11a34385adc52a6f5262c95a89168ab0fb68df512bf8d6d983f3c4f38b41f1e8"
  },
  "web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json": {
    "file": "docs/governance/implementation/master-editorial-v2.8-2026-10-25/before/web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json",
    "sha256": "8bda1738266dad920667f3e54cf1fe9c26af2e82ce77db14b390ad3264cf0a99"
  },
  "web/src/ai-project/boot.js": {
    "file": "docs/history/reviews/2026-10-25-ai-project-integration/before/web/src/ai-project/boot.js",
    "sha256": "6b6fccbe97a9d4b1e25f38800192944760bdcc30c16e17311172d7140b3232cb"
  },
  "web/src/ai-project/index.html": {
    "file": "docs/history/reviews/2026-10-25-ai-project-integration/before/web/src/ai-project/index.html",
    "sha256": "f4b7ddf0d999332afa7ab23536367c7f5d15fccfe9c977f6b547c9bc347aba96"
  },
  "web/src/components/workspace-shell.js": {
    "file": "docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/components/workspace-shell.js",
    "sha256": "a710faebe2ba175895d40e6e5bd118b5d1a7db7f33562ecd33ed1f5ea6458fdd"
  },
  // Exact pre-goal-first inputs for dated evidence; current behavior is tested directly.
  "backend/src/saqr/contracts/schemas.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/contracts/schemas.py", "sha256": "c0d721ed0063681d3beb0938bd561ef0114079d631a468c87f3800ec74f50ae5"},
  "backend/src/saqr/controls/budget.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/controls/budget.py", "sha256": "f8bb65344859c2248deafce032395d766a4f251d8de639d1b5bb67446d0b7b5b"},
  "backend/src/saqr/controls/access.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/controls/access.py", "sha256": "855649b53c627b15b937f96d50dd347f20e060a0045ab8aa511848f1734491cc"},
  "backend/src/saqr/controls/settings.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/controls/settings.py", "sha256": "aeef1599c7402051ea7b7078ae0670efa444e7fc06adaaf33babd45620518307"},
  "backend/src/saqr/workflows/case_flow.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/workflows/case_flow.py", "sha256": "4f8e8acaa595df483f6fc110672a7e055d4b7bdbf82bbcc3a8132b122b64d547"},
  "web/src/index.html": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/web/src/index.html", "sha256": "0fd8c9f91d51ef477b41cb13d3e52d4d0df9fc9e6a238cacb5290b2cd4648ff2"},
  "web/src/agents/guide-content.js": {"file": "docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/agents/guide-content.js", "sha256": "f67b23a71218a1a9215799c6859dab0f9f5862746395be30de9e093d85bbfc98"},
  "backend/src/saqr/workflows/research_report.py": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/backend/src/saqr/workflows/research_report.py", "sha256": "cfdc0f68aaf748b8d7c8c625849f6a69738aff4e25d1cb2490a61d1e35a801d3"},
  "web/tests/unified-research-v2.test.js": {"file": "docs/history/governance/implementation/goal-first-2026-10-27/before/web/tests/unified-research-v2.test.js", "sha256": "adfd50b582dd887a497f2a9a4602d4e9c1359bfb0c3a9b141defa1169b8ea23c"},
  "backend/src/saqr/controls/local_accounts.py": {"file": "docs/history/governance/implementation/goal-first-local-2026-10-27/before/backend/src/saqr/controls/local_accounts.py", "sha256": "3ddbc6a5407bbcc99a4b18c8aefbad45b3a616fff054c1a56127570a9be66cd8"}
};

function readRetained(name, entry){
  const stored=readFileSync(new URL(entry.file,root));
  const bytes=entry.gzip?gunzipSync(stored):stored;
  assert.equal(hash(bytes),entry.sha256,name+' exact historical input');
  return bytes;
}

export function beforeExplore(name){
  assert.ok(Object.hasOwn(explorePredecessors,name), name+' exact pre-Explore input available');
  return readRetained(name,explorePredecessors[name]);
}

function source(index){
  if(payloads.has(index))return payloads.get(index);
  const ref=data.sources[index];let bytes;
  if(ref.inline)bytes=Buffer.from(data.inline[ref.inline],'base64');
  else{
    if(!containers.has(ref.file))containers.set(ref.file,readFileSync(new URL(ref.file,root)));
    bytes=containers.get(ref.file);
    assert.equal(hash(bytes),ref.container_sha256||ref.sha256,ref.file+' exact evidence source');
    if(ref.member)bytes=Buffer.from(JSON.parse(gunzipSync(bytes)).files[ref.member].base64,'base64');
  }
  assert.equal(hash(bytes),ref.sha256,'exact historical input');
  payloads.set(index,bytes);return bytes;
}
export function snapshot(name){
  assert.ok(Object.hasOwn(data.views,name),'Unknown historical snapshot: '+name);
  return (path,...options)=>{
    if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
    const url=path instanceof URL?path:pathToFileURL(resolve(path));
    if(url.protocol!=='file:')return readFileSync(path,...options);
    const key=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
    if(Object.hasOwn(data.rejected[name]||{},key))throw new Error(data.rejected[name][key]);
    if(!Object.hasOwn(data.views[name],key)){
      if(key==='backend/src/saqr/integrations/documents/parser.py'){
        const bytes=beforeWordExtraction();const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
        return encoding?bytes.toString(encoding):bytes;
      }
      const documentWorkflowPredecessors={
        'backend/src/saqr/contracts/research.py':'bc36e6051c89a77f501c393f81179abddb78dae1d51fdb852f0a0b7f504dd73c',
        'tests/integration/test_report_issues.py':'7448a7fe10f9c69a82828368e1e30d1ec43ee2bbc8d638308215ed873a0529fa',
      };
      if(Object.hasOwn(documentWorkflowPredecessors,key)){
        const bytes=gunzipSync(readFileSync(new URL('docs/history/governance/full-document-workflow-2026-11-01/before/'+key+'.gz',root)));
        assert.equal(hash(bytes),documentWorkflowPredecessors[key],key+' exact historical predecessor');
        const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;return encoding?bytes.toString(encoding):bytes;
      }
      const retained=retainedInputs[key];
      if(!retained){
        if(!Object.hasOwn(setupPredecessors,key))return readBeforeFourRole(path,key,options);
        const bytes=Buffer.from(setupPredecessors[key],'base64');
        const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
        return encoding?bytes.toString(encoding):bytes;
      }
      const bytes=readRetained(key,retained);
      const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
      return encoding?bytes.toString(encoding):Buffer.from(bytes);
    }
    const bytes=source(data.views[name][key]);
    const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
    return encoding?bytes.toString(encoding):Buffer.from(bytes);
  };
}

export function beforeAiSetup(name) {
  assert.ok(Object.hasOwn(setupPredecessors,name), name+" exact predecessor available");
  return Buffer.from(setupPredecessors[name],"base64");
}

export function beforeFourRole(name){return readBeforeFourRole(new URL(name,root),name,[]);}

export function beforePrototype(name) {
 const base='docs/history/governance/autonomous-prototype-2026-10-31/';
 const manifest=JSON.parse(readFileSync(new URL(base+'BASELINE.json',root)));
 const bytes=gunzipSync(readFileSync(new URL(base+'before/'+name+'.gz',root)));
 assert.equal(hash(bytes),manifest.files[name],name+' exact pre-v3.0 input');
 return bytes;
}

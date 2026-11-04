import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {capstoneArchitecture,capstonePagePlan,renderCapstone} from '../src/ai-project/capstone.js';
import {projectEntryPath} from '../src/ai-project/navigation.js';
import {workspaceLinks,renderWorkspaceNavigation,workspaceHeading} from '../src/components/workspace-shell.js';

const read = name => readFileSync(new URL('../src/'+name,import.meta.url),'utf8');
test('Capstone is a separate sidebar destination after Fall 2026 Project, with no seventh tile',()=>{
  const index=workspaceLinks.findIndex(([id])=>id==='ai-project-nav');
  assert.equal(workspaceLinks[index][1],'Fall 2026 Project');
  assert.equal(workspaceLinks[index+1][0],'capstone-nav');
  for(const project of [false,true]){
    const nav=renderWorkspaceNavigation({project});
    assert.match(nav,/aria-label="Fall 2026 Project"/);
    assert.match(nav,/aria-label="Capstone"/);
    assert.ok(nav.indexOf('id="ai-project-nav"')<nav.indexOf('id="capstone-nav"'));
  }
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('ai-project/'+name),context);
  const workspace=context.window.MAAI_PROJECT_WORKSPACE;
  const html=workspace.render({section:'inference-autopilot'});
  assert.equal(workspace.sectionId('inference-autopilot'),'inference-autopilot');
  assert.match(html,/data-active-panel="inference-autopilot"/);
  assert.match(html,/data-capstone-document/);
  assert.match(html,/id="sourcing-panel-inference-autopilot"[^>]*data-sourcing-panel="inference-autopilot" >/);
  assert.equal((html.match(/role="tab"/g)||[]).length,6);
  assert.doesNotMatch(html,/data-sourcing-tab="inference-autopilot"/);
  assert.match(workspace.render({section:'capstone'}),/data-active-panel="academic"/,'Preserve the earlier academic capstone route');
  assert.equal(workspaceHeading({page:'capstone'}).title,'Capstone');
  assert.equal(workspaceHeading({page:'project'}).title,'Fall 2026 Project');
});
test('Capstone retains safe return navigation and the existing unsaved-work guard',()=>{
  const path=projectEntryPath('/?case=case_saved&view=desk').replace(/#.*$/,'#view=projects&project=inference-autopilot');
  const url=new URL(path,'http://saqr.local');
  assert.equal(url.searchParams.get('return'),'/?case=case_saved&view=desk');
  assert.equal(new URLSearchParams(url.hash.slice(1)).get('project'),'inference-autopilot');
  assert.equal(new URL(projectEntryPath('https://outside.example'),'http://saqr.local').searchParams.get('return'),'/?view=desk');
  assert.match(read('app.js'),/\$\("capstone-nav"\)\.addEventListener\("click", \(\) => \{\s*if \(!canNavigate\(\)\) return;/);
});
test('all eight architecture stages appear once across five papers, with the feedback return and eight GPUs',()=>{
  assert.deepEqual(capstonePagePlan.flat(),[0,1,2,3,4,5,6,7]);
  assert.equal(capstoneArchitecture.stages.length,8);
  const html=renderCapstone();
  assert.equal((html.match(/class="sheet"/g)||[]).length,5);
  assert.equal((html.match(/data-capstone-stage=/g)||[]).length,8);
  assert.equal((html.match(/<span>GPU [0-7]<\/span>/g)||[]).length,8);
  for(const word of ['Requirements Registry','Master Orchestrator','DevOps Agent','Reliability Agent','Cost Agent','Workload Profiler','Predictive Intelligence Engine','Configuration Optimizer','GPU Allocation Optimizer','GPU Resource Inventory','What-If Simulation','Policy Arbitration','Security, Permissions','Approval &amp; Change Management','Deployment Controller','NVIDIA Switchyard','NVIDIA Dynamo','vLLM','TensorRT-LLM','Aggregated Serving','Disaggregated Serving','gpu-02','Historical Workload','Prediction Model Training','Evaluation &amp; Continuous Improvement'])assert.ok(html.includes(word),word);
  assert.match(html,/Feedback → Workload Profiler → Predictive Intelligence → Agents → Re-optimization/);
  assert.match(html,/class="feedback" href="#capstone-stage-3"/);
  assert.match(html,/Design specification · Integrations and gpu-02 availability remain unverified/);
});
test('Capstone reuses the actual publication stylesheet without an export or execution control',()=>{
  const source=read('ai-project/capstone.js');
  assert.match(source,/assets\/publication-v3\.1-r3\/publication\.css/);
  assert.doesNotMatch(source,/fetch\(|\/api\/|\.pdf|terraform apply|kubectl/);
  assert.doesNotMatch(renderCapstone(),/data-project-pdf|<script|<iframe/);
  assert.match(read('ai-project/boot.js'),/mountCapstoneView/);
});
test('project identity updates on same-document sidebar navigation and browser history',()=>{
  const source=read('ai-project/boot.js');
  const start=source.indexOf('function syncProjectIdentity('),end=source.indexOf('\nsyncProjectIdentity(',start);
  const document={title:''},headers=[];
  const context=vm.createContext({document,workspaceHeading,syncWorkspaceHeader:(_,heading)=>headers.push(heading)});
  vm.runInContext(source.slice(start,end)+'\nthis.sync=syncProjectIdentity;',context);
  for(const section of ['inference-autopilot','assignment-2','inference-autopilot']){
    context.sync(section);
    assert.equal(headers.at(-1).title,section==='inference-autopilot'?'Capstone':'Fall 2026 Project');
    assert.match(document.title,section==='inference-autopilot'?/^Capstone/:/^Fall 2026 Project/);
  }
  for(const event of ['popstate','hashchange'])assert.match(source,new RegExp("addEventListener\\('"+event+"'[\\s\\S]*?syncProjectIdentity\\(currentSection\\(\\)\\)"));
});

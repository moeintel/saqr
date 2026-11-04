import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {createHash} from 'node:crypto';
import {renderCapstoneDiagram} from '../src/ai-project/capstone-diagram.js';
import {capstoneArchitecture,renderCapstone} from '../src/ai-project/capstone.js';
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
test('one connected diagram preserves all supplied content, serving alternatives, holds and both return paths',()=>{
  assert.equal(createHash('sha256').update(JSON.stringify(capstoneArchitecture)).digest('hex'),'0ebea36101b0facdf0e77ae99dfe2140a00bd0b0bfc1349b962efce0a1b249cc','Exact pre-redesign architecture content');
  const html=renderCapstone(),svg=renderCapstoneDiagram(capstoneArchitecture);
  assert.equal((html.match(/<svg\b/g)||[]).length,1);
  assert.equal((html.match(/data-capstone-stage=/g)||[]).length,8);
  assert.equal((html.match(/data-capstone-node=/g)||[]).length,27);
  assert.equal((html.match(/class="gpu-label"/g)||[]).length,8);
  assert.doesNotMatch(html,/<table|class="sheet"|class="folio"/);
  const accessible=html.replaceAll(/<[^>]+>/g,' ').replaceAll('&amp;','&').replaceAll(/\s+/g,' ');
  for(const stage of capstoneArchitecture.stages)for(const card of stage.cards)for(const part of card)assert.ok(accessible.includes(part),part);
  for(const stage of capstoneArchitecture.stages)if(stage.result)assert.ok(accessible.includes(stage.result),stage.result);
  assert.match(svg,/data-capstone-hold/);
  assert.match(svg,/class="feedback-edge"/);
  assert.match(svg,/class="response-edge"/);
  assert.doesNotMatch(svg,/data-capstone-(?:diagram|heading|hold|gpus)(?=[\s>])/,'Standalone SVG requires XML attribute values');
  assert.match(svg,/Selected serving layout/);
  assert.match(svg,/width="210mm" height="297mm"/);
  assert.equal((html.match(/class="capstone-sheet"/g)||[]).length,1);
  assert.match(html,/id="capstone-node-detail" role="tooltip" hidden/);
  assert.match(html,/Design specification · Integrations and gpu-02 availability remain unverified/);
  assert.equal(read('ai-project/assets/capstone-v3.1/architecture.svg'),svg+'\n','Standalone vector and native diagram agree');
});
test('Capstone preserves the shared editorial frame without a PDF or execution control',()=>{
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

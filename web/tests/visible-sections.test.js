import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,readdirSync,lstatSync} from 'node:fs';
import {renderAgentGuide} from '../src/agents/guide-view.js';
import {renderWorkflow} from '../src/components/workflow-view.js';
const root=new URL('../src/',import.meta.url);
function sources(folder=root){return readdirSync(folder).flatMap(name=>{const url=new URL(name,folder),stat=lstatSync(url);return stat.isSymbolicLink()?[]:stat.isDirectory()?sources(new URL(name+'/',folder)):name.endsWith('.js')?[url]:[];});}
test('active app templates use visible sections rather than native disclosure controls',()=>{
 // This immutable old proposal is an archived document projection, not the active v2.9 reader.
 const historical=new URL('ai-project/sourcing-production-data.js',root).href;
 // The approved Brief revamp groups secondary case tools inline; all decisions remain visible.
 // The approved finite-mandate setup and retained-turn history extend the existing Engage inline controls.
 // Current state, limits, intervention reasons and buyer controls remain outside disclosures.
 const inline=new Set(['cases/goal-first.js','cases/brief-chat.js','cases/brief-work.js','engage/inbox.js','engage/mandate.js'].map(name=>new URL(name,root).href));
 const projectWorkspace=new URL('ai-project/project-workspace.js',root).href;
 for(const file of sources()){
  if(file.href===historical||inline.has(file.href))continue;
  let markup=readFileSync(file,'utf8');
  // The standalone Fall header uses one dropdown for the assignment destinations.
  if(file.href===projectWorkspace)markup=markup.replace(/<details class="project-assignments"[\s\S]*?<\/details>/,'');
  assert.doesNotMatch(markup,/<\/?(?:details|summary)\b/i,file.pathname);
 }

});
test('every native agent explanation and architecture exposes its shared controls directly',()=>{
 for(const group of ['team','brief','research','qualification','outreach','commercial'])for(const mode of ['explanation','architecture']){
  const html=renderAgentGuide({group,mode});
  assert.doesNotMatch(html,/<details|<summary/);
  assert.match(html,/<section data-record-section class="agent-guide-shared">/);
  assert.match(html,/Shared support and technical terms/);
  assert.match(html,/Sending case data to an external provider requires current approval/);
 }
});
test('About uses the current visible guide while the archived guide remains an exact historical alias',()=>{
 assert.match(readFileSync(new URL('app.js',root),'utf8'),/state.agentGuide \? renderAgentGuide\(\{\.\.\.state.agentGuide,combined:true\}\) : renderIntroduction/);
 assert.equal(lstatSync(new URL('agents/guide.js',root)).isSymbolicLink(),true);
 assert.match(readFileSync(new URL('agents/guide.js',root),'utf8'),/<details class="agent-guide-shared">/);
});
test('recorded supplier waits are visible without triggering or changing workflow work',()=>{
 const record={status:'active',suppliers:[{id:'s',name:'Saved supplier'}],requirements:{requirements:[]},questions:[],qualifications:[],quotations:[],messages:[],run:{status:'waiting',state:{waiting:{s:{intent:'awaiting_terms',due:'2026-10-27T00:00:00Z'}}}}};
 const before=JSON.stringify(record),html=renderWorkflow(record);
 assert.match(html,/supplier-waits/);assert.match(html,/Saved supplier/);assert.match(html,/awaiting_terms/);
 assert.doesNotMatch(html,/toggle-workflow|Show detail|Hide detail|aria-expanded/);
 assert.equal(JSON.stringify(record),before);
});

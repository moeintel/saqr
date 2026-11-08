import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderPortfolioWorkspace} from '../src/portfolio.js';

const record={id:'case-one',title:'A complete long sourcing case title',description:'Buyer wording',display_reference:'PR-001',status:'active',location:{label:'Abu Dhabi'},updated_at:'2026-10-28T00:00:00Z',execution:{state:'queued',label:'Queued',case_processing:false,recorded_stage:'brief'},run:{status:'queued',stage:'brief',state:{goal_check:{id:'goal_check_saved'}}}};
const render=item=>renderPortfolioWorkspace('cases',{summary:{counts:{},data_class:'recorded'},data:{items:[item],total:1}});

test('only an exact native queued goal check receives the clearer row label without changing state or stage',()=>{
  const before=JSON.stringify(record),html=render(record);
  assert.match(html,/class="portfolio-record-status">Check queued<\/span>/);
  assert.equal(JSON.stringify(record),before);assert.equal(record.execution.state,'queued');assert.equal(record.execution.case_processing,false);assert.equal(record.run.stage,'brief');
});

test('ordinary queued work, incomplete markers and active Research retain the canonical execution label',()=>{
  for(const change of [
    {run:{status:'queued',stage:'brief',state:{}}},
    {run:{status:'queued',stage:'brief',state:{goal_check:{}}}},
    {run:{status:'queued',stage:'brief',state:{goal_check:{id:''}}}},
    {run:{status:'running',stage:'brief',state:{goal_check:{id:'saved'}}}},
    {agent_activity:{research:{status:'queued'}}},
    {agent_activity:{research:{status:'running'}}},
  ]){
    const html=render({...record,...change});assert.match(html,/class="portfolio-record-status">Queued<\/span>/);assert.doesNotMatch(html,/class="portfolio-record-status">Check queued/);
  }
  assert.match(render({...record,execution:{state:'blocked',label:'Blocked'}}),/class="portfolio-record-status">Blocked<\/span>/);
});

test('compact rows prioritize the primary title while retaining full location and title context for access',()=>{
  const html=render(record),css=readFileSync(new URL('../src/portfolio.css',import.meta.url),'utf8');
  const row=html.match(/<button class="portfolio-row"[^>]+>/)?.[0];
  assert.ok(row);assert.match(row,/aria-label="[^"]*A complete long sourcing case title[^"]*Abu Dhabi/);assert.match(row,/title="[^"]*Abu Dhabi/);
  const compact=css.indexOf('@container workspace-layout (max-width:1130px)');assert.ok(compact>css.lastIndexOf('.portfolio-record-title small{display:inline'));
  assert.match(css.slice(compact),/html\[data-visual-style\] \.portfolio-record>\.portfolio-row \.portfolio-record-title small\{display:none\}/);
  assert.match(css,/min-height:44px/);assert.match(html,/<strong>A complete long sourcing case title<\/strong>/);
});


test('current decision and unresolved buyer questions lead to the matching native review',()=>{
  const decision={status:'decision_ready',is_stale:false,comparison:[],recommendation:{reason:'Current comparable offers.'}};
  const item={...record,run:null,latest_decision_package:decision};
  const payload={data:{items:[item],total:1}};
  const ready=renderPortfolioWorkspace('cases',payload,{expanded:{id:item.id,caseData:item}});
  assert.match(ready,/class="portfolio-record-next">Review decision<\/span>/);
  assert.match(ready,/data-portfolio-tools="decision">Review decision →/);
  const pending={...item,open_question_count:1};
  const needsInput=renderPortfolioWorkspace('cases',{data:{items:[pending]}},{expanded:{id:pending.id,caseData:pending}});
  assert.match(needsInput,/data-portfolio-tools="requirements">Review the brief →/);
  assert.doesNotMatch(needsInput,/data-portfolio-tools="decision"/);
});

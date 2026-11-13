import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderAgentGuide} from '../src/agents/guide-view.js';
import {agentGuide} from '../src/agents/guide-content.js';
import {renderAgentPanel} from '../src/agents/workspace.js';
import {renderPortfolioWorkspace} from '../src/portfolio.js';
import {renderSupplierDirectory} from '../src/directory.js';
import {canReadSettings} from '../src/settings-definition.js';

test('combined guides retain every specialist boundary, complete architecture and unique source targets',()=>{
  for(const group of Object.keys(agentGuide)){
    const html=renderAgentGuide({group,combined:true});
    assert.match(html,/agent-guide-combined/);
    assert.equal((html.match(/<figure\b/g)||[]).length,1);
    for(const id of ['purpose','outputs','method','questions','example','authority','status','return-title'])assert.ok(html.includes('agent-guide-'+id),group+' '+id);
    const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
    assert.equal(new Set(ids).size,ids.length,group+' must not duplicate architecture or source targets');
    assert.doesNotMatch(html,/agent-guide-modes|<form|<iframe/);
    assert.ok(html.includes(agentGuide[group].boundary.replaceAll('&','&amp;')));
  }
  const project=readFileSync(new URL('../src/ai-project/project-reference-views.js',import.meta.url),'utf8');
  assert.match(project,/renderAgentGuide\([^\n]*combined:true/);
  assert.doesNotMatch(project,/architectureSource|createElement\('template'\)/);
});

test('lobby and new-entry routes expose one stable composer; opening a case does not duplicate it',()=>{
  for(const stage of ['brief','research','qualification','outreach','comparison']){
    for(const entry of ['lobby','new']){
      const html=renderAgentPanel([],stage,{},false,entry);
      assert.equal((html.match(/id="agent-start-message"/g)||[]).length,1);
      assert.match(html,/rows="1"/);assert.match(html,/aria-label="Start /);if(stage!=='brief')assert.doesNotMatch(html,/Start a sourcing case|New sourcing case/);
      assert.doesNotMatch(html,/Close new conversation|Try a starting point/);
    }
    const saved=renderAgentPanel([],stage,{},true,'lobby');assert.doesNotMatch(saved,/id="agent-start-message"/);assert.match(saved,/aria-controls="agent-new-conversation-slot"/);
  }
});

test('each portfolio preserves honest counts, full accessible row values, filters and its search-only host',()=>{
  const item={id:'fixture-row',case_id:'fixture-case',title:'A long constructed purchasing need',name:'Example supplier',supplier_name:'Example supplier',display_reference:'PR-001',case_title:'Constructed sourcing case',claim_key:'capability',source_label:'Saved original passage',evidence_status:'unresolved',category:'Events',location:{label:'Abu Dhabi'},buyer_attention:{reason:'Confirm the delivery window'},execution:{label:'Needs buyer'},revision:1,currency:'AED',unit_price:'100.00',updated_at:'2026-10-27T08:00:00Z'};
  for(const page of ['cases','suppliers','quotations','knowledge']){
    const html=renderPortfolioWorkspace(page,{summary:{counts:{cases:1},data_class:'recorded'},data:{items:[item],total:1,counts:{}}},{supplierView:'cases'});
    assert.match(html,/class="centre-banner" data-banner-page="(?:cases|suppliers|quotations|knowledge)"/);
    assert.match(html,/<header class="centre-banner"[^>]*>[\s\S]*?<form class="portfolio-search centre-hero-search"[^>]*>[\s\S]*?data-saved-search-input[\s\S]*?<\/form>\s*<dl class="centre-metrics"/);
    assert.equal((html.match(/data-saved-search-input/g)||[]).length,1);
    assert.match(html,/<\/header>\s*(?:<nav[^>]+>[\s\S]*?<\/nav>\s*)?<section class="saved-search-root"/);
    assert.match(html,/name="data_class"/);assert.match(html,/Labelled fixture/);
    assert.match(html,/class="workstreams-ref">PR-001<\/td>/);
    assert.match(html,/27 Oct 2026, 12:00/);
    assert.doesNotMatch(html,/undefined|null/);
  }
});

test('supplier dashboard does not turn unavailable totals into zero or treat review as qualification',()=>{
  const missing=renderSupplierDirectory({loaded:true,error:'Totals unavailable',items:[]});
  assert.match(missing,/Saved suppliers<\/dt><dd>—/);
  const html=renderSupplierDirectory({loaded:true,summary:{total_suppliers:3,needs_review:2},items:[],total:0,pageSize:50,review:'all',sort:'name',query:'unmatched',dataClass:'recorded'});
  assert.match(html,/In this view<\/dt><dd>0/);
  assert.match(html,/Saved suppliers<\/dt><dd>3/);
  assert.match(html,/No suppliers match this search/);
  assert.doesNotMatch(html,/qualified suppliers|Qualified/);
});

test('Data Owner resolves research reading while buyer and administration roles retain their boundaries',()=>{
  assert.equal(canReadSettings('research',['buyer','operator','release_owner']),false);
  assert.equal(canReadSettings('research',['buyer','operator','release_owner','data_owner']),true);
  assert.equal(canReadSettings('research',['workspace_admin']),false);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {nextAction} from '../src/cases/presentation.js';

const item = overrides => ({id:'case-next',title:'Event suppliers',description:'Dinner, AV and stage',category:'events',
  jurisdiction:'UAE',status:'active',data_label:'user_supplied',suppliers:[],questions:[],quotations:[],
  requirements:{requirements:[]},execution:{case_processing:false},...overrides});

test('first visit explains the case and five direct agents without invented work',()=>{
  const html=renderSourcingDesk([]);
  assert.match(html,/Start with what you need/);
  assert.match(html,/100 guests, with dinner, AV and a stage/);
  assert.equal((html.match(/class="command-agent"/g)||[]).length,5);
  assert.doesNotMatch(html,/class="command-metrics"|class="command-work-row"/);
  assert.match(html,/Create your first case/);
});

test('attention rows use the existing next-action destination and escape case names',()=>{
  const record=item({title:'Event <script> & dinner',open_question_count:1});
  const html=renderSourcingDesk([record]);
  const row=html.match(/<button class="command-work-row"[\s\S]*?<\/button>/)[0];
  assert.match(row,new RegExp(`data-view="${nextAction(record).view}"`));
  assert.match(row,/Event &lt;script&gt; &amp; dinner/);
  assert.doesNotMatch(row,/<script>/);
  assert.match(html,/Needs your attention/);
});

test('both map views retain all seven region choices and use distinct accessible IDs',()=>{
  const html=renderSourcingDesk([item()],{region:'Sharjah'});
  const ids=[...html.matchAll(/\sid="([^"]+)"/g)].map(match=>match[1]);
  assert.equal(new Set(ids).size,ids.length);
  const selects=[...html.matchAll(/<select[^>]+data-command-region>[\s\S]*?<\/select>/g)].map(match=>match[0]);
  assert.equal(selects.length,2);
  for(const select of selects){
    assert.equal((select.match(/<option /g)||[]).length,8);
    assert.match(select,/<option value="Sharjah" selected>/);
  }
  assert.match(html,/<dialog[^>]+aria-labelledby="command-map-heading"/);
  assert.match(html,/aria-haspopup="dialog"/);
});

test('failed loading cannot masquerade as a successful first visit',()=>{
  const html=renderSourcingDesk([],{},'Connection unavailable');
  assert.doesNotMatch(html,/Start with what you need|Create your first case/);
  assert.match(html,/data-action="retry-cases"/);
  assert.match(html,/<dt>Open cases<\/dt><dd>—<\/dd>/);
  assert.match(html,/Region counts are unavailable until case records load/);
  assert.match(html,/Abu Dhabi · case records unavailable/);
  assert.doesNotMatch(html,/Standby · 0 assignments/);
});

test('brand predecessor is preserved and viewer changes retain controlled source integrity',()=>{
  const brand=JSON.parse(readFileSync(new URL('../../brand/BRAND_LOCK.json',import.meta.url)));
  const predecessor=readFileSync(new URL('../../brand/'+brand.previousVersion.file,import.meta.url));
  assert.equal(createHash('sha256').update(predecessor).digest('hex'),brand.previousVersion.sha256);
  assert.equal(JSON.parse(predecessor).version,'13.10');
  const manifest=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.4/ACTIVE_COPY_MANIFEST.json',import.meta.url)));
  for(const file of ['index.html','host.css']){
    const bytes=readFileSync(new URL('../src/ai-project/'+file,import.meta.url));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),manifest.files[file].sha256);
    assert.match(manifest.files[file].scope,/viewer controls only/);
  }
});


test('central Command activity preserves recorded case destinations and avoids invented events',()=>{
  const event={case_id:'case-next',event_type:'brief_updated',case_title:'Dinner <review>',created_at:'2026-10-09T10:00:00Z'};
  const html=renderSourcingDesk([item()],{activity:{items:[event]}});
  assert.equal((html.match(/class="regional-audit-event"/g)||[]).length,1);
  assert.match(html,/class="command-updates" aria-label="Recent recorded activity"/);
  assert.match(html,/data-case="case-next" data-view="desk"><span>brief updated<\/span><strong>Dinner &lt;review&gt;<\/strong>/);
  assert.match(renderSourcingDesk([item()]),/No recorded activity available/);
  assert.doesNotMatch(renderSourcingDesk([]),/class="regional-audit-event"/);
});

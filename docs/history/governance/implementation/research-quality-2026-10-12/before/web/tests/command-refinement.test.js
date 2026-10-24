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
  assert.equal((html.match(/class="staff-badge"/g)||[]).length,5);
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
  assert.doesNotMatch(html,/No recorded work/);
});

test('brand predecessor is preserved and viewer changes retain controlled source integrity',()=>{
  const brand=JSON.parse(readFileSync(new URL('../../brand/BRAND_LOCK.json',import.meta.url)));
  const predecessor=readFileSync(new URL('../../brand/'+brand.previousVersion.file,import.meta.url));
  assert.equal(createHash('sha256').update(predecessor).digest('hex'),brand.previousVersion.sha256);
  assert.equal(JSON.parse(predecessor).version,brand.previousVersion.version);
  const manifest=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.6/ACTIVE_COPY_MANIFEST.json',import.meta.url)));
  for(const file of ['index.html','host.css','boot.js','project-appearance.js','viewer-shell.css']){
    const bytes=readFileSync(new URL('../src/ai-project/'+file,import.meta.url));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),manifest.files[file].sha256);
    if(file === 'host.css') assert.equal(manifest.files[file].scope,'Preserved prior content/version');
    else assert.match(manifest.files[file].scope,/academic documents and exports preserved/);
  }
});


test('compact activity preserves case destinations, full context and exact timestamp metadata',()=>{
  const event={case_id:'case-next',event_type:'brief_updated',case_title:'Dinner <review>',created_at:'2026-10-09T10:00:00Z'};
  const html=renderSourcingDesk([item()],{activity:{items:[event]}});
  assert.equal((html.match(/class="regional-audit-event"/g)||[]).length,1);
  assert.match(html,/class="command-updates" aria-label="Recent recorded activity"/);
  assert.match(html,/data-case="case-next" data-view="desk" title="Brief updated · Dinner &lt;review&gt; · 2026-10-09T10:00:00Z"/);
  assert.match(html,/<strong>Brief updated<\/strong><span> · Dinner &lt;review&gt;<\/span>/);
  assert.match(html,/<time datetime="2026-10-09T10:00:00Z">9 Oct · 14:00<\/time>/);
  assert.match(html,/<small>UAE time<\/small>/);
  assert.doesNotMatch(html,/Dinner <review>/);
  assert.match(renderSourcingDesk([item()]),/No recorded activity available/);
  assert.doesNotMatch(renderSourcingDesk([]),/class="regional-audit-event"/);
});

test('activity keeps missing or malformed times unknown and retains a bounded recent list',()=>{
  const events=Array.from({length:4},(_,index)=>({case_id:`case-${index}`,event_type:'brief_updated',case_title:'Event',created_at:index===0?null:index===1?'invalid': '2026-10-09T10:00:00Z'}));
  const html=renderSourcingDesk([item()],{activity:{items:events}});
  assert.equal((html.match(/class="regional-audit-event"/g)||[]).length,3);
  assert.equal((html.match(/<time>Time not recorded<\/time>/g)||[]).length,2);
  assert.doesNotMatch(html,/<time datetime="invalid"|data-case="case-3"/);
});

test('map flight is explicit, bounded and suppressed by reduced motion',()=>{
  const entry=renderSourcingDesk([],{playFalcon:true});
  assert.equal((entry.match(/class="regional-falcon-frame /g)||[]).length,38);
  assert.match(entry,/regional-falcon-presence"/);
  assert.doesNotMatch(entry,/regional-falcon-still/);
  assert.match(entry,/aria-label="Replay map animation"/);
  assert.match(entry,/data-map-resize aria-label="Map size"/);
  for(const options of [{},{playFalcon:true,reducedMotion:true}]){
    const still=renderSourcingDesk([],options);
    if(options.reducedMotion) assert.match(still,/class="regional-falcon-still"/);
    else assert.doesNotMatch(still,/regional-falcon-still/);
    assert.doesNotMatch(still,/regional-falcon-frame |regional-falcon-presence/);
    if(options.reducedMotion) assert.match(still,/aria-label="Replay map animation" disabled/);
  }
});

test('expanded map keeps complete details and plays flight frames only in the active map',()=>{
  const html=renderSourcingDesk([item({jurisdiction:'Abu Dhabi, UAE'})],{playFalcon:true,expandedMap:true});
  const compact=html.split('<div class="command-map-canvas')[1].split('<div class="command-map-controls">')[0];
  const expanded=html.split('<dialog id="command-map-dialog"')[1];
  assert.equal((html.match(/class="regional-falcon-frame /g)||[]).length,38);
  assert.doesNotMatch(compact,/regional-falcon-frame |regional-falcon-presence/);
  assert.match(expanded,/command-map-expanded-canvas is-entering/);
  assert.match(expanded,/regional-falcon-presence"/);
  assert.match(expanded,/Replay map animation/);
  assert.match(expanded,/Connections show saved agent assignments/);
  assert.equal((expanded.match(/data-desk-region=/g)||[]).length,7);
  assert.match(expanded,/class="regional-map-count"[^>]*>1<\/text>/);
});

test('map details show known single-case counts and saved assignments without claiming live execution',()=>{
  const record=item({jurisdiction:'Abu Dhabi, UAE',location:{region:'abu_dhabi'},
    execution:{case_processing:true,confirmed_executing_role:null,state:'running',recorded_stage:'research',lease_until:new Date(Date.now()+60_000).toISOString()},
    run:{stage:'research',status:'running',reason:'Processing saved case',steps:{}}});
  const html=renderSourcingDesk([record]);
  assert.match(html,/class="regional-map-count"[^>]*>1<\/text>/);
  assert.match(html,/aria-label="Open Market Research Agent · Case processing · Abu Dhabi · Event suppliers"/);
  assert.match(html,/Case counts · saved agent assignments/);
  assert.doesNotMatch(html,/Working now/);
  const unlocated=renderSourcingDesk([item({run:record.run})]);
  assert.doesNotMatch(unlocated,/class="regional-map-count"|class="regional-map-agent-object"/);
});

test('scanner overlays geography without blocking input and retains its original sweep rhythm',()=>{
  const css=readFileSync(new URL('../src/workspace-appearance.css',import.meta.url),'utf8');
  const mapRule=css.match(/\.command-home \.regional-map \{([^}]+)\}/)[1];
  const scanRule=css.match(/\.command-home \.regional-map-scan \{([^}]+)\}/)[1];
  const layer=rule=>Number(rule.match(/z-index:\s*(\d+)/)[1]);
  assert.ok(layer(scanRule)>layer(mapRule),'sweep must remain visible over the geographic fill');
  assert.match(scanRule,/pointer-events:none/);
  assert.match(css,/animation:regional-map-scan 9s cubic-bezier\(\.32,\.02,\.4,1\) infinite!important/);
  assert.match(css,/\.command-map-canvas \{[^}]*overflow:hidden/s);
  assert.match(css,/\.command-map-expanded-canvas \{[^}]*overflow:hidden/s);
});

test('halo stagger survives the important animation override in both map views',()=>{
  const html=renderSourcingDesk([],{mode:'scenario'});
  const compact=html.split('<div class="command-map-canvas')[1].split('<div class="command-map-controls">')[0];
  const expanded=html.split('<dialog id="command-map-dialog"')[1];
  for(const view of [compact,expanded]) {
    const delays=[...view.matchAll(/class="regional-map-halo"[^>]*style="--halo-delay:(\d+)ms"/g)].map(match=>Number(match[1]));
    assert.deepEqual(delays,[0,120,240,360,480,600,720]);
  }
  const css=readFileSync(new URL('../src/workspace-appearance.css',import.meta.url),'utf8');
  assert.match(css,/animation:regional-map-halo 2\.4s ease-out var\(--halo-delay,0ms\) infinite!important/);
});


test('compact work rows preserve complete quoted context in accessible labels and hover titles',()=>{
  const record=item({title:'Event "Dinner" & stage'});
  const html=renderSourcingDesk([record]);
  const row=html.match(/<button class="command-work-row"[\s\S]*?<\/button>/)[0];
  assert.match(row,/class="command-work-copy"/);
  assert.match(row,/class="command-work-arrow" aria-hidden="true"/);
  const title=row.match(/title="([^"]+)"/)[1];
  const label=row.match(/aria-label="([^"]+)"/)[1];
  assert.equal(title,label);
  assert.match(title,/Event &quot;Dinner&quot; &amp; stage/);
  assert.ok(title.endsWith(nextAction(record).title));
  assert.match(title,/Emirate not specified/);
});


test('map label alignment honors the existing end anchor at tall desktop sizes',()=>{
  const html=renderSourcingDesk([item()]);
  assert.equal((html.match(/text-anchor="end">Fujairah/g)||[]).length,2);
  const css=readFileSync(new URL('../src/workspace-appearance.css',import.meta.url),'utf8');
  assert.match(css,/\.command-home \.regional-map-region text\[text-anchor="end"\]\s*\{\s*text-anchor:end;/);
});

test('overview replaces the duplicate strip and keeps portfolio counts when the region changes',()=>{
  const cases=[item({id:'needs',jurisdiction:'Dubai, UAE',open_question_count:1}),
    item({id:'processing',jurisdiction:'Abu Dhabi, UAE',execution:{case_processing:true,lease_until:new Date(Date.now()+60_000).toISOString()},run:{status:'running',stage:'research'}}),
    item({id:'stopped',status:'stopped'})];
  for(const region of ['all','Dubai','Fujairah']){
    const html=renderSourcingDesk(cases,{region});
    const overview=html.match(/<section class="command-brand-hero command-overview-hero"[\s\S]*?<\/section>/)[0];
    assert.match(overview,/<dt>Needs you<\/dt><dd>1<\/dd>/);
    assert.match(overview,/<dt>Open cases<\/dt><dd>2<\/dd>/);
    assert.match(overview,/<dt>Processing cases<\/dt><dd>1<\/dd>/);
    assert.match(overview,/All saved cases · across all regions/);
    assert.doesNotMatch(html,/class="command-metrics"/);
    assert.ok(html.indexOf(overview)<html.indexOf('class="command-panel command-work-panel"'));
  }
  const unavailable=renderSourcingDesk([],{},'Unavailable');
  const overview=unavailable.match(/<dl class="overview-metrics">[\s\S]*?<\/dl>/)[0];
  assert.equal((overview.match(/<dd>—<\/dd>/g)||[]).length,3);
  assert.doesNotMatch(renderSourcingDesk([]),/class="overview-metrics"/);
});

test('38 real flight poses preserve original art and use one unchanged flight duration',()=>{
  const html=renderSourcingDesk([],{playFalcon:true});
  const assets=[...html.matchAll(/class="regional-falcon-frame [^"]+"[^>]+src="\/src\/assets\/([^"]+)"/g)].map(match=>match[1]);
  assert.equal(assets.length,38);
  assert.equal(new Set(assets).size,38);
  assert.deepEqual(assets.filter(name=>name.includes('v13')),Array.from({length:28},(_,i)=>`al-hurr-v13-frame-${String(i+1).padStart(2,'0')}.webp`));
  const css=readFileSync(new URL('../src/styles.css',import.meta.url),'utf8');
  assert.equal((css.match(/@keyframes falcon-v14-frame-/g)||[]).length,38);
  const appearance=readFileSync(new URL('../src/workspace-appearance.css',import.meta.url),'utf8');
  assert.match(appearance,/animation:var\(--falcon-frame-animation\) 3\.8s linear 220ms 1 both!important/);
  for(const asset of assets) assert.ok(readFileSync(new URL('../src/assets/'+asset,import.meta.url)).length>0);
  const brand=JSON.parse(readFileSync(new URL('../../brand/BRAND_LOCK.json',import.meta.url)));
  assert.deepEqual(brand.officialAssets.regionalWingCycle.frames.map(frame=>frame.file.split('/').at(-1)),assets);
  const previous=JSON.parse(readFileSync(new URL('../../brand/history/BRAND_LOCK.v14.19.json',import.meta.url)));
  for(const frame of previous.officialAssets.regionalWingCycle.frames){
    const bytes=readFileSync(new URL('../../brand/'+frame.file,import.meta.url));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),frame.sha256);
  }
});

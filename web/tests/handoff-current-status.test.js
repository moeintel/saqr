import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {handoffStatusProjection} from '../scripts/handoff.mjs';
import {validateHandoffStatus,handoffPriorityRows,handoffStatusContent,handoffOverviewContent,handoffActionsContent,handoffParagraphs} from '../src/ai-project/handoff-view.js';
const root=new URL('../../',import.meta.url),read=name=>readFileSync(new URL(name,root),'utf8');
const selector=JSON.parse(read('docs/software-review/content.json'));
const sourcePath=selector.payload.current_status_path,statusRaw=read(sourcePath),status=JSON.parse(statusRaw);
const adoption=JSON.parse(read(sourcePath.replace(/status\.json$/,'ADOPTION.json')));
const hash=s=>createHash('sha256').update(s).digest('hex');
const source={source_path:sourcePath,source_sha256:hash(statusRaw),selector_sha256:hash(read('docs/software-review/content.json'))};
const presentation=JSON.parse(read('docs/handoff/reader-sections.json')).status_presentation;
const current=()=>handoffStatusProjection(status,adoption,source,presentation);
const preserves=(nodes,text)=>nodes.some(n=>n.textContent===text||(n.className==='handoff-field'&&n.children.filter(child=>child.tag==='p').map(child=>child.textContent).join(' ')===text));

test('Handoff and Software Review retain the same complete adopted checklist and project coverage',()=>{
 const value=current();assert.equal(validateHandoffStatus(value),value);
 assert.deepEqual(value.done,status.current_sprint.full_checklist.done);
 assert.deepEqual(value.remaining,status.current_sprint.full_checklist.remaining);
 assert.deepEqual(value.groups,status.remaining_groups);assert.deepEqual(value.areas,status.delivery_areas);
 assert.deepEqual(JSON.parse(read('web/src/ai-project/assets/handoff/current-status.json')),value);
 assert.equal(value.canonical_ledger_sha256,status.current_sprint.canonical_ledger_sha256);
});

test('a future reviewed change updates content/counts without another manually copied checklist',()=>{
 const changed=structuredClone(status),old=changed.current_sprint.full_checklist.remaining.shift();
 changed.current_sprint.full_checklist.done.push({id:old.id,item:'Future reviewed repair',outcome:'New evidence remains literal.'});
 const updatedSource={...source,source_sha256:hash(JSON.stringify(changed))};
 const updated=handoffStatusProjection(changed,{...adoption,source_sha256:updatedSource.source_sha256},updatedSource,presentation);
 assert.equal(updated.done.length,current().done.length+1);assert.equal(updated.remaining.length,current().remaining.length-1);
 assert.equal(validateHandoffStatus(updated).done.at(-1).item,'Future reviewed repair');
 assert.equal(updated.presentation,null,'An old plain summary must not be reused after source changes');
 assert.equal(current().remaining[0].id,old.id,'source fixture is not mutated');
});

test('plain-language copy requires exact source identity and currently remaining record references',()=>{
 const good=current();assert.equal(good.presentation.source_sha256,good.source_sha256);
 for(const change of [{...good.presentation,source_sha256:'0'.repeat(64)},{...good.presentation,repairs:[{...good.presentation.repairs[0],source_ids:['UNRECOGNIZED']}]}])assert.throws(()=>validateHandoffStatus({...good,presentation:change}),/summary/);
});

test('software repairs and submission checks remain separate and preserve their source links',()=>{
 const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);}})};
 const nodes=[];const walk=n=>{nodes.push(n);n.children?.forEach(walk);};walk(handoffActionsContent(owner,current()));
 const headings=nodes.filter(n=>n.tag==='h3').map(n=>n.textContent);assert.deepEqual(headings,['Operating setup','Submission checks']);
 assert.equal(nodes.filter(n=>n['data-handoff-action']).length,3);
 assert.deepEqual(nodes.filter(n=>n['data-handoff-record-link']).map(n=>n['data-handoff-record-link']),['DEP-05','DEP-05','EVAL-01']);
 const newer={...current(),presentation:null};const fallback=[];const collect=n=>{fallback.push(n);n.children?.forEach(collect);};collect(handoffOverviewContent(owner,newer));
 assert.ok(fallback.some(n=>n.textContent==='The reviewed source has changed'));assert.ok(!fallback.some(n=>n.textContent===current().presentation.headline));
});

test('unadopted or mismatched status cannot publish a current handoff claim',()=>{
 for(const record of [{...adoption,status:'DRAFT'},{...adoption,source_sha256:'0'.repeat(64)}])assert.throws(()=>handoffStatusProjection(status,record,source),/adopted source/);
 for(const bad of [{...current(),source_path:'../private/status.json'},{...current(),done:null},{...current(),areas:[{area:'Missing its evidence'}]},{...current(),remaining:[{...current().remaining[0],next_action:''}]},{...current(),remaining:[...current().remaining,...current().remaining]}])assert.throws(()=>validateHandoffStatus(bad),/incomplete|duplicate/);
});

test('priorities show the known reading work first and never drop future unfamiliar records',()=>{
 const rows=[{id:'NEW',item:'Future requirement'},{id:'DEP-05'},{id:'EVAL-01'},{id:'DEP-07'}];
 assert.deepEqual(handoffPriorityRows(rows).map(x=>x.id),['DEP-07','EVAL-01','DEP-05','NEW']);
 assert.equal(rows[0].id,'NEW');
});

test('checklist records render as text nodes with every source fact retained',()=>{
 const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);},addEventListener(){},set innerHTML(value){throw new Error('Data became active markup');}})};
 const value=structuredClone(current());value.remaining[0].next_action='<script>literal unsafe source</script>';
 const rendered=handoffStatusContent(owner,value,'http://saqr.local');
 const nodes=[];const walk=n=>{nodes.push(n);n.children?.forEach(walk);};walk(rendered);
 assert.ok(nodes.some(n=>n.textContent==='<script>literal unsafe source</script>'));
 assert.equal(nodes.filter(n=>n['data-handoff-remaining']).length,value.remaining.length);
 assert.equal(nodes.filter(n=>n['data-handoff-done']).length,value.done.length);
 assert.equal(nodes.filter(n=>n['data-handoff-group']).length,value.groups.length);
 assert.equal(nodes.filter(n=>n['data-handoff-area']).length,value.areas.length);
 for(const a of nodes.filter(n=>n.tag==='a'))assert.equal(new URL(a.href).origin,'http://saqr.local');
});

test('the compact registers retain every complete record, business impact and required evidence',()=>{
 const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);},addEventListener(){}})};
 const value=current(),nodes=[];const walk=n=>{nodes.push(n);n.children?.forEach(walk);};walk(handoffStatusContent(owner,value,'http://saqr.local'));
 assert.equal(nodes.filter(n=>n.role==='tab').length,6);
 assert.equal(nodes.filter(n=>n.role==='tabpanel').length,6);
 assert.equal(nodes.filter(n=>n.role==='tabpanel'&&!n.hidden).length,1);
 assert.equal(nodes.filter(n=>n.role==='tabpanel'&&!n.hidden)[0].id,'handoff-register-all');
 assert.equal(nodes.filter(n=>n.tag==='table').length,6);
 for(const [rows,keys]of [[value.done,['item','outcome']],[value.remaining,['item','current','next_action','required_evidence']],[value.groups,['title','missing','impact','next_action','required_gate_evidence']],[value.areas,['area','status','limit','business_impact','next_action','required_gate_evidence']]]){
  for(const row of rows)for(const key of keys)if(row[key])assert.ok(preserves(nodes,row[key]),row.id+' / '+key);
 }
});

test('Full series is first and retains every open and recorded entry in one continuous numbered table',()=>{
 const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);},addEventListener(){}})};
 const value=current(),nodes=[];const walk=n=>{nodes.push(n);n.children?.forEach(walk);};walk(handoffStatusContent(owner,value,'http://saqr.local'));
 const tabs=nodes.filter(n=>n.role==='tab');assert.equal(tabs[0]['data-handoff-register'],'all');assert.equal(tabs[0]['aria-selected'],'true');
 const records=nodes.filter(n=>n['data-handoff-series']);
 const expected=[...handoffPriorityRows(value.remaining),...value.done];
 assert.deepEqual(records.map(n=>n['data-handoff-series']),expected.map(row=>row.id));
 assert.equal(new Set(records.map(n=>n['data-handoff-series'])).size,expected.length);
 records.forEach((record,index)=>{
  const children=[];const collect=n=>{children.push(n);n.children?.forEach(collect);};collect(record);
  assert.equal(children.find(n=>n.className==='handoff-record-serial').textContent,String(index+1).padStart(2,'0'));
  const source=expected[index];for(const key of ['item','current','next_action','required_evidence','outcome'])if(source[key])assert.ok(preserves(children,source[key]),source.id+' / '+key);
  for(const evidence of source.evidence||[])assert.ok(children.some(n=>n.tag==='a'&&n.textContent===evidence.label));
 });
});

test('Full series derives its size and numbers from the source, including future unfamiliar records',()=>{
 const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);},addEventListener(){}})};
 const value=structuredClone(current());value.presentation=null;
 value.remaining.push({id:'FUTURE-REVIEWED-RECORD',item:'Future reviewed entry',current:'Literal current position',next_action:'Literal next action',required_evidence:'Literal required evidence'});
 const before=structuredClone(value),nodes=[];const walk=n=>{nodes.push(n);n.children?.forEach(walk);};walk(handoffStatusContent(owner,value,'http://saqr.local'));
 const records=nodes.filter(n=>n['data-handoff-series']);assert.equal(records.length,value.remaining.length+value.done.length);
 assert.equal(records[value.remaining.length-1]['data-handoff-series'],'FUTURE-REVIEWED-RECORD');
 assert.equal(nodes.filter(n=>n.className==='handoff-record-serial').at(-1).textContent,String(records.length).padStart(2,'0'));
 assert.deepEqual(value,before);
});

test('paragraph formatting reconstructs exact source fields and refuses stale or changed text',()=>{
 const value=current();let split=0;
 for(const row of [...value.done,...value.remaining])for(const key of ['outcome','current','next_action','required_evidence'])if(row[key]){
  const parts=handoffParagraphs(value,row.id,key,row[key]);assert.equal(parts.join(' '),row[key]);if(parts.length>1)split++;
  assert.deepEqual(handoffParagraphs(value,row.id,key,row[key]+' changed'),[row[key]+' changed']);
 }
 assert.ok(split>0);const first=value.remaining[0];value.presentation.source_sha256='0'.repeat(64);
 assert.deepEqual(handoffParagraphs(value,first.id,'current',first.current),[first.current]);
});

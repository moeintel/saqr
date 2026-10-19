import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {collectionJobPayload} from '../src/settings-definition.js';
import {renderSettingsDialog} from '../src/settings-center.js';

const index={config_id:'cfg',configuration:{enabled:false,collection:false,live_approved:false},profiles:[{id:'auto',label:'Dubai photography',kind:'automatic_wider_web',permission:'permitted',fixture:true}]};
const values={source_id:'auto',fixture:'true',max_requests:'500',max_bytes:'134217728'};

test('automatic collection form requires no archive location or JSON manifest',()=>{
 const html=renderSettingsDialog('collection-job',{administration:{supplier_index:index,configurations:[]}});
 assert.match(html,/Automatic wider-web discovery/);
 assert.match(html,/Selection happens automatically/);
 assert.doesNotMatch(html,/archive_manifest|name="filename"|name="offset"|name="length"|type="file"/);
});

test('automatic payload contains recipe and limits, never archive records',()=>{
 const payload=collectionJobPayload({...values,archive_manifest:'malicious obsolete input'},index,'key');
 assert.deepEqual(payload,{source_id:'auto',mode:'automatic_wider_web',expected_config_id:'cfg',request_key:'key',max_requests:500,max_bytes:134217728,fixture:true});
});

test('disabled live discovery and mismatched data class block before writes',()=>{
 const live={...index,profiles:[{...index.profiles[0],fixture:false}]};
 assert.throws(()=>collectionJobPayload({...values,fixture:'false'},live,'key'),/Live collection is disabled/);
 assert.throws(()=>collectionJobPayload(values,live,'key'),/data class/);
 assert.throws(()=>collectionJobPayload({...values,max_requests:'Infinity'},index,'key'),/finite/);
});

test('saved selection is read-only, escaped and paged',()=>{
 const html=renderSettingsDialog('collection-items',{administration:{configurations:[]},id:'job',items:{total:60,offset:0,next_offset:50,items:[{work_kind:'archive',status:'inspected',url:'https://example.com/',selection:{target:'<script>bad</script>',captured_at:'2025-01-01'},result:{}}]}});
 assert.match(html,/&lt;script&gt;bad/);assert.match(html,/Next 50/);assert.match(html,/viewing them starts no collection/);
 assert.doesNotMatch(html,/<form|<textarea|<input/);
});

test('actual application submit reviews the automatic request before the API write',async()=>{
 const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 let review,writes=[];
 class FormData {constructor(){return Object.entries(values);}}
 const context=vm.createContext({FormData,collectionJobPayload,crypto:{randomUUID:()=> 'review-key'},window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],api:{startCollection:async payload=>writes.push(payload)}});
 context.capture=value=>review=value;
 vm.runInContext(app+'\nstate.administration={supplier_index:'+JSON.stringify(index)+'};reviewSettingsChange=capture;this.submit=handleSettingsSubmit;',context);
 context.submit({dataset:{settingsForm:'collection-job'}});
 assert.equal(writes.length,0);assert.match(review.detail,/selected automatically/);
 await review.operation();assert.equal(writes.length,1);assert.equal(writes[0].mode,'automatic_wider_web');assert.equal('archive_manifest' in writes[0],false);
});

test('case gap review uses the case-authorized endpoint and keeps private context outside the public job',async()=>{
 const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 let review,writes=[];
 class FormData {constructor(){return Object.entries(values);}}
 const context=vm.createContext({FormData,collectionJobPayload,crypto:{randomUUID:()=> 'case-review-key'},window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],api:{startCollection:()=>assert.fail('Case gap cannot use the unbound endpoint'),authorizeResearchCollection:async(id,payload)=>writes.push({id,payload})}});
 context.capture=value=>review=value;
 vm.runInContext(app+'\nstate.administration={supplier_index:'+JSON.stringify(index)+'};settingsDialogContext={researchGap:{case_id:"private-case",gap_key:"gap1",coverage_hash:"hash1"}};reviewSettingsChange=capture;this.submit=handleSettingsSubmit;',context);
 context.submit({dataset:{settingsForm:'collection-job'}});
 assert.equal(writes.length,0);
 await review.operation();assert.equal(writes.length,1);assert.equal(writes[0].id,'private-case');assert.equal(writes[0].payload.gap_key,'gap1');assert.equal(writes[0].payload.expected_coverage_hash,'hash1');
 assert.equal(writes[0].payload.job.mode,'automatic_wider_web');
 assert.equal('case_id' in writes[0].payload.job,false);assert.equal('gap_key' in writes[0].payload.job,false);assert.equal('archive_manifest' in writes[0].payload.job,false);
});

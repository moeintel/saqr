import test from 'node:test';
import assert from 'node:assert/strict';
import {tokenCount,tokenSubtotal,tokenDigits,formatTokens,validateTokenCounts} from '../src/components/token-counts.js';
import {renderUsageAnalyst,usageSummaryCsv} from '../src/components/usage-analyst.js';
import {renderSystemRecord} from '../src/secondary-views.js';
import {renderSettingsCenter} from '../src/settings-center.js';

const exact='18446744073709551621', formatted='18,446,744,073,709,551,621';
const call={id:'model_exact',case_id:'case_exact',case_title:'Exact fixture',agent:'research',task:'research_plan',status:'failed',input_units:'9223372036854775807',output_units:null,reasoning_units:'9007199254740993',cached_input_units:'9007199254740993',provider_total_units:'9223372036854775807',created_at:'2026-10-15T10:00:00Z',flags:[],usage_state:'partial'};
const data={totals:{calls:2,input_units:exact,output_units:'3',reported_units:'18446744073709551624',input_reports:2,output_reports:1,partial:1,reported:1,unknown:0,failed:1,retries:1},groups:{agent:[{value:'research',calls:2}],category:[{value:'Lab',calls:2,input_reports:2,output_reports:1,input_units:exact,output_units:'3'}],case_id:[],task:[],model_id:[]},daily:[],calls:[call],selected:call,lineage:[call],pagination:{offset:0,limit:50,total:2},coverage:{activation_at:null,notice:'Missing usage stays unknown.',legacy_calls:0,excluded_local_or_not_sent:0}};

test('counts exceed Number/SQLite boundaries without losing a digit',()=>{
 for(const value of ['0','9007199254740991','9007199254740992','9007199254740993','9223372036854775807',exact]){
  assert.equal(tokenDigits(value),value);assert.equal(tokenCount(value),BigInt(value));
 }
 assert.equal(tokenDigits(tokenSubtotal('9223372036854775807','9223372036854775807','7')),exact);
 assert.equal(formatTokens(exact),formatted);
 assert.equal(tokenCount(123),123n);
});
test('unknown-only and known-zero subtotals remain different',()=>{
 assert.equal(tokenSubtotal(null,undefined),null);
 assert.equal(tokenSubtotal(null,'0'),0n);
 assert.equal(tokenSubtotal('3',null),3n);
 assert.equal(formatTokens(null),'Not reported');assert.equal(formatTokens('0'),'0');
});
test('unsafe or malformed counts never silently become zero or rounded integers',()=>{
 for(const value of [Number.MAX_SAFE_INTEGER+1,1.5,-1,true,'1e20','01','-1','1.0',' 1','<script>'])assert.throws(()=>tokenCount(value),RangeError);
 assert.throws(()=>validateTokenCounts({selected:{input_units:Number.MAX_SAFE_INTEGER+1}}),RangeError);
});
test('UI details, full titles and grouped subtotals stay exact',()=>{
 const page=renderUsageAnalyst({data,selectedId:call.id});
 assert.ok(page.includes('title="'+formatted+'"'));
 assert.ok(page.includes('18,446,744,073,709,551,624'));
 assert.ok(page.includes('9,223,372,036,854,775,807'));
 assert.ok(page.includes('9,007,199,254,740,993'));
 assert.match(page,/Not reported/);assert.match(page,/1 explicit retries/);
 assert.doesNotMatch(page,/NaN|Infinity/);
});
test('CSV retains exact decimal strings and unknown coverage',()=>{
 const csv=usageSummaryCsv(data);
 assert.ok(csv.includes('"Reported input tokens","'+exact+'"'));
 const unknown=structuredClone(data);unknown.totals.output_reports=0;
 assert.match(usageSummaryCsv(unknown),/"Reported output tokens","Not reported"/);
 assert.match(csv,/"Explicit retries","1"/);
});
test('bad numeric payload renders unavailable and export refuses it',()=>{
 const bad=structuredClone(data);bad.totals.input_units=Number.MAX_SAFE_INTEGER+1;
 const page=renderUsageAnalyst({data:bad});
 assert.match(page,/Token counts could not be read exactly/);
 assert.match(page,/does not mean zero tokens/);assert.match(page,/ua-placeholder-metrics/);assert.doesNotMatch(page,/<strong[^>]*>0<\/strong>|Export totals/);
 assert.throws(()=>usageSummaryCsv(bad),RangeError);
});
test('other existing token displays consume decimal strings without rounding',()=>{
 const record={case:{id:'case_exact',title:'Fixture'},model_calls:[{...call,model_id:'fixture',prompt_version:'v1'}]};
 assert.ok(renderSystemRecord(record).includes('9223372036854775807'));
 const page=renderSettingsCenter({section:'operations',roles:['buyer'],systemRecord:record});
 assert.ok(page.includes('9223372036854775807'));
 assert.doesNotMatch(page,/9223372036854776000/);
});

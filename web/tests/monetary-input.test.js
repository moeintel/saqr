import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {decodeValue,buildCasePayload} from '../src/requests/form.js';
import {requirementText} from '../src/cases/presentation.js';
import {requirementRow,renderTab} from '../src/cases/workspace.js';
import {renderWorkingSheet} from '../src/agents/working-sheet.js';
import {renderResearchReport} from '../src/agents/research-report.js';
import {requirementChanges,renderSharedRequirementReview} from '../src/cases/brief-chat.js';

for(const value of ['160000.25','9007199254740993.01','9007199254740993','0','0.00','-0.00','-1.005','0.00000000000000000001','1'+'0'.repeat(99)])for(const currency of ['AED','USD'])test(`${currency} ${value} remains exact through input and JSON`,()=>{
  const result=decodeValue(value,{value_type:'money',unit:`${currency} / hour`,tolerance:'0.00000000000000000001'});
  assert.deepEqual(JSON.parse(JSON.stringify(result)),{value,value_type:'money',currency,unit:'hour',tolerance:'0.00000000000000000001'});
});
for(const value of [' 1','1 ','1e-330','1,000','AED 1','NaN','Infinity','1'.repeat(101),'١'])test(`Money rejects ${JSON.stringify(value)}`,()=>assert.throws(()=>decodeValue(value,{value_type:'money',unit:'AED'})));
test('missing currency remains explicitly unresolved; tolerance stays exact',()=>{
  assert.deepEqual(decodeValue('0.01',{value_type:'money'}),{value:'0.01',value_type:'money',currency:null,unit:null});
  assert.throws(()=>decodeValue('1',{value_type:'money',unit:'$',tolerance:'1e-7'}));
  assert.throws(()=>decodeValue('1',{value_type:'money',unit:'AED',tolerance:'-1'}));
  assert.throws(()=>decodeValue('1',{value_type:'money',unit:'AED',tolerance:'-0.00000000000000000001'}));
  assert.equal(decodeValue('1',{value_type:'money',unit:'AED',tolerance:'-0.00'}).tolerance,'-0.00');
});
test('ordinary nonfinancial inputs retain their types while ambiguous loss is rejected',()=>{
  for(const [raw,value] of [['5',5],['2.5',2.5],['true',true],['false',false],['ROS 2', 'ROS 2']])assert.equal(decodeValue(raw).value,value);
  assert.equal(decodeValue('5',{value_type:'text'}).value,'5');
  assert.throws(()=>decodeValue('9007199254740993'));
  assert.throws(()=>decodeValue('0.123456789012345678901'));
});
const money={key:'price',label:'Hourly rate',value:'9007199254740993.01',currency:'AED',value_type:'money',unit:'hour',operator:'lte',mandatory:true,tolerance:'0.01'};

test('native lifecycle form preserves existing controls and exposes native source bindings',()=>{
  const html=renderTab({status:'active',evidence:[],suppliers:[{id:'s',name:'Supplier'}],documents:[{id:'d',supplier_id:'s',filename:'Source.txt'}],quotations:[{id:'q',supplier_id:'s',revision:2}],completion:{tco:{components:[{key:'maintenance',label:'Maintenance',period:'annual'}]}}},'evidence');
  assert.match(html,/name="amount" type="text" inputmode="decimal"/);
  assert.match(html,/name="quotation_id"/);assert.match(html,/value="q"/);
  assert.match(html,/name="document_id"/);assert.match(html,/value="d"/);
  assert.match(html,/No verified native origin/);assert.match(html,/Unverified documentary record/);
  assert.equal((html.match(/name="observed_at" type="date"/g)||[]).length,2);
});

for(const amount of ['0','0.000000000000000001','0.10000000000000001','9007199254740993.12'])test(`native lifecycle submit retains exact ${amount} and current-source identity`,async()=>{
  const script=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  const values={supplier_id:'s',quotation_id:'q',document_id:'d',component:'maintenance',currency:'AED',amount,included:'false',evidence_status:'supported',source_label:'Retained native source',passage:'Complete supplier statement',observed_at:'2026-01-01'};
  const saved=[];class FormData{get(key){return values[key]??null;}}
  const context=vm.createContext({decodeValue,FormData,window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],api:{addEvidence:async(id,payload)=>saved.push(payload)}});
  vm.runInContext(script+'\nstate.current={id:"case",evidence:[],documents:[{id:"d",supplier_id:"s"}],quotations:[{id:"q",supplier_id:"s",revision:2}],completion:{tco:{components:[{key:"maintenance",period:"annual"}]}}};mutation=async(button,form,operation)=>operation();refreshCurrent=async()=>{};toast=()=>{};this.submit=contentSubmit;',context);
  await context.submit({preventDefault(){},target:{id:'lifecycle-cost-form',dataset:{},classList:{contains:()=>false}}});
  assert.equal(saved.length,1);assert.equal(saved[0].value.amount,amount);assert.equal(typeof saved[0].value.amount,'string');
  assert.equal(saved[0].document_id,'d');assert.equal(saved[0].scope,'offer:q');
  assert.equal(saved[0].observed_at,'2026-01-01T00:00:00+00:00');
  values.quotation_id='old-quote';await assert.rejects(()=>context.submit({preventDefault(){},target:{id:'lifecycle-cost-form',dataset:{},classList:{contains:()=>false}}}),/current quotation/);
  assert.equal(saved.length,1);
  values.quotation_id='q';values.included='';values.currency='';
  await context.submit({preventDefault(){},target:{id:'lifecycle-cost-form',dataset:{},classList:{contains:()=>false}}});
  assert.equal(saved[1].value.included_in_offer,null);assert.equal(saved[1].value.currency,null);
});
test('shared descriptions retain amount currency basis operator and tolerance once',()=>{
  const text=requirementText(money);
  assert.equal(text,'Hourly rate: ≤ AED 9007199254740993.01 / hour (absolute tolerance 0.01)');
  assert.equal((text.match(/AED/g)||[]).length,1);assert.equal((text.match(/hour\b/g)||[]).length,1);
  assert.equal(requirementText({...money,currency:null,tolerance:null}),'Hourly rate: ≤ currency unknown 9007199254740993.01 / hour');
  assert.equal(requirementText({key:'capacity',label:'Capacity',value:5,unit:'kg',operator:'gte'}),'Capacity: ≥ 5 kg');
});
test('Brief working sheet uses the shared Money description',()=>{
  const html=renderWorkingSheet({requirements:{requirements:[money]},questions:[]},'brief');
  assert.match(html,/AED 9007199254740993\.01 \/ hour/);assert.doesNotMatch(html,/9007199254740994/);
});
test('requirement controls retain exact Money strings and reuse the existing Unit field',()=>{
  const html=requirementRow(money);
  assert.match(html,/value="AED \/ hour"/);assert.match(html,/value="9007199254740993\.01"/);
  assert.match(html,/value="money" selected/);assert.match(html,/data-field="tolerance" value="0\.01"/);
});
test('currency-only revision is a material reviewed change',()=>{
  const result=requirementChanges([money],[{id:'fact',key:'price',requirement:{...money,currency:'USD'}}]);
  assert.equal(result.changed.length,1);assert.deepEqual(result.changed[0].fields,['currency']);
});
test('intake answers preserve Money metadata rather than coercing Number',()=>{
  const interpretation={description:'Authored data',language:'en',unresolved_questions:[{key:'price',label:'Rate',value_type:'money',currency:'AED',unit:'hour',mandatory:true,operator:'lte'}]};
  const payload=buildCasePayload(interpretation,{title:'Test',category:'Equipment',jurisdiction:'UAE',requirements:[],answers:['9007199254740993.01'],mandate:{allowed_actions:[],allowed_recipients:[]},completion:{}});
  assert.equal(payload.requirements[0].value,'9007199254740993.01');assert.equal(payload.requirements[0].currency,'AED');assert.equal(payload.requirements[0].unit,'hour');
});
test('Research expected currency is display-only and never copied into the actual fact',()=>{
  const report={status:'partial',review:{status:'pending'},request:{goal:'Authored',area:'UAE',source_mode:'saved',brief_version:1,allowance:{limits:{max_requests:12}},unknowns:[]},
    suppliers:[{reference:'S1',name:'Fixture',origin:'saved',observed_at:null,reason:'Unknown',area:'UAE',status:'Unknown',gaps:[],ranking:'No qualification',service_evidence:'Source',questions:[],requirement_checks:[{requirement_key:'req:price',label:'Rate',mandatory:true,operator:'lte',expected:money.value,expected_value_type:'money',expected_currency:'AED',expected_tolerance:'0.00000000000000000001',unit:'hour',actual:null,status:'unknown',reason:'Money screen stays Unknown'}]}],
    requirement_screening:{status:'current'},requirements:[],coverage:{checkpoint:{pools:{}},activities:[],limitations:[]},recommendation:{next_step:'Review',reason:'Unknown',handover_available:false}};
  const html=renderResearchReport(report);assert.match(html,/At most AED 9007199254740993\.01 \/ hour \(absolute tolerance 0\.00000000000000000001\)/);assert.match(html,/<td>Unknown/);assert.match(html,/Money screen stays Unknown/);
});
test('active Money entry paths call the shared decoder; no private Number coercion remains',()=>{
  for(const file of ['../src/app.js','../src/cases/goal-first.js'])assert.match(readFileSync(new URL(file,import.meta.url),'utf8'),/decodeValue/);
  const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');
  assert.doesNotMatch(source,/type==='number'\?Number\(raw\)/);
});

test('the legacy Brief review, current instruction, revision history and supplier RFQ keep Money meaning',()=>{
  const data={id:'case',title:'Fixture',description:'Authored case',category:'Equipment',jurisdiction:'UAE',status:'active',active_requirement_version:2,
    requirements:{requirements:[money]},current_requirements:[money],original_requirements:[{...money,currency:'USD'}],
    requirement_versions:[{version:1,requirements:[{...money,currency:'USD'}]},{version:2,requirements:[money],correction_note:'Currency corrected'}],
    suppliers:[{id:'supplier',name:'Fixture'}],quotations:[],evidence:[],questions:[],documents:[],messages:[],drafts:[],activity:[],agent_analyses:[],
    mandate:{allowed_actions:[],allowed_recipients:[]},completion:{minimum_comparable_quotes:1}};
  const brief=renderTab(data,'agent-brief');assert.match(brief,/≤ AED 9007199254740993\.01 \/ hour \(absolute tolerance 0\.01\)/);
  const desk=renderTab(data,'desk');assert.match(desk,/USD 9007199254740993\.01/);assert.match(desk,/AED 9007199254740993\.01/);
  const supplier=renderTab(data,'suppliers','supplier');assert.match(supplier,/Hourly rate: ≤ AED 9007199254740993\.01 \/ hour/);
});

test('explicit nonfinancial numeric and Boolean fields retain their accepted validation',()=>{
  assert.throws(()=>decodeValue('true',{value_type:'number'}));
  assert.throws(()=>decodeValue('5',{value_type:'boolean'}));
  assert.equal(decodeValue('true',{value_type:'boolean'}).value,true);
  assert.equal(decodeValue('5',{value_type:'number'}).value,5);
});

for(const unit of ['day','hour'])test(`unknown currency cannot be fabricated from the ${unit} basis`,()=>{
  const control=requirementRow({...money,currency:null,unit});assert.match(control,new RegExp(`value=" / ${unit}"`));
  const decoded=decodeValue('5.00',{value_type:'money',unit:' / '+unit});
  assert.equal(decoded.currency,null);assert.equal(decoded.unit,unit);assert.equal(decoded.value,'5.00');
  const payload=buildCasePayload({description:'Fixture',unresolved_questions:[{key:'price',label:'Price',value_type:'money',currency:null,unit,mandatory:true,operator:'lte'}]},
    {title:'Fixture',category:'Test',jurisdiction:'UAE',requirements:[],answers:['5.00'],mandate:{allowed_actions:[],allowed_recipients:[]},completion:{}});
  assert.equal(payload.requirements[0].currency,null);assert.equal(payload.requirements[0].unit,unit);
});

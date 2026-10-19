import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderDirectory,directoryDefaults,directoryPayload} from '../src/directory.js';
const template=JSON.parse(readFileSync(new URL('../../config/internal-directory-template.json',import.meta.url)));
const principal={id:'owner',roles:['buyer']};
test('all 157 template fields use unchanged names and keyboard help',()=>{
 let count=0;
 for(const sheet of template.sheets){
  const html=renderDirectory({...directoryDefaults(),loaded:true,template,kind:sheet.name,editing:{}},{principal});
  for(const f of sheet.fields){assert.ok(html.includes(`data-directory-field="${f.name.replaceAll('&','&amp;')}"`),f.name);count++;}
  assert.match(html,/role="tooltip"/);assert.match(html,/Save record/);
 }
 assert.equal(count,157);
});
test('prices stay exact strings and edited references discard stale bindings',()=>{
 const inputs=[{dataset:{directoryField:'Unit Price'},value:'123.000000000000001'}, {dataset:{directoryField:'Evidence ID'},value:'NEW-EV'}, {dataset:{directoryField:'Valid Until'},value:''}];
 const meta={directory_principals:{value:'owner; reader'},directory_case:{value:''},directory_evidence:{value:''},directory_quotation:{value:'quote-1'}};
 const body=directoryPayload({querySelectorAll:()=>inputs,elements:{namedItem:n=>meta[n]}},{version:4,references:{'Evidence ID':'canonical-old'},fields:{'Evidence ID':'OLD-EV'}},'Offers','fixture');
 assert.equal(body.fields['Unit Price'],'123.000000000000001');assert.equal(body.fields['Valid Until'],null);
 assert.deepEqual(body.references,{});assert.equal(body.data_label,'development_fixture');assert.equal(body.expected_version,4);
});
test('readers inspect without edit controls; fixture state and escaping remain visible',()=>{
 const html=renderDirectory({...directoryDefaults(),loaded:true,template,items:[{id:'x',kind:'Suppliers',reference:'S1',version:1,owner_id:'owner',access_scope:'Restricted',unresolved:[],fields:{'Supplier Name':'<img src=x onerror=alert(1)>'}}]},{principal:{id:'reader',roles:['researcher']},dataClass:'fixture'});
 assert.match(html,/FICTIONAL FIXTURES/);assert.match(html,/&lt;img/);assert.ok(!html.includes('data-directory-action="edit"'));assert.ok(!html.includes('data-directory-action="new"'));
});

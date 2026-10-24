import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {authorityPayload} from '../src/cases/authority.js';
import {personaDialog,PERSONAS} from '../src/agents/personas.js';
const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
const controller=source.slice(source.indexOf('function selectBadgeLimitSection'),source.indexOf('\nfunction renderBadgeContext'));
function harness({invalid=false,reject=false}={}){
 const errors={hidden:true,textContent:''},feedback={},sections=['actions','recipients','limits','comparison'].map(key=>({dataset:{badgeLimitSection:key},hidden:key!=='limits'}));
 const tabs=sections.map(el=>({dataset:{badgeLimitTab:el.dataset.badgeLimitSection},setAttribute(name,value){this[name]=value;}}));
 const field={willValidate:true,checkValidity:()=>!invalid,closest:()=>sections[0],reportValidity(){this.reported=true;},isConnected:true,disabled:false};
 const submit={isConnected:true,disabled:false,focus(){this.focused=true;}};
 const panel={querySelectorAll:selector=>selector==='[data-badge-limit-section]'?sections:selector==='[data-badge-limit-tab]'?tabs:[field,submit],querySelector:selector=>selector==='.badge-control-feedback'?feedback:submit,setAttribute(){},removeAttribute(){}};
 const host={innerHTML:''},record={id:'saved',active_authority_version:3,mandate:{operating_budget:'10'},completion:{price_weight:2}};
 const form={elements:[field],querySelector:()=>errors,data:new FormData()};
 for(const [key,value] of Object.entries({recipient_mode:'case',max_follow_ups:'2',max_negotiation_rounds:'1',minimum_qualified_suppliers:'3',minimum_comparable_quotes:'2',operating_budget:'25',price_weight:'2',tco_years:'',tco_components:'',reason:'Reviewed limits'}))form.data.set(key,value);
 form.data.append('allowed_action','compare_offers');
 const writes=[],state={busy:false};let refreshes=0;
 const context={badgeControlBusy:false,badgeControlCase:record,badgeControlDirty:true,badgePopoutReturnFocus:{dataset:{infoAgent:'comparison'}},state,$:id=>id==='agent-badge-popout'?panel:host,authorityPayload:(form,record)=>authorityPayload(form.data,record),renderBadgeAuthorityEditor:record=>`version ${record.active_authority_version}`,api:{async reviseAuthority(id,payload){writes.push({id,payload});if(reject)throw Error('Authority changed; reload current limits.');return{authority_version:4,case:{...record,active_authority_version:4}};}},refreshCases:async()=>{refreshes++;}};
 vm.runInNewContext(controller+'\nthis.save=saveBadgeAuthority;',context);
 return{...context,form,field,submit,errors,feedback,sections,tabs,writes,host,get refreshes(){return refreshes;}};
}
test('saving retains hidden-section fields and uses the existing versioned endpoint',async()=>{
 const h=harness();await h.save(h.form);
 assert.equal(h.writes.length,1);const {id,payload}=h.writes[0];assert.equal(id,'saved');assert.equal(payload.expected_version,3);assert.equal(payload.mandate.purchase_authority,false);
 assert.equal(payload.mandate.operating_budget,'25');assert.equal(payload.mandate.max_follow_ups,2);assert.equal(payload.completion.minimum_qualified_suppliers,3);assert.equal(payload.reason,'Reviewed limits');
 assert.equal(h.feedback.textContent,'Saved version 4.');assert.equal(h.refreshes,1);assert.equal(h.state.busy,false);assert.equal(h.submit.disabled,false);assert.equal(h.submit.focused,true);
});
test('invalid fields in another section are revealed and reported before a write',async()=>{
 const h=harness({invalid:true});await h.save(h.form);
 assert.equal(h.writes.length,0);assert.equal(h.sections[0].hidden,false);assert.equal(h.sections[2].hidden,true);assert.equal(h.tabs[0]['aria-pressed'],'true');assert.equal(h.field.reported,true);
});
test('a stale-version rejection preserves the draft and unlocks the same controls',async()=>{
 const h=harness({reject:true});await h.save(h.form);
 assert.equal(h.errors.hidden,false);assert.match(h.errors.textContent,/reload current limits/);assert.equal(h.form.data.get('reason'),'Reviewed limits');assert.equal(h.host.innerHTML,'');assert.equal(h.field.disabled,false);assert.equal(h.state.busy,false);assert.equal(h.refreshes,0);
});
test('compact avatar editing keeps every existing choice and a role symbol without disclosures',()=>{
 const html=personaDialog({stage:'research',name:'Market Research Agent'},{agent_personas:{research:'gen-7'}},true);
 assert.equal((html.match(/data-persona-choice=/g)||[]).length,PERSONAS.length+1);assert.match(html,/data-persona-choice="gen-7"[^>]*aria-pressed="true"/);assert.match(html,/Choose avatar/);assert.match(html,/Use role symbol/);assert.doesNotMatch(html,/<details|<summary|PERSONAL APPEARANCE/);
});

test('closing a panel after the badge rerenders collapses and focuses the replacement trigger',()=>{
 const start=source.indexOf("badgePopout.addEventListener('close',()=>{"),end=source.indexOf('\n  });',start)+6;
 const handlerSource=source.slice(start,end);
 for(const connected of [false,true]){
  const trigger=()=>({dataset:{badgePopout:'autonomy',infoAgent:'research'},isConnected:true,expanded:'true',setAttribute(name,value){if(name==='aria-expanded')this.expanded=value;},focus(options){this.focused=options;}});
  const original=trigger();original.isConnected=connected;
  const replacement=connected?original:trigger();let close;
  vm.runInNewContext(handlerSource,{badgePopout:{addEventListener(name,handler){assert.equal(name,'close');close=handler;}},badgePopoutReturnFocus:original,$:()=>({querySelector:()=>replacement})});
  close();assert.equal(original.expanded,'false');assert.equal(replacement.expanded,'false');
  assert.equal(replacement.focused.preventScroll,true);
  if(!connected)assert.equal(original.focused,undefined);
 }
});

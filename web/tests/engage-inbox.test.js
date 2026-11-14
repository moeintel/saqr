import test from 'node:test';
import assert from 'node:assert/strict';
import {createEngageInbox,groupEngageThreads,renderQuotationRegister} from '../src/engage/inbox.js';
import {renderWorkspaceNavigation} from '../src/components/workspace-shell.js';

test('Engage groups case-bound threads using recorded supplier identity or exact case ID',()=>{
  const supplier = ['falcon','falcon','falcon.example'];
  const sameLabel = ['falcon-2','falcon','other-falcon.example'];
  const rows = [
    {id:'1',case_id:'a',case_title:'Robot arms',supplier_name:'Falcon',supplier_group:supplier},
    {id:'2',case_id:'b',case_title:'Test bench',supplier_name:'Falcon',supplier_group:supplier},
    {id:'3',case_id:'b',case_title:'Test bench',supplier_name:'Falcon',supplier_group:sameLabel},
  ];
  const sizes = group => groupEngageThreads(rows,group).map(lane=>lane.items.map(item=>item.id));
  assert.deepEqual(sizes('supplier'),[['1','2'],['3']]);
  assert.deepEqual(sizes('case'),[['1'],['2','3']]);
});

test('Quotations renders offer rows with distinct source, revision and decision destinations',()=>{
  const item={case_id:'robot',case_title:'Research <robot> arms',case_reference:'PR-001'};
  const cedar={id:'cedar2',serial_number:2,revision:2,currency:'AED',quoted_grand_total:'145950',
    lead_time_days:35,source_message_id:'cedar-reply',validity:{status:'valid',effective_valid_until:'2026-12-14T13:00:00+00:00'}};
  const falcon={id:'falcon1',serial_number:3,revision:1,currency:'AED',unit_price:'100',
    validity:{status:'unresolved',reason:'Conflicting dates'}};
  const markup=renderQuotationRegister([
    {...item,supplier_id:'cedar',supplier_name:'Cedar',offer:cedar},
    {...item,supplier_id:'falcon',supplier_name:'Falcon',offer:falcon},
  ],'fixture');
  assert.equal((markup.match(/<tr id="engage-offer-/g)||[]).length,2);
  assert.match(markup,/AED 145,950/);
  assert.match(markup,/35 days/);
  assert.match(markup,/Total unstated.*AED 100 \/ unit/s);
  assert.match(markup,/thread=cedar&amp;record=cedar-reply&amp;data_class=fixture">Original reply/);
  assert.match(markup,/supplier=cedar&amp;quotation=cedar2" data-offer-history="cedar2">Revisions/);
  assert.equal((markup.match(/case=robot&amp;view=decision">Decision/g)||[]).length,2);
  assert.match(markup,/Reply unlinked/);
  assert.match(markup,/Research &lt;robot&gt; arms/);
  assert.match(markup,/title="Conflicting dates">Needs clarification/);
});

test('the sidebar nests Quotations under Engage and preserves separate Suppliers and Knowledge destinations',()=>{
  const markup=renderWorkspaceNavigation({project:true});
  const folders=markup.split('id="engage-folders"')[1].split('</div>')[0];
  assert.match(folders,/id="quotations-nav"[^>]+href="\/\?view=engage&amp;folder=quotations"/);
  assert.doesNotMatch(folders,/id="suppliers-nav"|id="knowledge-nav"/);
  assert.match(markup,/id="suppliers-nav"[^>]+href="\/\?view=suppliers"/);
  assert.match(markup,/id="knowledge-nav"[^>]+href="\/\?view=knowledge"/);
});

test('Engage explains missing review notes and draft wording without submitting either',async()=>{
  const handlers=new Map();
  const list={innerHTML:'',querySelectorAll:()=>[]};
  const reader={innerHTML:''};
  const dom={'.engage-search':{},'#engage-queue-title':{},'.engage-thread-list':list,
    '#engage-result-count':{},'.engage-reader':reader};
  const root={
    querySelector:selector=>dom[selector],
    querySelectorAll:()=>[],
    addEventListener:(type,handler)=>handlers.set(type,handler),
  };
  const row={id:'falcon',case_id:'robot',case_title:'Robot arms',supplier_id:'falcon',
    supplier_name:'Falcon',supplier_group:['falcon']};
  const thread={...row,case_reference:'PR-001',messages:[],quotations:[],drafts:[],can_write:true};
  dom['.engage-timeline']={scrollTop:0,scrollHeight:0};
  const inbox=createEngageInbox(root,{
    api:{
      engageInbox:async()=>({items:[row],total:1,counts:{replies_needing_review:0}}),
      engageThread:async()=>thread,
      reviewMessage:async()=>assert.fail('An empty note must not be submitted'),
      saveEngageDraft:async()=>assert.fail('An empty draft must not be submitted'),
    },
    canNavigate:()=>true,onNavigation:()=>{},onCount:()=>{},
    busy:value=>{assert.equal(value,undefined);return false;},
  });
  await inbox.open();

  for (const [id,name,value,maxLength,expected] of [
    ['engage-review','note',' x ',1000,'Enter a review note of at least three characters.'],
    ['engage-compose','body','   ',20000,'Enter wording for this draft.'],
  ]) {
    const attributes=new Map();
    let focused=false, prevented=false;
    const field={value,maxLength,focus:()=>{focused=true;},
      removeAttribute:key=>attributes.delete(key),setAttribute:(key,val)=>attributes.set(key,val)};
    const alert={hidden:true};
    await handlers.get('submit')({
      target:{id,elements:{[name]:field},querySelector:()=>alert},
      preventDefault:()=>{prevented=true;},
    });
    assert.equal(alert.textContent,expected);
    assert.equal(alert.hidden,false);
    assert.equal(attributes.get('aria-invalid'),'true');
    assert.ok(focused && prevented);
  }
});

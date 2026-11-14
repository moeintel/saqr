import test from 'node:test';
import assert from 'node:assert/strict';
import {renderTab} from '../src/cases/workspace.js';
import {createEngageInbox} from '../src/engage/inbox.js';

const data = {
  id:'lighting', title:'Lighting Procurement', status:'active', data_label:'development_fixture',
  requirements:{requirements:[]}, suppliers:[{id:'first-supplier',name:'First Supplier'}, {id:'second-supplier',name:'Second Supplier'}],
  evidence:[], quotations:[], documents:[], drafts:[],
  messages:[
    {id:'first-supplier-reply',supplier_id:'first-supplier',subject:'Delivery and service clarification',direction:'inbound',status:'needs_review'},
    {id:'second-supplier-offer',supplier_id:'second-supplier',subject:'Itemized quotation',direction:'inbound',status:'reviewed'},
    {id:'second-supplier-reply',supplier_id:'second-supplier',subject:'Delivery and service clarification',direction:'inbound',status:'needs_review'},
  ],
};

test('the specialist identifies both suppliers and links their exact replies into Engage', () => {
  const html=renderTab(data,'agent-outreach');
  assert.match(html,/thread=first-supplier&amp;record=first-supplier-reply&amp;data_class=fixture&amp;case_id=lighting" data-open-engage-thread.*First Supplier · Supplier reply/);
  assert.match(html,/thread=second-supplier&amp;record=second-supplier-reply&amp;data_class=fixture&amp;case_id=lighting" data-open-engage-thread.*Second Supplier · Supplier reply/);
  assert.match(html,/Prepare wording/);
  assert.match(html,/Record a supplier reply/);
  assert.doesNotMatch(html,/message-review-form|id="message-form"/);
  const selected=renderTab(data,'agent-outreach','first-supplier');
  assert.doesNotMatch(selected,/thread=second-supplier/);
});

test('an exact case link opens its supplier even before any inbox activity exists', async () => {
  const nodes={'.engage-search':{}, '#engage-queue-title':{}, '.engage-thread-list':{},
    '#engage-result-count':{}, '.engage-reader':{querySelector:()=>null}, '.engage-timeline':{scrollHeight:0}};
  const root={querySelector:key=>nodes[key],querySelectorAll:()=>[],addEventListener:()=>{}};
  const calls=[];
  const inbox=createEngageInbox(root,{
    api:{
      engageInbox:async()=>({items:[],total:0,counts:{replies_needing_review:0}}),
      engageThread:async(caseId,supplierId)=>{
        calls.push([caseId,supplierId]);
        return {case_id:caseId,supplier_id:supplierId,supplier_name:'Second Supplier',
          case_reference:'PR-001',case_title:data.title,messages:[],quotations:[],drafts:[],can_write:true};
      },
    },
    onNavigation:()=>{},onCount:()=>{},
  });
  await inbox.open('inbox',{caseId:'lighting',selected:'second-supplier',dataClass:'fixture'});
  assert.deepEqual(calls,[['lighting','second-supplier']]);
  assert.match(nodes['.engage-reader'].innerHTML, /<h2>Second Supplier<\/h2>/);
  assert.match(nodes['.engage-reader'].innerHTML, /data-compose-reply>Reply/);
});

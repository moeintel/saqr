import test from 'node:test';
import assert from 'node:assert/strict';
import {createEngageInbox} from '../src/engage/inbox.js';

const createdAt = '2026-11-14T14:00:00Z';
const incoming = {id:'incoming', direction:'inbound', status:'needs_review', body:'Please confirm pickup.', created_at:createdAt};
const draft = {id:'latest', surface:'clarification', body:'Thanks. Could you confirm Monday?', updated_at:createdAt};
const olderDraft = {...draft, id:'older'};

async function renderDock({messages = [incoming], drafts = [draft], canWrite = true} = {}) {
  const row = {id:'northline', case_id:'transport', supplier_id:'northline',
    supplier_name:'Northline', case_title:'Field Sampling Transport', supplier_group:['northline']};
  const nodes = {'.engage-search':{}, '#engage-queue-title':{}, '.engage-thread-list':{},
    '#engage-result-count':{}, '.engage-reader':{}, '.engage-timeline':{scrollHeight:0}};
  const root = {
    querySelector: key=>nodes[key],
    querySelectorAll: ()=>[],
    addEventListener: ()=>{},
  };
  const inbox = createEngageInbox(root,{
    api:{
      engageInbox:async()=>({items:[row],total:1,counts:{replies_needing_review:messages.length}}),
      engageThread:async()=>({...row,case_reference:'PR-007',messages,drafts,quotations:[],can_write:canWrite}),
    },
    onNavigation:()=>{}, onCount:()=>{},
  });
  await inbox.open();
  return nodes['.engage-reader'].innerHTML.split('<footer class="engage-dock">')[1];
}

test('pending reply and latest saved draft appear together, with older drafts still available', async () => {
  const dock = await renderDock({drafts:[draft,olderDraft]});
  const [actions, picker] = dock.split('<details');
  assert.match(actions, /class="chat-choice-card" aria-label="Open items"/);
  assert.match(actions, /data-review="incoming"><span><strong>Review reply/);
  assert.match(actions, /data-edit-draft="latest"><span><strong>Continue draft/);
  assert.doesNotMatch(actions, /data-edit-draft="older"|data-compose-reply/);
  assert.match(picker, /Saved drafts \(1\)/);
  assert.match(picker, /data-edit-draft="older"/);
  assert.doesNotMatch(picker, /data-edit-draft="latest"/);
});

test('single actions and read-only draft access keep their existing affordances', async () => {
  const draftOnly = await renderDock({messages:[]});
  assert.match(draftOnly, /engage-primary"[^>]+data-edit-draft="latest">Continue draft/);
  assert.doesNotMatch(draftOnly, /data-review|<details/);
  const reviewOnly = await renderDock({drafts:[]});
  assert.match(reviewOnly, /data-review="incoming">Review reply/);
  assert.doesNotMatch(reviewOnly, /data-edit-draft/);
  const readOnly = await renderDock({canWrite:false});
  assert.match(readOnly, /data-edit-draft="latest">View draft/);
  assert.doesNotMatch(readOnly, /data-review|Continue draft/);
  assert.match(await renderDock({messages:[],drafts:[]}), /data-compose-reply>Reply/);
});

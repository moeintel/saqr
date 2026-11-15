import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAgentHeader} from '../src/agents/workspace.js';
import {renderTab} from '../src/cases/workspace.js';

const item = {
  id:'case-network', title:'Network Equipment Procurement', jurisdiction:'Abu Dhabi, UAE',
  status:'decision_ready', requirements:{requirements:[]}, suppliers:[], documents:[],
  evidence:[], quotations:[], questions:[], messages:[],
  latest_decision_package:{status:'decision_ready',is_stale:false,recommendation:{},comparison:[]},
};

test('ready decision is reachable above chat in every specialist', () => {
  for (const stage of ['brief','research','qualification','comparison','outreach']) {
    const html=renderTab(item,'agent-'+stage);
    const header=html.indexOf('Network Equipment Procurement');
    const action=html.indexOf('class="agent-next-action" data-view="decision">Review decision');
    const chat=html.indexOf('class="agent-focus-layout unified-chat-layout');
    assert.ok(header>=0&&header<action&&action<chat,stage);
  }
});

test('saved reply, brief and stopped-case controls keep their native destinations', () => {
  const pending={...item,data_label:'development_fixture',suppliers:[{id:'supplier-network'}],
    messages:[{id:'reply',supplier_id:'supplier-network',direction:'inbound',status:'needs_review'}]};
  assert.match(renderAgentHeader(pending,'comparison'),
    /class="agent-next-action" href="[^"]*thread=supplier-network&amp;record=reply[^"]*case_id=case-network" data-open-engage-thread>Review supplier reply/);
  assert.match(renderAgentHeader({...pending,status:'stopped'},'outreach'),
    /class="agent-next-action" data-view="evidence">Review saved evidence/);
  const goal={...item,goal_first:{draft_version:1,confirmed_requirement_version:null}};
  assert.match(renderAgentHeader(goal,'brief',{}, {}, {inlineBrief:true}),
    /class="agent-next-action" data-goal-action="requirements">Review the brief/);
});

test('the inline fallback opens a review surface without dispatch', () => {
  const html=renderAgentHeader({...item,status:'active',latest_decision_package:null},'qualification');
  assert.match(html,/class="agent-next-action" data-agent-section="agent-work-tools">Review supplier checks/);
  assert.doesNotMatch(html,/data-action="continue"|data-action="qualify"/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { badgeConnections, renderAgentBadgeDetails } from '../src/agents/badges.js';
import { agentPortfolio, renderSourcingDesk } from '../src/cases/desk.js';
import { PERSONAS } from '../src/agents/personas.js';

const cases = [{
  id: 'saved-case', title: 'Photography <brief>', status: 'active', category: 'marketing-media',
  jurisdiction: 'Abu Dhabi, UAE', updated_at: '2026-10-10T08:30:00Z',
  active_authority_version: 3, mandate: { allowed_actions: ['draft_rfq', 'follow_up'], allowed_recipients: ['Supplier <A>'], max_follow_ups: 2, max_negotiation_rounds: 0 },
  agent_activity: { outreach: { status: 'running', detail: 'Saved outbound work' } },
}];
const context = (records = cases) => ({ cases: records, agents: agentPortfolio(records) });

test('badge setup signals distinguish configured, not configured and unknown; sandbox is never live', () => {
  assert.equal(badgeConnections().model.state, 'Status unavailable');
  assert.equal(badgeConnections({model_configured:false}).model.state, 'Not set up');
  const configured = badgeConnections({model_configured:true, search:{configured:true}, mailbox:'sandbox', external_actions:'disabled'});
  assert.equal(configured.model.state, 'Configured');
  assert.equal(configured.search.state, 'Configured');
  assert.equal(configured.mailbox.state, 'Test only');
  assert.match(configured.mailbox.text, /cannot send to real suppliers/);
  assert.equal(badgeConnections({mailbox:'unrecognized'}).mailbox.state, 'Status unavailable');
});

test('Command badges show role-relevant tools and direct avatar access without nested button cards', () => {
  const html = renderSourcingDesk(cases, { health:{model_configured:true, search:{configured:false}, mailbox:'sandbox'} });
  assert.equal((html.match(/class="staff-badge"/g)||[]).length, 5);
  assert.equal((html.match(/class="edit-avatar"/g)||[]).length, 5);
  assert.equal((html.match(/data-connection="model"/g)||[]).length, 5);
  assert.equal((html.match(/data-connection="search"/g)||[]).length, 1);
  assert.equal((html.match(/data-connection="mailbox"/g)||[]).length, 1);
  assert.match(html, /<article class="staff-badge"/);
  assert.doesNotMatch(html, /<button class="command-agent"/);
  assert.match(html, /Last recorded stage/);
  assert.match(html, /aria-label="Edit Market Research Agent avatar"/);
});

test('autonomy reads the selected case version, action permissions, recipient scope and limits', () => {
  const html = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context());
  assert.match(html, /Version 3/);
  assert.match(html, /Follow up with suppliers<\/span><strong>In case permission/);
  assert.match(html, /Ask for a revised offer<\/span><strong>Not permitted/);
  assert.match(html, /2 \/ 0 per supplier/);
  assert.match(html, /Only: Supplier &lt;A&gt;/);
  assert.match(html, /does not grant new permission/);
  assert.doesNotMatch(html, /type="checkbox"|type="range"/);
});

test('agent identity stays role-based for custom portraits, role symbols and every inspector', () => {
  const agents = agentPortfolio(cases);
  for (const selection of ['gen-7', 'role']) {
    const preferences = {agent_personas:Object.fromEntries(agents.map(agent => [agent.stage,selection]))};
    const html = renderSourcingDesk(cases, {preferences});
    const captions = html.replace(/<[^>]*>/g, ' ');
    for (const persona of PERSONAS) assert.doesNotMatch(captions, new RegExp(`\\b${persona.name}\\b`));
    for (const agent of agents) {
      assert.ok(html.includes(`aria-label="Edit ${agent.name.replaceAll('&','&amp;')} avatar"`));
      for (const [kind,heading] of [['work','Recorded work'],['connections','Connections'],['autonomy','Working limits']]) {
        const detail = renderAgentBadgeDetails({kind,stage:agent.stage}, {...context(),preferences});
        assert.ok(detail.includes(`id="badge-details-heading" tabindex="-1">${heading}</h3>`));
        for (const persona of PERSONAS) assert.doesNotMatch(detail.replace(/<[^>]*>/g, ' '), new RegExp(`\\b${persona.name}\\b`));
      }
    }
  }
});

test('stopped and unknown case permissions do not become effective authority', () => {
  const stopped = [{...cases[0],status:'stopped'}];
  const html = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context(stopped));
  assert.match(html, /Stopped — no new actions/);
  assert.match(html, /Follow up with suppliers<\/span><strong>Paused/);
  assert.doesNotMatch(html, /In case permission/);
  const missing = [{...cases[0],mandate:undefined,active_authority_version:undefined}];
  const unknown = renderAgentBadgeDetails({kind:'autonomy',stage:'outreach',caseId:'saved-case'}, context(missing));
  assert.match(unknown, /Saved permissions are unavailable/);
  assert.match(unknown, /Version not recorded/);
  assert.doesNotMatch(unknown, /In case permission/);
});

test('connection inspector reports failed status and keeps configured search wording honest', () => {
  const error = renderAgentBadgeDetails({kind:'connections',stage:'research'}, {...context(),error:'Access unavailable'});
  assert.match(error, /Status unavailable/);
  assert.match(error, /Access unavailable/);
  assert.doesNotMatch(error, /Live web discovery cannot start/);
  const configured = renderAgentBadgeDetails({kind:'connections',stage:'research'}, {...context(),health:{search:{configured:true}}});
  assert.match(configured, /A search adapter is configured/);
  assert.doesNotMatch(configured, /Live web discovery cannot start/);
  assert.match(configured, /not a connectivity test/);
});

test('recorded work uses saved timestamps, escapes case content and links to the existing agent workspace', () => {
  const html = renderAgentBadgeDetails({kind:'work',stage:'outreach'}, context());
  assert.match(html, /Photography &lt;brief&gt;/);
  assert.match(html, /data-case="saved-case" data-view="agent-outreach"/);
  assert.match(html, /12:30/);
  assert.match(html, /does not mean the agent is currently running/);
  assert.match(renderAgentBadgeDetails({kind:'work',stage:'outreach'}, {...context(),unavailable:true}), /Assignments could not be loaded/);
  assert.equal(renderAgentBadgeDetails({kind:'invalid',stage:'research'}, context()), '');
});

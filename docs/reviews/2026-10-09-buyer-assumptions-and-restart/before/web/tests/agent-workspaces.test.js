import test from 'node:test';
import assert from 'node:assert/strict';
import { AGENTS, renderAgentLauncher, renderAgentWorkspace } from '../src/agents/workspace.js';
import { renderTab } from '../src/cases/workspace.js';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const data = {id:'case',title:'Photography',description:'Photograph a two-day conference',category:'event photography services',jurisdiction:'Abu Dhabi, UAE',status:'active',active_requirement_version:1,requirements:{requirements:[]},requirement_versions:[],suppliers:[],documents:[],evidence:[],quotations:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[]};

test('five specialist workspaces expose their own jobs; only commercial uses the offer-upload journey', () => {
  assert.equal(AGENTS.length,5);
  const brief=renderTab(data,'agent-brief');
  assert.match(brief,/Help me build the brief/);
  assert.match(brief,/Save new requirement version/);
  const research=renderTab(data,'agent-research');
  assert.match(research,/Live web search is not connected/);
  assert.match(research,/Search terms/);
  assert.match(research,/Add a supplier you already know/);
  const qualification=renderTab(data,'agent-qualification');
  assert.match(qualification,/Check current suppliers/);
  const outreach=renderTab(data,'agent-outreach');
  assert.match(outreach,/Messages currently go to the local test mailbox/);
  for(const html of [brief,research,qualification,outreach]) assert.doesNotMatch(html,/agent-document-form/);
  assert.match(renderAgentWorkspace(data,'comparison'),/agent-document-form/);
});

test('agent launchers require an existing case and never launch stopped work', () => {
  assert.match(renderAgentLauncher([data],'research'),/agent-launch-form/);
  assert.doesNotMatch(renderAgentLauncher([{...data,status:'stopped'}],'research'),/option value="case"/);
  assert.match(renderAgentLauncher([],'research'),/Create a sourcing case/);
});

test('research shows retained query and source while candidate claims remain unqualified', () => {
  const html=renderTab({...data,activity:[{id:'search',event_type:'market_search_completed',detail:{query:'photography Abu Dhabi',provider:'ReplaySearchAdapter',candidates:[{name:'Example <supplier>',passage:'Offers photography',source_label:'Directory',source_uri:'https://example.test'}]}}]},'agent-research');
  assert.match(html,/photography Abu Dhabi/);
  assert.match(html,/Example &lt;supplier&gt;/);
  assert.match(html,/Add candidate with source/);
});

test('current source is locked while historical v1.1 remains byte-preserved', () => {
  const lock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v1.2/SOURCE_LOCK.json',import.meta.url)));
  const hash=(path)=>createHash('sha256').update(readFileSync(new URL(`../../${path}`,import.meta.url))).digest('hex');
  assert.equal(hash(lock.canonicalPath),lock.canonicalSha256);
  assert.equal(hash(lock.previousReference.path),lock.previousReference.sha256);
  assert.equal(lock.previousReference.sha256,'60db9f3c802be73ececc0089ff2c5b404ad3e1ce73fcc0bdc6521ab1e9eeef2a');
});

test('qualification never presents earlier passed gates as a current assessment', () => {
  const html = renderTab({ ...data, latest_decision_package: { is_stale: true, comparison: [
    { supplier_name: 'Synthetic supplier', supplier_id: 's', gates: [{ label: 'Quantity', expected: 200, actual: 200, status: 'pass' }] },
  ] } }, 'agent-qualification');
  assert.doesNotMatch(html, /Meets requirement/);
  assert.match(html, /Earlier checks remain in the saved decision history/);
});

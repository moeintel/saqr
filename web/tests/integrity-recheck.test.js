import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {architecture} from '../src/settings-definition.js';
import {renderSettingsCenter} from '../src/settings-center.js';

test('Settings Sources cites the active Master lock and its exact canonical bytes',()=>{
  const root=new URL('../../',import.meta.url);
  const lock=JSON.parse(readFileSync(new URL('docs/governance/reference-v3.1/SOURCE_LOCK.json',root),'utf8'));
  assert.equal(architecture.source,lock.canonicalPath);
  assert.equal(architecture.sha256,lock.canonicalSha256);
  assert.equal(createHash('sha256').update(readFileSync(new URL(architecture.source,root))).digest('hex'),lock.canonicalSha256);
  const html=renderSettingsCenter({section:'sources',roles:['researcher'],academic:{}});
  assert.ok(html.includes('Locked Master Proposal v'+lock.referenceVersion));
  assert.ok(html.includes(lock.canonicalPath));
  assert.ok(html.includes(lock.canonicalSha256));
  assert.doesNotMatch(html,/Locked Master Proposal v2\.9|V2_9/);
  const contract=JSON.parse(readFileSync(new URL('backend/src/saqr/contracts/agent_roles.json',root),'utf8'));
  assert.deepEqual(architecture.roles.map(([name])=>name),Object.values(contract.labels));
});

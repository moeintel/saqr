import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

import {createHash} from 'node:crypto';
const readBeforeSourceTruthReconciliation=historicalSnapshot('readBeforeSourceTruthReconciliation');
const root=new URL('../../',import.meta.url);
const prefix='docs/governance/implementation/summary-guide-publication-2026-10-24/';
const read=name=>readFileSync(new URL(name,root));
const readSnapshot=name=>readBeforeSourceTruthReconciliation(new URL(name,root));
const text=name=>read(name).toString();
const json=name=>JSON.parse(read(name));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('current entry points link one maintained capability and evidence account',()=>{
  const readme=text('README.md'),status=text('docs/implementation-status.md');
  assert.match(readme,/\[Implementation status\]\(docs\/implementation-status\.md\)/);
  assert.match(readme,/Current native state and explicit bounded approval govern operation/);
  for(const name of ['README.md','AGENTS.md','docs/REPOSITORY_AUTHORITY.md'])
    assert.doesNotMatch(text(name),/26\/26|operating configuration 11/);
  const plan=json('docs/reviews/2026-10-23-course-plan-self-audit/audited-plan.json');
  const execution=json('docs/reviews/2026-10-24-course-runtime-completion/execution.json');
  assert.deepEqual(execution.items.map(item=>[item.id,item.requirement]),plan.phases.flatMap(phase=>phase.slices.map(item=>[item[0],item[2]])));
  assert.equal(execution.all_course_work_complete,false);
  assert.match(status,/15 bounded software\/baseline slices complete/);
  assert.match(status,/shared model\/collection\/cache admission/);
  assert.match(status,/four executable study policies/);
  assert.match(status,/target-host/);
  assert.match(status,/independent sourcing quality/);
});

test('current local-upgrade and privacy statements cite the measured snapshot without granting new authority',()=>{
  const snapshot=json(prefix+'LOCAL_INSTANCE_STATUS.json');
  assert.equal(snapshot.local_upgrade.migration,'030_runtime_controls');
  assert.equal(snapshot.local_upgrade.configuration_version,11);
  assert.equal(snapshot.local_upgrade.backup_and_restore,'verified');
  for(const [key,value] of Object.entries(snapshot.disabled_controls))assert.equal(value,key==='external_actions'?'disabled':false);
  assert.equal(snapshot.provider_check.catalogue_http_status,200);
  assert.equal(snapshot.provider_check.served_revision_attested,false);
  assert.ok(text('docs/implementation-status.md').includes('summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json'));
  for(const name of ['README.md','AGENTS.md','docs/REPOSITORY_AUTHORITY.md','docs/runbook.md']){
    assert.ok(text(name).includes('implementation-status.md'),name+' links the maintained evidence account');
  }
  for(const name of ['docs/implementation-status.md','docs/architecture.md']){
    assert.doesNotMatch(text(name),/This change has not touched the private running instance|This source change has not activated or migrated|The private running instance was not migrated, restarted or activated by this change/);
  }
  const authority=text('docs/REPOSITORY_AUTHORITY.md');
  assert.match(authority,/before external dispatch and publication/);
  assert.match(authority,/Data Owner approval/);
  assert.match(authority,/exact current sources, receiving service, task and finite expiry/);
  assert.match(authority,/Redaction alone does not approve/);
  assert.doesNotMatch(authority,/Until the data owner approves what can be sent and a shared code check/);
});

test('historical summary publication preserves locked authorities, approved guide code and every predecessor',()=>{
  const scope=json(prefix+'SCOPE.json');
  for(const [name,entry] of Object.entries(scope.files)){
    assert.equal(hash(readSnapshot(name)),entry.after,name);
    assert.equal(hash(read(prefix+'before/'+name)),entry.before,name+' predecessor');
  }
  for(const [name,digest] of Object.entries(scope.new_files))assert.equal(hash(readSnapshot(name)),digest,name);
  for(const [name,digest] of Object.entries(json(prefix+'BASELINE.json').protected))assert.equal(hash(readSnapshot(name)),digest,name+' locked source');
  const guide=json('docs/governance/implementation/native-five-agent-guide-2026-10-24/SCOPE.json');
  for(const [name,digest] of Object.entries(guide.new_files))if(name.startsWith('web/src/agents/'))assert.equal(hash(readSnapshot(name)),digest,name+' approved guide code');
  const lock=json('docs/governance/reference-v2.6/SOURCE_LOCK.json');
  assert.equal(hash(read(lock.canonicalPath)),lock.canonicalSha256);
});

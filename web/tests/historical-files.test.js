import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {snapshot} from './helpers/historical-files.js';
const root=new URL('../../',import.meta.url);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('historical inputs retain the original record digest after the current README changes',()=>{
  const record=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-map-alignment-2026-10-24/SCOPE.json',root)));
  const path=new URL('README.md',root);
  const prior=snapshot('readBeforeMasterMapAlignment')(path);
  assert.equal(hash(prior),record.files['README.md'].before);
  assert.notEqual(hash(prior),hash(readFileSync(path)));
});

test('historical binary reads are independent and preserve both encoding forms',()=>{
  const read=snapshot('readBeforeSourceTruthReconciliation'),path=new URL('README.md',root);
  const first=read(path),expected=hash(first);
  first.fill(0);
  assert.equal(hash(read(path)),expected);
  assert.equal(read(path,'utf8'),read(path,{encoding:'utf8'}));
  assert.equal(Buffer.from(read(path,'utf8')).toString(),read(path).toString());
});

test('native reads and exact changed-worker predecessors survive while unknown historical cuts fail',()=>{
  const unchanged=new URL('backend/src/saqr/__init__.py',root);
  assert.deepEqual(snapshot('readBeforeSourceTruthReconciliation')(unchanged),readFileSync(unchanged));
  const path=new URL('backend/src/saqr/worker.py',root);
  // Worker now has an explicit workspace guard; verify its retained predecessor instead.
  const prior=gunzipSync(readFileSync(new URL('docs/history/governance/confirmed-workspace-recovery-2026-11-20/before/backend/src/saqr/worker.py.gz',root)));
  assert.deepEqual(snapshot('readBeforeSourceTruthReconciliation')(path),prior);
  assert.throws(()=>snapshot('unrecorded-cut'),/Unknown historical snapshot/);
  const transport=new URL('backend/src/saqr/model_service/providers/transport.py',root);
  assert.equal(hash(snapshot('readBeforeWholeSystemCleanup')(transport)),'9cdbba42049d2369059a6c7b7668292468b9ac6ff0a7e620ee66940943db6873');
});

test('the original transition records remain exact independently of current sources',()=>{
  const data=JSON.parse(gunzipSync(readFileSync(new URL('web/tests/fixtures/historical-files.json.gz',root))));
  assert.equal(data.records.length,17);
  for(const record of data.records)
    assert.equal(hash(readFileSync(new URL(record.file,root))),record.sha256,record.file);
});

// Exact approved predecessors for chronological tests; current sources have direct checks.
import assert from 'node:assert/strict';
import {readBeforeMasterMapAlignment as readFileSync} from './before-master-map-alignment.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=new URL('docs/governance/implementation/source-truth-reconciliation-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

export function readBeforeSourceTruthReconciliation(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=scope.files[name];
  if(!entry)return readFileSync(path,...options);
  assert.equal(hash(readFileSync(url)),entry.after,name+' exact approved reconciliation successor');
  const before=new URL('before/'+name,record);
  assert.equal(hash(readFileSync(before)),entry.before,name+' exact preserved reconciliation predecessor');
  return readFileSync(before,...options);
}

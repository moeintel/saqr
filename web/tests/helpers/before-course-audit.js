// Exact chronology for old approval tests; current successors have direct tests.
import assert from 'node:assert/strict';
import {readBeforeCourseRuntime as readFileSync} from './before-course-runtime.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=new URL('docs/governance/implementation/course-implementation-audit-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const hash=x=>createHash('sha256').update(x).digest('hex');
export function readBeforeCourseAudit(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=scope.files[name];
  if(!entry)return readFileSync(path,...options);
  assert.equal(hash(readFileSync(url)),entry.after,name+' exact course-audit successor');
  const prior=new URL('before/'+name,record);
  assert.equal(hash(readFileSync(prior)),entry.before,name+' exact preserved predecessor');
  return readFileSync(prior,...options);
}

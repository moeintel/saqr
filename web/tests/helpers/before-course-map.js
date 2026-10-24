// Named predecessors for dated approvals; current map publication is tested directly.
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {readBeforeSummarySync as readFileSync} from './before-summary-sync.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=new URL('docs/governance/implementation/course-map-main-repo-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
export function readBeforeCourseMap(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=scope.files[name];
  if(!entry)return readFileSync(path,...options);
  if(entry.after===null)assert.equal(existsSync(url),false,name+' obsolete entry removed');
  else assert.equal(hash(readFileSync(url)),entry.after,name+' exact approved course-map successor');
  const before=new URL('before/'+name,record);
  assert.equal(hash(readFileSync(before)),entry.before,name+' exact preserved predecessor');
  return readFileSync(before,...options);
}

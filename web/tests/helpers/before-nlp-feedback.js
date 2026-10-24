// Preserve the exact pre-NLP successor for older chronological approval tests.
// Current NLP behavior and protected bytes are tested independently.
import assert from 'node:assert/strict';
import {readBeforeCourseAudit as readFileSync} from './before-course-audit.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=new URL('docs/governance/implementation/applied-nlp-feedback-adoption-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
export function readBeforeNlpFeedback(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=scope.files[name];
  if(!entry)return readFileSync(path,...options);
  assert.equal(hash(readFileSync(url)),entry.after,name+' exact adopted NLP successor');
  const prior=new URL('before/'+name,record);
  assert.equal(hash(readFileSync(prior)),entry.before,name+' exact pre-NLP predecessor');
  return readFileSync(prior,...options);
}

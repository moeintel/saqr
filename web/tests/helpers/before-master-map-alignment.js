// Exact named predecessors for chronological approval tests. Current semantics use real fs.
import assert from 'node:assert/strict';
import {readBeforeDocumentationAudit as readFileSync} from './before-documentation-audit.js';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const cleanup=JSON.parse(readFileSync(new URL('docs/history/cleanup-2026-10-24/MOVE_RECORD.json',root),'utf8'));
const checkpointBytes=readFileSync(new URL(cleanup.checkpoint.path,root));
const hash=b=>createHash('sha256').update(b).digest('hex');
assert.equal(hash(checkpointBytes),cleanup.checkpoint.sha256,'exact compact cleanup checkpoint');
const checkpoint=JSON.parse(gunzipSync(checkpointBytes));
const moved=new Map(cleanup.moves.map(entry=>[entry.from,entry]));
const nameOf=url=>relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
const decode=(bytes,options)=>{
 const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
 return encoding?bytes.toString(encoding):bytes;
};
// Only this named percentage successor resolves to the exact pre-recalculation bytes.
const percentageAudit=JSON.parse(readFileSync(new URL('docs/history/course-map/coverage-recalculation-2026-10-24/AUDIT.json',root),'utf8'));
const percentageCheckpointBytes=readFileSync(new URL(percentageAudit.checkpoint.path,root));
assert.equal(hash(percentageCheckpointBytes),percentageAudit.checkpoint.sha256,'exact compact percentage checkpoint');
const percentageCheckpoint=JSON.parse(gunzipSync(percentageCheckpointBytes));
export function readBeforeCourseMapRecalculation(path,...options){
 if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
 const url=path instanceof URL?path:pathToFileURL(resolve(path));
 if(url.protocol!=='file:')return readFileSync(path,...options);
 const name=nameOf(url),entry=percentageAudit.files[name];
 if(!entry)return readFileSync(path,...options);
 assert.equal(hash(readFileSync(url)),entry.after,name+' exact percentage successor');
 const prior=Buffer.from(percentageCheckpoint.files[name].base64,'base64');
 assert.equal(hash(prior),entry.before,name+' exact pre-percentage bytes');
 return decode(prior,options);
}
// Only the explicitly recorded cleanup successors can resolve to a frozen predecessor.
export function readBeforeDocumentationCleanup(path,...options){
 if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
 const url=path instanceof URL?path:pathToFileURL(resolve(path));
 if(url.protocol!=='file:')return readFileSync(path,...options);
 const name=nameOf(url),entry=cleanup.changed_files[name],move=moved.get(name);
 if(entry){
  assert.equal(hash(readBeforeCourseMapRecalculation(url)),entry.after,name+' exact cleanup successor');
  assert.ok(entry.before,name+' must have a pre-cleanup predecessor');
  const prior=move?readFileSync(new URL(move.to,root)):Buffer.from(checkpoint.files[name].base64,'base64');
  assert.equal(hash(prior),entry.before,name+' exact pre-cleanup bytes');
  return decode(prior,options);
 }
 if(move){
  const prior=readFileSync(new URL(move.to,root));
  assert.equal(hash(prior),move.sha256,name+' exact relocated predecessor');
  return decode(prior,options);
 }
 return readBeforeCourseMapRecalculation(path,...options);
}
const record=new URL('docs/governance/implementation/master-map-alignment-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
export function readBeforeMasterMapAlignment(path,...options){
 if(typeof path==='number'||Buffer.isBuffer(path))return readBeforeDocumentationCleanup(path,...options);
 const url=path instanceof URL?path:pathToFileURL(resolve(path));
 if(url.protocol!=='file:')return readBeforeDocumentationCleanup(path,...options);
 const name=nameOf(url),entry=scope.files[name];
 if(!entry)return readBeforeDocumentationCleanup(path,...options);
 assert.equal(hash(readBeforeDocumentationCleanup(url)),entry.after,name+' exact aligned successor');
 const prior=new URL('before/'+name,record);
 assert.equal(hash(readFileSync(prior)),entry.before,name+' exact preserved predecessor');
 return readFileSync(prior,...options);
}

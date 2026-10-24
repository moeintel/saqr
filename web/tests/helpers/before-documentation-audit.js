// Exact named predecessor for dated evidence checks; current checks use node:fs.
import assert from 'node:assert/strict';
import {readBeforeNavigationRepair as readFileSync} from './before-navigation-repair.js';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=JSON.parse(readFileSync(new URL('docs/history/documentation-audit-2026-10-24/CHANGESET.json',root),'utf8'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const bytes=readFileSync(new URL(record.checkpoint.path,root));
assert.equal(hash(bytes),record.checkpoint.sha256,'exact documentation-audit checkpoint');
const checkpoint=JSON.parse(gunzipSync(bytes));
export function readBeforeDocumentationAudit(path,...options){
 if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
 const url=path instanceof URL?path:pathToFileURL(resolve(path));
 if(url.protocol!=='file:')return readFileSync(path,...options);
 const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
 const entry=record.files[name];
 if(!entry)return readFileSync(path,...options);
 assert.equal(hash(readFileSync(url)),entry.after,name+' exact documentation successor');
 const prior=Buffer.from(checkpoint.files[name].base64,'base64');
 assert.equal(hash(prior),entry.before,name+' exact predecessor');
 const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
 return encoding?prior.toString(encoding):prior;
}

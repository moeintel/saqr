// Test-only direct references to exact historical inputs. No predecessor imports.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const packed=readFileSync(new URL('../fixtures/historical-files.json.gz',import.meta.url));
assert.equal(hash(packed),'0628abebedd7decb8b3e11bfdf5f57306ddab2287894618016046d2aa468ba13','exact reviewed historical input map');
const data=JSON.parse(gunzipSync(packed));
const containers=new Map(),payloads=new Map();
function source(index){
  if(payloads.has(index))return payloads.get(index);
  const ref=data.sources[index];let bytes;
  if(ref.inline)bytes=Buffer.from(data.inline[ref.inline],'base64');
  else{
    if(!containers.has(ref.file))containers.set(ref.file,readFileSync(new URL(ref.file,root)));
    bytes=containers.get(ref.file);
    assert.equal(hash(bytes),ref.container_sha256||ref.sha256,ref.file+' exact evidence source');
    if(ref.member)bytes=Buffer.from(JSON.parse(gunzipSync(bytes)).files[ref.member].base64,'base64');
  }
  assert.equal(hash(bytes),ref.sha256,'exact historical input');
  payloads.set(index,bytes);return bytes;
}
export function snapshot(name){
  assert.ok(Object.hasOwn(data.views,name),'Unknown historical snapshot: '+name);
  return (path,...options)=>{
    if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
    const url=path instanceof URL?path:pathToFileURL(resolve(path));
    if(url.protocol!=='file:')return readFileSync(path,...options);
    const key=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
    if(Object.hasOwn(data.rejected[name]||{},key))throw new Error(data.rejected[name][key]);
    if(!Object.hasOwn(data.views[name],key))return readFileSync(path,...options);
    const bytes=source(data.views[name][key]);
    const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
    return encoding?bytes.toString(encoding):Buffer.from(bytes);
  };
}

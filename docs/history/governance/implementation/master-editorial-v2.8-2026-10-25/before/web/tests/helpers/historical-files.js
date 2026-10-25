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
assert.equal(hash(packed),'745125685ada02a7224e70871ac1a11c7be6709b3e332445d656a8d311700be5','exact reviewed historical input map');
const data=JSON.parse(gunzipSync(packed));
const containers=new Map(),payloads=new Map();
// These formerly unchanged inputs now have a navigation successor.
const retainedInputs={
  "web/src/ai-project/boot.js": {
    "file": "docs/history/reviews/2026-10-25-ai-project-integration/before/web/src/ai-project/boot.js",
    "sha256": "6b6fccbe97a9d4b1e25f38800192944760bdcc30c16e17311172d7140b3232cb"
  },
  "web/src/ai-project/index.html": {
    "file": "docs/history/reviews/2026-10-25-ai-project-integration/before/web/src/ai-project/index.html",
    "sha256": "f4b7ddf0d999332afa7ab23536367c7f5d15fccfe9c977f6b547c9bc347aba96"
  },
  "web/src/components/workspace-shell.js": {
    "file": "docs/history/reviews/2026-10-24-native-five-agent-guide/proposed-files/web/src/components/workspace-shell.js",
    "sha256": "a710faebe2ba175895d40e6e5bd118b5d1a7db7f33562ecd33ed1f5ea6458fdd"
  }
};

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
    if(!Object.hasOwn(data.views[name],key)){
      const retained=retainedInputs[key];
      if(!retained)return readFileSync(path,...options);
      const bytes=readFileSync(new URL(retained.file,root));
      assert.equal(hash(bytes),retained.sha256,key+' exact historical input');
      const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
      return encoding?bytes.toString(encoding):Buffer.from(bytes);
    }
    const bytes=source(data.views[name][key]);
    const encoding=typeof options[0]==='string'?options[0]:options[0]?.encoding;
    return encoding?bytes.toString(encoding):Buffer.from(bytes);
  };
}

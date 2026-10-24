// Historical approval checks read the exact pre-link header. Both versions are verified.
import assert from 'node:assert/strict';
import {readBeforeNlpFeedback as readFileSync} from './before-nlp-feedback.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const record=new URL('docs/governance/implementation/ai-project-map-links-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const tileRecord=new URL('docs/governance/implementation/ai-project-map-tiles-2026-10-24/',root);
const tiles=JSON.parse(readFileSync(new URL('SCOPE.json',tileRecord),'utf8'));
const pageRecord=new URL('docs/governance/implementation/ai-project-a4-pages-2026-10-24/',root);
const pages=JSON.parse(readFileSync(new URL('SCOPE.json',pageRecord),'utf8'));
const preservedFiles=new Set(["web/src/ai-project/project-workspace.js", "web/src/ai-project/viewer-shell.css", "web/tests/helpers/before-whole-system-cleanup.js", "web/tests/command-refinement.test.js", "web/tests/master-v2-adoption.test.js", "web/tests/project-consolidation.test.js", "web/tests/whole-system-cleanup.test.js"]);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
export function readBeforeProjectMapLinks(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  if(!preservedFiles.has(name)&&!pages.files[name])return readFileSync(path,...options);
  const entry=scope.files[name];
  let current=readFileSync(url);
  if(pages.files[name]){
    assert.equal(hash(current),pages.files[name].after,name+' exact approved A4 screen version');
    const prior=new URL('before/'+name,pageRecord);
    current=readFileSync(prior);
    assert.equal(hash(current),pages.files[name].before,name+' exact preserved pre-A4 version');
    if(!entry)return readFileSync(prior,...options);
  }
  const successor=tiles.files[name];
  if(successor){
    assert.equal(successor.before,entry.after,name+' tile predecessor identity');
    assert.equal(hash(readFileSync(new URL('before/'+name,tileRecord))),entry.after,name+' preserved link version');
  }
  assert.equal(hash(current),successor?.after||entry.after,name+' exact approved map links or tiles');
  const prior=new URL('before/'+name,record);
  assert.equal(hash(readFileSync(prior)),entry.before,name+' exact preserved pre-link header');
  return readFileSync(prior,...options);
}

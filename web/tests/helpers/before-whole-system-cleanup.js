// Read one explicitly preserved version for chronological approval tests.
// This grants no runtime authority and never substitutes a file outside the exact manifest.
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {readBeforeProjectMapLinks as readFileSync} from './before-project-map-links.js';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const review=new URL('docs/reviews/2026-10-23-whole-system-audit/',root);
const changes=JSON.parse(readFileSync(new URL('changes.json',review),'utf8'));
const scope=JSON.parse(readFileSync(new URL('scope.json',review),'utf8'));
const disclosed=new Map(changes.filter(c=>c.before&&!c.path.startsWith('docs/archive/')).map(c=>[c.path,c]));
const hash=x=>createHash('sha256').update(x).digest('hex');
export function readBeforeWholeSystemCleanup(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=disclosed.get(name);
  if(!entry)return readFileSync(path,...options);
  const prior=scope.preservation[name];
  assert.ok(prior,name+' must have an explicit preserved predecessor');
  assert.equal(prior.sha256,entry.before,name+' predecessor identity');
  const old=new URL(prior.archivedPath,root);
  assert.equal(hash(readFileSync(old)),entry.before,name+' preserved bytes');
  if(entry.after){
    const actual=hash(readFileSync(url));
    assert.equal(actual,entry.after,name+' current bytes must match the exact disclosed successor');
  }else assert.equal(existsSync(url),false,name+' disclosed removed module must remain absent');
  return readFileSync(old,...options);
}

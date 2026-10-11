import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const core=readFileSync(new URL('../src/assets/saqr-core-icon.png',import.meta.url));
test('the application and portable signatures preserve the exact user-locked core pixels',()=>{
  assert.equal(hash(core),'7943344e61096f47a7738bea3274930ffb61c58db269c2f5af70c6bf2728e590');
  for(const file of ['../../brand/saqr-signature.svg','../../brand/saqr-signature-ivory.svg','../src/assets/saqr-favicon.svg']) {
    const svg=readFileSync(new URL(file,import.meta.url),'utf8');
    const embedded=svg.match(/data:image\/png;base64,([^" ]+)/)[1];
    assert.equal(hash(Buffer.from(embedded,'base64')),hash(core),file);
  }
});
test('the current brand authority agrees with the application font and preserved relief artwork',()=>{
  const lock=JSON.parse(readFileSync(new URL('../../brand/BRAND_LOCK.json',import.meta.url)));
  const font=readFileSync(new URL('../src/assets/fonts/Cinzel-Variable.ttf',import.meta.url));
  assert.equal(hash(font),'f4d83d34d1f6c741193e4acf4b3dff9531e5a67b6aa65228d00a7db72a4e0f34');
  assert.equal(lock.wordmark.applicationFont.sha256,hash(font));
  assert.equal(lock.wordmark.applicationFont.file,'../web/src/assets/fonts/Cinzel-Variable.ttf');
  assert.equal(lock.previousVersion.file,'history/BRAND_LOCK.v14.27.json');
  assert.equal(lock.previousVersion.sha256,hash(readFileSync(new URL('../../brand/'+lock.previousVersion.file,import.meta.url))));
  assert.equal(lock.officialAssets.applicationEmblem.sha256,hash(core));
  const relief=readFileSync(new URL('../../brand/'+lock.officialAssets.applicationDetailedRelief.file,import.meta.url));
  assert.equal(lock.officialAssets.applicationDetailedRelief.sha256,hash(relief));
  const silhouette=readFileSync(new URL('../../brand/'+lock.officialAssets.applicationReliefSilhouette.file,import.meta.url));
  assert.equal(lock.officialAssets.applicationReliefSilhouette.sha256,hash(silhouette));
  assert.equal(lock.officialAssets.paperRelief.sha256,hash(readFileSync(new URL('../../brand/saqr-paper-relief.png',import.meta.url))));
});
test('ring-free relief embeds the regenerated RGBA artwork unchanged and retains its alpha in both detail layers',()=>{
  const svg=readFileSync(new URL('../src/assets/saqr-detailed-relief-v3.svg',import.meta.url),'utf8');
  const source=readFileSync(new URL('../src/assets/saqr-detailed-relief-ring-free.png',import.meta.url));
  const embedded=Buffer.from(svg.match(/data:image\/png;base64,([^" ]+)/)[1],'base64');
  assert.deepEqual(embedded,source);
  assert.equal(source.subarray(1,4).toString(),'PNG');
  assert.equal(source.readUInt32BE(16),1374);
  assert.equal(source.readUInt32BE(20),1145);
  assert.equal(source[25],6,'PNG uses RGBA pixels');
  assert.equal((svg.match(/<feComposite in2="SourceAlpha" operator="in"/g)||[]).length,2);
  assert.doesNotMatch(svg,/<rect|<path|<foreignObject|<script/);
});

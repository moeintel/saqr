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
test('the current brand authority agrees with the application font and independent relief artwork',()=>{
  const lock=JSON.parse(readFileSync(new URL('../../brand/BRAND_LOCK.json',import.meta.url)));
  assert.equal(lock.wordmark.applicationFont.sha256,hash(readFileSync(new URL('../src/assets/fonts/Newsreader-Variable.ttf',import.meta.url))));
  assert.equal(lock.officialAssets.applicationEmblem.sha256,hash(core));
  assert.equal(lock.officialAssets.paperRelief.sha256,hash(readFileSync(new URL('../../brand/saqr-paper-relief.png',import.meta.url))));
});

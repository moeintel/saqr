import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {iconFamily, iconAtlasSize, renderFamilyIcon} from '../src/icon-library/icons.js';

test('all thirty approved symbols select bounded independent drawings from the unchanged RGBA atlas', () => {
  const source = readFileSync(new URL('../src/icon-library/art/saqr-icon-family-v1.png', import.meta.url));
  assert.equal(createHash('sha256').update(source).digest('hex'), '61e8256372fe3a0713234146e7a4dac5c862fe179c9a2313cbdefa7b321b61f9');
  assert.deepEqual([source.readUInt32BE(16),source.readUInt32BE(20)],iconAtlasSize);
  assert.equal(source[25],6,'RGBA PNG, rather than a flattened color background');
  assert.equal(iconFamily.length,30);
  assert.equal(new Set(iconFamily.map(icon=>icon.name)).size,30);
  for (const icon of iconFamily) {
    const [x,y,w,h] = icon.viewBox;
    assert.ok(x >= 0 && y >= 0 && x+w <= iconAtlasSize[0] && y+h <= iconAtlasSize[1],icon.name);
    assert.equal(w,h,`${icon.name} is not distorted in a square UI slot`);
  }
  assert.match(iconFamily.find(icon=>icon.name==='suppliers').meaning,/presenting an offer/);
  assert.match(iconFamily.find(icon=>icon.name==='connections').meaning,/plug/);
});

test('repeated icons have independent color filters and retain transparent source alpha', () => {
  const first = renderFamilyIcon('suppliers'), second = renderFamilyIcon('suppliers');
  assert.notEqual(first.match(/filter id="([^"]+)/)[1],second.match(/filter id="([^"]+)/)[1]);
  for (const icon of iconFamily) {
    const svg = renderFamilyIcon(icon.name);
    assert.equal((svg.match(/in2="SourceAlpha" operator="in"/g)||[]).length,2);
    assert.match(svg,/--saqr-icon-ink,var\(--workspace-brand-ink/);
    assert.match(svg,/--saqr-icon-accent,var\(--workspace-brand-accent/);
    assert.doesNotMatch(svg,/<rect|<foreignObject|<script/);
  }
});

test('named symbols reject unsupported names and sizes and escape accessible captions', () => {
  assert.throws(()=>renderFamilyIcon('invented'),RangeError);
  for (const size of [0,-1,NaN,Infinity,129,'32']) assert.throws(()=>renderFamilyIcon('command',{size}),RangeError);
  assert.match(renderFamilyIcon('command'),/aria-hidden="true"/);
  const svg = renderFamilyIcon('command',{label:'Command " & <overview>'});
  assert.match(svg,/role="img" aria-label="Command &quot; &amp; &lt;overview&gt;"/);
});

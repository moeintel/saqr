import test from 'node:test';
import assert from 'node:assert/strict';
import {projectPalettes,projectAppearanceDefaults,normalizeProjectAppearance,applyProjectAppearance,projectAppearanceKey} from '../src/ai-project/project-appearance.js';

function root() {
  const properties={};const classes={};
  return {dataset:{},style:{setProperty(k,v){properties[k]=v;}},classList:{toggle(k,v){classes[k]=v;}},properties,classes};
}
test('project preferences admit only the three approved palettes and valid presentation choices',()=>{
  assert.deepEqual(Object.keys(projectPalettes),['prussian-oxblood','slate-mandarin','obsidian-copper']);
  for(const invalid of [null,[],{style:'script',palette:'midnight-amethyst',appearance:'url(private)',swapped:'true',density:'giant'}]) assert.deepEqual(normalizeProjectAppearance(invalid),projectAppearanceDefaults);
  assert.equal(normalizeProjectAppearance({palette:'obsidian-copper',textSize:'large',swapped:true}).palette,'obsidian-copper');
  assert.notEqual(projectAppearanceKey,'saqr.visualProfile');
});
test('palette swap and System mode affect only presentation, with OS reduced motion taking priority',()=>{
  const r=root();r.dataset.sidebarMode='icons';r.dataset.visualStyle='precision';
  const value={palette:'slate-mandarin',appearance:'system',motion:'signature',density:'comfortable',textSize:'large',swapped:true};
  applyProjectAppearance(value,r,{dark:true,reduced:true});
  assert.equal(r.properties['--crisp-palette-ink-raw'],projectPalettes['slate-mandarin'].accent);
  assert.equal(r.properties['--crisp-palette-accent-raw'],projectPalettes['slate-mandarin'].ink);
  assert.equal(r.dataset.viewerAppearance,'dark');assert.equal(r.dataset.appearance,'system');
  assert.equal(r.dataset.projectTextSize,'large');assert.equal(r.dataset.projectDensity,'comfortable');
  assert.equal(r.classes['reduced-motion'],true);
  assert.equal(r.dataset.sidebarMode,'icons');assert.equal(r.dataset.visualStyle,'precision');
  applyProjectAppearance({...value,motion:'quiet'},r,{dark:false,reduced:false});
  assert.equal(r.dataset.viewerAppearance,'light');assert.equal(r.classes['reduced-motion'],true);
});

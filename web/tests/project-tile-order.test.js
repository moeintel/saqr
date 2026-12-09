import test from 'node:test';
import assert from 'node:assert/strict';
import {tileOrderKey,normalizeTileOrder,moveTile,loadTileOrder,saveTileOrder} from '../src/ai-project/tile-order.js';

const ids=['implementation','nlp-proposal','appendix','agents','course-map','assignment-2'];

test('a saved custom order preserves every tile identity without mutating its input',()=>{
  const saved=Object.freeze([...ids].reverse());
  assert.deepEqual(normalizeTileOrder(saved,ids),[...saved]);
  assert.notEqual(normalizeTileOrder(saved,ids),saved);
});
test('an older saved layout admits newly added tiles after its retained choices',()=>{
  assert.deepEqual(normalizeTileOrder(['course-map','implementation'],ids),['course-map','implementation','nlp-proposal','appendix','agents','assignment-2']);
});
test('a prior Fall layout drops Supporting and keeps the assignments below the other tiles',()=>{
  const defaults=['implementation','agents','course-map','nlp-proposal','assignment-2'];
  const assignments=['nlp-proposal','assignment-2'];
  const saved=['assignment-2','agents','appendix','implementation','nlp-proposal','course-map'];
  const storage={getItem:()=>JSON.stringify(saved)};
  assert.deepEqual(loadTileOrder(defaults,storage,assignments),['agents','implementation','course-map','assignment-2','nlp-proposal']);
});
test('malformed, duplicate and unknown stored identities fall back to the complete default layout',()=>{
  for(const bad of [null,{},'assignment-2',[1],['course-map','course-map'],['__proto__'],['missing']])assert.deepEqual(normalizeTileOrder(bad,ids),ids);
});
test('moving any tile to any slot retains all six identities and the relative order of other tiles',()=>{
  for(const source of ids)for(const target of ids){
    const original=Object.freeze([...ids]),result=moveTile(original,source,target);
    assert.equal(result[ids.indexOf(target)],source);
    assert.equal(result.length,ids.length);
    assert.deepEqual(result.filter(id=>id!==source),ids.filter(id=>id!==source));
    assert.deepEqual(original,ids);
  }
});
test('same-slot and foreign-source or foreign-target moves cannot change the current order',()=>{
  for(const [source,target] of [['agents','agents'],['external','agents'],['agents','external']])assert.deepEqual(moveTile(ids,source,target),ids);
});
test('saved order survives storage reload and can be reset without touching another preference',()=>{
  const values=new Map([['another-preference','preserved']]);
  const storage={getItem:key=>values.get(key)??null,setItem:(key,value)=>values.set(key,value)};
  const moved=moveTile(ids,'assignment-2','nlp-proposal');
  assert.equal(saveTileOrder(moved,storage),true);
  assert.deepEqual(loadTileOrder(ids,storage),moved);
  assert.deepEqual(JSON.parse(values.get(tileOrderKey)),moved);
  assert.equal(saveTileOrder(ids,storage),true);
  assert.deepEqual(loadTileOrder(ids,storage),ids);
  assert.equal(values.get('another-preference'),'preserved');
});
test('unavailable or corrupt browser storage retains a usable default and reports failed persistence',()=>{
  const blocked={getItem(){throw new Error('blocked');},setItem(){throw new Error('quota');}};
  assert.deepEqual(loadTileOrder(ids,blocked),ids);
  assert.equal(saveTileOrder(ids,blocked),false);
  assert.deepEqual(loadTileOrder(ids,{getItem:()=>'{broken'}),ids);
  assert.deepEqual(loadTileOrder(ids,undefined),ids);
  assert.equal(saveTileOrder(ids,undefined),false);
});

test('promoting ANLP keeps saved relative choices and leaves only AIP items in the assignment group',()=>{
  const defaults=['implementation','nlp-proposal','anlp-final-report','agents','course-map','software-review','refactor-journey','professor-handoff','assignment-2','assignment-3'];
  const saved=Object.freeze(['assignment-3','agents','implementation','course-map','software-review','refactor-journey','professor-handoff','nlp-proposal','anlp-final-report','assignment-2']);
  const result=normalizeTileOrder(saved,defaults,['assignment-2','assignment-3']);
  assert.deepEqual(result.slice(0,8),saved.filter(id=>!id.startsWith('assignment-')));
  assert.deepEqual(result.slice(8),['assignment-3','assignment-2']);
  assert.equal(new Set(result).size,10);
  assert.equal(saved[0],'assignment-3');
});

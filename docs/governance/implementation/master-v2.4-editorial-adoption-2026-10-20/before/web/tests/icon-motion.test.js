import test from 'node:test';
import assert from 'node:assert/strict';
import {iconFamily, renderFamilyIcon} from '../src/icon-library/icons.js';
import {iconMotions, iconMotionIsQuiet, playIconMotion} from '../src/icon-library/motion.js';

// A controllable Web Animation verifies cancellation and completion races.
function drawing() {
  const calls = [];
  function animate(frames, options) {
    let resolve, reject;
    const animation = {
      frames, options, playState: 'running',
      effect: {getTiming: () => options},
      finished: new Promise((yes, no) => { resolve = yes; reject = no; }),
      cancel() { this.playState = 'idle'; reject(new Error('Cancelled')); },
      finish() { this.playState = 'finished'; resolve(); }
    };
    calls.push(animation);
    return animation;
  }
  const accent = {style: {}, animate};
  const svg = {dataset: {}, style: {}, animate, querySelector: selector => {
    assert.equal(selector, 'image[data-tone="accent"]');
    return accent;
  }};
  return {svg, accent, calls};
}

test('all 30 catalog drawings play one bounded gesture and return to rest', async () => {
  assert.deepEqual(new Set(Object.keys(iconMotions)), new Set(iconFamily.map(icon => icon.name)));
  for (const icon of iconFamily) {
    const {svg, calls} = drawing();
    const animation = playIconMotion(svg, icon.name);
    assert.equal(calls.length, 1, icon.name);
    assert.equal(svg.dataset.motionState, 'running');
    assert.equal(animation.options.iterations, 1);
    assert.equal(animation.options.fill, 'none', 'No transform remains at rest');
    assert.ok(animation.options.duration >= 540 && animation.options.duration <= 880);
    assert.ok(animation.frames.length >= 3 || icon.name === 'working');
    assert.match(renderFamilyIcon(icon.name), /data-tone="accent"/);
    animation.finish();
    await animation.finished;
    assert.equal(svg.dataset.motionState, 'idle', icon.name);
  }
});

test('accent gestures move their drawn part while keeping the main drawing still', () => {
  for (const name of ['settings', 'outreach', 'upload', 'download', 'warning']) {
    const {svg, accent, calls} = drawing();
    playIconMotion(svg, name);
    assert.equal(svg.style.transformOrigin, undefined);
    assert.equal(accent.style.transformOrigin, '50% 50%');
    assert.equal(calls.length, 1);
  }
  const {svg, accent} = drawing();
  playIconMotion(svg, 'quotations');
  assert.equal(svg.style.transformOrigin, '50% 15%');
  assert.equal(accent.style.transformOrigin, undefined);
});

test('rapid replay cancels the old gesture without its completion ending the new one', async () => {
  const {svg} = drawing();
  const first = playIconMotion(svg, 'connections');
  const second = playIconMotion(svg, 'connections');
  assert.equal(first.playState, 'idle');
  await first.finished.catch(() => {});
  assert.equal(svg.dataset.motionState, 'running');
  second.finish();
  await second.finished;
  assert.equal(svg.dataset.motionState, 'idle');
});

test('each quiet preference suppresses every gesture and cancels an active replay', async () => {
  const root = (value, reduced = false) => ({dataset: {projectMotion: value}, classList: {contains: name => name === 'reduced-motion' && reduced}});
  assert.equal(iconMotionIsQuiet(root('signature')), false);
  assert.equal(iconMotionIsQuiet(root('quiet')), true);
  assert.equal(iconMotionIsQuiet(root('signature', true)), true);
  assert.equal(iconMotionIsQuiet(root('signature'), true), true);
  for (const {name} of iconFamily) {
    const {svg, calls} = drawing();
    assert.equal(playIconMotion(svg, name, {quiet: true}), null);
    assert.equal(calls.length, 0);
    assert.equal(svg.dataset.motionState, 'quiet');
  }
  const {svg, calls} = drawing();
  const first = playIconMotion(svg, 'working');
  playIconMotion(svg, 'working', {quiet: true});
  await first.finished.catch(() => {});
  assert.equal(calls.length, 1);
  assert.equal(svg.dataset.motionState, 'quiet');
  assert.equal(svg.dataset.motionDuration, undefined);
});

test('unsupported names cannot start an unrelated animation', () => {
  const {svg, calls} = drawing();
  for (const name of ['invented', 'constructor', '__proto__']) assert.throws(() => playIconMotion(svg, name), RangeError);
  assert.equal(calls.length, 0);
});

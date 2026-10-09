import test from "node:test";
import assert from "node:assert/strict";
import { createMapFlight, createMapExperience, mapGeometry, readMapSize } from "../src/cases/map-experience.js";

function deferred() {
  let resolve, reject;
  const promise = new Promise((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
function layer(readiness = Promise.resolve()) {
  const classes = new Set();
  const listeners = {};
  const animations = Array.from({ length: 29 }, () => ({ currentTime: null }));
  const value = {
    isConnected: true, classes, animations, removed: false, listeners,
    classList: { add: name => classes.add(name) },
    querySelectorAll: () => Array.from({ length: 28 }, () => ({ decode: () => readiness })),
    getAnimations: () => animations,
    addEventListener: (name, listener) => { listeners[name] = listener; },
    remove() { value.removed = true; value.isConnected = false; },
    closest: () => null,
  };
  return value;
}
function flightHarness() {
  let time = 0;
  const timers = new Map();
  let id = 0;
  return {
    flight: createMapFlight({ now: () => time, schedule: fn => { timers.set(++id, fn); return id; }, cancel: key => timers.delete(key) }),
    setTime: value => { time = value; }, timers,
  };
}

test("cold flight waits for every decoded frame before its clock starts", async () => {
  const { flight, setTime, timers } = flightHarness();
  const ready = deferred();
  const node = layer(ready.promise);
  assert.equal(flight.prepare(true, false), true);
  const connected = flight.connect(node);
  setTime(9000);
  assert.equal(node.classes.has("is-entering"), false);
  assert.equal(timers.size, 0);
  ready.resolve();
  await connected;
  assert.equal(node.classes.has("is-entering"), true);
  assert.equal(node.animations[0].currentTime, 0);
  assert.equal(flight.prepare(false, false), true);
});

test("a filter or data refresh resumes the complete flight at its elapsed time", async () => {
  const { flight, setTime } = flightHarness();
  flight.prepare(true, false);
  await flight.connect(layer());
  setTime(1700);
  assert.equal(flight.prepare(false, false), true);
  const replacement = layer();
  await flight.connect(replacement);
  assert.ok(replacement.animations.every(animation => animation.currentTime === 1700));
  replacement.listeners.animationend({ target: {}, animationName: "falcon-v13-frame-01" });
  assert.equal(replacement.removed, false);
  replacement.listeners.animationend({ target: replacement, animationName: "falcon-layer-presence" });
  assert.equal(replacement.removed, true);
  assert.equal(flight.prepare(false, false), false);
});

test("outdated frame decoding cannot start a removed view or a superseded Replay", async () => {
  const { flight } = flightHarness();
  const ready = deferred();
  flight.prepare(true, false);
  const obsolete = layer(ready.promise);
  const pending = flight.connect(obsolete);
  const replacement = layer();
  await flight.connect(replacement);
  ready.resolve();
  await pending;
  assert.equal(obsolete.classes.size, 0);
  const replay = layer();
  flight.prepare(true, false);
  await flight.connect(replay);
  assert.equal(replacement.removed, true);
  assert.equal(replay.animations[0].currentTime, 0);
});

test("reduced motion cancels pending flight; a failed asset does not freeze a pose", async () => {
  const { flight } = flightHarness();
  const ready = deferred();
  flight.prepare(true, false);
  const node = layer(ready.promise);
  const pending = flight.connect(node);
  assert.equal(flight.prepare(false, true), false);
  ready.resolve();
  await pending;
  assert.equal(node.classes.size, 0);
  assert.equal(node.removed, true);
  flight.prepare(true, false);
  const failed = layer(Promise.reject(new Error("Asset failed")));
  await flight.connect(failed);
  assert.equal(failed.removed, true);
  assert.equal(flight.prepare(false, false), false);
});

test("completion fallback and expired refresh remove transient layers", async () => {
  const { flight, timers, setTime } = flightHarness();
  flight.prepare(true, false);
  const node = layer();
  await flight.connect(node);
  [...timers.values()][0]();
  assert.equal(node.removed, true);
  flight.prepare(true, false);
  const next = layer();
  await flight.connect(next);
  setTime(4020);
  assert.equal(flight.prepare(false, false), false);
  assert.equal(next.removed, true);
});

test("resize rejects corrupt storage and preserves current layout as minimum", () => {
  for (const raw of [null, "bad", "null", '{"width":-99,"height":"400"}', '{"width":1e999}']) {
    assert.deepEqual(readMapSize(raw), { width: 0, height: 0 });
  }
  const base = mapGeometry(1100, { width: -900, height: NaN });
  assert.equal(base.width, (1100 - 16) * 9 / 14);
  assert.equal(base.height, 340);
});

test("maximum map preserves usable work width and has no empty added height", () => {
  for (const gridWidth of [850, 1100, 1500]) {
    const enlarged = mapGeometry(gridWidth, { width: 9000, height: 9000 });
    assert.equal(gridWidth - 16 - enlarged.width, 280);
    assert.equal(enlarged.height, enlarged.maximumHeight);
    assert.ok(enlarged.height >= 340 && enlarged.height <= 760);
    assert.ok(enlarged.height <= Math.max(340, (enlarged.width - 26) * .788 + 4));
  }
});

function resizeHarness() {
  const saved = [];
  const events = {};
  const styles = new Map();
  const attributes = new Map();
  const classes = new Set();
  let captured;
  const panel = { style: { setProperty: (name, value) => styles.set(name, value) }, classList: { add: name => classes.add(name), remove: name => classes.delete(name) } };
  const handle = {
    closest: () => panel, focus: () => {}, setAttribute: (name, value) => attributes.set(name, value),
    setPointerCapture: id => { captured = id; }, hasPointerCapture: id => captured === id, releasePointerCapture: () => { captured = null; },
    addEventListener: (name, fn) => { events[name] = fn; }, removeEventListener: name => { delete events[name]; },
  };
  const grid = { style: panel.style, getBoundingClientRect: () => ({ width: 1100 }), getAnimations: () => [] };
  const root = { querySelectorAll: () => [], getAnimations: () => [], querySelector: name => name === ".command-dashboard" ? grid : name === "[data-map-resize]" ? handle : null };
  const experience = createMapExperience({ readSize: () => null, saveSize: value => { saved.push(JSON.parse(value)); return true; }, now: () => 0 });
  return { experience, root, events, styles, saved, classes, attributes };
}

test("pointer resize captures drag, clamps minima and maxima, and saves on cancel", () => {
  const previous = globalThis.ResizeObserver;
  globalThis.ResizeObserver = class { observe() {} disconnect() {} };
  try {
    const { experience, root, events, styles, saved, classes } = resizeHarness();
    experience.connect(root);
    const event = { button: 0, pointerId: 1, clientX: 0, clientY: 0, preventDefault() {} };
    events.pointerdown(event);
    events.pointermove({ ...event, clientX: -900, clientY: -900 });
    assert.equal(parseFloat(styles.get("--command-map-width")), 1084 * 9 / 14);
    assert.equal(styles.get("--command-map-height"), "340px");
    events.pointermove({ ...event, clientX: 9000, clientY: 9000 });
    assert.equal(styles.get("--command-map-width"), "804px");
    events.pointercancel(event);
    assert.equal(saved.length, 1);
    assert.equal(classes.has("is-resizing"), false);
    experience.stop();
  } finally { globalThis.ResizeObserver = previous; }
});

test("keyboard resize persists through rebuild; Home cannot shrink below the original", () => {
  const previous = globalThis.ResizeObserver;
  globalThis.ResizeObserver = class { observe() {} disconnect() {} };
  try {
    const { experience, root, events, styles, saved } = resizeHarness();
    experience.connect(root);
    const press = key => events.keydown({ key, preventDefault() {} });
    press("ArrowRight"); press("ArrowDown");
    const width = styles.get("--command-map-width");
    assert.equal(styles.get("--command-map-height"), "364px");
    experience.connect(root);
    assert.equal(styles.get("--command-map-width"), width);
    press("End");
    assert.equal(styles.get("--command-map-width"), "804px");
    press("Home"); press("ArrowLeft"); press("ArrowUp");
    assert.equal(parseFloat(styles.get("--command-map-width")), 1084 * 9 / 14);
    assert.equal(styles.get("--command-map-height"), "340px");
    assert.deepEqual(saved.at(-1), { width: 0, height: 0 });
    experience.stop();
    assert.equal(Object.keys(events).length, 0);
  } finally { globalThis.ResizeObserver = previous; }
});

test("refresh preserves the map reveal clock and phases for both map views", () => {
  const previous = globalThis.ResizeObserver;
  globalThis.ResizeObserver = class { observe() {} disconnect() {} };
  try {
    const { root } = resizeHarness();
    let time = 0;
    const entry = { currentTime: null };
    const removed = [];
    root.querySelectorAll = () => [{ classList: { remove: value => removed.push(value) }, querySelector: () => ({ getAnimations: () => [entry] }) }];
    const compactScan = { currentTime: null, effect: { getTiming: () => ({ iterations: Infinity }) } };
    const expandedRoute = { currentTime: null, effect: { getTiming: () => ({ iterations: Infinity }) } };
    root.getAnimations = () => [compactScan, expandedRoute];
    const experience = createMapExperience({ readSize: () => null, saveSize: () => true, now: () => time });
    experience.prepareFlight(true, false);
    time = 500;
    experience.connect(root);
    assert.equal(entry.currentTime, 500);
    assert.equal(compactScan.currentTime, 500);
    assert.equal(expandedRoute.currentTime, 500);
    time = 1400;
    experience.connect(root);
    assert.deepEqual(removed, ["is-entering"]);
    assert.equal(expandedRoute.currentTime, 1400);
    experience.stop();
  } finally { globalThis.ResizeObserver = previous; }
});

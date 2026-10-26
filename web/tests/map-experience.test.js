import test from "node:test";
import assert from "node:assert/strict";
import { createMapFlight, createMapExperience, createMapViewport, mapGeometry, readMapSize } from "../src/cases/map-experience.js";

function deferred() {
  let resolve, reject;
  const promise = new Promise((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
function layer(readiness = Promise.resolve()) {
  const classes = new Set();
  const listeners = {};
  const animations = Array.from({ length: 39 }, () => ({ currentTime: null }));
  const value = {
    isConnected: true, classes, animations, removed: false, listeners,
    classList: { add: name => classes.add(name) },
    querySelectorAll: () => Array.from({ length: 38 }, () => ({ decode: () => readiness })),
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

test("resize rejects corrupt storage and uses the approved shorter starting height", () => {
  for (const raw of [null, "bad", "null", '{"width":-99,"height":"400"}', '{"width":1e999}']) {
    assert.deepEqual(readMapSize(raw), { width: 0, height: 0 });
  }
  const base = mapGeometry(1100, { width: -900, height: NaN });
  assert.equal(base.width, (1100 - 16) * 9 / 14);
  assert.equal(base.height, 416);
  assert.equal(base.minimumHeight, 416);
});

test("the shorter map keeps its width and restores saved enlargement above the new starting height", () => {
  const minimum = mapGeometry(400);
  assert.equal(minimum.height, 272);
  assert.equal(minimum.width, 384 * 9 / 14);
  const baseline = mapGeometry(1100);
  const saved = readMapSize('{"width":48,"height":48}');
  const restored = mapGeometry(1100, saved);
  assert.equal(restored.width, baseline.width + 48);
  assert.equal(restored.height, 464);
  assert.deepEqual(saved, { width: 48, height: 48 });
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
  const root = { style: panel.style, querySelectorAll: () => [], getAnimations: () => [], querySelector: name => name === ".command-dashboard" ? grid : name === "[data-map-resize]" ? handle : null };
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
    assert.equal(styles.get("--command-map-height"), "416px");
    events.pointermove({ ...event, clientX: 9000, clientY: 9000 });
    assert.equal(styles.get("--command-map-width"), "804px");
    events.pointercancel(event);
    assert.equal(saved.length, 1);
    assert.equal(classes.has("is-resizing"), false);
    experience.stop();
  } finally { globalThis.ResizeObserver = previous; }
});

test("keyboard resize persists through rebuild; Home restores the shorter starting size", () => {
  const previous = globalThis.ResizeObserver;
  globalThis.ResizeObserver = class { observe() {} disconnect() {} };
  try {
    const { experience, root, events, styles, saved } = resizeHarness();
    experience.connect(root);
    const press = key => events.keydown({ key, preventDefault() {} });
    press("ArrowRight"); press("ArrowDown");
    const width = styles.get("--command-map-width");
    assert.equal(styles.get("--command-map-height"), "440px");
    experience.connect(root);
    assert.equal(styles.get("--command-map-width"), width);
    press("End");
    assert.equal(styles.get("--command-map-width"), "804px");
    press("Home"); press("ArrowLeft"); press("ArrowUp");
    assert.equal(parseFloat(styles.get("--command-map-width")), 1084 * 9 / 14);
    assert.equal(styles.get("--command-map-height"), "416px");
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
    root.querySelectorAll = selector => selector.includes(".is-entering") ? [{ classList: { remove: value => removed.push(value) }, querySelector: () => ({ getAnimations: () => [entry] }) }] : [];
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

function viewportHarness() {
  function node() {
    const listeners = new Map(), attributes = new Map(), classes = new Set();
    let capture = null;
    return {
      listeners, attributes, classes, dataset: {},
      addEventListener(name, fn) { listeners.set(name, fn); },
      removeEventListener(name) { listeners.delete(name); },
      setAttribute(name, value) { attributes.set(name, value); },
      closest: () => null,
      classList: { add: name => classes.add(name), remove: name => classes.delete(name) },
      setPointerCapture(id) { capture = id; }, hasPointerCapture: id => capture === id,
      releasePointerCapture() { capture = null; },
      getScreenCTM: () => ({ a: 1, inverse: () => ({}) }),
      createSVGPoint: () => ({ x: 0, y: 0, matrixTransform() { return { x: this.x, y: this.y }; } }),
      emit(name, values = {}) {
        const event = { type: name, target: this, prevented: false, stopped: false,
          preventDefault() { this.prevented = true; }, stopImmediatePropagation() { this.stopped = true; }, ...values };
        listeners.get(name)?.(event);
        return event;
      },
    };
  }
  const maps = [node(), node()];
  const controls = [node(), node()].map(control => {
    control.parts = { output: {}, '[data-map-zoom="in"]': {}, '[data-map-zoom="out"]': {} };
    control.querySelector = selector => control.parts[selector];
    control.click = action => control.emit("click", { target: { closest: () => ({ dataset: { mapZoom: action } }) } });
    return control;
  });
  const styles = new Map();
  const root = { style: { setProperty: (name, value) => styles.set(name, value) }, querySelectorAll: selector => selector === ".regional-map" ? maps : controls };
  const camera = createMapViewport();
  const box = (index = 0) => maps[index].attributes.get("viewBox").split(" ").map(Number);
  return { camera, root, maps, controls, box, styles };
}

test("zoom through 150% grows both views without cropping or panning away any region", () => {
  const h = viewportHarness(); h.camera.connect(h.root);
  for (const scale of [1, 1.25, 1.5]) {
    assert.deepEqual(h.box(), [0, 0, 1000, 788]);
    assert.deepEqual(h.box(1), h.box());
    assert.equal(h.styles.get('--map-space-scale'), String(scale));
    assert.equal(h.controls[1].parts.output.textContent, `${scale * 100}%`);
    h.maps[0].emit('keydown', { key: 'ArrowRight' });
    h.maps[0].emit('focusin', { target: { closest: () => ({ getBBox: () => ({ x: 900, y: 100, width: 40, height: 40 }) }) } });
    assert.deepEqual(h.box(), [0, 0, 1000, 788]);
    assert.equal(h.maps[0].dataset.zoomed, 'false');
    if (scale < 1.5) h.controls[0].click('in');
  }
  h.camera.connect(h.root);
  assert.equal(h.styles.get('--map-space-scale'), '1.5');
  h.controls[1].click('in');
  assert.ok(h.box()[2] < 1000);
  assert.equal(h.maps[0].dataset.zoomed, 'true');
  h.controls[1].click('fit');
  assert.equal(h.styles.get('--map-space-scale'), '1');
  assert.deepEqual(h.box(), [0, 0, 1000, 788]);
  h.camera.stop();
});

test("map camera shares zoom, clamps bounds, survives rebuild and Full map resets both views", () => {
  const h = viewportHarness(); h.camera.connect(h.root);
  assert.deepEqual(h.box(), [0, 0, 1000, 788]);
  assert.equal(h.controls[0].parts['[data-map-zoom="out"]'].disabled, true);
  for (let i = 0; i < 20; i++) h.controls[0].click("in");
  assert.equal(h.controls[1].parts.output.textContent, "300%");
  assert.equal(h.controls[1].parts['[data-map-zoom="in"]'].disabled, true);
  for (let i = 0; i < 80; i++) h.maps[1].emit("keydown", { key: "ArrowRight" });
  const [x, , width] = h.box();
  assert.equal(x + width, 1000);
  h.camera.connect(h.root);
  assert.deepEqual(h.box(0), h.box(1));
  assert.equal(h.controls[0].parts.output.textContent, "300%");
  h.controls[1].click("fit");
  assert.deepEqual(h.box(), [0, 0, 1000, 788]);
  h.camera.stop();
  assert.equal(h.maps[0].listeners.size, 0);
  assert.equal(h.controls[0].listeners.size, 0);
});

test("map drag suppresses accidental selection; clicks, cancellation and specialist buttons stay usable", () => {
  const h = viewportHarness(); h.camera.connect(h.root);
  for (let i = 0; i < 4; i++) h.controls[0].click("in");
  const event = { button: 0, pointerId: 1, clientX: 100, clientY: 100 };
  h.maps[0].emit("pointerdown", event);
  h.maps[0].emit("pointermove", { ...event, clientX: 140 });
  assert.equal(h.box()[0], 85);
  assert.equal(h.maps[0].hasPointerCapture(1), true);
  h.maps[0].emit("pointerup", event);
  assert.equal(h.maps[0].emit("click").stopped, true);
  h.maps[0].emit("pointerdown", event);
  h.maps[0].emit("pointermove", { ...event, clientX: 102 });
  h.maps[0].emit("pointerup", event);
  assert.equal(h.maps[0].emit("click").stopped, false);
  h.maps[0].emit("pointerdown", event);
  h.maps[0].emit("pointermove", { ...event, clientX: 130 });
  h.maps[0].emit("pointercancel", event);
  assert.equal(h.maps[0].emit("click").stopped, false);
  h.maps[0].emit("pointerdown", { ...event, target: { closest: () => ({}) } });
  assert.equal(h.maps[0].hasPointerCapture(1), false);
  h.camera.stop();
});

test("map keyboard leaves child controls alone; plain scrolling works and modifier-wheel zoom anchors at pointer", () => {
  const h = viewportHarness(); h.camera.connect(h.root);
  assert.equal(h.maps[0].emit("keydown", { key: "+", target: {} }).prevented, false);
  assert.equal(h.maps[0].emit("wheel", { deltaY: -1 }).prevented, false);
  h.maps[0].emit("wheel", { ctrlKey: true, deltaY: -1, clientX: 900, clientY: 700 });
  assert.equal(h.controls[1].parts.output.textContent, "110%");
  assert.deepEqual(h.box(), [0, 0, 1000, 788]);
  h.maps[0].emit("keydown", { key: "+" });
  assert.equal(h.controls[0].parts.output.textContent, "135%");
  h.maps[0].emit("keydown", { key: "+" });
  h.maps[0].emit("wheel", { ctrlKey: true, deltaY: -1, clientX: 900, clientY: 700 });
  assert.equal(h.controls[0].parts.output.textContent, "170%");
  assert.ok(h.box()[0] > (1000 - h.box()[2]) / 2); // Higher zoom anchors at the pointer.
  h.maps[0].emit("keydown", { key: "Home" });
  assert.deepEqual(h.box(), [0, 0, 1000, 788]);
  h.camera.stop();
});

test("keyboard-focused map destinations are brought into view while zoomed", () => {
  const h = viewportHarness(); h.camera.connect(h.root);
  for (let i = 0; i < 8; i++) h.controls[0].click("in");
  h.maps[0].emit("focusin", { target: { closest: () => ({ getBBox: () => ({ x: 900, y: 100, width: 40, height: 40 }) }) } });
  const [x, y, width, height] = h.box();
  assert.ok(x <= 920 && x + width >= 920);
  assert.ok(y <= 120 && y + height >= 120);
  h.camera.stop();
});

/* Offline DOM/storage doubles: never touches the browser's saved preferences. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, 'column-resize.js'), 'utf8');
const saved = [14.408, 22.2464, 20.6529, 20.6927, 22];
const key = 'saqr.combined-course-plan.week-topic-widths.v1';
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-8, `${a} != ${b}`);
function mount(headerCount, savedValues = saved) {
  const element = () => ({style: {}, attrs: {}, listeners: {},
    addEventListener(name, listener) { this.listeners[name] = listener; },
    setAttribute(name, value) { this.attrs[name] = value; }, append() {}});
  const columns = [14, 28, 17, 18.7, 22.3].map(width => ({
    style: {}, getBoundingClientRect: () => ({width: width * 10})
  }));
  const headers = Array.from({length: headerCount}, (_, i) => ({
    ...element(), firstChild: {textContent: `Column ${i + 1}`},
    colSpan: i === headerCount - 1 ? 6 - headerCount : 1
  }));
  const reset = element(), handles = [], writes = [];
  const table = {style: {setProperty() {}}, querySelectorAll: selector => selector === 'col' ? columns : headers};
  const document = {querySelector: selector => selector === '#course-map table' ? table : reset,
    createElement() { const handle = element(); handles.push(handle); return handle; },
    documentElement: {classList: {add() {}, remove() {}}}};
  const localStorage = {getItem: name => name === key ? JSON.stringify(savedValues) : null,
    setItem: (name, value) => writes.push({name, widths: JSON.parse(value)})};
  vm.runInNewContext(code, {document, localStorage, window: {addEventListener() {}}});
  return {handles, writes, widths: () => columns.map(c => parseFloat(c.style.width)),
    press(index, key) { handles[index].listeners.keydown({key, preventDefault() {}}); }};
}
const merged = mount(4);
assert.deepEqual(merged.widths(), saved);
assert.equal(merged.writes.length, 0);
assert.equal(merged.handles.length, 3);
assert.equal(merged.handles[2].attrs['aria-valuetext'], '20.7% and 42.7%');
merged.press(2, 'ArrowLeft');
close(merged.widths()[2], saved[2] - 1);
close(merged.widths()[3] / merged.widths()[4], saved[3] / saved[4]);
merged.press(2, 'End');
close(merged.widths()[3], 17); close(merged.widths()[4], 22);
merged.press(2, 'Home'); close(merged.widths()[2], 17);
for (const write of merged.writes) {
  assert.equal(write.name, key); assert.equal(write.widths.length, 5);
  close(write.widths.reduce((a, b) => a + b), 100);
  write.widths.forEach((n, i) => assert.ok(n >= [6, 16, 17, 17, 22][i] - 1e-8));
  close(write.widths[0], saved[0]); close(write.widths[1], saved[1]);
}
const legacy = mount(5);
assert.equal(legacy.handles.length, 4); assert.equal(legacy.writes.length, 0);
legacy.press(0, 'ArrowRight'); close(legacy.widths()[0], saved[0] + 1);
close(legacy.widths()[1], saved[1] - 1);
assert.deepEqual(legacy.widths().slice(2), saved.slice(2));
for (const fixture of [saved, [14.408, 16, 23.2464, 22.4632, 23.8824]]) {
  const integrated = mount(3, fixture);
  assert.deepEqual(integrated.widths(), fixture);
  assert.equal(integrated.writes.length, 0);
  assert.equal(integrated.handles.length, 2);
  integrated.press(1, 'ArrowRight');
  close(integrated.widths()[1], fixture[1] + 1);
  close(integrated.widths()[0], fixture[0]);
  integrated.press(1, 'End');
  integrated.widths().slice(2).forEach((n, i) => close(n, [17, 17, 22][i]));
  integrated.press(1, 'Home'); close(integrated.widths()[1], 16);
  for (const write of integrated.writes) {
    assert.equal(write.name, key); assert.equal(write.widths.length, 5);
    close(write.widths.reduce((a, b) => a + b), 100);
    write.widths.forEach((n, i) => assert.ok(n >= [6, 16, 17, 17, 22][i] - 1e-8));
    close(write.widths[0], fixture[0]);
  }
}
console.log(JSON.stringify({status: 'Passed', threeFourAndFiveHeaderLayouts: true,
  savedFiveWidthsRestored: true, noWritesDuringLoad: true,
  mergedBoundaryAndMinimums: true, originalKeyAndFiveValuesPreserved: true}));

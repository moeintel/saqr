// Exercise legacy storage with isolated data, without touching browser preferences.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, 'decision-controls.js'), 'utf8');

class Element {
  constructor(tag = '') {
    this.tag = tag; this.children = []; this.events = {}; this.dataset = {};
    this.value = ''; this.checked = false; this.classList = { remove() {} };
  }
  append(...nodes) { this.children.push(...nodes); }
  prepend(node) { this.children = [node, ...this.children.filter(item => item !== node)]; }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(type, callback) { (this.events[type] ||= []).push(callback); }
  querySelector(selector) { return selector === 'summary' ? this.trigger : this.parts?.[selector]; }
  querySelectorAll() { return this.rows || []; }
  focus() {}
  fire(type) { for (const callback of this.events[type] || []) callback({ target: this }); }
}

function start(initial = {}) {
  const storage = new Map(Object.entries(initial));
  const writes = [];
  const rows = Array.from({ length: 8 }, (_, i) => {
    const row = new Element('tr');
    row.id = `concept-01-0${i + 1}`; row.dataset.concept = `01.0${i + 1}`;
    const advice = new Element('td');
    advice.dataset.suggestedDecision = ['need', 'need', 'class', 'check', 'defer', 'check', 'class', 'defer'][i];
    advice.dataset.previousRecommendation = ['use', 'use', 'test', 'test', 'later', 'use', 'use', 'skip'][i];
    row.parts = {
      '.personal-cell': new Element('td'), '.recommend-cell': advice,
      '.concept-bullet': { textContent: `Concept ${i + 1}` },
    };
    return row;
  });
  const body = new Element('tbody'); body.rows = rows;
  body.parts = { '.week-cell': new Element('th') };
  const table = new Element('table'); table.tBodies = [body];
  const nodes = Object.fromEntries([
    'decision-toolbar', 'recommendation-filter', 'personal-filter', 'decision-summary',
    'decision-storage-note', 'decision-empty', 'show-all-decisions',
  ].map(id => [`#${id}`, new Element()]));
  for (const id of ['recommendation-filter', 'personal-filter']) nodes[`#${id}`].trigger = new Element('summary');
  nodes['#course-map table'] = table;
  const document = {
    querySelector: key => nodes[key], querySelectorAll: () => [],
    createElement: tag => new Element(tag), addEventListener() {},
  };
  vm.runInNewContext(source, {
    document,
    localStorage: {
      getItem: key => storage.has(key) ? storage.get(key) : null,
      setItem: (key, value) => { writes.push(key); storage.set(key, value); },
    },
  });
  const select = index => rows[index].parts['.personal-cell'].children[0];
  const filterInput = (id, value) => nodes[`#${id}`].children[0].children
    .flatMap(item => item.children).find(item => item.tag === 'input' && item.value === value);
  return { storage, writes, nodes, rows, select, filterInput };
}

test('legacy choices retain raw intent; Test first never becomes Try in class automatically', () => {
  const legacy = Object.fromEntries(['add', 'keep', 'provider', 'learn', 'decide', 'test', 'later', 'skip']
    .map((value, i) => [`01.0${i + 1}`, value]));
  const initial = JSON.stringify(legacy);
  const filters = JSON.stringify({ recommendations: [], personal: ['add', 'keep'] });
  const app = start({ 'saqr.course-fit.decisions.v1': initial, 'saqr.course-fit.filters.v1': filters });
  assert.deepEqual(app.rows.map((_, i) => app.select(i).value), ['use', 'use', 'use', 'learn', '', 'test', 'later', 'skip']);
  assert.deepEqual(app.select(0).children.map(item => item.textContent), ['Not decided', 'Use in Saqr', 'Try in class', 'Later', 'Skip']);
  assert.equal(app.select(3).children.at(-1).textContent, 'Learn only');
  assert.equal(app.select(5).children.at(-1).textContent, 'Test first');
  assert.equal(app.filterInput('personal-filter', 'use').checked, true);
  assert.deepEqual(app.writes, []);
  app.select(0).value = 'class'; app.select(0).fire('change');
  assert.deepEqual(JSON.parse(app.storage.get('saqr.course-fit.decisions.v3')), { ...legacy, '01.01': 'class' });
  assert.equal(app.storage.get('saqr.course-fit.decisions.v1'), initial);
  const input = app.filterInput('personal-filter', 'class'); input.checked = true; input.fire('change');
  assert.deepEqual(JSON.parse(app.storage.get('saqr.course-fit.filters.v4')).personal, ['use', 'class']);
  assert.equal(app.storage.get('saqr.course-fit.filters.v1'), filters);
  assert.ok(app.writes.every(key => key === 'saqr.course-fit.decisions.v3' || key === 'saqr.course-fit.filters.v4'));
});

test('an old Test filter preserves exact rows across new work types', () => {
  const filters = JSON.stringify({ recommendations: ['test'], personal: [] });
  const app = start({ 'saqr.course-fit.filters.v3': filters });
  const visible = () => app.rows.filter(row => !row.hidden).map(row => row.dataset.concept);
  assert.deepEqual(visible(), ['01.03', '01.04']);
  assert.equal(app.filterInput('recommendation-filter', 'legacy:test').checked, true);
  assert.deepEqual(app.writes, []);
  const classInput = app.filterInput('recommendation-filter', 'class');
  classInput.checked = true; classInput.fire('change');
  assert.deepEqual(visible(), ['01.03', '01.04', '01.07']);
  const old = app.filterInput('recommendation-filter', 'legacy:test'); old.checked = false; old.fire('change');
  assert.deepEqual(visible(), ['01.03', '01.07']);
  assert.equal(app.storage.get('saqr.course-fit.filters.v3'), filters);
  const reopened = start(Object.fromEntries(app.storage));
  assert.deepEqual(reopened.rows.filter(row => !row.hidden).map(row => row.dataset.concept), visible());
  assert.equal(reopened.filterInput('recommendation-filter', 'class').checked, true);
  assert.equal(reopened.filterInput('recommendation-filter', 'legacy:test'), undefined);
  assert.deepEqual(reopened.writes, []);
});

test('saved Add/Keep filter aliases preserve prior Use membership rather than broadening to new groups', () => {
  const filters = JSON.stringify({ recommendations: ['add', 'keep'], personal: [] });
  const app = start({ 'saqr.course-fit.filters.v2': filters });
  assert.deepEqual(app.rows.filter(row => !row.hidden).map(row => row.dataset.concept), ['01.01', '01.02', '01.06', '01.07']);
  assert.equal(app.filterInput('recommendation-filter', 'legacy:use').checked, true);
  assert.equal(app.filterInput('recommendation-filter', 'need').checked, false);
  assert.deepEqual(app.writes, []);
  assert.equal(app.storage.get('saqr.course-fit.filters.v2'), filters);
});

test('current choices and multi-select filters win over old versions and combine across headers', () => {
  const app = start({
    'saqr.course-fit.decisions.v2': JSON.stringify({ '01.03': 'test' }),
    'saqr.course-fit.decisions.v3': JSON.stringify({ '01.03': 'class', '01.04': 'use', '01.06': 'test' }),
    'saqr.course-fit.filters.v3': JSON.stringify({ recommendations: ['use'], personal: [] }),
    'saqr.course-fit.filters.v4': JSON.stringify({ recommendations: ['class', 'check'], personal: ['class'] }),
  });
  assert.equal(app.select(2).value, 'class');
  assert.equal(app.select(5).value, 'test');
  assert.equal(app.select(5).children.at(-1).textContent, 'Test first');
  assert.deepEqual(app.rows.filter(row => !row.hidden).map(row => row.dataset.concept), ['01.03']);
  assert.equal(app.filterInput('recommendation-filter', 'class').checked, true);
  assert.equal(app.filterInput('recommendation-filter', 'check').checked, true);
  assert.deepEqual(app.writes, []);
});

test('built and deferred defaults require no choice and do not save a decision', () => {
  const app = start();
  assert.equal(app.select(3).children[0].textContent, 'Not required');
  assert.equal(app.select(4).children[0].textContent, 'Not required');
  assert.equal(app.select(0).children[0].textContent, 'Not decided');
  assert.ok(app.rows.every((_, i) => app.select(i).value === ''));
  assert.equal(app.rows.filter(row => !row.hidden).length, 8);
  assert.deepEqual(app.writes, []);
});

test('malformed current preferences never overwrite saved versions', () => {
  const app = start({ 'saqr.course-fit.decisions.v3': '{broken', 'saqr.course-fit.filters.v4': '[]' });
  assert.ok(app.rows.every((_, i) => app.select(i).value === ''));
  assert.equal(app.rows.filter(row => !row.hidden).length, 8);
  assert.deepEqual(app.writes, []);
});

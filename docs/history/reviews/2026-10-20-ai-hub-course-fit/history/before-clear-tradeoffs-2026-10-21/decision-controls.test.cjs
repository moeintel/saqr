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
    const advice = new Element('td'); advice.dataset.suggestedDecision = 'use';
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

test('old intent is retained; four new choices do not turn learning-only into Skip', () => {
  const legacy = Object.fromEntries(['add', 'keep', 'provider', 'learn', 'decide', 'test', 'later', 'skip']
    .map((value, i) => [`01.0${i + 1}`, value]));
  const initial = JSON.stringify(legacy);
  const filters = JSON.stringify({ recommendations: [], personal: ['add', 'keep'] });
  const app = start({ 'saqr.course-fit.decisions.v1': initial, 'saqr.course-fit.filters.v1': filters });
  assert.deepEqual(app.rows.map((_, i) => app.select(i).value), ['use', 'use', 'use', 'learn', '', 'test', 'later', 'skip']);
  assert.deepEqual(app.select(0).children.map(item => item.textContent), ['Not decided', 'Use in Saqr', 'Test first', 'Later', 'Skip']);
  assert.equal(app.select(3).children.at(-1).textContent, 'Previous: Learn only');
  assert.equal(app.filterInput('personal-filter', 'use').checked, true);
  assert.deepEqual(app.writes, []);
  app.select(0).value = 'test'; app.select(0).fire('change');
  assert.deepEqual(JSON.parse(app.storage.get('saqr.course-fit.decisions.v2')), { ...legacy, '01.01': 'test' });
  assert.equal(app.storage.get('saqr.course-fit.decisions.v1'), initial);
  const input = app.filterInput('personal-filter', 'test'); input.checked = true; input.fire('change');
  assert.deepEqual(JSON.parse(app.storage.get('saqr.course-fit.filters.v3')).personal, ['use', 'test']);
  assert.equal(app.storage.get('saqr.course-fit.filters.v1'), filters);
  assert.ok(app.writes.every(key => key === 'saqr.course-fit.decisions.v2' || key === 'saqr.course-fit.filters.v3'));
});

test('new saved choices and multi-selects win over old preferences', () => {
  const app = start({
    'saqr.course-fit.decisions.v1': JSON.stringify({ '01.01': 'skip' }),
    'saqr.course-fit.decisions.v2': JSON.stringify({ '01.01': 'use', '01.02': 'test' }),
    'saqr.course-fit.filters.v2': JSON.stringify({ recommendations: ['keep'], personal: ['use', 'test'] }),
  });
  assert.equal(app.select(0).value, 'use'); assert.equal(app.select(1).value, 'test');
  assert.equal(app.filterInput('personal-filter', 'use').checked, true);
  assert.equal(app.filterInput('personal-filter', 'test').checked, true);
  assert.equal(app.rows.filter(row => !row.hidden).length, 2);
  assert.deepEqual(app.writes, []);
});

test('malformed data starts undecided without overwriting either version', () => {
  const app = start({ 'saqr.course-fit.decisions.v2': '{broken', 'saqr.course-fit.filters.v2': '[]' });
  assert.ok(app.rows.every((_, i) => app.select(i).value === ''));
  assert.equal(app.rows.filter(row => !row.hidden).length, 8);
  assert.deepEqual(app.writes, []);
});


test('four advice groups restore earlier filters while preserving personal intent and old bytes', () => {
  const earlier = JSON.stringify({ recommendations: ['add', 'test', 'keep', 'provider', 'learn', 'decide'], personal: ['learn'] });
  const choices = JSON.stringify({ '01.01': 'learn', '01.02': 'keep' });
  const app = start({ 'saqr.course-fit.filters.v2': earlier, 'saqr.course-fit.decisions.v2': choices });
  const filter = app.nodes['#recommendation-filter'].children[0];
  assert.deepEqual(filter.children.slice(1).map(label => label.children[0]['aria-label']), ['Use in Saqr', 'Test first', 'Later', 'Skip']);
  assert.equal(app.filterInput('recommendation-filter', 'use').checked, true);
  assert.equal(app.filterInput('recommendation-filter', 'test').checked, true);
  assert.equal(app.select(0).value, 'learn');
  assert.equal(app.select(1).value, 'use');
  assert.equal(app.filterInput('personal-filter', 'learn').checked, true);
  assert.deepEqual(app.writes, []);
  const input = app.filterInput('recommendation-filter', 'later'); input.checked = true; input.fire('change');
  assert.deepEqual(JSON.parse(app.storage.get('saqr.course-fit.filters.v3')).recommendations, ['use', 'test', 'later']);
  assert.equal(app.storage.get('saqr.course-fit.filters.v2'), earlier);
  assert.equal(app.storage.get('saqr.course-fit.decisions.v2'), choices);
});

test('saved four-group advice filters take precedence on reopen', () => {
  const app = start({
    'saqr.course-fit.filters.v2': JSON.stringify({ recommendations: ['test'], personal: [] }),
    'saqr.course-fit.filters.v3': JSON.stringify({ recommendations: ['use'], personal: [] }),
  });
  assert.equal(app.filterInput('recommendation-filter', 'use').checked, true);
  assert.equal(app.filterInput('recommendation-filter', 'test').checked, false);
  assert.equal(app.rows.filter(row => !row.hidden).length, 8);
  assert.deepEqual(app.writes, []);
});

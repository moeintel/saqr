import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { renderComparison } from '../src/comparisons/table.js';

// Execute the real handlers with small DOM doubles; no browser boot or network.
function handlers({ unsaved = [], controls = [], api = {} } = {}) {
  const nodes = {
    'tab-content': { querySelectorAll: (selector) => selector.includes('data-unsaved') ? unsaved : controls },
    'toast': {}, 'case-workflow': { setAttribute(){}, scrollIntoView(){this.scrolled=true;}, focus(){this.focused=true;} },
  };
  const context = vm.createContext({
    document: { getElementById: (id) => nodes[id] },
    window: { matchMedia: () => ({ matches: false }), scrollY: 0, scrollTo() {} },
    history: { state: {} }, localStorage: { getItem: () => null },
    AGENTS: [], api, setTimeout: () => 1, clearTimeout() {},
    renderWorkflow: (_case, options) => `expanded=${options.expanded}`,
  });
  const source = readFileSync(new URL('../src/app.js', import.meta.url), 'utf8')
    .replace(/^import[\s\S]*?;\n/gm, '')
    .replace(/^boot\(\)\.catch[\s\S]*$/m, '');
  vm.runInContext(source + '\nthis.handlers = { state, mutation, contentClick, refreshCurrent, openCase };', context);
  return { ...context.handlers, nodes };
}

test('navigating to visible work details retains unsaved requirements and dirty state', async () => {
  const h = handlers();
  h.state.current = { id: 'case' }; h.state.dirty = true;
  const button = { dataset: { action: 'open-workflow' } };
  await h.contentClick({ target: { closest: () => button } });
  assert.equal(h.state.dirty, true);
  assert.equal(h.nodes['case-workflow'].scrolled,true);assert.equal(h.nodes['case-workflow'].focused,true);
  // The handler never replaces the tab containing the requirement editor.
  assert.equal(h.nodes['tab-content'].innerHTML, undefined);
});

test('an unrelated action cannot refresh away another unsaved form', async () => {
  const editor = { value: '250', dataset: { unsaved: 'true' } };
  const h = handlers({ unsaved: [editor] }); h.state.page = 'case';
  let called = false;
  await h.mutation({}, null, async () => { called = true; });
  assert.equal(called, false);
  assert.equal(editor.value, '250');
  assert.match(h.nodes.toast.textContent, /Save your other edits/);
});

test('a submitted editor is locked while saving and its previous disabled states return', async () => {
  const editor = { contains: () => false, querySelectorAll: () => [] };
  const active = { disabled: false, isConnected: true }, readonly = { disabled: true, isConnected: true };
  const h = handlers({ unsaved: [editor], controls: [active, readonly] }); h.state.page = 'case';
  let finish;
  const pending = h.mutation(null, editor, () => new Promise((resolve) => { finish = resolve; }));
  assert.equal(active.disabled, true); assert.equal(h.state.busy, true);
  finish(); await pending;
  assert.equal(active.disabled, false); assert.equal(readonly.disabled, true); assert.equal(h.state.busy, false);
});

test('a late refresh cannot replace the case opened after it started', async () => {
  let finish;
  const h = handlers({ api: { getCase: () => new Promise((resolve) => { finish = resolve; }), getKnowledge: async () => ({ candidates: [] }) } });
  h.state.current = { id: 'first' };
  const pending = h.refreshCurrent({ preserve: false });
  h.state.current = { id: 'second' }; h.state.openEpoch += 1;
  finish({ id: 'first' }); await pending;
  assert.equal(h.state.current.id, 'second');
});

test('an old malformed currency cannot crash the comparison view', () => {
  const html = renderComparison({ status: 'active', quotations: [], latest_decision_package: {
    is_stale: false, status: 'incomplete', requirement_version: 1,
    recommendation: { reason: 'Review source', buyer_authority: 'Buyer decides' },
    comparison: [{ supplier_id: 's', supplier_name: 'Synthetic', total: '10', currency: '$$$', gates: [], unknowns: [], eligible: false }],
  } });
  assert.match(html, /currency unknown/);
});

test('editing while a case loads cancels navigation and retains the current case', async () => {
  let finish;
  const h = handlers({ api: { getCase: () => new Promise((resolve) => { finish = resolve; }), getKnowledge: async () => ({ candidates: [] }) } });
  h.state.current = { id: 'first' };
  const pending = h.openCase('second', 'desk', false);
  h.state.editEpoch += 1; h.state.dirty = true;
  finish({ id: 'second' }); await pending;
  assert.equal(h.state.current.id, 'first'); assert.equal(h.state.dirty, true);
  assert.match(h.nodes.toast.textContent, /Navigation paused/);
});

test('opening working limits focuses the visible section without replacing unsaved inputs', async () => {
  const editor = { value: 'Buyer edit', dataset: { unsaved: 'true' } };
  const h = handlers({ unsaved: [editor] });
  const outer = { tagName: 'DETAILS', open: false };
  const inner = { tagName: 'DETAILS', open: false, parentElement: outer };
  let scrolled = false;
  h.nodes['case-authority'] = { parentElement: inner, setAttribute(){}, focus(){}, scrollIntoView() { scrolled = true; } };
  h.state.current = { id: 'case' }; h.state.dirty = true;
  await h.contentClick({ target: { closest: () => ({ dataset: { action: 'open-authority' } }) } });
  assert.equal(outer.open, false); assert.equal(inner.open, false); assert.equal(scrolled, true);
  assert.equal(editor.value, 'Buyer edit'); assert.equal(h.state.dirty, true);
  assert.equal(h.nodes['tab-content'].innerHTML, undefined);
});

test('navigating to recorded work leaves the brief untouched', async () => {
  const h = handlers();
  h.nodes['case-workflow-detail'] = { open: false };
  h.state.current = { id: 'case' }; h.state.dirty = true;
  await h.contentClick({ target: { closest: () => ({ dataset: { action: 'open-workflow' } }) } });
  assert.equal(h.nodes['case-workflow'].scrolled,true);
  assert.equal(h.nodes['tab-content'].innerHTML, undefined);
  assert.equal(h.state.dirty, true);
});

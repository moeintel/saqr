import {createSavedSearchController} from '../src/components/saved-search.js';
import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { renderSettingsCenter } from '../src/settings-center.js';

function navigation({ confirm = false } = {}) {
  const nodes = {
    toast: {},
    'settings-dialog': { open: false },
    workspace: { focus() {} },
  };
  const calls = [];
  const context = vm.createContext({
    document: { getElementById: id => nodes[id] },
    window: { matchMedia: () => ({ matches: false }), scrollTo() {}, confirm: () => confirm },
    history: { state: {} }, localStorage: { getItem: () => null },
    AGENTS: [], api: {}, createSavedSearchController, setTimeout: () => 1, clearTimeout() {}, calls,
  });
  const source = readFileSync(new URL('../src/app.js', import.meta.url), 'utf8')
    .replace(/^import[\s\S]*?;\n/gm, '')
    .replace(/^boot\(\)\.catch[\s\S]*$/m, '');
  vm.runInContext(source + `
    showPage = page => { state.page = page; calls.push(page); };
    renderDesk = () => {};
    updateUrl = mode => calls.push(mode);
    this.navigation = { state, handleBrandHome };
  `, context);
  const event = (overrides = {}) => ({
    button: 0,
    target: { closest: selector => selector === '[data-brand-home]' ? {} : null },
    preventDefault() { this.defaultPrevented = true; },
    ...overrides,
  });
  return { ...context.navigation, calls, nodes, event };
}

test('both complete brand blocks expose an accessible Home link and decorative image', () => {
  const main = readFileSync(new URL('../src/index.html', import.meta.url), 'utf8');
  const settings = renderSettingsCenter({ section: 'appearance', roles: ['buyer'] });
  assert.doesNotMatch(settings,/data-brand-home/);assert.match(main,/id="workspace-navigation"/);
  for (const markup of [renderWorkspaceNavigation(), renderWorkspaceNavigation({project:true})]) {
    assert.match(markup, /<a[^>]+data-brand-home[^>]+href="\/\?view=desk"[^>]+aria-label="Saqr home"/);
    assert.match(markup, /saqr-home-emblem[^>]*><img[^>]+alt=""/);
    assert.match(markup, /<small class="saqr-home-caption">Sourcing team<\/small>/);
  }
});

test('activating the brand returns from Settings to Command through existing navigation', () => {
  const h = navigation();
  h.state.page = 'settings'; h.state.current = { id: 'saved-case' };
  const event = h.event();
  h.handleBrandHome(event);
  assert.equal(event.defaultPrevented, true);
  assert.equal(h.state.page, 'desk');
  assert.equal(h.state.current, null);
  assert.deepEqual(h.calls, ['desk', 'push']);
});

test('brand navigation retains busy work and declined unsaved edits', () => {
  for (const flag of ['busy', 'dirty']) {
    const h = navigation();
    h.state.page = 'case'; h.state.current = { id: 'saved-case' }; h.state[flag] = true;
    h.handleBrandHome(h.event());
    assert.equal(h.state.page, 'case');
    assert.equal(h.state.current.id, 'saved-case');
    assert.deepEqual(h.calls, []);
  }
});

test('confirmed navigation uses the existing Home route', () => {
  const h = navigation({ confirm: true });
  h.state.page = 'case'; h.state.dirty = true;
  h.handleBrandHome(h.event());
  assert.equal(h.state.page, 'desk');
  assert.deepEqual(h.calls, ['desk', 'push']);
});

test('modified and secondary clicks keep native link behavior', () => {
  for (const modifier of [{ metaKey: true }, { ctrlKey: true }, { shiftKey: true }, { altKey: true }, { button: 1 }]) {
    const h = navigation();
    const event = h.event(modifier);
    h.handleBrandHome(event);
    assert.equal(event.defaultPrevented, undefined);
    assert.deepEqual(h.calls, []);
  }
});


test('navigation and circle falcons share one light animation with the same timing and motion preferences',()=>{
 const brand=readFileSync(new URL('../src/brand-home.css',import.meta.url),'utf8');
 const orbit=readFileSync(new URL('../src/agents/orbit.css',import.meta.url),'utf8');
 const shared=brand.slice(brand.lastIndexOf('@media(prefers-reduced-motion:no-preference)'));
 assert.match(shared,/html:not\(\.reduced-motion\) \.navigation \.saqr-home \.saqr-home-emblem::before,/);
 assert.match(shared,/html:not\(\.reduced-motion\) \.agent-orbit \.team-center \.hub-seal::before,/);
 assert.match(shared,/html:not\(\.reduced-motion\) \.agent-orbit \.team-center \.hub-seal::after \{ animation:saqr-signature-light 14s ease-in-out infinite!important/);
 assert.equal((brand.match(/@keyframes saqr-signature-light/g)||[]).length,1);
 assert.doesNotMatch(orbit,/@keyframes seal-light|@keyframes seal-activate|animation:seal-light|animation:seal-activate/);
 assert.match(orbit,/@media\(prefers-reduced-motion:reduce\)/);
});

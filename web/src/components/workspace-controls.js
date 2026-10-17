import {escapeHtml as escape} from '../comparisons/table.js';
import {renderFamilyIcon} from '../icon-library/icons.js';

export function themeIcon(dark = false) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${dark ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>' : '<path d="M20.5 13.3A8.5 8.5 0 0 1 10.7 3.5a8.5 8.5 0 1 0 9.8 9.8Z"/>'}</svg>`;
}

export function renderWorkspaceControls({principal, appearance = 'light', project = false} = {}) {
  const dark = appearance === 'dark', label = dark ? 'Use light appearance' : 'Use dark appearance';
  const identity = principal?.display_name || 'Your profile';
  const link = (id, text, href, icon) => `<a role="menuitem" tabindex="-1" data-workspace-destination="${id}" href="${href}">${renderFamilyIcon(icon,{size:20})}<span>${text}</span></a>`;
  return `<div class="workspace-controls" aria-label="Workspace controls"><button class="workspace-theme" type="button" data-workspace-theme aria-label="${label}" title="${label}" aria-pressed="${dark}">${themeIcon(dark)}</button><button class="workspace-appearance-trigger" type="button" data-workspace-appearance${project ? '' : ' aria-haspopup="dialog" aria-controls="workspace-appearance" aria-expanded="false"'}>Appearance</button><div class="workspace-profile"><button class="workspace-profile-trigger" type="button" data-workspace-profile aria-haspopup="menu" aria-expanded="false" aria-label="Profile and preferences: ${escape(identity)}">${renderFamilyIcon('profile',{size:24})}<span>Profile</span><span aria-hidden="true">⌄</span></button><div class="workspace-profile-menu" role="menu" aria-label="Profile and preferences" hidden><header><strong>${escape(identity)}</strong><small>${principal ? principal.development ? 'Development identity · loopback only' : 'Verified session' : 'Your workspace preferences'}</small></header>${link('profile','Profile &amp; start page','/?view=settings&amp;workspace=personal&amp;section=profile','profile')}${link('settings','Settings','/?view=settings&amp;workspace=personal&amp;section=appearance','settings')}${project ? '<button role="menuitem" tabindex="-1" type="button" id="project-appearance-trigger" data-workspace-document aria-haspopup="dialog" aria-controls="project-appearance">Document appearance</button>' : ''}<div class="workspace-menu-divider"></div>${link('about','About Saqr','/?view=about','method')}${principal && !principal.development ? '<button role="menuitem" tabindex="-1" type="button" data-workspace-logout>Sign out</button>' : ''}</div></div></div>`;
}

export function syncWorkspaceControls(root, appearance) {
  const dark = appearance === 'dark', label = dark ? 'Use light appearance' : 'Use dark appearance';
  for (const button of root.querySelectorAll('[data-workspace-theme]')) {
    button.innerHTML = themeIcon(dark);
    button.setAttribute('aria-pressed', String(dark));
    button.setAttribute('aria-label', label);
    button.title = label;
  }
}

// One delegated binding survives page rerenders and keeps normal modified links usable.
export function bindWorkspaceControls({root, onTheme, onAppearance, onDocumentAppearance, onNavigate, onLogout, onError = () => {}}) {
  let opened = null;
  function close(restoreFocus = false) {
    if (!opened) return;
    const {menu, trigger} = opened;
    menu.hidden = true;
    trigger.setAttribute('aria-expanded','false');
    opened = null;
    if (restoreFocus && trigger.isConnected) trigger.focus();
  }
  const run = action => Promise.resolve().then(action).catch(onError);
  function open(trigger, last = false) {
    close();
    const menu = trigger.parentElement.querySelector('[role="menu"]');
    menu.hidden = false;
    trigger.setAttribute('aria-expanded','true');
    opened = {menu, trigger};
    const items = menu.querySelectorAll('[role="menuitem"]');
    items[last ? items.length-1 : 0]?.focus();
  }
  root.addEventListener('click', event => {
    const control = event.target.closest('[data-workspace-theme],[data-workspace-profile],button[data-workspace-appearance],[data-workspace-destination],[data-workspace-logout],[data-workspace-document]');
    if (!control) { if (!event.target.closest('.workspace-profile')) close(); return; }
    if (event.defaultPrevented) return;
    if (control.hasAttribute('data-workspace-profile')) {
      if (opened?.trigger === control) close(true); else open(control);
      return;
    }
    if (control.hasAttribute('data-workspace-document')) { close(); run(() => onDocumentAppearance?.()); return; }
    const modified = event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey;
    if (control.hasAttribute('data-workspace-destination')) {
      if (modified || !onNavigate) return;
      event.preventDefault(); close();
      run(() => onNavigate(control.dataset.workspaceDestination));
      return;
    }
    const anchor = control.closest('.workspace-profile')?.querySelector('[data-workspace-profile]') || control;
    close();
    if (control.hasAttribute('data-workspace-theme')) run(() => onTheme(control));
    else if (control.hasAttribute('data-workspace-appearance')) run(() => onAppearance(anchor));
    else if (control.hasAttribute('data-workspace-logout')) run(() => onLogout?.());
  });
  root.addEventListener('keydown', event => {
    const trigger = event.target.closest('[data-workspace-profile]');
    if (trigger && ['ArrowDown','ArrowUp'].includes(event.key)) {
      event.preventDefault(); open(trigger,event.key === 'ArrowUp'); return;
    }
    if (!opened) return;
    if (event.key === 'Escape') { event.preventDefault(); close(true); return; }
    if (event.key === 'Tab') { close(); return; }
    if (event.key === ' ' && event.target.matches('a[role="menuitem"]')) { event.preventDefault(); event.target.click(); return; }
    if (!opened.menu.contains(event.target) || !['ArrowDown','ArrowUp','Home','End'].includes(event.key)) return;
    event.preventDefault();
    const items = [...opened.menu.querySelectorAll('[role="menuitem"]')], i = items.indexOf(event.target);
    items[event.key === 'Home' ? 0 : event.key === 'End' ? items.length-1 : (i+(event.key === 'ArrowDown' ? 1 : -1)+items.length)%items.length].focus();
  });
  root.addEventListener('focusin', event => { if (opened && !opened.trigger.parentElement.contains(event.target)) close(); });
  return {close};
}

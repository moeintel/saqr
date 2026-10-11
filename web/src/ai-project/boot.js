import {mountFamilyIconSlots,bindFamilyIconClicks} from '../icon-library/application.js?v=20261011-icon-placement';
import {mountProjectAppearance,projectPalettes,normalizeLogoTreatment} from './project-appearance.js?v=20261010-soft-large-pairs';
import {projectReturnPath} from './navigation.js';

const host = document.getElementById('main-content');
const workspace = window.MAAI_PROJECT_WORKSPACE;
const returnPath = projectReturnPath(new URLSearchParams(location.search).get('return'));
document.getElementById('return-to-saqr').href = '/?view=desk';
document.getElementById('return-to-workspace').href = returnPath;
// Only the outer Saqr frame follows the main workspace. Document styling stays independent.
const shellRoot = document.documentElement;
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
function refreshShell() {
  let extra = {}, profile = {};
  try {
    extra = JSON.parse(localStorage.getItem('saqr.workspaceAppearance.v1') || '{}') || {};
    profile = JSON.parse(localStorage.getItem('saqr.visualProfile') || '{}') || {};
    shellRoot.dataset.sidebarMode = localStorage.getItem('saqr.sidebarMode') === 'icons' ? 'icons' : 'expanded';
  } catch { /* The frame remains usable without browser storage. */ }
  const palette = Object.hasOwn(projectPalettes,extra.palette) ? projectPalettes[extra.palette] : projectPalettes['prussian-oxblood'];
  shellRoot.dataset.workspaceLogo = normalizeLogoTreatment(extra.logo);
  shellRoot.dataset.shellAppearance = extra.appearance === 'system' ? (systemDark.matches ? 'dark' : 'light') : profile.appearance === 'dark' ? 'dark' : 'light';
  shellRoot.style.setProperty('--workspace-brand-ink',extra.swapped === true ? palette.accent : palette.ink);
  shellRoot.style.setProperty('--workspace-brand-accent',extra.swapped === true ? palette.ink : palette.accent);
  const button = document.querySelector('[data-sidebar-toggle]');
  const expanded = shellRoot.dataset.sidebarMode !== 'icons';
  button.setAttribute('aria-expanded',String(expanded));
  button.setAttribute('aria-label',expanded ? 'Collapse sidebar' : 'Expand sidebar');
  button.title = expanded ? 'Collapse sidebar' : 'Expand sidebar';
}
refreshShell();
mountFamilyIconSlots(document);
bindFamilyIconClicks(document);
window.addEventListener('storage',refreshShell);
systemDark.addEventListener('change',refreshShell);
document.querySelector('[data-sidebar-toggle]').addEventListener('click',()=>{
  const mode = shellRoot.dataset.sidebarMode === 'icons' ? 'expanded' : 'icons';
  try { localStorage.setItem('saqr.sidebarMode',mode); } catch { /* Keep the session control usable. */ }
  refreshShell();
  shellRoot.dataset.sidebarMode = mode;
  const button = document.querySelector('[data-sidebar-toggle]');
  button.setAttribute('aria-expanded',String(mode === 'expanded'));
  button.setAttribute('aria-label',mode === 'expanded' ? 'Collapse sidebar' : 'Expand sidebar');
  button.title = button.getAttribute('aria-label');
});
mountProjectAppearance(document.getElementById('project-appearance-trigger'));

function currentSection() {
  return workspace.sectionId(new URLSearchParams(location.hash.slice(1)).get('project') || 'implementation');
}
function recordSection(section) {
  const params = new URLSearchParams({view:'projects', project:section});
  if (location.hash !== `#${params}`) history.pushState(null, '', `#${params}`);
}

try {
  if (!workspace) throw new Error('The project renderer did not load.');
  host.innerHTML = workspace.render({standalone:true, section:currentSection()});
  const root = host.querySelector('[data-sourcing-workspace]');
  root.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link || link.getAttribute('href').startsWith('#')) return;
    const target = new URL(link.href);
    if (target.origin === location.origin && target.pathname === location.pathname) {
      target.searchParams.set('return', returnPath);
      link.href = target.href;
    }
  }, {capture:true});
  workspace.mount(root, {onNavigate:recordSection});
  window.addEventListener('popstate', () => workspace.navigate(root, currentSection()));
  window.addEventListener('hashchange', () => {
    const params = new URLSearchParams(location.hash.slice(1));
    if (params.has('project')) workspace.navigate(root, currentSection(), {focus:false});
  });
  await document.fonts.ready;
  host.focus({preventScroll:true});
} catch (error) {
  console.error('Saqr project workspace could not load.', error);
  host.replaceChildren();
  const message = document.createElement('p');
  message.className = 'ai-project-load-error';
  message.textContent = 'The project documents could not load. Refresh this page to try again, or return to Saqr.';
  host.append(message);
}

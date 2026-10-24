import {mountProjectAppearance} from './project-appearance.js';
import {projectReturnPath} from './navigation.js';

const host = document.getElementById('main-content');
const workspace = window.MAAI_PROJECT_WORKSPACE;
const returnPath = projectReturnPath(new URLSearchParams(location.search).get('return'));
document.getElementById('return-to-saqr').href = returnPath;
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

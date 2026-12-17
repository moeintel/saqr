import {mountProjectTileOrder} from './tile-order.js?v=20261110-fall-assignments';
import {mountCapstoneView} from './capstone.js?v=20261108-full-proposal';
import {mountFinalCapstoneSlides,finalDeckPowerPoint} from './capstone-full-slides.js?v=20261108-deck-toolbar';
import {mountProjectReferenceViews} from './project-reference-views.js?v=20261109-a4-pagination';
import {mountAssignmentView} from './assignment-view.js?v=20261112-fall-final';
import {mountFamilyIconSlots,bindFamilyIconClicks} from '../icon-library/application.js?v=20261011-icon-placement';
import {mountProjectAppearance,projectPalettes,normalizeLogoTreatment} from './project-appearance.js?v=20261015-shared-header';
import {projectReturnPath} from './navigation.js?v=20261009-integration-repairs';
import {projectDocumentHash,projectDocumentSelection,normalizeJourneyHash,normalizeHandoffHash,normalizeAnlpHash} from './project-document-navigation.js?v=20261206-fall-documents';
import {mountProjectDocuments} from './project-document-views.js?v=20261206-fall-documents';
import {api} from '../api.js';
import {renderFamilyIcon} from '../icon-library/icons.js';
import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,observeWorkspaceHeader} from '../components/workspace-shell.js?v=20261206-fall-documents';
import {renderWorkspaceControls,syncWorkspaceControls,bindWorkspaceControls} from '../components/workspace-controls.js?v=20261015-sidebar-usage';
import {bindWorkspaceAiSwitch} from '../components/workspace-ai-switch.js';

const host = document.getElementById('main-content');
const workspace = window.MAAI_PROJECT_WORKSPACE;
const returnPath = projectReturnPath(new URLSearchParams(location.search).get('return'));
document.getElementById('workspace-navigation').innerHTML = renderWorkspaceNavigation({project:true});
const isCapstoneSection = section => section==='inference-autopilot'||section==='capstone-final-slides';
const initialSection = currentSection();
const initialNav = isCapstoneSection(initialSection)?'capstone-nav':'ai-project-nav';
normalizeFinalDeckHash(initialSection);
document.getElementById(initialNav).setAttribute('aria-current','page');
document.getElementById('workspace-header').innerHTML = renderWorkspaceHeader({project:true});
document.getElementById('workspace-title').insertAdjacentHTML('afterend',`
  <div class="capstone-tabs" role="tablist" aria-label="Capstone views" hidden>
    <button id="capstone-proposal-tab" type="button" role="tab" aria-controls="sourcing-panel-inference-autopilot" data-capstone-tab="inference-autopilot">Proposal</button>
    <button id="capstone-final-slides-tab" type="button" role="tab" aria-controls="sourcing-panel-capstone-final-slides" data-capstone-tab="capstone-final-slides">Final deck</button>
  </div>`);
const capstoneTabs = document.querySelector('.capstone-tabs');
function syncProjectIdentity(section) {
  const page = isCapstoneSection(section)?'capstone':'project';
  const heading = workspaceHeading({page});
  document.title = heading.title + (page==='project'?' · Saqr':' · AIXORA');
  syncWorkspaceHeader(document,heading);
}
syncProjectIdentity(currentSection());
observeWorkspaceHeader();
document.getElementById('return-to-workspace').href = returnPath;
// Only the outer Saqr frame follows the main workspace. Document styling stays independent.
const shellRoot = document.documentElement;
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
let shellThemeSaving = false;
let documentAppearance;
let verifiedProfile = null;
let references;
let documents;
let workspaceAi;
const controlsHost = document.getElementById('workspace-header-controls');
function mountSectionDownload(section) {
  const controls = controlsHost.querySelector('.workspace-controls');
  controls.querySelector('.proposal-toolbar-download,.capstone-toolbar-download')?.remove();
  const pdf = workspace?.assignmentDownload(section);
  if (pdf) {
    const download = document.createElement('a');
    download.className = 'proposal-toolbar-download';
    download.href = pdf.href;
    download.download = pdf.filename;
    download.title = pdf.title || pdf.label;
    download.setAttribute('aria-label', pdf.label);
    download.innerHTML = renderFamilyIcon('download', {size:16});
    const label = document.createElement('span');
    label.textContent = pdf.visibleLabel || 'Download PDF';
    download.append(label);
    controls.prepend(download);
    return;
  }
  if (!isCapstoneSection(section)) return;
  const finalDeck = section==='capstone-final-slides';
  const download = finalDeck
    ? document.createElement('a')
    : host.querySelector('.capstone-download a')?.cloneNode();
  if (!download) return;
  if (finalDeck) {
    download.href = finalDeckPowerPoint;
    download.download = '';
    download.title = 'Download PowerPoint';
  }
  download.className = 'capstone-toolbar-download';
  download.setAttribute('aria-label', finalDeck?'Download PowerPoint':'Download AIXORA proposal PDF');
  download.innerHTML = renderFamilyIcon('download', {size:20});
  controls.prepend(download);
}
function controlsNotice(message) {
  const notice = document.getElementById('project-controls-notice');
  notice.textContent = message;
  notice.hidden = !message;
}
function refreshShell() {
  let extra = {}, profile = {};
  try {
    extra = JSON.parse(localStorage.getItem('saqr.workspaceAppearance.v1') || '{}') || {};
    profile = JSON.parse(localStorage.getItem('saqr.visualProfile') || '{}') || {};
    shellRoot.dataset.sidebarMode = localStorage.getItem('saqr.sidebarMode') === 'icons' ? 'icons' : 'expanded';
  } catch { /* The frame remains usable without browser storage. */ }
  if (verifiedProfile) profile = {style:verifiedProfile.visual_style,appearance:verifiedProfile.appearance};
  shellRoot.dataset.visualStyle = ['precision','editorial','command'].includes(profile.style) ? profile.style : 'precision';
  try { shellRoot.dataset.textScale = ['standard','large','larger'].includes(localStorage.getItem('saqr.textScale')) ? localStorage.getItem('saqr.textScale') : 'standard'; } catch { /* Keep the shared default. */ }
  if (verifiedProfile && ['standard','large','larger'].includes(verifiedProfile.text_scale)) shellRoot.dataset.textScale = verifiedProfile.text_scale;
  const palette = Object.hasOwn(projectPalettes,extra.palette) ? projectPalettes[extra.palette] : projectPalettes['prussian-oxblood'];
  shellRoot.dataset.workspaceLogo = normalizeLogoTreatment(extra.logo);
  shellRoot.dataset.shellAppearance = extra.appearance === 'system' ? (systemDark.matches ? 'dark' : 'light') : profile.appearance === 'dark' ? 'dark' : 'light';
  shellRoot.style.setProperty('--workspace-brand-ink',extra.swapped === true ? palette.accent : palette.ink);
  shellRoot.style.setProperty('--workspace-brand-accent',extra.swapped === true ? palette.ink : palette.accent);
  syncWorkspaceControls(controlsHost,shellRoot.dataset.shellAppearance);
  const button = document.querySelector('[data-sidebar-toggle]');
  const expanded = shellRoot.dataset.sidebarMode !== 'icons';
  button.setAttribute('aria-expanded',String(expanded));
  button.setAttribute('aria-label',expanded ? 'Collapse sidebar' : 'Expand sidebar');
  button.title = expanded ? 'Collapse sidebar' : 'Expand sidebar';
}
async function toggleShellAppearance() {
  if (shellThemeSaving) return;
  shellThemeSaving = true;
  const controls = [...controlsHost.querySelectorAll('[data-workspace-theme],[data-workspace-profile]')];
  controls.forEach(button=>button.disabled=true);
  controlsNotice('');
  try {
    const appearance = shellRoot.dataset.shellAppearance === 'dark' ? 'light' : 'dark';
    const saved = await api.updatePreferences({appearance});
    verifiedProfile = saved.values;
    // Patch only appearance in the shared browser cache. Document preferences are separate.
    try {
      const extra = JSON.parse(localStorage.getItem('saqr.workspaceAppearance.v1') || '{}') || {};
      localStorage.setItem('saqr.workspaceAppearance.v1',JSON.stringify({...extra,appearance}));
      localStorage.setItem('saqr.visualProfile',JSON.stringify({style:saved.values.visual_style,appearance:saved.values.appearance}));
    } catch { controlsNotice('Saved to your profile. Browser storage is unavailable.'); }
    refreshShell();
    shellRoot.dataset.shellAppearance = saved.values.appearance;
    syncWorkspaceControls(controlsHost,saved.values.appearance);
  } catch {
    controlsNotice('Appearance was not saved. Your previous choice is retained.');
  } finally {
    controls.forEach(button=>button.disabled=false);
    shellThemeSaving = false;
  }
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
bindWorkspaceControls({
  root:document,onTheme:toggleShellAppearance,
  onAppearance:()=>location.assign('/?view=settings&workspace=personal&section=appearance'),
  onDocumentAppearance:()=>documentAppearance?.open(),
  onLogout:async()=>{workspaceAi?.destroy();await api.logout();location.assign('/?view=desk');},
  onError:()=>controlsNotice('The requested action could not finish. Your saved work is retained.'),
});
function mountDocumentAppearance() {
  documentAppearance = mountProjectAppearance(document.getElementById('project-appearance-trigger'),{anchor:()=>controlsHost.querySelector('[data-workspace-profile]'),bindTrigger:false});
}
async function readWorkspaceProfile() {
  try {
    const saved = await api.preferences();
    verifiedProfile = saved.values;
    try {
      localStorage.setItem('saqr.visualProfile',JSON.stringify({style:saved.values.visual_style,appearance:saved.values.appearance}));
      localStorage.setItem('saqr.textScale',saved.values.text_scale);
    } catch { controlsNotice('Your saved workspace appearance is active. Browser storage is unavailable.'); }
    refreshShell();
    references?.activate(currentSection());
  } catch { controlsNotice('Workspace preferences could not be refreshed. Cached appearance is retained.'); }
}
// Read signed-in identity once. No model, research or supplier request is made.
api.authStatus().then(async session=>{
  controlsHost.innerHTML = renderWorkspaceControls({project:true,principal:session.authenticated?session.principal:null,appearance:shellRoot.dataset.shellAppearance});
  mountSectionDownload(currentSection());
  mountFamilyIconSlots(controlsHost);
  mountDocumentAppearance();
  document.getElementById('session-status').textContent = session.authenticated ? `Signed in as ${session.principal?.display_name || session.principal?.email || 'your account'}` : 'Not signed in';
  if (!session.authenticated) return;
  workspaceAi=bindWorkspaceAiSwitch({api,canControl:session.principal.roles.includes('release_owner'),
    onChanged:runtime=>controlsNotice(runtime.state==='accepting'?'AI work is on. Case approvals and spending limits still apply.':'AI work is off. Saved work is kept; existing work can finish.')});
  await workspaceAi.refresh();
  await readWorkspaceProfile();
}).catch(()=>{controlsNotice('Your session could not be verified.');mountDocumentAppearance();});

function currentSection() {
  const canonical=normalizeAnlpHash(normalizeHandoffHash(normalizeJourneyHash(location.hash)));
  if(canonical!==location.hash)history.replaceState(history.state,'',canonical);
  const params = new URLSearchParams(canonical.slice(1));
  const project = params.get('project') || 'implementation';
  if (project==='capstone-slides'||(project==='inference-autopilot'&&
    ['slides','full-slides','compare','final-slides'].includes(params.get('tab')))) return 'capstone-final-slides';
  return workspace.sectionId(project);
}
function sectionHash(section) {
  if(['software-review','refactor-journey','professor-handoff','anlp-presentation'].includes(section))return documents?.route(section)||projectDocumentHash(section,projectDocumentSelection(section,new URLSearchParams(location.hash.slice(1))));
  const params = new URLSearchParams({view:'projects', project:isCapstoneSection(section)?'inference-autopilot':section});
  if (section==='capstone-final-slides') params.set('tab','final-slides');
  return `#${params}`;
}
function normalizeFinalDeckHash(section) {
  if (section!=='capstone-final-slides') return;
  const hash=sectionHash(section);
  if (location.hash!==hash) history.replaceState(history.state,'',hash);
}
function recordSection(section) {
  const hash = sectionHash(section);
  if (location.hash !== hash) history.pushState(null,'',hash);
}

try {
  if (!workspace) throw new Error('The project renderer did not load.');
  host.innerHTML = workspace.render({standalone:true, section:currentSection(), tileRail:true});
  const root = host.querySelector('[data-sourcing-workspace]');
  const projectTabs = root.querySelector('.project-tile-rail');
  const capstone = mountCapstoneView(root);
  const finalSlideHost = root.querySelector('[data-capstone-final-slides]');
  root.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link || link.getAttribute('href').startsWith('#')) return;
    const target = new URL(link.href);
    if (target.origin === location.origin && target.pathname === location.pathname) {
      target.searchParams.set('return', returnPath);
      link.href = target.href;
    }
  }, {capture:true});
  references=mountProjectReferenceViews(root,{preferences:()=>verifiedProfile||{}});
  const assignment=mountAssignmentView(root);
  const proposal=mountAssignmentView(root,{proposal:true});
  documents=mountProjectDocuments(root,{onNavigate:hash=>{if(location.hash!==hash)history.pushState(null,'',hash);}});
  window.addEventListener('pagehide',()=>documents.destroy(),{once:true});
  function activateSection(section) {
    syncProjectIdentity(section);
    mountSectionDownload(section);
    capstoneTabs.hidden = !isCapstoneSection(section);
    for (const tab of capstoneTabs.querySelectorAll('[data-capstone-tab]')) {
      const active = tab.dataset.capstoneTab===section;
      tab.setAttribute('aria-selected',String(active));
      tab.tabIndex = active?0:-1;
    }
    references.activate(section);
    documents.activate(section);
    assignment.activate(section);
    proposal.activate(section);
    capstone.activate(section);
    if(section==='capstone-final-slides') mountFinalCapstoneSlides(finalSlideHost);
  }
  workspace.mount(root, {
    tabHost: projectTabs,
    onNavigate: section => {recordSection(section);activateSection(section);}
  });
  function selectCapstoneTab(tab) {
    const section = tab.dataset.capstoneTab;
    if (currentSection()!==section) {
      recordSection(section);
      workspace.navigate(root,section,{focus:false});
      activateSection(section);
    }
    tab.focus({preventScroll:true});
  }
  capstoneTabs.addEventListener('click',event=>{
    const tab=event.target.closest('[data-capstone-tab]');
    if (tab) selectCapstoneTab(tab);
  });
  capstoneTabs.addEventListener('keydown',event=>{
    const tab=event.target.closest('[data-capstone-tab]');
    if (!tab||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
    event.preventDefault();
    const tabs = [...capstoneTabs.querySelectorAll('[role="tab"]')];
    const index = tabs.indexOf(tab);
    const step = event.key==='ArrowLeft'?-1:1;
    const next = event.key==='Home'?0:event.key==='End'?tabs.length-1:(index+step+tabs.length)%tabs.length;
    selectCapstoneTab(tabs[next]);
  });
  mountProjectTileOrder(root);
  if (projectTabs) {
    const assignments = projectTabs.querySelector('.project-assignments');
    assignments.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || !assignments.open) return;
      event.preventDefault();
      assignments.open = false;
      assignments.querySelector('summary').focus({preventScroll:true});
    });
    document.addEventListener('pointerdown', event => {
      if (assignments.open && !assignments.contains(event.target)) assignments.open = false;
    });
    document.getElementById('workspace-header').append(projectTabs);
  }
  activateSection(currentSection());
  function restoreSection() {
    const section=currentSection();
    normalizeFinalDeckHash(section);
    workspace.navigate(root,section,{focus:false});
    activateSection(section);
  }
  window.addEventListener('popstate',restoreSection);
  window.addEventListener('hashchange',() => {
    if (new URLSearchParams(location.hash.slice(1)).has('project')) restoreSection();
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

import {projectPalettes,renderAppearanceDialog,logoTreatments,normalizeLogoTreatment,anchorAppearancePanel} from '../ai-project/project-appearance.js?v=20261010-soft-large-pairs';

export const workspaceAppearanceKey = 'saqr.workspaceAppearance.v1';
export const workspaceAppearanceDefaults = {style:'precision',palette:'prussian-oxblood',appearance:'light',motion:'signature',textSize:'standard',density:'dense',logo:'watermark-reversed',agentOrbit:'compact',swapped:false};
const choices = {agentOrbit:['compact','original'],style:['precision','editorial','command'],palette:Object.keys(projectPalettes),appearance:['light','dark','system'],motion:['quiet','signature'],textSize:['standard','large','larger'],density:['dense','comfortable'],logo:logoTreatments.map(([key])=>key)};
export function normalizeWorkspaceAppearance(input) {
  const result = {...workspaceAppearanceDefaults};
  for (const [key,allowed] of Object.entries(choices)) if (allowed.includes(input?.[key])) result[key] = input[key];
  result.logo = normalizeLogoTreatment(input?.logo);
  result.swapped = input?.swapped === true;
  return result;
}
export function workspaceAppearanceFromProfile(profile = {}, extra = {}) {
  return normalizeWorkspaceAppearance({...extra,style:profile.visual_style,appearance:extra.appearance === 'system' ? 'system' : profile.appearance,motion:profile.reduced_motion ? 'quiet' : 'signature',textSize:profile.text_scale});
}
export function workspaceProfileChanges(input, dark = false) {
  const value = normalizeWorkspaceAppearance(input);
  return {visual_style:value.style,appearance:value.appearance === 'system' ? (dark ? 'dark' : 'light') : value.appearance,reduced_motion:value.motion === 'quiet',text_scale:value.textSize};
}
export function applyWorkspaceAppearance(input, root, system = {dark:false,reduced:false}) {
  const value = normalizeWorkspaceAppearance(input);
  const profile = workspaceProfileChanges(value,system.dark);
  const palette = projectPalettes[value.palette];
  Object.assign(root.dataset,{visualStyle:profile.visual_style,appearance:profile.appearance,textScale:profile.text_scale,workspacePalette:value.palette,workspaceDensity:value.density,workspaceAppearance:value.appearance,workspaceLogo:value.logo,agentOrbit:value.agentOrbit});
  for (const button of root.querySelectorAll?.('[data-agent-orbit-choice]') || []) button.setAttribute('aria-pressed',String(button.dataset.agentOrbitChoice === value.agentOrbit));
  root.classList.toggle('reduced-motion',profile.reduced_motion || system.reduced);
  root.style.setProperty('--workspace-brand-ink',value.swapped ? palette.accent : palette.ink);
  root.style.setProperty('--workspace-brand-accent',value.swapped ? palette.ink : palette.accent);
  return value;
}

export function createWorkspaceAppearance({readProfile,saveProfile,canOpen,onSaved}) {
  let extra = {};
  try { extra = JSON.parse(localStorage.getItem(workspaceAppearanceKey) || '{}') || {}; } catch { /* Use session defaults. */ }
  const dark = window.matchMedia('(prefers-color-scheme: dark)');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const dialog = document.createElement('dialog');
  dialog.id = 'workspace-appearance';
  dialog.className = 'project-appearance workspace-appearance';
  dialog.setAttribute('aria-labelledby','workspace-appearance-title');
  dialog.innerHTML = renderAppearanceDialog({titleId:'workspace-appearance-title',description:'Preview instantly. Save your personal Saqr view.',logoOptions:true,textSizes:[['standard','Default'],['large','Large'],['larger','Larger']]});
  dialog.querySelector('.pa-options').insertAdjacentHTML('beforebegin',`<section class="pa-section pa-orbit-options"><h3>Agent Orbit</h3><div class="pa-orbit-choices" role="group" aria-label="Agent Orbit">${[['compact','Compact Orbit','Keeps the specialists close at the top.'],['original','Original Orbit','Gives the specialists more space around the center.']].map(([value,title,note])=>`<button type="button" data-project-choice="agentOrbit" data-value="${value}" aria-pressed="false"><strong>${title}</strong><small>${note}</small></button>`).join('')}</div></section>`);
  document.body.append(dialog);
  const status = dialog.querySelector('[role="status"]');
  let saved, draft, saving = false;
  const panel = anchorAppearancePanel(dialog, close, () => !saving, {keepAllVisible:true});
  const apply = value => applyWorkspaceAppearance(value,document.documentElement,{dark:dark.matches,reduced:reduced.matches});
  function refresh() { if (!dialog.open) { saved = workspaceAppearanceFromProfile(readProfile(),extra); apply(saved); } }
  function preview() {
    apply(draft);
    for (const button of dialog.querySelectorAll('[data-project-choice]')) button.setAttribute('aria-pressed',String(draft[button.dataset.projectChoice] === button.dataset.value));
    dialog.querySelector('[data-project-swap]').setAttribute('aria-pressed',String(draft.swapped));
    panel.position();
  }
  function close(restoreFocus = true) {
    if (saving) return;
    panel.close(restoreFocus); refresh();
  }
  function remember(value) {
    extra = {palette:value.palette,density:value.density,swapped:value.swapped,appearance:value.appearance,logo:value.logo,agentOrbit:value.agentOrbit};
    try { localStorage.setItem(workspaceAppearanceKey,JSON.stringify(extra)); return true; } catch { return false; }
  }
  dialog.addEventListener('click',async event=>{
    if (saving) { event.preventDefault(); return; }
    const button = event.target.closest('button');
    if (!button) return;
    if (button.hasAttribute('data-project-close')) { close(); return; }
    if (button.hasAttribute('data-project-save')) {
      saving = true;
      const controls = [...dialog.querySelectorAll('button')];
      controls.forEach(control=>{control.disabled=true;});
      status.textContent = 'Saving your preferences…';
      try {
        await saveProfile(workspaceProfileChanges(draft,dark.matches));
        const persistent = remember(draft);
        saving = false; close();
        onSaved(persistent ? 'Appearance saved for you.' : 'Profile saved. Colour, logo, density and Orbit will last for this session; browser storage is unavailable.');
      } catch {
        draft = {...saved}; preview();
        status.textContent = 'Could not save. Your previous choices are retained. Try again.';
      } finally { saving=false;controls.forEach(control=>{control.disabled=false;});if(dialog.open)button.focus({preventScroll:true}); }
      return;
    }
    if (button.hasAttribute('data-project-reset')) draft = {...workspaceAppearanceDefaults};
    else if (button.hasAttribute('data-project-swap')) draft.swapped = !draft.swapped;
    else if (choices[button.dataset.projectChoice]?.includes(button.dataset.value)) draft[button.dataset.projectChoice] = button.dataset.value;
    preview(); status.textContent = 'Preview only until you save.';
  });
  for (const query of [dark,reduced]) query.addEventListener('change',()=>dialog.open ? preview() : refresh());
  refresh();
  return {
    open(button) { if (!canOpen() || saving) return;if(dialog.open){close();return;}refresh();draft={...saved};preview();status.textContent='Preview only until you save.';panel.open(button); },
    refresh,
    setAppearanceMode(value) { extra.appearance=value;remember({...workspaceAppearanceFromProfile(readProfile(),extra),appearance:value});refresh(); },
    setAgentOrbit(value) {
      if (!choices.agentOrbit.includes(value) || saving || !canOpen()) return false;
      if (dialog.open) close(false);
      const next = workspaceAppearanceFromProfile(readProfile(),{...extra,agentOrbit:value});
      const persistent = remember(next);
      refresh();
      if (!persistent) onSaved('Orbit changed for this session; browser storage is unavailable.');
      return true;
    },
    reset() { remember(workspaceAppearanceDefaults);refresh(); }
  };
}

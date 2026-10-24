export const projectPalettes = {
  'prussian-oxblood': {name:'Prussian Oxblood', ink:'#173b57', accent:'#742d3e', deep:'#572330'},
  'slate-mandarin': {name:'Slate Mandarin', ink:'#3c4852', accent:'#a64f2f', deep:'#793b26'},
  'obsidian-copper': {name:'Obsidian Copper', ink:'#1d2026', accent:'#985733', deep:'#653921'}
};
export const projectAppearanceDefaults = {style:'editorial',palette:'prussian-oxblood',appearance:'light',motion:'signature',textSize:'default',density:'dense',swapped:false};
export const projectAppearanceKey = 'saqr.projectAppearance.v1';
export const logoTreatments = [['watermark-reversed','Reversed soft falcon','Soft falcon with the two logo colours reversed'],['watermark','Soft falcon','Larger falcon behind the name'],['large','Large falcon','Original falcon enlarged beside the name'],['reversed','Reversed colors','Large falcon with the two logo colours reversed']];
export function normalizeLogoTreatment(value) {
  if (value === 'relief' || value === 'relief-left') return 'large';
  return logoTreatments.some(([key])=>key === value) ? value : 'watermark-reversed';
}
// One nonmodal panel for both personal appearance controls. Keep preview rollback
// in the caller; this helper only handles anchoring, dismissal and focus.
export function anchorAppearancePanel(dialog, onDismiss, canDismiss = () => true, {keepAllVisible = false} = {}) {
  let anchor, menuAnchor = false;
  function position() {
    if (!dialog.open) return;
    if (!anchor?.isConnected) { dismiss(false); return; }
    const rect = anchor.getBoundingClientRect();
    if (rect.bottom <= 0 || rect.top >= window.innerHeight) { dismiss(false); return; }
    const gap = 8, edge = 12;
    const below = window.innerHeight - rect.bottom - gap - edge;
    const above = rect.top - gap - edge;
    const upwards = below < Math.min(dialog.scrollHeight, 680) && above > below;
    const available = keepAllVisible ? window.innerHeight - edge * 2 : Math.min(window.innerHeight - edge * 2, Math.max(0, upwards ? above : below));
    dialog.style.maxHeight = `${available}px`;
    const bounds = dialog.getBoundingClientRect();
    let left = rect.left > window.innerWidth / 2 ? rect.right - bounds.width : rect.left;
    let top = upwards ? rect.top - gap - bounds.height : rect.bottom + gap;
    if (keepAllVisible) {
      top = Math.min(top, window.innerHeight - bounds.height - edge);
      // Mid-page Settings buttons may have too little room on either side vertically.
      // Open beside the button rather than shortening the list and hiding choices.
      if (below < bounds.height && above < bounds.height) {
        if (rect.right + gap + bounds.width <= window.innerWidth - edge) left = rect.right + gap;
        else if (rect.left - gap - bounds.width >= edge) left = rect.left - gap - bounds.width;
      }
    }
    dialog.style.left = `${Math.max(edge, Math.min(left, window.innerWidth - bounds.width - edge))}px`;
    dialog.style.top = `${Math.max(edge, top)}px`;
    dialog.dataset.direction = upwards ? 'up' : 'down';
  }
  function dismiss(restoreFocus = true) { if (dialog.open && canDismiss()) onDismiss(restoreFocus); }
  const outside = event => {
    if (dialog.open && !dialog.contains(event.target) && !anchor?.contains(event.target)) dismiss(false);
  };
  document.addEventListener('pointerdown', outside);
  document.addEventListener('focusin', outside);
  document.addEventListener('keydown', event => {
    if (dialog.open && event.key === 'Escape') { event.preventDefault(); dismiss(); }
  });
  dialog.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
  window.addEventListener('resize', position);
  document.addEventListener('scroll', position, true);
  return {
    position,
    open(button) {
      anchor = button;
      menuAnchor = anchor.getAttribute?.('aria-haspopup') === 'menu';
      if (!menuAnchor) {
        anchor.setAttribute('aria-haspopup','dialog');
        anchor.setAttribute('aria-controls',dialog.id);
        anchor.setAttribute('aria-expanded','true');
      }
      dialog.show();
      position();
      dialog.querySelector('.pa-content').scrollTop = 0;
      dialog.querySelector('[data-project-close]').focus({preventScroll:true});
    },
    close(restoreFocus = true) {
      dialog.close();
      if (!menuAnchor) anchor?.setAttribute('aria-expanded','false');
      if (anchor?.isConnected && restoreFocus) anchor.focus({preventScroll:true});
    }
  };
}
const choices = {style:['precision','editorial','command'],palette:Object.keys(projectPalettes),appearance:['light','dark','system'],motion:['quiet','signature'],textSize:['compact','default','large'],density:['dense','comfortable']};

export function normalizeProjectAppearance(input) {
  const value = input && typeof input === 'object' ? input : {};
  const result = {...projectAppearanceDefaults};
  for (const [key,allowed] of Object.entries(choices)) if (allowed.includes(value[key])) result[key] = value[key];
  result.swapped = value.swapped === true;
  return result;
}
export function applyProjectAppearance(input, root = document.documentElement, system = {dark:window.matchMedia('(prefers-color-scheme: dark)').matches,reduced:window.matchMedia('(prefers-reduced-motion: reduce)').matches}) {
  const value = normalizeProjectAppearance(input);
  const palette = projectPalettes[value.palette];
  root.dataset.crispStyle = value.style;
  root.dataset.crispPalette = value.palette;
  root.dataset.appearance = value.appearance;
  root.dataset.viewerAppearance = value.appearance === 'system' ? (system.dark ? 'dark' : 'light') : value.appearance;
  root.dataset.projectTextSize = value.textSize;
  root.dataset.projectDensity = value.density;
  root.dataset.projectMotion = value.motion;
  root.classList.toggle('reduced-motion', value.motion === 'quiet' || system.reduced);
  root.style.setProperty('--crisp-palette-ink-raw', value.swapped ? palette.accent : palette.ink);
  root.style.setProperty('--crisp-palette-accent-raw', value.swapped ? palette.ink : palette.accent);
  root.style.setProperty('--crisp-palette-selection', palette.deep);
  return value;
}
const group = (key,items) => `<div class="pa-segmented" role="group" aria-label="${({appearance:"Appearance",motion:"Motion",textSize:"Text size",density:"Information density",logo:"Logo style"})[key]}">${items.map(([value,name])=>`<button type="button" data-project-choice="${key}" data-value="${value}" aria-pressed="false">${name}</button>`).join('')}</div>`;
export function renderAppearanceDialog({titleId='project-appearance-title',description='Preview instantly. Save your project view in this browser.',logoOptions=false,textSizes=[['compact','Compact'],['default','Default'],['large','Large']]} = {}) {
  return `<header class="pa-header"><div><h2 id="${titleId}">Appearance</h2><p>${description}</p></div><button type="button" data-project-close aria-label="Close appearance">×</button></header>
  <div class="pa-content"><section class="pa-section"><h3>Interface character</h3><div class="pa-characters" role="group" aria-label="Interface character">${[['precision','Aa','Precision','Structured and exact'],['editorial','Ag','Editorial','Calm editorial hierarchy'],['command','01','Command','Technical and direct']].map(([value,sample,title,note])=>`<button type="button" data-project-choice="style" data-value="${value}" data-theme-style="${value}" aria-pressed="false"><span class="pa-type-sample">${sample}</span><strong>${title}</strong><small>${note}</small></button>`).join('')}</div></section>
  <section class="pa-section"><div class="pa-section-heading"><h3>Colour signal</h3><button type="button" data-project-swap aria-pressed="false">⇄ Swap hero &amp; buttons</button></div><div class="pa-palettes" role="group" aria-label="Colour signal">${Object.entries(projectPalettes).map(([value,p])=>`<button type="button" data-project-choice="palette" data-value="${value}" aria-pressed="false"><span class="pa-swatch" style="--swatch-ink:${p.ink};--swatch-accent:${p.accent};--swatch-deep:${p.deep}"><i></i><i></i><i></i></span><strong>${p.name}</strong></button>`).join('')}</div></section>
  ${logoOptions ? `<section class="pa-section"><h3>Falcon design</h3><p class="pa-logo-note">Falcon and lettering use the two theme colours. Choose the falcon treatment around it.</p><div class="pa-logo-options" role="group" aria-label="Falcon design">${logoTreatments.map(([value,name,note])=>`<button type="button" data-project-choice="logo" data-value="${value}" aria-pressed="false"><span class="pa-logo-preview pa-logo-${value}" aria-hidden="true"><span class="saqr-home-lockup"><span class="saqr-home-emblem"></span><strong>Saqr</strong></span></span><b>${name}</b><small>${note}</small></button>`).join('')}</div></section>` : ''}
  <section class="pa-section pa-options"><div><h3>Appearance</h3>${group('appearance',[['light','☀ Light'],['dark','☾ Dark'],['system','▣ System']])}</div><div><h3>Motion</h3>${group('motion',[['quiet','Quiet'],['signature','Signature']])}</div><div><h3>Text size</h3>${group('textSize',textSizes)}</div><div><h3>Information density</h3>${group('density',[['dense','Dense'],['comfortable','Comfortable']])}</div></section>
  <p class="pa-status" role="status">Preview only until you save.</p></div><footer class="pa-footer"><a href="/?view=settings&amp;workspace=personal&amp;section=profile">Account</a><button type="button" data-project-reset>Reset</button><span></span><button type="button" data-project-close>Cancel</button><button type="button" data-project-save>Save for me</button></footer>`;
}
export function mountProjectAppearance(trigger, {anchor = () => trigger, bindTrigger = true} = {}) {
  if (!trigger) return;
  let saved = {...projectAppearanceDefaults};
  try { saved = normalizeProjectAppearance(JSON.parse(localStorage.getItem(projectAppearanceKey) || 'null')); } catch { /* Session defaults remain usable. */ }
  let draft = applyProjectAppearance(saved);
  const dialog = document.createElement('dialog');
  dialog.id = 'project-appearance';
  dialog.className = 'project-appearance';
  dialog.setAttribute('aria-labelledby','project-appearance-title');
  dialog.innerHTML = renderAppearanceDialog();
  document.body.append(dialog);
  const status = dialog.querySelector('[role="status"]');
  const panel = anchorAppearancePanel(dialog, cancel);
  function preview() {
    applyProjectAppearance(draft);
    for (const button of dialog.querySelectorAll('[data-project-choice]')) button.setAttribute('aria-pressed', String(draft[button.dataset.projectChoice] === button.dataset.value));
    dialog.querySelector('[data-project-swap]').setAttribute('aria-pressed',String(draft.swapped));
    panel.position();
  }
  function cancel(restoreFocus = true) { applyProjectAppearance(saved); panel.close(restoreFocus); }
  function open() {
    if (dialog.open) { cancel(); return; }
    draft = {...saved}; preview(); status.textContent = 'Preview only until you save.'; panel.open(anchor());
  }
  if (bindTrigger) trigger.addEventListener('click',open);
  dialog.addEventListener('click',event=>{
    const button = event.target.closest('button');
    if (!button) return;
    if (button.hasAttribute('data-project-close')) { cancel(); return; }
    if (button.hasAttribute('data-project-save')) {
      try { localStorage.setItem(projectAppearanceKey,JSON.stringify(draft)); saved = {...draft}; panel.close(); trigger.title = 'Project appearance saved in this browser'; }
      catch { saved = {...draft}; status.textContent = 'Applied for this session. Browser storage is unavailable.'; }
      return;
    }
    if (button.hasAttribute('data-project-reset')) draft = {...projectAppearanceDefaults};
    else if (button.hasAttribute('data-project-swap')) draft.swapped = !draft.swapped;
    else if (button.dataset.projectChoice) draft[button.dataset.projectChoice] = button.dataset.value;
    preview(); status.textContent = 'Preview only until you save.';
  });
  for (const query of ['(prefers-color-scheme: dark)','(prefers-reduced-motion: reduce)']) window.matchMedia(query).addEventListener('change',()=>applyProjectAppearance(dialog.open ? draft : saved));
  return {open};
}

import {projectPalettes} from '../ai-project/project-appearance.js';
import {iconAtlas, iconFamily, renderFamilyIcon} from './icons.js';
import {iconMotions, iconMotionIsQuiet, playIconMotion} from './motion.js';

const root = document.documentElement;
const catalog = document.querySelector('#catalog');
let palette = 'prussian-oxblood', swapped = false, selected = 'suppliers';
document.querySelector('#themes').innerHTML = Object.entries(projectPalettes).map(([key, item]) =>
  `<button type="button" data-palette="${key}" aria-pressed="${key === palette}"><span class="swatches" aria-hidden="true"><i style="--swatch:${item.ink}"></i><i style="--swatch:${item.accent}"></i></span>${item.name}</button>`).join('');
catalog.innerHTML = iconFamily.map(icon => `<button type="button" class="icon-tile" data-icon="${icon.name}" aria-pressed="false" title="${icon.meaning}">${renderFamilyIcon(icon.name, {size:46})}<span>${icon.label}</span></button>`).join('');

function applyPalette() {
  const colors = projectPalettes[palette];
  root.style.setProperty('--workspace-brand-ink', swapped ? colors.accent : colors.ink);
  root.style.setProperty('--workspace-brand-accent', swapped ? colors.ink : colors.accent);
  document.querySelectorAll('[data-palette]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.palette === palette)));
  document.querySelector('#swap').setAttribute('aria-pressed', String(swapped));
}
function selectIcon(name) {
  selected = name;
  const icon = iconFamily.find(item => item.name === name);
  catalog.querySelectorAll('[data-icon]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.icon === selected)));
  document.querySelector('#selected-title').textContent = icon.label;
  document.querySelector('#selected-meaning').textContent = icon.meaning;
  document.querySelector('#sizes').innerHTML = [24,32,48,64].map(size => `<div class="sample">${renderFamilyIcon(name, {size})}<span>${size} px</span></div>`).join('');
  document.querySelector('#alpha-icon').innerHTML = renderFamilyIcon(name, {size:64});
  document.querySelector('#export-status').textContent = '';
}
document.querySelector('#themes').addEventListener('click', event => {
  const button = event.target.closest('[data-palette]');
  if (button) { palette = button.dataset.palette; applyPalette(); }
});
document.querySelector('#modes').addEventListener('click', event => {
  const button = event.target.closest('[data-mode]');
  if (!button) return;
  root.dataset.mode = button.dataset.mode;
  document.querySelectorAll('#modes button').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
});
document.querySelector('#swap').addEventListener('click', () => { swapped = !swapped; applyPalette(); });
catalog.addEventListener('click', event => {
  const button = event.target.closest('[data-icon]');
  if (button) { selectIcon(button.dataset.icon); playSelectedMotion(); }
});

function playSelectedMotion() {
  const quiet = iconMotionIsQuiet(root, window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  document.querySelector('#motion-status').textContent = quiet
    ? 'Motion reduced · your motion preference is respected.' : iconMotions[selected].label;
  document.querySelectorAll(`svg[data-family-icon="${selected}"]`).forEach(svg => playIconMotion(svg, selected, {quiet}));
}
document.querySelector('#replay').addEventListener('click', playSelectedMotion);

// A downloaded SVG embeds the original atlas and the current two colors, so it
// stays self-contained and transparent outside this preview. No raster editing.
let atlasData;
document.querySelector('#export').addEventListener('click', async () => {
  const button = document.querySelector('#export'), status = document.querySelector('#export-status');
  const name = selected;
  const sample = document.querySelector('#sizes .saqr-family-icon');
  const colorOf = tone => getComputedStyle(sample.querySelector(`filter[id$="-${tone}"] feFlood`)).floodColor;
  const colors = {ink:colorOf('ink'), accent:colorOf('accent')};
  const filename = `saqr-${name}-${palette}-${root.dataset.mode}${swapped ? '-reversed' : ''}.svg`;
  button.disabled = true;
  try {
    if (!atlasData) {
      const response = await fetch(iconAtlas);
      if (!response.ok) throw new Error('Artwork could not be loaded');
      const blob = await response.blob();
      atlasData = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(blob);
      });
    }
    const svg = renderFamilyIcon(name, {size:128, label:iconFamily.find(item => item.name === name).label, source:atlasData})
      .replace(/flood-color:var\(--saqr-icon-(ink|accent),[^;"<>]+\)/g, (_, tone) => `flood-color:${colors[tone]}`);
    const url = URL.createObjectURL(new Blob([svg], {type:'image/svg+xml'}));
    const link = document.createElement('a');
    link.href = url; link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = 'Saved with the current colors and transparent canvas.';
  } catch {
    status.textContent = 'Could not save the icon. Please try again.';
  } finally { button.disabled = false; }
});
applyPalette();
selectIcon(selected);

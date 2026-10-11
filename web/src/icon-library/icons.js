// Generated artwork stays unchanged. Each view selects one drawing from the atlas.
export const iconAtlas = new URL('./art/saqr-icon-family-v1.png', import.meta.url).href;
export const iconAtlasSize = Object.freeze([1374, 1145]);
const drawings = [
  ['command', 'Command', 'An overview with a guiding pointer', [38, 71.5, 193, 193]],
  ['cases', 'Cases', 'A gathered sourcing dossier', [253, 64, 188, 188]],
  ['suppliers', 'Suppliers', 'A provider presenting an offer', [467, 59.5, 209, 209]],
  ['quotations', 'Quotations', 'An offer tag', [691.5, 62, 191, 191]],
  ['evidence', 'Evidence', 'Linked source slips', [910, 53.5, 227, 227]],
  ['settings', 'Settings', 'Two adjustment rails', [1159, 73.5, 186, 186]],
  ['brief', 'Sourcing brief', 'A request sheet and pen nib', [34, 281, 196, 196]],
  ['research', 'Market research', 'A lens exploring branching leads', [233, 262.5, 227, 227]],
  ['qualification', 'Qualification', 'Requirements checked for fit', [487, 283, 185, 185]],
  ['outreach', 'Outreach', 'An envelope with an outgoing path', [687, 267, 221, 221]],
  ['commercial', 'Commercial review', 'Two offers weighed together', [911, 264.5, 232, 232]],
  ['method', 'How it works', 'A path through three junctions', [1157, 284.5, 206, 206]],
  ['connections', 'Connections', 'A plug and cable', [25, 505, 165, 165]],
  ['sources', 'Sources', 'An open reference book', [252, 488.5, 203, 203]],
  ['saved', 'Saved work', 'A compact archive box', [487, 495.5, 181, 181]],
  ['upload', 'Upload', 'An upward arrow and tray', [703, 499.5, 175, 175]],
  ['download', 'Download', 'A downward arrow and tray', [940, 496, 177, 177]],
  ['search', 'Search', 'A simple magnifying lens', [1182, 504.5, 161, 161]],
  ['working', 'Working', 'An open progress arc', [45, 711.5, 159, 159]],
  ['needs-you', 'Needs you', 'A desk bell with an attention dot', [261, 701, 179, 179]],
  ['paused', 'Paused', 'Two balanced strokes', [508.5, 721, 140, 140]],
  ['complete', 'Complete', 'A confident check', [717, 709.5, 155, 155]],
  ['warning', 'Warning', 'A clear caution triangle', [937, 695, 184, 184]],
  ['locked', 'Locked', 'A closed padlock', [1176, 705, 160, 160]],
  ['location', 'Location', 'A map pin', [39, 912, 161, 161]],
  ['calendar', 'Calendar', 'A calendar leaf', [263, 905, 174, 174]],
  ['budget', 'Budget', 'A wallet with a clasp', [487, 901.5, 180, 180]],
  ['messages', 'Messages', 'Two speech contours', [692, 901, 199, 199]],
  ['history', 'History', 'A clock and return arrow', [936, 904.5, 179, 179]],
  ['profile', 'Profile', 'A head and shoulders', [1165, 903.5, 178, 178]]
];
export const iconFamily = Object.freeze(drawings.map(([name, label, meaning, viewBox]) =>
  Object.freeze({name, label, meaning, viewBox: Object.freeze(viewBox)})));
let sequence = 0;
const escape = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[char]));

// Inline SVG inherits both theme variables. SourceAlpha preserves transparent
// negative space; hue separation preserves the drawn accent without new images.
export function renderFamilyIcon(name, {size = 32, label = '', source = iconAtlas} = {}) {
  const icon = iconFamily.find(item => item.name === name);
  if (!icon) throw new RangeError(`Unknown Saqr icon: ${name}`);
  if (!Number.isFinite(size) || size < 16 || size > 128) throw new RangeError('Icon size must be 16–128px');
  const id = `saqr-family-${++sequence}`;
  const region = `x="${icon.viewBox[0]}" y="${icon.viewBox[1]}" width="${icon.viewBox[2]}" height="${icon.viewBox[3]}"`;
  // Remove barely visible extraction residue (alpha <= 8/255) while retaining
  // fully opaque strokes and smooth edges. The PNG itself is never modified.
  const layer = (tone, alpha) => `<filter id="${id}-${tone}" filterUnits="userSpaceOnUse" ${region} color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  ${alpha}"/><feComposite in2="SourceAlpha" operator="in" result="sourceMask"/><feComponentTransfer in="sourceMask" result="drawing"><feFuncA type="linear" slope="1.03239" intercept="-0.03239"/></feComponentTransfer><feFlood style="flood-color:var(--saqr-icon-${tone},var(--workspace-brand-${tone === 'ink' ? 'ink' : 'accent'},${tone === 'ink' ? '#173b57' : '#742d3e'}))"/><feComposite in2="drawing" operator="in"/></filter>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" class="saqr-family-icon" data-family-icon="${name}" width="${size}" height="${size}" viewBox="${icon.viewBox.join(' ')}" overflow="hidden" focusable="false" ${label ? `role="img" aria-label="${escape(label)}"` : 'aria-hidden="true"'}><defs>${layer('ink', '-4 0 4 0 1')}${layer('accent', '4 0 -4 0 0')}</defs>${['ink', 'accent'].map(tone => `<image data-tone="${tone}" href="${escape(source)}" width="${iconAtlasSize[0]}" height="${iconAtlasSize[1]}" filter="url(#${id}-${tone})"/>`).join('')}</svg>`;
}

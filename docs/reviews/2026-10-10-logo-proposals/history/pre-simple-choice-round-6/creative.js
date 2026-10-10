const fonts = {
  newsreader: {name:'01 · Newsreader Medium', family:'Newsreader', weight:500, tracking:-.035, axes:'"opsz" 60'},
  fraunces: {name:'02 · Fraunces — restrained cut', family:'Fraunces', weight:520, tracking:-.045, axes:'"opsz" 72,"SOFT" 0,"WONK" 0'},
  literata: {name:'03 · Literata Medium', family:'Literata', weight:500, tracking:-.04, axes:'"opsz" 60'},
  manrope: {name:'04 · Manrope Medium', family:'Manrope', weight:500, tracking:-.055, axes:'normal'},
  lora: {name:'05 · Lora Medium', family:'Lora', weight:500, tracking:-.04, axes:'normal'},
  marcellus: {name:'06 · Marcellus Regular', family:'Marcellus', weight:400, tracking:-.025, axes:'normal'},
  onest: {name:'07 · Onest Medium', family:'Onest', weight:500, tracking:-.05, axes:'normal'},
  bricolage: {name:'08 · Bricolage Grotesque Medium', family:'Bricolage', weight:500, tracking:-.045, axes:'"opsz" 72,"wdth" 100'}
};
const compactRatio = 1.45;
const backgrounds = {inset:.86, reference:.94, full:1};
const scales = {small:64, medium:84, large:104};
const placements = {overlap:'Reference overlap · text enters the silhouette', lower:'Name overlaps the lower silhouette', horizontal:'Compact falcon left · name right'};
const context = document.createElement('canvas').getContext('2d');

// Use glyph ink metrics: SVG text bounds include unequal font em-box padding.
function setWordmark(signature, key, capitalHeight, ratio) {
  const font = fonts[key];
  context.font = `${font.weight} 100px ${font.family}`;
  context.letterSpacing = '0px';
  const capital = context.measureText('S');
  const size = capitalHeight * 100 / (capital.actualBoundingBoxAscent + capital.actualBoundingBoxDescent);
  context.font = `${font.weight} ${size}px ${font.family}`;
  context.letterSpacing = `${font.tracking * size}px`;
  const bounds = context.measureText('Saqr');
  signature.style.setProperty('--cap', `${capitalHeight}px`);
  signature.style.setProperty('--icon-ratio', ratio);
  signature.style.setProperty('--font-family', font.family);
  signature.style.setProperty('--font-weight', font.weight);
  signature.style.setProperty('--font-axes', font.axes);
  signature.style.setProperty('--font-size', `${size}px`);
  signature.style.setProperty('--font-spacing', `${font.tracking * size}px`);
  const svg = signature.querySelector('.wordmark');
  const text = svg.querySelector('text');
  const padding = 2;
  const x = padding + Math.max(0, bounds.actualBoundingBoxLeft);
  text.setAttribute('x', x);
  text.setAttribute('y', padding + bounds.actualBoundingBoxAscent);
  svg.setAttribute('width', Math.ceil(text.getComputedTextLength() + x + padding));
  svg.setAttribute('height', Math.ceil(bounds.actualBoundingBoxAscent + bounds.actualBoundingBoxDescent + padding * 2));
  signature.dataset.capHeight = capitalHeight.toFixed(2);
  signature.dataset.visibleIconHeight = (capitalHeight * ratio).toFixed(2);
}

function updatePreview() {
  const {font, layout, background, scale, finish} = document.body.dataset;
  const capitalHeight = scales[scale];
  const hero = document.querySelector('.hero');
  setWordmark(document.querySelector('.preview-signature'), font, capitalHeight, compactRatio);
  setWordmark(document.querySelector('.app-signature'), font, 25, compactRatio);
  const artwork = document.querySelector('.background-art');
  artwork.style.setProperty('--art-scale', backgrounds[background]);
  const preview = document.querySelector('.preview-signature');
  if (layout === 'overlap' || layout === 'lower') {
    const artworkWidth = hero.clientWidth * backgrounds[background];
    const artworkLeft = (hero.clientWidth - artworkWidth) / 2;
    const textWidth = preview.querySelector('.text-block').getBoundingClientRect().width;
    const left = Math.max(24, Math.min(artworkLeft + artworkWidth * .25 - textWidth * .42, hero.clientWidth - textWidth - 24));
    preview.style.left = `${left}px`;
  } else {
    preview.style.removeProperty('left');
  }
  document.querySelector('#active-font').textContent = fonts[font].name;
  document.querySelector('#placement-spec').textContent = placements[layout];
  document.querySelector('#background-spec').textContent = `Separate artwork · ${background} scale`;
  document.querySelector('#layer-spec').textContent = `${finish === 'relief' ? 'Half-ring relief behind' : 'Plain paper'} · name in front`;
  document.querySelector('#actual-spec').textContent = `Preview: S ${capitalHeight}px · separate artwork ${Math.round(backgrounds[background] * 100)}% scale. App: exact locked icon · S 25px.`;
}

for (const attribute of ['font','layout','background','scale','finish']) {
  const buttons = [...document.querySelectorAll(`[data-${attribute}-choice]`)];
  for (const button of buttons) {
    button.addEventListener('click', () => {
      document.body.dataset[attribute] = button.dataset[`${attribute}Choice`];
      for (const item of buttons) {
        const selected = item === button;
        item.setAttribute('aria-pressed', String(selected));
        if (attribute === 'font') {
          item.classList.toggle('selected', selected);
          item.querySelector('.selection-indicator').textContent = selected ? 'IN PREVIEW' : 'PREVIEW';
        }
      }
      updatePreview();
    });
  }
}

async function initialize() {
  await Promise.all(Object.values(fonts).map(font => document.fonts.load(`${font.weight} 100px ${font.family}`)));
  for (const signature of document.querySelectorAll('[data-signature-font]')) {
    setWordmark(signature, signature.dataset.signatureFont, 30, compactRatio);
  }
  updatePreview();
}
initialize();

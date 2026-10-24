const fonts = {
  lora: {family:'Lora', weight:500, tracking:-.04, axes:'normal'},
  newsreader: {family:'Newsreader', weight:500, tracking:-.035, axes:'"opsz" 60'},
  manrope: {family:'Manrope', weight:500, tracking:-.055, axes:'normal'}
};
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

function sizeComparisons() {
  for (const option of document.querySelectorAll('.option')) {
    const key = option.dataset.font;
    const capitalHeight = option.querySelector('.paper').clientWidth * .13;
    setWordmark(option.querySelector('.poster-signature'), key, capitalHeight, 1.45);
    setWordmark(option.querySelector('.app-signature'), key, 25, 1.45);
  }
}
async function initialize() {
  await Promise.all(Object.values(fonts).map(font => document.fonts.load(`${font.weight} 100px ${font.family}`)));
  sizeComparisons();
  window.addEventListener('resize', sizeComparisons);
}
initialize();

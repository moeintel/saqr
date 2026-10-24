const fontNames = {
  newsreader: '01 · Newsreader Medium',
  fraunces: '02 · Fraunces — restrained cut',
  literata: '03 · Literata Medium',
  manrope: '04 · Manrope Medium'
};
for (const [attribute, field] of [['font', 'font'], ['finish', 'finish'], ['size', 'size']]) {
  const buttons = [...document.querySelectorAll(`[data-${attribute}-choice]`)];
  for (const button of buttons) {
    button.addEventListener('click', () => {
      const value = button.dataset[`${attribute}Choice`];
      document.body.dataset[field] = value;
      for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
      if (field === 'font') {
        document.querySelector('#active-font').textContent = fontNames[value];
        for (const card of document.querySelectorAll('[data-font-card]')) {
          card.classList.toggle('selected', card.dataset.fontCard === value);
        }
      }
    });
  }
}

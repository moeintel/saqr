const accentButtons = [...document.querySelectorAll('[data-accent]')];
for (const button of accentButtons) {
  button.addEventListener('click', () => {
    const teal = button.dataset.accent === 'teal';
    document.documentElement.style.setProperty('--dark-symbol', teal ? 'var(--teal)' : 'var(--ivory)');
    for (const item of accentButtons) item.setAttribute('aria-pressed', String(item === button));
  });
}

const symbolButtons = [...document.querySelectorAll('[data-symbol-choice]')];
for (const button of symbolButtons) {
  button.addEventListener('click', () => {
    document.body.dataset.symbol = button.dataset.symbolChoice;
    for (const item of symbolButtons) item.setAttribute('aria-pressed', String(item === button));
  });
}

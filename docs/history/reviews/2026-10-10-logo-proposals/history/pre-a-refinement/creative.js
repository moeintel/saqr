const finishButtons = [...document.querySelectorAll('[data-finish-choice]')];
for (const button of finishButtons) {
  button.addEventListener('click', () => {
    document.body.dataset.finish = button.dataset.finishChoice;
    for (const item of finishButtons) item.setAttribute('aria-pressed', String(item === button));
  });
}

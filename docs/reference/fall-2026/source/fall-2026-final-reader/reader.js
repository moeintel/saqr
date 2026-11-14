const layouts = [...document.querySelectorAll('[data-layout]')];
for (const button of layouts) {
  button.addEventListener('click', () => {
    const current = [...document.querySelectorAll('.sheet')].find(sheet => sheet.getBoundingClientRect().bottom > 120);
    document.documentElement.dataset.view = button.dataset.layout;
    for (const option of layouts) option.setAttribute('aria-pressed', String(option === button));
    if (current) requestAnimationFrame(() => current.scrollIntoView({block:'start'}));
  });
}
document.querySelector('a[href="#proposal-references"]').addEventListener('click', () => {
  document.getElementById('proposal-references').open = true;
});
if (matchMedia('(max-width: 1063px)').matches) document.querySelector('.preview-index details').open = false;

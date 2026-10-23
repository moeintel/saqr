/* Local review navigation only; no data is sent or stored. */
document.documentElement.classList.add('js');
const panels = [...document.querySelectorAll('.panel')];
const reviewLinks = [...document.querySelectorAll('.rail a')];
document.querySelector('.skip-link').addEventListener('click', event => {
  event.preventDefault();
  document.querySelector('.panel.active h1').focus();
});
function showPanel(moveFocus = false) {
  const requested = location.hash.slice(1) || 'verdict';
  const panel = panels.find(el => el.id === requested) || panels[0];
  panels.forEach(el => {
    el.hidden = el !== panel;
    el.classList.toggle('active', el === panel);
  });
  reviewLinks.forEach(link => {
    if (link.hash === '#' + panel.id) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  document.title = 'Saqr · ' + panel.querySelector('h1').textContent + ' · Course review';
  if (moveFocus) {
    window.scrollTo({top: 0, behavior: 'instant'});
    panel.querySelector('h1').focus({preventScroll: true});
  }
}
window.addEventListener('hashchange', () => showPanel(true));
showPanel();

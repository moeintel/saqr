'use strict';
const tabs = [...document.querySelectorAll('[data-view]')];
const panels = [...document.querySelectorAll('[role="tabpanel"]')];
function showView(id, scroll = false) {
  const section = document.getElementById(id);
  const panel = section?.closest('[role="tabpanel"]') || document.getElementById('pane-'+id) || document.getElementById('pane-proposal');
  for (const tab of tabs) tab.setAttribute('aria-selected', String('pane-'+tab.dataset.view === panel.id));
  for (const item of panels) item.hidden = item !== panel;
  if (scroll && section && section !== panel) section.scrollIntoView({block:'start'});
  else if (scroll) window.scrollTo({top:0});
}
for (const tab of tabs) tab.addEventListener('click', () => { location.hash = tab.dataset.view; showView(tab.dataset.view, true); });
window.addEventListener('hashchange', () => showView(location.hash.slice(1), true));
showView(location.hash.slice(1), true);
const sectionLinks = [...document.querySelectorAll('.contents>a')];
const observer = new IntersectionObserver(entries => {
  const visible = entries.filter(entry => entry.isIntersecting).sort((a,b) => a.boundingClientRect.top-b.boundingClientRect.top);
  if (!visible.length) return;
  for (const link of sectionLinks) link.classList.toggle('active',link.hash === '#'+visible[0].target.id);
}, {rootMargin:'-90px 0px -65% 0px'});
for (const chapter of document.querySelectorAll('#pane-proposal .chapter')) observer.observe(chapter);

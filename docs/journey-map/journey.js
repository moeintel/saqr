/* Read-only diagram selection. No provider, case API, storage or runtime controls. */
'use strict';
const journey = JSON.parse(document.getElementById('journey-data').textContent);
function showNode(key, updateHash = true) {
  const item = journey.nodes[key];
  if (!item) return;
  document.getElementById('owner').textContent = item.owner ? journey.labels[item.owner] : 'Human buyer';
  for (const [target, field] of [['node-heading', 'heading'], ['purpose', 'purpose'], ['boundary', 'boundary']]) {
    document.getElementById(target).textContent = item[field];
  }
  const features = document.getElementById('features');
  features.replaceChildren();
  for (const [heading, body] of item.features) {
    const block = document.createElement('section');
    block.className = 'feature';
    const title = document.createElement('h3'); title.textContent = heading;
    const text = document.createElement('p'); text.textContent = body;
    block.append(title, text); features.append(block);
  }
  const links = document.createElement('ul'); links.className = 'source-list';
  for (const path of item.sources) {
    const li = document.createElement('li'); const link = document.createElement('a');
    link.href = '../../' + path; link.textContent = path;
    li.append(link); links.append(li);
  }
  document.getElementById('node-sources').replaceChildren(links);
  for (const control of document.querySelectorAll('[data-select]')) {
    const active = control.dataset.select === key ||
      (control.matches('.role-nav a') && control.dataset.select === item.owner);
    control.classList.toggle('active', active);
    if (control.getAttribute('role') === 'button') control.setAttribute('aria-pressed', String(active));
    else if (active) control.setAttribute('aria-current', 'true');
    else control.removeAttribute('aria-current');
  }
  for (const container of document.querySelectorAll('[data-role-container]')) {
    container.classList.toggle('active', container.dataset.roleContainer === item.owner);
  }
  if (updateHash) history.replaceState(null, '', '#' + key);
}
for (const control of document.querySelectorAll('[data-select]')) {
  control.addEventListener('click', event => {
    event.preventDefault(); event.stopPropagation(); showNode(control.dataset.select);
  });
  if (control.getAttribute('role') === 'button') control.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault(); event.stopPropagation(); showNode(control.dataset.select);
    }
  });
}
window.addEventListener('hashchange', () => {
  if (journey.nodes[location.hash.slice(1)]) showNode(location.hash.slice(1), false);
});
showNode(journey.nodes[location.hash.slice(1)] ? location.hash.slice(1) : 'supplier_intelligence', false);

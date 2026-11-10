import {mountPublication} from '../publication-v3.1-r3/paginate.js';

export async function mountMasterProposal(root) {
  const owner = root.ownerDocument || root;
  const cover = owner.importNode(root.querySelector('#proposal-cover-source').content, true);
  const mark = owner.createElement('img');
  mark.src = new URL('./saqr-running-mark.svg', import.meta.url).href;
  mark.alt = 'SAQR';
  await Promise.all([cover.querySelector('img').decode(), mark.decode()]);

  const {pages} = await mountPublication(root);
  for (const head of root.querySelectorAll('.run-head')) {
    head.replaceChildren(mark.cloneNode());
  }
  root.querySelector('.sheets').prepend(cover);
  const host = root.host || owner.body;
  host.dataset.pageCount = String(pages + 1);
  root.querySelector('#page-count').textContent = `${pages + 1} A4 pages`;
  host.dispatchEvent(new CustomEvent('assignment-ready', {bubbles: true}));
}

if (typeof document !== 'undefined' && document.querySelector('script[data-master-reader]')) {
  await mountMasterProposal(document);
  document.getElementById(location.hash.slice(1))?.scrollIntoView();
}

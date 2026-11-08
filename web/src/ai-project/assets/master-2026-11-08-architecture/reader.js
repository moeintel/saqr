import {mountPublication} from '../publication-v3.1-r3/paginate.js';

export async function mountMasterProposal(root) {
  const owner = root.ownerDocument || root;
  const cover = owner.importNode(root.querySelector('#proposal-cover-source').content, true);
  await cover.querySelector('img').decode();
  const {pages} = await mountPublication(root);
  // The illustrated cover is unnumbered. Keep the proposal folios and section links.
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

import {bindCapstoneSlides, renderCapstoneSlides} from './capstone-slides.js?v=20261108-full-proposal';
import {mountFullProposalSlides, useTalkOpening} from './capstone-full-slides.js?v=20261108-final-slides';

const storageKey = 'saqr.aixora.slide-shortlist.v1';

export function mountCapstoneComparison(host) {
  if (host.firstElementChild) return;
  host.innerHTML = `<header class="capstone-compare-heading">
    <h2>Compare AIXORA slides</h2>
    <p>Browse each deck independently. Choose slides from either deck, then put them in presentation order below.</p>
  </header>
  <div class="capstone-compare-grid">
    <section aria-labelledby="compare-slides-title">
      <header><h3 id="compare-slides-title">Slides</h3><button type="button" data-choose aria-pressed="false">Choose slide</button></header>
      <div data-compare-deck="slides"></div>
    </section>
    <section aria-labelledby="compare-full-title">
      <header><h3 id="compare-full-title">Full Proposal Slides</h3><button type="button" data-choose aria-pressed="false">Choose slide</button></header>
      <div data-compare-deck="full-slides"></div>
    </section>
  </div>
  <section class="capstone-shortlist" aria-labelledby="capstone-shortlist-title">
    <header><h3 id="capstone-shortlist-title" tabindex="-1">Your shortlist</h3><span role="status"></span></header>
    <p data-shortlist-empty>Choose a slide from either deck to start.</p>
    <ol></ol>
  </section>`;

  const standard = host.querySelector('[data-compare-deck="slides"]').attachShadow({mode:'open'});
  standard.innerHTML = `<link rel="stylesheet" href="capstone-slides.css?v=20261108-slide-compare">
    <link rel="stylesheet" href="capstone-full-slides.css?v=20261108-lower-cover">${renderCapstoneSlides()}`;
  const deck = standard.querySelector('.aixora-deck');
  useTalkOpening(deck);
  bindCapstoneSlides(deck);
  mountFullProposalSlides(host.querySelector('[data-compare-deck="full-slides"]'));

  const sources = [...host.querySelectorAll('[data-compare-deck]')].map(element => ({
    id:element.dataset.compareDeck,
    title:element.parentElement.querySelector('h3').textContent,
    select:element.shadowRoot.querySelector('select'),
    status:element.shadowRoot.querySelector('[role="status"]'),
    choose:element.parentElement.querySelector('[data-choose]')
  }));
  const choices = new Map(sources.flatMap(source =>
    [...source.select.options].map(option => [
      source.id + ':' + option.value, {source, value:option.value, label:option.textContent}
    ])
  ));
  let selected = [];
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey));
    if (Array.isArray(saved)) selected = [...new Set(saved.filter(key => choices.has(key)))];
  } catch {
    // The shortlist still works when browser storage is unavailable.
  }

  const document = host.ownerDocument;
  const shortlist = host.querySelector('.capstone-shortlist');
  const list = shortlist.querySelector('ol');
  const status = shortlist.querySelector('[role="status"]');
  function syncChooseButtons() {
    for (const source of sources) {
      source.choose.setAttribute('aria-pressed', String(selected.includes(source.id + ':' + source.select.value)));
    }
  }
  function renderShortlist() {
    list.replaceChildren();
    shortlist.querySelector('[data-shortlist-empty]').hidden = selected.length > 0;
    status.textContent = selected.length ? selected.length + ' selected' : '';
    selected.forEach((key, index) => {
      const {source, value, label} = choices.get(key);
      const row = document.createElement('li');
      row.innerHTML = `<button type="button" class="capstone-shortlist-slide"></button><div class="capstone-shortlist-actions">
        <button type="button" data-move="-1">↑</button>
        <button type="button" data-move="1">↓</button>
        <button type="button" data-remove>Remove</button>
      </div>`;
      const open = row.firstElementChild;
      open.textContent = source.title + ' · ' + label;
      open.addEventListener('click', () => {
        source.select.value = value;
        source.select.dispatchEvent(new Event('change'));
        source.choose.focus();
      });
      for (const button of row.querySelectorAll('[data-move]')) {
        const target = index + Number(button.dataset.move);
        button.setAttribute('aria-label', target < index ? 'Move slide up' : 'Move slide down');
        button.disabled = target < 0 || target >= selected.length;
        button.addEventListener('click', () => {
          [selected[index], selected[target]] = [selected[target], selected[index]];
          save();
          const moved = list.children[target];
          const nextButton = moved.querySelector(`[data-move="${button.dataset.move}"]:enabled`);
          (nextButton || moved.firstElementChild).focus();
        });
      }
      row.querySelector('[data-remove]').addEventListener('click', () => {
        selected.splice(index, 1);
        save();
        (list.children[Math.min(index, selected.length - 1)]?.firstElementChild || shortlist.querySelector('h3')).focus();
      });
      list.append(row);
    });
    syncChooseButtons();
  }
  function save() {
    try { localStorage.setItem(storageKey, JSON.stringify(selected)); } catch {}
    renderShortlist();
  }
  for (const source of sources) {
    new MutationObserver(syncChooseButtons).observe(source.status,{childList:true});
    source.choose.addEventListener('click', () => {
      const key = source.id + ':' + source.select.value;
      const index = selected.indexOf(key);
      if (index === -1) selected.push(key);
      else selected.splice(index, 1);
      save();
    });
  }
  renderShortlist();
}

const layouts = {
  current: {
    title: 'Before · your current Command screen',
    reason: 'Five agents share one row between the search area and the map. This is your supplied screenshot, unchanged.',
    tradeoff: 'The empty space above the row and the tall agent band push the map and case attention lower.',
    caption: 'Existing layout',
  },
  top: {
    title: 'A · Keep all five in a tighter top row',
    reason: 'Move the badge row upward and align its heading beside the existing search. Keep the map and sourcing overview together underneath.',
    tradeoff: 'The smallest change. Agents still occupy a full horizontal band before you reach the case overview.',
    caption: 'A / Agent row first',
  },
  group: {
    title: 'B · A 3 + 2 group beside the map',
    reason: 'Give the agents a dedicated area on the right: 01–03 across the first row, then 04–05 below. Keep the map and case overview on the left.',
    tradeoff: 'The strongest visual separation. The map becomes smaller, and scanning the five stages takes two rows.',
    caption: 'B / Recommended alternative',
  },
  rail: {
    title: 'C · A two-column agent rail on the right',
    reason: 'Reserve the larger left area for the map and sourcing overview. Stack the unchanged badges as 01–02, 03–04, then 05 in the right rail.',
    tradeoff: 'Gives the map more room than B. The fifth agent sits much lower and may require scrolling on a shorter desktop.',
    caption: 'C / Wider map, taller agent group',
  },
  bottom: {
    title: 'D · Put the badge row below the overview',
    reason: 'Show the regional map and cases needing attention first. Keep all five badges together in one row immediately below that overview.',
    tradeoff: 'Best for reviewing current cases first. Agents are less visible and may sit below the initial viewport.',
    caption: 'D / Case overview first',
  },
};

const screen = document.querySelector('.screen');
const wrap = document.querySelector('.screen-wrap');
function fitScreen() {
  const scale = Math.min(wrap.clientWidth / 1262.5, 1.12);
  screen.style.transform = `scale(${scale})`;
  wrap.style.height = `${1100 * scale}px`;
}
function showLayout(key) {
  const layout = layouts[key];
  screen.dataset.layout = key;
  document.querySelector('#option-title').textContent = layout.title;
  document.querySelector('#option-reason').textContent = layout.reason;
  document.querySelector('#option-tradeoff').textContent = layout.tradeoff;
  document.querySelector('#screen-caption').textContent = layout.caption;
  for (const button of document.querySelectorAll('[data-layout]')) {
    if (button.tagName === 'BUTTON') button.setAttribute('aria-pressed', String(button.dataset.layout === key));
  }
}
for (const button of document.querySelectorAll('button[data-layout]')) {
  button.addEventListener('click', () => showLayout(button.dataset.layout));
}
new ResizeObserver(fitScreen).observe(wrap);
showLayout('group');
fitScreen();

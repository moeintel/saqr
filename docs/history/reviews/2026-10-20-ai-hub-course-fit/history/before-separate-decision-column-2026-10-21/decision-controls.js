/* Personal review choices only. No product setting or recommendation is changed. */
(() => {
  const table = document.querySelector('#course-map table');
  const toolbar = document.querySelector('#decision-toolbar');
  const filter = document.querySelector('#decision-filter');
  const summary = document.querySelector('#decision-summary');
  const storageNote = document.querySelector('#decision-storage-note');
  const empty = document.querySelector('#decision-empty');
  if (!table || !toolbar || !filter || !summary || !storageNote || !empty) return;

  const labels = new Map([
    ['add', 'Add'], ['test', 'Test'], ['keep', 'Keep'], ['later', 'Later'],
    ['skip', 'Skip'], ['provider', 'Use provider'], ['learn', 'Learn only'],
    ['decide', 'Undecided'],
  ]);
  const storageKey = 'saqr.course-fit.decisions.v1';
  const groups = [...table.tBodies].map(body => ({
    body,
    rows: [...body.querySelectorAll('tr[data-concept]')],
    heading: body.querySelector('.week-cell'),
  }));
  const rows = groups.flatMap(group => group.rows);
  const ids = new Set(rows.map(row => row.dataset.concept));
  let choices = {};
  let storageAvailable = true;
  let stored = '{}';
  try {
    stored = localStorage.getItem(storageKey) || '{}';
  } catch {
    storageAvailable = false;
  }
  try {
    const saved = JSON.parse(stored);
    if (saved && typeof saved === 'object' && !Array.isArray(saved)) {
      choices = Object.fromEntries(Object.entries(saved).filter(([id, value]) =>
        ids.has(id) && labels.has(value)));
    }
  } catch {
    // Bad data or unavailable storage must not prevent using the table.
  }

  function showStorageState() {
    storageNote.textContent = storageAvailable
      ? 'Choices stay in this browser; they do not change Saqr or the Master.'
      : 'Choices work for this visit, but browser storage is unavailable.';
  }

  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(choices));
      storageAvailable = true;
    } catch {
      storageAvailable = false;
    }
    showStorageState();
  }

  const option = (value, text) => {
    const node = document.createElement('option');
    node.value = value;
    node.textContent = text;
    return node;
  };
  const all = option('', 'All decisions');
  filter.append(all);
  for (const [value, label] of labels) filter.append(option(value, label));

  for (const row of rows) {
    const cell = row.querySelector('.recommend-cell');
    const suggested = cell.dataset.suggestedDecision;
    if (!labels.has(suggested)) return;
    const wrapper = document.createElement('div');
    wrapper.className = 'personal-decision';
    const label = document.createElement('label');
    const select = document.createElement('select');
    select.id = `decision-${row.id}`;
    select.className = 'decision-select';
    select.setAttribute('aria-label', `My decision for ${row.querySelector('.concept-bullet').textContent.trim()}`);
    label.htmlFor = select.id;
    label.textContent = 'My decision';
    label.title = 'Choose a personal decision, or return to the suggestion. This does not approve implementation.';
    select.append(option('', `Suggested: ${labels.get(suggested)}`));
    for (const [value, text] of labels) select.append(option(value, text));
    select.value = choices[row.dataset.concept] || '';
    wrapper.append(label, select);
    cell.append(wrapper);
    select.addEventListener('change', () => {
      if (select.value) choices[row.dataset.concept] = select.value;
      else delete choices[row.dataset.concept];
      save();
      applyFilter();
      // The edited row may have left the filtered view.
      if (row.hidden) filter.focus({ preventScroll: true });
    });
  }

  function applyFilter() {
    const counts = Object.fromEntries([...labels.keys()].map(key => [key, 0]));
    let visible = 0;
    let visibleGroups = 0;
    for (const group of groups) {
      const matching = [];
      for (const row of group.rows) {
        const decision = choices[row.dataset.concept]
          || row.querySelector('.recommend-cell').dataset.suggestedDecision;
        counts[decision] += 1;
        row.hidden = Boolean(filter.value && decision !== filter.value);
        row.classList.remove('filtered-week-start');
        if (!row.hidden) matching.push(row);
      }
      group.body.hidden = matching.length === 0;
      // Move the one existing week heading to the first visible concept.
      const first = matching[0] || group.rows[0];
      first.prepend(group.heading);
      group.heading.rowSpan = matching.length || group.rows.length;
      if (matching.length) {
        if (visibleGroups) first.classList.add('filtered-week-start');
        visibleGroups += 1;
        visible += matching.length;
      }
    }
    all.textContent = `All decisions (${rows.length})`;
    for (const item of filter.options) {
      if (item.value) item.textContent = `${labels.get(item.value)} (${counts[item.value]})`;
    }
    const mine = Object.keys(choices).length;
    summary.textContent = `${visible} of ${rows.length} concepts · ${mine} personal ${mine === 1 ? 'choice' : 'choices'}`;
    empty.hidden = visible !== 0;
  }

  filter.addEventListener('change', applyFilter);
  document.querySelector('#show-all-decisions').addEventListener('click', () => {
    filter.value = '';
    applyFilter();
    filter.focus({ preventScroll: true });
  });
  // Week navigation remains useful when its target was hidden by a filter.
  for (const link of document.querySelectorAll('.week-jumps a, header a[href="#course-map"]')) {
    link.addEventListener('click', () => {
      filter.value = '';
      applyFilter();
    });
  }
  toolbar.hidden = false;
  showStorageState();
  applyFilter();
})();

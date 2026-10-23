/* Personal review choices only. No product setting or recommendation is changed. */
(() => {
  const table = document.querySelector('#course-map table');
  const toolbar = document.querySelector('#decision-toolbar');
  const recommendationFilter = document.querySelector('#recommendation-filter');
  const personalFilter = document.querySelector('#personal-filter');
  const summary = document.querySelector('#decision-summary');
  const storageNote = document.querySelector('#decision-storage-note');
  const empty = document.querySelector('#decision-empty');
  if (!table || !toolbar || !recommendationFilter || !personalFilter || !summary || !storageNote || !empty) return;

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
  } catch { /* Invalid saved data must not prevent using the table. */ }

  function showStorageState() {
    storageNote.textContent = storageAvailable
      ? 'Your choices are saved in this browser only; Saqr and the Master stay unchanged.'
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
  recommendationFilter.append(option('', 'All recommendations'));
  personalFilter.append(option('', 'All my decisions'), option('unset', 'Not selected'));
  for (const [value, label] of labels) {
    recommendationFilter.append(option(value, label));
    personalFilter.append(option(value, label));
  }

  for (const row of rows) {
    const cell = row.querySelector('.personal-cell');
    const select = document.createElement('select');
    select.id = `decision-${row.id}`;
    select.className = 'decision-select';
    select.setAttribute('aria-label', `My decision for ${row.querySelector('.concept-bullet').textContent.trim()}`);
    select.title = 'Personal review choice only. Not selected clears your choice; no implementation is approved.';
    select.append(option('', 'Not selected'));
    for (const [value, text] of labels) select.append(option(value, text));
    select.value = choices[row.dataset.concept] || '';
    cell.append(select);
    select.addEventListener('change', () => {
      if (select.value) choices[row.dataset.concept] = select.value;
      else delete choices[row.dataset.concept];
      save();
      applyFilters();
      // The edited row may have left the personal-decision filter.
      if (row.hidden) personalFilter.focus({ preventScroll: true });
    });
  }

  function applyFilters() {
    const counts = Object.fromEntries([...labels.keys()].map(key => [key, 0]));
    const personalCounts = { unset: 0, ...counts };
    let visible = 0;
    let visibleGroups = 0;
    for (const group of groups) {
      const matching = [];
      for (const row of group.rows) {
        const advice = row.querySelector('.recommend-cell').dataset.suggestedDecision;
        const mine = choices[row.dataset.concept] || 'unset';
        counts[advice] += 1;
        personalCounts[mine] += 1;
        row.hidden = Boolean(
          (recommendationFilter.value && advice !== recommendationFilter.value)
          || (personalFilter.value && mine !== personalFilter.value)
        );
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
    for (const item of recommendationFilter.options) {
      item.textContent = item.value
        ? `${labels.get(item.value)} (${counts[item.value]})` : `All recommendations (${rows.length})`;
    }
    for (const item of personalFilter.options) {
      item.textContent = item.value
        ? `${item.value === 'unset' ? 'Not selected' : labels.get(item.value)} (${personalCounts[item.value]})`
        : 'All my decisions';
    }
    const mine = Object.keys(choices).length;
    summary.textContent = `${visible} of ${rows.length} concepts · ${mine} personal ${mine === 1 ? 'choice' : 'choices'}`;
    empty.hidden = visible !== 0;
  }

  function showAll() {
    recommendationFilter.value = '';
    personalFilter.value = '';
    applyFilters();
  }
  recommendationFilter.addEventListener('change', applyFilters);
  personalFilter.addEventListener('change', applyFilters);
  document.querySelector('#show-all-decisions').addEventListener('click', () => {
    showAll();
    recommendationFilter.focus({ preventScroll: true });
  });
  // Week navigation remains useful when its target was hidden by a filter.
  for (const link of document.querySelectorAll('.week-jumps a, header a[href="#course-map"]')) {
    link.addEventListener('click', showAll);
  }
  toolbar.hidden = false;
  recommendationFilter.hidden = false;
  personalFilter.hidden = false;
  showStorageState();
  applyFilters();
})();

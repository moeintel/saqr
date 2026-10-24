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

  const legacyValues = new Set(['add', 'keep', 'provider', 'learn', 'decide']);
  const recommendationLabels = new Map([
    ['use', 'Use in Saqr'], ['test', 'Test first'], ['later', 'Later'], ['skip', 'Skip'],
  ]);
  // Group the advice without changing a previously saved personal decision.
  function recommendationBucket(value) {
    if (['add', 'keep', 'provider', 'learn'].includes(value)) return 'use';
    if (value === 'decide') return 'test';
    return recommendationLabels.has(value) ? value : null;
  }
  const decisionLabels = new Map([
    ['use', 'Use in Saqr'], ['test', 'Test first'], ['later', 'Later'], ['skip', 'Skip'],
  ]);
  const decisionHelp = 'Use in Saqr: include in the product plan; keep it if working or plan the missing work.\n'
    + 'Test first: evaluate before deciding whether to adopt.\n'
    + 'Later: defer from the current delivery scope.\n'
    + 'Skip: leave out of the product plan.\n'
    + 'These are review choices; proposal changes still need approval.';
  function decisionBucket(value) {
    if (['use', 'add', 'keep', 'provider'].includes(value)) return 'use';
    if (value === 'learn') return 'learn';
    return decisionLabels.has(value) ? value : 'unset';
  }
  const storageKey = 'saqr.course-fit.decisions.v2';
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
    stored = localStorage.getItem(storageKey)
      ?? localStorage.getItem('saqr.course-fit.decisions.v1') ?? '{}';
  } catch {
    storageAvailable = false;
  }
  try {
    const saved = JSON.parse(stored);
    if (saved && typeof saved === 'object' && !Array.isArray(saved)) {
      choices = Object.fromEntries(Object.entries(saved).filter(([id, value]) =>
        ids.has(id) && (decisionLabels.has(value) || legacyValues.has(value))));
    }
  } catch { /* Invalid saved data must not prevent using the table. */ }

  function showStorageState() {
    const notices = [];
    if (!storageAvailable) notices.push('Decisions work for this visit, but browser storage is unavailable.');
    if (!filterStorageAvailable) notices.push('Filters work for this visit, but could not be saved.');
    storageNote.textContent = notices.length ? notices.join(' ')
      : 'Choices and filters are saved in this browser only; Saqr and the Master stay unchanged.';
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
  function makeFilter(element, allLabel, entries) {
    const selected = new Set();
    const trigger = element.querySelector('summary');
    const panel = document.createElement('div');
    panel.className = 'filter-options';
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.textContent = 'Show all';
    clear.addEventListener('click', () => {
      reset();
      saveFilters();
      applyFilters();
    });
    panel.append(clear);
    const inputs = entries.map(([value, text]) => {
      const label = document.createElement('label');
      const input = document.createElement('input');
      const caption = document.createElement('span');
      input.type = 'checkbox';
      input.value = value;
      input.setAttribute('aria-label', text);
      label.append(input, caption);
      panel.append(label);
      input.addEventListener('change', () => {
        if (input.checked) selected.add(value);
        else selected.delete(value);
        saveFilters();
        applyFilters();
      });
      return { input, caption, text };
    });
    element.append(panel);
    element.addEventListener('toggle', () => {
      if (element.open) {
        for (const other of [recommendationFilter, personalFilter]) {
          if (other !== element) other.open = false;
        }
      }
    });
    function reset() {
      selected.clear();
      for (const { input } of inputs) input.checked = false;
    }
    return {
      selected, reset, trigger,
      restore(values) {
        reset();
        if (!Array.isArray(values)) return;
        for (const { input } of inputs) {
          if (values.includes(input.value)) {
            selected.add(input.value);
            input.checked = true;
          }
        }
      },
      update(counts) {
        for (const { input, caption, text } of inputs) {
          caption.textContent = `${text} (${counts[input.value]})`;
        }
        const names = inputs.filter(({ input }) => selected.has(input.value)).map(({ text }) => text);
        trigger.textContent = names.length ? (names.length < 3 ? names.join(' + ') : `${names.length} selected`) : allLabel;
        trigger.title = names.length ? names.join(', ') : 'All categories. Tick more than one to combine them.';
      },
    };
  }
  const filterStorageKey = 'saqr.course-fit.filters.v3';
  let filterStorageAvailable = true;
  let storedFilters = '{}';
  let savedFilters = {};
  try {
    storedFilters = localStorage.getItem(filterStorageKey)
      ?? localStorage.getItem('saqr.course-fit.filters.v2')
      ?? localStorage.getItem('saqr.course-fit.filters.v1') ?? '{}';
  } catch {
    filterStorageAvailable = false;
  }
  try {
    const saved = JSON.parse(storedFilters);
    if (saved && typeof saved === 'object' && !Array.isArray(saved)) {
      savedFilters = saved;
    }
  } catch { /* Invalid filter data falls back to All, without changing saved decisions. */ }
  const personalEntries = [['unset', 'Not decided'], ...decisionLabels];
  const savedPersonal = Array.isArray(savedFilters.personal) ? savedFilters.personal : [];
  // A previous learning-only decision has no exact equivalent in the four choices.
  // Retain it explicitly until the user replaces it, rather than calling it Skip.
  if (Object.values(choices).includes('learn') || savedPersonal.includes('learn')) {
    personalEntries.push(['learn', 'Previous: Learn only']);
  }
  const recommendations = makeFilter(recommendationFilter, 'All recommendations', [...recommendationLabels]);
  const personal = makeFilter(personalFilter, 'All choices', personalEntries);
  recommendations.restore(Array.isArray(savedFilters.recommendations)
    ? savedFilters.recommendations.map(recommendationBucket).filter(Boolean) : []);
  personal.restore(savedPersonal
    .filter(value => value === 'unset' || decisionLabels.has(value) || legacyValues.has(value))
    .map(decisionBucket));

  function saveFilters() {
    try {
      localStorage.setItem(filterStorageKey, JSON.stringify({
        recommendations: [...recommendations.selected],
        personal: [...personal.selected],
      }));
      filterStorageAvailable = true;
    } catch {
      filterStorageAvailable = false;
    }
    showStorageState();
  }

  for (const row of rows) {
    const cell = row.querySelector('.personal-cell');
    const select = document.createElement('select');
    select.id = `decision-${row.id}`;
    select.className = 'decision-select';
    select.setAttribute('aria-label', `My decision for ${row.querySelector('.concept-bullet').textContent.trim()}`);
    select.title = decisionHelp;
    select.setAttribute('aria-describedby', 'decision-guide');
    select.append(option('', 'Not decided'));
    for (const [value, text] of decisionLabels) select.append(option(value, text));
    const previous = choices[row.dataset.concept];
    if (previous === 'learn') select.append(option('learn', 'Previous: Learn only'));
    const bucket = decisionBucket(previous);
    select.value = bucket === 'unset' ? '' : bucket;
    cell.append(select);
    select.addEventListener('change', () => {
      if (select.value) choices[row.dataset.concept] = select.value;
      else delete choices[row.dataset.concept];
      save();
      applyFilters();
      // The edited row may have left the personal-decision filter.
      if (row.hidden) personal.trigger.focus({ preventScroll: true });
    });
  }

  function applyFilters() {
    const counts = Object.fromEntries([...recommendationLabels.keys()].map(key => [key, 0]));
    const personalCounts = Object.fromEntries(personalEntries.map(([key]) => [key, 0]));
    let visible = 0;
    let visibleGroups = 0;
    for (const group of groups) {
      const matching = [];
      for (const row of group.rows) {
        const advice = row.querySelector('.recommend-cell').dataset.suggestedDecision;
        const mine = decisionBucket(choices[row.dataset.concept]);
        counts[advice] += 1;
        personalCounts[mine] += 1;
        row.hidden = Boolean(
          (recommendations.selected.size && !recommendations.selected.has(advice))
          || (personal.selected.size && !personal.selected.has(mine))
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
    recommendations.update(counts);
    personal.update(personalCounts);
    const mine = Object.values(choices).filter(value => decisionBucket(value) !== 'unset').length;
    summary.textContent = `${visible} of ${rows.length} concepts · ${mine} personal ${mine === 1 ? 'choice' : 'choices'}`;
    empty.hidden = visible !== 0;
  }

  function showAll() {
    recommendations.reset();
    personal.reset();
    saveFilters();
    recommendationFilter.open = false;
    personalFilter.open = false;
    applyFilters();
  }
  document.querySelector('#show-all-decisions').addEventListener('click', () => {
    showAll();
    recommendations.trigger.focus({ preventScroll: true });
  });
  document.addEventListener('pointerdown', event => {
    for (const element of [recommendationFilter, personalFilter]) {
      if (!element.contains(event.target)) element.open = false;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    for (const element of [recommendationFilter, personalFilter]) {
      if (element.open) {
        element.open = false;
        element.querySelector('summary').focus({ preventScroll: true });
        event.preventDefault();
      }
    }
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

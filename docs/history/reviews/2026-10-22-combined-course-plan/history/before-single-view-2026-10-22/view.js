/* Navigation for this review only. Decisions, filters and widths are untouched. */
(() => {
  const picker = document.querySelector('#week-select');
  const count = document.querySelector('#view-count');
  const tabs = [...document.querySelectorAll('[data-view]')];
  const previous = document.querySelector('#previous-week');
  const next = document.querySelector('#next-week');
  const groups = [...document.querySelectorAll('#course-map tbody')].map(body => ({
    body, heading: body.querySelector('.week-cell'), rows: [...body.rows],
    id: body.id, week: Number(body.dataset.week), title: body.dataset.title,
    course: body.rows[0].dataset.course,
  }));
  if (!picker || !count || !groups.length) return;
  let view = 'nlp';
  let current = groups[0];

  const matches = row => view === 'overlap'
    ? ['shared', 'related'].includes(row.dataset.relation)
    : row.dataset.course === view;
  const available = () => groups.filter(group => group.rows.some(matches));
  const route = group => `#${view === 'overlap' ? 'shared-' : ''}${group.id}`;

  function render() {
    const weeks = available();
    if (!weeks.includes(current)) current = weeks[0];
    picker.replaceChildren(...weeks.map(group => {
      const option = document.createElement('option');
      option.value = group.id;
      option.textContent = `Week ${String(group.week).padStart(2, '0')} · ${group.title}`;
      option.selected = group === current;
      return option;
    }));
    for (const group of groups) {
      const visible = group === current ? group.rows.filter(matches) : [];
      group.body.hidden = !visible.length;
      for (const row of group.rows) row.hidden = !visible.includes(row);
      group.heading.remove();
      if (visible.length) {
        group.heading.rowSpan = visible.length;
        visible[0].prepend(group.heading);
      }
    }
    for (const tab of tabs) tab.setAttribute('aria-pressed', String(tab.dataset.view === view));
    const position = weeks.indexOf(current);
    const shown = current.rows.filter(matches).length;
    count.textContent = `${shown} topics · ${weeks.length} weeks available`;
    previous.disabled = position === 0;
    next.disabled = position === weeks.length - 1;
    picker.setAttribute('aria-label', `Choose a week in ${tabs.find(tab => tab.dataset.view === view).firstChild.textContent.trim()}`);
  }

  function navigate(group) {
    current = group;
    render();
    if (location.hash !== route(current)) history.pushState(null, '', route(current));
    window.scrollTo({top: 0, behavior: 'instant'});
  }

  function readRoute() {
    let hash;
    try { hash = decodeURIComponent(location.hash.slice(1)); } catch { hash = ''; }
    const shared = hash.startsWith('shared-');
    const id = shared ? hash.slice(7) : hash;
    const found = groups.find(group => group.id === id || group.rows.some(row => row.id === id));
    if (found) {
      view = shared ? 'overlap' : found.course;
      current = found;
    }
    render();
    if (!hash) history.replaceState(null, '', route(current));
    const row = found?.rows.find(row => row.id === id && !row.hidden);
    if (row) requestAnimationFrame(() => row.scrollIntoView({block: 'start'}));
  }

  tabs.forEach(tab => tab.addEventListener('click', () => {
    const week = current.week;
    view = tab.dataset.view;
    const weeks = available();
    navigate(weeks.find(group => group.week === week) || weeks[0]);
  }));
  picker.addEventListener('change', () => navigate(groups.find(group => group.id === picker.value)));
  previous.addEventListener('click', () => { const weeks = available(); navigate(weeks[weeks.indexOf(current) - 1]); });
  next.addEventListener('click', () => { const weeks = available(); navigate(weeks[weeks.indexOf(current) + 1]); });
  window.addEventListener('hashchange', readRoute);
  window.addEventListener('popstate', readRoute);
  readRoute();

  // Keep anchor targets below both navigation bars and the table header.
  function measureNavigation() {
    const top = document.querySelector('header').getBoundingClientRect().height;
    const nav = document.querySelector('.reading-nav').getBoundingClientRect().height;
    document.documentElement.style.setProperty('--header-height', `${top}px`);
    document.documentElement.style.setProperty('--sticky-stack', `${top + nav}px`);
  }
  if (typeof ResizeObserver !== 'undefined') {
    const observer = new ResizeObserver(measureNavigation);
    observer.observe(document.querySelector('header'));
    observer.observe(document.querySelector('.reading-nav'));
  }
  measureNavigation();
})();

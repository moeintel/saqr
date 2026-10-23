/* Reading filter for this exercise only. No saved decisions or preference writes. */
(() => {
  const select = document.querySelector('#course-view');
  const count = document.querySelector('#view-count');
  const groups = [...document.querySelectorAll('#course-map tbody')].map(body => ({
    body, heading: body.querySelector('.week-cell'), rows: [...body.rows],
  }));
  if (!select || !count) return;
  const total = groups.reduce((n, group) => n + group.rows.length, 0);
  function apply() {
    let visible = 0;
    for (const group of groups) {
      const matches = [];
      for (const row of group.rows) {
        const match = select.value === 'all'
          || (select.value === 'nlp' && row.dataset.course === 'nlp')
          || (select.value === 'production' && row.dataset.course === 'production')
          || (select.value === 'overlap' && ['shared', 'related'].includes(row.dataset.relation));
        row.hidden = !match;
        if (match) matches.push(row);
      }
      group.heading.remove();
      group.body.hidden = !matches.length;
      if (matches.length) {
        group.heading.rowSpan = matches.length;
        matches[0].prepend(group.heading);
      }
      visible += matches.length;
    }
    count.textContent = `${visible} of ${total} rows · 14 NLP weeks · all 80 Production points mapped`;
  }
  select.addEventListener('change', apply);
  document.querySelectorAll('a[href^="#nlp-week-"]').forEach(link => {
    link.addEventListener('click', () => { select.value = 'nlp'; apply(); });
  });
  apply();
})();

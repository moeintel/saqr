// Keep the four concept lists in each week aligned without changing their text.
(() => {
  const table = document.querySelector('table');
  if (!table) return;

  function alignBullets() {
    const weeks = [...table.tBodies[0].rows].map(row =>
      [...row.querySelectorAll('td .concepts')].map(list => [...list.children])
    );
    // Clear all previous heights before measuring, so narrower and wider views
    // both use the natural wrapped height of the current content.
    weeks.flat(2).forEach(item => item.style.removeProperty('min-height'));
    const heights = weeks.map(lists => lists[0].map((_, index) =>
      Math.ceil(Math.max(...lists.map(items => items[index].getBoundingClientRect().height)))
    ));
    weeks.forEach((lists, week) => lists.forEach(items => items.forEach((item, index) => {
      item.style.minHeight = `${heights[week][index]}px`;
    })));
    table.dataset.bulletsAligned = 'true';
  }

  let frame = 0;
  function scheduleAlignment() {
    if (frame) return;
    frame = requestAnimationFrame(() => {
      frame = 0;
      alignBullets();
    });
  }
  scheduleAlignment();
  document.fonts?.ready.then(scheduleAlignment);
  window.addEventListener('resize', scheduleAlignment);
})();

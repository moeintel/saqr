/* One continuous view. This script only tracks week links; it hides no content. */
(() => {
  const header = document.querySelector('header');
  const nav = document.querySelector('.reading-nav');
  const groups = [...document.querySelectorAll('#course-map tbody[data-week-start]')];
  const links = [...document.querySelectorAll('.week-index-link')];
  if (!header || !nav || !groups.length) return;
  let scheduled = false;

  function markCurrentWeek() {
    const boundary = document.querySelector('thead th').getBoundingClientRect().bottom + 24;
    let current = groups[0];
    for (const group of groups) {
      if (group.getBoundingClientRect().top <= boundary) current = group;
      else break;
    }
    for (const link of links) {
      if (link.hash === `#${current.id}`) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
    scheduled = false;
  }

  function scheduleUpdate() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(markCurrentWeek);
  }

  function measureNavigation() {
    const top = header.getBoundingClientRect().height;
    const height = nav.getBoundingClientRect().height;
    document.documentElement.style.setProperty('--header-height', `${top}px`);
    document.documentElement.style.setProperty('--sticky-stack', `${top + height}px`);
    document.documentElement.style.setProperty('--head-height', `${document.querySelector('thead').getBoundingClientRect().height}px`);
    scheduleUpdate();
  }

  function restoreLink() {
    // Links shared from the earlier split view now land in this single table.
    const hash = location.hash;
    if (hash.startsWith('#shared-')) history.replaceState(null, '', `#${hash.slice(8)}`);
    const target = document.getElementById(location.hash.slice(1));
    if (target) requestAnimationFrame(() => {
      // Retain links to all original course points after grouping.
      for (let parent = target.parentElement; parent; parent = parent.parentElement) {
        if (parent.tagName === 'DETAILS') parent.open = true;
      }
      target.scrollIntoView({block: 'start'});
      scheduleUpdate();
    });
  }

  window.addEventListener('scroll', scheduleUpdate, {passive: true});
  window.addEventListener('hashchange', restoreLink);
  if (typeof ResizeObserver !== 'undefined') {
    const observer = new ResizeObserver(measureNavigation);
    observer.observe(header);
    observer.observe(nav);
    observer.observe(document.querySelector('thead'));
  }
  measureNavigation();
  restoreLink();
})();

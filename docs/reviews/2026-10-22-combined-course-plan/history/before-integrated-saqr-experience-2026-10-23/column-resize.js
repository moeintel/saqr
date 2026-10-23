/* Local reading preference for this review; no server requests or content edits. */
(() => {
  const table = document.querySelector('#course-map table');
  const reset = document.querySelector('#reset-column-widths');
  if (!table || !reset) return;
  const columns = [...table.querySelectorAll('col')];
  const headers = [...table.querySelectorAll('thead th')];
  const mergedLast = columns.length === 5 && headers.length === 4 && headers[3].colSpan === 2;
  if (columns.length < 2 || (columns.length !== headers.length && !mergedLast)) return;

  // This layout has different columns; retain all earlier width keys unchanged.
  const key = 'saqr.combined-course-plan.week-topic-widths.v1';
  const measured = columns.map(col => col.getBoundingClientRect().width);
  const total = measured.reduce((a, b) => a + b, 0);
  if (!total) return;
  const defaults = measured.map(width => width / total * 100);
  const minimum = [6, 16, 17, 17, 22];
  let widths = [...defaults];
  let drag = null;
  const handles = [];
  try {
    let saved = JSON.parse(localStorage.getItem(key));
    if (saved === null) {
      const previous = JSON.parse(localStorage.getItem('saqr.combined-course-plan.value-limits-widths.v1'));
      if (Array.isArray(previous) && previous.length === 4 &&
          previous.every(n => Number.isFinite(n) && n > 0) &&
          Math.abs(previous.reduce((a, b) => a + b, 0) - 100) < 0.01) {
        // Restore the user's week width; share the remaining space with the concept column.
        const concept = 20;
        const scale = (100 - previous[0] - concept) / (100 - previous[0]);
        saved = [previous[0], concept, ...previous.slice(1).map(n => n * scale)];
      }
    }
    if (Array.isArray(saved) && saved.length === columns.length &&
        saved.every((n, i) => Number.isFinite(n) && n >= minimum[i] - 0.001) &&
        Math.abs(saved.reduce((a, b) => a + b, 0) - 100) < 0.01) widths = saved;
  } catch { /* Storage can be unavailable; dragging still works. */ }

  function save() {
    try { localStorage.setItem(key, JSON.stringify(widths)); } catch { /* Optional. */ }
  }
  // Keep the five stored tracks; the final visible header can span the last two.
  function rightWidth(i, source = widths) {
    return source[i + 1] + (mergedLast && i === 2 ? source[i + 2] : 0);
  }
  function rightMinimum(i) {
    return minimum[i + 1] + (mergedLast && i === 2 ? minimum[i + 2] : 0);
  }
  function apply() {
    columns.forEach((col, i) => { col.style.width = `${widths[i]}%`; });
    handles.forEach((handle, i) => {
      handle.setAttribute('aria-valuemin', minimum[i].toFixed(1));
      handle.setAttribute('aria-valuemax', (widths[i] + rightWidth(i) - rightMinimum(i)).toFixed(1));
      handle.setAttribute('aria-valuenow', widths[i].toFixed(1));
      handle.setAttribute('aria-valuetext', `${widths[i].toFixed(1)}% and ${rightWidth(i).toFixed(1)}%`);
    });
    reset.disabled = widths.every((n, i) => Math.abs(n - defaults[i]) < 0.01);
  }
  function resizePair(i, left, source = widths) {
    const sum = source[i] + rightWidth(i, source);
    const next = Math.max(minimum[i], Math.min(sum - rightMinimum(i), left));
    widths = [...source];
    widths[i] = next;
    if (mergedLast && i === 2) {
      const remaining = sum - next;
      widths[3] = Math.max(minimum[3], Math.min(remaining - minimum[4], remaining * source[3] / rightWidth(i, source)));
      widths[4] = remaining - widths[3];
    } else widths[i + 1] = sum - next;
    apply();
  }
  function finish(cancelled = false) {
    if (!drag) return;
    const previous = drag;
    drag = null;
    document.documentElement.classList.remove('resizing-columns');
    if (cancelled) { widths = previous.widths; apply(); }
    else save();
    if (previous.handle.hasPointerCapture(previous.id)) previous.handle.releasePointerCapture(previous.id);
  }
  function restoreDefaults() {
    finish(true);
    widths = [...defaults];
    apply();
    save();
  }

  headers.slice(0, -1).forEach((header, i) => {
    const handle = document.createElement('span');
    const left = header.firstChild.textContent.trim();
    const right = headers[i + 1].firstChild.textContent.trim();
    handle.className = 'column-resizer';
    handle.tabIndex = 0;
    handle.setAttribute('role', 'separator');
    handle.setAttribute('aria-orientation', 'vertical');
    handle.setAttribute('aria-label', `Resize ${left} and ${right} columns`);
    handle.title = 'Drag to resize. Arrow keys adjust; Shift makes larger steps. Double-click resets widths.';
    header.append(handle);
    handles.push(handle);
    handle.addEventListener('pointerdown', event => {
      if (event.button !== 0 || drag) return;
      event.preventDefault();
      handle.focus({preventScroll: true});
      drag = {id: event.pointerId, handle, i, x: event.clientX, tableWidth: table.getBoundingClientRect().width, widths: [...widths]};
      handle.setPointerCapture(event.pointerId);
      document.documentElement.classList.add('resizing-columns');
    });
    handle.addEventListener('pointermove', event => {
      if (!drag || drag.id !== event.pointerId || drag.handle !== handle) return;
      resizePair(i, drag.widths[i] + (event.clientX - drag.x) / drag.tableWidth * 100, drag.widths);
    });
    handle.addEventListener('pointerup', event => { if (drag?.id === event.pointerId) finish(); });
    handle.addEventListener('pointercancel', () => finish(true));
    handle.addEventListener('lostpointercapture', () => finish(true));
    handle.addEventListener('dblclick', restoreDefaults);
    handle.addEventListener('keydown', event => {
      if (event.key === 'Escape' && drag) { event.preventDefault(); finish(true); return; }
      const step = event.shiftKey ? 5 : 1;
      let leftWidth;
      if (event.key === 'ArrowLeft') leftWidth = widths[i] - step;
      else if (event.key === 'ArrowRight') leftWidth = widths[i] + step;
      else if (event.key === 'Home') leftWidth = minimum[i];
      else if (event.key === 'End') leftWidth = widths[i] + rightWidth(i) - rightMinimum(i);
      else return;
      event.preventDefault();
      if (drag) finish(true);
      resizePair(i, leftWidth);
      save();
    });
  });
  window.addEventListener('blur', () => finish(true));
  reset.addEventListener('click', restoreDefaults);
  reset.hidden = false;
  apply();
})();

/* One page builder for both papers. Original sources are never moved or edited. */
export async function mountPublication(root = document) {
  const owner = root.ownerDocument || document;
  const source = root.querySelector('#document-source');
  const sheets = root.querySelector('.sheets');
  const host = root.host || owner.body;
  const kind = (host.dataset.publicationKind || owner.body.dataset.document) === 'proposal'
    ? 'Project proposal' : 'Assignment #2';
  const errors = [];
  let page, content;

  function newPage() {
    page = owner.createElement('article');
    page.className = 'sheet';
    page.innerHTML = `<div class="running"><span>Saqr</span><span>${kind} · AI in Production</span></div><div class="page-content"></div><footer class="folio"><span>Fall 2026 · Prof. Manzoor</span><span class="number"></span></footer>`;
    sheets.append(page);
    content = page.querySelector('.page-content');
  }
  const fits = () => !content.lastElementChild ||
    content.lastElementChild.getBoundingClientRect().bottom <= content.getBoundingClientRect().bottom + .4;
  const fail = node => errors.push(node.id || node.textContent.slice(0, 80));
  const isHeading = node => node?.classList.contains('section-heading') || /^H[1-4]$/.test(node?.tagName);

  // Carry a trailing heading with the first material beneath it, rather than leaving it behind.
  function continuePage() {
    const headings = [];
    while (isHeading(content.lastElementChild)) {
      const node = content.lastElementChild;
      headings.unshift(node); node.remove();
    }
    if (!content.children.length && !page.classList.contains('cover-sheet')) page.remove();
    newPage();
    headings.forEach(node => content.append(node));
  }
  function append(node) {
    content.append(node);
    if (!fits() && content.children.length > 1) {
      node.remove(); continuePage(); content.append(node);
    }
    if (!fits()) fail(node);
  }

  // Range cloning retains links, emphasis, Unicode and the exact whitespace at a split.
  function splitAt(node, offset) {
    const walker = owner.createTreeWalker(node, 4);
    let text, remaining = offset;
    while ((text = walker.nextNode())) {
      if (remaining <= text.length) break;
      remaining -= text.length;
    }
    if (!text) return null;
    const head = node.cloneNode(false), tail = node.cloneNode(false);
    tail.removeAttribute('id');
    const range = owner.createRange();
    range.selectNodeContents(node); range.setEnd(text, remaining);
    head.append(range.cloneContents());
    range.selectNodeContents(node); range.setStart(text, remaining);
    tail.append(range.cloneContents());
    tail.classList.add('paragraph-continuation');
    return [head, tail];
  }
  function paragraph(node) {
    content.append(node);
    if (fits()) return;
    node.remove();
    const cuts = [...node.textContent.matchAll(/\s+/g)].map(m => m.index + m[0].length);
    let low = 0, high = cuts.length - 1, bestIndex = -1;
    while (low <= high) {
      const mid = (low + high) >> 1, pair = splitAt(node, cuts[mid]);
      if (!pair) break;
      content.append(pair[0]); const ok = fits(); pair[0].remove();
      if (ok) { bestIndex = mid; low = mid + 1; } else high = mid - 1;
    }
    for (let index = bestIndex; index >= 0; index--) {
      const best = splitAt(node, cuts[index]);
      content.append(best[0]);
      const scale = content.getBoundingClientRect().height / content.clientHeight;
      const line = parseFloat(getComputedStyle(best[0]).lineHeight) * scale;
      const headLines = best[0].getBoundingClientRect().height / line;
      content.append(best[1]);
      const tailLines = best[1].getBoundingClientRect().height / line;
      best[1].remove();
      if (headLines >= 1.8 && tailLines >= 1.8) {
        continuePage(); paragraph(best[1]); return;
      }
      best[0].remove();
      if (headLines < 1.8) break;
    }
    if (content.children.length) {
      continuePage(); paragraph(node);
    } else { content.append(node); fail(node); }
  }

  function table(wrapper) {
    const original = wrapper.querySelector('table');
    const rows = [...original.querySelectorAll('tbody > tr')];
    let fragment, tbody;
    function begin() {
      fragment = wrapper.cloneNode(true);
      tbody = fragment.querySelector('tbody'); tbody.replaceChildren();
      content.append(fragment);
    }
    // Do not introduce a table with just a header and one lonely body row.
    const probe = wrapper.cloneNode(true);
    [...probe.querySelectorAll('tbody > tr')].slice(Math.min(rows.length, rows.length === 3 ? 3 : 2)).forEach(row => row.remove());
    content.append(probe); const startsTogether = fits(); probe.remove();
    if (!startsTogether && content.children.length) continuePage();
    begin();
    for (let index = 0; index < rows.length; index++) {
      const row = rows[index];
      if (rows.length - index === 2 && tbody.children.length) {
        tbody.append(row.cloneNode(true), rows[index + 1].cloneNode(true));
        const tailFits = fits(); tbody.lastElementChild.remove(); tbody.lastElementChild.remove();
        if (!tailFits) { continuePage(); begin(); }
      }
      tbody.append(row.cloneNode(true));
      if (fits()) continue;
      tbody.lastElementChild.remove();
      if (!tbody.children.length) fragment.remove();
      continuePage(); begin(); tbody.append(row.cloneNode(true));
      if (!fits()) fail(fragment);
    }
  }

  function figure(node, following) {
    const image = node.querySelector('img');
    content.append(node);
    // A small, bounded fit is preferable to a lone paragraph followed by a nearly empty page.
    // Larger reductions make engineering labels too small; move the figure instead.
    const naturalHeight = image?.getBoundingClientRect().height || 0;
    const overflow = node.getBoundingClientRect().bottom - content.getBoundingClientRect().bottom;
    let reserve = 0;
    if (following?.tagName === 'P') {
      const probe = following.cloneNode(true); content.append(probe);
      const height = probe.getBoundingClientRect().height; probe.remove();
      if (height < 90) reserve = height + 12;
    }
    if (overflow + reserve <= .4) return;
    const scale = content.getBoundingClientRect().height / content.clientHeight;
    const target = (naturalHeight - overflow - reserve - 2) / scale;
    if (image && target >= naturalHeight / scale * .86) {
      image.style.maxHeight = `${target}px`;
      if (fits()) return;
      image.style.removeProperty('max-height');
    }
    node.remove(); continuePage(); content.append(node);
    if (!fits()) {
      const freshOverflow = node.getBoundingClientRect().bottom - content.getBoundingClientRect().bottom;
      const target = (naturalHeight - freshOverflow - 2) / scale;
      if (image && target >= naturalHeight / scale * .86) image.style.maxHeight = `${target}px`;
      if (!fits()) fail(node);
    }
  }

  // A heading must have at least three lines, a real table row or its figure beneath it.
  function heading(node, next) {
    content.append(node);
    if (!next) return;
    const probe = next.cloneNode(true);
    if (probe.querySelector('tbody')) [...probe.querySelectorAll('tbody > tr')].slice(1).forEach(e => e.remove());
    if (probe.tagName === 'P') {
      probe.style.maxHeight = `${parseFloat(getComputedStyle(content).lineHeight) * 3}px`;
      probe.style.overflow = 'hidden';
    }
    content.append(probe);
    // Figures can make the same modest fit used by figure().
    const image = probe.querySelector('img');
    if (image) image.style.maxHeight = `${image.getBoundingClientRect().height * .86}px`;
    const together = fits(); probe.remove();
    if (!together && content.children.length > 1) { node.remove(); continuePage(); content.append(node); }
  }

  await Promise.all([
    owner.fonts.load('14.667px ProposalSans'), owner.fonts.load('600 14.667px ProposalSans'),
    owner.fonts.load('600 23px ProposalTitle'), owner.fonts.load('italic 16px ProposalItalic')
  ]);
  await owner.fonts.ready;
  // Decode the very nodes we will measure. A separate preload does not guarantee
  // that a newly cloned SVG has intrinsic dimensions during synchronous layout.
  const sections = [...source.content.children].map(section => owner.importNode(section, true));
  await Promise.all(sections.flatMap(section => [...section.querySelectorAll('img')])
    .map(image => image.decode()));
  sheets.replaceChildren();
  for (const section of sections) {
    if (section.tagName !== 'SECTION') continue;
    if (section.hasAttribute('data-cover')) {
      newPage(); page.classList.add('cover-sheet');
      const cover = section; cover.className = 'cover-content';
      content.append(cover); continue;
    }
    if (!page || page.classList.contains('cover-sheet')) newPage();
    const nodes = [...section.children];
    const title = owner.createElement('div'); title.className = 'section-heading'; title.id = section.id;
    while (nodes.length && (nodes[0].classList.contains('eyebrow') || /^H[12]$/.test(nodes[0].tagName))) title.append(nodes.shift());
    if (title.children.length) heading(title, nodes[0]);
    for (let i = 0; i < nodes.length; i++) {
      const node = nodes[i];
      if (node.hasAttribute('data-page-start') && content.children.length) continuePage();
      if (/^H[1-4]$/.test(node.tagName)) heading(node, nodes[i + 1]);
      else if (node.classList.contains('table-wrap')) table(node);
      else if (node.tagName === 'P') paragraph(node);
      else if (node.tagName === 'FIGURE') figure(node, nodes[i + 1]);
      else append(node);
    }
  }
  [...sheets.children].forEach((sheet, i) => {
    sheet.dataset.page = String(i + 1);
    sheet.setAttribute('aria-label', `Page ${i + 1} of ${sheets.children.length}`);
    sheet.querySelector('.number').textContent = `${String(i + 1).padStart(2, '0')} / ${sheets.children.length}`;
  });
  host.dataset.pageCount = String(sheets.children.length);
  host.dataset.layoutErrors = JSON.stringify(errors);
  root.querySelector('#page-count').textContent = `${sheets.children.length} A4 pages`;
  host.dispatchEvent(new CustomEvent('assignment-ready', {bubbles: true}));
  if (errors.length) throw new Error('Publication layout overflow: ' + errors.join(', '));
}
if (typeof document !== 'undefined' && document.querySelector('script[type="module"][src$="paginate.js"]')) mountPublication();

/* Separate review artifact. The live project renderer and proposal sources are unchanged. */
(() => {
  const workspace=window.MAAI_PROJECT_WORKSPACE;
  const originalMount=workspace.mount;
  const originalRender=workspace.render;
  workspace.render=options=>originalRender(options).replaceAll('src="assets/','src="/src/ai-project/assets/');
  const normalized=node=>node.textContent.replace(/\s+/g,' ').trim();
  const chapters=documentNode=>{
    let chapter;
    for(const node of [...documentNode.children]){
      if(node.matches('h2[data-proposal-level="2"]')){
        chapter=document.createElement('section');
        chapter.className='body-chapter';
        chapter.setAttribute('aria-labelledby',node.id);
        documentNode.insertBefore(chapter,node);
      }
      if(chapter)chapter.append(node);
    }
  };
  const illustration=(asset,alt)=>{
    const figure=document.createElement('figure');
    figure.className='body-illustration';
    figure.dataset.presentationOnly='true';
    const image=document.createElement('img');
    image.src='/src/ai-project/assets/proposal-artwork/'+asset;
    image.alt=alt;image.decoding='async';
    figure.append(image);return figure;
  };
  const reflowAppendix=panel=>{
    const doc=panel.querySelector('[data-appendix-document]');
    const source=[...doc.querySelectorAll('[data-appendix-sheet]')].flatMap(sheet=>[...sheet.children]);
    source.filter(node=>node.matches('.appendix-running-head,.appendix-folio')).forEach(node=>node.remove());
    doc.replaceChildren();let chapter;
    for(const node of source.filter(node=>!node.matches('.appendix-running-head,.appendix-folio'))){
      if(!chapter||node.matches('h3[id]')){
        chapter=document.createElement('section');chapter.className='body-chapter';
        if(node.id)chapter.setAttribute('aria-labelledby',node.id);
        doc.append(chapter);
      }
      chapter.append(node);
    }
  };
  const reflowNlp=panel=>{
    const doc=panel.querySelector('[data-nlp-proposal-document]');
    const identity=doc.querySelector('.nlp-proposal-identity');
    const sections=[...doc.querySelectorAll('.nlp-proposal-section')];
    const end=doc.querySelector('.nlp-proposal-end');
    doc.replaceChildren(identity,...sections,...(end?[end]:[]));
    // Rejoin the single source section split by the previous two-page presentation.
    const continuation=doc.querySelector('.nlp-proposal-section:not([aria-labelledby])');
    if(continuation){continuation.previousElementSibling.append(...continuation.children);continuation.remove();}
    sections.forEach(section=>section.classList.add('body-chapter'));
  };
  workspace.mount=(root,options)=>{
    const panels=[...root.querySelectorAll('[data-sourcing-panel]:not([data-sourcing-panel="presentation"])')];
    const sourceText=new Map(panels.map(panel=>{
      const copy=panel.cloneNode(true);
      copy.querySelectorAll('.appendix-running-head,.appendix-folio,.nlp-proposal-folio').forEach(node=>node.remove());
      return [panel.dataset.sourcingPanel,normalized(copy)];
    }));
    root.dataset.semanticBody='true';
    root.querySelectorAll('[data-complete-proposal],[data-academic-document]').forEach(chapters);
    reflowAppendix(root.querySelector('[data-sourcing-panel="appendix"]'));
    reflowNlp(root.querySelector('[data-sourcing-panel="nlp-proposal"]'));
    root.querySelectorAll('[data-production-revised-draft] > .proposal-section,[data-production-revised-draft] > .references').forEach(section=>section.classList.add('body-chapter'));
    for(const panel of panels){
      panel.dataset.bodyTextPreserved=String(normalized(panel)===sourceText.get(panel.dataset.sourcingPanel));
      if(panel.dataset.bodyTextPreserved!=='true')throw new Error('Preview changed proposal text: '+panel.dataset.sourcingPanel);
    }
    const workflow=root.querySelector('#proposal-section-3');
    workflow?.after(illustration('production-workflow-journey-2026-10-04.png','Illustration of the sourcing journey: request, research, supplier exchanges, rechecking and comparison. See the source workflow table below.'));
    const production=root.querySelector('[data-production-section="4"] > .section-title');
    production?.after(illustration('production-workflow-journey-2026-10-04.png','Illustration of the proposed sourcing workflow. The five-agent responsibilities and buyer controls are defined in the unchanged section text.'));
    for(const table of root.querySelectorAll('.sourcing-panel table')){
      const headings=[...table.querySelectorAll('thead tr:first-child > *')].map(cell=>cell.textContent.trim());
      if(headings.length<4)continue;
      table.classList.add('body-record-table');table.setAttribute('role','table');
      table.querySelectorAll('tr').forEach(row=>row.setAttribute('role','row'));
      table.querySelectorAll('tbody tr').forEach(row=>[...row.children].forEach((cell,index)=>{
        cell.dataset.label=headings[index];cell.setAttribute('role',cell.tagName==='TH'?'rowheader':'cell');
      }));
    }
    const strip=document.createElement('aside');
    strip.className='body-review-status';strip.setAttribute('aria-label','Design preview status');
    strip.innerHTML='<span><b>Body layout preview</b> · all five tabs · exact proposal wording retained</span><a href="/src/ai-project/index.html#view=projects&project=academic" target="_blank" rel="noopener">Open current layout ↗</a>';
    root.querySelector('[data-core-version-note]').before(strip);
    const scope=document.createElement('details');scope.className='body-review-scope';
    scope.innerHTML='<summary>Review the exact layout changes</summary><table><thead><tr><th>View</th><th>Before</th><th>Proposed presentation</th></tr></thead><tbody><tr><th>Master Proposal</th><td>A4 pages split text, architecture and tables.</td><td>One flowing section per source heading; diagrams stay with their explanation; wide tables become labelled records when needed.</td></tr><tr><th>Academic plan</th><td>The illustrated journey is compressed into a paper page.</td><td>Separate project, access, parallel Fall studies, later capstone and technical-thread stages using the same six assets.</td></tr><tr><th>AI in Production</th><td>Dense revised text and a wide five-agent table.</td><td>Eleven clear sections, a sourcing-journey illustration and readable five-agent records with buyer controls.</td></tr><tr><th>Applied NLP</th><td>Two printed pages split the approach section.</td><td>Five flowing sections; the split source section is rejoined for screen reading.</td></tr><tr><th>Supporting Appendix</th><td>Absolute page positions and separate image pages.</td><td>Flowing reference sections; each original visual and caption stays together.</td></tr></tbody></table><p><b>Required synchronization if approved:</b> the shared HTML body renderer, its body stylesheet and asset-link resolution; section-jump offsets; focused integrity checks and the approved active-copy manifest. The review-only renderer copy will not replace the live source wholesale.</p><p><b>Preserved:</b> all proposal wording and order, the master source lock, all existing image bytes, fixed header, full artwork rail, five tabs, product behavior, research design and existing PDF/PPT files.</p><p><b>Optional work excluded:</b> new or revised artwork, content rewriting, architecture changes, mobile layouts and new exports.</p>';
    strip.after(scope);
    originalMount(root,options);
  };
})();

/* Screen-reading presentation only. Proposal sources and export files stay unchanged. */
(() => {
  const workspace=window.MAAI_PROJECT_WORKSPACE;
  const originalMount=workspace.mount;
  const originalRender=workspace.render;
  workspace.render=options=>originalRender(options).replaceAll('src="assets/','src="/src/ai-project/assets/');
  const normalized=node=>node.textContent.replace(/\s+/g,' ').trim();
  const chapters=documentNode=>{
    let chapter;
    for(const node of [...documentNode.childNodes]){
      if(node.nodeType===1&&node.matches('h2[data-proposal-level="2"]')){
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
      if(node.matches('.appendix-visual-caption')&&chapter.lastElementChild?.matches('figure'))chapter.lastElementChild.append(node);
      else chapter.append(node);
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
  const addMasterIllustration=root=>{
    if(root.querySelector('[data-fixed-publication]'))return;
    const workflow=root.querySelector('[data-master-version="2.6"] #proposal-section-4')||root.querySelector('#proposal-section-3');
    workflow?.after(illustration('production-workflow-journey-2026-10-04.png','Illustration of the sourcing journey: request, research, supplier exchanges, rechecking and comparison. See the source workflow table below.'));
  };
  workspace.mount=(root,options)=>{
    if(!window.matchMedia('(min-width:961px)').matches){
      // The Master uses the same fixed paper composition on a narrow desktop window.
      const master=root.querySelector('[data-complete-proposal]');
      if(master){
        const before=normalized(master);chapters(master);root.dataset.semanticBody='true';
        if(normalized(master)!==before)throw new Error('Master layout changed proposal text');
        addMasterIllustration(root);
      }
      reflowAppendix(root.querySelector('[data-sourcing-panel="appendix"]'));
      reflowNlp(root.querySelector('[data-sourcing-panel="nlp-proposal"]'));
      originalMount(root,options);return;
    }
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
      if(panel.dataset.bodyTextPreserved!=='true')throw new Error('Project body layout changed proposal text: '+panel.dataset.sourcingPanel);
    }
    addMasterIllustration(root);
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
    originalMount(root,options);
  };
})();

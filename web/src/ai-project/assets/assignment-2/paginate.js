/* One fixed A4 layout; content stays in document order and tables split by rows. */
export function mountAssignment(root=document,{editable=true}={}) {
  const source=root.querySelector('#document-source');
  const owner=root.ownerDocument||document;
  const sheets=root.querySelector('.sheets');
  const blocks=[];
  for(const node of source.content.children){
    if(node.tagName==='SECTION'){
      const children=[...node.children];
      const heading=owner.createElement('div');heading.className='section-heading';heading.id=node.id;
      while(children.length&&['H2'].includes(children[0].tagName)||children[0]?.classList.contains('eyebrow'))heading.append(children.shift().cloneNode(true));
      const label=heading.querySelector('.eyebrow')?.textContent.trim().split(' / ')[0]||'';
      heading.querySelector('h2')?.setAttribute('data-number',label.replace(/^0/,''));
      blocks.push(heading,...children.map(x=>x.cloneNode(true)));
    }else blocks.push(node.cloneNode(true));
  }
  let page,content,errors=[];
  const newPage=()=>{
    page=owner.createElement('article');page.className='sheet';
    page.innerHTML='<div class="running"><span>Saqr</span><span>Assignment 2 · Technical architecture</span></div><div class="page-content"></div><footer class="folio"><span>Assignment 2 · 3 November 2026</span><span class="number"></span></footer>';
    sheets.append(page);content=page.querySelector('.page-content');
  };
  const fits=()=>{const last=content.lastElementChild;if(!last)return true;return last.getBoundingClientRect().bottom<=content.getBoundingClientRect().bottom+.4;};
  const markError=node=>{node.classList.add('overflow-warning');errors.push(node.id||node.textContent.slice(0,70));};
  const append=node=>{content.append(node);if(!fits()&&content.children.length>1){node.remove();newPage();content.append(node);}if(!fits())markError(node);};
  function addTable(wrapper){
    const original=wrapper.querySelector('table');
    original.classList.add(original.querySelectorAll('thead th').length===2?'two-col':'three-col');
    const rows=[...original.querySelectorAll('tbody>tr')];
    let fragment,tbody;
    const begin=()=>{
      fragment=wrapper.cloneNode(true);tbody=fragment.querySelector('tbody');tbody.replaceChildren();content.append(fragment);
    };
    begin();
    for(const row of rows){
      tbody.append(row.cloneNode(true));
      if(!fits()){
        tbody.lastElementChild.remove();
        if(!tbody.children.length)fragment.remove();
        newPage();begin();tbody.append(row.cloneNode(true));
        if(!fits())markError(fragment);
      }
    }
  }
  function layout(){
    errors=[];sheets.replaceChildren();newPage();
    for(let i=0;i<blocks.length;i++){
      const node=blocks[i];
      if(node.classList.contains('section-heading')){
        content.append(node);
        const next=blocks[i+1]?.cloneNode(true);
        if(next){
          if(next.querySelector('tbody')){const rows=next.querySelectorAll('tbody>tr');[...rows].slice(1).forEach(r=>r.remove());}
          content.append(next);const fitsTogether=fits();next.remove();
          if(!fitsTogether&&content.children.length>1){node.remove();newPage();content.append(node);}
        }
      }else if(node.classList.contains('table-wrap'))addTable(node);
      else append(node);
    }
    [...sheets.children].forEach((p,i)=>{p.dataset.page=i+1;p.setAttribute('aria-label',`Page ${i+1} of ${sheets.children.length}`);p.querySelector('.number').textContent=`Page ${String(i+1).padStart(2,"0")} / ${String(sheets.children.length).padStart(2,"0")}`;});
    root.querySelector('#page-count').textContent=`${sheets.children.length} pages · compact preview`;
    (root.host||owner.body).dataset.pageCount=sheets.children.length;
    (root.host||owner.body).dataset.layoutErrors=JSON.stringify(errors);
    (root.host||owner).dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true,detail:{pages:sheets.children.length}}));
    if(root===document&&/^#[\w-]+$/.test(location.hash))root.querySelector(location.hash)?.scrollIntoView();
  }
  const ready=Promise.all([owner.fonts.load("10pt PublicationInter"),owner.fonts.load("600 17.25pt PublicationCinzel")]).then(()=>owner.fonts.ready).then(layout);
  if(!editable)root.querySelector('#edit')?.remove();
  root.querySelector('#edit')?.addEventListener('click',e=>{
    const editing=e.currentTarget.getAttribute('aria-pressed')!=='true';
    e.currentTarget.setAttribute('aria-pressed',String(editing));e.currentTarget.textContent=editing?'Finish editing':'Edit text';
    sheets.querySelectorAll('p,td,th,h1,h2,h3,figcaption').forEach(n=>n.contentEditable=String(editing));
  });
  return ready;
}
if(typeof document!=='undefined'&&document.querySelector('#document-source'))mountAssignment();

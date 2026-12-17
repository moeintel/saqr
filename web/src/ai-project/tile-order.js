// Browser-only presentation preference. Tile identities, routes and document content stay fixed.
export const tileOrderKey='saqr.projectTileOrder.v1';

export function normalizeTileOrder(value,defaults,assignments=[]) {
  if(!Array.isArray(value)||new Set(value).size!==value.length)return [...defaults];
  // Retired tiles do not reset the user's order of the remaining documents.
  const saved=value.filter(id=>!['appendix','refactor-journey','professor-handoff','anlp-final-report'].includes(id)||defaults.includes(id));
  if(saved.some(id=>!defaults.includes(id)))return [...defaults];
  const order=[...saved,...defaults.filter(id=>!saved.includes(id))];
  return [...order.filter(id=>!assignments.includes(id)),...order.filter(id=>assignments.includes(id))];
}
export function moveTile(order,source,target) {
  const from=order.indexOf(source),to=order.indexOf(target);
  if(from<0||to<0||from===to)return [...order];
  const moved=[...order];moved.splice(from,1);moved.splice(to,0,source);return moved;
}
export function loadTileOrder(defaults,storage,assignments) {
  try{return normalizeTileOrder(JSON.parse(storage.getItem(tileOrderKey)),defaults,assignments);}catch{return [...defaults];}
}
export function saveTileOrder(order,storage) {
  try{storage.setItem(tileOrderKey,JSON.stringify(order));return true;}catch{return false;}
}

export function mountProjectTileOrder(root) {
  const list=root.querySelector('.sourcing-tabs');
  if(!list||list.dataset.reorderReady)return;
  list.dataset.reorderReady='true';
  const rail = list.closest('.project-tile-rail') || list;
  const tiles = [...rail.querySelectorAll('[data-sourcing-tab]')];
  const groupByTile = new Map(tiles.map(tile => [tile, tile.parentElement]));
  const defaults=tiles.map(tile=>tile.dataset.sourcingTab);
  const byId=new Map(tiles.map(tile=>[tile.dataset.sourcingTab,tile]));
  let storage;try{storage=window.localStorage;}catch{ /* Session reordering still works. */ }
  const assignments=tiles.filter(tile=>tile.hasAttribute('data-assignment-tile')).map(tile=>tile.dataset.sourcingTab);
  const sameGroup=(source,target)=>assignments.includes(source)===assignments.includes(target);
  let order=loadTileOrder(defaults,storage,assignments),dragging=null,ignoreClickBefore=0;
  const help=document.createElement('span');help.id='project-tile-order-help';help.className='project-tile-order-help';
  help.textContent='Click a tile to open it. Drag onto another tile to reorder. Use Alt plus the arrow keys to move a focused tile within its group.';
  const status=document.createElement('p');status.className='project-tile-order-status';status.setAttribute('role','status');
  const reset=document.createElement('button');reset.type='button';reset.className='project-tile-order-reset';reset.textContent='Reset tile order';reset.title='Restore the original tile positions';
  (list.closest('.project-section-navigation') || list).after(help,reset,status);
  const announce=(message,error=false)=>{status.textContent=message;status.classList.toggle('is-error',error);};
  function apply(next) {
    order=next;
    for(const id of order){
      const tile=byId.get(id);
      // Override the original fixed slots, allowing grid auto-placement to follow DOM order.
      tile.style.setProperty('grid-column','auto','important');tile.style.setProperty('grid-row','auto','important');
      groupByTile.get(tile).append(tile);
    }
    reset.hidden=order.every((id,index)=>id===defaults[index]);
    root._proposalReader?.refresh();
  }
  function commit(next,message) {
    apply(next);
    const saved=saveTileOrder(order,storage);
    announce(saved?message+' Saved in this browser.':message+' For this visit only; browser storage is unavailable.',!saved);
  }
  const tileAt=event=>{
    const tile=event.target.closest('[data-sourcing-tab]');return tile&&rail.contains(tile)?tile:null;
  };
  const clearTargets=()=>tiles.forEach(tile=>tile.classList.remove('project-tile-drop'));
  const cleanup=()=>{dragging=null;clearTargets();tiles.forEach(tile=>tile.classList.remove('project-tile-dragging'));};
  for(const tile of tiles){
    tile.draggable=true;tile.title='Click to open. Drag to reorder. Alt + arrow keys move this tile.';
    tile.setAttribute('aria-describedby',[tile.getAttribute('aria-describedby'),help.id].filter(Boolean).join(' '));
    const grip=document.createElement('span');grip.className='project-tile-grip';grip.setAttribute('aria-hidden','true');grip.textContent='⠿';tile.append(grip);
  }
  rail.addEventListener('dragstart',event=>{
    const tile=tileAt(event);if(!tile)return;
    dragging=tile.dataset.sourcingTab;tile.classList.add('project-tile-dragging');
    if(event.dataTransfer){event.dataTransfer.effectAllowed='move';event.dataTransfer.setData('text/plain',dragging);}
  });
  rail.addEventListener('dragover',event=>{
    const target=tileAt(event);if(!dragging||!target)return;
    clearTargets();
    if(!sameGroup(dragging,target.dataset.sourcingTab))return;
    event.preventDefault();if(event.dataTransfer)event.dataTransfer.dropEffect='move';
    if(target.dataset.sourcingTab!==dragging)target.classList.add('project-tile-drop');
  });
  rail.addEventListener('dragleave',event=>{if(!rail.contains(event.relatedTarget))clearTargets();});
  rail.addEventListener('drop',event=>{
    const target=tileAt(event);if(!dragging||!target)return;
    event.preventDefault();const source=dragging,destination=target.dataset.sourcingTab;
    if(source!==destination&&sameGroup(source,destination)){
      commit(moveTile(order,source,destination),'Tile moved to position '+(order.indexOf(destination)+1)+'.');
      byId.get(source).focus({preventScroll:true});
    }
    ignoreClickBefore=Date.now()+300;cleanup();
  });
  rail.addEventListener('dragend',cleanup);
  rail.addEventListener('click',event=>{
    if(dragging||Date.now()<ignoreClickBefore){event.preventDefault();event.stopImmediatePropagation();}
  },true);
  rail.addEventListener('keydown',event=>{
    if(!event.altKey||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key))return;
    const tile=tileAt(event);if(!tile)return;
    event.preventDefault();event.stopPropagation();
    const vertical = tile.hasAttribute('data-assignment-tile') || list.getAttribute('aria-orientation') === 'vertical';
    const columns=vertical?1:
      getComputedStyle(list).gridTemplateColumns.split(' ').filter(Boolean).length||3;
    const step={ArrowLeft:-1,ArrowRight:1,ArrowUp:-columns,ArrowDown:columns}[event.key];
    const destination=order.indexOf(tile.dataset.sourcingTab)+step;
    if(destination<0||destination>=order.length||!sameGroup(tile.dataset.sourcingTab,order[destination]))return;
    commit(moveTile(order,tile.dataset.sourcingTab,order[destination]),'Tile moved to position '+(destination+1)+'.');
    tile.focus({preventScroll:true});
  });
  reset.addEventListener('click',()=>{
    commit([...defaults],'Original tile order restored.');
    rail.querySelector('[aria-selected="true"], .project-assignments[data-assignment-active] > summary')?.focus({preventScroll:true});
  });
  apply(order);
}

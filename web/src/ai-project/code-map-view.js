// The native reader uses a dated index. Only a deliberate link opens the local source browser.
const indexUrl=new URL('./assets/code-map.json',import.meta.url);
const esc=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');

const nameOf=path=>path.split('/').at(-1);

export function sourceUrl(snapshot,path,line) {
  if(!/^[a-f0-9]{40}-[a-f0-9]{12}$/.test(snapshot))throw Error('Invalid MoeView snapshot.');
  const url=new URL(`http://127.0.0.1:4393/__moeview/snapshots/${snapshot}/code-reference/repository.html`);
  url.searchParams.set('path',path);
  if(line)url.searchParams.set('line',line);
  url.searchParams.set('source','1');
  return url.href;
}

export function mapResults(files,query,area='') {
  const terms=query.toLowerCase().trim().split(/\s+/);
  const matches=text=>terms.every(term=>text.toLowerCase().includes(term));
  const results=[];
  files.forEach((file,id)=>{
    if(area && file.area!==area)return;
    if(matches(file.path))results.push({id});
    else {
      const hit=file.routes.find(([route])=>matches(route))||file.symbols.find(([symbol])=>matches(symbol));
      if(hit)results.push({id,hit});
    }
  });
  return results;
}


const emblem=new URL('../assets/saqr-emblem.png',import.meta.url);
const labels={verified:'Verified connection',inferred:'Inferred connection',unresolved:'Connection needs evidence'};
const excerpt=step=>`<div class="cm-code" aria-label="Source excerpt">${[step.before,step.code,step.after].map((text,i)=>
  text===undefined?'':`<div class="${i===1?'cm-hit':''}"><span>${step.line+i-1}</span><code>${esc(text)}</code></div>`).join('')}</div>`;

export function stagePaths(flow,row,index,{stages,optional,blocked}) {
  const main=flow.id==='case-decision';
  const stage=main?row.title:flow.id==='research-qualification'?({2:'Research',4:'Qualification'})[index]:
    flow.id==='commercial'&&index===2?'Offer comparison':null;
  const paths=[];
  if(stage==='Research'&&optional)paths.push({...optional.links[0],label:optional.title,kind:'optional'});
  for(const link of blocked.find(b=>b.stage===stage)?.links||[])paths.push({...link,stage,kind:'blocked'});
  if(!main&&stage==='Offer comparison')paths.push({flowId:flow.id,stepId:'comparison-ready',label:'Ready for buyer review',kind:'clear'});
  return {paths,next:main&&stages.find(s=>s.label===stage)?.next};
}

function workflowPanel(reader,{groups,flows,files,handoffs,revision},source,openFile) {
  const get=selector=>reader.querySelector(selector);
  const overview=get('.cm-overview'), route=get('.cm-route'), detail=get('.cm-step');
  const flowById=new Map(flows.map(f=>[f.id,f]));
  let current,previous,targets=[];
  overview.innerHTML=groups.map(([title,ids])=>`<section class="cm-group"><h3>${esc(title)}</h3>
    <div>${ids.map(id=>`<button type="button" data-flow="${esc(id)}">${esc(flowById.get(id).title)}</button>`).join('')}</div></section>`).join('')+
    `<div class="cm-hub"><img src="${emblem.href}" alt="Saqr"></div>`;

  function point(link,options={}) {
    const flow=flowById.get(link.flowId);
    return {flow,index:flow.steps.findIndex(s=>s.id===link.stepId),label:link.label,view:flow,...options};
  }
  function pick(entry,kind='') {
    const selected=entry.branch?entry.branch.stepId===current.branch?.stepId&&entry.branch.flowId===current.branch.flowId&&
      (!entry.follow||entry.label===current.label):
      !current.branch&&entry.flow===current.flow&&entry.index===current.index&&entry.kind===current.kind;
    const id=targets.push(entry)-1;
    return `<button type="button" class="cm-pick ${kind}" data-pick="${id}" aria-controls="cm-detail"${selected?' aria-current="step"':''}>${esc(entry.label||entry.flow.steps[entry.index].title)}</button>`;
  }
  function stage(row,i) {
    const {view}=current;
    const {paths,next}=stagePaths(view,row,i,handoffs);
    const main=view.id==='case-decision';
    const branch=link=>pick(point(link,{view,branch:link}),link.kind);
    return `<li class="cm-stage ${esc(row.tone)}">
      <div class="cm-caption"><h3>${esc(row.title)}</h3><p>${esc(row.caption)}</p></div>
      <div class="cm-body">${row.steps.map(index=>pick({view,flow:view,index})).join('')}
        ${paths.length?`<div class="cm-branches"><h4>${main?'Alternate paths':'Follow an outcome'}</h4>${paths.map(branch).join('')}</div>`:''}
        ${next?`<div class="cm-next">${pick(point({...next,label:next.label+' →'},{view,kind:'next'}))}</div>`:''}
      </div></li>`;
  }
  function readout() {
    const {view,flow,index,branch,example,label}=current;
    const step=flow.steps[index],file=files[step.file],{transition,outcomes,handoffs:related}=step;
    const section=(heading,body)=>body?`<section><h4>${esc(heading)}</h4>${body}</section>`:'';
    const recovery=branch?.recovery;
    const outreach=branch?.kind==='optional';
    const follow=outreach?[{flowId:'case-decision',stepId:'outreach-draft-only',label:'Draft a supplier message if needed'},...handoffs.optional.links.slice(1)]:
      recovery?[recovery,recovery.recheck,...(recovery.outcomes||[])].filter(Boolean):[];
    const trace=branch?.stage==='Offer comparison'&&handoffs.example;
    const path=file.path+':'+step.line;
    detail.innerHTML=`<div class="cm-head"><h4>${example?'Quote example':'Selected step'}</h4>
      <h3>${esc(label||step.title)}</h3></div>
      <section><p><strong>What happens</strong> ${esc(example?.note||step.note)}</p>
      ${step.why||example?.why?`<p><strong>Why it matters</strong> ${esc(example?.why||step.why)}</p>`:''}</section>
      ${section('Source code',`<div class="cm-path">${source(file,step.line,path)||esc(path)}</div>${excerpt(step)}
        <div class="cm-actions"><small>Highlighted line ${step.line} · ${revision.slice(0,8)}</small>
        <button type="button" data-map>Map this file →</button></div>`)}
      ${transition?section(labels[transition.status],`<p>${esc(transition.note)}</p>`+
        (transition.anchors||[]).map(a=>`<div class="cm-path">${source({path:a.path,readable:true},a.line,a.path+':'+a.line)||esc(a.path+':'+a.line)}</div>`).join('')):''}
      ${section('Recorded outcomes',(outcomes||[]).map(o=>`<p><strong>${esc(o.label)}</strong> ${esc(o.text)}</p>`).join(''))}
      ${section(outreach?'Outreach paths':'Recovery and recheck',follow.map(item=>pick(point(item,{view,branch,follow:true}))).join(''))}
      ${trace?section(trace.title,trace.steps.map(example=>pick(point(example,{view,branch,example,follow:true}))).join('')):''}
      ${section('Related source steps',(related||[]).map(link=>pick(point(link,{related:true}))).join(''))}
      <div class="cm-actions cm-pager"><button type="button" data-offset="-1" ${!index?'disabled':''}>← Previous</button>
        <small>Step ${index+1} of ${flow.steps.length}</small><button type="button" data-offset="1" ${index===flow.steps.length-1?'disabled':''}>Next step →</button></div>`;
    detail.scrollTop=0;
  }

  function show(entry,scroll=false) {
    if(entry.related&&entry.view!==current.view)previous=current;
    current=entry;
    const {view}=current;
    for(const b of overview.querySelectorAll('button'))b.setAttribute('aria-pressed',String(view.id===b.dataset.flow));
    get('.cm-intro').innerHTML=`<div><h2>${esc(view.title)}</h2><p>${esc(view.description)}</p></div><small>${view.steps.length} source steps</small>`;
    targets=[];
    route.innerHTML=(previous&&view!==previous.view?`<button type="button" data-return>← Back to ${esc(previous.view.title)}</button>`:'')+
      `<ol class="${esc(view.style)}">${view.rows.map(stage).join('')}</ol>`;
    readout();
    if(scroll)reveal();
    if(detail.getBoundingClientRect().top<get('.cm-bar').getBoundingClientRect().bottom){
      detail.scrollIntoView({block:'start',behavior:'instant'});
    }
  }
  function reveal() {
    const row=route.querySelector('[aria-current]')||get('.cm-intro');
    row.scrollIntoView({block:'nearest',behavior:'instant'});
  }
  function jump(flow,index) {
    previous=undefined;
    const branch=flow.steps[index].id==='outreach-draft-only'?{...handoffs.optional.links[0],kind:'optional'}:undefined;
    show({flow,view:flow,index,branch},true);
  }
  get('#cm-workflow').addEventListener('click',event=>{
    const button=event.target.closest('button');
    if(!button)return;
    const d=button.dataset;
    if(d.flow){
      const flow=flowById.get(d.flow);previous=undefined;
      show({view:flow,flow,index:0});
      get('.cm-intro').scrollIntoView({block:'start'});
    }else if(d.pick!==undefined){
      const entry=targets[Number(d.pick)];
      const inRoute=route.contains(button);
      show(entry,entry.related);
      const replacement=inRoute?route.querySelector('[aria-current]'):detail;
      (replacement||detail).focus({preventScroll:true});
    }else if(d.return!==undefined){
      const origin=previous;previous=undefined;show(origin,true);detail.focus({preventScroll:true});
    }else if(d.offset){
      jump(current.flow,current.index+Number(d.offset));
      detail.focus({preventScroll:true});
    }else if(d.map!==undefined){
      const step=current.flow.steps[current.index];
      openFile(step.file,[step.title,step.line]);
    }
  });
  show({view:flows[0],flow:flows[0],index:0});
  return {jump,reveal};
}

export function fileTree(files) {
  const root={folders:new Map(),files:[]};
  files.forEach(({path},id)=>{
    let dir=root;
    for(const name of path.split('/').slice(0,-1)){
      if(!dir.folders.has(name))dir.folders.set(name,{folders:new Map(),files:[]});
      dir=dir.folders.get(name);
    }
    dir.files.push(id);
  });
  return root;
}

export function previewMarkup(file,line) {
  if(!file.preview)return '';
  const headings=new Set(file.headings.map(([,n])=>n));
  const text=file.preview.map((value,i)=>{
    const n=i+1;
    const cell=file.lang==='Worksheet'?value.match(/^([A-Z]+\d+)  ([\s\S]+)$/):null;
    const body=cell?`<small>${esc(cell[1])}</small><span>${esc(cell[2])}</span>`:
      file.lang==='Compact HTML'?`<code>${esc(value)}</code>`:esc(value);
    return `<div data-line="${n}" class="${headings.has(n)?'cm-heading ':''}${n===line?'cm-hit':''}">${body}</div>`;
  });
  return `<section class="cm-preview" aria-label="Read-only preview">${text.join('')}</section>`;
}

function referencePanel(reader,{flows,files},source,external,graph,openStep) {
  const get=s=>reader.querySelector(s);
  const query=get('input'),area=get('select'),results=get('.cm-results'),filePane=get('.cm-file');
  const root=fileTree(files);
  const trace=files.map(()=>[]),callers=files.map(()=>[]);
  files.forEach((f,i)=>f.imports.forEach(target=>callers[target].push(i)));
  flows.forEach((flow,i)=>flow.steps.forEach((step,j)=>trace[step.file].push({flow:i,index:j,step})));
  const readme=files.findIndex(file=>file.path==='README.md');
  const opened=new Set();
  let currentFile, matches=[];
  const filtered=()=>query.value.trim()||area.value;
  function alignFileHeader(){
    if(filePane.getBoundingClientRect().top<get('.cm-bar').getBoundingClientRect().bottom){
      reader.scrollIntoView({block:'start',behavior:'instant'});
    }
  }
  const folder=(dir,prefix='')=>{
    const folders=[...dir.folders].sort(([a],[b])=>a.localeCompare(b)).map(([name,child])=>{
      const path=prefix+name+'/',open=opened.has(path);
      return `<li><button type="button" data-folder="${esc(path)}" aria-expanded="${open}"><span aria-hidden="true">${open?'▾':'▸'}</span><i></i>${esc(name)}</button>${open?folder(child,path):''}</li>`;
    });
    const rows=dir.files.map(id=>`<li><button type="button" data-result="${id}" title="${esc(files[id].path)}" aria-current="${id===currentFile}"><i></i><span>${esc(nameOf(files[id].path))}</span></button></li>`);
    return `<ul>${folders.join('')}${rows.join('')}</ul>`;
  };
  function tree(id) {
    if(id!==undefined){
      let prefix='';
      for(const part of files[id].path.split('/').slice(0,-1)){
        prefix+=part+'/';opened.add(prefix);
      }
    }
    results.innerHTML=folder(root);
    if(id!==undefined){
      results.querySelector('[aria-current=true]')?.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
      alignFileHeader();
    }
  }
  function showFile(id,hit){
    currentFile=id;
    const file=files[id],links=trace[id];
    const line=hit?.[1],step=links.find(item=>item.step.line===line)?.step||(!hit&&links[0]?.step);
    const related=(label,ids,incoming=false)=>{
      const rows=ids.map(n=>{
        const other=files[n],from=incoming?other:file;
        const at=from.importLines?.find(([to])=>to===(incoming?id:n))?.[1];
        return `<div class="cm-dependency"><button type="button" data-file="${n}" title="${esc(other.path)}">${esc(nameOf(other.path))}
          ${other.referenceOnly&&other.path.startsWith('docs/history/')?'<small>Historical test reference</small>':''}</button>
          ${at?source(from,at,'L'+at):''}</div>`;
      });
      return `<div><h4>${label} · ${ids.length}</h4>${rows.join('')||'<p>None mapped</p>'}</div>`;
    };
    const key=[...links.map(({step})=>[step.title,step.line]),...file.routes,...file.symbols,...(file.headings||[])].sort((a,b)=>a[1]-b[1]);
    const title=nameOf(file.path);
    const body=file.intro?`<div class="cm-readme"><h2>Saqr</h2><p>${esc(file.intro).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\[([^\]]+)\]\([^)]+\)/g,'$1')}</p></div>`:'';
    const definitions=(title,rows)=>rows.length?`<section><h4>${title} · ${rows.length}</h4>${rows.map(([label,n])=>
      `<div class="cm-definition${n===line?' cm-hit':''}" data-line="${n}"><code>${esc(label)}</code>${source(file,n,'L'+n)||'L'+n}</div>`).join('')}</section>`:'';
    filePane.innerHTML=`<div class="cm-crumb">Saqr <span>/</span> ${file.path.split('/').map(esc).join(' <span>/</span> ')}</div>
      <div class="cm-filehead"><div><h2>${esc(title)}</h2><small>${file.readable?esc(file.lang)+' · '+file.lines.toLocaleString('en-US')+' lines · ':''}${esc(file.area)}</small></div>
        <div>${file.readable?source(file,line,file.preview?'Open preview':line?'Open line '+line:'Open source'):'Source preview unavailable'} ${external(graph,'Dependency graph')}</div></div>
      <div class="cm-columns"><article tabindex="0">
        ${body}${file.note?`<p>${esc(file.note)}</p>`:''}
        ${previewMarkup(file,line)}
        ${hit&&!step&&!file.preview?`<p class="cm-match">${esc(hit[0])} · L${line}</p>`:''}
        ${step?`<section><h4>${esc(step.title)}</h4>${excerpt(step)}</section>`:''}
        ${links.length?`<section><h4>Workflow steps · ${links.length}</h4>${links.map(l=>`<button type="button" data-trace="${l.flow}" data-step="${l.index}">${esc(flows[l.flow].title)} · ${esc(l.step.title)} →</button>`).join('')}</section>`:''}
        ${!file.preview?definitions('Sections',file.headings||[]):''}
        <section class="cm-connections">${related('Imported by',callers[id],true)}${file.referenceOnly?'':related('Imports',file.imports)}</section>
        ${definitions('Routes',file.routes)}${definitions('Symbols',file.symbols)}
      </article><aside><h3>Key lines</h3>${key.map(([label,n])=>`<button type="button" data-key="${n}" aria-current="${n===line}"><small>L${n}</small>${esc(label)}</button>`).join('')||'<p>None mapped</p>'}</aside></div>`;
    filePane.scrollTop=0;
    const mark=filePane.querySelector('.cm-preview .cm-hit');
    if(mark){
      const article=mark.closest('article');
      article.scrollTop=mark.offsetTop-article.clientHeight/3;
    }
    const selected=filePane.querySelector('[data-key][aria-current=true]');
    if(selected)selected.parentElement.scrollTop=selected.offsetTop-selected.parentElement.clientHeight/3;
    alignFileHeader();
    for(const row of results.querySelectorAll('[data-result]'))row.setAttribute('aria-current',String(Number(row.dataset.result)===id));
  }

  function open(id=readme,hit) {
    query.value=area.value='';
    get('[role=status]').textContent='';
    showFile(id,hit);tree(id);
  }
  function search(){
    if(!filtered()){open(currentFile??readme);return;}
    matches=mapResults(files,query.value,area.value);
    results.innerHTML=matches.map(({id,hit},i)=>`<button type="button" data-result="${id}" data-index="${i}">
      <strong>${esc(hit?.[0]||nameOf(files[id].path))}</strong><small>${esc(files[id].path)}</small></button>`).join('');
    results.scrollTop=0;
    get('[role=status]').textContent=matches.length?`${matches.length} ${matches.length===1?'file':'files'}`:'No matching files';
    if(matches.length)showFile(matches[0].id,matches[0].hit);
    else filePane.innerHTML='<div class="cm-empty"><h2>No matching files</h2><p>Try a shorter name or choose a different area.</p><button type="button" data-clear>Clear filters</button></div>';
  }
  query.oninput=area.onchange=search;
  get('#cm-reference').addEventListener('click',event=>{
    const button=event.target.closest('button');
    if(!button)return;
    const d=button.dataset;
    if(d.folder){
      if(opened.has(d.folder))opened.delete(d.folder);else opened.add(d.folder);
      tree();
      [...results.querySelectorAll('[data-folder]')].find(b=>b.dataset.folder===d.folder).focus({preventScroll:true});
    }else if(d.result!==undefined)showFile(Number(d.result),matches[d.index]?.hit);
    else if(d.file!==undefined||d.clear!==undefined){
      open(d.file===undefined?readme:Number(d.file));filePane.focus({preventScroll:true});
    }else if(d.trace!==undefined)openStep(flows[Number(d.trace)],Number(d.step));
    else if(d.key){
      const rail=filePane.querySelector('aside'),top=rail.scrollTop;
      const index=[...rail.querySelectorAll('button')].indexOf(button);
      const label=button.lastChild.textContent;
      showFile(currentFile,[label,Number(d.key)]);
      const next=filePane.querySelector('aside');
      next.scrollTop=top;
      next.querySelectorAll('button')[index].focus({preventScroll:true});
    }
  });
  return {open,ensure(){if(currentFile===undefined)open();},focus(){query.focus();}};
}

export async function mountCodeMap(host,{section='workflow',onNavigate=()=>{},signal}={}) {
  const response=await fetch(indexUrl,{signal});
  if(!response.ok)throw Error('The saved Code Map could not be loaded.');
  const data=await response.json();
  const {snapshot,revision,date,flows,files}=data;
  if(!flows?.length||!files?.length||!snapshot?.startsWith(revision+'-')||!/^[a-f0-9]{40}-[a-f0-9]{12}$/.test(snapshot))throw Error('The Code Map index is incomplete.');
  const local=['localhost','127.0.0.1','[::1]'].includes(location.hostname);
  const external=(href,label)=>local?`<a href="${esc(href)}" target="_blank" rel="noopener noreferrer" title="Requires local MoeView on port 4393">${esc(label)} ↗</a>`:'';
  const source=(file,line,label)=>file.readable?external(sourceUrl(snapshot,file.path,line),label):'';
  const base=`http://127.0.0.1:4393/__moeview/snapshots/${snapshot}/`;
  const dateLabel=new Date(date+'T00:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
  const reader=host.ownerDocument.createElement('div');
  reader.className='code-map';
  reader.innerHTML=`
    <div class="cm-bar">
      <div role="tablist" aria-label="Code Map views">
        <button type="button" role="tab" id="cm-workflow-tab" aria-controls="cm-workflow" data-view="workflow">Workflow</button>
        <button type="button" role="tab" id="cm-reference-tab" aria-controls="cm-reference" data-view="map-reference">Map Reference</button>
      </div>
      <div class="cm-meta">${esc(dateLabel)} · ${esc(revision.slice(0,8))} ${external('http://127.0.0.1:4393/','Local MoeView')}</div>
    </div>
    <section role="tabpanel" id="cm-workflow" aria-labelledby="cm-workflow-tab" hidden>
      <div class="cm-title"><h2>Saqr workflow map</h2><div class="cm-actions">
        <button type="button" data-find>Find in project</button>${external(base+'index.html#impact','Change impact')}<small>${flows.length} workflows</small></div></div>
      <div class="cm-overview"></div>
      <div class="cm-intro"></div>
      <div class="cm-review">
        <div class="cm-route"></div>
        <article class="cm-step" id="cm-detail" tabindex="0" aria-label="Selected step"></article>
      </div>
    </section>
    <section role="tabpanel" id="cm-reference" aria-labelledby="cm-reference-tab" hidden>
      <div class="cm-rail">
        <h2>Saqr repository</h2>
        <input type="search" aria-label="Find a file, route or symbol" placeholder="Find a file…" autocomplete="off" title="Search by path, route or symbol">
        <select aria-label="Filter by area"><option value="">All areas</option>${[...new Set(files.map(f=>f.area))].sort().map(area=>`<option>${esc(area)}</option>`).join('')}</select>
        <small role="status"></small>
        <nav class="cm-results" aria-label="Repository files and folders"></nav>
      </div>
      <div class="cm-file" tabindex="0"></div>
    </section>`;
  const get=selector=>reader.querySelector(selector);
  const tabs=[...reader.querySelectorAll('[role=tab]')];
  let active=true;
  const workflow=workflowPanel(reader,data,source,(id,hit)=>{
    navigate('map-reference');reference.open(id,hit);get('.cm-file').focus({preventScroll:true});
  });
  const reference=referencePanel(reader,data,source,external,base+'floorplan.html',(flow,index)=>{
    navigate('workflow');workflow.jump(flow,index);get('.cm-step').focus({preventScroll:true});
  });
  function select(value) {
    const view=value==='map-reference'?value:'workflow';
    const changed=get('[aria-selected=true]')?.dataset.view!==view;
    for(const tab of tabs){
      const selected=tab.dataset.view===view;
      tab.setAttribute('aria-selected',String(selected));tab.tabIndex=selected?0:-1;
      get('#'+tab.getAttribute('aria-controls')).hidden=!selected;
    }
    if(view==='map-reference'){
      reference.ensure();
      if(changed)reader.scrollIntoView({block:'start',behavior:'instant'});
    }
  }
  function navigate(value) {
    select(value);
    if(active)onNavigate(value);
  }
  function focus(){get('[aria-selected=true]').focus({preventScroll:true});}
  get('[data-find]').onclick=()=>{navigate('map-reference');reference.focus();};
  for(const tab of tabs)tab.onclick=()=>{
    navigate(tab.dataset.view);
    if(tab.dataset.view==='workflow')workflow.reveal();
  };
  reader.addEventListener('keydown',event=>{
    const i=tabs.indexOf(event.target);
    if(i<0||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
    event.preventDefault();
    const tab=tabs[event.key==='Home'?0:event.key==='End'?1:1-i];
    if(tab!==event.target)navigate(tab.dataset.view);
    focus();
  });
  host.replaceChildren(reader);
  select(section);
  return {select,focus,setActive(value){active=value;},destroy(){active=false;reader.remove();}};
}

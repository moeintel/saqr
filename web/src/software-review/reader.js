export function initializeReview(root,host,{initialTopic='overview',onNavigate=()=>{},signal}={}) {
 const owner=host.ownerDocument;

 'use strict';

 const payload=JSON.parse(root.getElementById('source-data').textContent),data=payload.data;
 const records=new Map(data.rows.map(r=>[r.number,r])),order=data.groups.flatMap(g=>g.rows),pages=[...root.querySelectorAll('.doc-page')];
 const topics=[...root.querySelectorAll('[data-topic]')],dialog=root.getElementById('search-dialog'),input=root.getElementById('doc-search'),results=root.getElementById('search-results');
 let current='overview',searchFocus=null,restoreFocus=true,resultIndex=-1;
 const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const normalize=s=>String(s??'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
 function pageElement(){return root.querySelector('.doc-page[data-page="'+current+'"]');}
 function selectPage(key,{scroll=true}={}){
  if(!pages.some(p=>p.dataset.page===key))key='not-found';
  const changed=key!==current;current=key;pages.forEach(p=>p.hidden=p.dataset.page!==key);
  topics.forEach(a=>{if(a.dataset.topic===key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  const active=topics.find(a=>a.dataset.topic===key);if(active){const group=active.closest('details');if(group)group.open=true;active.scrollIntoView({block:'nearest',behavior:'instant'});}
  for(const button of pageElement().querySelectorAll('[data-previous],[data-next]')){
   const n=Number(pageElement().dataset.id),idx=order.indexOf(n),target=order[idx+(button.hasAttribute('data-next')?1:-1)];
   button.disabled=target===undefined;button.dataset.destination=target?'decision-'+target:'';button.querySelector('strong').textContent=target?records.get(target).capability:'Start of the decision index';
   if(!target&&button.hasAttribute('data-next'))button.querySelector('strong').textContent='End of the decision index';
  }
  host.dataset.topicTitle=(key==='overview'?'Understand Saqr':pageElement().querySelector('h1').textContent)+' · Saqr Documentation';
  root.getElementById('copy-state').textContent='';root.getElementById('copy-page').textContent='Copy article';root.getElementById('copy-page').title='Copy the complete current article';
  if(scroll&&(changed||key==='not-found'))root.querySelector('.doc-main').scrollTo({top:0,behavior:'instant'});
 }
 function navigate(hash,{history=true}={}){
  try{hash=decodeURIComponent(hash.replace(/^#/,''))||'overview';}catch{hash='not-found';}
  let pageKey=hash,target=hash;
  if(/^d\d+-/.test(hash))pageKey='decision-'+hash.match(/^d(\d+)-/)[1];
  else if(hash.startsWith('overview-')||hash==='boundaries')pageKey='overview';
  else if(hash.startsWith('remaining-'))pageKey='remaining';
  else if(hash.startsWith('term-'))pageKey='glossary';
  else if(hash.startsWith('purpose-'))pageKey='purpose';
  if(!/^decision-\d+$/.test(pageKey)&&!['overview','purpose','remaining','project','glossary','not-found'].includes(pageKey)){
   const node=root.getElementById(hash);pageKey=node?.closest('.doc-page')?.dataset.page||'not-found';
  }
  const changed=pageKey!==current;selectPage(pageKey,{scroll:changed});
  if(history)onNavigate(hash);
  const element=root.getElementById(target);
  if(element&&element!==pageElement()){for(let parent=element.parentElement;parent&&parent!==pageElement();parent=parent.parentElement)if(parent.tagName==='DETAILS')parent.open=true;element.scrollIntoView({block:'start',behavior:'instant'});}
  else if(element===pageElement()){root.querySelector('.doc-main').scrollTo({top:0,behavior:'instant'});}
 }
 const corpus=[
  {key:'purpose',title:'Purpose and evidence',group:'Original intent',snippet:'Known development documents,separate unseen pilot/main,and evidence limits.',text:normalize(JSON.stringify(payload.originalIntent))},
  {key:'overview',title:'Understand Saqr',group:'Start here',snippet:'One durable case, four roles and five independently usable capabilities.',text:normalize('overview '+Object.values(payload.roles.labels).join(' ')+' '+payload.context.hero+' '+data.groups.map(g=>g.objective).join(' '))},
  {key:'remaining',title:'What still needs doing',group:'Before submission',snippet:'Restricted demo setup, receiving machine, independent evidence and exact package.',text:normalize(payload.context.actions.map(a=>a.title+' '+a.text).join(' ')+' '+payload.context.limits.join(' '))},
  {key:'project',title:'Full project & deployment',group:'Complete delivery scope',snippet:'Six repairs, seven remaining groups and 17 CPU/GPU/operations/evidence areas.',text:normalize(JSON.stringify(payload.currentStatus))},
  {key:'glossary',title:'Understand the terms',group:'Plain-language reference',snippet:'BM25, MiniLM, RRF, Pydantic, Decimal, Model Service and the other terms.',text:normalize('glossary '+payload.terms.map(t=>t.term+' '+t.meaning+' '+t.here).join(' '))},
  ...data.rows.map(r=>({key:'decision-'+r.number,title:r.capability,group:'Decision '+String(r.number).padStart(2,'0')+' · '+data.groups.find(g=>g.id===r.group).label,snippet:r.plan.title,text:normalize([r.number,r.capability,...r.locked_bullets,...r.code_bullets,...r.proposal_bullets,r.difference,r.impact,r.plan.title,r.plan.action,data.groups.find(g=>g.id===r.group).objective,data.verdict_definitions[r.verdict].label].join(' '))}))
 ];
 for(const entry of corpus)entry.text+=' '+normalize(root.querySelector('[data-page="'+entry.key+'"]')?.textContent||'');
 function filterSearch(){
  const words=normalize(input.value).split(' ').filter(Boolean);let found=corpus.filter(r=>words.every(w=>r.text.includes(w)||normalize(r.title).includes(w)));
  if(!words.length)found=[corpus[0],corpus[1],...data.groups.map(g=>corpus.find(r=>r.key==='decision-'+g.rows[0]))];
  resultIndex=-1;root.getElementById('search-count').textContent=words.length?found.length+' results':'Suggested starting points';
  results.innerHTML=found.length?found.map(x=>'<button class="search-result" data-result="'+x.key+'" aria-selected="false"><span>'+escape(x.group)+'</span><strong>'+escape(x.title)+'</strong><p>'+escape(x.snippet)+'</p></button>').join(''):'<div class="search-empty"><strong>No matching topics</strong><p>Try another phrase or clear the search.</p></div>';
  root.getElementById('search-clear').disabled=!input.value;results.scrollTop=0;
 }
 function openSearch(trigger){if(dialog.open)return;searchFocus=trigger||root.activeElement;restoreFocus=true;filterSearch();host.classList.add('dialog-open');dialog.showModal();input.focus();}
 function closeSearch(){dialog.close();}
 input.addEventListener('input',filterSearch);
 input.addEventListener('keydown',event=>{
  const items=[...results.querySelectorAll('[data-result]')];
  if(['ArrowDown','ArrowUp'].includes(event.key)&&items.length){event.preventDefault();resultIndex=resultIndex<0?(event.key==='ArrowDown'?0:items.length-1):(resultIndex+(event.key==='ArrowDown'?1:-1)+items.length)%items.length;items.forEach((x,i)=>x.setAttribute('aria-selected',String(i===resultIndex)));items[resultIndex].scrollIntoView({block:'nearest',behavior:'instant'});}
  else if(event.key==='Enter'&&items.length){event.preventDefault();items[resultIndex>=0?resultIndex:0].click();}
 });
 root.getElementById('search-close').addEventListener('click',closeSearch);
 root.getElementById('search-clear').addEventListener('click',()=>{input.value='';filterSearch();input.focus();});
 dialog.addEventListener('close',()=>{host.classList.remove('dialog-open');if(restoreFocus){if(searchFocus?.isConnected)searchFocus.focus({preventScroll:true});else root.querySelector('[data-search-open]').focus({preventScroll:true});}});
 dialog.addEventListener('click',event=>{const b=dialog.getBoundingClientRect();if(event.target===dialog&&(event.clientX<b.left||event.clientX>b.right||event.clientY<b.top||event.clientY>b.bottom))closeSearch();});
 root.addEventListener('keydown',event=>{if(event.key==='Escape'&&dialog.open){event.preventDefault();closeSearch();return;}if((event.metaKey||event.ctrlKey)&&event.key.toLowerCase()==='k'){event.preventDefault();dialog.open?closeSearch():openSearch(root.activeElement);}},{signal});
 root.addEventListener('click',event=>{
  const control=event.target.closest('button,a');if(!control)return;
  if(control.hasAttribute('data-search-open')){event.preventDefault();openSearch(control);}
  else if(control.dataset.result){event.preventDefault();restoreFocus=false;closeSearch();navigate(control.dataset.result);root.getElementById('main').focus({preventScroll:true});}
  else if(control.hasAttribute('data-previous')||control.hasAttribute('data-next')){if(control.dataset.destination)navigate(control.dataset.destination);}
  else if(control.getAttribute('href')==='#main'){event.preventDefault();root.getElementById('main').focus({preventScroll:true});}
  else if(control.tagName==='A'&&control.getAttribute('href')?.startsWith('#')){event.preventDefault();navigate(control.getAttribute('href'));}
 },{signal});
 function copyArticle(){
  const row=records.get(Number(pageElement().dataset.id));
  if(!row){const copy=pageElement().cloneNode(true);copy.removeAttribute('id');copy.querySelectorAll('[id]').forEach(el=>el.removeAttribute('id'));copy.querySelectorAll('details').forEach(el=>el.open=true);copy.style.cssText='position:fixed;left:-10000px;top:0;width:620px';copy.setAttribute('aria-hidden','true');root.append(copy);const text=copy.innerText;copy.remove();return text;}
  const group=data.groups.find(g=>g.id===row.group),parts=[row.capability,'Business objective: '+group.objective,data.verdict_definitions[row.verdict].label,'Missing / different\n'+row.difference,'Business impact\n'+row.impact,'Exact plan / next action\n'+row.plan.title+'\n'+row.plan.action];
  for(const [label,values]of [['Locked approach',row.locked_bullets],['Current codebase',row.code_bullets],['Current proposal',row.proposal_bullets]])parts.push(label+'\n'+values.map(s=>'• '+s).join('\n'));
  parts.push('Exact original locked table\n'+row.source_record.locked_exact_cells.join('\n'),'Verdict meaning\n'+data.verdict_definitions[row.verdict].description);
  for(const refs of [row.source_record.code_evidence||[],row.source_record.proposal_capability_evidence||[]])for(const ref of refs)parts.push('https://github.com/moeintel/saqr/blob/'+data.remote_main+'/'+ref.path+(ref.line?'#L'+ref.line:''));
  parts.push('Complete recorded source wording\n'+row.source_record.locked_component+'\n'+row.source_record.current_code_presence+'\n'+row.source_record.current_proposal_presence);
  if(row.source_record.accepted_scope_evidence)parts.push(row.source_record.accepted_scope_evidence.exact_line);
  if(row.source_record.proposal_addendum_path)parts.push('https://github.com/moeintel/saqr/blob/'+data.remote_main+'/'+row.source_record.proposal_addendum_path);
  parts.push('Source rechecked 5 December 2026. Workflow/activation evidence remains dated 3 December.');return parts.join('\n\n');
 }
 root.getElementById('copy-page').addEventListener('click',async()=>{
  const copiedTopic=current,text=copyArticle(),state=root.getElementById('copy-state');
  try{
   if(navigator.clipboard?.writeText)await navigator.clipboard.writeText(text);
   else{const area=owner.createElement('textarea');area.value=text;area.style.cssText='position:fixed;left:-9999px';root.append(area);area.select();const ok=owner.execCommand('copy');area.remove();if(!ok)throw Error('Clipboard unavailable');}
   if(signal?.aborted||copiedTopic!==current)return;
   state.textContent='Article copied';root.getElementById('copy-page').textContent='Copied';
  }catch{if(signal?.aborted||copiedTopic!==current)return;state.textContent='Copy is unavailable here. Select the article text to copy it manually.';root.getElementById('copy-page').textContent='Copy unavailable';root.getElementById('copy-page').title=state.textContent;}
 });

 navigate(initialTopic,{history:false});
 return {select:topic=>navigate(topic,{history:false}),focus:()=>root.getElementById('main').focus({preventScroll:true}),closeSearch:()=>{if(dialog.open)dialog.close();}};
}

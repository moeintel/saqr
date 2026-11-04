import {mountPublication} from './layout.js';
const source=document.querySelector('#document-source');
const blocks=[...source.content.querySelectorAll('[data-edit-id]')];
const original=blocks.map(n=>n.innerHTML);
const key='saqr-editorial-preview-20261104-v1:'+document.body.dataset.document;
const select=document.querySelector('[data-blocks]'),text=document.querySelector('[data-text]'),status=document.querySelector('[data-edit-status]');
try{for(const entry of JSON.parse(localStorage.getItem(key)||'[]'))if(blocks[entry.index]&&typeof entry.text==='string')blocks[entry.index].textContent=entry.text;}catch{status.textContent='Browser saving is unavailable.';}
blocks.forEach((n,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`${i+1}. ${n.textContent.trim().slice(0,110)}`;select.append(o);});
const show=()=>{text.value=blocks[Number(select.value)].textContent;};show();select.addEventListener('change',show);
const changes=()=>blocks.flatMap((node,index)=>node.innerHTML===original[index]?[]:[{index,text:node.textContent}]);
document.querySelector('[data-edit]').addEventListener('click',e=>{const editor=document.querySelector('.editor');editor.hidden=!editor.hidden;e.currentTarget.setAttribute('aria-expanded',String(!editor.hidden));if(!editor.hidden)text.focus();});
document.querySelector('[data-apply]').addEventListener('click',async()=>{const n=blocks[Number(select.value)];if(n.textContent!==text.value)n.textContent=text.value;const result=await mountPublication();status.textContent=result.overflow.length?'Copy updated. The visible layout warning identifies pages needing adjustment; the full text is retained.':'Preview updated. All pages fit. Canonical source and running app are unchanged.';});
document.querySelector('[data-save]').addEventListener('click',()=>{try{localStorage.setItem(key,JSON.stringify(changes()));status.textContent='Draft saved in this browser only.';}catch{status.textContent='Browser saving is unavailable. Use Download edits.';}});
document.querySelector('[data-download]').addEventListener('click',()=>{const data=JSON.stringify({preview:'saqr-editorial-20261104',paper:document.body.dataset.document,changes:changes()},null,2);const url=URL.createObjectURL(new Blob([data],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=`saqr-${document.body.dataset.document}-editorial-edits.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);status.textContent='Preview edits downloaded as JSON.';});
document.querySelector('[data-reset]').addEventListener('click',async()=>{blocks.forEach((n,i)=>n.innerHTML=original[i]);try{localStorage.removeItem(key);}catch{}show();await mountPublication();status.textContent='Original preview copy restored.';});
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a){const target=document.getElementById(a.getAttribute('href').slice(1));if(target){e.preventDefault();target.scrollIntoView({block:'start',behavior:'instant'});}}});
await mountPublication();

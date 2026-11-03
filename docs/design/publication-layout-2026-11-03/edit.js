import {mountPublication} from './paginate.js';
const source=document.querySelector('#document-source');
const blocks=[...source.content.querySelectorAll('[data-edit-id]')];
const original=blocks.map(node=>node.innerHTML);
const key=`saqr-publication-layout-20261103-v1:${document.body.dataset.document}`;
const select=document.querySelector('[data-blocks]');
const text=document.querySelector('[data-text]');
const status=document.querySelector('[data-edit-status]');
const say=message=>{status.textContent=message;};
try {
  const saved=JSON.parse(localStorage.getItem(key)||'[]');
  for(const entry of saved)if(blocks[entry.index]&&typeof entry.text==='string')blocks[entry.index].textContent=entry.text;
} catch {say('Browser saving is unavailable.');}
blocks.forEach((node,index)=>{const option=document.createElement('option');option.value=index;option.textContent=`${index+1}. ${node.textContent.trim().slice(0,100)}`;select.append(option);});
const show=()=>{text.value=blocks[Number(select.value)].textContent;};
show();select.addEventListener('change',show);
document.querySelector('[data-edit]').addEventListener('click',event=>{
  const editor=document.querySelector('.editor');editor.hidden=!editor.hidden;
  event.currentTarget.setAttribute('aria-expanded',String(!editor.hidden));if(!editor.hidden)text.focus();
});
document.querySelector('[data-apply]').addEventListener('click',async()=>{
  const node=blocks[Number(select.value)];
  if(node.textContent!==text.value)node.textContent=text.value;
  await mountPublication();say('Preview repaginated. Canonical source and running app are unchanged.');
});
document.querySelector('[data-save]').addEventListener('click',()=>{
  try{localStorage.setItem(key,JSON.stringify(blocks.flatMap((node,index)=>node.innerHTML===original[index]?[]:[{index,text:node.textContent}])));say('Saved in this browser only.');}catch{say('Browser saving is unavailable.');}
});
document.querySelector('[data-reset]').addEventListener('click',async()=>{
  blocks.forEach((node,index)=>{node.innerHTML=original[index];});
  try{localStorage.removeItem(key);}catch{}
  show();await mountPublication();say('Supplied preview restored.');
});
document.addEventListener('click',event=>{
  const link=event.target.closest('a[href^="#"]');
  if(link){const target=document.getElementById(link.getAttribute('href').slice(1));if(target){event.preventDefault();target.scrollIntoView({block:'start'});}}
});
await mountPublication();

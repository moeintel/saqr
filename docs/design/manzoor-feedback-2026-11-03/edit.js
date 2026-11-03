const documentId=document.body.dataset.document;
const storageKey=`saqr-manzoor-feedback-20261103-v1:${documentId}:${document.body.dataset.draftRevision}`;
const edit=document.querySelector('[data-edit]');
const save=document.querySelector('[data-save]');
const reset=document.querySelector('[data-reset]');
const download=document.querySelector('[data-download]');
const status=document.querySelector('[data-edit-status]');
const nodes=[...document.querySelectorAll('[data-editable]')];
const original=nodes.map(node=>node.innerHTML);
const originalText=nodes.map(node=>node.textContent);
let editing=false,dirty=false;
function say(message){status.textContent=message;}
try{const saved=JSON.parse(localStorage.getItem(storageKey)||'null');if(saved?.version===2&&Array.isArray(saved.edits)){saved.edits.forEach(({index,text})=>{if(Number.isInteger(index)&&nodes[index]&&typeof text==='string')nodes[index].textContent=text;});say('Your browser-saved draft is loaded.');}}catch{say('Browser saving is unavailable. Download a copy.');}
function finish(){editing=false;document.body.classList.remove('editing');nodes.forEach(node=>node.removeAttribute('contenteditable'));edit.textContent='Edit text';edit.setAttribute('aria-pressed','false');}
edit?.addEventListener('click',()=>{if(editing){finish();say(dirty?'Edits are unsaved. Save or download a copy.':'Reading mode.');return;}editing=true;document.body.classList.add('editing');nodes.forEach(node=>{node.contentEditable='plaintext-only';});edit.textContent='Finish editing';edit.setAttribute('aria-pressed','true');say('Edit document text directly. Save when ready.');});
nodes.forEach(node=>node.addEventListener('input',()=>{dirty=true;say('Unsaved edits in this preview.');}));
save?.addEventListener('click',()=>{try{const edits=nodes.flatMap((node,index)=>node.textContent===originalText[index]?[]:[{index,text:node.textContent}]);localStorage.setItem(storageKey,JSON.stringify({version:2,edits}));dirty=false;finish();say('Saved in this browser. Master and app are unchanged.');}catch{say('Browser saving failed. Download an HTML copy.');}});
reset?.addEventListener('click',()=>{if(!window.confirm('Restore the supplied review draft? Your browser-saved edits for this document will be removed.'))return;nodes.forEach((node,index)=>{node.innerHTML=original[index];});try{localStorage.removeItem(storageKey);}catch{}dirty=false;finish();say('Original review draft restored.');});
download?.addEventListener('click',()=>{finish();const clone=document.documentElement.cloneNode(true);clone.querySelectorAll('[contenteditable]').forEach(node=>node.removeAttribute('contenteditable'));clone.querySelectorAll('a[href],img[src],script[src],link[href]').forEach(node=>{for(const attr of ['href','src'])if(node.hasAttribute(attr)){const value=node.getAttribute(attr);if(!value.startsWith('#'))node.setAttribute(attr,new URL(value,location.href).href);}});const script=clone.querySelector('script[src$="edit.js"]');script?.remove();clone.querySelectorAll('[data-edit],[data-save],[data-reset],[data-download]').forEach(node=>node.remove());clone.querySelector('[data-edit-status]')?.replaceChildren(document.createTextNode('Downloaded editable HTML; source preview controls omitted.'));const blob=new Blob(['<!doctype html>\n'+clone.outerHTML],{type:'text/html;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`saqr-${documentId}-review.html`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);say('HTML copy downloaded. Assets remain linked to this preview.');});
window.addEventListener('beforeunload',event=>{if(dirty){event.preventDefault();event.returnValue='';}});

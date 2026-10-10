// Optional definitions stay in the page; no dialog, navigation or data changes.
document.addEventListener('keydown',event=>{
  if(event.key==='Escape') event.target.closest?.('.mr-term-help')?.setAttribute('data-dismissed','');
});
for(const help of document.querySelectorAll('.mr-term-help')){
  help.addEventListener('pointerenter',()=>help.removeAttribute('data-dismissed'));
  help.addEventListener('focusin',()=>help.removeAttribute('data-dismissed'));
  help.querySelector('button').addEventListener('click',()=>help.removeAttribute('data-dismissed'));
}

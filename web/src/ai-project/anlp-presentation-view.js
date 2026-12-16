// Import only the reviewed markup. The standalone script stays in the offline download.
const file = new URL('./assets/anlp-presentation/Saqr_ANLP_Presentation.html', import.meta.url);
const expected = 'b2e587689c480b864f8fba18b180f37df4f203e8d2079e180a75f4df74a2cdf2';

export async function mountAnlpPresentation(host, {signal} = {}) {
  const response = await fetch(file, {signal});
  if (!response.ok) throw new Error('The ANLP presentation could not be opened.');
  const bytes = await response.arrayBuffer();
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
  if (Array.from(digest, b => b.toString(16).padStart(2,'0')).join('') !== expected)
    throw new Error('The ANLP presentation does not match the reviewed edition.');
  signal?.throwIfAborted();
  const source = new DOMParser().parseFromString(new TextDecoder().decode(bytes), 'text/html');
  const doc = host.ownerDocument;
  const view = doc.createElement('div');
  const root = view.attachShadow({mode:'open'});
  const style = doc.createElement('style');
  style.textContent = source.querySelector('style').textContent.replaceAll(':root',':host').replace(/\bbody\b/g,'.deck') + `
    :host{display:block;min-width:0;color-scheme:light}
    .deck{--head:0px;--foot:46px;font-size:16px;line-height:normal}
    .deck:focus{outline:none}
    .rehearse #presentation,.rehearse #report{--space:max(460px,calc(100dvh / var(--workspace-fit,1) - var(--workspace-header-height,110px) - var(--foot) - 44px));height:var(--space)}
    .rehearse #report{width:100%;overflow:auto;margin:0;padding:2px 3%}
    .rehearse #canvas{width:min(100%,max(calc(var(--space) * 1.02),calc((var(--space) - var(--note-space)) * 1.85)))}
    .deck.rehearse{--note-space:clamp(194px,24dvh,220px)}
    .rehearse footer{position:relative;inset:auto;padding:0 18px;gap:22px}
    footer a{font:inherit;color:var(--red);text-decoration:underline;text-underline-offset:3px}
    .mode #canvas{min-height:0}
    .mode #frame{width:min(100%,185dvh)}
    .mode #frame .slide{height:53.8cqw}
    #exit{position:fixed;right:10px;top:10px;padding:6px 10px;background:var(--paper);font-size:13px;opacity:0}
    #exit:hover,#exit:focus-visible{opacity:1}
  `;
  const deck = doc.createElement('div');
  deck.className = 'deck rehearse';
  deck.tabIndex = -1;
  const take = id => doc.importNode(source.getElementById(id), true);
  const stage = take('presentation'), report = take('report');
  for (const panel of [stage, report]) {
    panel.removeAttribute('aria-labelledby');
    panel.removeAttribute('role');
  }
  const bar = stage.querySelector('footer');
  const makeButton = (id, text) => {
    const button = doc.createElement('button');
    button.type = 'button'; button.id = id; button.textContent = text;
    return button;
  };
  const toggle = makeButton('paper','Final report'), exit = makeButton('exit','Exit · Esc');
  const download = doc.createElement('a');
  download.href = file.href; download.download = 'Saqr_ANLP_Presentation.html';
  download.textContent = 'Download offline';
  const byId = id => stage.querySelector('#'+id);
  const notes = byId('notes'), note = byId('note'), present = byId('focus');
  const prev = byId('prev'), next = byId('next'), progress = byId('progress');
  const canvas = byId('canvas'), slides = [...stage.querySelectorAll('.slide')];
  bar.insertBefore(toggle,prev); bar.insertBefore(download,prev);
  deck.append(stage,report,bar,exit);
  root.append(style,deck);

  // Each demonstration has one intermediate question before its saved result.
  const demos = new Map();
  function demo(name,selector,question) {
    const slide = stage.querySelector('[data-demo="'+name+'"]');
    const cell = slide.querySelector(selector), line = slide.querySelector('.line');
    demos.set(slide,{cell, line, question, answer:line.textContent, result:[...cell.childNodes]});
  }
  demo('mover','.offer>div:last-child .display','The first three were listed for office furniture. What if the model could check every supplier?');
  demo('fee','tbody tr:last-child td:last-child','For a Visa payment, the supplier now waives the fee. What changed in the draft?');
  let index = 0, revealed = false, narrative = true, paper = false, current;
  const screen = doc.createElement('dialog');
  screen.setAttribute('aria-label','ANLP Presentation');
  screen.style.cssText = 'position:fixed;inset:0;margin:0;border:0;padding:0;width:100vw;height:100dvh;max-width:none;max-height:none;overflow:hidden';
  function render() {
    stage.hidden = paper; report.hidden = !paper;
    toggle.textContent = paper ? 'Back to slides' : 'Final report';
    for (const el of [prev,next,note,present,progress,bar.querySelector('.rule')]) el.hidden = paper;
    const slide = slides[index], step = demos.get(slide);
    if ((slide!==current || !narrative) && notes.contains(root.activeElement)) deck.focus({preventScroll:true});
    if (slide !== current) {
      current = slide;
      slides.forEach(item => {item.hidden = item !== slide;});
      notes.replaceChildren(slide.querySelector('template').content.cloneNode(true));
      notes.scrollTop = 0;
    }
    if (step) {
      step.cell.replaceChildren(...(revealed ? step.result : ['?']));
      step.line.textContent = revealed ? step.answer : step.question;
    }
    const pending = step && !revealed;
    exit.hidden = !screen.open;
    notes.hidden = screen.open || !narrative;
    note.setAttribute('aria-pressed',String(narrative));
    note.title = (narrative?'Hide':'Show')+' narrative and questions (N)';
    if ((root.activeElement===prev && index===0)||(root.activeElement===next && index===slides.length-1))
      deck.focus({preventScroll:true});
    prev.disabled = index===0; next.disabled = index===slides.length-1;
    next.title = pending?'Show result':'Next slide';
    next.setAttribute('aria-label',next.title);
    progress.textContent = String(index+1).padStart(2,'0')+' / '+slides.length;
    const heading = [...slide.querySelector('h1,h2').childNodes].map(node=>node.textContent).join(' ').trim();
    progress.setAttribute('aria-label','Slide '+(index+1)+' of '+slides.length+'. '+heading);
    bar.querySelector('.rule').style.width = ((index+1-(pending?0.5:0))*100/slides.length)+'%';
  }
  function go(dir) {
    if (demos.has(slides[index]) && revealed===(dir<0)) revealed=!revealed;
    else if (slides[index+dir]) {index+=dir; revealed=dir<0 && demos.has(slides[index]);}
    else return;
    render();
  }
  function full(open) {
    if (screen.open===open) return;
    if (open) {
      doc.body.append(screen); screen.append(view); screen.showModal();
    } else {
      screen.close(); host.append(view); screen.remove();
    }
    deck.className = open?'deck mode':'deck rehearse';
    render();
    deck.focus({preventScroll:true});
  }
  function showReport(on) {
    paper=on; render();
    if (on) {
      report.tabIndex=0; report.scrollTop=0;
      report.focus({preventScroll:true});
    } else deck.focus({preventScroll:true});
  }
  toggle.onclick=()=>showReport(!paper);
  present.onclick=()=>full(true);
  exit.onclick=()=>full(false);
  screen.oncancel=event=>{event.preventDefault();full(false);};
  prev.onclick=()=>go(-1); next.onclick=()=>go(1);
  note.onclick=()=>{narrative=!narrative;render();};
  notes.addEventListener('toggle',event=>{
    if (event.target.tagName!=='DETAILS'||!event.target.isConnected) return;
    notes.scrollTop=event.target.open?event.target.getBoundingClientRect().top-notes.getBoundingClientRect().top+notes.scrollTop-4:0;
  },true);
  canvas.onclick=event=>{
    if (!screen.open) deck.focus({preventScroll:true});
    else if (!doc.getSelection()?.toString()) go(event.clientX<innerWidth/4?-1:1);
  };
  deck.onkeydown=event=>{
    if (event.altKey||event.metaKey||event.ctrlKey||event.repeat) return;
    const key=event.key.toLowerCase();
    if (key==='escape' && screen.open) full(false);
    else if (paper) {if(key!=='escape') return;showReport(false);}
    else if (key==='p') full(!screen.open);
    else if (!screen.open && (key==='n'||(key==='escape'&&narrative))) note.click();
    else if (key==='home'||key==='end') {index=key==='home'?0:slides.length-1;revealed=false;render();}
    else if (['arrowleft','pageup'].includes(key)) go(-1);
    else if (['arrowright','pagedown'].includes(key)||(key===' '&&event.target===deck)) go(1);
    else return;
    event.preventDefault();
  };
  render();
  host.replaceChildren(view);
  return {
    select(){}, focus(){deck.focus({preventScroll:true});},
    setActive(active){if (!active && screen.open) full(false);},
    destroy(){if (screen.open) full(false);view.remove();screen.remove();}
  };
}

import {mountAnlpFinalReport} from './anlp-final-report-view.js';

// Import only the reviewed markup. The standalone script stays in the offline download.
const file = new URL('./assets/anlp-presentation/Saqr_ANLP_Presentation.html', import.meta.url);
const expected = 'ccaaad5e42fa0f0db6c108102ca58c7e00e22e6654795c8f14a287026b6b578b';

// Build the question index from the same templates used by the offline deck.
function mountQuestions(panel, slides) {
  const doc = panel.ownerDocument;
  panel.innerHTML = `
    <div class="anlp-tools">
      <input type="search" autocomplete="off" aria-label="Search questions and answers" placeholder="Search questions and answers">
      <span role="status"></span><button type="button">Expand all</button>
    </div>
    <div class="anlp-groups"></div>`;
  const field = panel.querySelector('input'), status = panel.querySelector('[role=status]');
  const expand = panel.querySelector('button'), list = panel.querySelector('.anlp-groups');
  const groups = slides.map((slide, index) => {
    const template = slide.querySelector('template').content;
    const section = doc.createElement('section');
    section.innerHTML = '<header><span></span><h2></h2></header><div></div>';
    section.querySelector('span').textContent = 'Slide '+String(index+1).padStart(2,'0');
    const topic = template.querySelector('.cue span').textContent;
    section.querySelector('h2').textContent = topic;
    const items = [...template.querySelectorAll('.faq h3')].map(question => {
      const row = doc.createElement('details'), summary = doc.createElement('summary');
      summary.textContent = question.textContent;
      row.append(summary, question.nextElementSibling.cloneNode(true));
      section.lastElementChild.append(row);
      return {row, text:[index+1,topic,summary.textContent,row.lastElementChild.textContent].join(' ').toLowerCase()};
    });
    list.append(section);
    return {section,items};
  });
  const rows = groups.flatMap(group=>group.items.map(item=>item.row));
  function update() {
    const visible = rows.filter(row=>!row.hidden);
    status.textContent = visible.length ? visible.length+' of '+rows.length : 'No matching questions';
    expand.disabled = !visible.length;
    expand.textContent = visible.length && visible.every(row=>row.open) ? 'Collapse all' : 'Expand all';
  }
  field.oninput = () => {
    const words = field.value.toLowerCase().trim().split(/\s+/);
    for (const {section,items} of groups) {
      for (const {row,text} of items) row.hidden = !words.every(word=>text.includes(word));
      section.hidden = items.every(item=>item.row.hidden);
    }
    panel.scrollTop = 0;
    update();
  };
  expand.onclick = () => {
    const open = rows.some(row=>!row.hidden && !row.open);
    for (const row of rows) if (!row.hidden) row.open = open;
    update();
  };
  list.addEventListener('toggle',update,true);
  update();
  return rows.length;
}


export async function mountAnlpPresentation(host, {signal,section='report',onNavigate=()=>{}} = {}) {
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
    .rehearse #presentation{--space:calc(var(--anlp-room) - var(--foot));height:var(--space)}
    .rehearse #canvas{width:min(100%,max(calc(var(--space) * 1.02),calc((var(--space) - var(--note-space)) * 1.85)))}
    .deck.rehearse{--note-space:clamp(158px,22dvh,204px)}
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
  const stage = doc.importNode(source.getElementById('presentation'),true);
  stage.removeAttribute('aria-labelledby');
  stage.removeAttribute('role');
  stage.hidden = false;
  const bar = stage.querySelector('footer');
  const makeButton = (id, text) => {
    const button = doc.createElement('button');
    button.type = 'button'; button.id = id; button.textContent = text;
    return button;
  };
  const exit = makeButton('exit','Exit · Esc');
  const download = doc.createElement('a');
  download.href = file.href; download.download = 'Saqr_ANLP_Presentation.html';
  download.textContent = 'Download offline';
  const byId = id => stage.querySelector('#'+id);
  const notes = byId('notes'), note = byId('note'), present = byId('focus');
  const prev = byId('prev'), next = byId('next'), progress = byId('progress');
  const canvas = byId('canvas'), slides = [...stage.querySelectorAll('.slide')];
  notes.setAttribute('aria-label','Narrative and takeaway');
  bar.insertBefore(download,prev);
  deck.append(stage,bar,exit);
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
  let index = 0, revealed = false, narrative = true, current;
  const screen = doc.createElement('dialog');
  screen.setAttribute('aria-label','ANLP Presentation');
  screen.style.cssText = 'position:fixed;inset:0;margin:0;border:0;padding:0;width:100vw;height:100dvh;max-width:none;max-height:none;overflow:hidden';
  function render() {
    const slide = slides[index], step = demos.get(slide);
    if ((slide!==current || !narrative) && notes.contains(root.activeElement)) deck.focus({preventScroll:true});
    if (slide !== current) {
      current = slide;
      slides.forEach(item => {item.hidden = item !== slide;});
      const narrativeCopy = slide.querySelector('template').content.cloneNode(true);
      narrativeCopy.querySelector('details').remove();
      notes.replaceChildren(narrativeCopy);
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
    note.title = (narrative?'Hide':'Show')+' narrative (N)';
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
      screen.close(); slidesPanel.append(view); screen.remove();
    }
    deck.className = open?'deck mode':'deck rehearse';
    render();
    deck.focus({preventScroll:true});
  }
  present.onclick=()=>full(true);
  exit.onclick=()=>full(false);
  screen.oncancel=event=>{event.preventDefault();full(false);};
  prev.onclick=()=>go(-1); next.onclick=()=>go(1);
  note.onclick=()=>{narrative=!narrative;render();};
  canvas.onclick=event=>{
    if (!screen.open) deck.focus({preventScroll:true});
    else if (!doc.getSelection()?.toString()) go(event.clientX<innerWidth/4?-1:1);
  };
  deck.onkeydown=event=>{
    if (event.altKey||event.metaKey||event.ctrlKey||event.repeat) return;
    const key=event.key.toLowerCase();
    if (key==='escape' && screen.open) full(false);
    else if (key==='p') full(!screen.open);
    else if (!screen.open && (key==='n'||(key==='escape'&&narrative))) note.click();
    else if (key==='home'||key==='end') {index=key==='home'?0:slides.length-1;revealed=false;render();}
    else if (['arrowleft','pageup'].includes(key)) go(-1);
    else if (['arrowright','pagedown'].includes(key)||(key===' '&&event.target===deck)) go(1);
    else return;
    event.preventDefault();
  };
  const pane = doc.createElement('div');
  pane.className = 'anlp-reader';
  pane.innerHTML = `
    <div class="anlp-bar">
      <div role="tablist" aria-label="ANLP Presentation sections">
        <button type="button" role="tab" id="anlp-tab-report" aria-controls="anlp-report">ANLP Submission</button>
        <button type="button" role="tab" id="anlp-tab-slides" aria-controls="anlp-slides">Presentation</button>
        <button type="button" role="tab" id="anlp-tab-questions" aria-controls="anlp-questions">Questions <span></span></button>
      </div>
      <div class="anlp-actions"><button type="button">Original guide</button><a download="Saqr_ANLP_Submission.pdf">Download PDF · 7 pages</a></div>
    </div>
    <div id="anlp-report" role="tabpanel" aria-labelledby="anlp-tab-report" tabindex="0" hidden><div data-project-anlp-final-report></div></div>
    <div id="anlp-slides" role="tabpanel" aria-labelledby="anlp-tab-slides" hidden></div>
    <div id="anlp-questions" role="tabpanel" aria-labelledby="anlp-tab-questions" hidden></div>`;
  const tabs = [...pane.querySelectorAll('[role=tab]')];
  const slidesPanel = pane.querySelector('#anlp-slides'), reportPanel = pane.querySelector('#anlp-report');
  const actions = pane.querySelector('.anlp-actions'), guide = actions.querySelector('button');
  const submission = source.getElementById('original');
  const architecture = source.querySelector('#report figure:last-of-type img');
  actions.querySelector('a').href = 'data:application/pdf;base64,'+submission.textContent.trim();
  pane.querySelector('#anlp-tab-questions span').textContent = mountQuestions(pane.querySelector('#anlp-questions'),slides);
  slidesPanel.append(view);

  let active, reader, loading = false, destroyed = false;
  const reportHost = reportPanel.firstElementChild;
  async function openReport() {
    if (reader || loading || destroyed) return;
    loading = true;
    reportHost.textContent = 'Opening the submission…';
    try {
      const result = await mountAnlpFinalReport(reportHost,{signal,architecture});
      if (destroyed) { result.destroy(); return; }
      reader = result;
      reader.select(active);
    } catch (error) {
      if (destroyed || signal?.aborted) return;
      const retry = makeButton('anlp-retry','Retry');
      retry.onclick = openReport;
      reportHost.replaceChildren(error.message+' ',retry);
    } finally { loading = false; }
  }
  function select(value) {
    if (destroyed) return;
    const section = ['slides','questions','guide'].includes(value) ? value : 'report';
    const panel = section==='guide'?'report':section;
    if (panel!=='slides' && screen.open) full(false);
    if (section!==active && panel==='report') reportPanel.scrollTop = 0;
    const focusTab = tabs.includes(doc.activeElement);
    active = section;
    for (const tab of tabs) {
      const id = tab.getAttribute('aria-controls');
      const selected = id==='anlp-'+panel;
      tab.setAttribute('aria-selected',String(selected));
      tab.tabIndex = selected?0:-1;
      pane.querySelector('#'+id).hidden = !selected;
    }
    if (focusTab) pane.querySelector('[aria-selected=true]').focus({preventScroll:true});
    actions.hidden = panel!=='report';
    guide.textContent = section==='guide'?'Back to submission':'Original guide';
    if (panel==='report') {
      if (reader) reader.select(section);
      else openReport();
    }
  }
  function navigate(section) {
    select(section);
    onNavigate(active);
  }
  guide.onclick = () => navigate(active==='guide'?'report':'guide');
  tabs.forEach((tab,i)=>{
    tab.onclick = () => {
      navigate(tab.getAttribute('aria-controls').slice(5));
      if (active==='slides') deck.focus({preventScroll:true});
    };
    tab.onkeydown = event=>{
      const next = {ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[event.key];
      if (!Number.isInteger(next)) return;
      event.preventDefault();
      navigate(tabs[next].getAttribute('aria-controls').slice(5));
    };
  });
  render();
  host.replaceChildren(pane);
  select(section);
  return {
    select,
    focus(){(active==='slides'?deck:pane.querySelector('[aria-selected=true]')).focus({preventScroll:true});},
    setActive(shown){if (!shown && screen.open) full(false);},
    destroy(){destroyed=true;if (screen.open) full(false);reader?.destroy();pane.remove();screen.remove();}
  };
}

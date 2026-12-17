import {courseEvidence, courseSources} from './course-map-evidence.js';

export function courseMapAssetUrl(value,origin) {
  const url=new URL(value,origin+'/course-map.html');
  if(url.origin!==origin||!['http:','https:'].includes(url.protocol))throw new Error('The course map requested an unsupported local asset.');
  if(url.pathname==='/docs/reviews/2026-10-22-combined-course-plan/assets/course-topic-icons-v1.png')return new URL('./assets/course-map/topic-icons.png',import.meta.url).href;
  return url.href;
}
export function courseMapRoute(anchor='',course='') {
  return '#'+new URLSearchParams({view:'projects',project:'course-map',...(['nlp','production'].includes(course)?{course}:{}),...(anchor?{anchor}:{})});
}
export function validateCourseMapRows(expected,actual) {
  if(!Array.isArray(expected)||!expected.length||new Set(expected).size!==expected.length||!Array.isArray(actual)||expected.length!==actual.length||expected.some((id,index)=>typeof id!=='string'||id!==actual[index]))throw new Error('The original course map does not match its current source record.');
}
export function courseTopicNavigation(ids,current) {
  const index=ids.indexOf(current);
  return index<0?null:{index,previous:ids[index-1]??null,next:ids[index+1]??null};
}
// Keep the published assessment intact. Swap only the reading copy and its
// evidence caption, so resizing, topic links and the original scores survive.
const reviewLabels = {
  app: ['In Saqr today', 'local', 'My next step'],
  class: ['In Saqr today', 'class', 'My next class test'],
  later: ['In Saqr today', 'later', 'Before I use it'],
  plan: ['In Saqr today', 'planned', 'My next step'],
};
const experimentTopics = new Set(['N02.01','N02.02','N02.04','N02.05','N05.03','N07.01',
  'N07.02','N07.03','N07.05','N12.01','N12.02','N14.01','03.05']);

export function courseApplicationSections(id) {
  const copy = courseEvidence[id];
  const [position, , nextStep] = reviewLabels[copy.kind];
  const evidence = experimentTopics.has(id) ? 'What the experiment showed' :
    copy.kind === 'class' || copy.kind === 'later' ? 'What I know so far' : 'What I checked';
  const boundary = copy.keepRule;
  return [
    {title: position, lead: 'now', icon: 'M4 5h16v14H4zM4 10h16M10 10v9',
      lines: [['now', copy.now]]},
    {title: evidence, lead: 'gain', summary: 'Checks and limits',
      icon: 'M6 5H4v16h16V5h-2M8 3h8v4H8zM8 13l3 3 5-5', lines: [
      ['gap', copy.checked],
      ['gain', copy.learned, 'What I learned'],
      ['cost', copy.gap, 'Still to prove'],
    ]},
    {title: nextStep, lead: 'action', summary: 'How I’ll know',
      icon: 'M4 12h15m-6-6 6 6-6 6', lines: [
      ['action', copy.action],
      ['done', copy.done, 'Done when'],
    ]},
    {title: 'What I left out', lead: 'leave', summary: 'Why I left it out',
      icon: 'M4 5h16v14H4zM8 12h8', lines: [
      ['leave', copy.leave],
      ['why', copy.why, 'Why'],
      ['revisit', copy.revisit, boundary ? 'Rule to keep' : 'When to reconsider'],
    ]},
  ];
}

function cardIcon(d) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(svg.namespaceURI, 'path');
  path.setAttribute('d', d);
  svg.append(path);
  return svg;
}

function updateReading(row, note, copy) {
  const id = row.dataset.concept;
  const make = (tag, text, className) => {
    const node = document.createElement(tag);
    node.textContent = text;
    if (className) node.className = className;
    return node;
  };
  row.dataset.buildStatus = reviewLabels[copy.kind][1];
  if (copy.kind === 'app') row.dataset.choice = 'use';
  const questions = make('ul', '', 'course-points');
  copy.questions.forEach((question, i) => {
    const nlp = row.dataset.course === 'nlp' && i === 0;
    const item = make('li', '', 'course-point professor-row-' + (nlp ? 'artem' : 'manzoor'));
    item.append(make('strong', nlp ? 'Applied NLP' : 'AI in Production',
      'scan-term professor-' + (nlp ? 'artem' : 'manzoor')), ' · ' + question);
    questions.append(item);
  });
  row.querySelector('[data-field="connection"]').replaceChildren(questions);
  const plan = row.querySelector('.topic-experience');
  plan.classList.add('course-steps');
  const sections = courseApplicationSections(id).map(({title, icon, lead, summary, lines}) => {
    const section = document.createElement('section');
    const heading = make('h4', title);
    heading.prepend(cardIcon(icon));
    if (lead === 'action') heading.dataset.field = 'choice';
    const body = make('div', '', 'card-copy');
    const details = document.createElement('details');
    if (summary) {
      const toggle = document.createElement('summary');
      toggle.append(make('span', summary), make('span', 'Hide details'), cardIcon('M6 9l6 6 6-6'));
      details.append(toggle);
    }
    for (const [field, text, label] of lines) {
      const paragraph = document.createElement('p');
      if (label) paragraph.append(make('strong', label), ' ');
      const value = make('span', text);
      value.dataset.field = field;
      paragraph.append(value);
      (field === lead ? body : details).append(paragraph);
    }
    if (summary) body.append(details);
    section.append(heading, body);
    return section;
  });
  plan.replaceChildren(...sections);

  const source = courseSources[copy.source];
  const evidence = note.querySelector('.build-evidence');
  const link = make('a', source.title);
  link.href = source.href;
  link.target = '_blank';
  link.rel = 'noopener';
  const citation = make('p', '', 'course-evidence-source');
  citation.append(link, ' · ' + source.context);
  evidence.querySelector('h4').textContent = 'Original references · 24 October 2026';
  evidence.prepend(make('h4','Evidence review · 17 December 2026'), citation);
}

function prepareEditions(rows, notes) {
  const byId = new Map(notes.map(note => [note.dataset.noteFor, note]));
  validateCourseMapRows(Object.keys(courseEvidence), rows.map(row => row.dataset.concept));
  const editions = rows.map(row => {
    const id = row.dataset.concept;
    const note = byId.get(id);
    if (!note) throw new Error('Missing course evidence for '+id);
    const reviewed = row.cloneNode(true);
    const updatedNote = note.cloneNode(true);
    updateReading(reviewed, updatedNote, courseEvidence[id]);
    const changes = ['.course-focus', '.topic-experience'].map(key =>
      [row.querySelector(key), reviewed.querySelector(key)]);
    changes.push([note.querySelector('.build-evidence'), updatedNote.querySelector('.build-evidence')]);
    const original = {buildStatus:row.dataset.buildStatus, choice:row.dataset.choice};
    const current = {buildStatus:reviewed.dataset.buildStatus, choice:reviewed.dataset.choice};
    return useReview => {
      Object.assign(row.dataset, useReview ? current : original);
      for (const [before,after] of changes) {
        if (useReview) before.replaceWith(after);
        else after.replaceWith(before);
      }
    };
  });
  return useReview => editions.forEach(change => change(useReview));
}

export async function mountOriginalCourseMap(host,source,expectedIds,sourceCss) {
  const original=new DOMParser().parseFromString(source,'text/html');
  validateCourseMapRows(expectedIds,[...original.querySelectorAll('.topic-row[data-concept]')].map(row=>row.dataset.concept));
  if(!original.querySelector('#course-map table'))throw new Error('The original course map is incomplete.');
  if(typeof sourceCss!=='string'||!sourceCss.trim())throw new Error('The original course map stylesheet is missing.');
  // Only document-root selectors are retargeted. All original table rules stay exact.
  const css=sourceCss.replaceAll(':root',':host').replace(/\bhtml(?=\s*[{,])/g,':host').replace(/\bbody(?=\s*[{,])/g,'#course-surface');
  const root=host.shadowRoot||host.attachShadow({mode:'open'});
  const style=document.createElement('style');
  style.textContent=css+`
/* One app-sized hierarchy, including the original stylesheet's local overrides. */
:host{--body-size:var(--project-support-size,11px);--cell-heading-size:var(--project-label-size,12px);--subheading-size:var(--project-support-size,11px)}
#course-map :is(.topic-row,.topic-subrow)>:is(.current-cell,.recommend-cell,.value-cell){--body-size:var(--project-support-size,11px)}
#course-map :is(thead th,.cell-lead,.week-topic){font-size:var(--cell-heading-size)}
#course-map :is(.status-prefix,.label-gap,.decision-title,.band-heading,.omission-heading,.cell-label,.label-done,.tradeoff-pro,.tradeoff-con){font-size:var(--subheading-size)}
#course-map .excluded-concept{font-size:var(--body-size)}
/* Keep the original assessment in one reading column at every width. */
#course-map .topic-experience{grid-template-columns:minmax(0,1fr)}
#course-map .topic-experience>section,
#course-map .addition-decision :is(.tradeoff-notes,.pros-cons,.plan-completion,[data-field="done"],[data-field="done"]>.sub-bullets){
  grid-column:1 / -1;display:grid;grid-template-columns:subgrid;row-gap:7px;align-items:start;
}
#course-map .application-decision>.pending-block{margin-top:0}
#course-map .addition-decision,#course-map .omission-decision{
  padding:0 0 0 7px;border:0;border-left:2px solid var(--action);
}
#course-map .addition-decision{container-type:normal}
#course-map .addition-decision:has(.action-class){border-color:var(--class)}
#course-map .addition-decision:has(.action-later){border-color:var(--pending)}
#course-map .addition-decision>.action-group{grid-column:1 / -1;padding:0;border:0;color:var(--navy)}
#course-map .action-group>.decision-title,#course-map .omission-heading{margin-bottom:3px}
#course-map .addition-decision>.cell-notes{margin:0}
#course-map .addition-decision .pros-cons{background:none;border:0;column-gap:normal}
#course-map .addition-decision .pros-cons>li{padding:0;border:0}
#course-map .addition-decision :is(.tradeoff-pro,.tradeoff-con){display:block;margin:0 0 3px}
#course-map .plan-completion>.band-heading{grid-column:1 / -1;color:var(--navy);margin:0}
#course-map .addition-decision :is(.plan-completion,[data-field="done"]>.sub-bullets){row-gap:3px}
#course-map .plan-completion .sub-bullets>li{grid-column:1 / -1;margin:0}
#course-map .omission-decision>.exclusion-body{grid-column:1 / -1}
#course-map .omission-decision>.cell-notes{min-width:0;margin:0;padding:0;border:0}
#course-map .omission-decision .band-heading{color:var(--navy)}
#course-map .omission-decision [data-field="why"] li{display:inline}
/* December only. The workspace scales these cards along with the 1,040 px canvas. */
/* Match the concept heading baseline, including the card border and title padding. */
#course-map .topic-row>.recommend-cell:has(.course-steps){padding-top:6px}
@media(max-width:1100px){#course-map .topic-row>.recommend-cell:has(.course-steps){padding-top:4px}}
#course-map .course-steps{
  display:block;font-size:var(--body-size);line-height:1.45;overflow-wrap:anywhere;
}
#course-map .course-steps>section{
  --stripe:var(--works);--wash:#ecf3ea;--tint:#146442;
  display:block;margin:0;padding:0;background:#fffdf9;border:1px solid var(--rule);
  border-left:3px solid var(--stripe);border-radius:3px;
}
#course-map .course-steps>section+section{margin-top:8px}
#course-map .course-steps>section:nth-child(2){--stripe:var(--pending);--wash:#faf0dc;--tint:#855008}
#course-map .course-steps>section:nth-child(3){--stripe:var(--class);--wash:#e9f0f6;--tint:#195780}
#course-map .course-steps>section:nth-child(4){--stripe:var(--action);--wash:#f7ebee;--tint:#812d45}
#course-map .course-steps h4{
  display:flex;align-items:center;gap:6px;margin:0;padding:5px 9px;
  color:var(--tint);background:var(--wash);font-size:var(--cell-heading-size);line-height:var(--heading-line);font-weight:750;letter-spacing:-.02em;
}
#course-map .course-steps svg{
  width:1.2em;height:1.2em;flex:none;fill:none;stroke:currentColor;stroke-width:1.65;
  stroke-linecap:round;stroke-linejoin:round;
}
#course-map .course-steps .card-copy{padding:7px 9px 8px}
#course-map .course-steps p{margin:0;font:inherit;color:inherit;text-wrap:pretty}
#course-map .course-steps .card-copy>p:has([data-field="gain"]){color:var(--navy);font-weight:570}
#course-map .course-steps .card-copy>p>strong{
  display:block;font:550 .91em/1.4 ui-monospace,monospace;text-transform:uppercase;
  letter-spacing:.055em;color:var(--gold);margin-bottom:3px;
}
#course-map .course-steps summary{
  display:flex;align-items:center;gap:6px;width:fit-content;max-width:100%;margin-top:6px;
  color:var(--tint);font-size:inherit;line-height:1.45;font-weight:620;cursor:pointer;list-style:none;
}
#course-map .course-steps summary::-webkit-details-marker{display:none}
#course-map .course-steps summary:hover{text-decoration:underline;text-underline-offset:3px}
#course-map .course-steps summary:focus-visible{outline:2px solid var(--burgundy);outline-offset:3px}
#course-map .course-steps details:not([open]) summary span:last-of-type,
#course-map .course-steps details[open] summary span:first-of-type{display:none}
#course-map .course-steps details[open] svg{transform:rotate(180deg)}
#course-map .course-steps details p{margin-top:6px}
#course-map .course-steps summary+p{border-top:1px solid #e5e4dd;padding-top:6px}
#course-map .course-steps details strong{color:var(--tint);font-size:inherit;font-weight:660;margin-right:4px}
#course-map .week-label>a>span{font-size:var(--subheading-size)}
#course-map .week-label>a>strong{font-size:calc(var(--cell-heading-size) * 2)}
#course-map .concept-heading>.topic-icon{margin:6px 0 0}
:host{display:block;min-width:0}:host(.resizing-columns),:host(.resizing-columns) *{cursor:col-resize!important;user-select:none!important}[hidden]{display:none!important}header{position:static!important}.reading-nav{top:var(--course-top,0px)}thead th{top:calc(var(--course-top,0px) + var(--sticky-stack))}.week-label{top:calc(var(--course-top,0px) + var(--sticky-stack) + var(--head-height) + 16px)}[id]{scroll-margin-top:calc(var(--course-top,0px) + var(--sticky-stack) + var(--head-height) + 16px)}.topic-row[data-current-anchor]>td{box-shadow:inset 0 2px var(--burgundy)}
.course-map-records{margin-top:16px}.coverage-summary>header{padding-inline:0}
#course-surface,.reading-nav{background:var(--project-course-paper,var(--cream))}
.reading-nav{padding:8px var(--project-course-gutter,24px)}
:host([data-course-paper]) #course-map{padding-inline:var(--project-course-gutter)}
:host([data-course-paper]) #course-map table{min-width:0}
.course-topic-navigation{display:flex;align-items:center;gap:10px;max-width:var(--project-course-topic-width,720px);color:var(--navy);font-size:var(--body-size)}
.course-map-records-example{max-width:72ch;line-height:1.5;padding:8px 0;border-block:1px solid var(--rule)}
.course-topic-navigation label{font-size:10px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.course-topic-navigation select{flex:1;min-width:0;height:34px;padding:5px 10px;border:1px solid var(--rule);border-radius:3px;background:var(--ivory);color:var(--navy);font:inherit;cursor:pointer}
.course-topic-controls{display:flex;align-items:center;gap:2px;padding:2px;border:1px solid var(--rule);border-radius:3px;background:var(--ivory)}
.course-topic-navigation button{display:grid;place-items:center;width:28px;height:28px;padding:0;border:0;border-radius:2px;background:transparent;color:var(--burgundy);font:16px/1 SaqrCourse,Arial,sans-serif;cursor:pointer}
.course-topic-navigation button:hover:not(:disabled){background:var(--cream)}
.course-topic-navigation button:disabled{color:var(--muted);opacity:.35;cursor:default}.course-topic-navigation :is(button,select):focus-visible{outline:2px solid var(--burgundy);outline-offset:2px}.course-topic-position{min-width:58px;text-align:center;font:10px/1.4 SFMono-Regular,Menlo,monospace;white-space:nowrap}
@media(min-width:961px){#course-map table{min-width:min(800px,100%)}}
.course-topic-navigation select.course-edition{flex:0 0 auto;width:auto}
#course-surface[data-edition="review"] .coverage-badge::before{content:"24 Oct";font:500 9px/1.15 ui-monospace,monospace;margin-right:4px;color:var(--muted)}
#course-surface[data-edition="review"] .concept-footer{flex-wrap:wrap}
#course-surface[data-edition="review"] .course-evidence-source{margin:3px 0 10px}
#course-surface[data-edition="review"] .course-evidence-source a{font-weight:650}
@media(max-width:600px){.course-topic-navigation{flex-wrap:wrap}.course-topic-navigation select{flex-basis:70%}}`;
  const surface=document.createElement('div');surface.id='course-surface';
  surface.append(...[...original.body.childNodes].map(node=>document.importNode(node,true)));
  // The native reader owns navigation and column sizing; source scripts stay inert.
  surface.querySelectorAll('script').forEach(node=>node.remove());
  for(const concept of surface.querySelectorAll('.concept-body')){
    const title=concept.querySelector('[data-field="course-title"]'),icon=concept.querySelector('.topic-icon');
    if(title&&icon)title.after(icon);
  }
  for(const node of surface.querySelectorAll('[src],image[href]')){
    const attr=node.hasAttribute('src')?'src':'href';node.setAttribute(attr,courseMapAssetUrl(node.getAttribute(attr),location.origin));
  }
  for(const link of surface.querySelectorAll('a[href]')){
    const href=link.getAttribute('href');
    if(href.startsWith('#')){link.dataset.courseAnchor=href.slice(1);link.href=courseMapRoute(href.slice(1));}
    else{const url=new URL(href,location.origin+'/course-map.html');if(!['http:','https:'].includes(url.protocol)){link.removeAttribute('href');continue;}link.href=url.href;link.target='_blank';link.rel='noopener';}
  }
  root.replaceChildren(style,surface);
  const header=root.querySelector('header'),nav=root.querySelector('.reading-nav'),head=root.querySelector('thead');
  const groups=[...root.querySelectorAll('tbody[data-week-start]')],notes=[...root.querySelectorAll('.topic-note[data-week-group]')];
  const rows=[...root.querySelectorAll('.topic-row[data-concept]')],ids=rows.map(row=>row.dataset.concept);
  // Keep the dated source notes intact, after the selected course table.
  const table=root.querySelector('#course-map table'),records=root.querySelector('#current-records');
  const example=document.createElement('p');
  example.className='course-map-records-example';
  table.before(example);
  records.prepend(header);table.after(root.querySelector('.course-map-records'),records);
  const courseChoices=[...host.closest('[data-sourcing-workspace]').querySelectorAll('[data-course-choice]')];
  const navigator=document.createElement('div');navigator.className='course-topic-navigation';navigator.setAttribute('role','group');navigator.setAttribute('aria-label','Topic number navigation');
  navigator.innerHTML='<label for="course-topic-number">Topic</label><select id="course-topic-number"></select><div class="course-topic-controls"><button type="button" data-topic-direction="previous"><span aria-hidden="true">←</span></button><span class="course-topic-position" aria-label="Position in the selected course"></span><button type="button" data-topic-direction="next"><span aria-hidden="true">→</span></button></div>';
  const selector=navigator.querySelector('select'),previous=navigator.querySelector('[data-topic-direction="previous"]'),next=navigator.querySelector('[data-topic-direction="next"]'),position=navigator.querySelector('.course-topic-position');
  const edition = document.createElement('select');
  edition.className = 'course-edition';
  edition.setAttribute('aria-label','Course map edition');
  edition.add(new Option('17 Dec · Evidence','review'));
  edition.add(new Option('24 Oct · Assessment','october'));
  navigator.append(edition);
  const displayEdition = prepareEditions(rows, notes);
  function applyEdition() {
    const isReview = edition.value === 'review';
    surface.dataset.edition = edition.value;
    displayEdition(isReview);
    example.textContent = isReview
      ? '17 December 2026 · Research finds a chair supplier. Qualification checks the same evidence for delivery of 200 chairs on time. Percentages show the 24 October assessment.'
      : '24 October 2026 · Original topic assessment. Each percentage counts four components. Later work appears in the December review.';
  }
  applyEdition();
  edition.addEventListener('change', () => {
    const row = rows.find(item => item.dataset.concept === currentTopic);
    const visibleNote = notes.find(item => !item.hidden && item.getBoundingClientRect().bottom > head.getBoundingClientRect().bottom);
    const target = visibleNote && visibleNote.getBoundingClientRect().top < head.getBoundingClientRect().bottom + 32 ? visibleNote : row;
    const top = target.getBoundingClientRect().top;
    applyEdition();
    measure();
    window.scrollBy(0, target.getBoundingClientRect().top - top);
    schedule();
  });
  nav.replaceChildren(navigator);nav.setAttribute('aria-label','Course topic navigation');
  let activeCourse='',activeIds=[],currentTopic=ids[0],scheduled=0,columnsMounted=false;
  function selectCourse(course){
    if(activeCourse===course)return;
    activeCourse=course;surface.dataset.course=course;
    for(const group of groups)group.hidden=group.dataset.course!==course;
    for(const note of notes)note.hidden=!groups.some(group=>group.id===note.dataset.weekGroup&&!group.hidden);
    for(const choice of courseChoices){
      if(choice.dataset.courseChoice===course)choice.setAttribute('aria-current','page');
      else choice.removeAttribute('aria-current');
    }
    selector.replaceChildren();
    const selectedRows=rows.filter(row=>row.dataset.course===course);activeIds=selectedRows.map(row=>row.dataset.concept);
    for(const row of selectedRows){
      const option=document.createElement('option');option.value=row.dataset.concept;
      option.textContent=row.dataset.concept+' · '+row.querySelector('[data-field="course-title"]').textContent.trim();selector.append(option);
    }
    showTopic(activeIds[0]);
  }
  function showTopic(id){
    const state=courseTopicNavigation(activeIds,id);if(!state)return;
    currentTopic=id;selector.value=id;position.textContent=String(state.index+1).padStart(2,'0')+' / '+activeIds.length;
    previous.disabled=state.previous===null;next.disabled=state.next===null;
    previous.setAttribute('aria-label',state.previous?'Previous topic '+state.previous:'Previous topic');next.setAttribute('aria-label',state.next?'Next topic '+state.next:'Next topic');
    previous.title=previous.getAttribute('aria-label');next.title=next.getAttribute('aria-label');
  }
  function goToTopic(id){const row=rows.find(item=>item.dataset.concept===id);if(row){history.pushState(null,'',courseMapRoute(row.id,row.dataset.course));restore();}}
  selector.addEventListener('change',()=>goToTopic(selector.value));
  for(const button of [previous,next])button.addEventListener('click',()=>goToTopic(courseTopicNavigation(activeIds,currentTopic)?.[button.dataset.topicDirection]));
  function markWeek(){
    scheduled=0;if(!host.getClientRects().length)return;
    const boundary=Math.max(head.getBoundingClientRect().bottom,nav.getBoundingClientRect().bottom+head.getBoundingClientRect().height)+24;
    const visibleGroups=groups.filter(group=>!group.hidden),visibleNotes=notes.filter(note=>!note.hidden);
    if(!visibleGroups.length)return;
    // A direct topic choice stays selected while its row is visible below the
    // sticky controls. Scroll tracking must not replace it with the preceding row.
    const requested=root.querySelector('.topic-row[data-current-anchor]');
    if(requested){
      const box=requested.getBoundingClientRect();
      if(box.top>=boundary&&box.top<window.innerHeight){showTopic(requested.dataset.concept);return;}
    }
    let current=visibleGroups[0];for(const group of visibleGroups){if(group.getBoundingClientRect().top<=boundary)current=group;else break;}
    if(visibleNotes[0]?.getBoundingClientRect().top<=boundary){let note=visibleNotes[0];for(const item of visibleNotes){if(item.getBoundingClientRect().top<=boundary)note=item;else break;}current=groups.find(group=>group.id===note.dataset.weekGroup)||current;showTopic(note.dataset.noteFor);}
    else{const weekRows=[...current.querySelectorAll('.topic-row')];let row=weekRows[0];for(const item of weekRows){if(item.getBoundingClientRect().top<=boundary)row=item;else break;}showTopic(row.dataset.concept);}
  }
  function schedule(){if(!scheduled)scheduled=requestAnimationFrame(markWeek);}
  const readingHeader=host.closest('[data-sourcing-workspace]').querySelector('.sourcing-header')||document.getElementById('workspace-header');
  function measure(){
    if(!host.getClientRects().length)return;
    if(!columnsMounted&&root.querySelector('table').getBoundingClientRect().width){mountColumnWidths(root);columnsMounted=true;}
    const fit=host.currentCSSZoom||1;
    host.style.setProperty('--course-top',Math.max(0,readingHeader?.getBoundingClientRect().bottom||0)/fit+'px');
    host.style.setProperty('--sticky-stack',nav.offsetHeight+'px');
    host.style.setProperty('--head-height',head.offsetHeight+'px');schedule();
  }
  function restore(params=new URLSearchParams(location.hash.slice(1))){
    let anchor=params.get('anchor');
    if(!anchor&&params.get('topic'))anchor=[...root.querySelectorAll('[data-concept]')].find(row=>row.dataset.concept===params.get('topic'))?.id;
    if(anchor?.startsWith('shared-'))anchor=anchor.slice(7);
    const target=anchor?root.getElementById(anchor):null;
    const owner=target?.closest('[data-course],[data-week-group]');
    const targetCourse=owner?.dataset.course||groups.find(group=>group.id===owner?.dataset.weekGroup)?.dataset.course;
    selectCourse(targetCourse||(['nlp','production'].includes(params.get('course'))?params.get('course'):'nlp'));
    measure();
    root.querySelector('[data-current-anchor]')?.removeAttribute('data-current-anchor');
    if(target){const topic=target.closest('.topic-row,[data-note-for]');if(topic)showTopic(topic.dataset.concept||topic.dataset.noteFor);if(target.matches('.topic-row'))target.setAttribute('data-current-anchor','');requestAnimationFrame(()=>{target.scrollIntoView({block:'start'});schedule();});}
    else if(!anchor)window.scrollTo({top:0,left:0,behavior:'instant'});
  }
  root.addEventListener('click',event=>{
    const link=event.target.closest('a[data-course-anchor]');
    if(!link||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
    event.preventDefault();history.pushState(null,'',courseMapRoute(link.dataset.courseAnchor,activeCourse));restore();
  });
  window.addEventListener('scroll',schedule,{passive:true});
  const observer=new ResizeObserver(measure);[nav,head,readingHeader].filter(Boolean).forEach(node=>observer.observe(node));
  measure();
  // Font swapping changes row heights; settle the reading layout before restoring a deep link.
  await document.fonts.ready;measure();return {activate:restore};
}

/* Original column interactions, scoped to the embedded course table.
 * Frozen predecessor: docs/reviews/2026-10-22-combined-course-plan/column-resize.js. */
function mountColumnWidths(root) {
  const table = root.querySelector('#course-map table');
  const reset = root.querySelector('#reset-column-widths');
  if (!table || !reset) return;
  const columns = [...table.querySelectorAll('col')];
  const headers = [...table.querySelectorAll('thead th')];
  const mergedLast = columns.length === 5 && [3, 4].includes(headers.length) &&
    headers.slice(0, -1).every(header => header.colSpan === 1) &&
    headers[headers.length - 1].colSpan === columns.length - headers.length + 1;
  if (columns.length < 2 || (columns.length !== headers.length && !mergedLast)) return;

  // This layout has different columns; retain all earlier width keys unchanged.
  const key = 'saqr.combined-course-plan.week-topic-widths.v1';
  const measured = columns.map(col => col.getBoundingClientRect().width);
  const total = measured.reduce((a, b) => a + b, 0);
  if (!total) return;
  const defaults = measured.map(width => width / total * 100);
  const minimum = [6, 16, 17, 17, 22];
  let widths = [...defaults];
  let drag = null;
  const handles = [];
  try {
    let saved = JSON.parse(localStorage.getItem(key));
    if (saved === null) {
      const previous = JSON.parse(localStorage.getItem('saqr.combined-course-plan.value-limits-widths.v1'));
      if (Array.isArray(previous) && previous.length === 4 &&
          previous.every(n => Number.isFinite(n) && n > 0) &&
          Math.abs(previous.reduce((a, b) => a + b, 0) - 100) < 0.01) {
        // Restore the user's week width; share the remaining space with the concept column.
        const concept = 20;
        const scale = (100 - previous[0] - concept) / (100 - previous[0]);
        saved = [previous[0], concept, ...previous.slice(1).map(n => n * scale)];
      }
    }
    if (Array.isArray(saved) && saved.length === columns.length &&
        saved.every((n, i) => Number.isFinite(n) && n >= minimum[i] - 0.001) &&
        Math.abs(saved.reduce((a, b) => a + b, 0) - 100) < 0.01) widths = saved;
  } catch { /* Storage can be unavailable; dragging still works. */ }

  function save() {
    try { localStorage.setItem(key, JSON.stringify(widths)); } catch { /* Optional. */ }
  }
  // Keep the five stored tracks; the final visible header can span the last two or three.
  function rightEnd(i) {
    return mergedLast && i === headers.length - 2 ? columns.length : i + 2;
  }
  function rightWidth(i, source = widths) {
    return source.slice(i + 1, rightEnd(i)).reduce((a, b) => a + b, 0);
  }
  function rightMinimum(i) {
    return minimum.slice(i + 1, rightEnd(i)).reduce((a, b) => a + b, 0);
  }
  function apply() {
    columns.forEach((col, i) => { col.style.width = `${widths[i]}%`; });
    ['--application-track', '--addition-track', '--omission-track'].forEach((name, i) => {
      table.style.setProperty(name, `${widths[i + 2]}fr`);
    });
    table.style.setProperty('--course-footer-size', widths[1] < 20 ? '7.5px' : '9px');
    table.style.setProperty('--course-footer-number', widths[1] < 20 ? '12px' : '14px');
    table.style.setProperty('--course-footer-gap', widths[1] < 20 ? '1px' : '4px');
    handles.forEach((handle, i) => {
      handle.setAttribute('aria-valuemin', minimum[i].toFixed(1));
      handle.setAttribute('aria-valuemax', (widths[i] + rightWidth(i) - rightMinimum(i)).toFixed(1));
      handle.setAttribute('aria-valuenow', widths[i].toFixed(1));
      handle.setAttribute('aria-valuetext', `${widths[i].toFixed(1)}% and ${rightWidth(i).toFixed(1)}%`);
    });
    reset.disabled = widths.every((n, i) => Math.abs(n - defaults[i]) < 0.01);
  }
  function resizePair(i, left, source = widths) {
    const sum = source[i] + rightWidth(i, source);
    const next = Math.max(minimum[i], Math.min(sum - rightMinimum(i), left));
    widths = [...source];
    widths[i] = next;
    if (rightEnd(i) > i + 2) {
      const remaining = sum - next;
      const end = rightEnd(i);
      if (end === i + 3) {
        widths[i + 1] = Math.max(minimum[i + 1], Math.min(remaining - minimum[i + 2], remaining * source[i + 1] / rightWidth(i, source)));
      } else {
        const spare = remaining - rightMinimum(i);
        const previousSpare = source.slice(i + 1, end).reduce((n, width, offset) => n + Math.max(0, width - minimum[i + 1 + offset]), 0);
        for (let j = i + 1; j < end; j++) {
          const share = previousSpare > 0 ? Math.max(0, source[j] - minimum[j]) / previousSpare : 1 / (end - i - 1);
          widths[j] = minimum[j] + spare * share;
        }
      }
      widths[end - 1] = remaining - widths.slice(i + 1, end - 1).reduce((a, b) => a + b, 0);
    } else widths[i + 1] = sum - next;
    apply();
  }
  function finish(cancelled = false) {
    if (!drag) return;
    const previous = drag;
    drag = null;
    root.host.classList.remove('resizing-columns');
    if (cancelled) { widths = previous.widths; apply(); }
    else save();
    if (previous.handle.hasPointerCapture(previous.id)) previous.handle.releasePointerCapture(previous.id);
  }
  function restoreDefaults() {
    finish(true);
    widths = [...defaults];
    apply();
    save();
  }

  headers.slice(0, -1).forEach((header, i) => {
    const handle = document.createElement('span');
    const left = header.firstChild.textContent.trim();
    const right = headers[i + 1].firstChild.textContent.trim();
    handle.className = 'column-resizer';
    handle.tabIndex = 0;
    handle.setAttribute('role', 'separator');
    handle.setAttribute('aria-orientation', 'vertical');
    handle.setAttribute('aria-label', `Resize ${left} and ${right} columns`);
    handle.title = 'Drag to resize. Arrow keys adjust; Shift makes larger steps. Double-click resets widths.';
    header.append(handle);
    handles.push(handle);
    handle.addEventListener('pointerdown', event => {
      if (event.button !== 0 || drag) return;
      event.preventDefault();
      handle.focus({preventScroll: true});
      drag = {id: event.pointerId, handle, i, x: event.clientX, tableWidth: table.getBoundingClientRect().width, widths: [...widths]};
      handle.setPointerCapture(event.pointerId);
      root.host.classList.add('resizing-columns');
    });
    handle.addEventListener('pointermove', event => {
      if (!drag || drag.id !== event.pointerId || drag.handle !== handle) return;
      resizePair(i, drag.widths[i] + (event.clientX - drag.x) / drag.tableWidth * 100, drag.widths);
    });
    handle.addEventListener('pointerup', event => { if (drag?.id === event.pointerId) finish(); });
    handle.addEventListener('pointercancel', () => finish(true));
    handle.addEventListener('lostpointercapture', () => finish(true));
    handle.addEventListener('dblclick', restoreDefaults);
    handle.addEventListener('keydown', event => {
      if (event.key === 'Escape' && drag) { event.preventDefault(); finish(true); return; }
      const step = event.shiftKey ? 5 : 1;
      let leftWidth;
      if (event.key === 'ArrowLeft') leftWidth = widths[i] - step;
      else if (event.key === 'ArrowRight') leftWidth = widths[i] + step;
      else if (event.key === 'Home') leftWidth = minimum[i];
      else if (event.key === 'End') leftWidth = widths[i] + rightWidth(i) - rightMinimum(i);
      else return;
      event.preventDefault();
      if (drag) finish(true);
      resizePair(i, leftWidth);
      save();
    });
  });
  window.addEventListener('blur', () => finish(true));
  reset.addEventListener('click', restoreDefaults);
  reset.hidden = false;
  apply();
}

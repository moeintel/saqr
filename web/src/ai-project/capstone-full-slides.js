import {escapeHtml as esc} from '../comparisons/table.js';
import {aixoraNote} from './capstone.js?v=20261108-full-proposal';
import {strataInitial, strataLetters} from './assets/aixora/cover-preview.js?v=20261108-cover-typography';
import {bindCapstoneSlides, renderCapstoneSlides} from './capstone-slides.js?v=20261108-full-proposal';

const proposal = '#view=projects&project=inference-autopilot';
const powerpoint = './assets/aixora/AIXORA_Capstone_Presentation.pptx';
const finalPowerpoint = './assets/aixora/AIXORA_Final_Deck.pptx';
const finalSelection = [
  ['slides', 0],
  ['slides', 1],
  ['full-slides', 2],
  ['full-slides', 3],
  ['full-slides', 4],
  ['full-slides', 5],
  ['full-slides', 6]
];
const art = './assets/aixora/';
const wordmark = strataInitial+strataLetters;
const image = (file, alt = '') => '<img src="'+art+file+'" alt="'+esc(alt)+'">';
const stages = [
  ['Profile', 'Read application targets, GPU capacity and current commitments.'],
  ['Generate', 'Pair settings and parallelism with feasible GPU allocations.'],
  ['Benchmark', 'Measure feasible plans against workload targets.'],
  ['Validate and run', 'Check constraints. Existing tools execute the approved plan.'],
  ['Measure and learn', 'Record performance, GPU-hours and failures.'],
];

const slides = [
  {
    label: 'Why AIXORA?',
    layout: 'opening',
    title: 'Before buying more compute, are we making the best use of what we have?',
    body: `
      <p class="talk-lead">AI workloads are changing. So is the demand for compute.</p>
      <ol class="talk-evolution" aria-label="Evolution of AI workloads">
        <li>Machine learning</li><li>Generative AI</li><li>Agentic AI</li>
      </ol>
      <dl class="talk-credits">
        <div><dt>Proposed by</dt><dd>Mohammad Abu Jafar</dd></div>
        <div><dt>Program</dt><dd>MAAI Class of 2027<br>MBZUAI</dd></div>
        <div><dt>Supervisor</dt><dd>Prof. Manzoor Khan</dd></div>
      </dl>
      <figure class="talk-cover-art">${image('cover-engraved-relief.png')}</figure>`,
    notes: `AI has evolved from traditional machine learning to generative AI and now agentic systems. All of this is increasing demand for computing power.

Coming from finance and operations, I look at this through demand, supply, capacity and value for money.

Before buying more compute, are we making the best use of what we already have? That's what motivated AIXORA.`,
  },
  {
    label: 'The problem',
    layout: 'problem',
    title: 'How and where an AI workload runs',
    body: `
      <p class="talk-lead">One workload target. Two decisions that affect each other.</p>
      <div class="talk-choices">
        <section><p class="talk-label">01 / How</p><h3>Execution settings</h3><p>Batching, precision and how the work is split across GPUs.</p></section>
        <span class="talk-joint" aria-hidden="true">↔</span>
        <section><p class="talk-label">02 / Where</p><h3>GPU allocation</h3><p>Which GPUs are available, how they’re connected and who else needs them.</p></section>
      </div>
      <p class="talk-callout">Does choosing the two together improve performance or GPU efficiency?</p>`,
    notes: `Running AI workloads is not just about having GPUs.

We need to understand what applications require, how much capacity is available, and how workloads compete for resources.

There are two connected decisions: HOW the workload runs and WHERE it runs.

Today, different tools optimize different parts. My research investigates whether coordinating those decisions produces better results.`,
  },
  {
    label: 'Proposed solution',
    layout: 'solution',
    title: 'A decision layer for existing AI infrastructure',
    body: `
      <div class="talk-solution-grid">
        <div class="talk-planes">
          <section><p class="talk-label">Above the hood</p><h3>Match demand to capacity</h3><p>Read application targets, available GPUs and competing workloads.</p></section>
          <section><p class="talk-label">Under the hood</p><h3>Test feasible execution plans</h3><p>Compare combinations of configuration, parallelism and placement.</p></section>
        </div>
        <span class="talk-joint" aria-hidden="true">→</span>
        <section class="talk-recommend"><p class="talk-label">AIXORA recommends</p><h3>A plan backed by benchmark evidence</h3><p>Show trade-offs across performance, reliability and cost.</p></section>
      </div>`,
    notes: `AIXORA is an intelligent decision layer above existing AI infrastructure.

It understands workload requirements, evaluates GPU demand and available capacity, and generates different execution and allocation options.

It then tests feasible combinations and recommends the most suitable plan based on performance, reliability and cost.

The idea is to optimize both above the hood and under the hood.`,
  },
  {
    label: 'Architecture',
    layout: 'architecture',
    title: 'The AIXORA recommendation workflow',
    body: `
      <div class="talk-architecture-grid">
        <ol class="talk-flow">
          ${stages.map(([title, description],i)=>'<li><span class="talk-step">'+String(i+1).padStart(2,'0')+'</span><strong>'+title+'</strong><span>'+description+'</span></li>').join('')}
        </ol>
        <aside class="talk-arch-detail">
          <section><p class="talk-label">Agent coordination</p><p>Compute, Reliability and Cost assess options. The orchestrator weighs their advice.</p></section>
          <section><p class="talk-label">Approval</p><p>High-impact changes require human approval.</p></section>
          <section class="talk-conditional"><p class="talk-label">Conditional research</p><p>Test demand and capacity forecasts if enough data is available.</p></section>
        </aside>
      </div>
      <div class="talk-architecture-footer">
        <p><span aria-hidden="true">↺</span> Run results feed the next round of profiling and recommendations.</p>
        <button type="button" data-aixora-reference="inventory" aria-haspopup="dialog">Architecture details</button>
      </div>`,
    notes: `Here's the complete journey.

We start with application requirements and the existing GPU environment.

AIXORA profiles the workload and generates alternatives for configuration, parallelism and GPU allocation.

Three agents, Compute, Reliability and Cost, help evaluate the options.

We benchmark the alternatives, validate the recommendation, and use existing tools to execute the approved plan.

Finally, we measure the results and learn from them.

Predicting future demand and capacity is an additional capability we'll investigate if sufficient data is available.`,
  },
  {
    label: 'Research evaluation',
    layout: 'evaluation',
    title: 'How we’ll test joint optimization and agent value',
    body: `
      <ol class="talk-cohorts" aria-label="Four study groups">
        <li><span>A</span><strong>Defaults</strong><p>Standard configuration</p></li>
        <li><span>B</span><strong>Existing tools</strong><p>Native tuning</p></li>
        <li><span>C</span><strong>AIXORA</strong><p>Joint search without agents</p></li>
        <li><span>D</span><strong>AIXORA + agents</strong><p>Joint search with agents</p></li>
      </ol>
      <div class="talk-contrasts">
        <section><p class="talk-label">C compared with A and B</p><h3>Does joint optimization help?</h3><p>Within C, also test separate and sequential tuning.</p></section>
        <section><p class="talk-label">D compared with C</p><h3>Do agents add value?</h3><p>Use the same optimizer where feasible.</p></section>
      </div>
      <p class="talk-measures"><strong>Measure</strong> Performance · GPU efficiency · Reliability · Tuning overhead</p>`,
    notes: `The important question isn't whether AIXORA works as software. It's whether it actually adds value.

I'll compare four approaches: default configurations, existing optimization tools, AIXORA without agents, and AIXORA with agents.

That allows me to test two things separately: Does joint optimization help, and do agents add anything beyond the optimizer?

I'll measure performance, GPU efficiency, reliability and optimization overhead.`,
  },
  {
    label: 'Delivery plan',
    layout: 'delivery',
    title: 'A working prototype on a single GPU host',
    body: `
      <div class="talk-testbed">
        <strong>8 × A100</strong>
        <div><h3>One server, subject to access approval</h3><p>Controlled fine-tuning and inference benchmarks.</p></div>
      </div>
      <ol class="talk-delivery-steps">
        <li><span>01</span><strong>Baseline</strong><p>Measure current performance.</p></li>
        <li><span>02</span><strong>Recommend</strong><p>Test configuration and GPU allocation.</p></li>
        <li><span>03</span><strong>Coordinate</strong><p>Add agent assessment and validation.</p></li>
        <li><span>04</span><strong>Evaluate</strong><p>Report results, overhead and limits.</p></li>
      </ol>
      <p class="talk-callout">Deliver a working research prototype and reproducible measurements. Test prediction if the data supports it.</p>`,
    notes: `I'm deliberately keeping the capstone manageable.

The initial environment is one server with eight A100 GPUs, subject to access approval.

I'll start with baseline measurements, develop configuration and allocation recommendations, introduce agent coordination, and evaluate the results.

Prediction will be included if the available data supports a meaningful experiment.

The objective is a working, measurable research prototype, not a production-scale platform.`,
  },
  {
    label: 'Research positioning and future vision',
    layout: 'closing',
    title: 'AIXORA alongside existing tools',
    body: `
      <div class="talk-positioning">
        <section><p class="talk-label">Available today</p><h3>Serving, training and scheduling</h3><p>vLLM, Dynamo, PyTorch and GPU schedulers each handle part of the execution stack.</p></section>
        <section><p class="talk-label">What we’ll test</p><h3>Coordination around workload targets</h3><p>Can coordinating these tools improve workload outcomes?</p></section>
      </div>
      <p class="talk-horizon"><strong>Longer term</strong> Forecast demand, recommend technologies and plan capacity across environments.</p>
      <blockquote>Understand what we need, understand what we have, and find the most effective way to use it before spending more.</blockquote>`,
    notes: `Tools like vLLM, Dynamo, PyTorch and GPU schedulers already solve important parts of this problem.

I'm not trying to replace them. I want to investigate whether coordinating their capabilities around application requirements provides additional value.

Longer term, AIXORA could predict demand, recommend best-fit technologies, and optimize capacity across different computing environments.

But first, the research must prove that the underlying approach adds value.

Closing

Ultimately, AIXORA is about making better computing decisions.

Understand what we need, understand what we have, and find the most effective way to use it before spending more.

That's the connection I'm trying to establish between intelligent AI infrastructure and practical resource optimization.`,
  },
];

function renderSlide(slide,index) {
  return `<article class="full-proposal-slide" aria-label="${index+1} · ${esc(slide.label)}"${index?' hidden':''}>
    <div class="talk-slide talk-${slide.layout}">
      <header class="talk-header">
        <span class="talk-mark" role="img" aria-label="AIXORA">${wordmark}</span>
        <p class="talk-label">${esc(slide.label)}</p>
      </header>
      <h2>${esc(slide.title)}</h2>
      <div class="talk-body">${slide.body}</div>
      <footer><span>AIXORA · Capstone research</span><span>${String(index+1).padStart(2,'0')} / ${String(slides.length).padStart(2,'0')}</span></footer>
    </div>
  </article>`;
}

function fitTalkSlides(stage) {
  new ResizeObserver(([entry])=>{
    if (entry.contentRect.width) stage.style.setProperty('--proposal-slide-scale',String(entry.contentRect.width/1120));
  }).observe(stage);
}

function applyBriefOpening(deck) {
  const opening = slides[0];
  const stage = deck.querySelector('.aixora-deck-stage');
  stage.firstElementChild.outerHTML = renderSlide(opening,0);
  const cover = stage.firstElementChild.querySelector('.talk-opening');
  cover.classList.add('talk-opening-brief');
  cover.querySelectorAll('.talk-lead, .talk-evolution').forEach(element=>element.remove());
  deck.querySelector('select option').textContent = '1 / '+opening.label;
  deck.querySelector('[data-aixora-notes] p').textContent = opening.notes;
  deck.querySelector('[data-aixora-slide-notes]').content.firstElementChild.textContent = opening.notes;
}

export function useTalkOpening(deck) {
  applyBriefOpening(deck);
  fitTalkSlides(deck.querySelector('.aixora-deck-stage'));
}

function applyFinalSelection(deck) {
  const brief = deck.ownerDocument.createElement('template');
  brief.innerHTML = renderCapstoneSlides();
  applyBriefOpening(brief.content);
  const sources = {'slides':brief.content, 'full-slides':deck};
  const chosen = finalSelection.map(([source, index]) => {
    const original = sources[source];
    return {
      slide:original.querySelector('.aixora-deck-stage').children[index],
      option:original.querySelector('select').options[index],
      note:original.querySelector('[data-aixora-slide-notes]').content.children[index]
    };
  });
  chosen.forEach(({slide, option}, index) => {
    slide.hidden = index !== 0;
    option.value = String(index);
  });
  deck.querySelector('.aixora-deck-stage').replaceChildren(...chosen.map(item => item.slide));
  deck.querySelector('select').replaceChildren(...chosen.map(item => item.option));
  deck.querySelector('select').selectedIndex = 0;
  deck.querySelector('[data-aixora-slide-notes]').content.replaceChildren(...chosen.map(item => item.note));
  deck.querySelector('[data-aixora-notes] p').textContent = chosen[0].note.textContent;
}

export function mountFullProposalSlides(host, {final=false}={}) {
  if (host.shadowRoot) return;
  const document = host.ownerDocument;
  const shadow = host.attachShadow({mode:'open'});
  for (const path of ['capstone-slides.css?v=20261108-full-proposal', 'capstone-full-slides.css?v=20261108-lower-cover']) {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = new URL(path,import.meta.url).href;
    shadow.append(link);
  }
  const deck = document.createElement('section');
  deck.className = 'aixora-deck full-proposal-deck';
  deck.setAttribute('aria-label', final ? 'AIXORA final deck' : 'AIXORA capstone talk');
  const records = aixoraNote.architecture;
  deck.innerHTML = `<div class="aixora-deck-stage" tabindex="0" aria-label="Slide area. Use Left and Right to change slides.">${slides.map(renderSlide).join('')}</div>
    <div class="aixora-deck-controls" aria-label="Slide controls">
      <button type="button" data-aixora-slide-prev disabled>Previous</button>
      <label><span>Slide</span><select aria-label="Go to slide">${slides.map((slide,i)=>'<option value="'+i+'">'+(i+1)+' / '+esc(slide.label)+'</option>').join('')}</select></label>
      <button type="button" data-aixora-slide-next>Next</button>
      <button type="button" data-aixora-present>Present</button>
      <button type="button" data-aixora-reference="notes" aria-haspopup="dialog">Speaker notes</button>
      <span role="status" class="aixora-deck-status">1 of ${slides.length}</span>
    </div>
    <div class="aixora-deck-reference">
      <a class="talk-download" href="${final ? finalPowerpoint : powerpoint}" download>Download PowerPoint</a>
      <a href="${proposal}">Read the proposal and references</a>
    </div>
    <dialog data-aixora-notes aria-labelledby="talk-notes-title">
      <header><h2 id="talk-notes-title">Speaker notes</h2><form method="dialog"><button autofocus>Close</button></form></header>
      <p>${esc(slides[0].notes)}</p>
    </dialog>
    <dialog data-aixora-inventory aria-labelledby="talk-inventory-title">
      <header><h2 id="talk-inventory-title">Architecture details</h2><form method="dialog"><button autofocus>Close</button></form></header>
      <dl>${records.map(record=>'<div data-component="'+esc(record.id)+'"><dt>'+esc(record.originalTitle)+'</dt><dd>'+esc(record.reviewText??record.originalText)+'</dd></div>').join('')}</dl>
    </dialog>
    <template data-aixora-slide-notes>${slides.map(slide=>'<p>'+esc(slide.notes)+'</p>').join('')}</template>`;
  if (final) applyFinalSelection(deck);
  const stage = deck.querySelector('.aixora-deck-stage');
  shadow.append(deck);
  bindCapstoneSlides(deck);
  fitTalkSlides(stage);
}

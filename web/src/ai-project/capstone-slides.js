import {escapeHtml as esc} from '../comparisons/table.js';
import {strataInitial,strataLetters} from './assets/aixora/cover-preview.js?v=20261108-cover-typography';
import {aixoraInvestment} from './assets/aixora/demand-capacity/investment-note.js';

const art = './assets/aixora/';
const visual = (file,style) => '<span class="aixora-slide-art aixora-slide-'+style+'"><img src="'+art+file+'" alt=""></span>';
const proposal = '#view=projects&project=inference-autopilot';
const question = 'Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?';
const columns = (...sections) => '<div class="aixora-slide-columns">'+sections.join('')+'</div>';
const panel = (heading,body) => '<section class="aixora-slide-panel"><h3>'+heading+'</h3>'+body+'</section>';
const note = text => '<p class="aixora-slide-note">'+text+'</p>';
const lines = items => '<dl class="aixora-slide-lines">'+items.map(([term,copy])=>
  '<div><dt>'+term+'</dt><dd>'+copy+'</dd></div>').join('')+'</dl>';
const sequence = (items,detail=()=>'') => '<ol class="aixora-slide-sequence">'+items.map(([heading,copy,value])=>
  '<li><strong>'+heading+'</strong><span>'+copy+'</span>'+detail(value)+'</li>').join('')+'</ol>';
const deviceRow = (count,slots) => '<span class="aixora-slide-device-row" aria-hidden="true">'+
  Array.from({length:slots},(_,i)=>'<i'+(i<count?' class="is-selected"':'')+'></i>').join('')+'</span>';
const gpuExample = count => '<span class="aixora-slide-gpu-example">'+deviceRow(count,4)+
  '<strong>'+count+(count===1?' GPU':' GPUs')+'</strong></span>';
const link = (url,text) => '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(text)+'</a>';
const pollux = 'https://www.usenix.org/conference/osdi21/presentation/qiao';
const aiHistory = 'https://www.ibm.com/think/topics/history-of-artificial-intelligence';
const energyAndAI = 'https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary';
const servingScale = 'https://docs.vllm.ai/en/latest/serving/parallelism_scaling/';

const slides = [
  {
    section:'Capstone research proposal',
    title:'AIXORA',
    layout:'cover',
    body:`${visual('cover-engraved-relief.png','cover-art')}
      <div class="aixora-slide-cover-copy">
        <h2 class="aixora-slide-wordmark" aria-label="AIXORA">${strataInitial}${strataLetters}</h2>
        <p class="aixora-slide-deckline">Optimize AI infrastructure around workload requirements.</p>
        <p class="aixora-slide-cover-scope">Training, fine-tuning and inference on shared GPU infrastructure.</p>
        <p class="aixora-slide-credit"><strong>Mohammad Abu Jafar</strong> · MBZUAI<br>Supervisor: Prof. Manzoor Khan</p>
      </div>`,
    notes:'AIXORA is a capstone research proposal. The core question is how to choose execution settings, parallelism and GPU allocation together for a workload on existing infrastructure.'
  },
  {
    section:'Background and problem',
    title:'Different AI workloads compete for the same GPUs',
    layout:'context',
    sources:[[aiHistory,'IBM · History of AI'],[energyAndAI,'IEA · Energy and AI'],[servingScale,'vLLM · Scaling']],
    body:`<div class="aixora-slide-context-layout">
      <div class="aixora-slide-context-copy">
        <div class="aixora-slide-compute">
          ${sequence([
            ['Rule-based systems','Run an approval checklist on a CPU.',0],
            ['Machine learning','Train a small image classifier.',1],
            ['Generative AI','Serve a chatbot with rising traffic.',2],
            ['Agentic AI','Handle many tasks with several model calls each.',4]
          ],gpuExample)}
          <p>Illustrative GPU allocations. Actual needs depend on the model, hardware and workload.</p>
        </div>
        ${panel('The problem','<p>Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure.</p><p>A workload can fit in GPU memory and still miss a training deadline or an inference latency target. Available GPUs and competing jobs can change which settings meet those requirements.</p>')}
        ${note('<strong>The two decisions</strong> Choose how the workload runs and where it runs, then test the complete plan against its targets.')}
      </div>
      ${visual('slides-shared-gpu.jpg','context-art')}
    </div>`,
    notes:'The 0, 1, 2 and 4 GPU allocations are illustrative choices for four deliberately different workloads. They are not benchmarks, minimums, hardware recommendations or a forecast. In the agent example, the GPUs serve model calls from concurrent workflows. The orchestrator and ordinary tool calls may run on CPUs. Actual demand depends on model size, hardware, traffic and latency targets. These approaches coexist. IBM and the IEA provide background; vLLM documents single-GPU serving and options for scaling. None is the source of the illustrative counts.'
  },
  {
    section:'Motivation, hypotheses and research question',
    title:'What can the GPUs we already have deliver?',
    layout:'research',
    body:`<div class="aixora-slide-motivation">
      ${visual('motivation-gpu-benchmark.png','motivation-art')}
      ${note('<strong>Motivation</strong> My background in finance, procurement and operations shapes the question. What needs to run, what capacity is free or committed, and what can we deliver before buying or renting more?')}
      </div>
      ${columns(
        panel('H1 / Better execution','<p>Choosing execution settings, parallelism and GPU placement together could improve performance or GPU efficiency while meeting workload targets.</p>'),
        panel('H2 / Better recommendations','<p>With the same optimizer where feasible, agent coordination could improve the correctness or consistency of recommendations.</p>'))}
      <blockquote><span class="aixora-slide-label">Research question</span>${question}</blockquote>`,
    notes:'My Applied AI studies provide the technical foundation for controlled experiments. These are hypotheses. Native tuning may meet the same targets with lower overhead, and agent coordination can add cost or inconsistency. If enough measured history exists, evaluate demand, completion-time and GPU-availability forecasts against actual outcomes. Forecasting is an optional extension.'
  },
  {
    section:'Architecture',
    title:'How AIXORA recommends an execution plan',
    layout:'architecture',
    body:`<div class="aixora-slide-architecture-intake">
      ${note('<strong>Inputs</strong> Workload targets, current demand, GPU inventory, allocations and reservations.')}
      ${visual('slides-orchestration.jpg','architecture-art')}
      </div>
      <div class="aixora-slide-architecture-map">
        ${panel('01 / AIXORA compares plans',lines([
          ['Shared services','Profile the workload. GPU Demand &amp; Capacity Intelligence identifies available resources and competing commitments.'],
          ['Joint search','Pair execution settings and parallelism with GPU placement. Screen and benchmark feasible plans.'],
          ['Agents','The Master Orchestrator weighs Compute, Reliability and Cost recommendations.']
        ]))}
        <span class="aixora-slide-handoff" aria-label="Plan handoff">→</span>
        ${panel('02 / Validate and execute',lines([
          ['Validation','Check feasibility and constraints independently. High-impact changes require human approval.'],
          ['Execution','Existing schedulers and frameworks run the approved plan on the assigned GPUs.'],
          ['Mode','The prototype recommends plans. Learned forecasts require sufficient measured history and validation.']
        ]))}
      </div>
      <div class="aixora-slide-feedback"><span aria-hidden="true">↺</span>${note('<strong>Evidence feeds the next recommendation</strong> Record speed, memory use, GPU-hours and failures.')}</div>`,
    notes:'The shared capabilities include Workload Profiler, GPU Demand & Capacity Intelligence, Configuration and Parallelism Optimizer and GPU Placement and Allocation Optimizer. Compute proposes compatible setups, Reliability checks risk under shared load, and Cost compares GPU-hours. Failed feasibility checks return to candidate search. Inference can use Gateway → optional Switchyard → optional Dynamo → vLLM. Fine-tuning can run through Slurm or Kubernetes using PyTorch/FSDP. GPU placement assigns devices to a plan. Request routing selects a worker. AIXORA’s Master Orchestrator and NVIDIA Dynamo Planner have distinct roles. The architecture inventory contains all 51 records from the revised proposal.'
  },
  {
    section:'Worked example',
    title:'A fine-tuning job shares GPUs with a chatbot',
    layout:'decision',
    body:`<p>Illustrative scenario. The research team has a training deadline, and the chatbot has a response-time target.</p>
      <div class="aixora-slide-pairing">
        ${visual('problem-workload-gpu.png','decision-art')}
        <section><h3>How the work runs</h3><p>Compare batch size, precision and compatible ways to split the work across GPUs.</p></section>
        <span class="aixora-slide-pair-symbol" aria-hidden="true">+</span>
        <section><h3>Where the work runs</h3><p>Compare feasible 2-, 4- or 8-GPU placements. Check memory, GPU links and capacity reserved for the chatbot.</p></section>
        <p>Benchmark the complete plan against the deadline, response-time target and GPU-hours.</p>
      </div>
      <figure class="aixora-slide-candidates">
        <figcaption><strong>Illustrative candidate sizes</strong><span>Compare only placements the host can support.</span></figcaption>
        ${[2,4,8].map(count=>`<div><strong>${count} GPUs</strong>${deviceRow(count,8)}</div>`).join('')}
      </figure>
      ${columns(
        panel('Keep feasible options','<p>Screen out plans that exceed available capacity or break workload constraints.</p>'),
        panel('Show the trade-offs','<p>Report which plans met both targets, what they cost in GPU-hours and where they fell short.</p>'))}`,
    notes:'The GPU counts are illustrative candidate sizes, subject to available and reserved capacity. There is no assumed winning configuration. Use the same workload targets and a controlled benchmark. For inference, report response time and throughput under fixed request replay. For fine-tuning, report completion time against a held-out loss target. Track memory, GPU-hours and failures for both.'
  },
  {
    section:'Evaluation',
    title:'How we’ll test joint search and agent coordination',
    layout:'study',
    body:`${columns(
      panel('Four comparison groups',`<ol class="aixora-slide-cohorts" type="A">
        <li><strong>Existing defaults</strong><span>Baseline on fixed workloads</span></li>
        <li><strong>Native tuning</strong><span>Existing optimization tools</span></li>
        <li><strong>AIXORA without agents</strong><span>Joint search and its controls</span></li>
        <li><strong>AIXORA with agents</strong><span>Added effect of coordination</span></li>
      </ol>`),
      panel('Four ways to search within group C',`<ol class="aixora-slide-controls-grid">
        <li><strong>Settings-only tuning</strong><span>Keep GPUs fixed</span></li>
        <li><strong>Allocation-only tuning</strong><span>Keep settings fixed</span></li>
        <li><strong>Sequential tuning</strong><span>Settings first, then placement</span></li>
        <li><strong>Joint search</strong><span>Evaluate both together</span></li>
      </ol>`))}
      <div class="aixora-slide-fairness">
        ${note('<strong>Keep comparisons fair</strong> Match the workload and GPU-hour budget across the search methods in C. Compare C and D with the same optimizer where feasible.')}
        ${visual('slides-benchmark-balance.jpg','measures-art')}
      </div>
      ${columns(
        panel('Workload outcomes','<p>Fine-tuning time, inference latency and throughput, memory and GPU-hours.</p>'),
        panel('Recommendation quality','<p>Feasibility, correctness and consistency. Report failures and the full cost of tuning.</p>'))}`,
    notes:'Within C, match the feasible starting plan, candidate space, quality target, host conditions and GPU-hour budget. Across C and D, match the optimizer where feasible, workload, model version, host and measurement method. Repeat where feasible and report uncertainty and failures. The related work includes Pollux for co-adaptive training and native inference tuning tools. If the optional predictor is implemented, measure forecast error against actual outcomes before using forecasts in recommendations.'
  },
  {
    section:'Delivery plan',
    title:'What the capstone will deliver',
    layout:'delivery',
    body:`<div class="aixora-slide-testbed-overview">
      <div class="aixora-slide-testbed-copy">
        <div class="aixora-slide-testbed">
          <strong>8 × A100</strong>
          <div><h3>Planned testbed</h3><p>One host with NVIDIA A100 80 GB GPUs. Access and benchmark settings are provisional.</p></div>
        </div>
        ${columns(
          panel('Fine-tuning','<p>One language-model job with fixed data, token count and a held-out loss target.</p>'),
          panel('Inference','<p>Replay a fixed set of requests against a 95th-percentile latency target.</p>'))}
      </div>
      ${visual('cover-gpu-lab.png','testbed-art')}
      </div>
      ${sequence([
        ['Baseline','Measure current performance.'],
        ['Joint search','Compare feasible plans.'],
        ['Agent coordination','Validate and explain recommendations.'],
        ['Evaluation','Report reproducible results.']
      ])}
      ${note('<strong>Deliverables</strong> A prototype that recommends plans, reproducible benchmarks, and a report on findings and limits.')}
      <p class="aixora-slide-source"><strong>Related work</strong> ${link(pollux,'Pollux · Qiao et al. (2021), OSDI 21')} · ${link('https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview','Dynamo Profiler / AIConfigurator')} · ${link('https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview','Dynamo Planner')} · ${link('https://docs.pytorch.org/docs/main/fsdp.html','PyTorch FSDP')} · ${link('https://doi.org/10.1145/3774904.3792953','llm-tuna')}</p>`,
    notes:'The proposal calls for a documented architecture, workload profiling, infrastructure discovery, recommendations, controlled benchmarks, an agent interface and a final report. Learned prediction depends on sufficient history and validation. Continuous tuning and multiple hosts are possible future extensions. Related work linked on the slide: Qiao et al. (2021), Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning, USENIX OSDI 21, pp. 1–18, plus NVIDIA Dynamo Profiler, AIConfigurator and Planner, PyTorch FSDP and ACM Web Conference 2026 llm-tuna.'
  }
];

export function renderCapstoneSlides() {
  const records = aixoraInvestment.architecture;
  return `<section class="aixora-deck" aria-label="AIXORA capstone presentation">
    <div class="aixora-deck-stage" tabindex="0" aria-label="Slide area. Use Left and Right to change slides.">
      ${slides.map((slide,index)=>`<article class="aixora-slide aixora-slide-${slide.layout}" aria-label="${index+1} of ${slides.length}. ${esc(slide.title)}"${index?' hidden':''}>
        <p class="aixora-slide-section">${esc(slide.section)}</p>
        ${slide.layout==='cover'?'':'<h2>'+esc(slide.title)+'</h2>'}
        <div class="aixora-slide-content">${slide.body}</div>
        <footer class="aixora-slide-folio"><span>AIXORA · Capstone</span>${slide.sources?'<span class="aixora-slide-folio-sources">'+slide.sources.map(([url,label])=>link(url,label)).join(' <span aria-hidden="true">/</span> ')+'</span>':''}<span>${String(index+1).padStart(2,'0')}</span></footer>
      </article>`).join('')}
    </div>
    <div class="aixora-deck-controls" aria-label="Slide controls">
      <button type="button" data-aixora-slide-prev disabled>Previous</button>
      <label><span>Slide</span><select aria-label="Go to slide">${slides.map((slide,i)=>`<option value="${i}">${i+1} / ${esc(slide.section)}</option>`).join('')}</select></label>
      <button type="button" data-aixora-slide-next>Next</button>
      <button type="button" data-aixora-present>Present</button>
      <span role="status" class="aixora-deck-status">1 of ${slides.length}</span>
    </div>
    <div class="aixora-deck-reference">
      <button type="button" data-aixora-reference="notes" aria-haspopup="dialog">Speaker notes</button>
      <button type="button" data-aixora-reference="inventory" aria-haspopup="dialog">Architecture inventory (${records.length})</button>
      <a href="${proposal}">Open the full proposal</a>
    </div>
    <dialog data-aixora-notes aria-labelledby="aixora-slide-notes-title">
      <header><h2 id="aixora-slide-notes-title">Speaker notes</h2><form method="dialog"><button autofocus>Close</button></form></header>
      <p>${esc(slides[0].notes)}</p>
    </dialog>
    <dialog data-aixora-inventory aria-labelledby="aixora-slide-inventory-title">
      <header><h2 id="aixora-slide-inventory-title">Architecture inventory</h2><form method="dialog"><button autofocus>Close</button></form></header>
      <dl>${records.map(record=>`<div data-component="${esc(record.id)}"><dt>${esc(record.originalTitle)}</dt><dd>${esc(record.reviewText??record.originalText)}</dd></div>`).join('')}</dl>
    </dialog>
    <template data-aixora-slide-notes>${slides.map(slide=>'<p>'+esc(slide.notes)+'</p>').join('')}</template>
  </section>`;
}

export function bindCapstoneSlides(deck) {
  const stage = deck.querySelector('.aixora-deck-stage');
  const slides = [...stage.querySelectorAll(':scope > article')];
  const notes = deck.querySelector('[data-aixora-slide-notes]')?.content.children;
  const select = deck.querySelector('select');
  const previous = deck.querySelector('[data-aixora-slide-prev]');
  const next = deck.querySelector('[data-aixora-slide-next]');
  const present = deck.querySelector('[data-aixora-present]');
  const status = deck.querySelector('[role="status"]');
  const view = deck.getRootNode();
  let index = 0;
  function show(requested) {
    const target = Math.max(0,Math.min(slides.length-1,requested));
    if (target===index) return;
    slides[index].hidden = true;
    index = target;
    slides[index].hidden = false;
    select.value = String(index);
    if ((index===0&&view.activeElement===previous)||(index===slides.length-1&&view.activeElement===next))stage.focus({preventScroll:true});
    previous.disabled = index===0;
    next.disabled = index===slides.length-1;
    if (notes) deck.querySelector('[data-aixora-notes] p').textContent = notes[index].textContent;
    status.textContent = (index+1)+' of '+slides.length;
  }
  previous.addEventListener('click',()=>show(index-1));
  next.addEventListener('click',()=>show(index+1));
  select.addEventListener('change',()=>show(Number(select.value)));
  for (const button of deck.querySelectorAll('[data-aixora-reference]')) {
    const dialog = deck.querySelector('[data-aixora-'+button.dataset.aixoraReference+']');
    button.addEventListener('click',()=>dialog.showModal());
  }
  deck.addEventListener('keydown',event=>{
    if (event.altKey||event.ctrlKey||event.metaKey||event.target.closest('select, a, dialog')) return;
    const targets = {ArrowLeft:index-1,ArrowRight:index+1,PageUp:index-1,PageDown:index+1,Home:0,End:slides.length-1};
    if (!Object.hasOwn(targets,event.key)) return;
    event.preventDefault();
    show(targets[event.key]);
  });
  present.hidden = !document.fullscreenEnabled;
  present.addEventListener('click',async()=>{
    try {
      if (view.fullscreenElement===deck) await document.exitFullscreen();
      else {
        await deck.requestFullscreen();
        stage.focus({preventScroll:true});
      }
    } catch {
      status.textContent = 'Full screen is unavailable. Use the slide controls here.';
    }
  });
  deck.addEventListener('fullscreenchange',()=>{
    const full = view.fullscreenElement===deck;
    present.textContent = full?'Exit full screen':'Present';
    if (!full) present.focus({preventScroll:true});
  });
  return show;
}

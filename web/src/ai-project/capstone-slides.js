import {escapeHtml as esc} from '../comparisons/table.js';
import {strataInitial,strataLetters} from './assets/aixora/cover-preview.js?v=20261108-cover-typography';
import {aixoraInvestment} from './assets/aixora/investment-note.js?v=20261108-submission-review';

const art = './assets/aixora/';
const visual = (file,style) => '<img class="aixora-slide-'+style+'" src="'+art+file+'" alt="">';
const mark = (file) => visual('classic-logos/'+file+'.svg','mark');
const proposal = '#view=projects&project=inference-autopilot';
const question = 'Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?';
const columns = (...sections) => '<div class="aixora-slide-columns">'+sections.join('')+'</div>';
const panel = (heading,body) => '<section class="aixora-slide-panel"><h3>'+heading+'</h3>'+body+'</section>';
const note = text => '<p class="aixora-slide-note">'+text+'</p>';
const lines = items => '<dl class="aixora-slide-lines">'+items.map(([term,copy])=>
  '<div><dt>'+term+'</dt><dd>'+copy+'</dd></div>').join('')+'</dl>';
const sequence = items => '<ol class="aixora-slide-sequence">'+items.map(([heading,copy])=>
  '<li><strong>'+heading+'</strong><span>'+copy+'</span></li>').join('')+'</ol>';
const link = (url,text) => '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(text)+'</a>';
const pollux = 'https://www.usenix.org/conference/osdi21/presentation/qiao';
const slides = [
  {
    section:'Capstone research proposal',
    title:'AIXORA',
    layout:'cover',
    body:`<img class="aixora-slide-cover-art" src="${art}cover-engraved-relief.png" alt="">
      <div class="aixora-slide-cover-copy">
        <div class="aixora-slide-wordmark" role="img" aria-label="AIXORA">${strataInitial}${strataLetters}</div>
        <p class="aixora-slide-deckline">Optimize AI infrastructure around workload requirements.</p>
        <p>AIXORA analyzes workloads and available computing resources, then recommends execution settings, parallelism strategies and GPU allocations for training, fine-tuning and inference.</p>
        <div class="aixora-slide-cover-pair"><span><strong>How it runs</strong>Settings and parallelism</span><span><strong>Where it runs</strong>Placement and allocation</span></div>
        <p class="aixora-slide-credit"><strong>Mohammad Abu Jafar</strong><br>MAAI Class of 2027, MBZUAI<br>Supervisor Prof. Manzoor Khan</p>
      </div>`,
    notes:'Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure. The capstone tests selected fine-tuning and inference workloads and keeps learned prediction conditional.'
  },
  {
    section:'Problem and hypotheses',
    title:'One plan for the workload and the GPUs',
    layout:'decision',
    body:`<p>A fine-tuning job shares GPUs with a chatbot. A plan can fit in memory and still miss the job’s deadline or the chatbot’s latency target.</p>
      <div class="aixora-slide-pairing">
        ${visual('problem-workload-gpu.png','decision-art')}
        <section><h3>How the work runs</h3><p>Compare batch size, precision and compatible data, tensor or pipeline parallelism, including FSDP where supported.</p></section>
        <span class="aixora-slide-pair-symbol" aria-hidden="true">+</span>
        <section><h3>Where the work runs</h3><p>Consider 2, 4 or 8 GPUs where feasible. Check available memory, GPU links and capacity reserved for the chatbot.</p></section>
        <p>Benchmark each feasible pair against the deadline, latency target and GPU-hours.</p>
      </div>
      <blockquote><span class="aixora-slide-label">Research question</span>${question}</blockquote>
      ${columns(
        panel('H1 / Joint optimization improves execution','<p>Choosing settings, parallelism and GPU allocation together can improve performance or GPU efficiency within workload targets.</p>'),
        panel('H2 / Agents improve recommendations','<p>With the same optimizer where feasible, agents can improve recommendation correctness or consistency.</p>'))}`,
    notes:'The device counts are illustrative candidates. The prototype screens incompatible setups and records the tested configuration, GPU IDs, evidence, trade-offs and reasons for selection or rejection. Native tuning may meet targets at lower overhead. Agent cost, inconsistency or integration effort could offset any gains.'
  },
  {
    section:'Architecture',
    title:'AIXORA recommends. Existing tools execute.',
    layout:'architecture',
    body:`${note('<strong>Inputs</strong> Workload targets and baseline, GPU memory and interconnects, current allocations and installed software.')}
      <div class="aixora-slide-architecture-map">
        ${panel('01 / Evaluate candidate plans',lines([
          ['Optimizer','Workload Profiler and inventory feed the Configuration and GPU Allocation Optimizers. Benchmark feasible pairs.'],
          ['Agents','Compute proposes setups, Reliability requests retests under shared load and Cost compares GPU-hours. The Master Orchestrator reconciles proposals.'],
          ['Approval','Check feasibility independently. If a check fails, search again. Require human approval for high-impact changes.']
        ]))}
        <span class="aixora-slide-handoff" aria-label="Approved plan">→</span>
        ${panel('02 / Run the approved plan',lines([
          ['Inference <span class="aixora-slide-marks">'+mark('dynamo')+mark('vllm')+'</span>','Gateway → optional Switchyard model selection and Dynamo worker routing → vLLM prefill and decode → answer.'],
          ['Training <span class="aixora-slide-marks">'+mark('kubernetes')+mark('pytorch')+'</span>','Slurm or Kubernetes → PyTorch/FSDP on assigned GPUs → model or checkpoint.'],
          ['GPU runtime','Both paths share a GPU pool with Linux, drivers, CUDA and NCCL. Placement assigns GPUs. Request routing selects workers.']
        ]))}
      </div>
      <div class="aixora-slide-feedback"><span aria-hidden="true">↺</span>${note('<strong>Evidence loop</strong> Latency, throughput, step time, memory, GPU-hours and failures inform the next recommendation.')}</div>`,
    notes:'Placement assigns GPUs to a plan. Per-request routing selects a worker. Docker, Kubernetes and Slurm support execution, while AIXORA’s Master Orchestrator coordinates its specialists and has a separate role from NVIDIA Dynamo Planner. Prediction requires validated data. The inventory retains all 51 source records.'
  },
  {
    section:'Evaluation',
    title:'Separate the value of joint search from agent coordination',
    layout:'study',
    body:`${columns(
      panel('Four comparison groups',`<ol class="aixora-slide-cohorts" type="A">
        <li><strong>Existing defaults</strong><span>Baseline for the fixed workload</span></li>
        <li><strong>Native tuning</strong><span>Established tools and tuning methods</span></li>
        <li><strong>AIXORA without agents</strong><span>Joint search against the three controls</span></li>
        <li><strong>AIXORA with agents</strong><span>Added value and overhead of coordination</span></li>
      </ol>`),
      panel('Within group C',`<ol class="aixora-slide-controls-grid">
        <li><strong>Settings-only tuning</strong><span>Keep GPUs fixed</span></li>
        <li><strong>Allocation-only tuning</strong><span>Keep settings fixed</span></li>
        <li><strong>Sequential tuning</strong><span>Settings first, then placement</span></li>
        <li><strong>Joint search</strong><span>Evaluate settings and placement together</span></li>
      </ol>`))}
      ${note('<strong>Match the conditions</strong> Use the same feasible starting plan, candidate space, quality target and GPU-hour budget within C. Match the optimizer, workload, model version, host and measurement method across C and D.')}
      <div class="aixora-slide-measures">
        ${visual('hypotheses-gpu-comparison.png','measures-art')}
        ${columns(
          panel('Workload outcomes','<p>Fine-tuning time and speed. Inference latency and throughput. GPU-hours and memory for both.</p>'),
          panel('Recommendation quality','<p>Feasibility, correctness, policy compliance and consistency. Report uncertainty, failures and full tuning overhead.</p>'))}
      </div>`,
    notes:'Repeat where feasible. Report cases with no improvement, resource cost per completed workload, and forecast accuracy only if prediction is implemented. Match workload and host conditions for the ablation as well. Performance and agent gains are hypotheses.'
  },
  {
    section:'Delivery plan',
    title:'Two benchmarks on one GPU host',
    layout:'delivery',
    body:`<div class="aixora-slide-testbed">
      <div><strong>8 × A100</strong><div class="aixora-slide-gpu-array" aria-hidden="true">${'<span></span>'.repeat(8)}</div></div>
      <div><h3>One host with NVIDIA A100 80GB GPUs</h3><p>Host access, model, dataset and numeric targets are provisional.</p></div>
      ${visual('cover-gpu-lab.png','testbed-art')}
      </div>
      ${columns(
        panel('Fine-tuning benchmark','<p>One language-model job with a fixed dataset, training-token count and held-out loss target.</p>'),
        panel('Inference benchmark','<p>Fixed request replay with a 95th-percentile latency target. Record GPU-hours for both benchmarks.</p>'))}
      ${sequence([
        ['Baseline','Profile the workloads, inventory the stack and record baseline measurements.'],
        ['Joint search','Build the feasibility checks and benchmark configuration and placement pairs.'],
        ['Agent coordination','Add the orchestrator, three specialists and approval safeguards.'],
        ['Evaluation','Deliver reproducible results, the prototype, architecture and final report.']
      ])}
      ${note('Prediction requires enough measured history and validation. New workloads and demand re-evaluation are conditional. Multi-host deployment is future work.')}`,
    notes:'The capstone delivers a working research prototype, documented architecture, workload profiling and discovery, recommendations, a controlled benchmark, an agent interface, reproducible results and a final report. Scheduler replacement and unrestricted autonomous changes are outside the initial scope.'
  },
  {
    section:'Related work and next steps',
    title:'What existing tools already solve',
    layout:'related',
    body:`<div class="aixora-slide-landscape">
      ${panel('Training',lines([
        [link(pollux,'Pollux'),'Jointly tunes training settings and GPU resources for goodput.'],
        [link('https://docs.pytorch.org/docs/stable/fsdp.html','PyTorch FSDP'),'Shards model state for memory-efficient distributed training.']
      ]))}
      ${panel('Inference',lines([
        [link('https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview','Dynamo Profiler / AIConfigurator'),'Profiles inference and recommends deployment configurations.'],
        [link('https://docs.nvidia.com/dynamo/dev/knowledge-base/modular-components/planner/overview','Dynamo Planner'),'Advises or adjusts serving capacity in response to traffic.'],
        [link('https://doi.org/10.1145/3774904.3792953','llm-tuna'),'Searches vLLM settings automatically.']
      ]))}
      </div>
      <div class="aixora-slide-synthesis">
        ${visual('motivation-gpu-benchmark.png','synthesis-art')}
        ${note('<strong>What AIXORA will test</strong> Can joint settings and placement recommendations improve training and inference outcomes on shared GPUs? Do agents improve those recommendations after overhead?')}
      </div>
      ${columns(
        panel('Capstone','<p>Test a single-host prototype that recommends plans and records the evidence for each decision.</p>'),
        panel('Future product','<p>Explore capacity planning, continuous re-optimization and governed deployment across hosts.</p>'))}
      <p class="aixora-slide-source"><strong>Pollux source</strong> Qiao et al. (2021), ${link(pollux,'Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning')}, USENIX OSDI 21, pp. 1–18.</p>`,
    notes:'These are examples from the proposal, not an exhaustive market inventory or a commitment to run all of them as baselines. Future product scope includes capacity planning, continuous re-optimization, multiple hosts and governed deployment. Further investment depends on reproducible benefit after overhead, a recurring need, manageable integration and buyer willingness to pay.'
  }
];

export function renderCapstoneSlides() {
  const records = aixoraInvestment.architecture;
  return `<section class="aixora-deck" aria-label="AIXORA capstone presentation">
    <div class="aixora-deck-stage" tabindex="0" aria-label="Slide area. Use Left and Right to change slides.">
      ${slides.map((slide,index)=>`<article class="aixora-slide aixora-slide-${slide.layout}" aria-label="${index+1} of ${slides.length}. ${esc(slide.title)}"${index?' hidden':''}>
        <p class="aixora-slide-section">${esc(slide.section)}</p>
        ${index?'<h2>'+esc(slide.title)+'</h2>':''}
        <div class="aixora-slide-content">${slide.body}</div>
        <footer class="aixora-slide-folio"><span>${index?'AIXORA':'November 2026'}</span><span>${String(index+1).padStart(2,'0')}</span></footer>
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
  const slides = [...stage.querySelectorAll('article')];
  const notes = deck.querySelector('[data-aixora-slide-notes]').content.children;
  const select = deck.querySelector('select');
  const previous = deck.querySelector('[data-aixora-slide-prev]');
  const next = deck.querySelector('[data-aixora-slide-next]');
  const present = deck.querySelector('[data-aixora-present]');
  const status = deck.querySelector('[role="status"]');
  let index = 0;
  function show(requested) {
    const target = Math.max(0,Math.min(slides.length-1,requested));
    if (target===index) return;
    slides[index].hidden = true;
    index = target;
    slides[index].hidden = false;
    select.value = String(index);
    if ((index===0&&document.activeElement===previous)||(index===slides.length-1&&document.activeElement===next))stage.focus({preventScroll:true});
    previous.disabled = index===0;
    next.disabled = index===slides.length-1;
    deck.querySelector('[data-aixora-notes] p').textContent = notes[index].textContent;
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
      if (document.fullscreenElement===deck) await document.exitFullscreen();
      else {
        await deck.requestFullscreen();
        stage.focus({preventScroll:true});
      }
    } catch {
      status.textContent = 'Full screen is unavailable. Use the slide controls here.';
    }
  });
  deck.addEventListener('fullscreenchange',()=>{
    const full = document.fullscreenElement===deck;
    present.textContent = full?'Exit full screen':'Present';
    if (!full) present.focus({preventScroll:true});
  });
}

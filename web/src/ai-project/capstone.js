// Separate capstone design supplied by Abu Jafar. This reader executes no infrastructure work.
export const capstoneArchitecture = {
  title: 'Agentic Inference Autopilot',
  edition: 'Final Startup System Architecture | Version 3.1',
  introduction: 'An autonomous, requirements-aware AI inference infrastructure optimization platform that analyzes application workloads, predicts future demand, intelligently selects serving configurations, optimizes GPU allocation, and continuously improves performance, reliability, quality, and cost.',
  positioning: 'The platform operates as a vendor-neutral intelligence and orchestration layer above existing AI infrastructure, integrating technologies such as NVIDIA Dynamo, Switchyard, vLLM, TensorRT-LLM, and Kubernetes.',
  objective: 'Its core objective is to convert application requirements into continuously optimized, evidence-backed inference infrastructure decisions.',
  stages: [
    {title: 'Application & customer requirements', short: 'Requirements', cards: [
      ['Requirements Registry & Workload Specifications', 'Models • Users • Latency • Quality • Throughput • SLOs • Budgets • Deployment constraints']
    ]},
    {title: 'Agentic control plane', short: 'Control plane', cards: [
      ['Master Orchestrator / Agent Planner', 'Understands requirements • Delegates tasks • Coordinates agents • Resolves conflicting decisions'],
      ['DevOps Agent', 'Serving configurations, resource placement, routing and scaling proposals'],
      ['Reliability Agent', 'SLO protection, fault detection, recovery and infrastructure plans'],
      ['Cost Agent', 'Token economics, GPU-hours, budgets and quality-cost trade-offs']
    ], result: 'Agents analyze, use shared services and submit evidence-backed proposals'},
    {title: 'Shared intelligence & optimization services', short: 'Intelligence services', cards: [
      ['Workload Profiler', 'Request arrival patterns • Input/output token lengths • Concurrency • Queue depth • Prefill/decode profiles • KV cache behavior'],
      ['Predictive Intelligence Engine', 'Learned workload forecasts • Required GPU capacity • Expected latency and throughput • Configuration performance estimates • Prediction uncertainty'],
      ['Configuration Optimizer', 'Engine, batching, quantization, replicas, tensor/pipeline parallelism, prefill/decode layout'],
      ['GPU Allocation Optimizer', 'Workload placement, GPU assignment, pooling, resource sharing and capacity reservations'],
      ['GPU Resource Inventory & Topology', 'GPU models • VRAM • Availability • Allocations • NVLink / InfiniBand topology • Driver and runtime compatibility']
    ]},
    {title: 'Configuration evaluation & decision engine', short: 'Evaluate & decide', cards: [
      ['Candidate Configuration Generation', 'Config A • Config B • Config C • Valid hardware / software combinations'],
      ['Benchmarking & What-If Simulation', 'TTFT • ITL • Goodput • GPU-hours • Cost • Quality • Reliability'],
      ['Policy Arbitration & Configuration Ranking', 'Compare candidate outcomes • Reject unsafe options • Select recommendations']
    ]},
    {title: 'Governed execution & deployment', short: 'Governed deployment', cards: [
      ['Security, Permissions & Guardrails', 'Scoped tools • Approved actions • SLO/budget constraints • Runbooks • Change history'],
      ['Approval & Change Management', 'Infrastructure plan/diff • Dry-run validation • Human approval for high-risk changes'],
      ['Deployment Controller', 'Git • Terraform/Pulumi • Docker • Kubernetes or controlled local runtime • Canary rollout • Rollback']
    ], result: 'Approved changes configure the live platform'},
    {title: 'Live inference data plane', short: 'Inference data plane', cards: [
      ['Client Applications → API Gateway', 'Authentication • Admission • Rate limits • Timeouts • Retries / circuit breakers'],
      ['Model Router: NVIDIA Switchyard', 'Select eligible model according to quality, task difficulty and cost'],
      ['Worker Router: NVIDIA Dynamo', 'Choose serving worker using KV cache locality, queue load and health'],
      ['Inference Serving Engines', 'vLLM • TensorRT-LLM', 'Continuous batching • KV-cache management • Model parallelism • Quantization'],
      ['Aggregated Serving', 'Prefill + Decode on the same serving workers'],
      ['Disaggregated Serving', 'Separate Prefill and Decode workers, with KV transfer']
    ]},
    {title: 'Physical GPU infrastructure', short: 'GPU infrastructure', cards: [
      ['Initial experimental testbed: gpu-02, 8 × NVIDIA A100 80GB', 'GPU compute • VRAM • Model weights • KV cache • Hardware interconnects']
    ], result: 'Generated tokens stream back to the client'},
    {title: 'Observability, data & continuous learning', short: 'Observe & improve', cards: [
      ['Telemetry & Monitoring', 'Request traces • Tokens • Queues • GPU utilization • VRAM • TTFT/ITL • SLOs • Failures'],
      ['Historical Workload & Experiment Store', 'Requirements • Workload traces • Configurations • Decisions • Predictions • Outcomes'],
      ['Prediction Model Training & Validation', 'Demand forecasting • Resource estimation • Performance prediction • Drift monitoring'],
      ['Evaluation & Continuous Improvement', 'Baseline benchmarking • Incident replay • Regression tests • Prediction accuracy • Decision quality']
    ], result: 'Feedback → Workload Profiler → Predictive Intelligence → Agents → Re-optimization'}
  ]
};

const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
export const capstonePagePlan = [[0], [1, 2], [3, 4], [5, 6], [7]];

export function renderCapstone() {
  const data = capstoneArchitecture;
  const stage = index => {
    const item = data.stages[index];
    return `<section class="chunk" data-capstone-stage="${index + 1}"><div class="eyebrow">Stage ${String(index + 1).padStart(2, '0')} / Complete architecture mind map</div><h2 id="capstone-stage-${index + 1}" tabindex="-1">${esc(item.title)}</h2>
      <div class="table-wrap"><table class="two"><thead><tr><th scope="col">Component</th><th scope="col">Responsibilities &amp; signals</th></tr></thead><tbody>${item.cards.map(([title, description, detail]) => `<tr><td>${esc(title)}</td><td>${esc(description)}${detail ? `<p>${esc(detail)}</p>` : ''}</td></tr>`).join('')}</tbody></table></div>
      ${index === 6 ? `<div class="gpu-row" aria-label="Eight GPU testbed">${Array.from({length: 8}, (_, gpu) => `<span>GPU ${gpu}</span>`).join('')}</div>` : ''}
      ${item.result ? `<p class="boundary">${esc(item.result)}</p>` : ''}
      ${index === 7 ? '<a class="feedback" href="#capstone-stage-3" data-capstone-jump="3">↻ Return to shared intelligence &amp; optimization services</a>' : ''}
    </section>`;
  };
  const overview = `<nav class="architecture-overview" aria-label="Complete architecture mind map">${data.stages.map((item,index)=>`<a href="#capstone-stage-${index+1}" data-capstone-jump="${index+1}"><span>${String(index+1).padStart(2,'0')}</span>${esc(item.short)}${index<7?'<span aria-hidden="true">↓</span>':'<span aria-hidden="true">↻ 03</span>'}</a>`).join('')}</nav>`;
  const opening = `<section class="chunk capstone-opening"><div class="eyebrow">Capstone / Startup system architecture</div><h1>${esc(data.title)}</h1><p class="lead">${esc(data.edition)}</p><p class="small">Mohammad Abu Jafar</p><div class="cover-rule"></div><p class="abstract">${esc(data.introduction)}</p><p>${esc(data.positioning)}</p><p class="question">${esc(data.objective)}</p><p class="note">Design specification · Integrations and gpu-02 availability remain unverified.</p>${overview}</section>`;
  return `<main class="sheets" aria-label="Agentic Inference Autopilot architecture">${capstonePagePlan.map((indices, page) => `<article class="sheet" id="capstone-page-${page + 1}" aria-label="Capstone page ${page + 1} of ${capstonePagePlan.length}"><header class="run-head"><strong>Capstone</strong><span>AGENTIC INFERENCE AUTOPILOT <span class="edition">/ V3.1</span></span></header><div class="page-body">${page === 0 ? opening : ''}${indices.map(stage).join('')}</div><footer class="folio"><span>MOHAMMAD ABU JAFAR / ARCHITECTURE V3.1</span><span class="number">${String(page + 1).padStart(2, '0')} <span class="edition">/ ${capstonePagePlan.length}</span></span></footer></article>`).join('')}</main>`;
}

export function mountCapstoneView(root) {
  const host = root.querySelector('[data-capstone-document]');
  if (!host) return {activate() {}};
  const shadow = host.attachShadow({mode: 'open'});
  const base = new URL('./assets/publication-v3.1-r3/publication.css', import.meta.url);
  shadow.innerHTML = `<link rel="stylesheet" href="${base.href}"><link rel="stylesheet" href="${new URL('./capstone-paper.css', import.meta.url).href}">${renderCapstone()}`;
  let frame = 0;
  function measure() {
    if (!host.clientWidth || host.closest('[role="tabpanel"]').hidden) return;
    const width = parseFloat(getComputedStyle(shadow.querySelector('.sheet')).width);
    const scale = Math.min(1, host.clientWidth / width);
    host.style.setProperty('--assignment-screen-scale', String(scale));
    const errors = [];
    for (const [index, page] of [...shadow.querySelectorAll('.sheet')].entries()) {
      const body = page.querySelector('.page-body'), bounds = body.getBoundingClientRect();
      const overflow = [...body.querySelectorAll('*')].some(node => {
        const box = node.getBoundingClientRect();
        return box.width && box.height && (box.bottom > bounds.bottom + .7 || box.right > bounds.right + .7);
      });
      page.dataset.overflow = String(overflow);
      if (overflow) errors.push(index + 1);
    }
    host.dataset.pageCount = String(capstonePagePlan.length);
    host.dataset.layoutErrors = JSON.stringify(errors);
    root._proposalReader?.refresh();
  }
  function activate(section) {
    if (section !== 'inference-autopilot') return;
    cancelAnimationFrame(frame); frame = requestAnimationFrame(measure);
  }
  function jump(event) {
    const link = event.target.closest('[data-capstone-jump]');
    if (!link) return;
    event.preventDefault(); event.stopImmediatePropagation();
    const target = shadow.getElementById('capstone-stage-' + Number(link.dataset.capstoneJump));
    if (!target) return;
    target.focus({preventScroll: true});
    const appBottom = document.querySelector('#workspace-header')?.getBoundingClientRect().bottom || 0;
    const offset = appBottom + (root.dataset.freezeHeader === 'true' ? root.querySelector('.sourcing-header').getBoundingClientRect().height : 0) + 20;
    window.scrollTo({top: Math.max(0, target.getBoundingClientRect().top + window.scrollY - offset), behavior: 'instant'});
    root._proposalReader?.refresh();
  }
  root.addEventListener('click', jump);
  shadow.addEventListener('click', jump);
  for (const style of shadow.querySelectorAll('link')) style.addEventListener('load', async () => {await document.fonts.ready;activate(root.dataset.activePanel);});
  const resize = new ResizeObserver(() => activate(root.dataset.activePanel)); resize.observe(host);
  document.fonts.ready.then(() => activate(root.dataset.activePanel));
  return {activate};
}

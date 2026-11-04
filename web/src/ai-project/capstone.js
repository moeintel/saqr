import {renderCapstoneDiagram} from './capstone-diagram.js?v=20261104-elegant-mindmap';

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

const headerEscape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
export function renderCapstoneHeader() {
  return `<p class="capstone-header-edition">${headerEscape(capstoneArchitecture.edition)}</p><p class="capstone-header-description">${headerEscape(capstoneArchitecture.introduction)}</p>`;
}

export function renderCapstone() {
  return `<article class="capstone-document" aria-label="Agentic Inference Autopilot · One A4 architecture">
    <div class="capstone-reader-tools"><span>Complete architecture · One A4</span><a href="/src/ai-project/assets/capstone-v3.1/architecture.svg" target="_blank" rel="noopener">Open editable A4 diagram ↗</a></div>
    <figure class="capstone-sheet" aria-label="Complete architecture on one A4 page">${renderCapstoneDiagram(capstoneArchitecture)}</figure>
    <aside class="capstone-node-detail" id="capstone-node-detail" role="tooltip" hidden><strong></strong><p></p></aside>
  </article>`;
}

export function mountCapstoneView(root) {
  const introduction=root.querySelector('[data-inference-introduction]');
  if(introduction)introduction.innerHTML=renderCapstoneHeader();
  const host = root.querySelector('[data-capstone-document]');
  if (!host) return {activate() {}};
  const shadow = host.attachShadow({mode: 'open'});
  const base = new URL('./assets/publication-v3.1-r3/publication.css', import.meta.url);
  shadow.innerHTML = `<link rel="stylesheet" href="${base.href}"><link rel="stylesheet" href="${new URL('./capstone-paper.css?v=20261104-elegant-mindmap', import.meta.url).href}">${renderCapstone()}`;
  const detail=shadow.querySelector('.capstone-node-detail');
  function hideDetail(){detail.hidden=true;}
  function showDetail(event){
    const node=event.target.closest?.('[data-capstone-node]');
    if(!node){hideDetail();return;}
    detail.style.borderColor=node.dataset.capstoneTone;
    detail.querySelector('strong').textContent=node.dataset.capstoneTitle;
    detail.querySelector('p').textContent=node.dataset.capstoneDetail;
    detail.hidden=false;
    const box=node.getBoundingClientRect(),width=Math.min(400,window.innerWidth-32);
    detail.style.width=width+'px';
    detail.style.left=Math.max(16,Math.min(box.left,window.innerWidth-width-16))+'px';
    detail.style.top=Math.max(16,Math.min(box.bottom+8,window.innerHeight-detail.offsetHeight-16))+'px';
  }
  shadow.addEventListener('pointerover',showDetail);
  shadow.addEventListener('pointerout',event=>{if(!event.relatedTarget?.closest?.('[data-capstone-node]'))hideDetail();});
  shadow.addEventListener('focusin',showDetail);
  shadow.addEventListener('focusout',hideDetail);
  shadow.addEventListener('keydown',event=>{if(event.key==='Escape')hideDetail();});
  const releaseAnchor=()=>{root._capstoneAnchor=null;root._proposalReader?.refresh();};
  root.addEventListener('wheel',releaseAnchor,{passive:true});
  root.addEventListener('keydown',event=>{if(['PageUp','PageDown','Home','End','ArrowUp','ArrowDown'].includes(event.key))releaseAnchor();});
  let frame = 0;
  function measure() {
    if (!host.clientWidth || host.closest('[role="tabpanel"]').hidden) return;
    const diagram=shadow.querySelector('[data-capstone-diagram]');
    const errors=[];
    for(const node of diagram.querySelectorAll('[data-capstone-node]')){
      const box=node.querySelector('rect').getBoundingClientRect();
      for(const text of node.querySelectorAll('text')){
        const span=text.getBoundingClientRect();
        if(span.left<box.left-1||span.right>box.right+1||span.top<box.top-1||span.bottom>box.bottom+1)errors.push(node.dataset.capstoneNode);
      }
    }
    host.dataset.diagramCount='1';
    host.dataset.pageCount='1';
    host.dataset.layoutErrors=JSON.stringify([...new Set(errors)]);
    root._proposalReader?.refresh();
  }
  function activate(section) {
    if (section !== 'inference-autopilot') return;
    cancelAnimationFrame(frame); frame = requestAnimationFrame(measure);
  }
  function jump(event) {
    const link = event.target.closest('[data-capstone-jump]');
    if (!link) return;
    event.preventDefault(); event.stopImmediatePropagation();hideDetail();
    const target = shadow.getElementById('capstone-stage-' + Number(link.dataset.capstoneJump));
    if (!target) return;
    root._capstoneAnchor=target;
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

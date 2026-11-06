import {architectureInventory,esc} from './architecture.js';

// A4 display copy consolidates repeated fields. The full inventory remains exact
// in architecture.js; the review panel exposes source and display copy together.
const copy={
  'req-inference':['Inference · chatbot / RAG','User concurrency, demand, latency / throughput / quality.'],
  'req-training':['Training / fine-tuning','Model, dataset, memory, deadline, fixed-task completion.'],
  'req-infrastructure':['Infrastructure','GPU capacity / VRAM, topology, busy jobs, installed stack, priorities.'],
  master:['Master Orchestrator','Reconciles objectives + evidence-backed proposals.'],
  compute:['Compute Agent','Configuration / parallelism, placement / performance.'],
  reliability:['Reliability Agent','Health / failures, recovery / operational risk.'],
  cost:['Cost Agent','Resource use / GPU-hours / efficiency.'],
  profiler:['Workload Profiler','Requirements, behavior + baseline above.'],
  inventory:['HW / SW Inventory','Available resources, current load + allocations.'],
  'config-optimizer':['Configuration / Parallelism Optimizer','Framework, batch, precision, memory management / sharding, replication; TP / DP / PP / FSDP.'],
  'allocation-optimizer':['GPU Allocation Optimizer','2 / 4 / 8 GPUs; links, shared loads, reservations.'],
  predictor:['Predictive Estimates · optional','Only with sufficient data and validation; see future estimates below.'],
  'profile-step':['1 · Profile','Requirements + workload / inventory baseline.'],
  'joint-step':['2 · Joint search','Finite HOW + WHERE pairs; reject infeasible / incompatible choices.'],
  'benchmark-step':['3 · Benchmark','Speed, memory, GPU-hours, quality / failures.'],
  'decide-step':['4 · Recommend','Feasible choice; log tests / rejections, reasons, results, evidence / trade-offs.'],
  'example-inference':['Inference / vLLM','TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1'],
  'example-training':['Training / PyTorch','DP | FSDP | TP / PP when supported'],
  'example-placement':['GPU placement','2 / 4 / 8 GPUs | topology | shared loads'],
  'independent-validation':['Independent validation','Feasibility / operational checks; failure → search. Human approval for high-impact changes.'],
  'approved-plan':['Approved plan','Native tools execute the configuration + resource plan. Prototype: recommendation mode.'],
  'inference-app':['L1 · Application','Chatbot / RAG question'],
  gateway:['L2 · Gateway','Request access'],
  'model-router':['Switchyard (opt.)','Model selection'],
  'worker-router':['Dynamo (opt.)','Worker selection'],
  'inference-engine':['L3 · vLLM','Prefill + decode'],
  'training-app':['L1 · Application','Research model + dataset'],
  'training-submit':['L2 / L4 · Submission','Slurm / Kubernetes: queue + GPU request'],
  'training-engine':['L3 · PyTorch / FSDP','Forward + backward'],
  fleet:['L6 · Shared GPU fleet','1 node · 8 × NVIDIA A100 80GB; planned, subject to approved access / resource availability.'],
  'fleet-policy':['Shared capacity / job priorities','Reservations protect other workloads. GPU placement ≠ per-request worker routing.'],
  'inference-output':['Returns','Answer → client'],
  'training-output':['Saves','Model / checkpoint'],
  'support-l4':['L4 · Workers / jobs','Docker / Kubernetes / Slurm'],
  'support-l5':['L5 · GPU runtime','Linux / NVIDIA drivers / CUDA / NCCL'],
  observe:['Observe','TTFT, throughput, step time, VRAM, GPU-hours, failures / outcomes.'],
  record:['Record','Workload, tested setup, GPU IDs, results, configurations + agent decisions.'],
  reevaluate:['Re-evaluate','Evidence → next governed recommendation; continuous automation later.'],
  'study-default':['A · Default / current','Baseline'],
  'study-native':['B · Native / conventional','Tools / manual tuning'],
  'study-no-agents':['C · AIXORA − agents','Optimizer value'],
  'study-agents':['D · AIXORA + agents','Additional agent value'],
  'study-matching':['Matched protocol','Same underlying optimizer where possible; comparable workloads / model versions / hardware / measurements. Repeat where feasible. Report uncertainty, failures / no improvement and full profiling / benchmark overhead.'],
  'future-serving':['Serving','vLLM / SGLang / TensorRT-LLM'],
  'future-training':['Training','PyTorch FSDP / DeepSpeed / Megatron Core'],
  'future-coordination':['Coordination','NVIDIA Dynamo; AIXORA Master Orchestrator ≠ Dynamo Planner.'],
  'future-fit':['Technology','Tune installed tools first. Retain / propose migration by performance, compatibility, migration effort, reliability, risk + cost.'],
  'future-learning':['Prediction · conditional','Train with enough history; demand / GPU need, execution time / candidate performance; validate against actuals.'],
  'future-scale':['Scale','Multiple servers / clusters / clouds; outside the capstone.'],
  'future-safety':['Governed autonomy','Safety limits, rollback / recovery; no unrestricted capstone production changes.'],
  'research-claim':['Hypothesis','Joint configuration + parallelism + GPU allocation beats meaningful baselines; measure agent value separately. Superiority is unproven.']
};
export const portraitInventory=architectureInventory.map(i=>({...i,originalTitle:i.title,originalText:i.text,title:copy[i.id][0],text:copy[i.id][1]}));
const lookup=Object.fromEntries(portraitInventory.map(i=>[i.id,i]));
const detail=(id,cls='')=>{const i=lookup[id];return `<div class="portrait-detail ${cls}" data-arch="${id}"><strong>${esc(i.title)}</strong> <p>${esc(i.text)}</p></div>`;};
const row=ids=>ids.map(id=>detail(id)).join('');
const heading=(n,title,description='')=>`<header class="portrait-stage-heading"><span>${n}</span><h3>${title}</h3>${description?`<p>${description}</p>`:''}</header>`;
const arrow=label=>`<div class="portrait-connector"><span aria-hidden="true">↓</span><small>${label}</small></div>`;
export function renderPortraitArchitecture(){return `<div class="portrait-map" data-core="profile joint roles services feasibility governance execution prediction workloads testbed validation metrics roadmap scope">
  <section class="portrait-stage" id="map-requirements">${heading('01','Customer requirements + infrastructure')}
    <div class="portrait-inputs">${row(['req-inference','req-training','req-infrastructure'])}</div>
  </section>
  ${arrow('Requirements and constraints guide the management path')}
  <section class="portrait-stage portrait-control">${heading('02','AIXORA control plane','Slower management path · recommendation mode')}
    <div class="portrait-control-grid"><div class="portrait-agents">${detail('master')}<span class="portrait-parent-arrow" aria-hidden="true">↓</span><div class="portrait-agent-list">${row(['compute','reliability','cost'])}</div></div>
    <div class="portrait-services"><span class="portrait-label">FIVE SHARED SERVICES · NOT EXTRA AGENTS</span>${row(['profiler','inventory','config-optimizer','allocation-optimizer','predictor'])}</div></div>
    <div class="portrait-process">${['profile-step','joint-step','benchmark-step','decide-step'].map((id,n)=>`${n?'<span class="portrait-flow-arrow" aria-hidden="true">→</span>':''}${detail(id)}`).join('')}</div>
    <div class="portrait-examples"><span class="portrait-label">ILLUSTRATIVE COMPATIBLE CHOICES</span><div>${row(['example-inference','example-training','example-placement'])}</div></div>
    <div class="portrait-approval">${detail('independent-validation')}${detail('approved-plan')}</div>
  </section>
  ${arrow('Approved configuration + resource plan → existing execution tools')}
  <section class="portrait-stage portrait-execution">${heading('03','Two native execution paths → one GPU pool','Existing tools run the work')}
    <div class="portrait-path"><span class="portrait-label">A / FAST INFERENCE REQUEST PATH</span><div class="portrait-inference">${['inference-app','gateway','model-router','worker-router','inference-engine'].map((id,n)=>`${n?'<span class="portrait-flow-arrow" aria-hidden="true">→</span>':''}${detail(id)}`).join('')}<a href="#map-gpus" class="portrait-pool-link" aria-label="Inference work executes on L6 shared GPUs">→ L6</a></div>${detail('inference-output','portrait-output')}</div>
    <div class="portrait-path"><span class="portrait-label">B / TRAINING OR FINE-TUNING JOB</span><div class="portrait-training">${['training-app','training-submit','training-engine'].map((id,n)=>`${n?'<span class="portrait-flow-arrow" aria-hidden="true">→</span>':''}${detail(id)}`).join('')}<a href="#map-gpus" class="portrait-pool-link" aria-label="Training work executes on L6 shared GPUs">→ L6</a></div>${detail('training-output','portrait-output')}</div>
    <div class="portrait-fleet" id="map-gpus">${detail('fleet')}<div class="portrait-gpus" aria-label="GPU devices G0 through G7">${Array.from({length:8},(_,i)=>`<span>G${i}</span>`).join('')}</div>${detail('fleet-policy')}</div>
    <div class="portrait-support"><span class="portrait-label">SUPPORTING LAYERS · NOT REQUEST HOPS</span>${row(['support-l4','support-l5'])}</div>
  </section>
  ${arrow('Execution telemetry and measured outcomes')}
  <section class="portrait-stage portrait-learning">${heading('04','Measure, record & re-evaluate')}
    <div class="portrait-feedback">${row(['observe','record','reevaluate'])}</div><a class="feedback-return" href="#map-requirements">↑ Evidence returns to 01 / Profile · governance remains binding</a>
  </section>
  <section class="portrait-study"><span class="portrait-label">PLANNED RESEARCH COMPARISONS · NO COMPLETED-RESULT CLAIM</span><div class="portrait-study-arms">${row(['study-default','study-native','study-no-agents','study-agents'])}</div>${detail('study-matching')}</section>
  <aside class="portrait-horizon"><span class="portrait-label">PRODUCT HORIZON · SEPARATE FROM THE CORE CAPSTONE</span><div class="portrait-future-grid"><section>${row(['future-serving','future-training','future-coordination','future-fit'])}</section><section>${row(['future-learning','future-scale','future-safety'])}</section></div></aside>
  <div class="portrait-claim">${detail('research-claim')}</div>
</div>`;}

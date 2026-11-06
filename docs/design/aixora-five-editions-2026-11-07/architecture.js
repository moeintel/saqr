// A content inventory, not a claim that the proposed system is implemented.
// PDF = the user's one-page AIXORA_Proposal_Aligned_Journey_Map_A4.pdf.
// Manuscript = the preserved AIXORA proposal, sections named below.
const inventory=[];
function item(id,title,text,source='PDF',treatment='Restored'){
  const value={id,title,text,source,treatment};inventory.push(value);return value;
}
export const map={
  requirements:[
    item('req-inference','Inference · student chatbot / RAG','Fast response, user concurrency, latency and quality targets.'),
    item('req-training','Training · research fine-tuning','Model, dataset, deadline, memory and fixed-task completion.'),
    item('req-infrastructure','Constraints · existing software + GPUs','Available devices, topology, busy jobs, installed stack and workload priorities.')
  ],
  orchestrator:item('master','Master Orchestrator','Coordinates competing objectives through shared tools and evidence-backed agent proposals.','PDF; manuscript §5.4'),
  agents:[
    item('compute','Compute Agent','Configuration, parallelism, placement and execution performance.','PDF; manuscript §5.4'),
    item('reliability','Reliability Agent','Health, failures, recovery requirements and operational risk.','PDF; manuscript §5.4'),
    item('cost','Cost Agent','GPU-hours, computing resource use and efficiency.','PDF; manuscript §5.4')
  ],
  services:[
    item('profiler','Workload Profiler','Model, workload type, data, demand, latency/deadline/quality, memory needs and baseline.','PDF; manuscript §5.1, §6.B'),
    item('inventory','Hardware / Software Inventory','GPU capacity, VRAM, topology, installed runtimes, current load and allocations.','PDF; manuscript §5.3, §6.B'),
    item('config-optimizer','Configuration & Parallelism Optimizer','Framework settings, batch, precision, memory management, sharding, replication and TP / DP / PP / FSDP.','PDF; manuscript §5.2, §6.B'),
    item('allocation-optimizer','GPU Placement & Allocation Optimizer','Which 2 / 4 / 8 GPUs; links, shared loads, job priorities and resource reservations.','PDF; manuscript §5.3, §7.2'),
    item('predictor','Predictive Estimates · conditional','Demand, resource need, execution time and candidate performance; use only after sufficient data and validation.','PDF; manuscript §5.6, §6.C','Qualified')
  ],
  decisions:[
    item('profile-step','1 · Profile & discover','Establish workload requirements, infrastructure constraints and baseline.'),
    item('joint-step','2 · Joint HOW + WHERE search','Generate finite paired candidates; reject incompatible or infeasible combinations.','PDF; manuscript §5.2–5.5'),
    item('benchmark-step','3 · Benchmark & compare','Measure speed, latency/throughput, memory, GPU-hours, quality and failures.','PDF; manuscript §5.5, §9'),
    item('decide-step','4 · Explain & recommend','Record tested choices, results, rejection reasons and trade-offs; select a feasible option.','PDF; manuscript §5.5')
  ],
  examples:[
    item('example-inference','Inference / vLLM','TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1'),
    item('example-training','Training / PyTorch','DP | FSDP | TP / PP when supported'),
    item('example-placement','GPU placement','2 / 4 / 8 GPUs | topology | shared loads')
  ],
  validation:item('independent-validation','Independent validation → human approval','Independent feasibility / operational checks. Human approval for high-impact changes. Failed checks → candidate search.','Manuscript §5.4, §6.B','Restored safeguard'),
  plan:item('approved-plan','Approved configuration + resource plan','Native tools implement approved plans. Prototype authority: recommendation mode.','PDF; manuscript §5.4, §6.B','Qualified'),
  inference:[
    item('inference-app','L1 · Application','Chatbot / RAG → user question'),
    item('gateway','L2 · Access gateway','Request access and routing entry'),
    item('model-router','Optional · Switchyard','Selects an eligible model'),
    item('worker-router','Optional · Dynamo routing','Selects a serving worker'),
    item('inference-engine','L3 · vLLM execution','Worker runs prefill + decode')
  ],
  training:[
    item('training-app','L1 · Application','Research job → model + dataset'),
    item('training-submit','L2 / L4 · Submission','Slurm / Kubernetes → queue + GPU request'),
    item('training-engine','L3 · PyTorch / FSDP','Training / fine-tuning → forward + backward')
  ],
  fleet:item('fleet','L6 · Shared GPU fleet','One node · 8 × NVIDIA A100 80GB. Planned testbed; subject to approved access and resource availability.','PDF; manuscript §10','Qualified'),
  fleetPolicy:item('fleet-policy','Shared capacity + job priorities','Placement and reservations respect current workloads; GPU allocation is not per-request worker routing.','PDF; manuscript §5.3, §7.2','Clarified'),
  inferenceOutput:item('inference-output','Inference result','Generated answer returns to the client.'),
  trainingOutput:item('training-output','Training result','Trained model / checkpoint is saved.'),
  supporting:[
    item('support-l4','L4 · Worker & job management','Docker / Kubernetes / Slurm manage workers and jobs; these are supporting layers, not request hops.'),
    item('support-l5','L5 · GPU compute foundation','Linux / NVIDIA drivers / CUDA / NCCL enable GPU compute; these are supporting layers, not request hops.')
  ],
  feedback:[
    item('observe','Observe','TTFT, throughput, step time, VRAM, GPU-hours, failures and workload outcomes.'),
    item('record','Record','Workload + tested setup + GPU IDs + outcomes + configuration history + agent decisions.','PDF; manuscript §5.5, §6.C'),
    item('reevaluate','Re-evaluate','Measured evidence returns to profiling and the next governed recommendation; continuous automation is later.','PDF; manuscript §5.6, §10','Qualified')
  ],
  study:[
    item('study-default','A · Existing / default','Establish baseline performance.'),
    item('study-native','B · Native / conventional','Compare established tools and manual tuning.'),
    item('study-no-agents','C · AIXORA without agents','Measure joint optimizer contribution.'),
    item('study-agents','D · AIXORA with agents','Isolate additional agent contribution.')
  ],
  matching:item('study-matching','Matched research protocol · not a live-request stage','Use the same underlying optimizer wherever possible; comparable workloads, model versions, hardware and measurements. Repeat where feasible; report uncertainty, failed/no-improvement cases and full profiling/benchmark overhead.','Manuscript §9','Restored safeguard'),
  future:[
    item('future-serving','Compatible serving options','vLLM / SGLang / TensorRT-LLM'),
    item('future-training','Compatible training options','PyTorch FSDP / DeepSpeed / Megatron Core'),
    item('future-coordination','Coordination is distinct','For example, NVIDIA Dynamo. The AIXORA Master Orchestrator is not NVIDIA Dynamo Planner.','PDF; manuscript §13','Clarified'),
    item('future-fit','Best-fit technology choice','Tune installed technology first. Compare compatible stacks later; retain or propose migration using measured performance, compatibility, migration effort, reliability, risk and cost.','PDF; manuscript §7.5','Qualified'),
    item('future-learning','Predictive learning · optional / later','Train with enough real history; forecast demand / GPU need, estimate execution time / candidate performance, and validate against actuals.','PDF; manuscript §5.6'),
    item('future-scale','Autonomy + scale · future','Multiple servers / clusters; wider cloud environments are future illustrations, not capstone requirements.','PDF; manuscript §14','Qualified'),
    item('future-safety','Governed future changes','Safety limits, rollback and recovery; controlled autonomous deployment is future work. No unrestricted capstone production changes.','PDF; manuscript §10, §14','Qualified')
  ],
  claim:item('research-claim','Research claim to test','Joint configuration + parallelism + GPU placement should improve outcomes against meaningful baselines, with agent value measured separately. Superiority remains a hypothesis.','PDF; manuscript §3, §9, §12','Qualified')
};
export {inventory as architectureInventory};
export const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const mark=(i,cls='')=>`<div class="arch-detail ${cls}" data-arch="${i.id}"><strong>${esc(i.title)}</strong><p>${esc(i.text)}</p></div>`;
const arrow=(label='')=>`<div class="map-arrow" aria-label="${esc(label||'Next stage')}"><span aria-hidden="true">↓</span>${label?`<small>${esc(label)}</small>`:''}</div>`;
const stage=(n,title,sub)=>`<div class="stage-heading"><span>${n}</span><div><h3>${title}</h3><p>${sub}</p></div></div>`;
export function renderArchitecture(){return `<div class="complete-map" data-core="profile joint roles services feasibility governance execution prediction workloads testbed validation metrics roadmap scope">
  <div class="map-main">
    <section class="map-stage requirements" id="map-requirements">
      ${stage('01','What the customer needs','Requirements define what a feasible and useful recommendation must achieve.')}
      <div class="map-requirements">${map.requirements.map(i=>mark(i)).join('')}</div>
    </section>
    ${arrow('Requirements + current infrastructure')}
    <section class="map-stage control-plane">
      ${stage('02','AIXORA control plane','Slower management / optimization path · core capstone · recommendation mode')}
      <div class="orchestrator">${mark(map.orchestrator)}<div class="agent-row">${map.agents.map(i=>mark(i)).join('')}</div></div>
      <div class="service-heading">Shared optimization services · tools used by the agents, not additional agents</div>
      <div class="service-row">${map.services.map(i=>mark(i)).join('')}</div>
      <div class="decision-row">${map.decisions.map((i,n)=>`${n?'<span class="inline-arrow" aria-hidden="true">→</span>':''}${mark(i)}`).join('')}</div>
      <div class="example-row"><span class="map-label">Illustrative compatible choices<br>Explore installed technology first</span>${map.examples.map(i=>mark(i)).join('')}</div>
      <div class="approval-row">${mark(map.validation)}<span class="inline-arrow" aria-hidden="true">→</span>${mark(map.plan)}</div>
    </section>
    ${arrow('Approved execution + resource plan; native tools retain execution authority')}
    <section class="map-stage execution-plane">
      ${stage('03','Live execution · two paths, one shared GPU pool','Fast inference requests and training jobs use existing execution systems.')}
      <div class="execution-grid">
        <div class="request-path"><div class="path-label">A / INFERENCE · LIVE REQUESTS</div><div class="path-nodes">${map.inference.map((i,n)=>`${n?'<span class="inline-arrow" aria-hidden="true">→</span>':''}${mark(i)}`).join('')}<a class="pool-target" href="#map-gpus" aria-label="Inference work executes on L6 shared GPUs">→<small>L6</small></a></div>${mark(map.inferenceOutput,'return-path')}</div>
        <div class="gpu-pool" id="map-gpus">${mark(map.fleet)}<div class="gpu-chips" aria-label="GPU devices G0 through G7">${Array.from({length:8},(_,i)=>`<span>G${i}</span>`).join('')}</div>${mark(map.fleetPolicy)}</div>
        <div class="request-path training-path"><div class="path-label">B / TRAINING · FINE-TUNING JOB</div><div class="path-nodes">${map.training.map((i,n)=>`${n?'<span class="inline-arrow" aria-hidden="true">→</span>':''}${mark(i)}`).join('')}<a class="pool-target" href="#map-gpus" aria-label="Training work executes on L6 shared GPUs">→<small>L6</small></a></div>${mark(map.trainingOutput,'return-path')}</div>
      </div>
      <div class="supporting-row">${map.supporting.map(i=>mark(i)).join('')}</div>
    </section>
  </div>
  <div class="map-rail"><aside class="product-horizon"><div class="horizon-head"><span class="map-label">PRODUCT HORIZON</span><h3>Beyond the core capstone.</h3></div>
    <section><span class="horizon-tag">FUTURE / BEST-FIT TECHNOLOGY</span>${map.future.slice(0,4).map(i=>mark(i)).join('')}</section>
    <section><span class="horizon-tag">OPTIONAL / LATER</span>${mark(map.future[4])}</section>
    <section><span class="horizon-tag">FUTURE / AUTONOMY + SCALE</span>${map.future.slice(5).map(i=>mark(i)).join('')}</section>
  </aside>
  <section class="map-stage learning-plane">
    ${stage('04','Measure, record & re-evaluate','← 03 / Execution telemetry · core evidence loop')}
    <div class="feedback-row">${map.feedback.map(i=>mark(i)).join('')}<a class="feedback-return" href="#map-requirements">↑ Evidence returns to 01 / Profile</a></div>
  </section></div>
  <section class="study-strip"><div class="study-label">RESEARCH COMPARISONS<span>Planned study · not runtime</span></div><div class="study-arms">${map.study.map(i=>mark(i)).join('')}</div>${mark(map.matching)}</section>
  <div class="claim-strip">${mark(map.claim)}</div>
</div>`;}

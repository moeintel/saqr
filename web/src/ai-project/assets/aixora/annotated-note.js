import {aixoraNote as base} from './technical-note.js';

const paths={
  target:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><path d="m12 12 8-8m-5 0h5v5"/>',
  cpu:'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 1v5m6-5v5M9 18v5m6-5v5M1 9h5m-5 6h5m12-6h5m-5 6h5"/><rect x="9" y="9" width="6" height="6"/>',
  fleet:'<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.1M7 17.5h.1M11 6.5h6m-6 11h6"/>',
  search:'<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6M7 10h6m-3-3v6"/>',
  experiment:'<path d="M9 3h6m-5 0v6l-6 10a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2L14 9V3M7 15h10"/>',
  shield:'<path d="m12 2 8 3v6c0 5-8 11-8 11S4 16 4 11V5z"/><path d="m8 11 3 3 5-6"/>',
  chart:'<path d="M3 3v18h18M7 16l4-5 4 2 5-8"/>',
  route:'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 5h9a4 4 0 0 1 0 8H8a3 3 0 0 0 0 6h9"/>',
  plan:'<rect x="5" y="4" width="15" height="18" rx="2"/><path d="M9 2h7v4H9zM9 11h7m-7 5h7"/>',
  book:'<path d="M12 5v16M3 4c4-1 7 0 9 2 2-2 5-3 9-2v15c-4-1-7 0-9 2-2-2-5-3-9-2z"/>',
  learning:'<path d="M4 8a8 8 0 0 1 14-3l2 3M20 3v5h-5M20 16A8 8 0 0 1 6 19l-2-3m0 5v-5h5"/>',
  person:'<circle cx="12" cy="7" r="4"/><path d="M4 22v-3a8 8 0 0 1 16 0v3"/>',
  cost:'<circle cx="12" cy="12" r="9"/><path d="M15 8h-4a2 2 0 0 0 0 4h2a2 2 0 0 1 0 4H9m3-10v12"/>',
  check:'<circle cx="12" cy="12" r="9"/><path d="m7 12 3 3 7-7"/>'
};
export function noteIcon(name){
  if(!Object.hasOwn(paths,name))throw new Error('Unknown note icon: '+name);
  return '<svg class="note-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+paths[name]+'</svg>';
}
const icon=name=>'<span class="icon-disc">'+noteIcon(name)+'</span>';
const arrow=label=>'<div class="journey-arrow" aria-hidden="true">↓'+(label?'<span>'+label+'</span>':'')+'</div>';
const title=(n,label,glyph)=>'<header class="journey-stage-title">'+icon(glyph)+'<div><span>STAGE '+n+'</span><h3>'+label+'</h3></div></header>';

const control=`<p class="eyebrow">03 / ARCHITECTURE · CONTROL & APPROVAL</p>
<section class="journey-stage requirements" data-core="profile workloads joint">
${title('01','Start with application requirements','target')}
<div class="requirement-pair"><div><strong>Inference</strong><p>Response time, concurrency, throughput and quality requirements.</p></div><div><strong>Training / fine-tuning</strong><p>Model, dataset, deadline, memory and fixed-task requirements.</p></div></div>
<p class="constraint-strip">Available GPUs · VRAM · topology · current allocations · compatible software</p>
</section>${arrow()}
<section class="journey-stage control-plane" data-core="roles services feasibility governance execution prediction joint">
${title('02','AIXORA decision and control plane','cpu')}
<div class="orchestrator"><strong>Master AI Orchestrator</strong><p>Coordinates analysis, compares recommendations and resolves competing objectives.</p></div>
<div class="specialist-grid"><div>${noteIcon('cpu')}<strong>Compute Agent</strong><p>Configurations, parallelism, placement and performance.</p></div><div>${noteIcon('shield')}<strong>Reliability Agent</strong><p>Health, failures, recovery requirements and operational risk.</p></div><div>${noteIcon('cost')}<strong>Cost Agent</strong><p>Resource use, GPU-hours and efficiency.</p></div></div>
<div class="shared-services"><h4>Shared optimization services · tools used by the agents</h4><ul><li>Workload profiling</li><li>Hardware / software inventory</li><li>Configuration / parallelism optimization</li><li>GPU placement / allocation optimization</li><li>Predictive estimates, where available</li></ul></div>
<div class="decision-track"><div><span>01</span><strong>Profile</strong><p>Workload, requirements and resource baseline.</p></div><div><span>02</span><strong>Joint search</strong><p>Evaluate how to run and where to run together.</p></div><div><span>03</span><strong>Benchmark</strong><p>Finite compatible candidates; record measured outcomes.</p></div><div><span>04</span><strong>Recommend</strong><p>Explain feasibility, evidence and trade-offs.</p></div></div>
<div class="validation-gate">${icon('shield')}<div><strong>Independent validation → required human approval</strong><p>Check technical feasibility and operational constraints. High-impact changes require human approval.</p></div></div>
<div class="approved-plan">${noteIcon('check')}<strong>Approved configuration + resource plan</strong><span>Existing tools execute · page 4 →</span></div>
</section>
<div class="authority-band" data-core="governance scope">${noteIcon('person')}<p><strong>Prototype authority: recommendation mode.</strong> Significant changes need validation and human approval. AIXORA does not autonomously change production infrastructure.</p></div>
<p class="study-link" data-core="validation">The four-arm study is an evaluation protocol, separate from each live request. Matched methods, failures and overhead are specified on page 5.</p>`;

const execution=`<p class="eyebrow">04 / ARCHITECTURE · EXECUTION & FEEDBACK</p>
<section class="journey-stage native-execution" data-core="execution workloads governance testbed">
${title('03','Two workload paths. One shared GPU fleet.','route')}
<p class="path-intro">Existing infrastructure executes workloads. AIXORA recommends its configuration and resource allocation.</p>
<div class="workload-paths"><div class="workload-path inference"><h4>${noteIcon('route')}Inference · live requests</h4><div><span>Application</span><strong>Chatbot / RAG</strong><p>User request and application context.</p></div>${arrow()}<div><span>Access + routing</span><strong>Gateway → eligible serving endpoint</strong><p>Optional model selection: Switchyard.<br>Optional worker selection: Dynamo.</p></div>${arrow()}<div><span>Execution</span><strong>Serving engine · e.g., vLLM</strong><p>Prefill + decode; compatible batching, replicas and parallelism.</p></div></div>
<div class="workload-path training"><h4>${noteIcon('experiment')}Training · fine-tuning job</h4><div><span>Application</span><strong>Research job</strong><p>Model, dataset and fixed task.</p></div>${arrow()}<div><span>Submission</span><strong>Native job scheduler</strong><p>Queue + GPU request.<br>Examples: Slurm or Kubernetes.</p></div>${arrow()}<div><span>Execution</span><strong>Training framework · e.g., PyTorch / FSDP</strong><p>Forward + backward; compatible distribution and memory strategies.</p></div></div></div>
<div class="pool-connector" aria-hidden="true"><span>↓</span><span>↓</span></div>
<div class="gpu-pool"><div>${noteIcon('fleet')}<strong>Shared GPU pool</strong><span>Planned testbed · one host · 8 × A100 80GB</span></div><ol aria-label="Eight planned GPUs">${Array.from({length:8},(_,i)=>'<li>G'+i+'</li>').join('')}</ol><p>Subject to approved access and availability. Native tools apply allocations; responses return and trained models are saved.</p></div>
<div class="supporting-layer"><strong>Supporting layers · not request hops</strong><p>Docker / Kubernetes / Slurm manage workers and jobs. Linux, NVIDIA drivers, CUDA and NCCL enable GPU compute. Stacks shown are illustrative compatible options.</p></div>
</section>
<section class="journey-stage measurement" data-core="prediction profile metrics">
${title('04','Measure, record and re-evaluate','chart')}
<div class="feedback-grid"><div><strong>Observe</strong><p>Response time / TTFT, throughput, task time, VRAM and GPU-hours.</p></div><div><strong>Record</strong><p>Requirements, tested configurations, GPU IDs, outcomes and decisions.</p></div><div><strong>Re-evaluate</strong><p>Use measured evidence for the next recommendation.</p></div></div>
<p class="feedback-return">${noteIcon('learning')}Feedback → workload profile → next governed decision on page 3</p>
</section>
<div class="future-horizon" data-core="roadmap prediction scope uses"><h4>Product horizon · optional / later</h4><div><p><strong>Predictive AI</strong> · demand, resource, execution-time and candidate-performance estimates; sufficient data and validation required.</p><p><strong>Best-fit technology</strong> · compare compatible arrangements after tuning the existing setup.</p><p><strong>Autonomy + scale</strong> · controlled deployment and multi-server coordination remain future work.</p></div></div>`;

export const aixoraAnnotatedNote={
  name:base.name,sourceSha256:base.sourceSha256,baseReview:base.approvedReview,revision:'annotated-journey-2026-11-06',coverage:base.coverage,
  pages:base.pages.map((page,index)=>index===2?{...page,title:'The infrastructure decision journey.',short:'Architecture & governance',html:control}:index===3?{...page,title:'Native execution, measured feedback.',html:execution}:index===6?{...page,html:page.html.replace('<div data-core="commercial risks">',base.pages[3].html.slice(base.pages[3].html.indexOf('<h3>Technology compatibility remains explicit</h3>'))+'<div data-core="commercial risks">')}:page)
};

export function decorateNoteBody(html,index){
  let result=html;
  if(index===0){
    result=result.replace('<div><span>HOW THE WORK RUNS','<div>'+icon('cpu')+'<span>HOW THE WORK RUNS').replace('<div><span>WHERE THE WORK RUNS','<div>'+icon('fleet')+'<span>WHERE THE WORK RUNS');
    result=result.replace(/<p class="core-quote">(.*?)<\/p>/s,'<figure class="research-question"><figcaption>Research question</figcaption><blockquote>$1</blockquote></figure>');
  }
  if(index===1){
    const glyphs=['search','plan','experiment','check'];let n=0;
    result=result.replace(/<div><strong>(Profile \+ discover|Generate \+ screen|Benchmark \+ compare|Explain \+ recommend)<\/strong>/g,(_,label)=>'<div>'+icon(glyphs[n++])+'<strong>'+label+'</strong>');
  }
  if(index===5){
    const glyphs=['search','cpu','person','experiment','learning'];let n=0;
    result=result.replace(/<h3>([1-5] · [^<]+)<\/h3>/g,(_,label)=>'<h3>'+icon(glyphs[n++])+label+'</h3>');
    const outputs=['plan','book','fleet','cpu','experiment','person','chart','book'];let m=0;
    result=result.replace(/<li>([^<]+)<\/li>/g,(_,label)=>'<li>'+noteIcon(outputs[m++%outputs.length])+'<span>'+label+'</span></li>');
  }
  return result;
}

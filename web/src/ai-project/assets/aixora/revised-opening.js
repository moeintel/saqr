// Approved page 1 from the opening comparison at 163a686f.
export const revisedOpeningHtml = `<div class="page-body">
  <h1 class="page-title" id="aixora-note-1" data-capstone-heading tabindex="-1">Optimize AI infrastructure around workload requirements.</h1>
  <div class="page-content">
    <section data-core="problem workloads joint" id="aixora-problem" tabindex="-1" aria-labelledby="problem-heading"><h2 class="page-kicker brief-step" id="problem-heading">01 / Problem</h2>
  <p class="problem-paragraph central-problem">Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure.</p>
  <p class="problem-paragraph">A workload can fit in GPU memory and still miss a training deadline or an inference latency target. Available GPUs and competing jobs can change which settings meet those requirements. Meeting them takes one plan with <strong>two decisions</strong>:</p>
  <div class="illustrated-row workload-content">
    <img src="/src/ai-project/assets/aixora/problem-workload-gpu.png" alt="" width="384" height="384">
    <div class="joint-visual">
      <section><span class="micro"><span class="choice-key">a)</span> How the work runs</span><span class="editorial-icon"><svg class="note-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="6" y="6" width="12" height="12" rx="2"></rect><path d="M9 1v5m6-5v5M9 18v5m6-5v5M1 9h5m-5 6h5m12-6h5m-5 6h5"></path><rect x="9" y="9" width="6" height="6"></rect></svg></span><h3>Configuration + parallelism</h3><p>Framework settings, precision, batching, sharding, replicas and distribution across GPUs.</p></section>
      <div class="joint-link" aria-label="Evaluated jointly">↔<span>joint search</span></div>
      <section><span class="micro"><span class="choice-key">b)</span> Where the work runs</span><span class="editorial-icon"><svg class="note-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="7" rx="2"></rect><rect x="3" y="14" width="18" height="7" rx="2"></rect><path d="M7 6.5h.1M7 17.5h.1M11 6.5h6m-6 11h6"></path></svg></span><h3>GPU placement + allocation</h3><p>Available devices, VRAM, interconnects, competing allocations and workload priorities.</p></section>
    </div>
  </div>
</section>
<section class="proposal-motivation" id="aixora-motivation" tabindex="-1"><p class="brief-step">02 / Motivation</p>
  <div class="illustrated-row motivation-content">
    <img src="/src/ai-project/assets/aixora/motivation-gpu-benchmark.png" alt="" width="384" height="384">
    <p class="motivation-method"><strong>AIXORA investigates the decision between application requirements and existing AI infrastructure.</strong> The prototype would profile workloads, inventory GPUs and screen out infeasible plans. The Master Orchestrator would use controlled benchmarks to reconcile Compute, Reliability and Cost recommendations.</p>
  </div>
</section>
<section class="research-hypotheses" data-core="study commercial risks" aria-labelledby="research-hypotheses-label">
  <h2 class="brief-step" id="research-hypotheses-label">03 / Hypotheses</h2>
  <div class="illustrated-row"><img src="/src/ai-project/assets/aixora/hypotheses-gpu-comparison.png" alt="" width="384" height="384"><div class="hypotheses-layout ledger-layout">
    <table class="hypothesis-ledger" aria-label="Research hypothesis comparison"><thead><tr><th scope="col">Field</th><th scope="col"><span class="hypothesis-number">Hypothesis 1</span> <span>Joint optimization improves execution</span></th><th scope="col"><span class="hypothesis-number">Hypothesis 2</span> <span>Agents improve recommendations</span></th></tr></thead>
      <tbody><tr><th scope="row">Claim</th><td>Choosing settings, parallelism and GPU allocation together can improve performance or GPU efficiency within workload targets.</td><td>With the same optimizer where feasible, agents can improve recommendation correctness or consistency.</td></tr>
      <tr><th scope="row">Test</th><td>Compare AIXORA without agents against defaults and native tuning.</td><td>Compare with and without agents. Track policy compliance and overhead.</td></tr>
      <tr><th scope="row">Risk</th><td><strong>Native tools may be enough.</strong> <span class="risk-description">Native tuning could meet the same targets with less overhead.</span></td><td><strong>Agents may add overhead.</strong> <span class="risk-description">Cost, inconsistency or integration effort could offset gains.</span></td></tr></tbody></table>

  </div></div>
</section>
<section data-core="question" aria-labelledby="research-question-label"><h2 id="research-question-label" class="brief-step">04 / Research question</h2><blockquote id="aixora-research-question" tabindex="-1" class="research-question"><p>Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</p></blockquote></section>
  </div>
</div>
<aside class="brief-evidence"><strong>Evidence boundary</strong><span>This is proposed research. Performance gains, prediction accuracy, agent effectiveness, customer demand and economic benefit remain unproven.</span></aside>`;

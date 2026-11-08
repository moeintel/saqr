// Approved AIXORA demand and capacity edition, 8 November 2026.
export const revisedOpeningHtml = `<div class="page-body">
  <h1 class="page-title" id="aixora-note-1" data-capstone-heading tabindex="-1">Optimize AI infrastructure around workload requirements.</h1>
  <div class="page-content">
    <section class="proposal-background" aria-labelledby="background-heading"><h2 class="brief-step" id="background-heading">01 / Background</h2><p>Early AI systems followed rules. Machine learning and deep learning learned from data. Generative AI creates content, while agentic systems can plan and use tools. Training, fine-tuning, inference and agentic applications place different demands on GPUs. As organizations buy or rent compute, they need to know how much is needed, when and how to use it well. <a href="https://www.ibm.com/think/topics/history-of-artificial-intelligence" aria-label="Reference 8. IBM, The history of AI" target="_blank" rel="noopener">[8]</a> <a href="https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary" aria-label="Reference 9. IEA, Key Questions on Energy and AI" target="_blank" rel="noopener">[9]</a></p></section>
    <section data-core="problem workloads joint" id="aixora-problem" tabindex="-1" aria-labelledby="problem-heading"><h2 class="page-kicker brief-step" id="problem-heading">02 / Problem</h2>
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
<section class="proposal-motivation" id="aixora-motivation" tabindex="-1"><p class="brief-step">03 / Motivation</p>
  <div class="illustrated-row motivation-content">
    <img src="/src/ai-project/assets/aixora/motivation-gpu-benchmark.png" alt="" width="384" height="384">
    <p class="motivation-method">My background in finance, procurement and operations shapes this question. What work needs to run, what compute is free or committed, and what must each workload deliver? Before investing in more capacity, I want to test what the existing infrastructure can deliver. My Applied AI studies provide the technical foundation for that test. With enough workload history, forecasts could help teams estimate when demand will rise and when GPUs will free up, informing workload timing and capacity investment.</p>
  </div>
</section>
<section class="research-hypotheses" data-core="study commercial risks" aria-labelledby="research-hypotheses-label">
  <h2 class="brief-step" id="research-hypotheses-label">04 / Hypotheses <img src="/src/ai-project/assets/aixora/hypotheses-gpu-comparison.png" alt="" width="384" height="384"></h2>
  <div class="hypotheses-layout ledger-layout">
    <table class="hypothesis-ledger" aria-label="Research hypothesis comparison"><thead><tr><th scope="col">Field</th><th scope="col"><span class="hypothesis-number">Hypothesis 1</span> <span>Joint optimization improves execution</span></th><th scope="col"><span class="hypothesis-number">Hypothesis 2</span> <span>Agents improve recommendations</span></th></tr></thead>
      <tbody><tr><th scope="row">Claim</th><td>Choosing settings, parallelism and GPU allocation together can improve performance or GPU efficiency within workload targets.</td><td>With the same optimizer where feasible, agents can improve recommendation correctness or consistency.</td></tr>
      <tr><th scope="row">Test</th><td>Compare AIXORA without agents against defaults and native tuning.</td><td>Compare with and without agents. Track policy compliance and overhead.</td></tr>
      <tr><th scope="row">Risk</th><td><strong>Native tools may be enough.</strong> <span class="risk-description">Native tuning could meet the same targets with less overhead.</span></td><td><strong>Agents may add overhead.</strong> <span class="risk-description">Cost, inconsistency or integration effort could offset gains.</span></td></tr></tbody></table>
    <p class="optional-forecast"><strong>Optional forecast evaluation.</strong> If sufficient data exists, compare forecasts of demand, job completion and GPU availability against actual outcomes.</p>

  </div>
</section>
<section data-core="question" aria-labelledby="research-question-label"><h2 id="research-question-label" class="brief-step">05 / Research question</h2><blockquote id="aixora-research-question" tabindex="-1" class="research-question"><p>Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</p></blockquote></section>
  </div>
</div>
<aside class="brief-evidence"><strong>Evidence boundary</strong><span>This is proposed research. Performance gains, prediction accuracy, agent effectiveness, customer demand and economic benefit remain unproven.</span></aside>`;

// Approved Decision Brief wording from preview 7bb130b7, with native reader anchors.
export const decisionBriefHtml = `
<section class="problem" id="aixora-problem" tabindex="-1" aria-labelledby="problem-label">
    <h2 id="problem-label" class="section-label meta">01 / Problem</h2>
    <h1 class="headline" id="aixora-note-1" data-capstone-heading tabindex="-1">AI teams must meet workload targets with the GPUs they have.</h1>
    <p class="problem-copy">Teams must choose the execution settings, how to split the work across GPUs, and which GPUs to use. A setup can fit in memory and still miss a training deadline or make a chatbot too slow.</p>
    <figure class="decision-map">
    <figcaption class="meta">Two inputs to one execution plan</figcaption>
    <div class="signal-pair">
      <div class="signal"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="4"></circle><path d="M12 2v4m10 6h-4m-6 10v-4m-10-6h4"></path></svg><div><strong>Workload requirements</strong><p>Deadline, latency, throughput and quality</p></div></div>
      <div class="signal"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="5" width="14" height="14" rx="2"></rect><rect x="9" y="9" width="6" height="6" rx="1"></rect><path d="M9 2v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M9 19v3m6-3v3"></path></svg><div><strong>Existing infrastructure</strong><p>GPU memory, topology, current allocations and software</p></div></div>
    </div>
    <div class="map-join" aria-hidden="true"><span>↓</span></div>
    <div class="plan">
      <span class="meta">Evaluate together</span>
      <div><strong>Execution settings</strong><strong>Parallelism strategy</strong><strong>GPU allocation</strong></div>
    </div>
  </figure>
  </section>
  <section class="motivation" aria-labelledby="motivation-label">
    <h2 id="motivation-label" class="section-label meta">02 / Motivation</h2>
    <h3 id="aixora-motivation" tabindex="-1">Benchmark the complete execution plan on the GPUs available.</h3>
    <p>AIXORA would profile the workload, inventory available GPUs and rule out infeasible combinations. The Master Orchestrator would use controlled benchmark results to reconcile Compute, Reliability and Cost recommendations.</p>
    <p class="safeguards"><strong>Recommendation mode</strong><span>Independent feasibility checks · Human approval for high-impact changes</span></p>
  </section>
  <section class="hypotheses" aria-labelledby="hypotheses-label">
    <h2 id="hypotheses-label" class="section-label meta">03 / Hypotheses</h2>

    <div class="hypothesis-grid">
  <article class="hypothesis">
    <span class="test-id meta">H1</span>
    <div class="test-copy">
      <h3>Joint optimization improves the execution plan</h3>
      <p>Choosing settings, parallelism and placement together can improve workload performance or GPU efficiency while meeting the workload requirements.</p>
      <p class="comparison">Test AIXORA without agents against defaults and native tuning.</p>
    </div>
  </article>
  <article class="hypothesis">
    <span class="test-id meta">H2</span>
    <div class="test-copy">
      <h3>Agent coordination improves the recommendation</h3>
      <p>With the same optimizer where feasible, agents can improve recommendation correctness or consistency.</p>
      <p class="comparison">Compare with and without agents. Track policy compliance and overhead.</p>
    </div>
  </article></div>
    <p class="product-note"><strong>Product assumptions.</strong> Platform teams that manage shared GPUs are the proposed users. Native tools may prove sufficient. Customer demand, willingness to pay and ROI remain unmeasured.</p>
  </section>
  <section class="research-question" aria-labelledby="question-label">
    <h2 id="question-label" class="section-label meta">04 / Research question</h2>
    <blockquote id="aixora-research-question" tabindex="-1">Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</blockquote>
  </section>
`;

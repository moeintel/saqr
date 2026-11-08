// Approved AIXORA demand and capacity edition, 8 November 2026.
export const aixoraInvestment = {
  "name": "Capstone Research Proposal",
  "sourceSha256": "12312d0bb3ec3453c06ad7f1e423bf6d56dcf9f53ff79af8ce268500d25d02be",
  "contentSha256": "d3aad63c0ca34ed7faf2421e33e344544f0a3935bc726757b855e0326e353479",
  "styleSources": {
    "design.css": "1a9747520d460c3566a2bf059d514f69678ae6f5fd14cc00fd39df8fc47adc31",
    "portrait.css": "3684fd8e09514be29583108119911369143ec0d8914aad675f68ad4cea8689b7"
  },
  "pages": [
    {
      "kicker": "INVESTMENT THESIS / RESEARCH-LED PRODUCT",
      "title": "Optimize AI infrastructure around workload requirements.",
      "html": "<section data-core=\"problem workloads joint\"><p class=\"lead\">AI performance depends on two connected choices: how the workload runs and where it runs.</p><p class=\"measure\">A model can fit in memory and still run poorly. Configuration, parallelism, GPU placement and neighboring workloads affect one another. Training and inference bring different deadlines, response-time needs and resource constraints.</p></section><blockquote class=\"investment-statement\">AIXORA investigates the decision between application requirements and existing AI infrastructure.</blockquote><section data-core=\"joint\"><div class=\"joint-visual\"><section><span class=\"micro\">HOW THE WORK RUNS</span><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><rect x=\"6\" y=\"6\" width=\"12\" height=\"12\" rx=\"2\"/><path d=\"M9 1v5m6-5v5M9 18v5m6-5v5M1 9h5m-5 6h5m12-6h5m-5 6h5\"/><rect x=\"9\" y=\"9\" width=\"6\" height=\"6\"/></svg></span><h3>Configuration + parallelism</h3><p>Framework settings, precision, batching, sharding, replicas and distribution across GPUs.</p></section><div class=\"joint-link\" aria-label=\"Evaluated jointly\">↔<span>joint search</span></div><section><span class=\"micro\">WHERE THE WORK RUNS</span><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><rect x=\"3\" y=\"3\" width=\"18\" height=\"7\" rx=\"2\"/><rect x=\"3\" y=\"14\" width=\"18\" height=\"7\" rx=\"2\"/><path d=\"M7 6.5h.1M7 17.5h.1M11 6.5h6m-6 11h6\"/></svg></span><h3>GPU placement + allocation</h3><p>Available devices, VRAM, interconnects, competing allocations and workload priorities.</p></section></div></section><section data-core=\"commercial risks\"><div class=\"commercial-gates\"><section><span class=\"micro\">CUSTOMER HYPOTHESIS</span><h3>Shared GPU platform teams</h3><p>Confirm who owns workload outcomes, who owns the budget and what triggers a purchase.</p></section><section><span class=\"micro\">VALUE HYPOTHESIS</span><h3>Better decisions after overhead</h3><p>Test usable capacity, workload outcomes and decision effort. Willingness to pay, ROI and traction remain unmeasured.</p></section><section><span class=\"micro\">RISK TO THE THESIS</span><h3>Native tools may be enough</h3><p>Strong baselines may remove the gap; agent coordination may add cost, inconsistency or integration burden.</p></section></div></section><section data-core=\"question\"><blockquote class=\"research-question\"><span class=\"micro\">FORMAL RESEARCH QUESTION · SOURCE WORDING</span><p>Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</p></blockquote></section><section data-core=\"positioning\"><div class=\"evidence-note\"><strong>Evidence boundary</strong><p>This is proposed research. Performance gains, prediction accuracy, agent effectiveness, customer demand and economic benefit remain unproven.</p></div></section>",
      "short": "Investment thesis",
      "cls": "opening",
      "format": "a4"
    },
    {
      "kicker": "PRODUCT / INITIAL WEDGE",
      "title": "Start with a difficult decision on a shared GPU host.",
      "html": "<section data-core=\"joint workloads\"><div class=\"worked-example\"><span class=\"micro\">ILLUSTRATIVE DECISION · NO RESULT CLAIM</span><h3>A fine-tuning job shares GPUs with a chatbot.</h3><div class=\"example-comparison\"><section><strong>How?</strong><p>Compare compatible DP / FSDP / TP / PP strategies, precision and batch settings.</p></section><span aria-hidden=\"true\">+</span><section><strong>Where?</strong><p>Compare 2, 4 or 8 devices, their links and the capacity already serving other work.</p></section><span aria-hidden=\"true\">=</span><section><strong>Which complete choice?</strong><p>Benchmark feasible pairs against the deadline, response targets and resource constraints.</p></section></div></div></section><section data-core=\"profile joint feasibility workloads\"><div class=\"contract-table\"><div class=\"contract-row\"><strong>Inputs</strong><p><strong>Above the hood.</strong> Match demand and workload targets to available GPUs, current allocations, reservations and software constraints. Flag conflicts.</p></div><div class=\"contract-row\"><strong>Candidate</strong><p><strong>Under the hood.</strong> Pair batching, memory settings and parallelism with GPU placement. Evaluate both choices as one plan.</p></div><div class=\"contract-row\"><strong>Evaluation</strong><p>A finite compatible set, infeasibility checks and controlled benchmarks against actual requirements; retain successful, failed and rejected candidates.</p></div><div class=\"contract-row\"><strong>Output</strong><p>Recommend tested settings and GPUs with measured trade-offs. Existing frameworks and schedulers execute approved plans.</p></div></div></section><section class=\"editorial-part\"><h3 class=\"part-heading\">Where the product could be useful</h3><section data-core=\"workloads uses roadmap\"><table class=\"table-role table-small\"><thead><tr><th>Use case</th><th>Decision AIXORA supports</th><th>Boundary</th></tr></thead><tbody><tr><td>Training / fine-tuning</td><td>Compare parallelism and memory strategies for a fixed task.</td><td>Core prototype</td></tr><tr><td>Shared GPUs</td><td>Align priorities, allocations and workload constraints.</td><td>Core prototype</td></tr><tr><td>Inference</td><td>Compare batching, replicas, parallelism and placement.</td><td>Core prototype</td></tr><tr><td>Changing demand</td><td>Re-evaluate plans as demand and available capacity change.</td><td>Controlled demonstration; continuous operation later</td></tr><tr><td>Technology choice</td><td>Compare compatible complete deployment arrangements.</td><td>Future extension</td></tr></tbody></table></section></section>",
      "short": "Product & initial wedge",
      "cls": "",
      "format": "a4"
    },
    {
      "kicker": "ONE CONTROL PLANE / TWO WORKLOAD PATHS / ONE SHARED GPU FLEET",
      "title": "The complete AI infrastructure journey",
      "html": "<div class=\"portrait-map\" data-core=\"profile joint roles services feasibility governance execution prediction workloads testbed validation metrics roadmap scope\">\n  <section class=\"portrait-stage\" id=\"map-requirements\"><header class=\"portrait-stage-heading\"><span>01</span><h3>Customer requirements + infrastructure</h3></header>\n    <div class=\"portrait-inputs\"><div class=\"portrait-detail \" data-arch=\"req-inference\"><strong>Inference · chatbot / RAG</strong> <p>User concurrency, demand, latency / throughput / quality.</p></div><div class=\"portrait-detail \" data-arch=\"req-training\"><strong>Training / fine-tuning</strong> <p>Model, dataset, memory, deadline, fixed-task completion.</p></div><div class=\"portrait-detail \" data-arch=\"req-infrastructure\"><strong>Infrastructure</strong> <p>GPU capacity / VRAM, topology, busy jobs, installed stack, priorities.</p></div></div>\n  </section>\n  <div class=\"portrait-connector\"><span aria-hidden=\"true\">↓</span><small>Requirements and constraints guide the management path</small></div>\n  <section class=\"portrait-stage portrait-control\"><header class=\"portrait-stage-heading\"><span>02</span><h3>AIXORA control plane</h3><p>Slower management path · recommendation mode</p></header>\n    <div class=\"portrait-control-grid\"><div class=\"portrait-agents\"><div class=\"portrait-detail \" data-arch=\"master\"><strong>Master Orchestrator</strong> <p>Reconciles objectives + evidence-backed proposals.</p></div><span class=\"portrait-parent-arrow\" aria-hidden=\"true\">↓</span><div class=\"portrait-agent-list\"><div class=\"portrait-detail \" data-arch=\"compute\"><strong>Compute Agent</strong> <p>Configuration / parallelism, placement / performance.</p></div><div class=\"portrait-detail \" data-arch=\"reliability\"><strong>Reliability Agent</strong> <p>Health / failures, recovery / operational risk.</p></div><div class=\"portrait-detail \" data-arch=\"cost\"><strong>Cost Agent</strong> <p>Resource use / GPU-hours / efficiency.</p></div></div></div>\n    <div class=\"portrait-services\"><span class=\"portrait-label\">FIVE SHARED SERVICES · NOT EXTRA AGENTS</span><div class=\"portrait-detail \" data-arch=\"profiler\"><strong>Workload Profiler</strong> <p>Requirements, behavior + baseline above.</p></div><div class=\"portrait-detail \" data-arch=\"inventory\"><strong>HW / SW Inventory</strong> <p>Available resources, current load + allocations.</p></div><div class=\"portrait-detail \" data-arch=\"config-optimizer\"><strong>Configuration / Parallelism Optimizer</strong> <p>Framework, batch, precision, memory management / sharding, replication; TP / DP / PP / FSDP.</p></div><div class=\"portrait-detail \" data-arch=\"allocation-optimizer\"><strong>GPU Allocation Optimizer</strong> <p>2 / 4 / 8 GPUs; links, shared loads, reservations.</p></div><div class=\"portrait-detail \" data-arch=\"predictor\"><strong>Predictive Estimates · optional</strong> <p>Only with sufficient data and validation; see future estimates below.</p></div></div></div>\n    <div class=\"portrait-process\"><div class=\"portrait-detail \" data-arch=\"profile-step\"><strong>1 · Profile</strong> <p>Requirements + workload / inventory baseline.</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"joint-step\"><strong>2 · Joint search</strong> <p>Finite HOW + WHERE pairs; reject infeasible / incompatible choices.</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"benchmark-step\"><strong>3 · Benchmark</strong> <p>Speed, memory, GPU-hours, quality / failures.</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"decide-step\"><strong>4 · Recommend</strong> <p>Feasible choice; log tests / rejections, reasons, results, evidence / trade-offs.</p></div></div>\n    <div class=\"portrait-examples\"><span class=\"portrait-label\">ILLUSTRATIVE COMPATIBLE CHOICES</span><div><div class=\"portrait-detail \" data-arch=\"example-inference\"><strong>Inference / vLLM</strong> <p>TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1</p></div><div class=\"portrait-detail \" data-arch=\"example-training\"><strong>Training / PyTorch</strong> <p>DP | FSDP | TP / PP when supported</p></div><div class=\"portrait-detail \" data-arch=\"example-placement\"><strong>GPU placement</strong> <p>2 / 4 / 8 GPUs | topology | shared loads</p></div></div></div>\n    <div class=\"portrait-approval\"><div class=\"portrait-detail \" data-arch=\"independent-validation\"><strong>Independent validation</strong> <p>Feasibility / operational checks; failure → search. Human approval for high-impact changes.</p></div><div class=\"portrait-detail \" data-arch=\"approved-plan\"><strong>Approved plan</strong> <p>Native tools execute the configuration + resource plan. Prototype: recommendation mode.</p></div></div>\n  </section>\n  <div class=\"portrait-connector\"><span aria-hidden=\"true\">↓</span><small>Approved configuration + resource plan → existing execution tools</small></div>\n  <section class=\"portrait-stage portrait-execution\"><header class=\"portrait-stage-heading\"><span>03</span><h3>Two native execution paths → one GPU pool</h3><p>Existing tools run the work</p></header>\n    <div class=\"portrait-path\"><span class=\"portrait-label\">A / FAST INFERENCE REQUEST PATH</span><div class=\"portrait-inference\"><div class=\"portrait-detail \" data-arch=\"inference-app\"><strong>L1 · Application</strong> <p>Chatbot / RAG question</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"gateway\"><strong>L2 · Gateway</strong> <p>Request access</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"model-router\"><strong>Switchyard (opt.)</strong> <p>Model selection</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"worker-router\"><strong>Dynamo (opt.)</strong> <p>Worker selection</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"inference-engine\"><strong>L3 · vLLM</strong> <p>Prefill + decode</p></div><a href=\"#map-gpus\" class=\"portrait-pool-link\" aria-label=\"Inference work executes on L6 shared GPUs\">→ L6</a></div><div class=\"portrait-detail portrait-output\" data-arch=\"inference-output\"><strong>Returns</strong> <p>Answer → client</p></div></div>\n    <div class=\"portrait-path\"><span class=\"portrait-label\">B / TRAINING OR FINE-TUNING JOB</span><div class=\"portrait-training\"><div class=\"portrait-detail \" data-arch=\"training-app\"><strong>L1 · Application</strong> <p>Research model + dataset</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"training-submit\"><strong>L2 / L4 · Submission</strong> <p>Slurm / Kubernetes: queue + GPU request</p></div><span class=\"portrait-flow-arrow\" aria-hidden=\"true\">→</span><div class=\"portrait-detail \" data-arch=\"training-engine\"><strong>L3 · PyTorch / FSDP</strong> <p>Forward + backward</p></div><a href=\"#map-gpus\" class=\"portrait-pool-link\" aria-label=\"Training work executes on L6 shared GPUs\">→ L6</a></div><div class=\"portrait-detail portrait-output\" data-arch=\"training-output\"><strong>Saves</strong> <p>Model / checkpoint</p></div></div>\n    <div class=\"portrait-fleet\" id=\"map-gpus\"><div class=\"portrait-detail \" data-arch=\"fleet\"><strong>L6 · Shared GPU fleet</strong> <p>1 node · 8 × NVIDIA A100 80GB; planned, subject to approved access / resource availability.</p></div><div class=\"portrait-gpus\" aria-label=\"GPU devices G0 through G7\"><span>G0</span><span>G1</span><span>G2</span><span>G3</span><span>G4</span><span>G5</span><span>G6</span><span>G7</span></div><div class=\"portrait-detail \" data-arch=\"fleet-policy\"><strong>Shared capacity / job priorities</strong> <p>Reservations protect other workloads. GPU placement ≠ per-request worker routing.</p></div></div>\n    <div class=\"portrait-support\"><span class=\"portrait-label\">SUPPORTING LAYERS · NOT REQUEST HOPS</span><div class=\"portrait-detail \" data-arch=\"support-l4\"><strong>L4 · Workers / jobs</strong> <p>Docker / Kubernetes / Slurm</p></div><div class=\"portrait-detail \" data-arch=\"support-l5\"><strong>L5 · GPU runtime</strong> <p>Linux / NVIDIA drivers / CUDA / NCCL</p></div></div>\n  </section>\n  <div class=\"portrait-connector\"><span aria-hidden=\"true\">↓</span><small>Execution telemetry and measured outcomes</small></div>\n  <section class=\"portrait-stage portrait-learning\"><header class=\"portrait-stage-heading\"><span>04</span><h3>Measure, record & re-evaluate</h3></header>\n    <div class=\"portrait-feedback\"><div class=\"portrait-detail \" data-arch=\"observe\"><strong>Observe</strong> <p>TTFT, throughput, step time, VRAM, GPU-hours, failures / outcomes.</p></div><div class=\"portrait-detail \" data-arch=\"record\"><strong>Record</strong> <p>Workload, tested setup, GPU IDs, results, configurations + agent decisions.</p></div><div class=\"portrait-detail \" data-arch=\"reevaluate\"><strong>Re-evaluate</strong> <p>Evidence → next governed recommendation; continuous automation later.</p></div></div><a class=\"feedback-return\" href=\"#map-requirements\">↑ Evidence returns to 01 / Profile · governance remains binding</a>\n  </section>\n  <section class=\"portrait-study\"><span class=\"portrait-label\">PLANNED RESEARCH COMPARISONS · NO COMPLETED-RESULT CLAIM</span><div class=\"portrait-study-arms\"><div class=\"portrait-detail \" data-arch=\"study-default\"><strong>A · Default / current</strong> <p>Baseline</p></div><div class=\"portrait-detail \" data-arch=\"study-native\"><strong>B · Native / conventional</strong> <p>Tools / manual tuning</p></div><div class=\"portrait-detail \" data-arch=\"study-no-agents\"><strong>C · AIXORA − agents</strong> <p>Optimizer value</p></div><div class=\"portrait-detail \" data-arch=\"study-agents\"><strong>D · AIXORA + agents</strong> <p>Additional agent value</p></div></div><div class=\"portrait-detail \" data-arch=\"study-matching\"><strong>Matched protocol</strong> <p>Same underlying optimizer where possible; comparable workloads / model versions / hardware / measurements. Repeat where feasible. Report uncertainty, failures / no improvement and full profiling / benchmark overhead.</p></div></section>\n  <aside class=\"portrait-horizon\"><span class=\"portrait-label\">PRODUCT HORIZON · SEPARATE FROM THE CORE CAPSTONE</span><div class=\"portrait-future-grid\"><section><div class=\"portrait-detail \" data-arch=\"future-serving\"><strong>Serving</strong> <p>vLLM / SGLang / TensorRT-LLM</p></div><div class=\"portrait-detail \" data-arch=\"future-training\"><strong>Training</strong> <p>PyTorch FSDP / DeepSpeed / Megatron Core</p></div><div class=\"portrait-detail \" data-arch=\"future-coordination\"><strong>Coordination</strong> <p>NVIDIA Dynamo; AIXORA Master Orchestrator ≠ Dynamo Planner.</p></div><div class=\"portrait-detail \" data-arch=\"future-fit\"><strong>Technology</strong> <p>Tune installed tools first. Retain / propose migration by performance, compatibility, migration effort, reliability, risk + cost.</p></div></section><section><div class=\"portrait-detail \" data-arch=\"future-learning\"><strong>Prediction · conditional</strong> <p>Train with enough history; demand / GPU need, execution time / candidate performance; validate against actuals.</p></div><div class=\"portrait-detail \" data-arch=\"future-scale\"><strong>Scale</strong> <p>Multiple servers / clusters / clouds; outside the capstone.</p></div><div class=\"portrait-detail \" data-arch=\"future-safety\"><strong>Governed autonomy</strong> <p>Safety limits, rollback / recovery; no unrestricted capstone production changes.</p></div></section></div></aside>\n  <div class=\"portrait-claim\"><div class=\"portrait-detail \" data-arch=\"research-claim\"><strong>Hypothesis</strong> <p>Joint configuration + parallelism + GPU allocation beats meaningful baselines; measure agent value separately. Superiority is unproven.</p></div></div>\n</div>",
      "short": "Complete architecture",
      "cls": "architecture-page portrait-architecture",
      "format": "a4",
      "architecture": true
    },
    {
      "kicker": "DILIGENCE / VALUE CREATION TEST",
      "title": "No performance story without the right comparison.",
      "html": "<section data-core=\"validation\"><div class=\"comparison-ladder\"><section><span>A</span><div><h3>Existing / default configuration</h3><p>Establish baseline performance for the fixed workload.</p></div></section><section><span>B</span><div><h3>Native / conventional optimization</h3><p>Compare against relevant tools and established tuning methods.</p></div></section><section><span>C</span><div><h3>AIXORA without agents</h3><p>Test joint search against the three controls below.</p></div></section><section><span>D</span><div><h3>AIXORA with agents</h3><p>Isolate the additional contribution of agent coordination.</p></div></section></div></section><section data-core=\"validation metrics\"><div class=\"ablation\">\n          <h3>Isolate joint optimization within C</h3>\n          <p>Compare settings-only tuning (fixed GPUs), allocation-only tuning (fixed settings), sequential tuning (settings then GPUs), and joint search. Use a common feasible starting plan and candidate space. Match workload, quality target, host conditions and benchmark GPU-hour budget.</p>\n        </div><div class=\"boundary\">Compare C and D with the same optimizer, workload, model version, host conditions and measurement method. Repeat where feasible. Report uncertainty, failed configurations, optimization overhead and cases with no improvement.</div></section><section data-core=\"metrics prediction\"><table class=\"metric-table\"><thead><tr><th>Evaluation area</th><th>Measures to report</th></tr></thead><tbody>\n<tr><td>Training efficiency</td><td>Fixed-task completion time, processing speed, GPU-hours.</td></tr>\n<tr><td>Inference performance</td><td>Response time, throughput, requests meeting targets.</td></tr>\n<tr><td>Resource efficiency</td><td>Compare estimated GPU needs with observed memory and GPU-hours. Check availability and conflicts against allocations.</td></tr>\n<tr><td>Configuration quality</td><td>Feasibility, successful execution, measured improvements.</td></tr>\n<tr><td>Cost efficiency</td><td>Computing resources consumed per completed workload.</td></tr>\n<tr><td>Agent effectiveness</td><td>Correct recommendations, policy compliance, consistency.</td></tr>\n<tr><td>Optimization overhead</td><td>Profiling / benchmark time and GPU resources consumed.</td></tr>\n<tr><td>Prediction · if implemented</td><td>Forecast error for demand, completion time and GPU availability.</td></tr>\n</tbody></table></section><section data-core=\"validation metrics governance\"><div class=\"success-box\"><h3>Success is a credible experiment</h3><p>Identify feasible choices; produce validated configuration / GPU-allocation recommendations; compare meaningful baselines reproducibly; explain measured evidence; respect resource / approval limits; quantify benefits together with overhead.</p><strong>Performance superiority is a hypothesis, not a promised outcome.</strong></div></section>",
      "short": "Technical diligence",
      "cls": "",
      "format": "a4"
    },
    {
      "kicker": "DELIVERY / CAPITAL DISCIPLINE",
      "title": "A bounded capstone precedes an ambitious company.",
      "html": "<section data-core=\"testbed scope\"><div class=\"testbed\"><div class=\"testbed-number\">8<span>× A100</span></div><div><span class=\"micro\">PLANNED ENVIRONMENT · PROVISIONAL BENCHMARKS</span><h3>One host · NVIDIA A100 80GB GPUs</h3><p><strong>Fine-tuning</strong> · One language-model job with a fixed dataset, training-token count and held-out loss target.\n          <br><strong>Inference</strong> · A fixed request replay with a 95th-percentile latency target.\n          <br>Record GPU-hours for both. Model, data, numeric targets and host access are provisional.</p></div></div></section><section data-core=\"method prediction\"><ol class=\"delivery-roadmap\">\n<li><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><circle cx=\"10\" cy=\"10\" r=\"6\"/><path d=\"m15 15 6 6M7 10h6m-3-3v6\"/></svg></span><div><h3>Baseline & discovery</h3><p>Select workloads, map GPU availability and reservations, and measure the baseline.</p><small>Output: defined environment + baseline dataset</small></div></li>\n<li><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><rect x=\"6\" y=\"6\" width=\"12\" height=\"12\" rx=\"2\"/><path d=\"M9 1v5m6-5v5M9 18v5m6-5v5M1 9h5m-5 6h5m12-6h5m-5 6h5\"/><rect x=\"9\" y=\"9\" width=\"6\" height=\"6\"/></svg></span><div><h3>Joint optimization</h3><p>Analyze demand and capacity, screen infeasible plans and benchmark a bounded set of configuration and placement pairs.</p><small>Output: recommendation engine + measured comparisons</small></div></li>\n<li><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><circle cx=\"12\" cy=\"7\" r=\"4\"/><path d=\"M4 22v-3a8 8 0 0 1 16 0v3\"/></svg></span><div><h3>Agent coordination</h3><p>Add the orchestrator and three specialists using the same underlying services, validation and approval.</p><small>Output: agent-assisted recommendation workflow</small></div></li>\n<li><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M9 3h6m-5 0v6l-6 10a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2L14 9V3M7 15h10\"/></svg></span><div><h3>Experimental evaluation</h3><p>Compare defaults, native methods and AIXORA with / without agents; quantify benefits, failures and overhead.</p><small>Output: reproducible comparative evidence</small></div></li>\n<li class=\"conditional\"><span class=\"editorial-icon\"><svg class=\"note-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M4 8a8 8 0 0 1 14-3l2 3M20 3v5h-5M20 16A8 8 0 0 1 6 19l-2-3m0 5v-5h5\"/></svg></span><div><h3>Predictive learning · if feasible</h3><p>If sufficient history and time exist, test forecasts of demand, completion time and GPU availability.</p><small>Conditional output: validated predictive component</small></div></li>\n</ol></section><section data-core=\"deliverables\"><div class=\"deliverables\"><h3>Eight concrete deliverables</h3><ol><li>Working research prototype</li><li>Documented architecture</li><li>Workload profiling + infrastructure discovery</li><li>Configuration, parallelism + GPU-allocation recommendations</li><li>Controlled benchmark + comparison mechanism</li><li>Agent-assisted recommendation interface</li><li>Reproducible baseline + comparative results</li><li>Final report: methods, findings, limits + future work</li></ol></div></section><section data-core=\"scope prediction roadmap\"><div class=\"scope-bands\"><section><span class=\"micro\">REQUIRED</span><p>Profiling, demand and capacity analysis, joint recommendations; controlled benchmarks; agent-assisted explanation; approval safeguards; evaluation and reporting.</p></section><section><span class=\"micro\">CONDITIONAL</span><p>Learned prediction, changing-demand re-evaluation, additional workloads and compatible framework comparisons.</p></section><section><span class=\"micro\">OUTSIDE INITIAL SCOPE</span><p>Large multi-cluster optimization, universal technology support, automatic framework migration, replacement of existing GPU schedulers and unrestricted autonomous production changes.</p></section></div></section>",
      "short": "Delivery & investment gates",
      "cls": "",
      "format": "a4"
    },
    {
      "kicker": "COMPETITION / EXPANSION / SOURCES",
      "title": "The integration thesis must beat capable alternatives.",
      "html": "<section data-core=\"positioning\"><table class=\"table-compare\"><thead><tr><th>Foundation</th><th>Existing contribution</th><th>AIXORA question</th></tr></thead><tbody>\n        <tr><td><a href=\"https://www.usenix.org/conference/osdi21/presentation/qiao\" target=\"_blank\" rel=\"noopener\">Pollux · OSDI 2021</a></td><td>Jointly tunes training settings and cluster GPU allocation for goodput.</td><td>Can joint recommendations help across training and inference on shared GPUs?</td></tr>\n        <tr><td><a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Profiler / AIConfigurator</a></td><td>Inference profiling, parallelism and deployment configuration.</td><td>Can coordinated workload and resource decisions add value?</td></tr><tr><td><a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Planner</a></td><td>Inference scaling, traffic prediction and advisory recommendations.</td><td>How can broader decisions complement native controls?</td></tr><tr><td><a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">PyTorch FSDP</a></td><td>Distributed training and memory-efficient execution.</td><td>Which compatible strategy suits the workload and hardware?</td></tr><tr><td><a href=\"https://doi.org/10.1145/3774904.3792953\" target=\"_blank\" rel=\"noopener\">Inference tuning</a> / GPU schedulers</td><td>Parameter search, job placement and resource management.</td><td>Does joint evaluation improve choices across constraints?</td></tr></tbody></table><p class=\"small\">AIXORA tests whether a recommendation layer can improve training and inference decisions on shared GPUs using existing tools, and whether agents add value over the same optimizer.</p></section><section data-core=\"roadmap prediction scope\"><div class=\"horizon-timeline\"><section><span>NOW / CAPSTONE</span><h3>Validate joint decisions</h3><p>A single-host, recommendation-mode prototype and controlled research comparisons.</p></section><section><span>CONDITIONAL EXTENSION</span><h3>Learn from measured history</h3><p>Validate forecasts of demand, completion times and GPU availability if sufficient history exists.</p></section><section><span>FUTURE / PRODUCT</span><h3>Broaden governed optimization</h3><p>Use forecasts to plan workload timing and capacity investment. Explore best-fit technology, continuous tuning, multiple clusters and governed automation.</p></section></div></section><div class=\"investment-close\"><h3>What would justify the next investment?</h3><p>Reproducible incremental value after overhead, a repeatable operational need, manageable integration and a buyer willing to pay. These are gates to investigate, not claims already established.</p></div><section data-core=\"references\"><h3>Selected references</h3><div class=\"refs\"><ol data-source-block=\"aixora-block-200\" start=\"1\"><li>MBZUAI, <em>MAAI7501 Artificial Intelligence in Production</em>, Fall 2026 course syllabus and Applied AI Hub materials.</li></ol><ol data-source-block=\"aixora-block-201\" start=\"2\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Profiler and AIConfigurator</a>. Existing capabilities for inference profiling, parallelism selection, and deployment configuration.</li></ol><ol data-source-block=\"aixora-block-202\" start=\"3\"><li>NVIDIA, <a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Planner</a>. Native inference scaling and performance-driven resource planning.</li></ol><ol data-source-block=\"aixora-block-203\" start=\"4\"><li>PyTorch, <a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">Fully Sharded Data Parallel</a>. Distributed training and memory-management techniques.</li></ol><ol data-source-block=\"aixora-block-204\" start=\"5\"><li><em>llm-tuna: Hyperparameter Optimization for LLM Inference</em>, ACM Web Conference 2026. <a href=\"https://doi.org/10.1145/3774904.3792953\" target=\"_blank\" rel=\"noopener\">DOI: 10.1145/3774904.3792953</a>. Automated search for inference configurations.</li></ol><ol data-source-block=\"aixora-block-205\" start=\"6\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/cli/disaggregated-serving/sizing-with-ai-configurator\" target=\"_blank\" rel=\"noopener\">AIConfigurator Sizing Guide</a>. Configuration estimation and candidate deployment layouts.</li></ol>\n        <ol start=\"7\"><li>Qiao et al., <a href=\"https://www.usenix.org/conference/osdi21/presentation/qiao\" target=\"_blank\" rel=\"noopener\">Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning</a>, OSDI 2021.</li><li>IBM, <a href=\"https://www.ibm.com/think/topics/history-of-artificial-intelligence\" target=\"_blank\" rel=\"noopener\">The history of AI</a>.</li><li>IEA, <a href=\"https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary\" target=\"_blank\" rel=\"noopener\">Key Questions on Energy and AI</a>, 2026.</li></ol></div></section>",
      "short": "Competition & expansion",
      "cls": "sources-page",
      "format": "a4"
    }
  ],
  "coverage": [
    {
      "id": "problem",
      "label": "Problem and motivation",
      "source": "2. Problem Statement",
      "meaning": "Requirements, configurations and constrained GPU resources create a coupled decision."
    },
    {
      "id": "question",
      "label": "Original research question",
      "source": "3. Research Question",
      "meaning": "The formal research question is retained verbatim in every edition."
    },
    {
      "id": "workloads",
      "label": "Training / fine-tuning and inference",
      "source": "1, 5.1, 7, 9",
      "meaning": "Both selected workload categories remain; broader workloads stay a longer-term vision."
    },
    {
      "id": "joint",
      "label": "Joint configuration, parallelism and GPU allocation",
      "source": "5.2–5.3",
      "meaning": "How work runs and where it runs are evaluated together."
    },
    {
      "id": "profile",
      "label": "Profiling and infrastructure inventory",
      "source": "5.1, 6",
      "meaning": "Workload characteristics, hardware/software, topology and current allocations inform choices."
    },
    {
      "id": "roles",
      "label": "Orchestrator + Compute, Reliability, Cost Agents",
      "source": "5.4",
      "meaning": "Four original roles; no extra agent or newly assigned authority."
    },
    {
      "id": "services",
      "label": "Shared services remain separate from agents",
      "source": "6.B",
      "meaning": "Profiling, inventory, configuration, placement and conditional prediction are shared services."
    },
    {
      "id": "feasibility",
      "label": "Feasibility and controlled benchmarking",
      "source": "5.5, 6.B",
      "meaning": "Finite candidate generation, compatibility checks and measured comparisons remain."
    },
    {
      "id": "governance",
      "label": "Independent validation and human approval",
      "source": "5.4, 6.B",
      "meaning": "The initial prototype is recommendation-only; high-impact changes require approval."
    },
    {
      "id": "execution",
      "label": "Existing infrastructure executes workloads",
      "source": "5, 6.A",
      "meaning": "AIXORA complements native frameworks and schedulers; it does not replace them."
    },
    {
      "id": "prediction",
      "label": "Historical learning is conditional",
      "source": "5.6, 6.C",
      "meaning": "Predictions require sufficient data and validation; they are not a core prerequisite."
    },
    {
      "id": "uses",
      "label": "All five use cases",
      "source": "7",
      "meaning": "Training, shared GPUs, inference, changing demand and future technology selection remain."
    },
    {
      "id": "validation",
      "label": "Four comparison arms and matched methods",
      "source": "3, 8–9",
      "meaning": "Defaults, native methods, AIXORA without agents and AIXORA with agents retain their purpose."
    },
    {
      "id": "metrics",
      "label": "Measurements, failures, uncertainty and overhead",
      "source": "9",
      "meaning": "Original evaluation areas remain; no outperformance is asserted."
    },
    {
      "id": "testbed",
      "label": "Conditional single-host, eight-A100 testbed",
      "source": "10",
      "meaning": "8 × A100 80GB remains subject to approved access and availability."
    },
    {
      "id": "method",
      "label": "Five delivery phases",
      "source": "8",
      "meaning": "Baseline, optimization, agents, evaluation and conditional prediction remain."
    },
    {
      "id": "scope",
      "label": "Required, optional and excluded scope",
      "source": "10",
      "meaning": "No unrestricted autonomy, universal support or large multi-cluster capstone commitment."
    },
    {
      "id": "deliverables",
      "label": "All eight deliverable categories",
      "source": "11",
      "meaning": "Prototype through final report remain represented."
    },
    {
      "id": "positioning",
      "label": "Research contribution and existing tools",
      "source": "12–13",
      "meaning": "Integration is a thesis to test, not a claim that scheduling or tuning is newly invented."
    },
    {
      "id": "roadmap",
      "label": "Longer-term product vision",
      "source": "14",
      "meaning": "Prediction, multi-server coordination, technology choice and controlled deployment remain future work."
    },
    {
      "id": "references",
      "label": "All six original references",
      "source": "Selected References",
      "meaning": "The original six entries and five URL targets are retained."
    }
  ],
  "architecture": [
    {
      "id": "req-inference",
      "title": "Inference · chatbot / RAG",
      "text": "User concurrency, demand, latency / throughput / quality.",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Inference · student chatbot / RAG",
      "originalText": "Fast response, user concurrency, latency and quality targets."
    },
    {
      "id": "req-training",
      "title": "Training / fine-tuning",
      "text": "Model, dataset, memory, deadline, fixed-task completion.",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Training · research fine-tuning",
      "originalText": "Model, dataset, deadline, memory and fixed-task completion."
    },
    {
      "id": "req-infrastructure",
      "title": "Infrastructure",
      "text": "GPU capacity / VRAM, topology, busy jobs, installed stack, priorities.",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Constraints · existing software + GPUs",
      "originalText": "Available devices, topology, busy jobs, installed stack and workload priorities."
    },
    {
      "id": "master",
      "title": "Master Orchestrator",
      "text": "Reconciles objectives + evidence-backed proposals.",
      "source": "PDF; manuscript §5.4",
      "treatment": "Restored",
      "originalTitle": "Master Orchestrator",
      "originalText": "Coordinates competing objectives through shared tools and evidence-backed agent proposals."
    },
    {
      "id": "compute",
      "title": "Compute Agent",
      "text": "Configuration / parallelism, placement / performance.",
      "source": "PDF; manuscript §5.4",
      "treatment": "Restored",
      "originalTitle": "Compute Agent",
      "originalText": "Configuration, parallelism, placement and execution performance."
    },
    {
      "id": "reliability",
      "title": "Reliability Agent",
      "text": "Health / failures, recovery / operational risk.",
      "source": "PDF; manuscript §5.4",
      "treatment": "Restored",
      "originalTitle": "Reliability Agent",
      "originalText": "Health, failures, recovery requirements and operational risk."
    },
    {
      "id": "cost",
      "title": "Cost Agent",
      "text": "Resource use / GPU-hours / efficiency.",
      "source": "PDF; manuscript §5.4",
      "treatment": "Restored",
      "originalTitle": "Cost Agent",
      "originalText": "GPU-hours, computing resource use and efficiency."
    },
    {
      "id": "profiler",
      "title": "Workload Profiler",
      "text": "Requirements, behavior + baseline above.",
      "source": "PDF; manuscript §5.1, §6.B",
      "treatment": "Restored",
      "originalTitle": "Workload Profiler",
      "originalText": "Model, workload type, data, demand, latency/deadline/quality, memory needs and baseline."
    },
    {
      "id": "inventory",
      "title": "HW / SW Inventory",
      "text": "Available resources, current load + allocations.",
      "source": "PDF; manuscript §5.3, §6.B",
      "treatment": "Restored",
      "originalTitle": "Hardware / Software Inventory",
      "originalText": "GPU capacity, VRAM, topology, installed runtimes, current load and allocations.",
      "reviewText": "GPU Demand & Capacity Intelligence combines current demand and estimated workload needs with the hardware and software inventory, free and occupied GPUs, allocations and reservations. It flags conflicts and opportunities to use existing capacity better. This is a core shared service used by Compute, Reliability and Cost."
    },
    {
      "id": "config-optimizer",
      "title": "Configuration / Parallelism Optimizer",
      "text": "Framework, batch, precision, memory management / sharding, replication; TP / DP / PP / FSDP.",
      "source": "PDF; manuscript §5.2, §6.B",
      "treatment": "Restored",
      "originalTitle": "Configuration & Parallelism Optimizer",
      "originalText": "Framework settings, batch, precision, memory management, sharding, replication and TP / DP / PP / FSDP."
    },
    {
      "id": "allocation-optimizer",
      "title": "GPU Allocation Optimizer",
      "text": "2 / 4 / 8 GPUs; links, shared loads, reservations.",
      "source": "PDF; manuscript §5.3, §7.2",
      "treatment": "Restored",
      "originalTitle": "GPU Placement & Allocation Optimizer",
      "originalText": "Which 2 / 4 / 8 GPUs; links, shared loads, job priorities and resource reservations."
    },
    {
      "id": "predictor",
      "title": "Predictive Estimates · optional",
      "text": "Only with sufficient data and validation; see future estimates below.",
      "source": "PDF; manuscript §5.6, §6.C",
      "treatment": "Qualified",
      "originalTitle": "Predictive Estimates · conditional",
      "originalText": "Demand, resource need, execution time and candidate performance; use only after sufficient data and validation.",
      "reviewText": "Learned forecasts are conditional on sufficient measured history. Test future demand, expected workload completion and GPU availability against observed outcomes before using forecasts to inform workload timing."
    },
    {
      "id": "profile-step",
      "title": "1 · Profile",
      "text": "Requirements + workload / inventory baseline.",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "1 · Profile & discover",
      "originalText": "Establish workload requirements, infrastructure constraints and baseline.",
      "reviewText": "Profile workload demand, requirements and baseline. Inventory available and occupied GPUs, interconnects, software, allocations and reservations. The resulting constraints and expected resource needs feed joint configuration and placement search."
    },
    {
      "id": "joint-step",
      "title": "2 · Joint search",
      "text": "Finite HOW + WHERE pairs; reject infeasible / incompatible choices.",
      "source": "PDF; manuscript §5.2–5.5",
      "treatment": "Restored",
      "originalTitle": "2 · Joint HOW + WHERE search",
      "originalText": "Generate finite paired candidates; reject incompatible or infeasible combinations."
    },
    {
      "id": "benchmark-step",
      "title": "3 · Benchmark",
      "text": "Speed, memory, GPU-hours, quality / failures.",
      "source": "PDF; manuscript §5.5, §9",
      "treatment": "Restored",
      "originalTitle": "3 · Benchmark & compare",
      "originalText": "Measure speed, latency/throughput, memory, GPU-hours, quality and failures."
    },
    {
      "id": "decide-step",
      "title": "4 · Recommend",
      "text": "Feasible choice; log tests / rejections, reasons, results, evidence / trade-offs.",
      "source": "PDF; manuscript §5.5",
      "treatment": "Restored",
      "originalTitle": "4 · Explain & recommend",
      "originalText": "Record tested choices, results, rejection reasons and trade-offs; select a feasible option."
    },
    {
      "id": "example-inference",
      "title": "Inference / vLLM",
      "text": "TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Inference / vLLM",
      "originalText": "TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1",
      "reviewText": "TP=1, 2 replicas | TP=2, 1 replica | TP=4, 1 replica. Illustrative candidates, subject to compatibility checks and benchmarking."
    },
    {
      "id": "example-training",
      "title": "Training / PyTorch",
      "text": "DP | FSDP | TP / PP when supported",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Training / PyTorch",
      "originalText": "DP | FSDP | TP / PP when supported"
    },
    {
      "id": "example-placement",
      "title": "GPU placement",
      "text": "2 / 4 / 8 GPUs | topology | shared loads",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "GPU placement",
      "originalText": "2 / 4 / 8 GPUs | topology | shared loads"
    },
    {
      "id": "independent-validation",
      "title": "Independent validation",
      "text": "Feasibility / operational checks; failure → search. Human approval for high-impact changes.",
      "source": "Manuscript §5.4, §6.B",
      "treatment": "Restored safeguard",
      "originalTitle": "Independent validation → human approval",
      "originalText": "Independent feasibility / operational checks. Human approval for high-impact changes. Failed checks → candidate search."
    },
    {
      "id": "approved-plan",
      "title": "Approved plan",
      "text": "Native tools execute the configuration + resource plan. Prototype: recommendation mode.",
      "source": "PDF; manuscript §5.4, §6.B",
      "treatment": "Qualified",
      "originalTitle": "Approved configuration + resource plan",
      "originalText": "Native tools implement approved plans. Prototype authority: recommendation mode."
    },
    {
      "id": "inference-app",
      "title": "L1 · Application",
      "text": "Chatbot / RAG question",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L1 · Application",
      "originalText": "Chatbot / RAG → user question"
    },
    {
      "id": "gateway",
      "title": "L2 · Gateway",
      "text": "Request access",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L2 · Access gateway",
      "originalText": "Request access and routing entry"
    },
    {
      "id": "model-router",
      "title": "Switchyard (opt.)",
      "text": "Model selection",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Optional · Switchyard",
      "originalText": "Selects an eligible model"
    },
    {
      "id": "worker-router",
      "title": "Dynamo (opt.)",
      "text": "Worker selection",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Optional · Dynamo routing",
      "originalText": "Selects a serving worker"
    },
    {
      "id": "inference-engine",
      "title": "L3 · vLLM",
      "text": "Prefill + decode",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L3 · vLLM execution",
      "originalText": "Worker runs prefill + decode"
    },
    {
      "id": "training-app",
      "title": "L1 · Application",
      "text": "Research model + dataset",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L1 · Application",
      "originalText": "Research job → model + dataset"
    },
    {
      "id": "training-submit",
      "title": "L2 / L4 · Submission",
      "text": "Slurm / Kubernetes: queue + GPU request",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L2 / L4 · Submission",
      "originalText": "Slurm / Kubernetes → queue + GPU request"
    },
    {
      "id": "training-engine",
      "title": "L3 · PyTorch / FSDP",
      "text": "Forward + backward",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L3 · PyTorch / FSDP",
      "originalText": "Training / fine-tuning → forward + backward"
    },
    {
      "id": "fleet",
      "title": "L6 · Shared GPU fleet",
      "text": "1 node · 8 × NVIDIA A100 80GB; planned, subject to approved access / resource availability.",
      "source": "PDF; manuscript §10",
      "treatment": "Qualified",
      "originalTitle": "L6 · Shared GPU fleet",
      "originalText": "One node · 8 × NVIDIA A100 80GB. Planned testbed; subject to approved access and resource availability."
    },
    {
      "id": "fleet-policy",
      "title": "Shared capacity / job priorities",
      "text": "Reservations protect other workloads. GPU placement ≠ per-request worker routing.",
      "source": "PDF; manuscript §5.3, §7.2",
      "treatment": "Clarified",
      "originalTitle": "Shared capacity + job priorities",
      "originalText": "Placement and reservations respect current workloads; GPU allocation is not per-request worker routing."
    },
    {
      "id": "inference-output",
      "title": "Returns",
      "text": "Answer → client",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Inference result",
      "originalText": "Generated answer returns to the client."
    },
    {
      "id": "training-output",
      "title": "Saves",
      "text": "Model / checkpoint",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Training result",
      "originalText": "Trained model / checkpoint is saved."
    },
    {
      "id": "support-l4",
      "title": "L4 · Workers / jobs",
      "text": "Docker / Kubernetes / Slurm",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L4 · Worker & job management",
      "originalText": "Docker / Kubernetes / Slurm manage workers and jobs; these are supporting layers, not request hops."
    },
    {
      "id": "support-l5",
      "title": "L5 · GPU runtime",
      "text": "Linux / NVIDIA drivers / CUDA / NCCL",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "L5 · GPU compute foundation",
      "originalText": "Linux / NVIDIA drivers / CUDA / NCCL enable GPU compute; these are supporting layers, not request hops."
    },
    {
      "id": "observe",
      "title": "Observe",
      "text": "TTFT, throughput, step time, VRAM, GPU-hours, failures / outcomes.",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Observe",
      "originalText": "TTFT, throughput, step time, VRAM, GPU-hours, failures and workload outcomes."
    },
    {
      "id": "record",
      "title": "Record",
      "text": "Workload, tested setup, GPU IDs, results, configurations + agent decisions.",
      "source": "PDF; manuscript §5.5, §6.C",
      "treatment": "Restored",
      "originalTitle": "Record",
      "originalText": "Workload + tested setup + GPU IDs + outcomes + configuration history + agent decisions."
    },
    {
      "id": "reevaluate",
      "title": "Re-evaluate",
      "text": "Evidence → next governed recommendation; continuous automation later.",
      "source": "PDF; manuscript §5.6, §10",
      "treatment": "Qualified",
      "originalTitle": "Re-evaluate",
      "originalText": "Measured evidence returns to profiling and the next governed recommendation; continuous automation is later."
    },
    {
      "id": "study-default",
      "title": "A · Default / current",
      "text": "Baseline",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "A · Existing / default",
      "originalText": "Establish baseline performance."
    },
    {
      "id": "study-native",
      "title": "B · Native / conventional",
      "text": "Tools / manual tuning",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "B · Native / conventional",
      "originalText": "Compare established tools and manual tuning."
    },
    {
      "id": "study-no-agents",
      "title": "C · AIXORA − agents",
      "text": "Optimizer value",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "C · AIXORA without agents",
      "originalText": "Measure joint optimizer contribution."
    },
    {
      "id": "study-agents",
      "title": "D · AIXORA + agents",
      "text": "Additional agent value",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "D · AIXORA with agents",
      "originalText": "Isolate additional agent contribution."
    },
    {
      "id": "study-matching",
      "title": "Matched protocol",
      "text": "Same underlying optimizer where possible; comparable workloads / model versions / hardware / measurements. Repeat where feasible. Report uncertainty, failures / no improvement and full profiling / benchmark overhead.",
      "source": "Manuscript §9",
      "treatment": "Restored safeguard",
      "originalTitle": "Matched research protocol · not a live-request stage",
      "originalText": "Use the same underlying optimizer wherever possible; comparable workloads, model versions, hardware and measurements. Repeat where feasible; report uncertainty, failed/no-improvement cases and full profiling/benchmark overhead.",
      "reviewText": "Compare C and D with the same optimizer, workload, model version, host conditions and measurement method. Repeat where feasible. Report uncertainty, failed configurations, optimization overhead and cases with no improvement."
    },
    {
      "id": "future-serving",
      "title": "Serving",
      "text": "vLLM / SGLang / TensorRT-LLM",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Compatible serving options",
      "originalText": "vLLM / SGLang / TensorRT-LLM"
    },
    {
      "id": "future-training",
      "title": "Training",
      "text": "PyTorch FSDP / DeepSpeed / Megatron Core",
      "source": "PDF",
      "treatment": "Restored",
      "originalTitle": "Compatible training options",
      "originalText": "PyTorch FSDP / DeepSpeed / Megatron Core"
    },
    {
      "id": "future-coordination",
      "title": "Coordination",
      "text": "NVIDIA Dynamo; AIXORA Master Orchestrator ≠ Dynamo Planner.",
      "source": "PDF; manuscript §13",
      "treatment": "Clarified",
      "originalTitle": "Coordination is distinct",
      "originalText": "For example, NVIDIA Dynamo. The AIXORA Master Orchestrator is not NVIDIA Dynamo Planner."
    },
    {
      "id": "future-fit",
      "title": "Technology",
      "text": "Tune installed tools first. Retain / propose migration by performance, compatibility, migration effort, reliability, risk + cost.",
      "source": "PDF; manuscript §7.5",
      "treatment": "Qualified",
      "originalTitle": "Best-fit technology choice",
      "originalText": "Tune installed technology first. Compare compatible stacks later; retain or propose migration using measured performance, compatibility, migration effort, reliability, risk and cost."
    },
    {
      "id": "future-learning",
      "title": "Prediction · conditional",
      "text": "Train with enough history; demand / GPU need, execution time / candidate performance; validate against actuals.",
      "source": "PDF; manuscript §5.6",
      "treatment": "Restored",
      "originalTitle": "Predictive learning · optional / later",
      "originalText": "Train with enough real history; forecast demand / GPU need, estimate execution time / candidate performance, and validate against actuals."
    },
    {
      "id": "future-scale",
      "title": "Scale",
      "text": "Multiple servers / clusters / clouds; outside the capstone.",
      "source": "PDF; manuscript §14",
      "treatment": "Qualified",
      "originalTitle": "Autonomy + scale · future",
      "originalText": "Multiple servers / clusters; wider cloud environments are future illustrations, not capstone requirements."
    },
    {
      "id": "future-safety",
      "title": "Governed autonomy",
      "text": "Safety limits, rollback / recovery; no unrestricted capstone production changes.",
      "source": "PDF; manuscript §10, §14",
      "treatment": "Qualified",
      "originalTitle": "Governed future changes",
      "originalText": "Safety limits, rollback and recovery; controlled autonomous deployment is future work. No unrestricted capstone production changes."
    },
    {
      "id": "research-claim",
      "title": "Hypothesis",
      "text": "Joint configuration + parallelism + GPU allocation beats meaningful baselines; measure agent value separately. Superiority is unproven.",
      "source": "PDF; manuscript §3, §9, §12",
      "treatment": "Qualified",
      "originalTitle": "Research claim to test",
      "originalText": "Joint configuration + parallelism + GPU placement should improve outcomes against meaningful baselines, with agent value measured separately. Superiority remains a hypothesis."
    }
  ]
};

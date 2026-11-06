// Approved Technical Investment Note projection. Regenerate with web/scripts/aixora-note.mjs.
export const aixoraNote = {
  "name": "Technical Investment Note",
  "sourceSha256": "375aa76d296ebb9fa5cb618c1ad957129751da55cc0d6fc44ec7bd93f2e21f52",
  "approvedReview": "0d5fb63f",
  "contentSha256": "b576d341a0fbd5cd28697548e4c8b0c56123bd43826fa7df7ba407514f1731d4",
  "pages": [
    {
      "title": "Joint optimization is the thesis. Evidence is the test.",
      "short": "Problem & research question",
      "html": "<p class=\"eyebrow\">01 / PROBLEM, MOTIVATION & RESEARCH</p><section data-core=\"problem workloads joint\"><p class=\"measure\">An AI workload can fit in memory and still run poorly. Configuration, parallelism, GPU placement and neighboring work affect one another. Teams must reconcile these choices with performance, reliability and resource constraints.</p><p class=\"measure\">Consider a fine-tuning job and an inference service sharing GPUs. Their memory, execution-time and response-time needs differ. Choosing the execution strategy together with the allocation is the decision AIXORA investigates.</p></section><section data-core=\"joint\"><div class=\"coupled\" aria-label=\"Joint configuration and GPU allocation\"><div><span>HOW THE WORK RUNS</span><strong>Configuration + parallelism</strong><p>Framework settings, precision, batching, sharding, replication and distribution across GPUs.</p></div><b aria-hidden=\"true\">↔</b><div><span>WHERE THE WORK RUNS</span><strong>GPU placement + allocation</strong><p>Available devices, memory, interconnects, competing allocations and workload priorities.</p></div></div></section><section data-core=\"question validation\"><p class=\"core-quote\">Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</p></section><section data-core=\"positioning\"><p class=\"measure\">Useful foundations already exist: NVIDIA Dynamo Profiler generates inference deployment recommendations <a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">[2]</a>; Dynamo Planner targets inference scaling and also supports advisory operation <a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">[3]</a>; PyTorch FSDP addresses distributed-training sharding <a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">[4]</a>.</p><div class=\"boundary\">The gap is an integration hypothesis: can requirements-aware coordination across workload configuration, placement and competing objectives add measurable value beyond these tools?</div></section><section data-core=\"testbed scope\"><p class=\"manifest-line\"><strong>Initial testbed:</strong> one server with <strong>8 × NVIDIA A100 80GB</strong>, subject to approved access and resource availability. Selected workloads and compatible frameworks keep the capstone bounded.</p></section><p class=\"sources\">Evidence boundary: this proposal establishes a research and product thesis. Performance gains, agent value, prediction accuracy, customer demand and economic benefit remain unproven.</p>"
    },
    {
      "title": "Define the candidate before asking an agent to judge it.",
      "short": "Optimization contract",
      "html": "<p class=\"eyebrow\">02 / OPTIMIZATION CONTRACT</p><section data-core=\"profile joint feasibility workloads\"><p class=\"lead\">A candidate combines execution settings, a parallelism strategy and a GPU allocation.</p><div class=\"rule-pair\"><div><h3>Configuration decision</h3><p>Framework settings; batch size and precision; memory management and sharding; data, tensor and pipeline parallelism; replication; workload-specific training or inference settings.</p></div><div><h3>Allocation decision</h3><p>GPU capacity and VRAM; current allocations; device/server connectivity; priorities; workload requirements; compatibility with the available infrastructure.</p></div></div><div class=\"process\"><div><strong>Profile + discover</strong><p>Characterize the workload, requirements, software environment and available resources.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Generate + screen</strong><p>Produce a manageable set of compatible choices and eliminate infeasible alternatives.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Benchmark + compare</strong><p>Evaluate performance, memory use, resource cost and reliability against actual workload requirements.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Explain + recommend</strong><p>Record the tested candidates, measured outcomes, trade-offs and reasons for selection or rejection.</p></div></div></section><div class=\"boundary\">A feasible configuration is not automatically the best configuration. Compare complete choices against fixed workload requirements and measured outcomes; record infeasible and failed candidates.</div><section data-core=\"uses\"><h3>Five operating situations</h3><p class=\"measure\">The source covers training/fine-tuning, shared GPU infrastructure and inference performance; changing demand may be explored through controlled workload changes; best-fit technology selection remains a future extension. Suitable configurations and allocations differ by workload requirements.</p></section>"
    },
    {
      "title": "Separate coordinating agents from optimization services.",
      "short": "Control architecture",
      "html": "<p class=\"eyebrow\">03 / CONTROL PLANE & APPROVAL</p><section data-core=\"profile joint roles services feasibility governance execution prediction\"><div class=\"architecture\" aria-label=\"Requirements through governed recommendations to existing execution systems with monitoring feedback\"><div class=\"arch-input\"><strong>Requirements + workload + infrastructure discovery</strong><p>Model/task · data and demand · targets/deadlines · GPU memory/topology · current allocations · compatible runtimes</p></div><p class=\"arch-arrow\" aria-hidden=\"true\">↓</p><div class=\"arch-control\"><strong>Master AI Orchestrator</strong><div class=\"arch-agents\"><div><b>Compute Agent</b><span>Configurations, parallelism, placement and performance.</span></div><div><b>Reliability Agent</b><span>Health, failures, recovery requirements and operational risk.</span></div><div><b>Cost Agent</b><span>Resource use, GPU-hours and efficiency.</span></div></div></div><p class=\"arch-arrow\" aria-hidden=\"true\">↓</p><div class=\"arch-services\"><strong>Shared optimization services — used by the agents</strong><ul><li>Workload profiling</li><li>Hardware/software inventory</li><li>Configuration and parallelism optimization</li><li>GPU placement/allocation optimization</li><li>Predictive estimates, where available</li></ul></div><p class=\"arch-arrow\" aria-hidden=\"true\">↓</p><div class=\"arch-stage\"><strong>Configuration evaluation</strong><p>Generate a finite candidate set, reject incompatible choices, benchmark and compare measured outcomes.</p></div><p class=\"arch-arrow\" aria-hidden=\"true\">↓</p><div class=\"arch-stage approval\"><strong>Independent validation + approval</strong><p>Check feasibility and constraints. Human approval remains required for high-impact changes.</p></div><p class=\"arch-arrow\" aria-hidden=\"true\">↓</p><div class=\"arch-stage execution\"><strong>Existing execution systems</strong><p>Native schedulers, training/inference frameworks and GPU hardware execute approved plans.</p></div><div class=\"arch-feedback\"><strong>Monitoring → evidence for the next decision</strong><p>Execution results, GPU measurements, configurations and agent decisions support comparison and optional prediction-model development.</p></div></div></section><section data-core=\"governance execution prediction scope\"><div class=\"boundary\">Prototype authority: recommendation mode. Existing infrastructure executes workloads. Significant changes need validation and human approval. Predictive learning is optional and depends on sufficient data and validation.</div></section>"
    },
    {
      "title": "Existing systems execute. Measurements inform the next choice.",
      "short": "Execution & feedback",
      "html": "<p class=\"eyebrow\">04 / EXECUTION & LEARNING BOUNDARY</p><section data-core=\"execution governance prediction\"><div class=\"rule-pair\"><div><h3>Training / fine-tuning</h3><p>Existing training frameworks execute selected fixed model-development tasks using compatible distribution and memory strategies.</p></div><div><h3>Inference</h3><p>Existing serving frameworks execute requests using compatible batching, replicas, memory settings and parallelism.</p></div></div><p class=\"measure\">Native schedulers and execution frameworks retain their operational roles. Batch processing follows an appropriate native execution path. AIXORA recommends how these systems should be configured and used; it does not replace their execution or scheduling mechanisms.</p><div class=\"process\"><div><strong>Observe</strong><p>Execution outcomes, GPU measurements, configurations and agent decisions.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Retain</strong><p>Historical workload measurements and optimization outcomes.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Validate optional prediction</strong><p>Where enough data exists, evaluate demand, resource, duration and candidate-performance estimates against actual results.</p></div><span class=\"arrow\" aria-hidden=\"true\">↓</span><div><strong>Inform the next comparison</strong><p>Use validated evidence in subsequent recommendations; keep constraints and approval boundaries intact.</p></div></div></section><section data-core=\"governance execution prediction scope\"><div class=\"boundary\">Prototype authority: recommendation mode. Existing infrastructure executes workloads. Significant changes need validation and human approval. Predictive learning is optional and depends on sufficient data and validation.</div></section><h3>Technology compatibility remains explicit</h3><p class=\"measure\">vLLM, SGLang, TensorRT-LLM, NVIDIA Dynamo, PyTorch FSDP, DeepSpeed and Megatron Core serve different purposes. Compare them only within appropriate compatible deployment arrangements. Broader technology selection is a future extension.</p>"
    },
    {
      "title": "Separate optimization gains from coordination gains.",
      "short": "Evaluation controls",
      "html": "<p class=\"eyebrow\">05 / EXPERIMENTAL DESIGN</p><section data-core=\"validation\"><table class=\"table-role table-narrow\"><thead><tr><th>Comparison</th><th>What it establishes</th></tr></thead><tbody><tr><td>Existing / default configuration</td><td>Baseline execution performance.</td></tr><tr><td>Native / conventional optimization</td><td>A meaningful comparison with established tools.</td></tr><tr><td>AIXORA without agents</td><td>The contribution of joint configuration and allocation optimization.</td></tr><tr><td>AIXORA with agents</td><td>The additional contribution of agent coordination.</td></tr></tbody></table></section><section data-core=\"validation metrics\"><div class=\"boundary\">Agentic and non-agentic AIXORA use the same underlying optimization methods wherever possible. Workloads, model versions, hardware conditions and measurement methods remain comparable. Repeat where feasible; report uncertainty, failed configurations, optimization overhead and cases with no improvement.</div></section><section data-core=\"metrics prediction\"><table class=\"table-metrics table-small\"><thead><tr><th>Area</th><th>Measures</th></tr></thead><tbody><tr><td>Training efficiency</td><td>Fixed-task completion time, processing speed and GPU-hours.</td></tr><tr><td>Inference performance</td><td>Response time, throughput and requests meeting targets.</td></tr><tr><td>Resources and cost</td><td>GPU memory, resource use, GPU-hours and resources per completed workload.</td></tr><tr><td>Configuration quality</td><td>Feasibility, successful execution and measured improvements.</td></tr><tr><td>Agent effectiveness</td><td>Recommendation correctness, policy compliance and consistency.</td></tr><tr><td>Optimization overhead</td><td>Profiling/benchmark time and GPU resources consumed.</td></tr><tr><td>Prediction</td><td>Forecast accuracy, only where implemented.</td></tr></tbody></table></section><div class=\"boundary\">Report no-improvement cases and full profiling/benchmark overhead. Claims about agent effectiveness, forecast accuracy or performance gains require experimental evidence.</div>"
    },
    {
      "title": "Bound the capstone before extending the product.",
      "short": "Prototype plan",
      "html": "<p class=\"eyebrow\">06 / PROTOTYPE & DELIVERY</p><section data-core=\"testbed scope\"><p class=\"manifest-line\"><strong>Initial testbed:</strong> one server with <strong>8 × NVIDIA A100 80GB</strong>, subject to approved access and resource availability. Selected workloads and compatible frameworks keep the capstone bounded.</p></section><section data-core=\"method prediction\"><div class=\"phases\"><div><h3>1 · Baseline and discovery</h3><p>Select workloads, inventory infrastructure and record baseline measurements.</p></div><div><h3>2 · Joint optimization</h3><p>Implement profiling, feasibility checks, configuration recommendations and allocation evaluation.</p></div><div><h3>3 · Agent coordination</h3><p>Add the orchestrator and specialist recommendations using the same shared services.</p></div><div><h3>4 · Experimental evaluation</h3><p>Compare defaults, native tools, non-agentic AIXORA and agentic AIXORA.</p></div><div><h3>5 · Predictive learning — if feasible</h3><p>Train and validate a small predictor only if the available history and implementation capacity support it.</p></div></div></section><h3>Deliverables</h3><section data-core=\"deliverables\"><ul class=\"compact-grid\"><li>Working research prototype.</li><li>Documented architecture.</li><li>Workload profiling and infrastructure discovery.</li><li>Configuration, parallelism and GPU-allocation recommendations.</li><li>Controlled benchmarking and comparison.</li><li>Agent-assisted recommendation interface.</li><li>Reproducible baseline and comparative results.</li><li>Final report: findings, limitations and future work.</li></ul></section><section data-core=\"scope prediction roadmap\"><div class=\"two-col\"><section><h3>Required capstone</h3><p>Profiling, requirements/constraint analysis, joint recommendations, controlled benchmarks, agent-assisted explanation, safeguards and experimental reporting.</p></section><section><h3>Conditional extensions</h3><p>Learned prediction, changing-demand re-evaluation, additional workloads and compatible technology comparisons.</p></section></div><p class=\"small\">Outside initial scope: large multi-cluster optimization, support for every AI technology, automatic framework migration, replacement of GPU schedulers and unrestricted autonomous production changes.</p></section>"
    },
    {
      "title": "Position against capable tools, then test the commercial case.",
      "short": "Positioning & sources",
      "html": "<p class=\"eyebrow\">07 / POSITIONING, RISKS & REFERENCES</p><section data-core=\"positioning\"><table class=\"table-compare\"><thead><tr><th>Foundation</th><th>Existing contribution</th><th>AIXORA question</th></tr></thead><tbody><tr><td><a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Profiler / AIConfigurator</a></td><td>Inference profiling, parallelism and deployment configuration.</td><td>Can coordinated workload and resource decisions add value?</td></tr><tr><td><a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Planner</a></td><td>Inference scaling, traffic prediction and advisory recommendations.</td><td>How can broader decisions complement native controls?</td></tr><tr><td><a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">PyTorch FSDP</a></td><td>Distributed training and memory-efficient execution.</td><td>Which compatible strategy suits the workload and hardware?</td></tr><tr><td><a href=\"https://doi.org/10.1145/3774904.3792953\" target=\"_blank\" rel=\"noopener\">Inference tuning</a> / GPU schedulers</td><td>Parameter search, job placement and resource management.</td><td>Does joint evaluation improve choices across constraints?</td></tr></tbody></table><p class=\"small\">AIXORA builds above existing execution tools. Its advantage remains to be demonstrated; an agent wrapper is not evidence of a new optimization capability.</p></section><div data-core=\"commercial risks\"><h3>Commercial assumptions remain open</h3><p class=\"measure\">Shared GPU platform teams are a proposed starting customer. Buyer identity, pain magnitude, integration effort, willingness to pay and defensibility are unmeasured. Native tools may provide enough value; coordination may add overhead.</p></div><section data-core=\"roadmap scope prediction\"><p class=\"measure\">The longer-term platform may add predictive capacity planning, continuous re-optimization, multi-server/cluster coordination, best-fit technology recommendations, controlled autonomous deployment and organization-wide performance, cost and resource intelligence. These remain roadmap capabilities, not promised capstone outcomes.</p></section><section data-core=\"references\"><h3>Selected references</h3><div class=\"refs\"><ol data-source-block=\"aixora-block-200\" start=\"1\"><li>MBZUAI, <em>MAAI7501 Artificial Intelligence in Production</em>, Fall 2026 course syllabus and Applied AI Hub materials.</li></ol><ol data-source-block=\"aixora-block-201\" start=\"2\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Profiler and AIConfigurator</a>. Existing capabilities for inference profiling, parallelism selection, and deployment configuration.</li></ol><ol data-source-block=\"aixora-block-202\" start=\"3\"><li>NVIDIA, <a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Planner</a>. Native inference scaling and performance-driven resource planning.</li></ol><ol data-source-block=\"aixora-block-203\" start=\"4\"><li>PyTorch, <a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">Fully Sharded Data Parallel</a>. Distributed training and memory-management techniques.</li></ol><ol data-source-block=\"aixora-block-204\" start=\"5\"><li><em>llm-tuna: Hyperparameter Optimization for LLM Inference</em>, ACM Web Conference 2026. <a href=\"https://doi.org/10.1145/3774904.3792953\" target=\"_blank\" rel=\"noopener\">DOI: 10.1145/3774904.3792953</a>. Automated search for inference configurations.</li></ol><ol data-source-block=\"aixora-block-205\" start=\"6\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/cli/disaggregated-serving/sizing-with-ai-configurator\" target=\"_blank\" rel=\"noopener\">AIConfigurator Sizing Guide</a>. Configuration estimation and candidate deployment layouts.</li></ol></div></section>"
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
  ]
};

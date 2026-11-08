// Approved AIXORA demand and capacity edition, 8 November 2026.
export const aixoraDocument = {
  "title": "AIXORA",
  "edition": "Capstone Research Proposal · November 2026",
  "sourceSha256": "12312d0bb3ec3453c06ad7f1e423bf6d56dcf9f53ff79af8ce268500d25d02be",
  "headerSha256": "8d4c23a4872e2acb1b12723445d699990326b5a43e81931d817324ea95be5659",
  "header": "**AIXORA** is a proposed AI infrastructure optimization platform that connects workload requirements and demand with the computing capacity an organization owns or rents. It evaluates how workloads run and where they run together, including execution settings, parallelism and GPU allocation. Through controlled benchmarks and agent-assisted evaluation, the capstone will test whether those joint recommendations improve performance or resource efficiency for selected fine-tuning and inference workloads.",
  "headerHtml": "<strong>AIXORA</strong> is a proposed AI infrastructure optimization platform that connects workload requirements and demand with the computing capacity an organization owns or rents. It evaluates how workloads run and where they run together, including execution settings, parallelism and GPU allocation. Through controlled benchmarks and agent-assisted evaluation, the capstone will test whether those joint recommendations improve performance or resource efficiency for selected fine-tuning and inference workloads.",
  "sections": [
    {
      "id": "aixora-cover",
      "title": "AIXORA"
    },
    {
      "id": "aixora-section-1",
      "title": "1. Executive Summary"
    },
    {
      "id": "aixora-section-2",
      "title": "2. Problem Statement"
    },
    {
      "id": "aixora-section-3",
      "title": "3. Research Question"
    },
    {
      "id": "aixora-section-4",
      "title": "4. Project Objectives"
    },
    {
      "id": "aixora-section-5",
      "title": "5. Proposed Solution"
    },
    {
      "id": "aixora-section-6",
      "title": "6. Proposed System Architecture"
    },
    {
      "id": "aixora-section-7",
      "title": "7. Practical Use Cases"
    },
    {
      "id": "aixora-section-8",
      "title": "8. Research Methodology"
    },
    {
      "id": "aixora-section-9",
      "title": "9. Experimental Design and Success Criteria"
    },
    {
      "id": "aixora-section-10",
      "title": "10. Prototype Scope and Feasibility"
    },
    {
      "id": "aixora-section-11",
      "title": "11. Expected Deliverables"
    },
    {
      "id": "aixora-section-12",
      "title": "12. Expected Research Contribution"
    },
    {
      "id": "aixora-section-13",
      "title": "13. Related Work and Research Positioning"
    },
    {
      "id": "aixora-section-14",
      "title": "14. Future Startup Vision"
    },
    {
      "id": "aixora-section-15",
      "title": "15. Conclusion"
    },
    {
      "id": "aixora-section-16",
      "title": "Selected References"
    }
  ],
  "blocks": [
    {
      "key": "aixora-block-1",
      "tag": "h1",
      "raw": "# AIXORA",
      "html": "<h1 data-source-block=\"aixora-block-1\" id=\"aixora-cover\" data-capstone-heading=\"\" tabindex=\"-1\">AIXORA</h1>"
    },
    {
      "key": "aixora-block-2",
      "tag": "h2",
      "raw": "## An Intelligent, Requirements-Aware AI Infrastructure Optimization Platform",
      "html": "<h2 data-source-block=\"aixora-block-2\">An Intelligent, Requirements-Aware AI Infrastructure Optimization Platform</h2>"
    },
    {
      "key": "aixora-block-3",
      "tag": "p",
      "raw": "**Capstone Research Proposal**  \nMaster of Science in Applied Artificial Intelligence  \nMohamed bin Zayed University of Artificial Intelligence",
      "html": "<p data-source-block=\"aixora-block-3\"><strong>Capstone Research Proposal</strong><br>Master of Science in Applied Artificial Intelligence<br>Mohamed bin Zayed University of Artificial Intelligence</p>"
    },
    {
      "key": "aixora-block-4",
      "tag": "p",
      "raw": "**Proposed by:** Mohammad Adnan Abu Jafar  \n**November 2026**",
      "html": "<p data-source-block=\"aixora-block-4\"><strong>Proposed by:</strong> Mohammad Adnan Abu Jafar<br><strong>November 2026</strong></p>"
    },
    {
      "key": "aixora-block-5",
      "tag": "hr",
      "raw": "---",
      "html": "<hr data-source-block=\"aixora-block-5\"></hr>"
    },
    {
      "key": "aixora-block-6",
      "tag": "h2",
      "raw": "## 1. Executive Summary",
      "html": "<h2 data-source-block=\"aixora-block-6\" id=\"aixora-section-1\" data-capstone-heading=\"\" tabindex=\"-1\">1. Executive Summary</h2>"
    },
    {
      "key": "aixora-block-7",
      "tag": "p",
      "raw": "Artificial intelligence workloads, including model training, fine-tuning, and inference, require substantial computing resources. Their performance depends not only on the available hardware but also on how computations are configured, distributed across GPUs, and allocated to those resources.",
      "html": "<p data-source-block=\"aixora-block-7\">Artificial intelligence workloads, including model training, fine-tuning, and inference, require substantial computing resources. Their performance depends not only on the available hardware but also on how computations are configured, distributed across GPUs, and allocated to those resources.</p>"
    },
    {
      "key": "aixora-block-8",
      "tag": "p",
      "raw": "Finding an effective configuration is challenging. Different workloads have different requirements, and an inefficient setup can result in slow execution, wasted computing capacity, higher costs, or failed jobs.",
      "html": "<p data-source-block=\"aixora-block-8\">Finding an effective configuration is challenging. Different workloads have different requirements, and an inefficient setup can result in slow execution, wasted computing capacity, higher costs, or failed jobs.</p>"
    },
    {
      "key": "aixora-block-9",
      "tag": "p",
      "raw": "**AIXORA** is a proposed intelligent platform that helps organizations determine how to run AI workloads effectively using their existing computing infrastructure.",
      "html": "<p data-source-block=\"aixora-block-9\"><strong>AIXORA</strong> is a proposed intelligent platform that helps organizations determine how to run AI workloads effectively using their existing computing infrastructure.</p>"
    },
    {
      "key": "aixora-block-10",
      "tag": "p",
      "raw": "The platform analyzes workload requirements, discovers available hardware, recommends suitable execution configurations and GPU allocations, and evaluates alternatives through controlled experiments.",
      "html": "<p data-source-block=\"aixora-block-10\">The platform analyzes workload requirements, discovers available hardware, recommends suitable execution configurations and GPU allocations, and evaluates alternatives through controlled experiments.</p>"
    },
    {
      "key": "aixora-block-11",
      "tag": "p",
      "raw": "Its key capability is **joint optimization**: deciding how a workload should run, how its computations should be divided across GPUs, and which available resources should execute it.",
      "html": "<p data-source-block=\"aixora-block-11\">Its key capability is <strong>joint optimization</strong>: deciding how a workload should run, how its computations should be divided across GPUs, and which available resources should execute it.</p>"
    },
    {
      "key": "aixora-block-12",
      "tag": "p",
      "raw": "A coordinating AI agent works with specialized Compute, Reliability, and Cost Agents to evaluate recommendations, resolve competing objectives, and explain decisions. Significant infrastructure changes remain subject to validation and human approval.",
      "html": "<p data-source-block=\"aixora-block-12\">A coordinating AI agent works with specialized Compute, Reliability, and Cost Agents to evaluate recommendations, resolve competing objectives, and explain decisions. Significant infrastructure changes remain subject to validation and human approval.</p>"
    },
    {
      "key": "aixora-block-13",
      "tag": "p",
      "raw": "The capstone will develop and evaluate a focused prototype using representative training or fine-tuning and inference workloads. It will compare AIXORA's recommendations against default configurations and established optimization methods to determine whether coordinated optimization provides measurable benefits.",
      "html": "<p data-source-block=\"aixora-block-13\">The capstone will develop and evaluate a focused prototype using representative training or fine-tuning and inference workloads. It will compare AIXORA's recommendations against default configurations and established optimization methods to determine whether coordinated optimization provides measurable benefits.</p>"
    },
    {
      "key": "aixora-block-14",
      "tag": "p",
      "raw": "The longer-term vision extends AIXORA into a broader platform capable of predicting workload demand, continuously improving configurations, and recommending alternative technologies when they offer better results.",
      "html": "<p data-source-block=\"aixora-block-14\">The longer-term vision extends AIXORA into a broader platform capable of predicting workload demand, continuously improving configurations, and recommending alternative technologies when they offer better results.</p>"
    },
    {
      "key": "aixora-block-15",
      "tag": "h2",
      "raw": "## 2. Problem Statement",
      "html": "<h2 data-source-block=\"aixora-block-15\" id=\"aixora-section-2\" data-capstone-heading=\"\" tabindex=\"-1\">2. Problem Statement</h2>"
    },
    {
      "key": "aixora-block-16",
      "tag": "h3",
      "raw": "### Background",
      "html": "<h3 data-source-block=\"aixora-block-16\">Background</h3>"
    },
    {
      "key": "aixora-block-17",
      "tag": "p",
      "raw": "Early AI systems followed rules. Machine learning and deep learning learned from data. Generative AI creates content, while agentic systems can plan and use tools. Training, fine-tuning, inference and agentic applications place different demands on GPUs. As organizations buy or rent compute, they need to know how much is needed, when and how to use it well. [AI history](https://www.ibm.com/think/topics/history-of-artificial-intelligence) and [infrastructure demand](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary).",
      "html": "<p data-source-block=\"aixora-block-17\">Early AI systems followed rules. Machine learning and deep learning learned from data. Generative AI creates content, while agentic systems can plan and use tools. Training, fine-tuning, inference and agentic applications place different demands on GPUs. As organizations buy or rent compute, they need to know how much is needed, when and how to use it well. <a href=\"https://www.ibm.com/think/topics/history-of-artificial-intelligence\" target=\"_blank\" rel=\"noopener\">AI history</a> and <a href=\"https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary\" target=\"_blank\" rel=\"noopener\">infrastructure demand</a>.</p>"
    },
    {
      "key": "aixora-block-18",
      "tag": "p",
      "raw": "Organizations running AI workloads must make several connected decisions:",
      "html": "<p data-source-block=\"aixora-block-18\">Organizations running AI workloads must make several connected decisions:</p>"
    },
    {
      "key": "aixora-block-19",
      "tag": "ul",
      "raw": "- How should a model or workload be configured?\n- How should computations be divided across available GPUs?\n- Which GPUs should execute each workload?\n- How should multiple workloads share limited computing resources?\n- Which configuration best satisfies performance, reliability, and cost requirements?",
      "html": "<ul data-source-block=\"aixora-block-19\"><li>How should a model or workload be configured?</li><li>How should computations be divided across available GPUs?</li><li>Which GPUs should execute each workload?</li><li>How should multiple workloads share limited computing resources?</li><li>Which configuration best satisfies performance, reliability, and cost requirements?</li></ul>"
    },
    {
      "key": "aixora-block-20",
      "tag": "p",
      "raw": "These decisions are difficult for four reasons.",
      "html": "<p data-source-block=\"aixora-block-20\">These decisions are difficult for four reasons.</p>"
    },
    {
      "key": "aixora-block-21",
      "tag": "p",
      "raw": "**Configuration complexity.** AI frameworks offer numerous settings and ways to distribute computations. Selecting suitable combinations requires technical expertise and experimentation.",
      "html": "<p data-source-block=\"aixora-block-21\"><strong>Configuration complexity.</strong> AI frameworks offer numerous settings and ways to distribute computations. Selecting suitable combinations requires technical expertise and experimentation.</p>"
    },
    {
      "key": "aixora-block-22",
      "tag": "p",
      "raw": "**Resource constraints.** GPU memory, computing capacity, hardware connectivity, and competing workloads limit which configurations can run effectively.",
      "html": "<p data-source-block=\"aixora-block-22\"><strong>Resource constraints.</strong> GPU memory, computing capacity, hardware connectivity, and competing workloads limit which configurations can run effectively.</p>"
    },
    {
      "key": "aixora-block-23",
      "tag": "p",
      "raw": "**Different workload requirements.** Training prioritizes efficient model development, while inference often prioritizes response speed and capacity. A configuration suitable for one may perform poorly for another.",
      "html": "<p data-source-block=\"aixora-block-23\"><strong>Different workload requirements.</strong> Training prioritizes efficient model development, while inference often prioritizes response speed and capacity. A configuration suitable for one may perform poorly for another.</p>"
    },
    {
      "key": "aixora-block-24",
      "tag": "p",
      "raw": "**Fragmented optimization.** Existing tools address scheduling, model execution, configuration tuning, or infrastructure monitoring. Coordinating these decisions across workloads and competing requirements can still require substantial manual effort.",
      "html": "<p data-source-block=\"aixora-block-24\"><strong>Fragmented optimization.</strong> Existing tools address scheduling, model execution, configuration tuning, or infrastructure monitoring. Coordinating these decisions across workloads and competing requirements can still require substantial manual effort.</p>"
    },
    {
      "key": "aixora-block-25",
      "tag": "h3",
      "raw": "### Central problem",
      "html": "<h3 data-source-block=\"aixora-block-25\">Central problem</h3>"
    },
    {
      "key": "aixora-block-26",
      "tag": "p",
      "raw": "Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure.",
      "html": "<p data-source-block=\"aixora-block-26\">Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure.</p>"
    },
    {
      "key": "aixora-block-27",
      "tag": "h3",
      "raw": "### Motivation",
      "html": "<h3 data-source-block=\"aixora-block-27\">Motivation</h3>"
    },
    {
      "key": "aixora-block-28",
      "tag": "p",
      "raw": "My background in finance, procurement and operations shapes this question. What work needs to run, what compute is free or committed, and what must each workload deliver? Before investing in more capacity, I want to test what the existing infrastructure can deliver. My Applied AI studies provide the technical foundation for that test. With enough workload history, forecasts could help teams estimate when demand will rise and when GPUs will free up, informing workload timing and capacity investment.",
      "html": "<p data-source-block=\"aixora-block-28\">My background in finance, procurement and operations shapes this question. What work needs to run, what compute is free or committed, and what must each workload deliver? Before investing in more capacity, I want to test what the existing infrastructure can deliver. My Applied AI studies provide the technical foundation for that test. With enough workload history, forecasts could help teams estimate when demand will rise and when GPUs will free up, informing workload timing and capacity investment.</p>"
    },
    {
      "key": "aixora-block-29",
      "tag": "h2",
      "raw": "## 3. Research Question",
      "html": "<h2 data-source-block=\"aixora-block-29\" id=\"aixora-section-3\" data-capstone-heading=\"\" tabindex=\"-1\">3. Research Question</h2>"
    },
    {
      "key": "aixora-block-30",
      "tag": "p",
      "raw": "**Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?**",
      "html": "<p data-source-block=\"aixora-block-30\"><strong>Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?</strong></p>"
    },
    {
      "key": "aixora-block-31",
      "tag": "p",
      "raw": "The research will investigate four supporting questions:",
      "html": "<p data-source-block=\"aixora-block-31\">The research will investigate four supporting questions:</p>"
    },
    {
      "key": "aixora-block-32",
      "tag": "ol",
      "raw": "1. Can workload profiling and hardware discovery identify suitable configurations and eliminate infeasible alternatives?\n2. Does jointly evaluating configuration, parallelism, and GPU placement improve workload performance or resource efficiency?\n3. Does agent-assisted coordination improve the quality and reliability of optimization decisions compared with the same optimization methods without agents?\n4. Can historical execution data improve workload and resource estimates, where sufficient data is available?",
      "html": "<ol data-source-block=\"aixora-block-32\" start=\"1\"><li>Can workload profiling and hardware discovery identify suitable configurations and eliminate infeasible alternatives?</li><li>Does jointly evaluating configuration, parallelism, and GPU placement improve workload performance or resource efficiency?</li><li>Does agent-assisted coordination improve the quality and reliability of optimization decisions compared with the same optimization methods without agents?</li><li>Can historical execution data improve workload and resource estimates, where sufficient data is available?</li></ol>"
    },
    {
      "key": "aixora-block-33",
      "tag": "p",
      "raw": "**Optional forecast evaluation.** If sufficient data exists, compare forecasts of demand, job completion and GPU availability against actual outcomes.",
      "html": "<p data-source-block=\"aixora-block-33\"><strong>Optional forecast evaluation.</strong> If sufficient data exists, compare forecasts of demand, job completion and GPU availability against actual outcomes.</p>"
    },
    {
      "key": "aixora-block-34",
      "tag": "h2",
      "raw": "## 4. Project Objectives",
      "html": "<h2 data-source-block=\"aixora-block-34\" id=\"aixora-section-4\" data-capstone-heading=\"\" tabindex=\"-1\">4. Project Objectives</h2>"
    },
    {
      "key": "aixora-block-35",
      "tag": "p",
      "raw": "AIXORA aims to:",
      "html": "<p data-source-block=\"aixora-block-35\">AIXORA aims to:</p>"
    },
    {
      "key": "aixora-block-36",
      "tag": "ol",
      "raw": "1. Analyze the requirements and execution characteristics of selected AI workloads.\n2. Discover available GPU resources, current allocations, and software constraints.\n3. Generate suitable execution configurations and parallelism strategies.\n4. Recommend GPU placement and resource allocation alongside configuration decisions.\n5. Compare alternatives using repeatable benchmarks.\n6. Coordinate performance, reliability, and cost recommendations through specialized agents.\n7. Explain the evidence, benefits, limitations, and risks behind each recommendation.\n8. Evaluate improvements against appropriate baseline and existing optimization methods.",
      "html": "<ol data-source-block=\"aixora-block-36\" start=\"1\"><li>Analyze the requirements and execution characteristics of selected AI workloads.</li><li>Discover available GPU resources, current allocations, and software constraints.</li><li>Generate suitable execution configurations and parallelism strategies.</li><li>Recommend GPU placement and resource allocation alongside configuration decisions.</li><li>Compare alternatives using repeatable benchmarks.</li><li>Coordinate performance, reliability, and cost recommendations through specialized agents.</li><li>Explain the evidence, benefits, limitations, and risks behind each recommendation.</li><li>Evaluate improvements against appropriate baseline and existing optimization methods.</li></ol>"
    },
    {
      "key": "aixora-block-37",
      "tag": "p",
      "raw": "Predictive modeling and automatic adaptation will be explored as extensions when sufficient experimental data and implementation capacity are available.",
      "html": "<p data-source-block=\"aixora-block-37\">Predictive modeling and automatic adaptation will be explored as extensions when sufficient experimental data and implementation capacity are available.</p>"
    },
    {
      "key": "aixora-block-38",
      "tag": "h2",
      "raw": "## 5. Proposed Solution",
      "html": "<h2 data-source-block=\"aixora-block-38\" id=\"aixora-section-5\" data-capstone-heading=\"\" tabindex=\"-1\">5. Proposed Solution</h2>"
    },
    {
      "key": "aixora-block-39",
      "tag": "p",
      "raw": "AIXORA operates as an intelligent optimization layer above the organization's existing AI execution infrastructure.",
      "html": "<p data-source-block=\"aixora-block-39\">AIXORA operates as an intelligent optimization layer above the organization's existing AI execution infrastructure.</p>"
    },
    {
      "key": "aixora-block-40",
      "tag": "p",
      "raw": "Above the hood, AIXORA connects application and research requirements with demand, available capacity and competing priorities. Under the hood, it evaluates execution settings, parallelism and GPU placement. Existing frameworks and schedulers execute approved plans.",
      "html": "<p data-source-block=\"aixora-block-40\">Above the hood, AIXORA connects application and research requirements with demand, available capacity and competing priorities. Under the hood, it evaluates execution settings, parallelism and GPU placement. Existing frameworks and schedulers execute approved plans.</p>"
    },
    {
      "key": "aixora-block-41",
      "tag": "h3",
      "raw": "### 5.1 Workload Intelligence",
      "html": "<h3 data-source-block=\"aixora-block-41\">5.1 Workload Intelligence</h3>"
    },
    {
      "key": "aixora-block-42",
      "tag": "p",
      "raw": "AIXORA examines each workload to understand:",
      "html": "<p data-source-block=\"aixora-block-42\">AIXORA examines each workload to understand:</p>"
    },
    {
      "key": "aixora-block-43",
      "tag": "ul",
      "raw": "- Workload type, model, and dataset.\n- Memory and computing requirements.\n- Processing patterns and expected demand.\n- Performance expectations and deadlines.\n- Existing workload behavior and resource consumption.",
      "html": "<ul data-source-block=\"aixora-block-43\"><li>Workload type, model, and dataset.</li><li>Memory and computing requirements.</li><li>Processing patterns and expected demand.</li><li>Performance expectations and deadlines.</li><li>Existing workload behavior and resource consumption.</li></ul>"
    },
    {
      "key": "aixora-block-44",
      "tag": "p",
      "raw": "The result is a workload profile that feeds **GPU Demand & Capacity Intelligence**, a shared capability used by the Compute, Reliability and Cost Agents. It combines current demand and estimated workload needs with the hardware and software inventory, GPU availability, allocations and reservations. This helps flag conflicts and opportunities to use existing capacity more efficiently.",
      "html": "<p data-source-block=\"aixora-block-44\">The result is a workload profile that feeds <strong>GPU Demand &amp; Capacity Intelligence</strong>, a shared capability used by the Compute, Reliability and Cost Agents. It combines current demand and estimated workload needs with the hardware and software inventory, GPU availability, allocations and reservations. This helps flag conflicts and opportunities to use existing capacity more efficiently.</p>"
    },
    {
      "key": "aixora-block-45",
      "tag": "h3",
      "raw": "### 5.2 Configuration and Parallelism Optimization",
      "html": "<h3 data-source-block=\"aixora-block-45\">5.2 Configuration and Parallelism Optimization</h3>"
    },
    {
      "key": "aixora-block-46",
      "tag": "p",
      "raw": "AIXORA identifies **how a workload should execute**.",
      "html": "<p data-source-block=\"aixora-block-46\">AIXORA identifies <strong>how a workload should execute</strong>.</p>"
    },
    {
      "key": "aixora-block-47",
      "tag": "p",
      "raw": "It evaluates compatible configurations, including:",
      "html": "<p data-source-block=\"aixora-block-47\">It evaluates compatible configurations, including:</p>"
    },
    {
      "key": "aixora-block-48",
      "tag": "ul",
      "raw": "- Execution framework settings.\n- Batch size and processing precision.\n- Memory management and model sharding.\n- Data, tensor, and pipeline parallelism.\n- Model replication and suitable combinations of parallelism strategies.\n- Training-specific and inference-specific execution settings.",
      "html": "<ul data-source-block=\"aixora-block-48\"><li>Execution framework settings.</li><li>Batch size and processing precision.</li><li>Memory management and model sharding.</li><li>Data, tensor, and pipeline parallelism.</li><li>Model replication and suitable combinations of parallelism strategies.</li><li>Training-specific and inference-specific execution settings.</li></ul>"
    },
    {
      "key": "aixora-block-49",
      "tag": "p",
      "raw": "*Parallelism* refers to dividing work across multiple GPUs so they can process different portions of a workload or cooperate on the same model.",
      "html": "<p data-source-block=\"aixora-block-49\"><em>Parallelism</em> refers to dividing work across multiple GPUs so they can process different portions of a workload or cooperate on the same model.</p>"
    },
    {
      "key": "aixora-block-50",
      "tag": "p",
      "raw": "The system identifies feasible configurations and recommends candidates for benchmarking, rather than assuming one strategy is universally superior.",
      "html": "<p data-source-block=\"aixora-block-50\">The system identifies feasible configurations and recommends candidates for benchmarking, rather than assuming one strategy is universally superior.</p>"
    },
    {
      "key": "aixora-block-51",
      "tag": "h3",
      "raw": "### 5.3 GPU Resource Allocation Optimization",
      "html": "<h3 data-source-block=\"aixora-block-51\">5.3 GPU Resource Allocation Optimization</h3>"
    },
    {
      "key": "aixora-block-52",
      "tag": "p",
      "raw": "AIXORA identifies **where a workload should execute**.",
      "html": "<p data-source-block=\"aixora-block-52\">AIXORA identifies <strong>where a workload should execute</strong>.</p>"
    },
    {
      "key": "aixora-block-53",
      "tag": "p",
      "raw": "It considers:",
      "html": "<p data-source-block=\"aixora-block-53\">It considers:</p>"
    },
    {
      "key": "aixora-block-54",
      "tag": "ul",
      "raw": "- Available GPUs and their computing capacity.\n- GPU memory and existing allocations.\n- Connections between GPUs and servers.\n- Workload priorities and resource requirements.\n- Constraints imposed by current infrastructure.",
      "html": "<ul data-source-block=\"aixora-block-54\"><li>Available GPUs and their computing capacity.</li><li>GPU memory and existing allocations.</li><li>Connections between GPUs and servers.</li><li>Workload priorities and resource requirements.</li><li>Constraints imposed by current infrastructure.</li></ul>"
    },
    {
      "key": "aixora-block-55",
      "tag": "p",
      "raw": "Configuration and allocation decisions are evaluated together.",
      "html": "<p data-source-block=\"aixora-block-55\">Configuration and allocation decisions are evaluated together.</p>"
    },
    {
      "key": "aixora-block-56",
      "tag": "p",
      "raw": "For example, splitting a model across four GPUs may work better or worse depending on which four devices are selected, how they are connected, and what other workloads are running.",
      "html": "<p data-source-block=\"aixora-block-56\">For example, splitting a model across four GPUs may work better or worse depending on which four devices are selected, how they are connected, and what other workloads are running.</p>"
    },
    {
      "key": "aixora-block-57",
      "tag": "h3",
      "raw": "### 5.4 Agentic Decision-Making",
      "html": "<h3 data-source-block=\"aixora-block-57\">5.4 Agentic Decision-Making</h3>"
    },
    {
      "key": "aixora-block-58",
      "tag": "p",
      "raw": "AIXORA uses a coordinating agent supported by three specialized agents.",
      "html": "<p data-source-block=\"aixora-block-58\">AIXORA uses a coordinating agent supported by three specialized agents.</p>"
    },
    {
      "key": "aixora-block-59",
      "tag": "table",
      "raw": "| Agent | Main responsibility |\n|---|---|\n| Master Orchestrator | Coordinates analysis, compares recommendations, and resolves conflicting objectives |\n| Compute Agent | Evaluates configurations, parallelism, workload placement, and execution performance |\n| Reliability Agent | Assesses operational risks, workload health, failures, and recovery requirements |\n| Cost Agent | Evaluates computing resource consumption, GPU-hours, and efficiency |",
      "html": "<table data-source-block=\"aixora-block-59\"><thead><tr><th scope=\"col\">Agent</th><th scope=\"col\">Main responsibility</th></tr></thead><tbody><tr><td>Master Orchestrator</td><td>Coordinates analysis, compares recommendations, and resolves conflicting objectives</td></tr><tr><td>Compute Agent</td><td>Evaluates configurations, parallelism, workload placement, and execution performance</td></tr><tr><td>Reliability Agent</td><td>Assesses operational risks, workload health, failures, and recovery requirements</td></tr><tr><td>Cost Agent</td><td>Evaluates computing resource consumption, GPU-hours, and efficiency</td></tr></tbody></table>"
    },
    {
      "key": "aixora-block-60",
      "tag": "p",
      "raw": "The agents use shared optimization services and measured evidence to produce recommendations.",
      "html": "<p data-source-block=\"aixora-block-60\">The agents use shared optimization services and measured evidence to produce recommendations.</p>"
    },
    {
      "key": "aixora-block-61",
      "tag": "p",
      "raw": "An independent validation process checks technical feasibility and operational constraints. High-impact changes require human approval.",
      "html": "<p data-source-block=\"aixora-block-61\">An independent validation process checks technical feasibility and operational constraints. High-impact changes require human approval.</p>"
    },
    {
      "key": "aixora-block-62",
      "tag": "p",
      "raw": "The prototype will initially operate in recommendation mode rather than autonomously changing production infrastructure.",
      "html": "<p data-source-block=\"aixora-block-62\">The prototype will initially operate in recommendation mode rather than autonomously changing production infrastructure.</p>"
    },
    {
      "key": "aixora-block-63",
      "tag": "h3",
      "raw": "### 5.5 Experimentation and Evaluation",
      "html": "<h3 data-source-block=\"aixora-block-63\">5.5 Experimentation and Evaluation</h3>"
    },
    {
      "key": "aixora-block-64",
      "tag": "p",
      "raw": "AIXORA generates a limited set of feasible configurations and compares them using controlled benchmarks.",
      "html": "<p data-source-block=\"aixora-block-64\">AIXORA generates a limited set of feasible configurations and compares them using controlled benchmarks.</p>"
    },
    {
      "key": "aixora-block-65",
      "tag": "p",
      "raw": "Each candidate is assessed against the workload's actual requirements, including performance, memory use, resource consumption, and execution reliability.",
      "html": "<p data-source-block=\"aixora-block-65\">Each candidate is assessed against the workload's actual requirements, including performance, memory use, resource consumption, and execution reliability.</p>"
    },
    {
      "key": "aixora-block-66",
      "tag": "p",
      "raw": "The platform records which configurations were tested, their results, and the reasons for selecting or rejecting them.",
      "html": "<p data-source-block=\"aixora-block-66\">The platform records which configurations were tested, their results, and the reasons for selecting or rejecting them.</p>"
    },
    {
      "key": "aixora-block-67",
      "tag": "h3",
      "raw": "### 5.6 Predictive Intelligence and Learning",
      "html": "<h3 data-source-block=\"aixora-block-67\">5.6 Predictive Intelligence and Learning</h3>"
    },
    {
      "key": "aixora-block-68",
      "tag": "p",
      "raw": "AIXORA will collect historical workload measurements and optimization outcomes.",
      "html": "<p data-source-block=\"aixora-block-68\">AIXORA will collect historical workload measurements and optimization outcomes.</p>"
    },
    {
      "key": "aixora-block-69",
      "tag": "p",
      "raw": "Where sufficient data is available, the project will investigate prediction models that estimate:",
      "html": "<p data-source-block=\"aixora-block-69\">Where sufficient data is available, the project will investigate prediction models that estimate:</p>"
    },
    {
      "key": "aixora-block-70",
      "tag": "ul",
      "raw": "- Future workload demand and resource requirements.\n- Workload completion times and likely configuration performance.\n- GPU availability over time.",
      "html": "<ul data-source-block=\"aixora-block-70\"><li>Future workload demand and resource requirements.</li><li>Workload completion times and likely configuration performance.</li><li>GPU availability over time.</li></ul>"
    },
    {
      "key": "aixora-block-71",
      "tag": "p",
      "raw": "Predictions will be validated against actual results before being used in optimization decisions.",
      "html": "<p data-source-block=\"aixora-block-71\">Predictions will be validated against actual results before being used in optimization decisions.</p>"
    },
    {
      "key": "aixora-block-72",
      "tag": "p",
      "raw": "This feature is an extension of the core prototype rather than a prerequisite for demonstrating joint configuration and resource optimization.",
      "html": "<p data-source-block=\"aixora-block-72\">This feature is an extension of the core prototype rather than a prerequisite for demonstrating joint configuration and resource optimization.</p>"
    },
    {
      "key": "aixora-block-73",
      "tag": "h2",
      "raw": "## 6. Proposed System Architecture",
      "html": "<h2 data-source-block=\"aixora-block-73\" id=\"aixora-section-6\" data-capstone-heading=\"\" tabindex=\"-1\">6. Proposed System Architecture</h2>"
    },
    {
      "key": "aixora-block-74",
      "tag": "p",
      "raw": "AIXORA comprises three connected systems.",
      "html": "<p data-source-block=\"aixora-block-74\">AIXORA comprises three connected systems.</p>"
    },
    {
      "key": "aixora-block-75",
      "tag": "h3",
      "raw": "### A. AI Workload Execution Environment",
      "html": "<h3 data-source-block=\"aixora-block-75\">A. AI Workload Execution Environment</h3>"
    },
    {
      "key": "aixora-block-76",
      "tag": "p",
      "raw": "The organization's existing infrastructure executes the actual AI workloads.",
      "html": "<p data-source-block=\"aixora-block-76\">The organization's existing infrastructure executes the actual AI workloads.</p>"
    },
    {
      "key": "aixora-block-77",
      "tag": "p",
      "raw": "It includes application interfaces, job schedulers, training and inference frameworks, and the available GPU hardware.",
      "html": "<p data-source-block=\"aixora-block-77\">It includes application interfaces, job schedulers, training and inference frameworks, and the available GPU hardware.</p>"
    },
    {
      "key": "aixora-block-78",
      "tag": "p",
      "raw": "Training, fine-tuning, inference, and batch processing use different execution paths depending on their requirements.",
      "html": "<p data-source-block=\"aixora-block-78\">Training, fine-tuning, inference, and batch processing use different execution paths depending on their requirements.</p>"
    },
    {
      "key": "aixora-block-79",
      "tag": "h3",
      "raw": "### B. AIXORA Optimization Platform",
      "html": "<h3 data-source-block=\"aixora-block-79\">B. AIXORA Optimization Platform</h3>"
    },
    {
      "key": "aixora-block-80",
      "tag": "p",
      "raw": "This is the proposed intelligent management system.",
      "html": "<p data-source-block=\"aixora-block-80\">This is the proposed intelligent management system.</p>"
    },
    {
      "key": "aixora-block-81",
      "tag": "p",
      "raw": "**Requirements and infrastructure discovery**",
      "html": "<p data-source-block=\"aixora-block-81\"><strong>Requirements and infrastructure discovery</strong></p>"
    },
    {
      "key": "aixora-block-82",
      "tag": "p",
      "raw": "↓",
      "html": "<p data-source-block=\"aixora-block-82\">↓</p>"
    },
    {
      "key": "aixora-block-83",
      "tag": "p",
      "raw": "**Master AI Orchestrator**",
      "html": "<p data-source-block=\"aixora-block-83\"><strong>Master AI Orchestrator</strong></p>"
    },
    {
      "key": "aixora-block-84",
      "tag": "p",
      "raw": "Coordinates Compute, Reliability, and Cost Agents.",
      "html": "<p data-source-block=\"aixora-block-84\">Coordinates Compute, Reliability, and Cost Agents.</p>"
    },
    {
      "key": "aixora-block-85",
      "tag": "p",
      "raw": "↓",
      "html": "<p data-source-block=\"aixora-block-85\">↓</p>"
    },
    {
      "key": "aixora-block-86",
      "tag": "p",
      "raw": "**Shared Optimization Services**",
      "html": "<p data-source-block=\"aixora-block-86\"><strong>Shared Optimization Services</strong></p>"
    },
    {
      "key": "aixora-block-87",
      "tag": "ul",
      "raw": "- Workload profiling\n- GPU Demand & Capacity Intelligence, using the hardware and software inventory\n- Configuration and parallelism optimization\n- GPU placement and allocation optimization\n- Learned forecasts, conditional on sufficient history and experimental validation",
      "html": "<ul data-source-block=\"aixora-block-87\"><li>Workload profiling</li><li>GPU Demand &amp; Capacity Intelligence, using the hardware and software inventory</li><li>Configuration and parallelism optimization</li><li>GPU placement and allocation optimization</li><li>Learned forecasts, conditional on sufficient history and experimental validation</li></ul>"
    },
    {
      "key": "aixora-block-88",
      "tag": "p",
      "raw": "↓",
      "html": "<p data-source-block=\"aixora-block-88\">↓</p>"
    },
    {
      "key": "aixora-block-89",
      "tag": "p",
      "raw": "**Configuration Evaluation**",
      "html": "<p data-source-block=\"aixora-block-89\"><strong>Configuration Evaluation</strong></p>"
    },
    {
      "key": "aixora-block-90",
      "tag": "p",
      "raw": "Generate alternatives, check compatibility, benchmark candidates, and compare results.",
      "html": "<p data-source-block=\"aixora-block-90\">Generate alternatives, check compatibility, benchmark candidates, and compare results.</p>"
    },
    {
      "key": "aixora-block-91",
      "tag": "p",
      "raw": "↓",
      "html": "<p data-source-block=\"aixora-block-91\">↓</p>"
    },
    {
      "key": "aixora-block-92",
      "tag": "p",
      "raw": "**Recommendation and Approval**",
      "html": "<p data-source-block=\"aixora-block-92\"><strong>Recommendation and Approval</strong></p>"
    },
    {
      "key": "aixora-block-93",
      "tag": "p",
      "raw": "Select a feasible configuration, explain trade-offs, and validate proposed changes.",
      "html": "<p data-source-block=\"aixora-block-93\">Select a feasible configuration, explain trade-offs, and validate proposed changes.</p>"
    },
    {
      "key": "aixora-block-94",
      "tag": "p",
      "raw": "↓",
      "html": "<p data-source-block=\"aixora-block-94\">↓</p>"
    },
    {
      "key": "aixora-block-95",
      "tag": "p",
      "raw": "**Existing Execution Systems**",
      "html": "<p data-source-block=\"aixora-block-95\"><strong>Existing Execution Systems</strong></p>"
    },
    {
      "key": "aixora-block-96",
      "tag": "p",
      "raw": "Approved configurations and resource requests are implemented through the organization's existing tools.",
      "html": "<p data-source-block=\"aixora-block-96\">Approved configurations and resource requests are implemented through the organization's existing tools.</p>"
    },
    {
      "key": "aixora-block-97",
      "tag": "h3",
      "raw": "### C. Monitoring and Learning",
      "html": "<h3 data-source-block=\"aixora-block-97\">C. Monitoring and Learning</h3>"
    },
    {
      "key": "aixora-block-98",
      "tag": "p",
      "raw": "The system collects execution results, GPU measurements, configuration histories, and agent decisions.",
      "html": "<p data-source-block=\"aixora-block-98\">The system collects execution results, GPU measurements, configuration histories, and agent decisions.</p>"
    },
    {
      "key": "aixora-block-99",
      "tag": "p",
      "raw": "These records support future recommendations, experimental comparisons, and prediction-model development.",
      "html": "<p data-source-block=\"aixora-block-99\">These records support future recommendations, experimental comparisons, and prediction-model development.</p>"
    },
    {
      "key": "aixora-block-100",
      "tag": "p",
      "raw": "**Architecture principle:** The existing infrastructure executes AI workloads. AIXORA analyzes, recommends, and validates how those workloads should run. Monitoring supplies the evidence for subsequent improvements.",
      "html": "<p data-source-block=\"aixora-block-100\"><strong>Architecture principle:</strong> The existing infrastructure executes AI workloads. AIXORA analyzes, recommends, and validates how those workloads should run. Monitoring supplies the evidence for subsequent improvements.</p>"
    },
    {
      "key": "aixora-block-101",
      "tag": "h2",
      "raw": "## 7. Practical Use Cases",
      "html": "<h2 data-source-block=\"aixora-block-101\" id=\"aixora-section-7\" data-capstone-heading=\"\" tabindex=\"-1\">7. Practical Use Cases</h2>"
    },
    {
      "key": "aixora-block-102",
      "tag": "h3",
      "raw": "### Use Case 1: Selecting an Effective Training Configuration",
      "html": "<h3 data-source-block=\"aixora-block-102\">Use Case 1: Selecting an Effective Training Configuration</h3>"
    },
    {
      "key": "aixora-block-103",
      "tag": "p",
      "raw": "**Scenario:** A researcher needs to fine-tune a language model using eight available GPUs but does not know which method of distributing the work will perform best.",
      "html": "<p data-source-block=\"aixora-block-103\"><strong>Scenario:</strong> A researcher needs to fine-tune a language model using eight available GPUs but does not know which method of distributing the work will perform best.</p>"
    },
    {
      "key": "aixora-block-104",
      "tag": "p",
      "raw": "**AIXORA's role:** Examine the model and memory requirements, identify feasible parallelism and memory-management strategies, and benchmark selected configurations.",
      "html": "<p data-source-block=\"aixora-block-104\"><strong>AIXORA's role:</strong> Examine the model and memory requirements, identify feasible parallelism and memory-management strategies, and benchmark selected configurations.</p>"
    },
    {
      "key": "aixora-block-105",
      "tag": "p",
      "raw": "**Expected outcome:** A recommended training setup supported by execution-time, memory, and resource-consumption measurements.",
      "html": "<p data-source-block=\"aixora-block-105\"><strong>Expected outcome:</strong> A recommended training setup supported by execution-time, memory, and resource-consumption measurements.</p>"
    },
    {
      "key": "aixora-block-106",
      "tag": "h3",
      "raw": "### Use Case 2: Optimizing Shared GPU Infrastructure",
      "html": "<h3 data-source-block=\"aixora-block-106\">Use Case 2: Optimizing Shared GPU Infrastructure</h3>"
    },
    {
      "key": "aixora-block-107",
      "tag": "p",
      "raw": "**Scenario:** A university runs student-facing AI assistants while research teams execute training workloads on the same computing infrastructure.",
      "html": "<p data-source-block=\"aixora-block-107\"><strong>Scenario:</strong> A university runs student-facing AI assistants while research teams execute training workloads on the same computing infrastructure.</p>"
    },
    {
      "key": "aixora-block-108",
      "tag": "p",
      "raw": "**AIXORA's role:** Assess workload priorities, current resource allocations, and performance requirements. Recommend compatible placement and resource reservations without disrupting critical applications.",
      "html": "<p data-source-block=\"aixora-block-108\"><strong>AIXORA's role:</strong> Assess workload priorities, current resource allocations, and performance requirements. Recommend compatible placement and resource reservations without disrupting critical applications.</p>"
    },
    {
      "key": "aixora-block-109",
      "tag": "p",
      "raw": "**Expected outcome:** Better coordination of shared computing resources while respecting workload constraints.",
      "html": "<p data-source-block=\"aixora-block-109\"><strong>Expected outcome:</strong> Better coordination of shared computing resources while respecting workload constraints.</p>"
    },
    {
      "key": "aixora-block-110",
      "tag": "h3",
      "raw": "### Use Case 3: Improving Inference Performance",
      "html": "<h3 data-source-block=\"aixora-block-110\">Use Case 3: Improving Inference Performance</h3>"
    },
    {
      "key": "aixora-block-111",
      "tag": "p",
      "raw": "**Scenario:** An AI application becomes slower as concurrent user demand increases.",
      "html": "<p data-source-block=\"aixora-block-111\"><strong>Scenario:</strong> An AI application becomes slower as concurrent user demand increases.</p>"
    },
    {
      "key": "aixora-block-112",
      "tag": "p",
      "raw": "**AIXORA's role:** Analyze workload characteristics and evaluate alternatives involving batching, replicas, parallelism, memory configuration, and GPU placement.",
      "html": "<p data-source-block=\"aixora-block-112\"><strong>AIXORA's role:</strong> Analyze workload characteristics and evaluate alternatives involving batching, replicas, parallelism, memory configuration, and GPU placement.</p>"
    },
    {
      "key": "aixora-block-113",
      "tag": "p",
      "raw": "**Expected outcome:** A validated configuration that better satisfies response-time and throughput requirements on existing hardware.",
      "html": "<p data-source-block=\"aixora-block-113\"><strong>Expected outcome:</strong> A validated configuration that better satisfies response-time and throughput requirements on existing hardware.</p>"
    },
    {
      "key": "aixora-block-114",
      "tag": "h3",
      "raw": "### Use Case 4: Adapting to Changing Workloads",
      "html": "<h3 data-source-block=\"aixora-block-114\">Use Case 4: Adapting to Changing Workloads</h3>"
    },
    {
      "key": "aixora-block-115",
      "tag": "p",
      "raw": "**Scenario:** Demand for one AI application rises while another becomes less active.",
      "html": "<p data-source-block=\"aixora-block-115\"><strong>Scenario:</strong> Demand for one AI application rises while another becomes less active.</p>"
    },
    {
      "key": "aixora-block-116",
      "tag": "p",
      "raw": "**AIXORA's role:** Analyze current and historical workload measurements and recommend configuration or allocation adjustments.",
      "html": "<p data-source-block=\"aixora-block-116\"><strong>AIXORA's role:</strong> Analyze current and historical workload measurements and recommend configuration or allocation adjustments.</p>"
    },
    {
      "key": "aixora-block-117",
      "tag": "p",
      "raw": "**Expected outcome:** More effective resource planning and reduced unnecessary capacity pressure.",
      "html": "<p data-source-block=\"aixora-block-117\"><strong>Expected outcome:</strong> More effective resource planning and reduced unnecessary capacity pressure.</p>"
    },
    {
      "key": "aixora-block-118",
      "tag": "p",
      "raw": "This scenario represents a longer-term continuous optimization capability. The capstone may demonstrate it through controlled workload changes and recommendation comparisons rather than unrestricted live reallocation.",
      "html": "<p data-source-block=\"aixora-block-118\">This scenario represents a longer-term continuous optimization capability. The capstone may demonstrate it through controlled workload changes and recommendation comparisons rather than unrestricted live reallocation.</p>"
    },
    {
      "key": "aixora-block-119",
      "tag": "h3",
      "raw": "### Use Case 5: Identifying Better-Fit Technologies",
      "html": "<h3 data-source-block=\"aixora-block-119\">Use Case 5: Identifying Better-Fit Technologies</h3>"
    },
    {
      "key": "aixora-block-120",
      "tag": "p",
      "raw": "**Future extension**",
      "html": "<p data-source-block=\"aixora-block-120\"><strong>Future extension</strong></p>"
    },
    {
      "key": "aixora-block-121",
      "tag": "p",
      "raw": "**Scenario:** An organization wants to determine whether an alternative training or inference technology would better meet its requirements.",
      "html": "<p data-source-block=\"aixora-block-121\"><strong>Scenario:</strong> An organization wants to determine whether an alternative training or inference technology would better meet its requirements.</p>"
    },
    {
      "key": "aixora-block-122",
      "tag": "p",
      "raw": "**AIXORA's role:** First optimize the existing setup, then identify compatible alternatives and compare complete deployment configurations.",
      "html": "<p data-source-block=\"aixora-block-122\"><strong>AIXORA's role:</strong> First optimize the existing setup, then identify compatible alternatives and compare complete deployment configurations.</p>"
    },
    {
      "key": "aixora-block-123",
      "tag": "p",
      "raw": "Potential technologies include vLLM, SGLang, TensorRT-LLM, NVIDIA Dynamo, PyTorch FSDP, DeepSpeed, and Megatron Core.",
      "html": "<p data-source-block=\"aixora-block-123\">Potential technologies include vLLM, SGLang, TensorRT-LLM, NVIDIA Dynamo, PyTorch FSDP, DeepSpeed, and Megatron Core.</p>"
    },
    {
      "key": "aixora-block-124",
      "tag": "p",
      "raw": "These technologies serve different purposes and will be compared only within appropriate, compatible deployment arrangements.",
      "html": "<p data-source-block=\"aixora-block-124\">These technologies serve different purposes and will be compared only within appropriate, compatible deployment arrangements.</p>"
    },
    {
      "key": "aixora-block-125",
      "tag": "p",
      "raw": "**Expected outcome:** An evidence-based recommendation to retain the current technology or adopt a better-fit alternative, considering performance, compatibility, migration effort, reliability, and cost.",
      "html": "<p data-source-block=\"aixora-block-125\"><strong>Expected outcome:</strong> An evidence-based recommendation to retain the current technology or adopt a better-fit alternative, considering performance, compatibility, migration effort, reliability, and cost.</p>"
    },
    {
      "key": "aixora-block-126",
      "tag": "p",
      "raw": "This capability is part of the startup roadmap, not the required capstone deliverable.",
      "html": "<p data-source-block=\"aixora-block-126\">This capability is part of the startup roadmap, not the required capstone deliverable.</p>"
    },
    {
      "key": "aixora-block-127",
      "tag": "h2",
      "raw": "## 8. Research Methodology",
      "html": "<h2 data-source-block=\"aixora-block-127\" id=\"aixora-section-8\" data-capstone-heading=\"\" tabindex=\"-1\">8. Research Methodology</h2>"
    },
    {
      "key": "aixora-block-128",
      "tag": "p",
      "raw": "The project will use a controlled experimental approach.",
      "html": "<p data-source-block=\"aixora-block-128\">The project will use a controlled experimental approach.</p>"
    },
    {
      "key": "aixora-block-129",
      "tag": "h3",
      "raw": "### Phase 1: Baseline and Infrastructure Discovery",
      "html": "<h3 data-source-block=\"aixora-block-129\">Phase 1: Baseline and Infrastructure Discovery</h3>"
    },
    {
      "key": "aixora-block-130",
      "tag": "p",
      "raw": "Select representative workloads, document available hardware, identify existing configurations, and measure baseline execution performance.",
      "html": "<p data-source-block=\"aixora-block-130\">Select representative workloads, document available hardware, identify existing configurations, and measure baseline execution performance.</p>"
    },
    {
      "key": "aixora-block-131",
      "tag": "p",
      "raw": "**Deliverable:** A defined experimental environment and baseline dataset.",
      "html": "<p data-source-block=\"aixora-block-131\"><strong>Deliverable:</strong> A defined experimental environment and baseline dataset.</p>"
    },
    {
      "key": "aixora-block-132",
      "tag": "h3",
      "raw": "### Phase 2: Configuration and Resource Optimization",
      "html": "<h3 data-source-block=\"aixora-block-132\">Phase 2: Configuration and Resource Optimization</h3>"
    },
    {
      "key": "aixora-block-133",
      "tag": "p",
      "raw": "Develop workload profiling, compatibility checks, configuration recommendations, and GPU placement evaluation.",
      "html": "<p data-source-block=\"aixora-block-133\">Develop workload profiling, compatibility checks, configuration recommendations, and GPU placement evaluation.</p>"
    },
    {
      "key": "aixora-block-134",
      "tag": "p",
      "raw": "Generate and benchmark a manageable set of alternatives.",
      "html": "<p data-source-block=\"aixora-block-134\">Generate and benchmark a manageable set of alternatives.</p>"
    },
    {
      "key": "aixora-block-135",
      "tag": "p",
      "raw": "**Deliverable:** A configuration and allocation recommendation engine with measured comparisons.",
      "html": "<p data-source-block=\"aixora-block-135\"><strong>Deliverable:</strong> A configuration and allocation recommendation engine with measured comparisons.</p>"
    },
    {
      "key": "aixora-block-136",
      "tag": "h3",
      "raw": "### Phase 3: Agentic Coordination",
      "html": "<h3 data-source-block=\"aixora-block-136\">Phase 3: Agentic Coordination</h3>"
    },
    {
      "key": "aixora-block-137",
      "tag": "p",
      "raw": "Implement the Master Orchestrator and specialized Compute, Reliability, and Cost Agents.",
      "html": "<p data-source-block=\"aixora-block-137\">Implement the Master Orchestrator and specialized Compute, Reliability, and Cost Agents.</p>"
    },
    {
      "key": "aixora-block-138",
      "tag": "p",
      "raw": "Agents will use the same underlying optimization services and submit recommendations subject to validation and approval.",
      "html": "<p data-source-block=\"aixora-block-138\">Agents will use the same underlying optimization services and submit recommendations subject to validation and approval.</p>"
    },
    {
      "key": "aixora-block-139",
      "tag": "p",
      "raw": "**Deliverable:** An agent-assisted recommendation workflow.",
      "html": "<p data-source-block=\"aixora-block-139\"><strong>Deliverable:</strong> An agent-assisted recommendation workflow.</p>"
    },
    {
      "key": "aixora-block-140",
      "tag": "h3",
      "raw": "### Phase 4: Experimental Evaluation",
      "html": "<h3 data-source-block=\"aixora-block-140\">Phase 4: Experimental Evaluation</h3>"
    },
    {
      "key": "aixora-block-141",
      "tag": "p",
      "raw": "Compare the proposed approach against baseline and native optimization methods.",
      "html": "<p data-source-block=\"aixora-block-141\">Compare the proposed approach against baseline and native optimization methods.</p>"
    },
    {
      "key": "aixora-block-142",
      "tag": "p",
      "raw": "Measure performance, resource efficiency, decision accuracy, and optimization overhead.",
      "html": "<p data-source-block=\"aixora-block-142\">Measure performance, resource efficiency, decision accuracy, and optimization overhead.</p>"
    },
    {
      "key": "aixora-block-143",
      "tag": "p",
      "raw": "**Deliverable:** Reproducible experimental results and an analysis of benefits and limitations.",
      "html": "<p data-source-block=\"aixora-block-143\"><strong>Deliverable:</strong> Reproducible experimental results and an analysis of benefits and limitations.</p>"
    },
    {
      "key": "aixora-block-144",
      "tag": "h3",
      "raw": "### Phase 5: Predictive Learning (If Feasible)",
      "html": "<h3 data-source-block=\"aixora-block-144\">Phase 5: Predictive Learning (If Feasible)</h3>"
    },
    {
      "key": "aixora-block-145",
      "tag": "p",
      "raw": "Train and validate a small prediction model using historical execution data.",
      "html": "<p data-source-block=\"aixora-block-145\">Train and validate a small prediction model using historical execution data.</p>"
    },
    {
      "key": "aixora-block-146",
      "tag": "p",
      "raw": "Evaluate whether its predictions improve resource estimates or reduce unnecessary configuration experiments.",
      "html": "<p data-source-block=\"aixora-block-146\">Evaluate whether its predictions improve resource estimates or reduce unnecessary configuration experiments.</p>"
    },
    {
      "key": "aixora-block-147",
      "tag": "p",
      "raw": "**Deliverable:** A validated predictive component, if supported by sufficient data.",
      "html": "<p data-source-block=\"aixora-block-147\"><strong>Deliverable:</strong> A validated predictive component, if supported by sufficient data.</p>"
    },
    {
      "key": "aixora-block-148",
      "tag": "h2",
      "raw": "## 9. Experimental Design and Success Criteria",
      "html": "<h2 data-source-block=\"aixora-block-148\" id=\"aixora-section-9\" data-capstone-heading=\"\" tabindex=\"-1\">9. Experimental Design and Success Criteria</h2>"
    },
    {
      "key": "aixora-block-149",
      "tag": "p",
      "raw": "The evaluation will focus on two representative workload categories:",
      "html": "<p data-source-block=\"aixora-block-149\">The evaluation will focus on two representative workload categories:</p>"
    },
    {
      "key": "aixora-block-150",
      "tag": "ol",
      "raw": "1. **Training or fine-tuning:** Determine whether AIXORA can recommend a more effective parallelism and memory configuration for a fixed model-development task.\n2. **Inference:** Determine whether AIXORA can recommend a configuration that meets response-time and throughput requirements using fewer resources or improving performance.",
      "html": "<ol data-source-block=\"aixora-block-150\" start=\"1\"><li><strong>Training or fine-tuning:</strong> Determine whether AIXORA can recommend a more effective parallelism and memory configuration for a fixed model-development task.</li><li><strong>Inference:</strong> Determine whether AIXORA can recommend a configuration that meets response-time and throughput requirements using fewer resources or improving performance.</li></ol>"
    },
    {
      "key": "aixora-block-151",
      "tag": "h3",
      "raw": "### Comparison Approaches",
      "html": "<h3 data-source-block=\"aixora-block-151\">Comparison Approaches</h3>"
    },
    {
      "key": "aixora-block-152",
      "tag": "table",
      "raw": "| Approach | Purpose |\n|---|---|\n| Existing/default configuration | Establish baseline performance |\n| Native or conventional optimization | Compare against relevant existing tools and tuning methods |\n| AIXORA without agents | Measure the effectiveness of joint configuration and allocation optimization |\n| AIXORA with agents | Isolate the additional contribution of agent coordination |",
      "html": "<table data-source-block=\"aixora-block-152\"><thead><tr><th scope=\"col\">Approach</th><th scope=\"col\">Purpose</th></tr></thead><tbody><tr><td>Existing/default configuration</td><td>Establish baseline performance</td></tr><tr><td>Native or conventional optimization</td><td>Compare against relevant existing tools and tuning methods</td></tr><tr><td>AIXORA without agents</td><td>Measure the effectiveness of joint configuration and allocation optimization</td></tr><tr><td>AIXORA with agents</td><td>Isolate the additional contribution of agent coordination</td></tr></tbody></table>"
    },
    {
      "key": "aixora-block-153",
      "tag": "p",
      "raw": "The non-agentic and agentic AIXORA versions will use the same underlying optimization methods wherever possible. This is necessary to determine whether agents add value rather than merely taking credit for improvements produced by the optimizer.",
      "html": "<p data-source-block=\"aixora-block-153\">The non-agentic and agentic AIXORA versions will use the same underlying optimization methods wherever possible. This is necessary to determine whether agents add value rather than merely taking credit for improvements produced by the optimizer.</p>"
    },
    {
      "key": "aixora-block-154",
      "tag": "h3",
      "raw": "### Evaluation Measures",
      "html": "<h3 data-source-block=\"aixora-block-154\">Evaluation Measures</h3>"
    },
    {
      "key": "aixora-block-155",
      "tag": "table",
      "raw": "| Area | Measurements |\n|---|---|\n| Training efficiency | Time to complete a fixed task, processing speed, GPU-hours |\n| Inference performance | Response time, throughput, requests meeting performance targets |\n| Resource efficiency | GPU memory and GPU-hours |\n| Demand and capacity | Estimated vs. observed resource needs, available GPUs and allocation conflicts |\n| Configuration quality | Feasible configurations, successful execution, measured improvements |\n| Cost efficiency | Computing resources consumed per completed workload |\n| Agent effectiveness | Correct recommendations, policy compliance, decision consistency |\n| Optimization overhead | Time and GPU resources consumed by profiling and benchmarking |\n| Prediction | Forecast error for demand, completion time and GPU availability, if implemented |",
      "html": "<table data-source-block=\"aixora-block-155\"><thead><tr><th scope=\"col\">Area</th><th scope=\"col\">Measurements</th></tr></thead><tbody><tr><td>Training efficiency</td><td>Time to complete a fixed task, processing speed, GPU-hours</td></tr><tr><td>Inference performance</td><td>Response time, throughput, requests meeting performance targets</td></tr><tr><td>Resource efficiency</td><td>GPU memory and GPU-hours</td></tr><tr><td>Demand and capacity</td><td>Estimated vs. observed resource needs, available GPUs and allocation conflicts</td></tr><tr><td>Configuration quality</td><td>Feasible configurations, successful execution, measured improvements</td></tr><tr><td>Cost efficiency</td><td>Computing resources consumed per completed workload</td></tr><tr><td>Agent effectiveness</td><td>Correct recommendations, policy compliance, decision consistency</td></tr><tr><td>Optimization overhead</td><td>Time and GPU resources consumed by profiling and benchmarking</td></tr><tr><td>Prediction</td><td>Forecast error for demand, completion time and GPU availability, if implemented</td></tr></tbody></table>"
    },
    {
      "key": "aixora-block-156",
      "tag": "p",
      "raw": "Experiments will use comparable workloads, model versions, hardware conditions, and measurement methods.",
      "html": "<p data-source-block=\"aixora-block-156\">Experiments will use comparable workloads, model versions, hardware conditions, and measurement methods.</p>"
    },
    {
      "key": "aixora-block-157",
      "tag": "p",
      "raw": "Results will be repeated where feasible, and the research will report uncertainty, failed configurations, and cases where AIXORA provides no improvement.",
      "html": "<p data-source-block=\"aixora-block-157\">Results will be repeated where feasible, and the research will report uncertainty, failed configurations, and cases where AIXORA provides no improvement.</p>"
    },
    {
      "key": "aixora-block-158",
      "tag": "h3",
      "raw": "### Success Criteria",
      "html": "<h3 data-source-block=\"aixora-block-158\">Success Criteria</h3>"
    },
    {
      "key": "aixora-block-159",
      "tag": "p",
      "raw": "The core prototype will be considered successful if it can:",
      "html": "<p data-source-block=\"aixora-block-159\">The core prototype will be considered successful if it can:</p>"
    },
    {
      "key": "aixora-block-160",
      "tag": "ul",
      "raw": "- Identify feasible configurations for the selected workloads.\n- Produce validated configuration and GPU allocation recommendations.\n- Demonstrate a reproducible comparison against meaningful baselines.\n- Explain its recommendations using measured evidence.\n- Operate within defined resource and approval constraints.\n- Quantify the benefits and overhead of the proposed approach.",
      "html": "<ul data-source-block=\"aixora-block-160\"><li>Identify feasible configurations for the selected workloads.</li><li>Produce validated configuration and GPU allocation recommendations.</li><li>Demonstrate a reproducible comparison against meaningful baselines.</li><li>Explain its recommendations using measured evidence.</li><li>Operate within defined resource and approval constraints.</li><li>Quantify the benefits and overhead of the proposed approach.</li></ul>"
    },
    {
      "key": "aixora-block-161",
      "tag": "p",
      "raw": "Performance superiority is a research hypothesis, not a guaranteed project outcome.",
      "html": "<p data-source-block=\"aixora-block-161\">Performance superiority is a research hypothesis, not a guaranteed project outcome.</p>"
    },
    {
      "key": "aixora-block-162",
      "tag": "h2",
      "raw": "## 10. Prototype Scope and Feasibility",
      "html": "<h2 data-source-block=\"aixora-block-162\" id=\"aixora-section-10\" data-capstone-heading=\"\" tabindex=\"-1\">10. Prototype Scope and Feasibility</h2>"
    },
    {
      "key": "aixora-block-163",
      "tag": "p",
      "raw": "The experimental environment will use a single GPU server equipped with **eight NVIDIA A100 80GB GPUs**, subject to approved access and resource availability.",
      "html": "<p data-source-block=\"aixora-block-163\">The experimental environment will use a single GPU server equipped with <strong>eight NVIDIA A100 80GB GPUs</strong>, subject to approved access and resource availability.</p>"
    },
    {
      "key": "aixora-block-164",
      "tag": "p",
      "raw": "The prototype will support a limited number of selected workloads and compatible execution frameworks.",
      "html": "<p data-source-block=\"aixora-block-164\">The prototype will support a limited number of selected workloads and compatible execution frameworks.</p>"
    },
    {
      "key": "aixora-block-165",
      "tag": "h3",
      "raw": "### Core Capstone Scope",
      "html": "<h3 data-source-block=\"aixora-block-165\">Core Capstone Scope</h3>"
    },
    {
      "key": "aixora-block-166",
      "tag": "ul",
      "raw": "- Workload profiling and hardware discovery.\n- Requirements and resource constraint analysis.\n- Configuration and parallelism recommendations.\n- GPU placement and allocation recommendations.\n- Controlled benchmarking and baseline comparisons.\n- Agent-assisted recommendation and explanation.\n- Human approval and operational safeguards.\n- Experimental evaluation and reporting.",
      "html": "<ul data-source-block=\"aixora-block-166\"><li>Workload profiling and hardware discovery.</li><li>Requirements and resource constraint analysis.</li><li>Configuration and parallelism recommendations.</li><li>GPU placement and allocation recommendations.</li><li>Controlled benchmarking and baseline comparisons.</li><li>Agent-assisted recommendation and explanation.</li><li>Human approval and operational safeguards.</li><li>Experimental evaluation and reporting.</li></ul>"
    },
    {
      "key": "aixora-block-167",
      "tag": "h3",
      "raw": "### Optional Extensions",
      "html": "<h3 data-source-block=\"aixora-block-167\">Optional Extensions</h3>"
    },
    {
      "key": "aixora-block-168",
      "tag": "ul",
      "raw": "- Learned workload and performance prediction.\n- Automated re-evaluation under changing demand.\n- Additional workload types or framework comparisons.",
      "html": "<ul data-source-block=\"aixora-block-168\"><li>Learned workload and performance prediction.</li><li>Automated re-evaluation under changing demand.</li><li>Additional workload types or framework comparisons.</li></ul>"
    },
    {
      "key": "aixora-block-169",
      "tag": "h3",
      "raw": "### Outside Initial Scope",
      "html": "<h3 data-source-block=\"aixora-block-169\">Outside Initial Scope</h3>"
    },
    {
      "key": "aixora-block-170",
      "tag": "ul",
      "raw": "- Large-scale multi-cluster optimization.\n- Comprehensive support for all AI technologies.\n- Automatic migration between execution frameworks.\n- Replacement of existing GPU scheduling systems.\n- Unrestricted autonomous production changes.",
      "html": "<ul data-source-block=\"aixora-block-170\"><li>Large-scale multi-cluster optimization.</li><li>Comprehensive support for all AI technologies.</li><li>Automatic migration between execution frameworks.</li><li>Replacement of existing GPU scheduling systems.</li><li>Unrestricted autonomous production changes.</li></ul>"
    },
    {
      "key": "aixora-block-171",
      "tag": "p",
      "raw": "The capstone will demonstrate the optimization and decision-making approach on a controlled testbed, not claim production-scale operation.",
      "html": "<p data-source-block=\"aixora-block-171\">The capstone will demonstrate the optimization and decision-making approach on a controlled testbed, not claim production-scale operation.</p>"
    },
    {
      "key": "aixora-block-172",
      "tag": "h2",
      "raw": "## 11. Expected Deliverables",
      "html": "<h2 data-source-block=\"aixora-block-172\" id=\"aixora-section-11\" data-capstone-heading=\"\" tabindex=\"-1\">11. Expected Deliverables</h2>"
    },
    {
      "key": "aixora-block-173",
      "tag": "ol",
      "raw": "1. A working AIXORA research prototype.\n2. A documented system architecture.\n3. Workload profiling and infrastructure discovery capabilities.\n4. Configuration, parallelism, and GPU allocation recommendations.\n5. A controlled benchmarking and comparison mechanism.\n6. An agent-assisted recommendation interface.\n7. Reproducible baseline and comparative experiment results.\n8. A final research report documenting methodology, findings, limitations, and future development.",
      "html": "<ol data-source-block=\"aixora-block-173\" start=\"1\"><li>A working AIXORA research prototype.</li><li>A documented system architecture.</li><li>Workload profiling and infrastructure discovery capabilities.</li><li>Configuration, parallelism, and GPU allocation recommendations.</li><li>A controlled benchmarking and comparison mechanism.</li><li>An agent-assisted recommendation interface.</li><li>Reproducible baseline and comparative experiment results.</li><li>A final research report documenting methodology, findings, limitations, and future development.</li></ol>"
    },
    {
      "key": "aixora-block-174",
      "tag": "p",
      "raw": "Optional deliverables include a validated prediction model and expanded workload or technology coverage.",
      "html": "<p data-source-block=\"aixora-block-174\">Optional deliverables include a validated prediction model and expanded workload or technology coverage.</p>"
    },
    {
      "key": "aixora-block-175",
      "tag": "h2",
      "raw": "## 12. Expected Research Contribution",
      "html": "<h2 data-source-block=\"aixora-block-175\" id=\"aixora-section-12\" data-capstone-heading=\"\" tabindex=\"-1\">12. Expected Research Contribution</h2>"
    },
    {
      "key": "aixora-block-176",
      "tag": "p",
      "raw": "The research investigates whether **coordinated, requirements-aware optimization of workload configurations, parallelism strategies, and GPU allocation** can improve AI workload execution compared with conventional approaches.",
      "html": "<p data-source-block=\"aixora-block-176\">The research investigates whether <strong>coordinated, requirements-aware optimization of workload configurations, parallelism strategies, and GPU allocation</strong> can improve AI workload execution compared with conventional approaches.</p>"
    },
    {
      "key": "aixora-block-177",
      "tag": "p",
      "raw": "Its proposed contributions are:",
      "html": "<p data-source-block=\"aixora-block-177\">Its proposed contributions are:</p>"
    },
    {
      "key": "aixora-block-178",
      "tag": "p",
      "raw": "**1. Joint optimization:** Evaluate configuration and GPU placement together rather than as isolated decisions.",
      "html": "<p data-source-block=\"aixora-block-178\"><strong>1. Joint optimization:</strong> Evaluate configuration and GPU placement together rather than as isolated decisions.</p>"
    },
    {
      "key": "aixora-block-179",
      "tag": "p",
      "raw": "**2. Requirements-aware recommendations:** Translate application goals and existing hardware limitations into technically feasible execution options.",
      "html": "<p data-source-block=\"aixora-block-179\"><strong>2. Requirements-aware recommendations:</strong> Translate application goals and existing hardware limitations into technically feasible execution options.</p>"
    },
    {
      "key": "aixora-block-180",
      "tag": "p",
      "raw": "**3. Agent-assisted decision coordination:** Investigate whether specialized agents improve the consistency, explanation, and management of competing performance, reliability, and cost objectives.",
      "html": "<p data-source-block=\"aixora-block-180\"><strong>3. Agent-assisted decision coordination:</strong> Investigate whether specialized agents improve the consistency, explanation, and management of competing performance, reliability, and cost objectives.</p>"
    },
    {
      "key": "aixora-block-181",
      "tag": "p",
      "raw": "**4. Empirical validation:** Compare the proposed system with existing methods using reproducible workload experiments.",
      "html": "<p data-source-block=\"aixora-block-181\"><strong>4. Empirical validation:</strong> Compare the proposed system with existing methods using reproducible workload experiments.</p>"
    },
    {
      "key": "aixora-block-182",
      "tag": "p",
      "raw": "**5. Data-driven improvement:** Explore whether historical execution results can improve future resource and performance estimates.",
      "html": "<p data-source-block=\"aixora-block-182\"><strong>5. Data-driven improvement:</strong> Explore whether historical execution results can improve future resource and performance estimates.</p>"
    },
    {
      "key": "aixora-block-183",
      "tag": "p",
      "raw": "The contribution is not the invention of GPU scheduling, parallelism, or configuration tuning. These are established areas.",
      "html": "<p data-source-block=\"aixora-block-183\">The contribution is not the invention of GPU scheduling, parallelism, or configuration tuning. These are established areas.</p>"
    },
    {
      "key": "aixora-block-184",
      "tag": "p",
      "raw": "The research investigates whether integrating these capabilities into a coordinated, agent-assisted decision process produces measurable additional value.",
      "html": "<p data-source-block=\"aixora-block-184\">The research investigates whether integrating these capabilities into a coordinated, agent-assisted decision process produces measurable additional value.</p>"
    },
    {
      "key": "aixora-block-185",
      "tag": "h2",
      "raw": "## 13. Related Work and Research Positioning",
      "html": "<h2 data-source-block=\"aixora-block-185\" id=\"aixora-section-13\" data-capstone-heading=\"\" tabindex=\"-1\">13. Related Work and Research Positioning</h2>"
    },
    {
      "key": "aixora-block-186",
      "tag": "p",
      "raw": "Existing technologies provide important foundations for AIXORA.",
      "html": "<p data-source-block=\"aixora-block-186\">Existing technologies provide important foundations for AIXORA.</p>"
    },
    {
      "key": "aixora-block-187",
      "tag": "table",
      "raw": "| Existing approach | What it already addresses | AIXORA's research focus |\n|---|---|---|\n| NVIDIA AIConfigurator / Dynamo Profiler | Inference configuration, parallelism, and deployment recommendations | Coordinating decisions across workload types, shared hardware, and competing requirements |\n| NVIDIA Dynamo Planner | Inference resource scaling based on traffic and performance targets | Broader configuration and allocation decisions without conflicting with native scaling controls |\n| PyTorch FSDP / DeepSpeed | Distributed training and memory-efficient execution | Selecting suitable strategies based on workload requirements and available resources |\n| Automated inference tuning research | Searching for effective serving parameters | Joint evaluation of workload configuration, placement, operational constraints, and agent decisions |\n| Existing GPU schedulers | Assigning jobs and managing available resources | Recommending workload-aware configurations and allocation requests above existing schedulers |",
      "html": "<table data-source-block=\"aixora-block-187\"><thead><tr><th scope=\"col\">Existing approach</th><th scope=\"col\">What it already addresses</th><th scope=\"col\">AIXORA's research focus</th></tr></thead><tbody><tr><td>NVIDIA AIConfigurator / Dynamo Profiler</td><td>Inference configuration, parallelism, and deployment recommendations</td><td>Coordinating decisions across workload types, shared hardware, and competing requirements</td></tr><tr><td>NVIDIA Dynamo Planner</td><td>Inference resource scaling based on traffic and performance targets</td><td>Broader configuration and allocation decisions without conflicting with native scaling controls</td></tr><tr><td>PyTorch FSDP / DeepSpeed</td><td>Distributed training and memory-efficient execution</td><td>Selecting suitable strategies based on workload requirements and available resources</td></tr><tr><td>Automated inference tuning research</td><td>Searching for effective serving parameters</td><td>Joint evaluation of workload configuration, placement, operational constraints, and agent decisions</td></tr><tr><td>Existing GPU schedulers</td><td>Assigning jobs and managing available resources</td><td>Recommending workload-aware configurations and allocation requests above existing schedulers</td></tr></tbody></table>"
    },
    {
      "key": "aixora-block-188",
      "tag": "p",
      "raw": "AIXORA will build upon these capabilities rather than duplicate them unnecessarily.",
      "html": "<p data-source-block=\"aixora-block-188\">AIXORA will build upon these capabilities rather than duplicate them unnecessarily.</p>"
    },
    {
      "key": "aixora-block-189",
      "tag": "p",
      "raw": "The research gap being investigated is the value of **coordinated optimization across configurations, workload requirements, and available infrastructure**, particularly when several objectives must be balanced.",
      "html": "<p data-source-block=\"aixora-block-189\">The research gap being investigated is the value of <strong>coordinated optimization across configurations, workload requirements, and available infrastructure</strong>, particularly when several objectives must be balanced.</p>"
    },
    {
      "key": "aixora-block-190",
      "tag": "p",
      "raw": "Whether this integration produces a measurable advantage will be determined experimentally.",
      "html": "<p data-source-block=\"aixora-block-190\">Whether this integration produces a measurable advantage will be determined experimentally.</p>"
    },
    {
      "key": "aixora-block-191",
      "tag": "h2",
      "raw": "## 14. Future Startup Vision",
      "html": "<h2 data-source-block=\"aixora-block-191\" id=\"aixora-section-14\" data-capstone-heading=\"\" tabindex=\"-1\">14. Future Startup Vision</h2>"
    },
    {
      "key": "aixora-block-192",
      "tag": "p",
      "raw": "The capstone will establish the foundation for AIXORA as a broader AI infrastructure optimization product.",
      "html": "<p data-source-block=\"aixora-block-192\">The capstone will establish the foundation for AIXORA as a broader AI infrastructure optimization product.</p>"
    },
    {
      "key": "aixora-block-193",
      "tag": "p",
      "raw": "The longer-term platform may offer:",
      "html": "<p data-source-block=\"aixora-block-193\">The longer-term platform may offer:</p>"
    },
    {
      "key": "aixora-block-194",
      "tag": "ul",
      "raw": "- Demand forecasting and capacity planning to inform workload timing and infrastructure investment.\n- Automated optimization of supported training and inference configurations.\n- Coordinated resource recommendations across multiple GPU servers and clusters.\n- Best-fit technology and execution framework recommendations.\n- Controlled autonomous deployment and optimization.\n- Organization-wide performance, cost, and resource intelligence.",
      "html": "<ul data-source-block=\"aixora-block-194\"><li>Demand forecasting and capacity planning to inform workload timing and infrastructure investment.</li><li>Automated optimization of supported training and inference configurations.</li><li>Coordinated resource recommendations across multiple GPU servers and clusters.</li><li>Best-fit technology and execution framework recommendations.</li><li>Controlled autonomous deployment and optimization.</li><li>Organization-wide performance, cost, and resource intelligence.</li></ul>"
    },
    {
      "key": "aixora-block-195",
      "tag": "p",
      "raw": "The product vision is to provide an intelligent decision layer that helps organizations make better use of the computing infrastructure they already own or rent.",
      "html": "<p data-source-block=\"aixora-block-195\">The product vision is to provide an intelligent decision layer that helps organizations make better use of the computing infrastructure they already own or rent.</p>"
    },
    {
      "key": "aixora-block-196",
      "tag": "p",
      "raw": "The initial capstone will validate the technical foundation needed to support that vision.",
      "html": "<p data-source-block=\"aixora-block-196\">The initial capstone will validate the technical foundation needed to support that vision.</p>"
    },
    {
      "key": "aixora-block-197",
      "tag": "h2",
      "raw": "## 15. Conclusion",
      "html": "<h2 data-source-block=\"aixora-block-197\" id=\"aixora-section-15\" data-capstone-heading=\"\" tabindex=\"-1\">15. Conclusion</h2>"
    },
    {
      "key": "aixora-block-198",
      "tag": "p",
      "raw": "AIXORA proposes a requirements-aware, agent-assisted approach to AI infrastructure optimization.",
      "html": "<p data-source-block=\"aixora-block-198\">AIXORA proposes a requirements-aware, agent-assisted approach to AI infrastructure optimization.</p>"
    },
    {
      "key": "aixora-block-199",
      "tag": "p",
      "raw": "By analyzing workload behavior, available hardware, execution configurations, parallelism strategies, and GPU allocation together, the platform aims to generate more effective and explainable recommendations.",
      "html": "<p data-source-block=\"aixora-block-199\">By analyzing workload behavior, available hardware, execution configurations, parallelism strategies, and GPU allocation together, the platform aims to generate more effective and explainable recommendations.</p>"
    },
    {
      "key": "aixora-block-200",
      "tag": "p",
      "raw": "The capstone will evaluate this approach using selected training and inference workloads, with particular attention to measurable performance, resource efficiency, operational safety, and comparisons against existing optimization methods.",
      "html": "<p data-source-block=\"aixora-block-200\">The capstone will evaluate this approach using selected training and inference workloads, with particular attention to measurable performance, resource efficiency, operational safety, and comparisons against existing optimization methods.</p>"
    },
    {
      "key": "aixora-block-201",
      "tag": "p",
      "raw": "**Central proposition:**",
      "html": "<p data-source-block=\"aixora-block-201\"><strong>Central proposition:</strong></p>"
    },
    {
      "key": "aixora-block-202",
      "tag": "p",
      "raw": "Given an AI workload, its requirements, and the available computing infrastructure, AIXORA identifies and validates effective execution configurations and GPU allocations, then uses measured outcomes to improve future decisions.",
      "html": "<p data-source-block=\"aixora-block-202\">Given an AI workload, its requirements, and the available computing infrastructure, AIXORA identifies and validates effective execution configurations and GPU allocations, then uses measured outcomes to improve future decisions.</p>"
    },
    {
      "key": "aixora-block-203",
      "tag": "hr",
      "raw": "---",
      "html": "<hr data-source-block=\"aixora-block-203\"></hr>"
    },
    {
      "key": "aixora-block-204",
      "tag": "h2",
      "raw": "## Selected References",
      "html": "<h2 data-source-block=\"aixora-block-204\" id=\"aixora-section-16\" data-capstone-heading=\"\" tabindex=\"-1\">Selected References</h2>"
    },
    {
      "key": "aixora-block-205",
      "tag": "ol",
      "raw": "1. MBZUAI, *MAAI7501 Artificial Intelligence in Production*, Fall 2026 course syllabus and Applied AI Hub materials.",
      "html": "<ol data-source-block=\"aixora-block-205\" start=\"1\"><li>MBZUAI, <em>MAAI7501 Artificial Intelligence in Production</em>, Fall 2026 course syllabus and Applied AI Hub materials.</li></ol>"
    },
    {
      "key": "aixora-block-206",
      "tag": "ol",
      "raw": "2. NVIDIA, [Dynamo Profiler and AIConfigurator](https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview). Existing capabilities for inference profiling, parallelism selection, and deployment configuration.",
      "html": "<ol data-source-block=\"aixora-block-206\" start=\"2\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Profiler and AIConfigurator</a>. Existing capabilities for inference profiling, parallelism selection, and deployment configuration.</li></ol>"
    },
    {
      "key": "aixora-block-207",
      "tag": "ol",
      "raw": "3. NVIDIA, [Dynamo Planner](https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview). Native inference scaling and performance-driven resource planning.",
      "html": "<ol data-source-block=\"aixora-block-207\" start=\"3\"><li>NVIDIA, <a href=\"https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview\" target=\"_blank\" rel=\"noopener\">Dynamo Planner</a>. Native inference scaling and performance-driven resource planning.</li></ol>"
    },
    {
      "key": "aixora-block-208",
      "tag": "ol",
      "raw": "4. PyTorch, [Fully Sharded Data Parallel](https://docs.pytorch.org/docs/main/fsdp.html). Distributed training and memory-management techniques.",
      "html": "<ol data-source-block=\"aixora-block-208\" start=\"4\"><li>PyTorch, <a href=\"https://docs.pytorch.org/docs/main/fsdp.html\" target=\"_blank\" rel=\"noopener\">Fully Sharded Data Parallel</a>. Distributed training and memory-management techniques.</li></ol>"
    },
    {
      "key": "aixora-block-209",
      "tag": "ol",
      "raw": "5. *llm-tuna: Hyperparameter Optimization for LLM Inference*, ACM Web Conference 2026. [DOI: 10.1145/3774904.3792953](https://doi.org/10.1145/3774904.3792953). Automated search for inference configurations.",
      "html": "<ol data-source-block=\"aixora-block-209\" start=\"5\"><li><em>llm-tuna: Hyperparameter Optimization for LLM Inference</em>, ACM Web Conference 2026. <a href=\"https://doi.org/10.1145/3774904.3792953\" target=\"_blank\" rel=\"noopener\">DOI: 10.1145/3774904.3792953</a>. Automated search for inference configurations.</li></ol>"
    },
    {
      "key": "aixora-block-210",
      "tag": "ol",
      "raw": "6. NVIDIA, [AIConfigurator Sizing Guide](https://docs.nvidia.com/dynamo/cli/disaggregated-serving/sizing-with-ai-configurator). Configuration estimation and candidate deployment layouts.",
      "html": "<ol data-source-block=\"aixora-block-210\" start=\"6\"><li>NVIDIA, <a href=\"https://docs.nvidia.com/dynamo/cli/disaggregated-serving/sizing-with-ai-configurator\" target=\"_blank\" rel=\"noopener\">AIConfigurator Sizing Guide</a>. Configuration estimation and candidate deployment layouts.</li></ol>"
    },
    {
      "key": "aixora-block-211",
      "tag": "ol",
      "raw": "7. Qiao et al., [Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning](https://www.usenix.org/conference/osdi21/presentation/qiao), OSDI 2021.",
      "html": "<ol data-source-block=\"aixora-block-211\" start=\"7\"><li>Qiao et al., <a href=\"https://www.usenix.org/conference/osdi21/presentation/qiao\" target=\"_blank\" rel=\"noopener\">Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning</a>, OSDI 2021.</li></ol>"
    },
    {
      "key": "aixora-block-212",
      "tag": "ol",
      "raw": "8. IBM, [The history of AI](https://www.ibm.com/think/topics/history-of-artificial-intelligence).",
      "html": "<ol data-source-block=\"aixora-block-212\" start=\"8\"><li>IBM, <a href=\"https://www.ibm.com/think/topics/history-of-artificial-intelligence\" target=\"_blank\" rel=\"noopener\">The history of AI</a>.</li></ol>"
    },
    {
      "key": "aixora-block-213",
      "tag": "ol",
      "raw": "9. IEA, [Key Questions on Energy and AI](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary), 2026.",
      "html": "<ol data-source-block=\"aixora-block-213\" start=\"9\"><li>IEA, <a href=\"https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary\" target=\"_blank\" rel=\"noopener\">Key Questions on Energy and AI</a>, 2026.</li></ol>"
    },
    {
      "key": "aixora-block-214",
      "tag": "p",
      "raw": "*This proposal describes planned research. Performance improvements, prediction accuracy, and agent effectiveness will be established through experimentation rather than assumed in advance.*",
      "html": "<p data-source-block=\"aixora-block-214\"><em>This proposal describes planned research. Performance improvements, prediction accuracy, and agent effectiveness will be established through experimentation rather than assumed in advance.</em></p>"
    }
  ]
};

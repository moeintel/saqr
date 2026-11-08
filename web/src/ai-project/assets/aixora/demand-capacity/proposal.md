# AIXORA
## An Intelligent, Requirements-Aware AI Infrastructure Optimization Platform

**Capstone Research Proposal**  
Master of Science in Applied Artificial Intelligence  
Mohamed bin Zayed University of Artificial Intelligence

**Proposed by:** Mohammad Adnan Abu Jafar  
**November 2026**

---

## 1. Executive Summary

Artificial intelligence workloads, including model training, fine-tuning, and inference, require substantial computing resources. Their performance depends not only on the available hardware but also on how computations are configured, distributed across GPUs, and allocated to those resources.

Finding an effective configuration is challenging. Different workloads have different requirements, and an inefficient setup can result in slow execution, wasted computing capacity, higher costs, or failed jobs.

**AIXORA** is a proposed intelligent platform that helps organizations determine how to run AI workloads effectively using their existing computing infrastructure.

The platform analyzes workload requirements, discovers available hardware, recommends suitable execution configurations and GPU allocations, and evaluates alternatives through controlled experiments.

Its key capability is **joint optimization**: deciding how a workload should run, how its computations should be divided across GPUs, and which available resources should execute it.

A coordinating AI agent works with specialized Compute, Reliability, and Cost Agents to evaluate recommendations, resolve competing objectives, and explain decisions. Significant infrastructure changes remain subject to validation and human approval.

The capstone will develop and evaluate a focused prototype using representative training or fine-tuning and inference workloads. It will compare AIXORA's recommendations against default configurations and established optimization methods to determine whether coordinated optimization provides measurable benefits.

The longer-term vision extends AIXORA into a broader platform capable of predicting workload demand, continuously improving configurations, and recommending alternative technologies when they offer better results.

## 2. Problem Statement

### Background

Early AI systems followed rules. Machine learning and deep learning learned from data. Generative AI creates content, while agentic systems can plan and use tools. Training, fine-tuning, inference and agentic applications place different demands on GPUs. As organizations buy or rent compute, they need to know how much is needed, when and how to use it well. [AI history](https://www.ibm.com/think/topics/history-of-artificial-intelligence) and [infrastructure demand](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary).

Organizations running AI workloads must make several connected decisions:

- How should a model or workload be configured?
- How should computations be divided across available GPUs?
- Which GPUs should execute each workload?
- How should multiple workloads share limited computing resources?
- Which configuration best satisfies performance, reliability, and cost requirements?

These decisions are difficult for four reasons.

**Configuration complexity.** AI frameworks offer numerous settings and ways to distribute computations. Selecting suitable combinations requires technical expertise and experimentation.

**Resource constraints.** GPU memory, computing capacity, hardware connectivity, and competing workloads limit which configurations can run effectively.

**Different workload requirements.** Training prioritizes efficient model development, while inference often prioritizes response speed and capacity. A configuration suitable for one may perform poorly for another.

**Fragmented optimization.** Existing tools address scheduling, model execution, configuration tuning, or infrastructure monitoring. Coordinating these decisions across workloads and competing requirements can still require substantial manual effort.

### Central problem

Organizations need a reliable way to identify and validate effective workload configurations and GPU allocations based on application requirements and existing infrastructure.

### Motivation

My background in finance, procurement and operations shapes this question. What work needs to run, what compute is free or committed, and what must each workload deliver? Before investing in more capacity, I want to test what the existing infrastructure can deliver. My Applied AI studies provide the technical foundation for that test. With enough workload history, forecasts could help teams estimate when demand will rise and when GPUs will free up, informing workload timing and capacity investment.

## 3. Research Question

**Can a requirements-aware, agent-assisted platform jointly optimize AI workload configurations, parallelism strategies, and GPU resource allocation, delivering measurable improvements over conventional and existing optimization approaches?**

The research will investigate four supporting questions:

1. Can workload profiling and hardware discovery identify suitable configurations and eliminate infeasible alternatives?
2. Does jointly evaluating configuration, parallelism, and GPU placement improve workload performance or resource efficiency?
3. Does agent-assisted coordination improve the quality and reliability of optimization decisions compared with the same optimization methods without agents?
4. Can historical execution data improve workload and resource estimates, where sufficient data is available?

**Optional forecast evaluation.** If sufficient data exists, compare forecasts of demand, job completion and GPU availability against actual outcomes.

## 4. Project Objectives

AIXORA aims to:

1. Analyze the requirements and execution characteristics of selected AI workloads.
2. Discover available GPU resources, current allocations, and software constraints.
3. Generate suitable execution configurations and parallelism strategies.
4. Recommend GPU placement and resource allocation alongside configuration decisions.
5. Compare alternatives using repeatable benchmarks.
6. Coordinate performance, reliability, and cost recommendations through specialized agents.
7. Explain the evidence, benefits, limitations, and risks behind each recommendation.
8. Evaluate improvements against appropriate baseline and existing optimization methods.

Predictive modeling and automatic adaptation will be explored as extensions when sufficient experimental data and implementation capacity are available.

## 5. Proposed Solution

AIXORA operates as an intelligent optimization layer above the organization's existing AI execution infrastructure.

Above the hood, AIXORA connects application and research requirements with demand, available capacity and competing priorities. Under the hood, it evaluates execution settings, parallelism and GPU placement. Existing frameworks and schedulers execute approved plans.

### 5.1 Workload Intelligence

AIXORA examines each workload to understand:

- Workload type, model, and dataset.
- Memory and computing requirements.
- Processing patterns and expected demand.
- Performance expectations and deadlines.
- Existing workload behavior and resource consumption.

The result is a workload profile that feeds **GPU Demand & Capacity Intelligence**, a shared capability used by the Compute, Reliability and Cost Agents. It combines current demand and estimated workload needs with the hardware and software inventory, GPU availability, allocations and reservations. This helps flag conflicts and opportunities to use existing capacity more efficiently.

### 5.2 Configuration and Parallelism Optimization

AIXORA identifies **how a workload should execute**.

It evaluates compatible configurations, including:

- Execution framework settings.
- Batch size and processing precision.
- Memory management and model sharding.
- Data, tensor, and pipeline parallelism.
- Model replication and suitable combinations of parallelism strategies.
- Training-specific and inference-specific execution settings.

*Parallelism* refers to dividing work across multiple GPUs so they can process different portions of a workload or cooperate on the same model.

The system identifies feasible configurations and recommends candidates for benchmarking, rather than assuming one strategy is universally superior.

### 5.3 GPU Resource Allocation Optimization

AIXORA identifies **where a workload should execute**.

It considers:

- Available GPUs and their computing capacity.
- GPU memory and existing allocations.
- Connections between GPUs and servers.
- Workload priorities and resource requirements.
- Constraints imposed by current infrastructure.

Configuration and allocation decisions are evaluated together.

For example, splitting a model across four GPUs may work better or worse depending on which four devices are selected, how they are connected, and what other workloads are running.

### 5.4 Agentic Decision-Making

AIXORA uses a coordinating agent supported by three specialized agents.

| Agent | Main responsibility |
|---|---|
| Master Orchestrator | Coordinates analysis, compares recommendations, and resolves conflicting objectives |
| Compute Agent | Evaluates configurations, parallelism, workload placement, and execution performance |
| Reliability Agent | Assesses operational risks, workload health, failures, and recovery requirements |
| Cost Agent | Evaluates computing resource consumption, GPU-hours, and efficiency |

The agents use shared optimization services and measured evidence to produce recommendations.

An independent validation process checks technical feasibility and operational constraints. High-impact changes require human approval.

The prototype will initially operate in recommendation mode rather than autonomously changing production infrastructure.

### 5.5 Experimentation and Evaluation

AIXORA generates a limited set of feasible configurations and compares them using controlled benchmarks.

Each candidate is assessed against the workload's actual requirements, including performance, memory use, resource consumption, and execution reliability.

The platform records which configurations were tested, their results, and the reasons for selecting or rejecting them.

### 5.6 Predictive Intelligence and Learning

AIXORA will collect historical workload measurements and optimization outcomes.

Where sufficient data is available, the project will investigate prediction models that estimate:

- Future workload demand and resource requirements.
- Workload completion times and likely configuration performance.
- GPU availability over time.

Predictions will be validated against actual results before being used in optimization decisions.

This feature is an extension of the core prototype rather than a prerequisite for demonstrating joint configuration and resource optimization.

## 6. Proposed System Architecture

AIXORA comprises three connected systems.

### A. AI Workload Execution Environment

The organization's existing infrastructure executes the actual AI workloads.

It includes application interfaces, job schedulers, training and inference frameworks, and the available GPU hardware.

Training, fine-tuning, inference, and batch processing use different execution paths depending on their requirements.

### B. AIXORA Optimization Platform

This is the proposed intelligent management system.

**Requirements and infrastructure discovery**

↓

**Master AI Orchestrator**

Coordinates Compute, Reliability, and Cost Agents.

↓

**Shared Optimization Services**

- Workload profiling
- GPU Demand & Capacity Intelligence, using the hardware and software inventory
- Configuration and parallelism optimization
- GPU placement and allocation optimization
- Learned forecasts, conditional on sufficient history and experimental validation

↓

**Configuration Evaluation**

Generate alternatives, check compatibility, benchmark candidates, and compare results.

↓

**Recommendation and Approval**

Select a feasible configuration, explain trade-offs, and validate proposed changes.

↓

**Existing Execution Systems**

Approved configurations and resource requests are implemented through the organization's existing tools.

### C. Monitoring and Learning

The system collects execution results, GPU measurements, configuration histories, and agent decisions.

These records support future recommendations, experimental comparisons, and prediction-model development.

**Architecture principle:** The existing infrastructure executes AI workloads. AIXORA analyzes, recommends, and validates how those workloads should run. Monitoring supplies the evidence for subsequent improvements.

## 7. Practical Use Cases

### Use Case 1: Selecting an Effective Training Configuration

**Scenario:** A researcher needs to fine-tune a language model using eight available GPUs but does not know which method of distributing the work will perform best.

**AIXORA's role:** Examine the model and memory requirements, identify feasible parallelism and memory-management strategies, and benchmark selected configurations.

**Expected outcome:** A recommended training setup supported by execution-time, memory, and resource-consumption measurements.

### Use Case 2: Optimizing Shared GPU Infrastructure

**Scenario:** A university runs student-facing AI assistants while research teams execute training workloads on the same computing infrastructure.

**AIXORA's role:** Assess workload priorities, current resource allocations, and performance requirements. Recommend compatible placement and resource reservations without disrupting critical applications.

**Expected outcome:** Better coordination of shared computing resources while respecting workload constraints.

### Use Case 3: Improving Inference Performance

**Scenario:** An AI application becomes slower as concurrent user demand increases.

**AIXORA's role:** Analyze workload characteristics and evaluate alternatives involving batching, replicas, parallelism, memory configuration, and GPU placement.

**Expected outcome:** A validated configuration that better satisfies response-time and throughput requirements on existing hardware.

### Use Case 4: Adapting to Changing Workloads

**Scenario:** Demand for one AI application rises while another becomes less active.

**AIXORA's role:** Analyze current and historical workload measurements and recommend configuration or allocation adjustments.

**Expected outcome:** More effective resource planning and reduced unnecessary capacity pressure.

This scenario represents a longer-term continuous optimization capability. The capstone may demonstrate it through controlled workload changes and recommendation comparisons rather than unrestricted live reallocation.

### Use Case 5: Identifying Better-Fit Technologies

**Future extension**

**Scenario:** An organization wants to determine whether an alternative training or inference technology would better meet its requirements.

**AIXORA's role:** First optimize the existing setup, then identify compatible alternatives and compare complete deployment configurations.

Potential technologies include vLLM, SGLang, TensorRT-LLM, NVIDIA Dynamo, PyTorch FSDP, DeepSpeed, and Megatron Core.

These technologies serve different purposes and will be compared only within appropriate, compatible deployment arrangements.

**Expected outcome:** An evidence-based recommendation to retain the current technology or adopt a better-fit alternative, considering performance, compatibility, migration effort, reliability, and cost.

This capability is part of the startup roadmap, not the required capstone deliverable.

## 8. Research Methodology

The project will use a controlled experimental approach.

### Phase 1: Baseline and Infrastructure Discovery

Select representative workloads, document available hardware, identify existing configurations, and measure baseline execution performance.

**Deliverable:** A defined experimental environment and baseline dataset.

### Phase 2: Configuration and Resource Optimization

Develop workload profiling, compatibility checks, configuration recommendations, and GPU placement evaluation.

Generate and benchmark a manageable set of alternatives.

**Deliverable:** A configuration and allocation recommendation engine with measured comparisons.

### Phase 3: Agentic Coordination

Implement the Master Orchestrator and specialized Compute, Reliability, and Cost Agents.

Agents will use the same underlying optimization services and submit recommendations subject to validation and approval.

**Deliverable:** An agent-assisted recommendation workflow.

### Phase 4: Experimental Evaluation

Compare the proposed approach against baseline and native optimization methods.

Measure performance, resource efficiency, decision accuracy, and optimization overhead.

**Deliverable:** Reproducible experimental results and an analysis of benefits and limitations.

### Phase 5: Predictive Learning (If Feasible)

Train and validate a small prediction model using historical execution data.

Evaluate whether its predictions improve resource estimates or reduce unnecessary configuration experiments.

**Deliverable:** A validated predictive component, if supported by sufficient data.

## 9. Experimental Design and Success Criteria

The evaluation will focus on two representative workload categories:

1. **Training or fine-tuning:** Determine whether AIXORA can recommend a more effective parallelism and memory configuration for a fixed model-development task.
2. **Inference:** Determine whether AIXORA can recommend a configuration that meets response-time and throughput requirements using fewer resources or improving performance.

### Comparison Approaches

| Approach | Purpose |
|---|---|
| Existing/default configuration | Establish baseline performance |
| Native or conventional optimization | Compare against relevant existing tools and tuning methods |
| AIXORA without agents | Measure the effectiveness of joint configuration and allocation optimization |
| AIXORA with agents | Isolate the additional contribution of agent coordination |

The non-agentic and agentic AIXORA versions will use the same underlying optimization methods wherever possible. This is necessary to determine whether agents add value rather than merely taking credit for improvements produced by the optimizer.

### Evaluation Measures

| Area | Measurements |
|---|---|
| Training efficiency | Time to complete a fixed task, processing speed, GPU-hours |
| Inference performance | Response time, throughput, requests meeting performance targets |
| Resource efficiency | GPU memory and GPU-hours |
| Demand and capacity | Estimated vs. observed resource needs, available GPUs and allocation conflicts |
| Configuration quality | Feasible configurations, successful execution, measured improvements |
| Cost efficiency | Computing resources consumed per completed workload |
| Agent effectiveness | Correct recommendations, policy compliance, decision consistency |
| Optimization overhead | Time and GPU resources consumed by profiling and benchmarking |
| Prediction | Forecast error for demand, completion time and GPU availability, if implemented |

Experiments will use comparable workloads, model versions, hardware conditions, and measurement methods.

Results will be repeated where feasible, and the research will report uncertainty, failed configurations, and cases where AIXORA provides no improvement.

### Success Criteria

The core prototype will be considered successful if it can:

- Identify feasible configurations for the selected workloads.
- Produce validated configuration and GPU allocation recommendations.
- Demonstrate a reproducible comparison against meaningful baselines.
- Explain its recommendations using measured evidence.
- Operate within defined resource and approval constraints.
- Quantify the benefits and overhead of the proposed approach.

Performance superiority is a research hypothesis, not a guaranteed project outcome.

## 10. Prototype Scope and Feasibility

The experimental environment will use a single GPU server equipped with **eight NVIDIA A100 80GB GPUs**, subject to approved access and resource availability.

The prototype will support a limited number of selected workloads and compatible execution frameworks.

### Core Capstone Scope

- Workload profiling and hardware discovery.
- Requirements and resource constraint analysis.
- Configuration and parallelism recommendations.
- GPU placement and allocation recommendations.
- Controlled benchmarking and baseline comparisons.
- Agent-assisted recommendation and explanation.
- Human approval and operational safeguards.
- Experimental evaluation and reporting.

### Optional Extensions

- Learned workload and performance prediction.
- Automated re-evaluation under changing demand.
- Additional workload types or framework comparisons.

### Outside Initial Scope

- Large-scale multi-cluster optimization.
- Comprehensive support for all AI technologies.
- Automatic migration between execution frameworks.
- Replacement of existing GPU scheduling systems.
- Unrestricted autonomous production changes.

The capstone will demonstrate the optimization and decision-making approach on a controlled testbed, not claim production-scale operation.

## 11. Expected Deliverables

1. A working AIXORA research prototype.
2. A documented system architecture.
3. Workload profiling and infrastructure discovery capabilities.
4. Configuration, parallelism, and GPU allocation recommendations.
5. A controlled benchmarking and comparison mechanism.
6. An agent-assisted recommendation interface.
7. Reproducible baseline and comparative experiment results.
8. A final research report documenting methodology, findings, limitations, and future development.

Optional deliverables include a validated prediction model and expanded workload or technology coverage.

## 12. Expected Research Contribution

The research investigates whether **coordinated, requirements-aware optimization of workload configurations, parallelism strategies, and GPU allocation** can improve AI workload execution compared with conventional approaches.

Its proposed contributions are:

**1. Joint optimization:** Evaluate configuration and GPU placement together rather than as isolated decisions.

**2. Requirements-aware recommendations:** Translate application goals and existing hardware limitations into technically feasible execution options.

**3. Agent-assisted decision coordination:** Investigate whether specialized agents improve the consistency, explanation, and management of competing performance, reliability, and cost objectives.

**4. Empirical validation:** Compare the proposed system with existing methods using reproducible workload experiments.

**5. Data-driven improvement:** Explore whether historical execution results can improve future resource and performance estimates.

The contribution is not the invention of GPU scheduling, parallelism, or configuration tuning. These are established areas.

The research investigates whether integrating these capabilities into a coordinated, agent-assisted decision process produces measurable additional value.

## 13. Related Work and Research Positioning

Existing technologies provide important foundations for AIXORA.

| Existing approach | What it already addresses | AIXORA's research focus |
|---|---|---|
| NVIDIA AIConfigurator / Dynamo Profiler | Inference configuration, parallelism, and deployment recommendations | Coordinating decisions across workload types, shared hardware, and competing requirements |
| NVIDIA Dynamo Planner | Inference resource scaling based on traffic and performance targets | Broader configuration and allocation decisions without conflicting with native scaling controls |
| PyTorch FSDP / DeepSpeed | Distributed training and memory-efficient execution | Selecting suitable strategies based on workload requirements and available resources |
| Automated inference tuning research | Searching for effective serving parameters | Joint evaluation of workload configuration, placement, operational constraints, and agent decisions |
| Existing GPU schedulers | Assigning jobs and managing available resources | Recommending workload-aware configurations and allocation requests above existing schedulers |

AIXORA will build upon these capabilities rather than duplicate them unnecessarily.

The research gap being investigated is the value of **coordinated optimization across configurations, workload requirements, and available infrastructure**, particularly when several objectives must be balanced.

Whether this integration produces a measurable advantage will be determined experimentally.

## 14. Future Startup Vision

The capstone will establish the foundation for AIXORA as a broader AI infrastructure optimization product.

The longer-term platform may offer:

- Demand forecasting and capacity planning to inform workload timing and infrastructure investment.
- Automated optimization of supported training and inference configurations.
- Coordinated resource recommendations across multiple GPU servers and clusters.
- Best-fit technology and execution framework recommendations.
- Controlled autonomous deployment and optimization.
- Organization-wide performance, cost, and resource intelligence.

The product vision is to provide an intelligent decision layer that helps organizations make better use of the computing infrastructure they already own or rent.

The initial capstone will validate the technical foundation needed to support that vision.

## 15. Conclusion

AIXORA proposes a requirements-aware, agent-assisted approach to AI infrastructure optimization.

By analyzing workload behavior, available hardware, execution configurations, parallelism strategies, and GPU allocation together, the platform aims to generate more effective and explainable recommendations.

The capstone will evaluate this approach using selected training and inference workloads, with particular attention to measurable performance, resource efficiency, operational safety, and comparisons against existing optimization methods.

**Central proposition:**

Given an AI workload, its requirements, and the available computing infrastructure, AIXORA identifies and validates effective execution configurations and GPU allocations, then uses measured outcomes to improve future decisions.

---

## Selected References

1. MBZUAI, *MAAI7501 Artificial Intelligence in Production*, Fall 2026 course syllabus and Applied AI Hub materials.

2. NVIDIA, [Dynamo Profiler and AIConfigurator](https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview). Existing capabilities for inference profiling, parallelism selection, and deployment configuration.

3. NVIDIA, [Dynamo Planner](https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview). Native inference scaling and performance-driven resource planning.

4. PyTorch, [Fully Sharded Data Parallel](https://docs.pytorch.org/docs/main/fsdp.html). Distributed training and memory-management techniques.

5. *llm-tuna: Hyperparameter Optimization for LLM Inference*, ACM Web Conference 2026. [DOI: 10.1145/3774904.3792953](https://doi.org/10.1145/3774904.3792953). Automated search for inference configurations.

6. NVIDIA, [AIConfigurator Sizing Guide](https://docs.nvidia.com/dynamo/cli/disaggregated-serving/sizing-with-ai-configurator). Configuration estimation and candidate deployment layouts.

7. Qiao et al., [Pollux: Co-adaptive Cluster Scheduling for Goodput-Optimized Deep Learning](https://www.usenix.org/conference/osdi21/presentation/qiao), OSDI 2021.

8. IBM, [The history of AI](https://www.ibm.com/think/topics/history-of-artificial-intelligence).

9. IEA, [Key Questions on Energy and AI](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary), 2026.

*This proposal describes planned research. Performance improvements, prediction accuracy, and agent effectiveness will be established through experimentation rather than assumed in advance.*
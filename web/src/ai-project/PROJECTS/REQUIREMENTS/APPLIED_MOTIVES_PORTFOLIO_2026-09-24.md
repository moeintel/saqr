# Twelve distinct projects: practical purpose and technical motive

24 September 2026. Editorial and applied-scope clarification, not a new literature review, selected topic, implemented system or score change.

> Keep the 12 distinct ideas; improve every proposal

The student requested the clarity developed in the autonomous-sourcing discussion across the entire Projects page. Each of the twelve remains a separate alternative. The sourcing draft is a methodological example, not a thirteenth catalog entry or a shared application imposed on the portfolio.

## What this changes

Each record now states a real intended user, input, deliverable, practical motive, technical motive, full application workflow, meaningful outcome and access limitation. Existing methods, closest-work boundaries, questions, assessment scores, priorities and zero-experiment status remain. Infrastructure proposals remain infrastructure; a GPU gate is not softened by adding an application example.

The page keeps the four groups of three, full titles/questions, inline expansions and six comparison columns. All three PDFs per candidate carry both motives. The nine planning dimensions retain their dated basis. More concrete writing is not evidence of novelty or feasibility.

Prior draft versions and all 36 PDFs are preserved in [the snapshot](../ARCHIVE/BEFORE_APPLIED_MOTIVES_2026-09-24/README.md). The [original contribution review](FOUR_TOPIC_PROPOSALS_2026-09-24.md) still controls prior-work claims and the [sourcing discussion](AUTONOMOUS_SOURCING_PROPOSAL_2026-09-24.md) remains separate.

## Research workload scheduling service

**Research identity:** Dependency-Group Compute Budgets for Revisable Agent Workflows

**User:** Platform teams running several document-research or workplace agents on shared inference capacity.

**Practical motive:** I want a shared AI service to spend scarce compute on work that can still contribute to the requested result, rather than finishing branches invalidated by new evidence.

**Technical motive:** I want to test whether budgeting related calls together captures correlated waste better than per-call scheduling, after counting dependency prediction and cancellation overhead.

**Build:** A research-job serving service with a queue, evidence-dependency records, a group-budget scheduler and cancellation telemetry. It runs complete research jobs on the same inference backend and shows which work contributed to the final report.

**Useful output:** Completed reports with a trace of admitted, cancelled and finished calls, plus measured useful throughput on an instrumented backend.

**Success test:** More independently correct completed jobs per GPU-hour without unacceptable delay or starvation for another tenant. Count all prediction and cancellation costs.

**Access boundary:** An instrumented GPU backend with cancellation and workload traces is essential and unconfirmed. Trace replay can check logic but cannot establish serving throughput.

[Maintained record](../IDEAS/inference-revision-budgets/project.json) · [Generated full brief](../IDEAS/inference-revision-budgets.md)

## Memory manager for paused agents

**Research identity:** Joint Return-Time and Prefix-Survival Prediction for Agent KV Residency

**User:** Inference operators serving agents that repeatedly wait for search, database and document tools.

**Practical motive:** I want agents to resume quickly without reserving expensive GPU memory for cached context they will replace as soon as a tool returns.

**Technical motive:** I want to test whether jointly predicting tool return and surviving prompt prefixes places cache better than timeout rules or separate predictions, including transfer and prediction costs.

**Build:** A serving memory manager that places paused agents’ cached computation in GPU memory, host memory or eviction. A workload runner and telemetry show whether each placement actually helped when an agent resumed.

**Useful output:** A running cache-placement extension and dashboard of resume delay, cache use, transfers and completed jobs.

**Success test:** Lower post-tool latency or higher correct-job throughput at the same memory budget. Exact prefix validation remains responsible for correctness.

**Access boundary:** A backend exposing cache placement, host transfer and GPU telemetry is unconfirmed. API-token accounting cannot measure this contribution.

[Maintained record](../IDEAS/inference-validity-residency/project.json) · [Generated full brief](../IDEAS/inference-validity-residency.md)

## Inference accelerator for changing agent tasks

**Research identity:** Change-Point Control of Speculative Decoding for Tool-Using Agents

**User:** Serving engineers operating tool-heavy research and data-analysis agents.

**Practical motive:** I want tool-using agents to finish sooner when their output alternates between explanation, structured calls and unfamiliar data, without sacrificing the target model’s generation guarantees.

**Technical motive:** I want to test whether selective resets and bounded exploration recover from changing draft acceptance faster than existing adaptive decoders and simple tool-boundary resets.

**Build:** An inference-engine extension with an adaptive draft controller and a replayable agent workload runner. It changes draft source or length, retains exact target verification and exposes the full drafting and verification cost.

**Useful output:** A tested decoder extension with throughput/latency traces and checks that target-model verification is preserved.

**Success test:** A wall-clock gain over the strongest compatible adaptive-decoding baseline while preserving verification correctness; acceptance rate alone is insufficient.

**Access boundary:** A supported GPU, compatible draft/target models and decoder integration are unconfirmed. This remains the most technically demanding serving option with strong prior overlap.

[Maintained record](../IDEAS/inference-draft-regimes/project.json) · [Generated full brief](../IDEAS/inference-draft-regimes.md)

## Evidence-led research assistant

**Research identity:** Evidence-State-Aware Compute Allocation for Long-Horizon Reasoning

**User:** Analysts producing technical comparisons and evidence-based recommendations from changing public documents.

**Practical motive:** I want useful research briefs without paying for repeated reasoning over missing or outdated facts. The assistant should spend effort on the uncertainty that prevents a sound answer.

**Technical motive:** I want to test whether distinguishing missing evidence from a contradicted premise improves the choice between reasoning, retrieval and repair beyond adaptive retrieval with simple refresh rules.

**Build:** A document-research assistant that accepts a comparison request, gathers sources and produces a cited brief. Its controller chooses between another reasoning pass, targeted retrieval and premise repair, with an inspectable evidence record and cost trace.

**Useful output:** A cited comparison or research brief, unresolved questions and a trace explaining where the reasoning budget was spent.

**Success test:** More independently correct briefs within a matched total budget, or lower cost at comparable quality. Count diagnosis, retrieval and harmful repairs.

**Access boundary:** Public/versioned document tasks offer a starting route, but sample reproduction, source permissions, labels and API funding remain unconfirmed.

[Maintained record](../IDEAS/reasoning-evidence-allocation/project.json) · [Generated full brief](../IDEAS/reasoning-evidence-allocation.md)

## Evidence review service

**Research identity:** Evidence-Lineage-Aware Verification Budgets for Research Agents

**User:** Research and analytical teams reviewing claims before using them in reports or recommendations.

**Practical motive:** I want reviewers to spend their checking budget on new evidence rather than repeatedly confirming claims copied from the same mistaken source.

**Technical motive:** I want to test whether source ancestry and checking method predict shared errors well enough to select complementary checks better than a fixed mixed-check portfolio.

**Build:** A report-verification service that extracts claims, traces cited evidence and selects source lookups or executable recalculations. It produces an inspectable review with unresolved disagreements and the cost of each check.

**Useful output:** A claim-by-claim review showing supporting evidence, disagreements, independent recalculations and unresolved findings.

**Success test:** Fewer false acceptances at matched answer coverage and cost. Report abstention so declining more claims cannot masquerade as better verification.

**Access boundary:** Source ancestry is often incomplete. Public reports/tables, independent labels and a reproducible checking budget must be established before any reliability claim.

[Maintained record](../IDEAS/reasoning-independent-checks/project.json) · [Generated full brief](../IDEAS/reasoning-independent-checks.md)

## Analytical report completion service

**Research identity:** Obligation-Aware Early Stopping for Long-Horizon Analytical Agents

**User:** Teams requesting multi-part analytical reports with explicit tables, comparisons and supporting evidence.

**Practical motive:** I want an analysis assistant to deliver all the requested work and stop spending time on cosmetic rewrites once the substantive requirements have been met.

**Technical motive:** I want to test whether language-derived obligations with current evidence support stopping decisions better than answer confidence or a static checklist, including after requirements change.

**Build:** An analytical reporting service that tracks requested outputs, links them to checked tables or evidence, and chooses whether to continue, verify or deliver. The workspace exposes completed requirements, remaining gaps and the cost of further work.

**Useful output:** A report with a requirement-to-evidence completion record and clearly identified unfinished work.

**Success test:** More fully correct requested deliverables per budget, with fewer premature stops and less redundant work. Incomplete reports do not count as successful completion.

**Access boundary:** Real multi-part tasks, independent completion labels and API/tool resources remain to be reproduced. Goal extraction errors are a major failure source.

[Maintained record](../IDEAS/reasoning-completion-stopping/project.json) · [Generated full brief](../IDEAS/reasoning-completion-stopping.md)

## Workplace instruction memory

**Research identity:** Scope-Aware Memory Revision for Long-Running Workplace Agents

**User:** Operations teams whose agents must follow changing instructions across projects, regions and time periods.

**Practical motive:** I want teams to retrieve the instruction that applies to their situation, while preserving valid exceptions and avoiding accidental changes to unrelated work.

**Technical motive:** I want to test joint scope and revision-relation learning on ambiguous updates, beyond prompted contradiction detection and ordinary transactional memory.

**Build:** An instruction-memory service that ingests workplace updates, identifies their scope and maintains a source-linked history. An agent or user can query the applicable instruction and inspect replacements, exceptions and unresolved conflicts.

**Useful output:** A current, scoped instruction record with evidence, revision history, conflicts and answers explaining which instruction applies.

**Success test:** More correct applicable instructions without overwriting valid exceptions or unrelated facts, compared with strong scoped-rule and memory baselines.

**Access boundary:** Workplace task environments provide candidate inputs; organization-specific instructions, annotation capacity and permissions are unconfirmed.

[Maintained record](../IDEAS/memory-scoped-revisions/project.json) · [Generated full brief](../IDEAS/memory-scoped-revisions.md)

## Long-document review workspace

**Research identity:** Recoverability-Aware Context Compaction Under Changing Task Obligations

**User:** Analysts and document-review teams conducting extended investigations across large source collections.

**Practical motive:** I want long document reviews to remain coherent without repeatedly rereading everything or losing an exception whose original source is difficult to recover.

**Technical motive:** I want to test whether future task relevance and evidence-recovery cost improve compaction decisions beyond generic salience, typed memory and simple retention rules.

**Build:** A long-document review workspace with a context manager that retains, summarizes or externalizes evidence and restores exact passages when needed. Users can inspect the final review, source links and why material was retained or recovered.

**Useful output:** A cited review plus a record of retained, summarized and restored evidence, including inaccessible sources and unresolved claims.

**Success test:** Correct evidence-grounded review completion at lower total context/retrieval cost, without hiding losses through extra source access or more refusals.

**Access boundary:** Long source collections, realistic availability changes, label review and model context budgets need confirmation. Artificially tiny windows cannot alone justify the contribution.

[Maintained record](../IDEAS/memory-recoverable-compaction/project.json) · [Generated full brief](../IDEAS/memory-recoverable-compaction.md)

## Recurring analytics with checked procedures

**Research identity:** Assumption-Conditioned Skill Memory for Changing Analytical Workflows

**User:** Analysts running recurring database reports whose schemas, units or business definitions change.

**Practical motive:** I want recurring analyses to benefit from previous work without silently producing wrong totals when the data structure or business meaning has changed.

**Technical motive:** I want to test whether assumption-conditioned retrieval and discriminating checks reject plausible but inapplicable procedures better than similarity search and static preconditions.

**Build:** An analytics workspace with a procedure library, applicability checks and a controlled execution runner. It retrieves a prior method, tests its assumptions, repairs or retires it when needed and returns a reproducible result with the evidence for reuse.

**Useful output:** A reproducible report or query result with the selected procedure, checked assumptions and any required repair or unresolved limitation.

**Success test:** More correct recurring analyses with fewer silent semantic errors, after counting validation/repair effort against rerunning or relearning the procedure.

**Access boundary:** Public analytical-workflow datasets offer a route, but executable tasks, permitted snapshots and independently labelled semantic changes remain unconfirmed.

[Maintained record](../IDEAS/memory-procedure-validity/project.json) · [Generated full brief](../IDEAS/memory-procedure-validity.md)

## Operations workspace for concurrent agent tasks

**Research identity:** Adaptive Executive Control for LLM Agents Under Context Interference

**User:** Operations teams delegating document handovers, research and other multi-step workplace tasks across applications.

**Practical motive:** I want a workplace agent to finish the right task using the right instructions, even when several projects share documents, people and similar terminology.

**Technical motive:** I want to test whether task-attributed interference diagnosis can choose a cheaper effective repair than simple task partitioning, existing context managers or rebuilding all task context.

**Build:** An operations workspace that runs concurrent workplace jobs with separate evidence records and resumable execution. A controller decides whether to keep the current context, restore selected evidence or rebuild the task frame before the next action.

**Useful output:** Completed workplace artifacts with the correct task evidence, a visible job state and a record of context repairs and their cost.

**Success test:** More independently correct workplace tasks or lower repair cost than strong task partitioning and context-management baselines, including all diagnostic overhead.

**Access boundary:** A reproducible workplace environment, realistic interference cases, attribution labels and model funding are unconfirmed. A sourcing scenario is optional, not the sole workload.

[Maintained record](../IDEAS/harness-executive-control/project.json) · [Generated full brief](../IDEAS/harness-executive-control.md)

## Recoverable cross-application workflows

**Research identity:** Information-Guided Recovery of Uncertain Tool Effects in Agent Workflows

**User:** Operations teams whose agents create or update records across business applications.

**Practical motive:** I want an interrupted agent workflow to resume without duplicating completed actions or abandoning work that can be recovered through an authoritative check.

**Technical motive:** I want to test which read-back probes resolve uncertain external effects most efficiently, beyond idempotency keys, fixed checks and existing durable workflow recovery.

**Build:** A cross-application workflow service with a durable action journal, adapter-specific read-back tools and a recovery controller. It reconciles uncertain effects before continuing or retrying and exposes unresolved cases to the operator.

**Useful output:** A completed or explicitly unresolved workflow with reconciled external records, recovery evidence and no unsupported success claim.

**Success test:** More correctly completed workflows with fewer duplicate effects at matched recovery cost. Report false confirmations and unresolved cases explicitly.

**Access boundary:** Resettable tool environments with authoritative read-back operations are required. Arbitrary APIs may expose no way to resolve an uncertain effect.

[Maintained record](../IDEAS/harness-uncertain-effects/project.json) · [Generated full brief](../IDEAS/harness-uncertain-effects.md)

## Tool-integration reliability service

**Research identity:** Probe-Guided Adaptation to Semantic Tool-Contract Drift

**User:** Teams maintaining agent integrations with inventory, reporting and other changing external applications.

**Practical motive:** I want agents to keep interpreting external tools correctly when a field’s units, defaults or filtering behaviour changes without an obvious interface error.

**Technical motive:** I want to test whether selecting probes to distinguish competing semantic explanations repairs adapters better than refreshed documentation, schema constraints or fixed probe suites.

**Build:** A tool-integration service that monitors documented expectations, tests suspected semantic changes in a clone and validates bounded adapter repairs. It exposes probe evidence, affected workflows and a rollback path before releasing a change.

**Useful output:** A validated adapter update or an explicit unresolved change, with contract tests, rollback and affected-task evidence.

**Success test:** Correct task recovery with fewer probes than strong schema/documentation and fixed-check baselines, including harmful-repair and unresolved-change rates.

**Access boundary:** Documented real semantic changes and reproducible old/new behaviour are not yet secured. Artificial renames alone would not support the intended claim.

[Maintained record](../IDEAS/harness-tool-contracts/project.json) · [Generated full brief](../IDEAS/harness-tool-contracts.md)



## Subsequent evidence-based refinement

The student then requested grounded use cases using their background and earlier chats. The [public-source and personal-motivation audit](APPLIED_USE_CASE_EVIDENCE_2026-09-24.md) supersedes the preliminary application wording above. Maintained project records and generated briefs carry the refined proposals. The initial method preserved here was not itself a new literature review.

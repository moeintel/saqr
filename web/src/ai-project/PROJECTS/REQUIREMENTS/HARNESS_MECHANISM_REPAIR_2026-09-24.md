# Five harness proposals: mechanism repairs after the vLLM audit

24 September 2026. Student instruction: **“fix them all”**, referring to the five candidates audited against vLLM. This is a revision of the five research proposals, not implementation of five agent systems or an empirical validation claim.

## What is now fixed

Each proposal now specifies an observable failure, a bounded mechanism, a concrete student artifact and a test that can reject its added complexity. The thinking standard remains bottleneck → insight → operation → measurable consequence. The research area, preferred title, five distinct alternatives and existing Projects design stay intact.

| Candidate | Missing piece in the audit | Concrete revision | Decisive comparison |
|---|---|---|---|
| 1. Adaptive context repair | No clear reason why a selector should win | Diagnose missing source support versus support contradicted by a later instruction; fit repair benefit from matched outcomes | Same selector with and without those signals; strongest fixed repair and prompted selector at equal total cost |
| 2. Instruction lifecycle | Registry/pinning already exists | Apply an update only to the affected instruction scope; retain its unchanged remainder and assemble current state | Strong prompted updater with the same extractor, schema, source access and budget |
| 3. Revision recovery | Selective execution recovery is already REVISE's contribution | Ground free-text corrections into checked patches, resolve consequential ambiguity, then use the existing recovery design | Same recovery engine with one-pass, checked and independently annotated patch inputs |
| 4. Tool observations | Verification selection was unspecified | Choose among supported reads using predicted task-error reduction and observed cost | Fixed detector plus best fixed check, cheap source-diversity rule, prompted choice and learned selection |
| 5. Delegation | Packet versioning alone does not explain a gain | Track instruction dependencies; refresh affected workers and check dependency versions at result acceptance | Broadcast, shared-state loading and selective refresh with the same packets and source checks; retain a single agent |

These are proposed mechanisms. Their comparative advantage and market opportunity remain unresolved. Existing principles such as dependency tracking, patch validation and value of information are reusable foundations. The contribution must come from an effective adaptation and credible evidence, not renaming those principles.

## Where the five sit

Application task → **agent harness: context, state, tools and coordination** → model API / inference engine → hardware.

Candidate 1 acts before an agent decision; 2 manages instruction state at ingestion and compaction; 3 accepts a correction before recovery; 4 evaluates evidence after a tool response; 5 manages worker context and result admission. vLLM or Dynamo can serve model calls underneath. These proposals do not change their GPU scheduling or memory allocation.

## Evaluation rules for all five

1. **Start with independent labels and a useful failure.** Original bounded sandboxes avoid depending on unavailable benchmark code. They still need authored inputs, semantic annotation review, confirmed compute and a budget before execution. Simulator truth, injected-fault labels, annotated patches and perfect dependency maps are evaluation or diagnostic information only. A second reviewer is desirable; availability is not confirmed. Annotator disagreement must be retained and adjudicated before efficacy claims.
2. **Give strong baselines equal access.** Use the same actor, original evidence, tool capabilities and final checker. A complex method cannot claim a gain from extra source access withheld from its comparator. Include cheap rules, prompted methods and close published methods where reproducible. Document unavailable code and reimplementation deviations. Source indexing, annotation, training, model calls, input/output tokens, retrieval, verification, clarification and rework all have costs; report offline and online costs separately.
3. **Freeze the decision rule before testing.** Choose thresholds, cost penalties and failure budgets on development data. Split by source history and task family before generating variants; keep related histories and paraphrases together. Repeat stochastic runs, report paired differences and uncertainty clustered by source history, and reserve at least one new family for transfer. A 30-history diagnostic cannot support sweeping efficacy or commercial claims.
4. **Count completed work and harm together.** A stopped or unresolved task is not a correct completion. Measure false blocking, stale outputs and clean-case harm beside cost and latency. Show quality-cost curves and low/high interference prevalence; do not tune the test mixture to make the policy win. Every method gets the same total operating ceiling, including its controller overhead. Before a confirmatory study, declare a practically meaningful completion gain at matched cost, or a cost reduction with an explicitly justified quality tolerance. Set that tolerance before examining held-out outcomes; use uncertainty intervals and report inconclusive results. Hindsight choices and annotated inputs are clearly labeled diagnostic bounds.
5. **Separate assessment ownership and research status.** The NLP study evaluates a language/data/model question. Production runs independently with a fixed prompted or rule-based component. The later capstone uses new individual implementation and evidence. No assessment is selected and no reuse permission is inferred. These design notes are not registered experiments; the five remain Scoping until protocols and practical inputs are resolved.

## Self-audit after the revisions

The earlier audit identified real design gaps. The revised mechanisms now address each gap at specification level; no prose revision can turn an untested claim into a measured result. Candidate 2 retains the clearest representation hypothesis. Candidate 1 now has a specific diagnostic hypothesis, but cheaper rules could defeat the learned controller. Candidate 3 credits the recovery engine it inherits. Candidate 4 has an explicit bounded policy. Candidate 5 names both its likely favorable regime, sparse dependencies, and the dense/global-update regime where it may fail.

The original overall and assessment orders remain dated investigation priorities. No numerical novelty or feasibility improvement is awarded for better wording. All criterion points remain unchanged because no data access, resources or experimental evidence became confirmed. Clearer methods preserve each existing assessment contribution class without establishing a new result.

## Detailed designs and source traceability

1. [Adaptive context intervention](../IDEAS/adaptive-context-intervention/evidence/MECHANISM_DESIGN_2026-09-24.md): A source-based diagnosis of repair mismatch, an implemented selector, and a controlled test of whether those signals improve net task completion.
2. [Constraint lifecycle compaction](../IDEAS/constraint-lifecycle-compaction/evidence/MECHANISM_DESIGN_2026-09-24.md): A labeled scope-change dataset, an instruction patch interpreter and a current-state assembler that preserve unchanged restrictions, evaluated on downstream actions.
3. [Natural language revision recovery](../IDEAS/natural-language-revision-recovery/evidence/MECHANISM_DESIGN_2026-09-24.md): An evaluated correction-to-patch interpreter, a labeled ambiguity dataset and an integration showing when reliable language grounding preserves the benefit of an existing recovery engine.
4. [Tool observation reconciliation](../IDEAS/tool-observation-reconciliation/evidence/MECHANISM_DESIGN_2026-09-24.md): An observation-choice dataset, a cost-aware selector and a gateway demonstrating whether targeted checks improve correct completion on otherwise identical detected conflicts.
5. [Constraint preserving delegation](../IDEAS/constraint-preserving-delegation/evidence/MECHANISM_DESIGN_2026-09-24.md): A task-to-instruction dependency mapper and selective refresh coordinator, with an evaluation showing whether preserved unaffected work outweighs mapping cost and missed-dependency risk.

The five linked designs cite the closest primary papers rechecked in this revision: CHILL-Harness, CompInt, REVISE, ToolMaze and MasDrift. Additional prior methods and unresolved source-access limitations remain in the [research review](HARNESS_RESEARCH_2026-09-24.md). No exhaustive new novelty search or customer-demand study is claimed.

[Original vLLM analogy audit](VLLM_INNOVATION_AUDIT_2026-09-24.md) · [Pre-revision snapshot and hashes](../ARCHIVE/HARNESS_BEFORE_MECHANISM_REPAIR_2026-09-24/README.md) · [Verification record](../PROJECT_AUDIT.md)

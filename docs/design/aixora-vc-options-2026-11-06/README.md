# AIXORA — three condensed editorial options

Editable review editions prepared on 6 November 2026 from `73ef9aa1`. The user asked for three holistic HTML options for VC and technical readers, fewer clean A4 pages, crisper problem/motivation framing and fixed widths suited to the content. These are separate proposed editions, not adoption of a revised canonical proposal.

Review: <http://127.0.0.1:4408/docs/design/aixora-vc-options-2026-11-06/index.html>.

| Edition | A4 pages | Intended use | Editorial structure |
|---|---:|---|---|
| **Dual Lens — recommended** | 6 | A single document for business and technical readers | Problem → product and existing tools → architecture → controlled evaluation → delivery and scope → commercial hypotheses and references. |
| Founder Memo | 5 | A first investor conversation | Coupled decision → product and initial customer hypothesis → architecture → validation → delivery, upside and references. |
| Technical Investment Note | 7 | CTO, faculty or technical diligence | Research problem → optimization contract → control architecture → execution and learning → evaluation → prototype plan → positioning and references. |

Before: the preserved 12-page edition reproduces the full manuscript in source order. After: these options reorder and condense the presentation, bring the coupled configuration/allocation decision into the opening, retain the formal research question verbatim, and make the evidence boundary explicit. They are not sentence-for-sentence reproductions. “Editorial changes” provides five representative before/after comparisons; “Original source” provides the complete unchanged text for review.

The commercial material is proposed framing. Shared GPU platform teams are a customer hypothesis; buyer identity, urgency, integration effort, willingness to pay, ROI and defensibility are unmeasured. No customer, financial result, performance result or moat is presented as established evidence. Existing tools are described as capable foundations. AIXORA's additional coordination value remains a research hypothesis.

## Preservation and affected representations

Only this new review folder is added. It contains a shared editable HTML reader, three complete content plans, bounded editorial CSS and review controls. The preserved header is imported directly from the existing renderer. Original Markdown, header Markdown and compiled source remain exact. All six original reference entries and five URL targets are retained verbatim in each edition.

“Core coverage” maps 21 topics to original sections and pages in the selected option. Manual editorial review checked the meaning behind those markers: selected training/fine-tuning and inference, joint configuration/parallelism/GPU allocation, the orchestrator and three specialists, five shared services, finite candidate comparison, independent validation and human approval, initial recommendation mode, native execution, conditional predictive learning, all five use cases, four matched comparison arms, failures/uncertainty/full overhead, the conditional single-host eight-A100 testbed, phases, deliverables, scope and future vision. This is an editorial crosswalk, not independent validation of the research.

Main, the private app on 4363, the current 12-page preview on 4407, Master v3.1, all 212 core/study fingerprints, 12 protected originals and two approved source previews remain unchanged. No PDF, printer package, native app release, provider/GPU execution, supplier action or collection permission follows from this review.

## Content widths and controls

Paper is fixed at 210 × 297 mm on desktop. Ordinary prose is capped at 580 px; architecture at 660 px, with inner stages at 580 px; comparison and metrics tables at 620 and 650 px; wider three-column tables at 700 px. The same widths hold at 1,220 and 1,920 CSS pixels. The reading rail stays 164 px. Layout width is determined by content type rather than browser width.

Edition selection, every page jump, all three coverage panels, editorial changes, exact original-source viewing and the text-edit toggle were exercised. “Edit preview text” affects only page bodies in this review. Draft edits survive edition switches in memory; reloading clears them. Editable source files remain the durable design artifact. There is no PDF generation control.

## Verification and source boundaries

[VERIFICATION.json](VERIFICATION.json) records the checks. All 18 A4s were rendered, captured and visually reviewed. Bounds checks found no page-body clipping or horizontal overflow; desktop width comparisons found no stretching; all 18 page-index links reached their targets; the console had no warning/error entries. Both browser modules passed syntax checks. The original-source dialog returned exact source bytes, and the preserved header matches the original renderer after normal HTML void-element serialization. The final technical wording keeps changing-demand demonstrations conditional.

The changes are isolated static review artifacts, so verification focused on their rendered behavior and protected-source hashes. The application/backend suites were not rerun for this folder-only addition. A separate read-only preservation check confirmed the served 4363 UI/publication files, Master, closed/draining runtime and protected private tables remained unchanged.

Current capability descriptions were checked against [NVIDIA Profiler](https://docs.nvidia.com/dynamo/latest/knowledge-base/modular-components/profiler/overview), [NVIDIA Planner](https://docs.dynamo.nvidia.com/dynamo/knowledge-base/modular-components/planner/overview) and [PyTorch FSDP](https://docs.pytorch.org/docs/main/distributed.fsdp.fully_shard.html) primary documentation. In particular, Planner already offers advisory operation; recommendation mode or an agent wrapper alone is not asserted as AIXORA's differentiation. The original ACM title/year/DOI was corroborated through the publisher search result; the full paper was not accessed. Preserving a reference does not establish every claim in it or guarantee every original link remains reachable.

The loopback-only preview server serves this folder and required local static source/font assets through read-only GET/HEAD routes. It provides no native API proxy or model calls. The design and proposed wording await selection before any adoption or PDF export.

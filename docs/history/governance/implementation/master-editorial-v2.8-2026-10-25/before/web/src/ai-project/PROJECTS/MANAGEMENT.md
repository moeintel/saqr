# Managing ideas from question to evidence

> Current Saqr authority · 24 October 2026: follow [Repository Authority](../../../../docs/REPOSITORY_AUTHORITY.md), [Master v2.7](REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md) and root [AGENTS.md](../../../../AGENTS.md). The imported multi-candidate StudyBook process below is historical provenance. Its generator package and npm sync/check:projects commands are not installed here and must not be used as the current Saqr workflow. Use the repository verification commands; generate no PDF until its design is explicitly approved.

## Mandatory approval gate — 25 September 2026

The user's explicit-approval rule in [AGENTS.md](../../../../AGENTS.md) controls every AI-project change, including wording, scope, assessment versions, records, UI/code, PDFs and governance instructions. Older workflow steps below describe how to implement **approved** changes; they do not authorize independent refinement.

**This includes the idea itself.** Its purpose, users, ambition, research direction, scope, autonomy, capabilities, architecture, methods, phases and intended outcomes require explicit approval to change. Retaining a title or similar wording does not permit a conceptual change. Research findings, feasibility concerns and failed experiments may support a clearly labeled recommendation, but must not silently change the approved project or become an adopted plan. Explain the conceptual before/after and its consequences before seeking approval.

Show the exact before/after text or a concrete design/code diff and identify affected outputs before applying a proposed change. Wait for explicit approval; an exact direct change instruction already supplies approval for its stated scope. Preserve exclusions, including C04. Reviews, questions, verification requests and successful checks do not authorize fixes or additional edits. Prepare any newly discovered change separately for approval. Read-only work and separate review drafts may continue. Record the approval and verify that the final changes stay within it; synchronize generated outputs only within the approved scope.

All candidates use the same structure. An applied thesis needs a precise claim about practical value, accessible evidence, a substantial implementation and a test that can reject its advantage. The latest 24 September clarification adds a justified provisional novelty floor of 5/10 to the requirement for an emerging opportunity with practical upside. A more complete folder or a high historical score does not establish that strength.

## One maintained record per idea

For **Saqr — Autonomous Sourcing Intelligence**, approved [Master v2.7](REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md) governs the product/research proposal. The structured assessment record and reader are projections; code, active configuration, measured evidence and execution approval have the separate authorities defined in Repository Authority. Earlier v1.1 sources and locks remain preserved history.

Shared academic context, the locked research area, ranking policy and the list of stable idea IDs live in [project-context.json](REQUIREMENTS/project-context.json). The human explanation and source authority live in [DECISION_CONTEXT.md](REQUIREMENTS/DECISION_CONTEXT.md).

`selectionApproach` records the student's primary goal: three strong assessment choices, with useful overlap where each contribution remains viable. It preserves the research ambition, optional nature of overlap, independent Fall plans and distinct later capstone. Use it before recommending a shortlist or revising scope. An investigation priority is not a topic selection. A weak shared fit calls for an explicit trade-off, not a forced three-way topic or a silent change of research area.

`facultySources` holds reviewed faculty-profile and supervision-guidance references, with authority and section locators. Each workstream names its applicable `facultySource`; each `assessmentReview.fits[track].faculty` supplies a project-specific `rationale` and matching `source` ID. Display that explanation within the existing course fit, with its source, rather than adding a professor score or comparison column. The source registry travels with comparison exports. These references do not enter the research-evidence registry or advance research stages.

Each candidate has this structure under `IDEAS/<stable-idea-id>/`:

| Location | Role |
|---|---|
| `project.json` | Maintained research identity, three assessment scopes, alignment, historical scores, a separate assessmentReview and research registries. |
| `README.md` | Generated workspace index and the next specific research question. |
| `evidence/` | Source reviews and exact claim-to-source comparisons; index separates starting references from reviewed evidence. |
| `data/` | Data cards, permitted samples, label definitions, licences, access and split rules. |
| `experiments/` | Protocols, code, configurations, raw results and interpretation for registered experiments. |
| `decisions/` | Supporting decision notes; the dated decision registry in project.json records what changed, why and its evidence. |

The sibling `IDEAS/<stable-idea-id>.md` remains the generated full brief so existing links still work. Browser data, comparison pages and index documents are generated outputs. Supporting files added inside research folders are preserved when summaries are regenerated.

## Updating without creating competing versions

1. Read the current direction and the applicable faculty source. State the question being changed and the evidence for the change.
2. Save evidence, data documentation or experiment artifacts in the relevant idea folder. Update its `project.json` registry and append a dated decision entry.
3. Run `npm run sync:projects` from `STUDYBOOK/APP`. This rebuilds the app bundle, full briefs, workspace indexes, comparison and decision record. The generator derives priorities from alignment and the preserved readiness order.
4. Run `npm run check:projects` and `npm run check`. For interface changes, also run both project browser suites and inspect desktop and phone views. Review the changed meaning as well as the checks.
5. Record findings and remaining gaps in [PROJECT_AUDIT.md](PROJECT_AUDIT.md). Move superseded artifacts to the archive with their date and reason; preserve original faculty material.

Do not edit generated summaries as if they were a second source. Adding an idea requires both its directory and a catalog entry; an unregistered folder fails validation. Keep existing IDs stable so notes, links and saved shortlist decisions continue to resolve.

## Assessment proposal PDF exports

Each of the five current candidates has three separate proposal PDFs, generated from its maintained `project.json`, including the `proposal` fields for approach, data, insight, closest-work boundary, attribution experiment, risks, architecture stages and provisional resource assumptions. These fields elaborate the existing assessment scopes; they do not select a topic or report completed work. Maintain names and source-based format rules in [proposal-export-rules.json](REQUIREMENTS/proposal-export-rules.json). Empty author lists produce a visible pending marker; confirm the actual authors and team before submission. The capstone author list must describe individual ownership.

`npm run sync:projects` generates the PDFs and hash manifest under `STUDYBOOK/APP/proposal-pdfs/`. Never edit these files independently. The generator stages and audits all 15 files before publishing them. Source hashes cover the five records, official requirement sources, rules and rendering code. Unchanged valid PDFs can be verified without Python; regeneration needs Python with `reportlab` and `pypdf`. The default is the bundled Codex Python runtime; set `PROJECT_PDF_PYTHON` to another compatible interpreter when needed. The static build verifies and copies the PDFs.

`npm run check:projects` rejects stale sources, corrupt PDFs and missing assessment exports. After PDF or download-interface changes, also run `npm run qa:projects:pdfs`, the two existing Projects browser suites, and inspect rendered PDF pages plus desktop/phone controls. The download suite checks real bytes against the manifest, keyboard access, saved choices, missing/invalid responses and retry. The [24 September PDF audit](/docs/history/imported-project-notes/PROPOSAL_PDF_AUDIT_2026-09-24.md) maps official rules and records the remaining author, research, data and approval dependencies. None of these checks establishes scientific advantage or submission readiness.

The current executive-report edition is documented in the [design and author audit](/docs/history/imported-project-notes/PROPOSAL_PDF_DESIGN_AUDIT_2026-09-24.md). The confirmed author is **Mohammad Abu Jafar**. Maintain concise exhibit content under each record’s `proposal.visual`; do not substitute diagrams for its complete method, attribution test or failure condition. Regeneration embeds installed Arial/Georgia fonts when available, with bundled font fallbacks. The renderer verifies two main NLP pages plus references, planned Production/capstone pagination, exhibit numbering and section-bookmark destinations. The original text edition is preserved in the dated archive.

## Thesis development requires evidence

| Stage | Evidence required to record the stage |
|---|---|
| Scoping | Specific unresolved question, closest-work pointers, proposed baseline, measurements and failure condition. All ten ideas were at this stage when the workspaces were established on 21 September 2026. |
| Pilot planned | At least one registered experiment protocol; confirm access and resource limits before running it. |
| Piloting | A registered running experiment with its protocol and assessment contribution. |
| Evidence reviewed | Detailed reviewed evidence and at least one completed experiment with linked results and a positive, negative or inconclusive outcome. |

These stages describe work performed. “Evidence reviewed” does not mean the thesis succeeded, the review was exhaustive or faculty approved the project. Negative and inconclusive outcomes remain first-class evidence. Do not advance a stage by changing the label alone.

For a defensible thesis, establish the closest comparable method, the exact proposed difference, independently checkable ground truth, matched budgets, leakage controls, uncertainty and failure analysis. The per-idea plans specify their comparisons and rejection conditions. New results may revise the mechanism while preserving the locked research area.

## Registry fields

| Registry in `researchState` | Required fields |
|---|---|
| `evidence` | `id`, `source`, `locator`, `claim`, `assessment` (supports, contradicts or mixed), `reviewedAt`, `limitations` |
| `datasets` | `id`, `source`, `licence`, `accessStatus`, `unitOfAnalysis`, `labels`, `splitRule`, `record` (repository path to the data card) |
| `experiments` | `id`, `assessment` (nlp, production or capstone), `status` (planned, running or completed), `protocol`; completed entries also require `results` and `outcome` (positive, negative or inconclusive) |
| `decisions` | `date`, `kind`, `decision`, `reason`, `source` |

Use repository-root paths beginning `/PROJECTS/` for protocols, results and data cards. Public sources can use their original URLs. Protocols and result artifacts must exist; a filename or a status is not evidence by itself. The loader derives evidence/data/result summaries from registries so they cannot independently drift.

## Narrowing the shortlist

The comparison preserves expandable project rows. Each collapsed row shows the full maintained `research.title` followed immediately by `question`, without truncation or a click to reveal either. The student clarified on 22 September 2026 that this title-then-question sequence is the research framing wanted on the face of the table. The short project name is secondary and appears only when it differs from the research title. Group the short name and research connection as metadata. Questions have a distinct italic treatment and no repeated field label; desktop ratings align with the research title. Follow the [page design plan](PROJECTS_PAGE_PLAN.md) when changing the experience, preserving the warm open-page style and the four-section flow. The fuller explanation, claim, connection to the locked area, explained terms, mechanism, worked example and study plan open immediately beneath it. Research comes before scores. Each assessment’s detailed study plan sits with its contribution; avoid repeating the question, pitch or rank strip elsewhere in the same presentation. All six comparison columns use ratings out of 10: three current course fits and historical novelty, feasibility and risk. Higher is better except risk, whose heading points down. Course-fit headings sort their displayed ratings. Small # values remain alignment-first investigation priorities; Order by exposes those separately. Equal scores retain priority order without inventing score differences. Desktop headings and scale/provenance appear once, and headings remain visible while scrolling. Narrow screens retain local labels.

The common rubric lives in shared `comparison.fitRubric`; each maintained `assessmentReview` records its version, date, five criterion points and a specific rationale for each of the three contributions. Add the five 0–2 points, then cap by requirement match: Weak 4, Possible 7, Direct 10. A good plan cannot compensate for weak course relevance. Totals are generated; do not maintain a second score. The rubric is internal planning judgment, not a faculty grade or evidence of originality. Detailed anchors and all 30 rationales appear in the comparison guide, individual briefs and inline presentations. The original nine historical dimensions are preserved unchanged, including earlier Production/capstone fit ratings. No historical numerical NLP fit rating existed; its current score belongs to this new review.

Professor alignment informs scope and the rationale; it earns no bonus points. Official requirements retain authority. Change a criterion only when evidence changes its anchor, recording what changed and why. Retain weak and indirect connections plainly, and keep prospective supervision conditional. Repository validation checks faculty-source coverage and the selection contract alongside the existing scoring and research-stage checks; these safeguards cannot replace semantic review.

Each fit column retains an independent categorical filter; combinations use **AND**. Research relationship, text search, personal decision, evidence stage and historical feasibility/risk limits also combine. Resetting filters restores visibility without erasing decisions. Export includes the rubric, new fit reviews and historical scores.

Exploring, Shortlist and Set aside are reversible personal decisions. Add a reason in the idea's detail view. They are stored in the same browser progress record as the StudyBook, appear in progress backup/restore, and are included in a downloadable comparison snapshot. The standalone comparison uses that same store when served from the same origin. Browser decisions do not rewrite research evidence or select assessment topics. Exported comparison snapshots record the visible set and reasons; full progress backup/restore remains available in the StudyBook.

Record working topics independently for all three assessments. Once a topic is selected for an assessment, place its implementation under [assessment boundaries](/docs/assessment-boundaries.md) with an explicit contribution, ownership and approval status. A shared research direction does not authorize submitting the same assessed contribution twice.

## Current and archived collections — 24 September 2026

The shared `collections` registry partitions stable IDs into five current agent-system candidates and fifteen archived candidates in two earlier cohorts. Every record stays under its original compatibility path; the dated archive preserves frozen records, artifacts and hashes. `collection` controls visibility, not research stage or browser shortlist status. The current cohort uses explicitly reasoned recommendation and per-assessment priorities; the archive preserves the earlier ordering. New planning estimates must never be labeled historical. Regeneration keeps both cohorts and must not overwrite frozen snapshots. Read [the broad agent shortlist](REQUIREMENTS/BROAD_AGENT_SHORTLIST_2026-09-24.md) before changing the current recommendation; it supersedes the coding-only scope.
# Audited proposal copy and PDF design — 24 September 2026

The student rejected the earlier PDF edition's writing, typography, alignment and graphics. `/docs/history/imported-project-notes/PROPOSAL_EDITORIAL_AUDIT_2026-09-24.md` records the idea audit completed before new proposal copy. The rejected edition is preserved in `ARCHIVE/PROPOSAL_PDFS_REJECTED_DESIGN_2026-09-24/`.

Each current record's `proposal.editorial` is the maintained assessment-facing copy derived from that audit: problem, objective, bounded mechanism, prior-work boundary via `proposal.prior`, distinct NLP/runtime/capstone contributions, attribution and rejection tests, and an explicit pilot resource scenario. It refines presentation of the existing candidate; it does not change scores, rankings, research stage or selection. Update this copy with the underlying research record when the mechanism changes. Legacy `proposal.calls` and `proposal.hours` are retained for provenance; PDFs use the transparent `editorial.pilot` scenario rather than those old point estimates. Capstone resource planning no longer doubles the Fall budget automatically.

`npm run sync:projects` generates all fifteen PDFs from these records, the saved assessment rules and the renderer. Fonts are embedded from `STUDYBOOK/APP/assets/proposal-fonts/`; source freshness includes those fonts and the editorial audit. Applied NLP has two main pages and a references page; Production and capstone each have five main pages and a references page. The latter page counts are design choices, not faculty limits. All eleven Production sections and twelve capstone topics remain.

Run `scripts/audit-project-pdf-layout.py` with the bundled Python to inspect every page, font embedding, bounds and bookmark destination and regenerate review sheets. It requires pypdf, pypdfium2 and Pillow. The layout audit and browser tests do not validate the hypotheses or establish aesthetic acceptance; read actual pages and record remaining limitations.

## Historical real-repository renewal — superseded later on 24 September 2026

At that earlier decision the workload was software engineering agents on real repositories; the later broad-cohort instruction below supersedes that restriction. Compute was and remains unconfirmed. Each of the five current options is an alternative applied system, not a requirement to implement five mechanisms. `appliedScope` records its user, control boundary and topic connections. Stable IDs remain; `identityHistory` and the frozen pre-renewal archive preserve earlier titles and PDFs. Current course-fit points are re-anchored; nine prior numerical estimates remain explicitly unvalidated for the expanded scope.

For that archived cohort, repository examples and infographic labels were maintained in `proposal.visual.diagram`, using the mechanism kind in `proposal.visual.kind`. `proposal.priorReferenceCount` separates closest-work citations from benchmark references. The renderer reads these fields; its earlier coding-only examples are historical, and current workload examples come from the new records. The small `editorial.pilot` scenario sizes resources only and is not the full study. All current PDFs retain embedded Inter fonts, the confirmed author and the three separate assessment formats.


## Current broad cohort — supersedes the coding restriction

The latest student instruction requires five different applied agent systems with justified provisional novelty at least 5. See [the current review](REQUIREMENTS/BROAD_AGENT_SHORTLIST_2026-09-24.md). There are five new current IDs and fifteen archived IDs. Earlier IDs and frozen snapshots remain. The nine dimensions for new identities are fresh planning judgments, not historical measurements. Current PDF deployment, resource, security and workload text is maintained per candidate in `proposal.editorial`; do not hard-code a coding example into the renderer. The serving option has a critical compute gate; no paper or benchmark is a result from our project.


## Maintained topic map

`project-context.json.topicMap` holds the student’s five current topic priorities, plain definitions and coverage gap. `noveltyPolicy.hotTopics` must match that list. Each current `appliedScope` names `primaryTopic`, its supporting `topics`, a substantive `topicRationale` and `topicSource`. These explain the contribution; they do not create scores or prove novelty. Archived records retain their historical labels. Read [the map audit](REQUIREMENTS/TOPIC_MAP_2026_2027.md) before claiming all five topics are covered.


## Latest project scope: four topics × three proposals (24 September 2026)

The student explicitly requested three proposals per hot topic and excluded broad Agentic AI. The current comparison therefore contains twelve proposals: three each for Inference Systems, Reasoning & Test-Time Compute, Agent Memory & State and Agent Harnesses. This supersedes earlier five-candidate and five-category planning. Preserve the locked research connection, distinct assessments, conditional novelty screen, unconfirmed compute and favorite executive-control title. Read `PROJECTS/REQUIREMENTS/FOUR_TOPIC_PROPOSALS_2026-09-24.md` (repository-relative) and the maintained context before further changes. Prior five records and 15 PDFs are archived with hashes; all 20 older identities and saved decisions remain separate. Default grouped order is not an empirical quality ranking.


## Applied framing and evidence — 24 September 2026

All twelve current records now carry `appliedFraming`: proposed user/workflow/output, distinct practical and technical motives, a generalized connection to the student’s experience, public-source claims with limitations, an ordinary-solution baseline, a data route and first milestone. This is application framing, not empirical validation or a new score. Private correspondence is not reproduced. Keep public evidence entries in the research registry and append their bibliography keys after the technical prior-work references; `priorReferenceCount` remains the boundary of the original method comparison. The [use-case audit](REQUIREMENTS/APPLIED_USE_CASE_EVIDENCE_2026-09-24.md) records source authority and transfer limits.

The page, generated briefs and all 36 PDF exports use these maintained records. Both motives appear in each proposal format, with a public data route and linked references. The PDF freshness hash includes the use-case audit. Current twelve-option/36-export instructions supersede historical five-option/15-export counts above.


## Practical hierarchy and complete development proposal — 24 September 2026

Current records use `appliedFraming.hierarchy: practical-first`. Application and practical purpose lead; technical identity, question and evaluation remain complete underneath. The executive-control record additionally owns `completeProposal` metadata pointing to the original [sourcing proposal](REQUIREMENTS/AUTONOMOUS_SOURCING_PROPOSAL_2026-09-24.md). The generator reads every original block into the inline page and produces a full PDF. Do not replace this source with a shortened course extract. The complete source, parser and renderer participate in PDF freshness checks.

There are 36 assessment extracts plus one complete development PDF. The source's full practical and technical motives appear inline and in the complete document; course extracts may use explicitly maintained summaries to respect the NLP page limit. H1's NLP and Production scopes now follow section 7 of the full sourcing proposal; the preferred executive-control title remains a supporting research option. Criterion points remain provisional and unchanged, with the larger integration/data dependency stated in the rationale.

## Current finance/procurement cohort — 25 September 2026

The latest domain request replaces eleven ideas and explicitly protects sourcing. There are now 12 current and 31 archived identities. The application groups live in `project-context.json.portfolioGroups` as an exact partition of current IDs. `topicMap` still defines the four AI areas, but `proposalsPerTopic` is null: topics describe contributions and have no quota. Sourcing retains its prior topic/source metadata and all maintained content. See the dated finance/procurement review for the grouping assumption, source boundaries and access gates. Archive/source hash checks protect sourcing's record, original document and four PDFs. Current output remains 37 PDFs; prior files are preserved in the frozen archive.


## Approved sourcing refinement — 25 September 2026

The student approved targeted changes after reviewing the full before/after table. [The refinement record](REQUIREMENTS/SOURCING_REFINEMENT_2026-09-25.md) supersedes the earlier sourcing freeze for the approved title, autonomy and context-controller wording. The prior eight artifacts remain frozen in the dated refinement archive. Preserve all eleven sections, stable source/idea/PDF paths, separate assessments and score provenance. Regenerate the maintained page and PDF derivatives through `sync:projects`; never rewrite archived snapshots to match the current source.

## Single sourcing workspace — 25 September 2026

The student's latest instruction removes all other research projects from the active experience and makes Projects solely about Autonomous Supply Market Research and Commercial Sourcing, with distinct Applied NLP, AI in Production and later individual capstone versions. This supersedes prior twelve-candidate, comparison-table, score/filter/shortlist and archive-selector presentation requirements. Follow `PROJECTS/PROJECTS_PAGE_PLAN.md` and `PROJECTS/REQUIREMENTS/SOURCING_WORKSPACE_2026-09-25.md`. The approved full proposal stays intact. Keep 42 historical identities and browser decisions archived for provenance; do not expose the former comparison as the active page. The focused project does not imply faculty approval, confirmed supervision, a submitted assessment or proven results.

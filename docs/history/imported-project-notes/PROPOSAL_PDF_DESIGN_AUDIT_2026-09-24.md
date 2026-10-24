> Superseded after student rejection: the typography, alignment, infographics and writing below were not accepted. See `PROPOSAL_EDITORIAL_AUDIT_2026-09-24.md` and the latest `PROJECT_AUDIT.md` entry for the rebuild. Functional success was not design acceptance.

# Executive proposal PDF design audit — 24 September 2026

The student requested a more infographic PDF experience, specified an executive-report quality reference (“McKinsey level PDFs”), and corrected the author spelling to **Mohammad Abu Jafar**. The reference is a design ambition, not a claim of affiliation, endorsement or independently certified design quality.

## Delivered design

All 15 exports use a white, navy and teal report system, embedded serif/sans-serif typography, takeaway-led page headings, numbered exhibits, source notes, page counts and navigable section bookmarks. The Projects web interface retains its established warm design and existing three download controls.

| Assessment | Final structure | Explanatory exhibits |
|---|---|---|
| Applied NLP | Two main pages and one references page; all five required topics | A project-specific input/intervention/required-output example and three separately evaluated method variants. |
| AI in Production | Seven pages; all 11 required sections, plus an explicitly subordinate data subsection | Worked example, bottleneck–insight–mechanism–test chain, harness in the serving stack, release lifecycle, fair method comparison and proportional cost breakdown. |
| Individual capstone | Nine pages; all 12 applicable proposal topics | Worked example, contribution argument, system architecture, data/label/split flow, comparison design, approval-dependent milestones, resource breakdown and inspectable deliverables. |

The longer formats use deliberate thematic pages. The NLP version remains concise within the official page allowance, without an extra cover page or appendix of proposal content. The additional NLP page contains references and source provenance only. Full methods, assessment-specific artifacts, insights, attribution experiments and failure conditions are checked in extracted PDF text.

## Author and content continuity

The author line, page footers and PDF metadata use **Mohammad Abu Jafar**, exactly as corrected by the student. The earlier author-pending warning no longer appears beside the download buttons. Additional Fall-course team members and role allocation remain unconfirmed; no team member was invented. Topic selection, supervisor approval, submission and cross-course reuse permission remain unrecorded.

The locked research area, five research identities, assessment scopes, priorities, scores and prior-method boundaries are unchanged. The maintained `proposal.visual` fields contain concise representations of the existing worked examples. The vLLM analogy remains a bottleneck-to-evidence design standard, with all proposed gains unproven. The Production PDFs retain the complete executable method, not only a high-level diagram. Established/inherited stages are distinguished from the study focus.

## Design and semantic audit

1. **Hierarchy and reading flow:** reviewed all 95 pages as five contact sheets, then representative NLP, Production architecture/contribution/cost and capstone milestone pages at reading size. Long titles wrap deliberately; body copy, exhibit labels and source notes use distinct levels. Sparse reference pages are intentional bibliographies, not hidden extra proposal content.
2. **Graphic meaning:** sequence arrows represent actual steps. The three evaluation variants are parallel and have no arrows implying sequential execution. Architecture locates the harness above model serving and identifies the study focus. The only quantitative graphic is a proportional breakdown of explicitly hypothetical costs; there are no fabricated performance charts.
3. **Content and attribution:** all 15 files preserve the full method, specific insight, assessment build, component-removal test and falsifier. References stay clickable. Intended outputs are marked as illustrative scenarios, not observed results. Hypothetical prices and approval-dependent timing remain labeled.
4. **Navigation and pagination:** a prototype's delayed page-number rendering caused incorrect bookmark destinations. Replaced it with two normal rendering passes. All 160 section bookmarks now resolve to pages containing their named heading. Automated checks reject changed author spelling, missing explanatory exhibits, misnumbered exhibits and unplanned page overflow.
5. **Evidence boundaries:** software checks and visual inspection establish the tested document behavior. They do not establish empirical research advantage, commercial demand, faculty approval or the student's subjective acceptance of the design.

The earlier text edition, original renderer, export rules and hash manifest are preserved in [the dated archive](../ARCHIVE/PROPOSAL_PDFS_TEXT_EDITION_2026-09-24/README.md). Current exports remain generated exclusively through `npm run sync:projects`.

## Verification evidence

The machine-readable layout audit at `STUDYBOOK/APP/qa-artifacts/project-pdfs/infographic/audit.json` records 15 files, 95 pages, 160 verified bookmark destinations, exact author metadata and no glyphs outside the checked print margins. Source hashes identify the reviewed edition. Contact sheets and representative full-size images are in the same folder.

The current entry in [PROJECT_AUDIT.md](../PROJECT_AUDIT.md) records the final application, download and regression-check outcomes. Complete layout review is separate from those functional checks. The PDFs have selectable text and vector graphics; no PDF/UA certification or physical-device reader study is claimed.

## Remaining research dependencies

Data permissions/access, annotation quality, model/compute selection, actual operating costs, controlled experiments and practical advantage remain open. Cost assumptions are planning scenarios, not quotes or authorized spending. The later capstone remains individual, with its own extension and committee-controlled format, schedule and evaluation. These are author-named review proposals, not records of completed systems or assessed submissions.

# Saqr — Final Implementation and Validation

Mohammad Abu Jafar · Artificial Intelligence in Production (MAAI7501-001)

Prof. Manzoor Ahmed Khan · 10 December 2026

## 1. Executive summary

Saqr implements a buyer-controlled sourcing workspace. It turns a purchasing request and permitted supplier evidence into a versioned brief, checked commercial records and a decision package, or an explained incomplete outcome. One durable case connects four specialist roles and five capabilities. Native application code checks access, evidence, versions, exact money, execution limits and buyer authority; the shared Model Service supplies permitted language processing.

The implemented local service uses a browser interface, Python/FastAPI, SQLite and protected files. The sourcing roles can be used independently. The Sourcing Lead coordinates only within an explicit delegation; a successful model response does not itself authorize publication or a supplier action. Current uploaded-offer and exact saved-reply interpretation paths retain their recorded permission and HOLD boundaries.

The central engineering decision is to keep model reasoning inside a durable, verifiable workflow. Requirement updates and source revisions can invalidate earlier work. Timeouts and process failures leave explicit stored outcomes and usage records rather than silent retries. This separation permits model/provider replacement while keeping commercial authority in native application code.

The assessed release is pinned to source 3d9bcb66. Its Linux collection repair passed 29 boundary checks on Linux and Mac, 512 timing stress trials and six native Linux fixtures. Earlier local validation covers 1,645 frontend tests, syntax/build and 72 backend/document checks; the preceding full review and reruns covered 5,660 distinct passes and two skips. Section 5 and the immutable CI receipts give exact hosted results. These are software checks; independent quality and proposal-level performance remain unestablished.

The local implementation, target deployment and academic results are reported separately. MoVA 36B BF16 through Dynamo/vLLM on two same-host A100 80 GB GPUs remains an unqualified target. Receiving-host validation, target integration, independent quality and buyer benefit remain limitations rather than claimed achievements.

## 2. Proposal alignment and response to feedback

The adopted editorial proposal is Fall 2026 v0.12, with the approved Cover r3 reader, unchanged Architecture r1 figure and seven preserved annexes. It describes the wider sourcing vision and the narrower academic release. This submission reports the implemented release against that proposal; it does not revise the locked methods or relabel intended future functionality as completed work.

| Commitment | Implemented position / practical limit |
| --- | --- |
| Shared sourcing case | Requirements, evidence, suppliers, quotations, versions, permissions and operational records connect the work areas. |
| Four roles / five capabilities | The role contract retains Brief and coordination, Research, Qualification, Comparison and Outreach without implying unrestricted delegation or simultaneous execution. |
| Grounded commercial result | Native checks preserve exact evidence, current conditions, exact monetary values and buyer authority. Missing conditions can retain HOLD. |
| Knowledge and search | SQLite FTS5/BM25 is the baseline; optional retrieval/reranking retains source, access, cache and fallback controls. Independent benefit is unproven. |
| Deployment and evaluation | Local application and container definitions exist. Receiving-host acceptance, target GPU integration and independent studies remain partial. |

### Verified changes since the historical implementation pack

The November Assignment #3 package remains tied to source 496d1691. Later recorded work includes native known-source offer/reply checks, the corrected Linux OCR packaging and collection exit monitoring, repaired study role-contract enumeration, controlled handoff/recovery work and the current publication/navigation/source-verification controls. Each dated receipt retains its own exact source, environment and evidence boundary. This report does not backdate those outcomes into the November submission.

The accompanying forty-row matrix preserves the thirty-two reviewed software decisions and eight deployment, operations, evaluation and final-artifact requirements. Its Completed, Modified, Partial and Not implemented labels concern the stated component/evidence scope. A Completed local control does not close an independent study or target-host acceptance gate.

### Response to Initial Implementation feedback

Mohammad confirmed that the original Initial Implementation evaluation comments are not available. Consequently no professor comment, acceptance or resolved feedback point is invented. The feedback-disclosure table records that limitation and links the verified changes above. It can be replaced with an exact comment-by-comment response if Mohammad supplies the original evaluation. The proposal comparison and implementation evidence remain available for assessment in the meantime.

## 3. System architecture

The observed deployment is a loopback-only native Python application on the local Mac. The browser communicates with FastAPI over same-origin HTTP/JSON at 127.0.0.1:4310. Session, role, case and source rights are checked by the application. SQLite and protected source files preserve the current case and its history.

01. **Buyer workspace:** Request, permitted source files, review and explicit buyer decisions
02. **Native API and case controls:** Identity, access, current versions, bounded admission and durable case state
03. **Four-role sourcing harness:** Independent specialist capabilities; Sourcing Lead coordinates only when delegated
04. **Native checks and shared Model Service:** Evidence, exact commercial arithmetic, processing permission, limits and usage
05. **Supported result or HOLD:** Save current supported records, or preserve the reason, uncertainty and receipts
06. **Buyer decision:** Review the result and authorize a permitted next step; commitment remains with the buyer

### Stores, external boundary and alternatives

The case repository supplies consistent snapshots and optimistic versions. Source files, source permissions, model-use receipts and audit records retain distinct responsibilities. Model providers sit behind a replaceable HTTP transport and Model Service; current permission and finite accounting control dispatch. Changed inputs or late output must pass current checks again.

Docker/Compose defines an alternative API and explicitly selected workers sharing persistent storage. It is not asserted to be the observed native topology. The standalone worker refuses the confirmed native buyer workspace. The full editable as-built figure is supplied separately from the proposal diagram. The planned MoVA GPU service is labelled as unqualified, with access, exact served revision and application integration still open.

## 4. Implementation details

### Durable workflow and specialist responsibilities

Python/FastAPI exposes typed requests and assembles the repository, identity, source, settings and sourcing services. The versioned agent-role contract is the single role definition. The existing Python harness coordinates permitted work without requiring a third-party agent framework. Request keys and current case/input versions prevent a changed request from being silently treated as the same operation. Saved progress, deadlines and owner-exit proof govern recovery.

| Role | Implemented responsibility |
| --- | --- |
| Sourcing Lead | Brief interpretation and bounded coordination when delegated. |
| Supplier Intelligence | Separate Research and Qualification capabilities: collect or retrieve permitted evidence and evaluate supported conditions. |
| Commercial Intelligence | Read and compare eligible offers, exact prices and commercial conditions; return supported results or missing information. |
| Supplier Engagement & Negotiation | Prepare drafts and interpret permitted saved replies; live sending and unrestricted conversation remain outside the current release. |

### Evidence, search and commercial controls

Evidence references bind a statement to the original source and current revision. Access checks precede retrieval or publication. SQLite FTS5/BM25 provides the baseline search; optional embeddings and reranking use bounded local artifacts and preserve whole-search fallback. Disabled, denied and failed execution are kept distinct from a valid zero-result search. Independent quality must be measured separately from the existence of these algorithms.

Native commercial logic preserves exact decimals, currencies, quantities and conditions rather than delegating arithmetic or final eligibility to free-form prose. Unknown tax, freight, expiry or other mandatory terms remain explicit. Known-source drawing/PDF and conditional-reply repairs retain the original source-review and HOLD requirements; they are development evidence, not unfamiliar-source accuracy certification.

### Model processing and local document reading

Model Service checks processing permission and reserves finite usage before dispatch. It records returned usage or uncertainty, including failures; an unavailable dependency grants no implicit retry or wider authority. Provider-specific transport remains replaceable. Local PDF/image reading uses the pinned OCR path where applicable. The Linux packaging includes the tested Tesseract engine, language data and TSV configuration, plus pinned SQLite/FTS5 and timezone inputs.

## 5. Testing and evaluation

Validation uses isolated temporary stores and offline test guards. The normal private buyer workspace is not a test fixture. Source identities, failure logs and follow-up checks are retained. Counts describe software checks and must not be interpreted as independent labels, supplier qualification, commercial savings or faculty acceptance.

| Evidence | Observed outcome / scope |
| --- | --- |
| Local frontend | 1,645 tests passed; syntax and static build passed. |
| Full backend review | 5,650 passed, 10 failed, 2 skipped initially. Ten documentation/setup failures were retained. |
| Affected backend revalidation | 72 passed, including every original failed case. Combined distinct coverage: 5,660 passed / 2 skipped; not a second uninterrupted full-suite pass. |
| Linux collection exit repair | 29 boundary cases passed on Linux and Mac; 512 Linux timing-stress trials and six native Linux fixtures passed. Baseline failures remain; stress uses 1-ms sampling. |
| Hosted validation | Run 48576628391: 5,668 backend tests passed, two skipped; 1,645 frontend tests, syntax/build, both image builds and the Linux preflight passed. Earlier failed/cancelled attempts are retained. |
| Dated Linux arm64 receipts | Named 8 December images passed offline smoke and 107 OCR checks. These are not new amd64 or target-GPU certificates. |

The first full local backend run began before the review web build and documentary identities were settled. Missing dist assets and an initially changed global README caused the ten failures. Completing the build and restoring the global README resolved them. Exact globally unique test names bind the affected rerun to the original failures. The logs document the error and correction instead of hiding the initial result.

### Results against proposal targets

The supplied target table preserves all eleven exact proposal targets. Independent usable-package rate (80%), critical-condition accuracy (90%), material-claim support (95%) and buyer-effort benefit are not established. Read p95, completed model-call time, case time, package throughput, two-hour health and interrupted-work acceptance retain their specified environments and methods. Passing unit tests does not measure these targets. No target-host load or independent-model-quality number is fabricated.

The hosted test container uses clean source/history, same-run web assets and a CI-only NumPy/Git/Node/lsof layer, with read-only source and no network. A Linux child-exit race was corrected within the original 20-second and 512-MiB monitor bounds; genuinely unavailable live-child measurements remain blocking. Exact boundary, fixture, timing-stress and hosted evidence is retained. Production container definitions remain unchanged.

## 6. Deployment and operations

### Reproduce without opening the buyer store

Use the public source repository with full Git history and an explicit source revision. The README, backend guide, runbook and deployment guide specify Python/SQLite/FTS5 prerequisites, dependencies, configuration, tests and recovery. The separate evaluator guide creates a fresh fictional workspace through saqr-demo on port 4314. Its external model is unavailable and search is disabled; it is a software demonstration rather than a live research or sourcing run.

```bash
git clone https://github.com/moeintel/saqr.git saqr-evaluation
cd saqr-evaluation
git checkout 3d9bcb662a7f6d5585273e6ba69ed003469719e1
uv run --project backend --frozen --extra document-ocr saqr-demo --doctor
SAQR_EVALUATOR_PARENT=$(mktemp -d)
uv run --project backend --frozen --extra document-ocr saqr-demo \
  --workspace "$SAQR_EVALUATOR_PARENT/fictional-demo" --port 4314
```

Preserve the printed workspace path. A normal stop and proven owner exit are required before resuming the same fictional workspace with --resume. Refusal of an occupied port or unrelated private store is an expected protection. The current local prerequisite check uses existing dependencies; it is not a new clean installation on the professor’s Mac.

### Packaging, monitoring and recovery

The Dockerfile defines separate production and verification targets. Runtime inputs include pinned Python, SQLite/FTS5, timezone and OCR sources and hash-checked Python locks. The Compose definition describes shared persistent storage and explicitly selected background services. Docker prerequisites, actual receiving-host identity and target activation require their own validation; merely building an image is insufficient to claim reliable deployment.

The runtime exposes admission, readiness and drain controls, operation/usage records and protected recovery paths. Interrupted work retains its original usage, uncertainty and deadline until its owner has exited and reconciliation permits continuation. Backup/restore checks must preserve newer case and accounting records. The normal launcher protects the occupied port and supports immediate same-port resume after a clean stop within its dated tests.

### Observed preparation boundary

The Desktop checkout, normal PID and published source were verified before preparation. All 124 database tables, 399 private files, 132 cases, 173 model rows, schema and 48 migrations were unchanged in the publication comparison. Runtime remained accepting at version 480 / policy 2 with zero active work. No restart, inference, collection, supplier message or purchase was required. Private data, credentials and the live store are excluded from this submission.

## 7. AI-assisted development

Codex assisted source analysis, implementation, debugging, documentation, tests, evidence checks and preparation of this report and supporting architecture. Mohammad provided the project requirements, priorities and bounded scope/design/publication approvals reflected in the project record. AI assistance is disclosed as assistance; a Git author identity is not treated as proof of manual authorship or complete understanding.

AI-assisted report preparation is disclosed. Mohammad confirmed on 10 December 2026 that AI-written report text was permitted and the demo-video requirement was waived. The owner confirmation record and original brief are included in the supporting package. This is reported as the student’s confirmation rather than an invented faculty quotation.

Generated code and documentation are subject to the same review and validation standards as other work. The retained test and failure evidence shows what was checked, on which source, and with what limits. Model-based functional checks are distinguished from the coding assistant’s contribution. Any claimed personal contribution or understanding remains Mohammad’s responsibility to confirm before upload.

## 8. Limitations and future work

The strongest current claim is a controlled local implementation with bounded functional and software-check evidence. It is not a completed independent sourcing study or a qualified university/GPU service. The programme remains 14 Done / 8 Remaining, including receiving-host, target model/infrastructure and independent academic evidence. Report and video permission does not close those technical gates.

Missing evidence includes the original Initial Implementation comments, observed current professor-Mac installation, target-host load and recovery, unfamiliar-source quality, independently reviewed labels and the complete Production campaign. Planned live correspondence, purchases, general negotiation and cross-case intelligence are not promoted by this submission. The separate Applied NLP protocol and diagnostic work remain outside this Production snapshot.

The approved Production design retains 40 R6 Scholar episodes: 12 development, eight validation and 20 held out. Twenty held-out cases across four approaches and three repeats produce 240 main observations; 80 first-repeat outputs require independent review. The runner exists, but this campaign and its independent results have not been completed. The formal study is not replaced by fixtures or CI results.

Future work should follow those gaps: resolve permitted resources and exact model routing; qualify the actual target application and recovery; freeze independent evaluation inputs and labels; run the approved comparisons with complete failures and costs; then assess usable sourcing outcomes and buyer effort. Extra roles, frameworks, model routes or learned specialization require measured justification and their own approved scope.

## 9. Individual contributions

Mohammad Abu Jafar is the project owner and submitting student. His recorded contributions comprise requirements, business priorities and bounded design, scope and publication decisions. Codex assisted source analysis, implementation/debugging, test execution, documentation, report drafting and artifact preparation. The accompanying declaration identifies this division and the use of AI-generated text.

The repository and dated evidence let the assessor inspect the implementation history. Mohammad remains responsible for reviewing the report and contribution declaration, checking the claims about his contribution, and explaining the relevant code, interfaces, dependencies, commercial controls and design decisions.

### Evidence and reproduction index

| Reference | Use in this report |
| --- | --- |
| [1] Adopted v0.12 proposal and Cover r3 export | Product/scope, architecture commitments and exact proposal targets. |
| [2] Published source 3d9bcb66 | Assessed code baseline and Linux exit-monitor repair; source and complete Git history are linked from repository-and-release.md. |
| [3] 9 December supporting evidence | 97 source/evidence pins, 139 code anchors, 40-row matrix, full local failure/recheck logs and source doctor. |
| [4] Hosted CI receipts | Runs 48536295273, 48538619358, 48553577772, 48566716653, 48569988981 and 48576628391; exact outcomes, source identities and artifact hashes in hosted-ci.json. |
| [5] Native DEP-07 and RES-02 receipts | Dated bounded Linux OCR and role-contract checks; full master items remain open. |
| [6] Master ledger / native Handoff | 8 December RES-02 local-binding edition; SHA256 7478d2e5…5c40; 14 Done / 8 Remaining. |
| [7] Assignment #3 at 496d1691 | Historical Initial Implementation reference, preserved without relabelling. |
| [8] Linux collection monitor repair | Exact source hashes, retained baseline failures, boundary/fixture checks and explicitly labelled timing-stress evidence. |

The supporting archive contains the editable report, as-built figure, traceability matrix, proposal-target table, setup/recovery guide, requirement brief, test evidence and disclosure records. Source code and its complete history are provided through the repository link. Exact PDF and archive hashes are recorded in the accompanying export and package receipts.

The artifact table in the supplied brief specifies 6–8 main pages, while later text says 10–15. This report uses eight main pages with detailed evidence supplied separately. Mohammad confirmed that the LMS remains available on 10 December. The actual upload, the submitted files and any final personal declaration are controlled by the student.

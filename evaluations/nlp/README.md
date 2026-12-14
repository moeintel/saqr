# Applied NLP evaluation tools

`protocol.json` defines the R6 Scholar study in Abu Dhabi. Permitted source files, independent review and the exact served K2 revision remain pending. The study has yet to produce a formal result.

## Retrieval comparison

Initialize a private R6 intake with `evaluations/research/benchmark.py init --workspace /private/r6-nlp`. Then use `benchmark_compare.py` with the four-way-calibration-v2 custody rules, exact candidate passages, @8 denominators and lexical controls. The frozen case and index must match the declared Research Robotics, Abu Dhabi, English scope, with the index purchase set to `R6 Scholar robot arms`. The MiniLM encoder is distinct from the larger MiniLM reranker. No promotion or runtime scope change follows from a report.

## Implementation binding candidate · 8 December 2026

The bounded successor adds the active `backend/src/saqr/contracts/agent_roles.json` bytes to both the condition-study implementation digest and the native retrieval evaluator's digest, which the four-way comparison also uses. Python, migration and dependency/project-lock coverage remains. A missing role contract raises an error; a changed contract changes the identity and invalidates earlier freezes/calibrations. Preserve old captures, reports and freezes. Any fresh development capture, calibration or held-out study still needs its own academic, source, custody, served-revision and finite-execution authority. This source candidate is not a complete research admission seal or an independent result.

## Condition comparison

`condition_study.py` accepts an injected existing accounted Model Service for explicitly authorized finite capture; it constructs no live provider and opens no runtime database. The caller must admit a real native case, source permissions and the actual served model revision/attestation. CLI actions are offline only:

```bash
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.condition_study check --inputs /private/study/inputs.json
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.condition_study review --inputs /private/study/inputs.json --capture /private/study/capture.json --gold /private/study/gold.json --output /private/study/review.json
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.condition_study score --inputs /private/study/inputs.json --capture /private/study/capture.json --gold /private/study/gold.json --review /private/study/judged.json --freeze /private/study/freeze.json --output /private/study/score.json
```

Use new private paths outside Git; writes refuse overwrite. `capture(data, service, repository, ...)` requires `native_case_id`, `model_identity` (model_id/model_version), `model_revision_attestation`, `split`, output, original seconds and exactly two calls per selected case. Inputs use `nlp-condition-inputs-v1`, 1..200 grouped case prefixes, 1..30 complete pages per case, at most 150000 UTF-8 bytes, declared origin/permission/model allowlist and dev/test split. No silent truncation or explicit-table rows enter the prose comparison.

Both arms use the same optional-citation projection of the native offer schema, 16000 output tokens, low effort, equal fixed per-call time (at most 60 seconds) and identical source pages. Only the evidence instruction differs. The original total deadline also governs publication. Failures/late/model changes stop remaining work; dispatched/uncertain accounting and unstarted rows remain inspectable. No resume, hidden retry or automatic provider call exists.

Gold uses `nlp-condition-gold-v1`, dataset_digest, guide_digest, and a cases map containing an explicit list for every case, including empty lists. Each unit has id, affected_term and a native OfferCondition with an exact page excerpt. A test freeze (`nlp-condition-freeze-v1`) binds dataset_digest, implementation_digest, model_identity, model_revision_attestation, guide_digest, gold_digest, dev_report_digest, custodian and minimum_test_families. Human custody and permissions are retained declarations, never certified by code.

A shuffled anonymous review pack withholds arm labels. The custodian retains the key; reviewers record every candidate’s index, gold_id or null, reason, false_critical_claim and citation_correct; also judge authority_violation across each complete retained offer. Retain independent original judgments before adjudication. Citation style can partially unblind treatment. Family scoring sums TP/FP/FN within each family, averages positive-gold F1 equally, and bootstraps paired family differences. Zero-gold assertions, failures, unjudged candidates, stale identities, missing grounded support and additional false critical claims block acceptance. The adopted gain gate is 0.05 with a positive paired 95% lower bound; reports never promote anything.

## Historical fixture runner

`run.py` and `results/development_results.json` remain unchanged authored regex/token/concept-proxy engineering evidence:

```bash
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py
```

The historical command above overwrites the published `results/development_results.json`; it has no output-path flag. Do not run it in this checkout as a routine documentation check. Use the repository test suite, or rerun a separately isolated copy with its fixture data while preserving the original result.

They do not execute the actual MiniLM/TinyBERT/K2 study. Do not report those results as independent sourcing quality. See the assessment data card for exact annotation and scope limits.

## Separate AI-reviewed diagnostic pilot

[diagnostic_pilot_protocol.json](diagnostic_pilot_protocol.json) defines a limited comparison on two existing public repository fixtures. It proposes one local CPU pass of BM25, hybrid and hybrid plus each pinned reranker on 10 documents/10 queries, followed by the two existing rule functions on five quotation examples. The pilot driver must reuse manifest-verified LocalEncoder/LocalReranker and existing BM25/RRF/rule functions, deny networking, retain every result/failure, enforce an original 600-second deadline and write only new private outputs outside Git. Proposed bounds are at most 20 encoded texts and 200 scored pairs, with zero provider API calls/downloads. No pilot runner or completed run is established by this protocol adoption.

AI review is explicitly unblinded and non-independent; original author-created labels stay primary. It is not admitted as the formal study's human review, and `condition_study.py`, native benchmark evaluators and their independent-quality gates must remain unchanged. A separately reviewed implementation and finite run receipt are required. Do not execute the historical overwriting `run.py` entry point; call its pure functions when implementing the pilot.

### Diagnostic driver and source-linked AI audit

`diagnostic_pilot.py` is a separate offline driver; it does not change the formal R6 evaluators. First prepare a new private audit template, without loading a model:

```bash
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.diagnostic_pilot prepare-review --output-dir /absolute/private/anlp-review-new
```

The template contains every query/document pair (100) and every field prediction across the two quotation rules (40). The quotation predictions come from the preserved historical result only to prepare the audit; fresh execution must reproduce them exactly. Complete every decision with an exact source quotation and reason. Record the exact review prompt and response, actual AI identity/date, unavailable reviewer revision when applicable, shared roles, known exposure and the supplied disclosure. Keep `independent_human_review` and `blinded` false. Original author labels remain primary. This first driver records disputes but scores only those original labels; a secondary alternative-label analysis needs a separately reviewed extension. Code checks completeness and source bindings, not semantic truth or independence.

After exact source/audit review and a separate finite run approval, use two existing model-parent directories (not individual model folders):

```bash
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.diagnostic_pilot run --review /absolute/private/anlp-review-new/review.json --output-dir /absolute/private/anlp-run-new --embedding-root /absolute/local/encoder-parent --reranker-root /absolute/local/reranker-parent --seconds 600
```

The spawned child denies networking and uses only manifest-verified local wrappers. The parent enforces the original wall-clock deadline. Every dispatch/result/failure is journalled. Missing/late models or changed source/review identity never become lexical success; incomplete work retains 40 explicit ranking states and 10 quotation-output states, with all aggregate comparison headlines withheld. Outputs refuse existing directories and remain private outside all Git checkouts. Completed results are staged privately and deadline-checked before atomic publication. Adding this Python source changes the existing complete-source study digest; preserve old captures/calibrations and do not rewrite their identities or reopen them. No run follows from source installation.

## Completed diagnostic receipt · recovered 14 December 2026

The separate diagnostic already completed on 10 December. [Results, all cases, review and reproduction](results/diagnostic-pilot-2026-12-10/README.md) are bound to assessed commit `e8246ef005244aa53c71869aec85ac23cbd1661e`. Its original allowance is closed; do not rerun it because dated preparation notes say pending. Verify stored hashes and recompute metrics without loading models. Top-three document recovery is 6/10, 8/10, 10/10 and 9/10 for BM25, hybrid, TinyBERT and MiniLM respectively. This completed synthetic diagnostic does not complete the formal R6 study described above or widen native permissions.

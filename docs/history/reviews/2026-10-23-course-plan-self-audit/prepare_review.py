"""Prepare a separate self-audit and exact course-proposal alignment for review."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
from html import escape, unescape
import hashlib
import json
import re
import difflib
import datetime

D = Path(__file__).resolve().parent
R = D.parents[2]
J = lambda p: json.loads((R / p).read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
put = lambda p, v: p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n")
MASTER = "docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md"
MAP = "docs/reviews/2026-10-22-combined-course-plan/combined-map.json"
OLD_PLAN = "docs/reviews/2026-10-23-course-implementation-plan/plan.json"
OLD_SOURCE = "web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json"
NEW_SOURCE = "web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json"
REVIEW = str(D.relative_to(R))
rows = J(MAP)["rows"]
assert len(rows) == 98
old_plan = J(OLD_PLAN)
old_proposal = J(OLD_SOURCE)
plan = deepcopy(old_plan)
proposal = deepcopy(old_proposal)
inspected = {
    MASTER, MAP, OLD_PLAN, OLD_SOURCE, "AGENTS.md", "docs/REPOSITORY_AUTHORITY.md",
    "docs/reviews/2026-10-23-master-course-adoption/decision-reconciliation.json",
    "docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json",
    "docs/governance/implementation/draft-records-2026-10-23/FINAL_SCOPE_AUDIT.json",
    "docs/governance/reference-v2.6/SOURCE_LOCK.json",
    "docs/assessments/ai_in_production/proposal-draft.md",
    "docs/assessments/ai_in_production/requirements-checklist.md",
    "docs/assessments/ai_in_production/methods-and-results.md",
    "web/src/ai-project/sourcing-production-data.js",
    "web/src/ai-project/project-workspace.js",
    "web/src/ai-project/project-data.js",
    "web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md",
    "backend/src/saqr/language/extraction/requirements.py",
    "backend/src/saqr/language/extraction/commercial.py",
    "backend/src/saqr/workflows/agent_documents.py",
    "backend/src/saqr/workflows/case_flow.py",
    "backend/src/saqr/agents/outreach_negotiation.py",
    "backend/src/saqr/agents/commercial_analysis.py",
    "backend/src/saqr/agents/commercial_comparison.py",
    "backend/src/saqr/context/controller.py",
    "backend/src/saqr/context/builder.py",
    "backend/src/saqr/context/interventions.py",
    "evaluations/nlp/run.py", "evaluations/acc/variants.json",
    "web/tests/course-tab-revision.test.js",
    "web/tests/project-consolidation.test.js",
    "web/tests/master-v2.6-adoption.test.js",
}
for phase in plan["phases"]:
    inspected.update(phase["candidateFiles"])
inspected = {p for p in inspected if (R / p).is_file()}
for path in inspected:
    dest = D / "baseline" / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        assert dest.read_bytes() == (R / path).read_bytes(), ("Baseline changed", path)
    else:
        dest.write_bytes((R / path).read_bytes())
put(D / "SOURCE_SNAPSHOT.json", {p: sha(R / p) for p in sorted(inspected)})

# The table is an editorial map, not 98 independent runtime approvals.
nlp = {
    "N01.01": ["F0"], "N01.02": ["N02", "B04"],
    "N02.01": ["N01", "N02"], "N02.02": ["V02"],
    "N02.04": ["N01", "N02"], "N02.05": ["V02"],
    "N03.01": ["N01"], "N04.02": ["N01"], "N05.02": ["N01"],
    "N05.03": ["N01"], "N07.01": ["V02"], "N07.02": ["V02"],
    "N07.03": ["V02"], "N07.04": ["F0", "V02"],
    "N07.05": ["N02", "V02"], "N08.01": ["N01"],
    "N09.01": ["N02", "B05"], "N09.02": ["N02"],
    "N09.03": ["N02", "F0"], "N10.01": ["F0", "B05"],
    "N10.03": ["V02"], "N11.01": ["F0", "N02"],
    "N11.02": ["F0", "V02"], "N12.01": ["N02"],
    "N12.02": ["N02"], "N14.02": ["B04", "B05", "G01"],
}
production = {
    "01.03": ["B01"], "02.05": ["B04"], "02.07": ["B01"],
    "03.05": ["V02"], "04.01": ["B04", "G01"],
    "04.06": ["B03", "B04", "B05"], "05.05": ["B02"],
    "06.05": ["B01", "G01"], "07.01": ["B01", "B02"],
    "07.03": ["B02"], "07.04": ["B03"], "08.02": ["B03"],
    "08.04": ["B04"], "08.09": ["F0", "B03", "B05"],
    "08.13": ["B02", "B05"], "09.04": ["B04"],
    "10.02": ["B03"], "10.03": ["B04"], "10.05": ["B04"],
    "11.01": ["B01"], "11.03": ["B01"], "11.05": ["B01", "B02"],
    "12.01": ["B04"], "12.03": ["F0"],
}
gpu = {"N06.02", "N13.01", "02.01", "03.02", "03.06", "05.01", "05.02", "06.02", "08.03", "11.02"}
later_mail = {"N10.02", "12.04"}
stale = {"N01.01", "N04.02", "N07.03", "N07.04", "N08.01", "N10.01", "N11.01", "N11.02", "N14.02", "06.05", "08.09"}
trace = []
for row in rows:
    rid = row["id"]
    f = row.get("fields", {})
    label = f.get("choice", row.get("choice"))
    tracks = []
    reason = ""
    if label == "Later":
        treatment = "deferred"
        reason = "Retain the mapped deferral; this plan adds no implementation."
    elif rid in later_mail:
        treatment = "later_product_stage"
        tracks = ["F0"]
        reason = "Current tool/authority contracts stay in acceptance tests. Live Outlook monitoring, reply handling, negotiation and final notices remain after quotation readiness under Master §§1,6,13."
    elif rid == "03.04":
        treatment = "deferred_extra_experiment"
        reason = "Master §6 explicitly defers a new prefix-caching experiment under the saved Later choice. An assigned class lab does not activate a product feature or add a new experiment."
    elif rid in gpu:
        treatment = "class_experiment"
        tracks = ["G01"]
        reason = "Bounded class work under Master §6; actual hardware, engine, inputs and run allowance remain gates."
    elif label == "Try in class":
        treatment = "assigned_class_only"
        reason = "Complete the assigned lab separately on permitted examples. No product adoption, extra study run or production service is inferred."
    else:
        treatment = "current_implementation_or_validation"
        tracks = (nlp if row.get("course") == "nlp" else production).get(rid, [])
        assert tracks, ("Unmapped active row", rid)
        reason = "Apply the existing Master commitments through these bounded packages; test existing behavior before proposing a repair."
    trace.append({
        "id": rid, "course": row["course"], "title": f.get("course-title", row.get("title")),
        "mappedChoice": label, "treatment": treatment, "workstreams": tracks,
        "mappedAction": f.get("action", row.get("action")),
        "mappedOmission": f.get("leave", row.get("leave")),
        "reason": reason,
        "statusCorrection": ("The completed 23 October Saved-only trial passed 26/26 material support items with a Partial outcome. Earlier review-blocked wording is historical; independent quality and full-case acceptance remain open." if rid in stale else ""),
        "anchor": row.get("anchor", "point-" + rid.lower().replace(".", "-")),
    })
put(D / "traceability-98.json", trace)

findings = [
    ["A01", "High", "Full-plan coverage was overstated", "The old verifier checks 24 selections from the older Production controls, not all 98 mapped rows.", "Retain those selections separately and trace all 47 NLP plus 51 Production rows with an explicit disposition."],
    ["A02", "High", "NLP implementation and evaluation were under-specified", "The plan has no explicit NLP output/extraction package or independent corpus/annotation package.", "Add N01 and N02 with existing-code boundaries, deliverables and tests. Keep the two course assessments separate."],
    ["A03", "High", "Historical failures were treated as current repair work", "Several table rows retain pre-completion research-review failures. The completed audit records 26/26 reviewed statements and a Partial outcome.", "Use the current audit in the plan. Preserve the table and locked proposal; no duplicate protocol repair or new model call."],
    ["A04", "High", "The archived course draft lags the Master", "The separate eleven-section text retains a 20 GB host hypothesis, optional GPU wording and no explicit shared-admission/readiness requirement.", "Prepare an aligned eleven-section companion using the exact v2.6 candidate, planned GPU comparison and current operating requirements."],
    ["A05", "High", "A mapping label could be mistaken for execution authority", "The table contains 52 editorial Use labels, 27 Later and 19 Try in class; these are not the older 21 personal Use selections or blanket code approval.", "Master and direct human clarifications take precedence. Record class-only, later-mail and prefix-caching exceptions explicitly."],
    ["A06", "High", "Experiments are declared more concretely than implemented", "ACC contains a four-arm declaration; no executable four-arm runner is present. The NLP runner is a small development-fixture baseline.", "Implement only missing adapters, real-data evaluation contracts and finite runners; keep fixture and real results distinct."],
    ["A07", "Medium", "Implementation readiness needs unresolved operating values", "Numeric buyer/team limits, team identity, drain deadline, actual host, reviewer/data permissions and GPU setup are not settled.", "Keep D1–D6 as gates at the relevant slice. A concrete package is not yet an executable production configuration."],
    ["A08", "Medium", "Some fixes were stated before demonstrating a defect", "Existing source-linked commercial extraction and deterministic controls already cover substantial behavior.", "Write targeted acceptance cases first. Change only failed behavior; preserve source versions, unknowns, exact decimals and buyer authority."],
    ["A09", "Medium", "The initial milestone and later product stages were easy to conflate", "The full map includes planned live Outlook work and broader product aims.", "Keep the first release at quotation readiness and a buyer decision package, with sandbox/replayed correspondence. Live mail/final notices remain later."],
    ["A10", "Medium", "Targets and resource ceilings could be read as measured feasibility", "The 60-second model target, declared host, USD 400 ceiling and draft effort ranges have not passed target-host and main-study gates.", "Retain targets and all failure costs. Re-estimate after baseline; no dates, spend or performance result is inferred."],
]
put(D / "audit.json", {
    "status": "audit_complete_corrections_prepared_for_review",
    "recorded": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "master": MASTER, "masterSha256": sha(R / MASTER),
    "findings": [dict(zip(["id", "severity", "finding", "evidence", "correction"], x)) for x in findings],
    "rowCounts": dict(Counter(r["course"] for r in rows)),
    "mappedLabels": dict(Counter(t["mappedChoice"] for t in trace)),
    "dispositions": dict(Counter(t["treatment"] for t in trace)),
    "masterConclusion": "Master v2.6 already provides the governing scope and targets. The implementation plan and course-specific projection need concrete reconciliation; no locked-Master revision is proposed.",
})

plan["status"] = "Audited full implementation plan for both courses; separate review artifact"
plan["supersedesForPlanning"] = OLD_PLAN
plan["counts"].update({"mappedNLP": 47, "mappedProduction": 51, "mappedRows": 98, "workstreams": 10, "boundedSlices": 30})
plan["traceabilitySource"] = "traceability-98.json"
plan["coverageAuthority"] = "The 98-row editorial map is fully traced. Its labels do not replace personal saved choices or authorize new features. Master v2.6 and explicit user clarifications govern."
plan["newNLPWork"] = [
    {
        "id": "N01", "title": "Complete and test source-linked language outputs",
        "result": "Brief, offer and saved-message interpretations plus concise buyer summaries retain exact source support and current versions.",
        "effort": "Re-estimate after the language acceptance inventory; no fixed completion date",
        "slices": [
            ["N01.1", "Freeze feature contracts and failure cases", "Inventory the actual brief-intake and commercial extraction paths, their native schemas and current tests. Define labelled cases for units, dates, negatives, exclusions, long documents, changed terms, missing information and hostile source text. Deliver an input/output/owner/source-reference matrix; do not replace working extractors or add a second pipeline."],
            ["N01.2", "Repair only demonstrated extraction and interpretation gaps", "Run those cases through existing Model Service and deterministic contracts on permitted development inputs. Correct failed preservation, source-location, field or revision behavior only. Saved/replayed reply interpretation is an NLP feature; it does not activate inbox monitoring or sending. Code retains decimal calculations and pass/fail/unknown authority."],
            ["N01.3", "Complete current-source buyer summaries", "Prepare brief summaries from current permitted offers/messages with exact supporting references, unresolved terms and revision identity. Show summaries as interpretations, retain originals, and invalidate/recompute after relevant source, requirement or permission changes. Test omitted conditions, invented facts, contradictory revisions and revoked access before a bounded UI integration."],
        ],
        "exitGate": [
            "Every material extracted fact or summary statement has an exact permitted source reference or an explicit unknown; missing terms are not invented.",
            "Revision, negation, quantity/unit/date and exclusion cases pass; changed inputs invalidate dependent output and no calculation or buyer authority moves into model text.",
            "Report independent field/condition precision/recall, material-support errors and correct holds under N02; engineering tests alone are not NLP quality evidence.",
        ],
        "hardDependencies": ["F0", "N02.1"], "decisions": ["D5"],
        "candidateFiles": [
            "backend/src/saqr/workflows/case_flow.py", "backend/src/saqr/workflows/agent_documents.py",
            "backend/src/saqr/language/extraction/requirements.py", "backend/src/saqr/language/extraction/commercial.py",
            "backend/src/saqr/contracts/commercial.py", "backend/src/saqr/agents/outreach_negotiation.py",
            "backend/src/saqr/agents/commercial_comparison.py",
        ],
        "verification": [
            "Use the current native brief path as well as the transparent regex development baseline; do not mistake the latter for the whole application.",
            "Test source offsets/page references, missing currency/charges, conflicting/revised terms, long-document tails and hostile instructions.",
            "Exercise changed requirements, revoked source rights and concurrent offer updates before publication.",
        ],
        "requiredSynchronization": ["Affected language contracts/tests, existing buyer views/contextual help, implementation status and separate NLP evaluation record; preserve the separate Applied NLP proposal body."],
        "masterReferences": ["§§4,7,12", "Technical note B"],
    },
    {
        "id": "N02", "title": "Build independent language data and evaluation",
        "result": "A permitted grouped corpus, annotation guide and executable independent language comparisons.",
        "effort": "Preparation sized after permitted data and reviewer availability; annotation effort recorded separately",
        "slices": [
            ["N02.1", "Define data, labels and custody", "Inventory permitted briefs, evidence, offers and saved replies. Define fields, exact evidence spans, mandatory conditions, unsupported claims, contradictions and correct unknowns. Group case/supplier/revision families, record licences/permissions and keep hidden answers outside evaluated contexts. Pilot the guide with independently retained judgments; record disagreement before adjudication."],
            ["N02.2", "Extend the fixture evaluator to declared real comparisons", "Keep the existing authored fixture results as engineering history. Add explicit permitted dataset manifests, grouped partitions, adapter identities and finite runs for lexical versus semantic/hybrid retrieval, direct versus evidence-constrained extraction, and prompted relation/condition interpretation. Do not turn the imported supplier directory into trusted ground truth."],
            ["N02.3", "Report independent task and buyer-facing errors", "Freeze metrics and allowed comparisons before test execution. Report condition/field precision and recall, unsupported conclusions, omissions, contradictions, revision errors and correct abstentions, plus reviewer agreement and uncertainty. Keep separate NLP and Production scorecards; reuse cases only with faculty/data-owner conditions and no extra main-study episodes."],
        ],
        "exitGate": [
            "Every evaluated input and label has permission/provenance, grouped split identity and a retained original independent judgment.",
            "The existing fixture comparison cannot be presented as the real encoder/scorer or real sourcing benefit; actual production adapters and candidate/passages are identified.",
            "Unjudged results stay unknown; test data never tunes prompts, model choice, retrieval thresholds or ACC.",
        ],
        "hardDependencies": ["F0"], "decisions": ["D5"],
        "candidateFiles": ["evaluations/nlp/run.py", "evaluations/nlp/README.md", "evaluations/research/hybrid_search.py", "evaluations/research/reranking.py", "backend/src/saqr/evidence/academic.py"],
        "verification": ["Grouped split/leakage checks, manifest drift rejection, independent scoring/reviewer custody and finite restart accounting.", "Paraphrase, writing-style, missing-evidence and hostile-document checks use fixed buyer criteria; no universal fairness/security claim."],
        "requiredSynchronization": ["Dataset/annotation/evaluation manifests, result provenance and separate course scorecards; no live mailbox, hosted labelling service or training pipeline."],
        "masterReferences": ["§§9,12", "Technical notes D,E"],
    },
]
plan["phases"] = [plan["phases"][0], *plan.pop("newNLPWork"), *plan["phases"][1:]]
phase_by_id = {p["id"]: p for p in plan["phases"]}
phase_by_id["B01"]["slices"][2][2] += " Any forecast or alert uses a reviewed remaining allowance and observed workload; unknown host/source prices remain unknown. Add no automatic cloud shutdown or new Cost agent."
phase_by_id["V02"]["slices"][2][2] += " Separately declared development comparisons may test permitted prior-case knowledge reuse; neither benchmark results nor stored cases authorize training or cross-case access."
phase_by_id["B05"]["hardDependencies"] = ["F0"]
plan["parallelPreparation"].insert(0, ["After F0", "N02 data/annotation preparation and N01 acceptance-contract inventory can start alongside B01.1; independent labels/resources gate execution, not read-only preparation."])
plan["estimates"]["basis"] += " The previous core range excluded the newly explicit NLP work; it is not a total estimate for both courses. Re-estimate N01/N02 after their inventories and actual reviewer/data access."
plan["exclusions"].append("Assigned NLP/Production labs stay separate class work; the 98 editorial labels do not widen product scope. A new prefix-caching experiment remains deferred under Master §6.")
put(D / "audited-plan.json", plan)

changes = []
section = lambda n: next(x for x in proposal["sections"] if x["number"] == n)
def edit(n, cid, title, before, after):
    s = section(n)
    assert s["html"].count(before) == 1, (cid, before[:80])
    s["html"] = s["html"].replace(before, after)
    changes.append(dict(id=cid, section=n, title=title, before=before, after=after))

def append(n, cid, title, html):
    section(n)["html"] += "\n" + html
    changes.append(dict(id=cid, section=n, title=title, before="", after=html))

append(1, "P01", "Bind the course companion to the approved Master",
       '<p id="master-v26-course-alignment">This eleven-section course companion follows the approved <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md">Master v2.6</a>. The Master remains the intended main submission; faculty acceptance of its thirteen-section structure is pending. The first assessed endpoint is quotation readiness and a buyer decision package for event photography in Abu Dhabi, in English. Live Outlook correspondence and final notices remain later stages.</p>')
append(3, "P02", "Make selected Production work measurable",
       '<h3>Concrete Production deliverables</h3><ul><li>Join existing case/action/model/reservation records to explain queueing, source work, model work, external waiting and full outcome cost.</li><li>Complete atomic buyer/team/shared admission limits and test mixed short/long work through both API and workers.</li><li>Separate health from dependency readiness and rehearse bounded draining, restart and accounting-preserving recovery.</li><li>Retain a pinned release manifest, executable four-variant comparison and isolated restore/rollback evidence.</li><li>Run the separately bounded two-GPU class comparison in §6 before deciding whether its serving configuration belongs in the product.</li></ul><p>Existing code is reused. Missing behavior receives a bounded implementation diff; independent language comparisons remain the Applied NLP assessment described in §5.</p>')
edit(5, "P03", "Make GPU class work a planned track",
     "The initial architecture uses API-served inference; GPU serving optimization remains a separate resource-dependent choice.",
     "The current university IFM K2 API remains the local reference. The planned two-GPU class comparison in §6 tests serving, batching and memory handling before any product-hosting decision; its actual setup and allowance must be confirmed.")
append(5, "P04", "Keep independent NLP work explicit",
       '<p id="independent-nlp-boundary"><strong>Concurrent Applied NLP work:</strong> use permitted fixed documents/replayed messages to compare lexical versus semantic/hybrid retrieval, direct versus evidence-constrained extraction and prompted relation/condition interpretation. Prepare independent source-span/condition labels, grouped splits and error analysis. Existing brief/offer extraction and proposed current-source buyer summaries remain inside the five roles; deterministic code keeps arithmetic, mandatory gates and authority. Live Outlook transport, new training and an additional agent framework are not needed for these comparisons.</p>')
edit(6, "P05", "Synchronize the exact host candidate",
     '<p><strong>Capacity hypothesis:</strong> begin target-host sizing at 2 vCPU, 4 GB RAM and 20 GB persistent storage, then validate against measured resource use and retained-document growth. This is a proposed rehearsal size, not measured capacity or a selected hosting purchase. A polling worker and SQLite queue are the initial design; scaling changes follow observed queueing and contention.</p>',
     '<p><strong>Target-host candidate:</strong> retain Master v2.6’s DigitalOcean Basic Regular Linux Droplet candidate with 2 vCPU, 4 GiB RAM, 80 GiB SSD and daily disk backups. The current university IFM K2 API is the local reference; the earlier managed A10G endpoint remains an unvalidated alternative. No hosting purchase is made by this proposal. Validate CPU/RAM, storage growth, model compatibility, authentication/TLS, full cost and recovery before target acceptance. SQLite polling and same-host storage remain the starting design.</p>')
append(6, "P06", "Define shared admission and readiness",
       '<h3>Before shared use</h3><p>Retain per-case budgets and the durable queue. Define real buyer/team identity, accounting period, maximum pending jobs, active requests and spend/work-unit limits for each buyer/team and the shared service. Claim capacity and reservations atomically across API and workers; begin with oldest eligible due work within those limits and test two permitted users with short and long jobs. Membership, numeric limits and the fairness bound are release inputs, not inferred from directory labels.</p><p>Before model dispatch, verify case storage, configuration, execution ownership, accounting and the required model connection. Distinguish process health, configured dependencies, observed connectivity and unknown readiness. Health polling creates no model calls. During update/shutdown, close new dispatch across applicable processes, preserve queued work, bound waiting and retain uncertain in-flight usage. Recovery requires actual previous-owner exit; a local Stop does not prove remote cancellation.</p>')
append(6, "P07", "Specify the bounded two-GPU comparison",
       '<h3>Planned two-GPU class comparison</h3><p>Confirm both GPU models/VRAM, interconnect, model revision/licence, supported engine, permitted data, schedule and finite run/time/cost allowance with Manzoor. Connect one supported model through Model Service and keep the current API reference.</p><div class="table-wrap"><table><thead><tr><th>Comparison</th><th>Measure</th></tr></thead><tbody><tr><td>Serving baseline</td><td>Exact versions, document fit, source-linked answer checks, cold/warm startup and waits, useful completions and failures.</td></tr><tr><td>Continuous batching</td><td>Supported grouping settings on matched short/long requests; individual waits, answer quality, memory and useful throughput.</td></tr><tr><td>PagedAttention / working memory</td><td>Supported memory settings under long inputs and overlapping requests; preserve configurations that fail. Claim an isolated mechanism effect only when it can be independently varied.</td></tr><tr><td>Second GPU</td><td>Separate full copies if each fits, or a supported split when needed; record transfer overhead and changed configuration. Two GPUs do not imply a production fleet.</td></tr></tbody></table></div><p>Class runs remain outside the 240-run controller study. Product adoption requires useful results, accepted processing terms and a separate release decision. A new prefix-caching experiment and deeper transformer work remain deferred under the saved Later choices.</p>')
append(8, "P08", "Make run records and executable comparisons concrete",
       '<h3>Implementation and release evidence</h3><p>The existing Academic Registry freezes permission-controlled fixture manifests; its current job/result allowlist does not represent real load or the completed main study. Add a reviewed real/load contract only where needed. Bind source/image/schema/configuration/model/prompt/data/split identities, limits, actual owner and outcome to each run. Implement the missing finite four-arm evaluation runner around existing workflow/context controls, prove each arm differs as declared, retain known/uncertain usage through interruption and reject duplicate execution or manifest drift.</p><p>Reuse the same validated image and only required worker modes. Rehearse isolated restore with writers stopped and previous-source rollback on the patched runtime, keeping the upgraded database and all newer receipts. No second queue, accounting ledger, MLflow server or automated training pipeline is added.</p>')
edit(9, "P09", "Make timing provenance and unknowns explicit",
     '<p>Usage Analyst presents authorized usage totals and attempt details. Separate local/replay/live work and not-sent attempts; retain unknown consumption and avoid adding reasoning/cache subsets again to input/output totals. Report supplier waiting separately from processing time. TTFT requires a real streamed interface; current completion calls support end-to-end timing. Correct incomplete handling does not inflate usable-package completion.</p>',
     '<p>Extend Usage Analyst by joining existing model calls, research actions and reservations through native case/task/operation identities; add only missing future stage boundaries. Separate queueing, source handling, model/deterministic work and explicitly observed external waiting, without adding overlapping intervals twice. Retain local/replay/live/not-sent distinctions and unknown consumption. Historical backfilled timestamps do not prove observed durations. First delivered output needs actual stream timestamps; provider-internal prefill/decode stays unknown unless exposed. Correct incomplete outcomes remain separate from usable packages.</p>')
old_target = next(t for t in re.findall(r'<div class="table-wrap"><table>.*?</table></div>', section(9)["html"], re.S) if 'Measure / provisional rule' in t)
target_rows = [
    ["Quality", "≥80% usable packages; ≥90% critical-condition accuracy; ≥95% material support.", "Retain all attempted runs, failures, incomplete results and unknowns in the declared denominator."],
    ["Response", "p95 local read/status API ≤2 seconds; p95 completed model call ≤60 seconds.", "Report timeouts/invalid outputs/provider failures separately; measured current calls may miss this target."],
    ["Processing / goodput", "p95 case processing ≤20 minutes; ≥3 supported usable packages per processing hour.", "Include queue/source work and failed/incomplete work; exclude only observed external waiting."],
    ["Recovery / authority", "Classify interrupted work within 60 seconds; zero critical unauthorized/duplicate/cross-case effects in the finite acceptance suite.", "Actual owner proof and retained uncertain consumption; no universal exactly-once or security guarantee."],
    ["Health", "≥99% successful 30-second probes over a two-hour target rehearsal.", "Rehearsal evidence, not a production availability claim."],
    ["Buyer effort", "Explore 20% lower median paired active minutes on three development cases with two buyers.", "Outside the 240 runs, no extra episodes, and limited to observed quality/corrections."],
]
target_table = '<div class="table-wrap"><table><thead><tr><th>Area</th><th>Master v2.6 design target</th><th>Interpretation</th></tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + escape(c) + '</td>' for c in row) + '</tr>' for row in target_rows) + '</tbody></table></div>'
edit(9, "P10", "Use the exact approved targets",
     old_target, '<p>These are Master v2.6 development design targets, not measured results. Calibrate on development inputs before freezing the study. A missed target holds promotion or requires an explicit pre-test revision; targets are not silently relaxed after seeing test outcomes.</p>' + target_table)
append(9, "P11", "Preserve counts, reviewer custody and latest actual result",
       '<h3>Protocol and current evidence</h3><p>Keep 40 episodes split 12 development / 8 validation / 20 held out. Run 20 held-out cases × four variants × three repeats = 240. Independently second-score repeat one for every case/variant: 80 existing outputs. Preserve initial judgments, reviewer agreement and adjudication; held-out results cannot tune prompts, retrieval, ACC or variant selection. Separate NLP, retrieval, usability, class and diagnostic resources from the main study.</p><p><strong>Measured 23 October Saved-only result:</strong> the bounded functional trial passed complete/current text-support review for all 26 material statements, with no substantive correction needed. The outcome remained Partial: two public candidate proposals and two separately marked local leads. Five suitable suppliers, qualification, availability, handover, independent relevance gains and target deployment are not established. All earlier attempts and charges remain retained. <a href="/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json">Inspect the actual result</a>.</p>')
edit(11, "P12", "Synchronize host and reference inference in costs",
     "The proposed 2 vCPU / 4 GB / 20 GB size remains unmeasured.",
     "The Master’s 2 vCPU / 4 GiB / 80 GiB SSD candidate with daily backups remains unvalidated.")
edit(11, "P13", "Include class resources without assuming product hosting",
     "One validated API-served runtime model behind Model Service. K2 is the preferred candidate family to evaluate; endpoint/version, terms and suitability are not established by the preference. No multi-model routing is introduced.",
     "The current university IFM K2 API is the local reference behind Model Service. Moe reports free university/API quota; actual limits and duration remain recorded inputs. The planned two-GPU comparison separately measures supported serving, batching and memory settings. Its hardware, allowance and product suitability remain unvalidated.")
append(11, "P14", "Bound full-cost forecast and later stages",
       '<p>Retain the USD 400 non-labour ceiling and its USD 200 model / 100 source / 60 hosting-storage / 40 contingency allocation. Reconcile all earlier reported and uncertain consumption before forecasting remaining work; these figures are not a fresh balance or spending authority. Free API/class access is not zero infrastructure or operating effort. Record class startup, idle/occupied GPU time, storage, applicable energy/hosting charges and human effort; unknown prices remain unknown.</p><p>Before held-out execution, freeze a feasible forecast covering development, validation, all 240 runs, reviewer work, repairs/failures, sources and the target rehearsal. The old 110–155-hour technical estimate is retained history, not remaining effort; size implementation from the audited work packages and actual access. Initial delivery remains quotation readiness and a buyer decision package. Live Outlook operation and final notices retain their later release boundary.</p>')

# This is a proposed companion revision, not an activated source or locked Master edit.
proposal.update({
    "revision": "2026-10-23", "sourceReview": REVIEW + "/proposal.html",
    "status": "Course companion aligned to approved Master v2.6. Not submitted or faculty approved.",
    "exportStatus": "Editable text review only. Existing PDF/PPT exports remain their previous approved versions.",
    "alignedMaster": MASTER, "alignedMasterSha256": sha(R / MASTER),
    "predecessor": OLD_SOURCE, "predecessorSha256": sha(R / OLD_SOURCE),
})
def article(data):
    return '<article class="course-proposal"><header><p class="eyebrow">MAAI7501 / MANZOOR KHAN</p><h1>' + escape(data["assessmentTitle"]) + '</h1><p>' + escape(data["title"]) + '</p><p class="muted">' + escape(data["status"]) + '</p></header>' + ''.join('<section class="proposal-section" id="section-' + str(s["number"]) + '"><p class="eyebrow">SECTION ' + str(s["number"]).zfill(2) + '</p><h2>' + escape(s["title"]) + '</h2>' + s["html"] + '</section>' for s in data["sections"]) + '<section id="references"><h2>References and requirement provenance</h2>' + data["referencesHtml"] + '</section></article>'
proposal_article = article(proposal).replace('href="/src/ai-project/', 'href="/web/src/ai-project/')
proposal["sourceReviewArticleSha256"] = hashlib.sha256(proposal_article.encode()).hexdigest()
# Remove obsolete whole-page provenance; the preserved predecessor retains it.
proposal.pop("sourceReviewHtmlSha256", None)
put(D / "proposed-production.json", proposal)
put(D / "proposal-changes.json", changes)

def markdown_body(html):
    # Preserve source HTML tables; convert paragraph/list headings surgically.
    tables = []
    def keep_table(match):
        tables.append(match[0])
        return "\n\nTABLETOKEN" + str(len(tables)-1) + "ENDTOKEN\n\n"
    html = re.sub(r'<table\b.*?</table>', keep_table, html, flags=re.S)
    html = re.sub(r'<h([234])[^>]*>(.*?)</h\1>', lambda m: "\n\n" + "#" * int(m[1]) + " " + re.sub(r'<[^>]*>', '', m[2]) + "\n\n", html, flags=re.S)
    html = re.sub(r'<(strong|b)[^>]*>(.*?)</\1>', r'**\2**', html, flags=re.S)
    html = re.sub(r'<code[^>]*>(.*?)</code>', r'\1', html, flags=re.S)
    html = re.sub(r'<p[^>]*>(.*?)</p>', r'\n\n\1\n\n', html, flags=re.S)
    html = re.sub(r'<li[^>]*>(.*?)</li>', r'\n- \1', html, flags=re.S)
    html = re.sub(r'</?(?:ul|ol|div|section|details|summary)[^>]*>', '\n', html)
    html = re.sub(r'\n{3,}', '\n\n', html)
    html = unescape(html).strip()
    for i, table in enumerate(tables):
        html = html.replace("TABLETOKEN" + str(i) + "ENDTOKEN", table)
    return html

before_md = (R / "docs/assessments/ai_in_production/proposal-draft.md").read_text()
new_intro = "# " + proposal["assessmentTitle"] + "\n\nAligned to approved Master v2.6, 23 October 2026. This eleven-section course companion preserves the original structure; Master v2.6 remains the intended main submission, with faculty acceptance pending. The previous course revision is preserved. Existing exports remain dated history.\n\n"
new_md = new_intro
parts = re.split(r'(?m)^## Section (\d+) — ', before_md)
by_number = {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}
changed_sections = {c["section"] for c in changes}
for s in proposal["sections"]:
    n = s["number"]
    if n not in changed_sections:
        new_md += "## Section " + str(n) + " — " + by_number[n]
    else:
        new_md += "## Section " + str(n) + " — " + s["title"] + "\n\n" + markdown_body(s["html"]) + "\n\n"
# Preserve the old references/provenance tail if it is outside section 11.
tail = re.search(r'(?m)^## (?:References|Requirement provenance)[\s\S]*$', before_md)
if tail and not new_md.endswith(tail[0]):
    if tail[0] not in new_md:
        new_md += tail[0]

proposed_files = {
    NEW_SOURCE: json.dumps(proposal, ensure_ascii=False, indent=2) + "\n",
    "docs/assessments/ai_in_production/proposal-draft.md": new_md,
}
bundle = json.loads(re.search(r'window\.MAAI_PRODUCTION_PROPOSAL\s*=\s*(\{[\s\S]*\});?\s*$', (R / "web/src/ai-project/sourcing-production-data.js").read_text())[1].rstrip(";"))
bundle.update({k: deepcopy(v) for k, v in proposal.items()})
bundle.pop("sourceReviewHtmlSha256", None)
bundle["source"] = NEW_SOURCE.removeprefix("web/src/ai-project/")
bundle["sourceHash"] = hashlib.sha256(proposed_files[NEW_SOURCE].encode()).hexdigest()
proposed_files["web/src/ai-project/sourcing-production-data.js"] = "// Course companion aligned to Master v2.6; previous source retained byte-exact.\nwindow.MAAI_PRODUCTION_PROPOSAL = " + json.dumps(bundle, ensure_ascii=False, indent=2) + ";\n"
workspace = (R / "web/src/ai-project/project-workspace.js").read_text()
workspace = workspace.replace("Previous AI in Production draft · Archived", "AI in Production course companion · v2.6 alignment")
workspace = workspace.replace("Previous AI in Production draft · archived", "AI in Production course companion · v2.6 alignment")
workspace = workspace.replace("<strong>Historical course draft · archived 20 October 2026.</strong> Master v2.6 is now the intended main AI in Production submission.",
    '<strong>Course companion aligned to Master v2.6.</strong> Master v2.6 remains the intended main AI in Production submission. <a href="/docs/assessments/ai_in_production/archive/2026-10-19-course-draft/proposal-draft.md" target="_blank" rel="noopener">Read the preserved earlier course draft</a>.')
workspace = workspace.replace("AI in Production · revised course draft · 19 October 2026", "AI in Production · course companion · 23 October 2026")
proposed_files["web/src/ai-project/project-workspace.js"] = workspace
authority = (R / "docs/REPOSITORY_AUTHORITY.md").read_text()
authority = authority.replace("Course body text and prior export bytes are unchanged.", "The separate eleven-section Production course companion is aligned to v2.6; its previous revision and prior export bytes are preserved. The Applied NLP and supporting appendix bodies remain unchanged.")
proposed_files["docs/REPOSITORY_AUTHORITY.md"] = authority
checklist = """> **Course alignment · 23 October 2026:** Master v2.6 remains the intended main AI in Production submission. This checklist traces its thirteen sections to the eleven supplied course requirements and the aligned course companion. Faculty acceptance and submission remain pending.

# AI in Production requirements and acceptance evidence

| Official requirement | Master v2.6 | Course companion | Evidence or remaining gate |
|---|---|---|---|
| 1 Title and team | §§1,6 | §1 | Mohammad is proposed lead/operator; buyer, data owner and independent reviewer must accept their roles. |
| 2 Problem definition | §2 | §2 | Preserve documented competitor overlap; observe three development cases with two buyers before a buyer-benefit claim. |
| 3 Objectives and outcomes | §§3,9,13 | §3 | Concrete timing/cost, shared limits, readiness/drain, release/recovery and executable controller deliverables; design targets remain unmeasured. |
| 4 Users and use case | §§4,7 | §4 | Five roles, one case, direct entry, buyer authority, source-linked outputs; initial endpoint is quotation readiness/decision package. Live Outlook and final notices are later. |
| 5 AI approach | §§5,12 | §5 | One Model Service; deterministic gates/arithmetic. Independent NLP retrieval/extraction/condition tests remain a separate assessment. |
| 6 Deployment and governance | §6 | §6 | 2 vCPU/4 GiB/80 GiB candidate and IFM API reference; planned bounded two-GPU class track; actual host/terms/limits still gates. |
| 7 Architecture | §§5,7; notes A–C | §7 | Existing workflow, queue, budgets and native evidence. Atomic shared admission and readiness/drain are work to complete, not measured readiness. |
| 8 Lifecycle | §8; notes B,C | §8 | Pin versions and permissions; extend fixture-only run contracts only if needed; rehearse restore/rollback preserving newer data and usage. |
| 9 Monitoring/evaluation | §9; note D | §9 | 40 episodes (12/8/20), 240 main runs and 80 existing outputs second-scored. Missing executable four-arm runner, independent labels and target-host evidence remain explicit. |
| 10 Security/privacy | §10 | §10 | Current access before context/dispatch/publication; changed rights/mandates stop stale work. Team identity cannot come from directory labels. |
| 11 Cost/resources | §11 | §11 | Retain USD 400 ceiling (200/100/60/40), reconcile earlier/unknown use; class resources and full operating effort separate. No new spending authority. |

## Current engineering result

The completed 23 October Saved-only trial passed complete/current text-support review for 26/26 material statements. Its outcome remained Partial, with two public candidate proposals and two local leads. No handover, supplier qualification, independent retrieval benefit or production readiness follows. See [measured result](../../governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json).

## Preserved boundaries

The locked Master, both research questions/course separation and the ACC question, 98-row mapping, saved choices, percentages, widths, Applied NLP body and existing exports remain unchanged. Class/lab work does not add product features; new prefix-caching, training, extra roles and live Outlook remain outside the first milestone.

The supplied LMS schedule remains dated source material. Actual class dates, serving depth and faculty acceptance must be confirmed; this alignment invents no deadline or new assignment requirement.
"""
proposed_files["docs/assessments/ai_in_production/requirements-checklist.md"] = checklist

diffs = []
for path, content in proposed_files.items():
    dest = D / "proposed-files" / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content)
    before = (R / path).read_text() if (R / path).exists() else ""
    diffs.append("".join(difflib.unified_diff(before.splitlines(True), content.splitlines(True), fromfile="a/" + path, tofile="b/" + path)))
(D / "proposed-sync.diff").write_text("\n".join(diffs))
put(D / "scope.json", {
    "status": "exact_proposal_alignment_prepared_not_applied",
    "requiredActiveSync": list(proposed_files),
    "approvalTimeSync": [
        "Add exact approved successor records for changed active representations; preserve chronological governance records.",
        "Update active course-renderer/provenance tests to verify the new source and retained predecessor, without deleting historical assertions.",
        "Record approved scope and preserved source/export hashes; run web syntax/tests/build and focused documentation checks after application.",
    ],
    "preserved": [MASTER, MAP, OLD_SOURCE, "all 98 mapping rows and widths/preferences", "Applied NLP proposal body", "previous exports and assessment results", "backend/product runtime and configuration"],
    "optionalExcluded": ["PDF/PPT regeneration", "architecture redraw", "new navigation area", "Master revision", "runtime implementation", "model/GPU/data-acquisition runs", "faculty submission or messages"],
    "conceptualBefore": "A Production-heavy plan verifies 24 older selections; the archived eleven-section course text retains outdated operating assumptions.",
    "conceptualAfter": "An audited both-course plan traces all 98 rows; the eleven-section companion explicitly projects v2.6 into deliverables, exact targets, class work and remaining gates. Master stays the main submission.",
    "approvalRule": {"path": "AGENTS.md", "quote": "Preserve the previous version and wait for explicit approval of that bounded change."},
})
put(D / "protected-hashes.json", {p: sha(R / p) for p in [
    MASTER, MAP, OLD_SOURCE, "docs/governance/reference-v2.6/SOURCE_LOCK.json",
    "docs/reviews/2026-10-22-combined-course-plan/column-resize.js",
    "docs/reviews/2026-10-20-ai-hub-course-fit/decision-controls.js",
]})
(D / "proposal-article.html").write_text(proposal_article)
print(json.dumps({"rows": len(trace), "workstreams": len(plan["phases"]), "slices": sum(len(p["slices"]) for p in plan["phases"]), "findings": len(findings), "wordingChanges": len(changes), "proposedActiveFiles": len(proposed_files), "productWrites": 0}))

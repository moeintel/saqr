# Saqr backend

The 9 October integration repairs add migration `010_answers_and_qualification.sql` and the independent `POST /api/cases/{case_id}/qualify` action. Buyer answers reach current agent context without rewriting approved requirements. Qualification records become historical when their input fingerprint changes. Evidence reuse enforces source-case grants, supplier identity preserves Unicode and conflicting websites, and commercial checks reconcile the explicitly sourced tax basis. Command includes independent specialist records, and the central trace includes research model requests without charging them twice. Writing input is bounded at 48,000 UTF-8 bytes; operating session policy applies to new sign-ins and survives restart. See [the architecture](../docs/architecture.md) and the repair receipt under `docs/reviews/2026-10-09-integration-repairs/` for scope and verification.

FastAPI, durable SQLite state, deterministic commercial controls, recovery workflows, and the replaceable Model Service boundary for Saqr.


## Approved direct specialist and research experience — 9 October 2026

Current authority: `docs/reference/SAQR_MASTER_PROPOSAL_V1_4_2026-10-09.md` (locked v1.4). All five specialists share direct-use and coordinated-flow workspaces within one saved case. Existing appearance settings apply.

The Market Research loop persists one paid request per checkpoint, structured Model Service decisions, bounded search/read/map tools, source references, coverage, gaps and a case-lifetime usage ledger. Pause/resume and restart preserve spending; uncertain requests are retained without automatic repetition. A changed brief prevents a current handoff from earlier findings. An unconnected source reports that no search ran. This does not change research questions or establish live quality or production readiness.

For an explicitly authorized source pilot, configure `SAQR_SEARCH_PROVIDER=tavily`, `SAQR_SEARCH_API_KEY` and `SAQR_SEARCH_PILOT_APPROVED=true` in the server environment, then restart API and worker. Credentials alone leave the adapter disabled. Confirm permitted use, reporting terms, source quality and prices before release. AED cost limits require `SAQR_SEARCH_CREDIT_AED`, `SAQR_MODEL_INPUT_AED_PER_MILLION` and `SAQR_MODEL_OUTPUT_AED_PER_MILLION`; missing prices remain unknown. Do not put credentials in repository files or browser configuration. Live mailbox activation remains gated.

Market Research selects permitted prior-case evidence as dated leads, retains exact passages per candidate claim, saves targeted supplier questions for Outreach and accepts explicit answer-evidence links. The same case-level allowance, brief version and execution controls apply. Without search, saved records are labelled internal-only. See the locked v1.4 methods and focused research-method tests.

## Shared case budget and commercial ranking

Paid model work requires a confirmed case, a supported configured provider, known AED input/output prices and an atomic reservation against the case operating budget. Intake has no confirmed budget and retains its deterministic fallback. Research model/search work shares this ledger while keeping its separate request, time, unit and credit allowance. Explicit local replay and deterministic tools remain available without paid reservations. Unknown adapters and missing prices remain blocked.

Reservations survive restart. Known reported usage settles at the reserved price snapshot; missing usage or an interrupted request retains its full allowance. An overrun blocks further paid work. Buyers can reconcile held charges only using reviewed case billing evidence and a recorded note. Historical unpriced usage blocks paid work until the buyer records an evidence-backed aggregate AED opening balance; it is never silently reset. No provider credentials, prices or live integrations are activated by this change. Input reservations use UTF-8/schema size plus envelope overhead as a conservative token estimate; live provider pricing and limits still require validation.

Flat quotations remain saved but cannot become decision-ready until material terms are reviewed in a source-linked structured offer. Nonmandatory requirements need an explicit positive buyer weight and current source evidence. Binary target satisfaction scores 1 or 0; price utility is lowest comparable cost divided by the supplier cost (zero cost scores 1). Weighted contributions, source links and the price weight are visible in the comparison. Missing weights/evidence and mandatory failures cannot be overridden by preference scores.

The buyer may declare an undiscounted lifecycle horizon and annual/one-time cost components. Each supplier needs current evidence of the component amount, matching currency/period and explicit inclusion across the whole horizon. Included costs are not added twice. Missing components stay unknown. FX, cross-unit normalization and custom utility/discount models remain unimplemented; unlike currencies stay blocked.

Requirement edits retain explicit text/number/Boolean types, absolute numeric tolerances, optional same-case evidence references, buyer/source notes and validity dates in each immutable version. Expired requirements become unknown and need buyer review. Untyped historical requirements retain their existing rule semantics. Source references record the requirement basis and do not confer supplier qualification or authority.

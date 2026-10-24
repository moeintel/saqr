# Saqr backend

The 9 October integration repairs add migration `010_answers_and_qualification.sql` and the independent `POST /api/cases/{case_id}/qualify` action. Buyer answers reach current agent context without rewriting approved requirements. Qualification records become historical when their input fingerprint changes. Evidence reuse enforces source-case grants, supplier identity preserves Unicode and conflicting websites, and commercial checks reconcile the explicitly sourced tax basis. Command includes independent specialist records, and the central trace includes research model requests without charging them twice. Writing input is bounded at 48,000 UTF-8 bytes; operating session policy applies to new sign-ins and survives restart. See [the architecture](../docs/architecture.md) and the repair receipt under `docs/reviews/2026-10-09-integration-repairs/` for scope and verification.

FastAPI, durable SQLite state, deterministic commercial controls, recovery workflows, and the replaceable Model Service boundary for Saqr.


## Approved direct specialist and research experience — 9 October 2026

Current authority: `docs/reference/SAQR_MASTER_PROPOSAL_V1_3_2026-10-09.md` (locked v1.3). All five specialists share direct-use and coordinated-flow workspaces within one saved case. Existing appearance settings apply.

The Market Research loop persists one paid request per checkpoint, structured Model Service decisions, bounded search/read/map tools, source references, coverage, gaps and a case-lifetime usage ledger. Pause/resume and restart preserve spending; uncertain requests are retained without automatic repetition. A changed brief prevents a current handoff from earlier findings. An unconnected source reports that no search ran. This does not change research questions or establish live quality or production readiness.

For an explicitly authorized source pilot, configure `SAQR_SEARCH_PROVIDER=tavily`, `SAQR_SEARCH_API_KEY` and `SAQR_SEARCH_PILOT_APPROVED=true` in the server environment, then restart API and worker. Credentials alone leave the adapter disabled. Confirm permitted use, reporting terms, source quality and prices before release. AED cost limits require `SAQR_SEARCH_CREDIT_AED`, `SAQR_MODEL_INPUT_AED_PER_MILLION` and `SAQR_MODEL_OUTPUT_AED_PER_MILLION`; missing prices remain unknown. Do not put credentials in repository files or browser configuration. Live mailbox activation remains gated.

Market Research selects permitted prior-case evidence as dated leads, retains exact passages per candidate claim, saves targeted supplier questions for Outreach and accepts explicit answer-evidence links. The same case-level allowance, brief version and execution controls apply. Without search, saved records are labelled internal-only. See the locked v1.4 methods and focused research-method tests.

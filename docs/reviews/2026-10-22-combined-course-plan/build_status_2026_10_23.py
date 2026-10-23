"""23 October build-status copy. No product changes or personal adoption decisions.

Local component checks, incomplete native research, class plans and independent
quality are separate. Source cutoff: the audited post-recovery continuation on 23 October.
"""
from plain_copy import PLAIN

ROWS = {}
PREFIX = {
    'local': 'Works locally: ',
    'implemented': 'Implemented: ',
    'planned': 'Planned, not complete: ',
    'class': 'Class test pending: ',
    'later': 'Deferred: ',
}


def b(cid, state, now=None, gap=None, action=None):
    assert cid not in ROWS and state in PREFIX
    fields = {'now': PREFIX[state] + (now or PLAIN[cid]['now']),
              'gap': gap or PLAIN[cid]['gap']}
    if action is not None:
        fields['action'] = action
    ROWS[cid] = {'status': state, 'fields': fields}


# Applied NLP — all 47 original points remain separate.
b('N01.01', 'local', gap='Unproven: the full live five-agent journey and independent language quality. Research drafting has passed once, but complete current review remains blocked.')
b('N01.02', 'local')
b('N02.01', 'implemented')
b('N02.02', 'local')
b('N02.03', 'class', now='Saved messages and reviewed terms exist; no trained reply sorter or completed class comparison is recorded.')
b('N02.04', 'implemented', now='Structured brief/offer inputs, source links and basic extraction exist; a trained sequence-labelling model is not established.')
b('N02.05', 'local', now='The local meaning-search model and permission-separated search data ran in the approved local trial.', gap='Unproven: independent relevance gains, missed-condition rates and complete sourcing quality. Search execution alone is not that evidence.')
b('N02.06', 'later', now='Automatic supplier clustering is not built; search and structured supplier records already exist.')
b('N02.07', 'class', now='Local text preparation and search exist; no completed spaCy/Hugging Face preprocessing comparison is recorded.')
b('N03.01', 'implemented', now='Saqr uses a configured text model and trained local search models; it does not build or pre-train a transformer.')
b('N03.02', 'class', now='Instructions, structured responses and search exist; no trained Saqr reply-label or field-extraction result is recorded.')
b('N04.01', 'later', now='One replaceable text-model connection exists; multiple generation-model families are not implemented or justified.')
b('N04.02', 'implemented', now='Role instructions, local schema checks, quote-keyed drafts and bounded review/correction prompts exist.', gap='Unproven: reliable complete runs. Drafting and a previously rejected review batch passed, but a later review request timed out.')
b('N04.03', 'class', now='No completed small-model instruction-tuning result is recorded; the product still uses its configured trained model.')
b('N05.01', 'later', now='A translation workflow is not built; the current proposal and document study remain English-language.')
b('N05.02', 'planned', now='Source-linked reports and original documents exist; reliable buyer thread/offer summaries are not established.')
b('N05.03', 'planned', now='Structured responses and reviewed commercial inputs exist; automatic raw-reply interpretation and live Outlook operation are unfinished.')
b('N06.01', 'class', now='Provider generation settings and failures are recorded; no fair class comparison of decoding strategies is recorded.')
b('N06.02', 'class', now='The Model Service connection and local response checks exist; no validated two-GPU class server or vLLM result is recorded.')
b('N06.03', 'later', now='Speculative decoding is not integrated into Saqr; the existing text-model connection remains.')
b('N06.04', 'later', now='No diffusion-model replacement or new generation method has been added; Saqr uses its configured model.')
b('N07.01', 'local', now='BM25 word search and current source/access checks run; the local trial also has hybrid search enabled.')
b('N07.02', 'local', now='The local matching model, protected vector data and real-model comparison scripts exist; the older NLP runner still uses a proxy.')
b('N07.03', 'local', now='Word/meaning search and applied TinyBERT ran in the approved trial; permitted vector-build checks completed.', gap='Unproven: independent search gains and a complete reviewed sourcing report. A newer draft passed, but current review is incomplete.')
b('N07.04', 'implemented', now='Exact quotes, quotation keys and full-source review code exist. A real draft passed; 24 of 33 material review items settled.', gap='Unproven: complete current review and independent answer accuracy. Nine items and two full source scans remain unfinished after a review timeout.', action='Keep the quotation checks. Under separately approved bounds, finish full-source review and any correction/re-review; then judge support and omissions independently.')
b('N07.05', 'implemented')
b('N07.06', 'class', now='SQLite/FTS5 and local meaning search already run; no completed Elasticsearch/custom-corpus class result is recorded.')
b('N08.01', 'implemented', now='Input limits, exact passages and bounded full-source scan/review planning exist; current end-to-end review is incomplete.')
b('N08.02', 'class', now='No SSM/Mamba product connection or completed class result is recorded; saved cases are separate from a model’s internal memory.')
b('N09.01', 'implemented', gap='Unproven: independent real-case study results and full paid cost per useful case. Recorded failed trials are engineering evidence, not the formal study.')
b('N09.02', 'local', now='Source checks, provisional results, accepted draft steps and failed review/continuation receipts can be inspected.')
b('N09.03', 'local', now='Case/source permissions and private search run locally. The latest audit retained 616 owner reads and 616 other-principal denials; no private sources were sent.')
b('N10.01', 'implemented', now='Planning, checked actions, saved state and version checks exist. A native draft passed; the overall research case remains blocked.', gap='Unproven: complete research review and the live five-agent journey. Current review is 24/33; the next model request timed out.', action='Keep the existing workflow and recovery. Plan separately authorized complete validation, including changed requirements/evidence, without weakening the checks.')
b('N10.02', 'planned', now='Checked tools, buyer limits and sandbox outgoing-message controls work locally; the live Outlook loop is not complete.', gap='Planned: Outlook monitoring, replies, bounded negotiation and separately approved award/rejection notices. A complete live communication test is still missing.')
b('N10.03', 'local')
b('N11.01', 'implemented', gap='Unproven: complete current review, independent supplier truth and current availability. Model support review is not supplier confirmation.')
b('N11.02', 'implemented', now='Private/public search, bounded collection code and research screens exist. Hybrid/TinyBERT ran locally; the current report remains provisional.', gap='Unproven: complete review, independent coverage/quality and release readiness. Collection is currently stopped; saved-source execution does not prove fresh acquisition.')
b('N11.03', 'later', now='Cross-case free-text analytics is not built; Usage Analyst and structured case/offer records already exist.')
b('N12.01', 'planned', now='Annotation guidance, source-linked records and small constructed examples exist; a representative independently labelled final corpus is unfinished.', gap='Missing: permitted representative cases, case/supplier grouping and independently reviewed held-out labels.')
b('N12.02', 'planned', now='Reviewer guidance exists, and Moe is named to inspect the research trial. An independent NLP reviewer set is not established.', gap='Missing: independent reviewer confirmation, real-case labels, agreement results and recorded disagreement resolution.')
b('N12.03', 'later', now='No crowd-labelling service is connected; permission rules and a small-study reviewer plan exist.')
b('N12.04', 'class', now='Example labels and local evaluation files exist; no completed Label Studio/mock-reviewer class workflow is recorded.')
b('N13.01', 'class', now='Model/configuration records exist; the exact class GPUs and a supported one- or two-GPU model layout are not validated.')
b('N13.02', 'later', now='No Saqr K2 SFT/DPO or learned-ACC result exists; product model training remains later capstone work.')
b('N13.03', 'later', now='Text-document reading/extraction exists; a checked product image/audio/scan-reading extension is not established.')
b('N14.01', 'later', now='New model or serving techniques have no automatic place in Saqr; current evidence and operating limits remain the starting point.')
b('N14.02', 'planned', now='Code, fixture studies and real trial/failure records are available; a complete course/GPU demonstration is unfinished.', gap='Missing: independent final NLP results and the agreed two-GPU demonstration. Full current research review remains unproven.')

# AI in Production — all 51 unmatched original points remain separate.
b('01.03', 'local', now='Search/call duration, usage and failure stages are recorded. A native draft took 120.416 seconds; separate diagnostics measured streaming progress.', gap='Unproven: provider-internal reading/generation timing, reliable first-answer timing and the complete buyer wait. Current IFM research uses buffered replies.')
b('02.01', 'class')
b('02.05', 'implemented', now='Case orchestration and Model Service are separate; text generation is external. Accounting recovery passed, but complete research review did not.')
b('02.06', 'later')
b('02.07', 'local', now='Usage Analyst and receipts retain attempts, failures, uncertain charges and known not-sent work; these do not prove full operating cost.')
b('03.02', 'class')
b('03.04', 'class')
b('03.05', 'local')
b('03.06', 'class', now='Call/search timers and a streaming reader exist. Current IFM research waits for complete replies; the two-GPU load experiment has not run.')
b('04.01', 'implemented', now='Workflow, Model Service and recovery are separate components. Audited accounting recovery succeeded and preserved prior model/usage records.', gap='Unproven: target-host ownership, dependency/fleet recovery and a validated class inference runtime.')
b('04.02', 'later')
b('04.03', 'later')
b('04.04', 'later')
b('04.05', 'later')
b('04.06', 'implemented', now='Accounting recovery preserved all prior records; the subsequent model timeout stopped the research test without a hidden retry.', gap='Unproven: target-host recovery, busy-load resilience and model-copy failover. Local recovery is not that deployment evidence.', action='Keep the verified accounting recovery. Rehearse host outages, busy load and model-dependency failure before a shared pilot.')
b('05.01', 'class')
b('05.02', 'class')
b('05.03', 'later')
b('05.05', 'implemented')
b('05.06', 'later')
b('06.01', 'later')
b('06.02', 'class')
b('06.04', 'later')
b('06.05', 'implemented', now='Provider controls, CPU timings and diagnostics exist. Drafting and another review batch passed; the next review request timed out before response headers.', gap='Unproven: reliable full review, GPU resource profiles and a useful lower-precision configuration.')
b('07.01', 'implemented')
b('07.02', 'later')
b('07.03', 'local', now='Case budgets and time/action admission checks run locally. The latest not-sent action charged zero; all prior work remained counted.')
b('07.04', 'local')
b('07.05', 'later')
b('08.02', 'implemented', now='App-health/login checks and worker safeguards exist. A healthy app does not show that model accounting or research review is ready.')
b('08.03', 'class')
b('08.04', 'implemented', now='Versions and usage-preserving recovery procedures exist. Audited native accounting recovery succeeded without changing old usage records.')
b('08.09', 'implemented', now='Buffered requests, local schema/quotation checks and failure accounting exist. A draft and four review batches passed; a later request timed out.', gap='Unproven: complete current review and target-host/load resilience. Review stopped at 24/33 items after the 60-second request timeout.', action='Keep strict checks and failure records. Diagnose review timeouts, then complete separately approved review and target-host/load checks.')
b('08.11', 'later')
b('08.12', 'later')
b('08.13', 'implemented')
b('09.01', 'later', now='One generation model is configured behind Model Service; automatic choice between generation models is not implemented.')
b('09.02', 'later')
b('09.03', 'later')
b('09.04', 'planned', now='Local deployment/rollback guidance and approval rules exist; no infrastructure-changing DevOps agent is built.')
b('10.02', 'implemented', now='Timeouts, explicit bounded continuation, strict output checks and accounting stops exist. The latest timeout retained uncertain charges and triggered no hidden retry.', gap='Unproven: repeated-service-failure and excess-load behaviour on a target host. Recovery of the earlier accounting fault has passed.')
b('10.03', 'planned', now='Docker/Compose guidance and local restore checks exist; no chosen-host Terraform deployment has been validated.')
b('10.04', 'later')
b('10.05', 'implemented', now='Version/access checks and recovery procedures exist. Native accounting recovery verified 100 receipts and preserved all 134 earlier model records.', gap='Unproven: safe target-host recovery, production change detection and recovery of the planned live mail/document integrations.')
b('11.01', 'local', now='Reported/uncertain usage, reservations and not-sent work are retained. Zero recorded AED is an estimate, not proof that the service is free.')
b('11.02', 'class')
b('11.03', 'local')
b('11.05', 'implemented', now='Case budgets, reservations and retained charges exist. Accounting recovery passed; the later timeout reservation remains charged as uncertain usage.', gap='Missing: buyer/team forecasts, alerts and complete hosting bills. Unused case allowance does not authorize another model run.')
b('12.01', 'planned')
b('12.03', 'local')
b('12.04', 'planned', now='Buyer limits, sandbox messages and uncertain-send reconciliation work locally; live Outlook communication is not complete.', gap='Planned: live monitoring, replies and bounded negotiation, followed by exact buyer-approved award/rejection notices. No complete live pilot is recorded.')

assert len(ROWS) == 98
assert set(ROWS) == set(PLAIN)

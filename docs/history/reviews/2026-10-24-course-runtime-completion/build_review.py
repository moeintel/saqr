"""Build the execution successor without rewriting the approved course map."""
from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
prior=json.loads((ROOT/'docs/reviews/2026-10-24-course-implementation-audit/execution.json').read_text())
updates={
 'F0.3':('complete','The earlier RFQ repair is preserved. Shared provider permission gap A22 is now guarded at Model Service dispatch/publication; independent real-data evidence remains separate.'),
 'N01.1':('partial','Existing feature contracts retained; new source/permission and date-boundary cases are executable. Independent varied-document corpus remains deferred.'),
 'N01.2':('complete','Fixed the demonstrated date-only/invalid-validity controller failure by reusing the existing native expiry rule. No replacement extractor or extra model pipeline.'),
 'N01.3':('complete','Current recorded offer terms, exact evidence excerpts, received-message review states, unknown fields and source revisions are rebuilt on read and exposed in Commercial Intelligence.'),
 'B01.2':('complete','New content-free queue, source, model, workflow and waiting-state intervals are durable. Interrupted or older intervals remain unknown; overlap is not added twice.'),
 'B01.3':('complete','Existing Usage Analyst adds an authorized all-history case timing/accounting view. Settled and held reservations stay separate; host, shared acquisition, storage and manual-review costs stay unknown.'),
 'B02.1':('complete','Versioned native policy chooses one active item/account, two shared, ten pending/account and a rolling 24-hour work allowance. Policy history and real actors are retained; no team is invented.'),
 'B02.2':('complete','Model capacity and case AED reservation are claimed atomically. Collection/cache batches use the same active limit and native pending cap. Fresh rights, policy/configuration and source guards fence dispatch/publication.'),
 'B03.1':('complete','Authenticated local readiness checks store, identity, current process ownership, accounting and dispatch state without a model/provider probe. Remote readiness remains unknown.'),
 'B03.2':('complete','Durable deployment state closes dispatch across API and all four worker modes. State/policy versions are distinct. OS shutdown has a finite exit limit; receipts/unknown usage survive real owner exit.'),
 'B03.3':('complete','Isolated tests exercise real forced exit, stale state, revoked access, blocked post-reply storage and retained uncertainty. This is engineering evidence, not remote-cancellation proof.'),
 'B04.1':('partial','Candidate source and dependency hashes are frozen in the rehearsal record; common-image Compose profiles are prepared. An actual built image and target-host identity still require release resources.'),
 'B04.2':('resources_required','API/case defaults and optional research/collection/retrieval profiles now share the pinned image setting. No actual image build, target host/access or deployment-mode result was supplied.'),
 'B04.3':('complete','Fixture rehearsal upgrades the predecessor schema, proves original owner exit, restores DB plus receipts to a new directory and refuses overwriting newer calls/charges. Exact predecessor application source reads the upgraded fixture with its model disabled while preserving later calls/charges. Actual target-host/released-binary rollout remains unrun.'),
 'B05.1':('complete','Four policies execute against the same native tools and accounted Model Service. Fixed tool order, agent selection, full refresh and selective ACC repair differ under a controlled native-source change. Real cases require exact approved dataset bytes containing the frozen case digest and a current independent reviewer; no run receives an automatic quality score.'),
 'B05.3':('resources_required','The runner exists. Independent custody, candidate calibration, actual resource forecast and finite remaining run budget must still pass before the unchanged 240 held-out runs.'),
}
for item in prior['items']:
 if item['id'] in updates:item['state'],item['evidence_or_next_work']=updates[item['id']]
prior.update(date='2026-10-24',supersedes='docs/reviews/2026-10-24-course-implementation-audit/execution.json',
 counts=dict(Counter(i['state'] for i in prior['items'])),all_course_work_complete=False,new_external_runs=0,
 private_runtime_activated=False,independent_quality_established=False,
 software_scope='Approved software and isolated engineering checks only. Complete means the bounded software slice, not its separate real-data/deployment gate.')
(OUT/'execution.json').write_text(json.dumps(prior,indent=2)+'\n')
protected=json.loads((ROOT/'docs/reviews/2026-10-24-course-implementation-audit/PROTECTED.json').read_text())
preserved={p:h for p,h in protected.items() if p not in {'AGENTS.md','backend/src/saqr/model_service/service.py'}}
for p,h in preserved.items():assert sha256((ROOT/p).read_bytes()).hexdigest()==h,p
(OUT/'PROTECTED.json').write_text(json.dumps(preserved,indent=2)+'\n')
rows=''.join(f'<tr><th>{escape(i["id"])}</th><td>{escape(i["title"])}</td><td>{escape(i["state"].replace("_"," "))}</td><td>{escape(i["evidence_or_next_work"])}</td></tr>' for i in prior['items'])
counts=prior['counts']
counts_text=f"{counts['complete']} software/baseline slices complete · {counts['partial']} partial · {counts['resources_required']} waiting for resources · {counts['prepared']} prepared · {counts['verified_existing']} existing control verified"
css='body{margin:0;background:#f3f0e8;color:#2b2d2f;font:15px/1.5 system-ui,sans-serif}main{max-width:1380px;margin:auto;padding:28px}h1,h2,th{color:#173b57}h1{margin:0;font-size:34px;line-height:1.15}h2{font-size:19px;margin-top:26px}a{color:#742d3e}header,section{padding:18px 0;border-bottom:1px solid #d6d8d5}.meta{font:12px ui-monospace,monospace;color:#6d6b67}.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}.card{background:#fbf9f4;padding:18px;border:1px solid #d6d8d5}table{width:100%;border-collapse:collapse;background:#fbf9f4;font-size:13px}th,td{padding:10px;text-align:left;vertical-align:top;border:1px solid #d6d8d5}thead{background:#173b57;color:#fbf9f4}thead th{color:inherit}.attention{border-left:3px solid #89651f;padding-left:14px}li{margin:6px 0}code{font:12px ui-monospace,monospace}nav{display:flex;gap:20px;flex-wrap:wrap;margin-top:16px}'
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Saqr · Course software execution</title><style>{css}</style><main>
<header><p class="meta">SAQR / COURSE EXECUTION · 24 OCTOBER 2026</p><h1>The course plan now has working software paths</h1><p>The existing 30-slice plan is preserved. This successor closes software gaps and keeps real-data, GPU and deployment evidence separate.</p><nav><a href="preview.html">Inspect the new screens</a><a href="execution.json">All 30 slices</a><a href="../../../docs/implementation-status.md">Current implementation account</a><a href="../2026-10-22-combined-course-plan/index.html">Original 98-topic map</a></nav></header>
<section class="grid"><article class="card"><h2>What changed</h2><ol><li>Shared admission and durable drain now cover model calls, collection and cache builds.</li><li>Current-source summaries and case timing/cost reports use native records.</li><li>Four study policies execute with finite steps, common tools and retained attempts.</li><li>Isolated migration, receipt restore and forced-exit checks exercise failure boundaries.</li></ol></article><article class="card"><h2>What remains unavailable</h2><p class="attention">Historical files and independent review were deferred by Moe. Actual two-A100 access, model/engine/time/cost envelope, target-host rollout and accepted provider terms remain resource gates. Zero new external runs were performed.</p><p>The private running instance was not migrated or activated. Code checks are not research results. The Master, PDFs, original percentages, course choices and map widths remain unchanged.</p></article></section>
<section><h2>Execution of the approved plan</h2><p>{escape(counts_text)}. “Complete” below refers to the bounded software slice. It does not erase the independent-study or deployment gate.</p><table><thead><tr><th>Slice</th><th>Requirement</th><th>State</th><th>Evidence / remaining work</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Verification</h2><p>Exact predecessor/successor hashes, preserved decisions and final test evidence are recorded in <a href="../../../docs/governance/implementation/course-runtime-completion-2026-10-24/SCOPE.json">the approved scope</a> and <a href="verification.json">verification record</a>. Prior dated audits retain their original bytes.</p></section></main></html>'''
(OUT/'index.html').write_text(page)
print(json.dumps(prior['counts']))

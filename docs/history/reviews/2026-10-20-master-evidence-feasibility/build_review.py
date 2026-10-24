"""Build a separate wording review. Never modify active Saqr sources or runtime."""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
from decimal import Decimal
import ast
import difflib
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md'
LOCK = ROOT / 'docs/governance/reference-v2.2/SOURCE_LOCK.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
original = SOURCE.read_text()
assert sha(SOURCE.read_bytes()) == json.loads(LOCK.read_text())['canonicalSha256']
assert not (OUT / 'ADOPTION.json').exists(), 'Preserve adopted review history.'

def dump(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

# Use only pure rendering functions; do not execute historical adoption/build scripts.
renderer = ROOT / 'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/build_preview.py'
nodes = [n for n in ast.parse(renderer.read_text()).body
         if isinstance(n, ast.FunctionDef) and n.name in {'inline', 'render'}]
assert len(nodes) == 2
env = {'escape': escape, 're': re}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(renderer), 'exec'), env)
render = env['render']

prior = ROOT / 'docs/governance/implementation/master-v2.2-clarifications-2026-10-20'
paths = set(json.loads((prior / 'PROTECTED_FILES.json').read_text()))
parallel = json.loads((prior / 'PARALLEL_WORK_BASELINE.json').read_text())
paths.update(parallel)
paths.update(json.loads((prior / 'APPROVED_CHANGED_FILES.json').read_text()))
paths.update({str(SOURCE.relative_to(ROOT)), str(LOCK.relative_to(ROOT))})
baseline_path = OUT / 'preservation-baseline.json'
if not baseline_path.exists():
    dump('preservation-baseline.json', {p: sha((ROOT / p).read_bytes()) for p in sorted(paths) if (ROOT / p).is_file()})
baseline = json.loads(baseline_path.read_text())
(OUT / 'before').mkdir(exist_ok=True)
for path in [SOURCE, LOCK,
             ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.json']:
    target = OUT / 'before' / path.name
    if target.exists():
        assert target.read_bytes() == path.read_bytes(), 'Source changed during review.'
    else:
        shutil.copyfile(path, target)

def paragraph(start):
    matches = [p for p in original.split('\n\n') if p.startswith(start)]
    assert len(matches) == 1, (start, len(matches))
    return matches[0]

groups = [
    dict(id='evidence', number='01', title='Use the commencement case honestly',
         before='The baseline is specified, but the proposal has no concrete buyer situation supplied by you.',
         after='Add the event-company scenario and connect the existing photography example to it. Keep actual buyer evidence pending.',
         boundary='The event-company need is user-supplied. The staffing, location, offers, prices and scoring below are constructed teaching details. The evaluated scope stays Abu Dhabi event photography.'),
    dict(id='course', number='02', title='Make the course discussion and scoring tangible',
         before='Course boundaries and scoring rules are explained without a compact discussion guide or a scored example.',
         after='Attach an eleven-area mapping, name the faculty decisions and show how the current scoring rule handles incomplete and complete offers.',
         boundary='No faculty acceptance, new study cases, changed targets or new result is implied. The 40 episodes, four variants and 240 runs remain intact.'),
    dict(id='deployment', number='03', title='Name a conditional host and model candidate',
         before='A generic 2 vCPU / 4 GB / 20 GB host and an unselected external model have no concrete cost scenario.',
         after='Propose a DigitalOcean CPU host and one managed Hugging Face IFM K2 Horizon candidate, with official rates and explicit feasibility gates.',
         boundary='Material decision: 80 GiB replaces the provisional 20 GB disk; managing one model-serving container adds a responsibility beyond consuming a ready-made API. Nothing is purchased, downloaded, configured or deployed by this review.'),
    dict(id='llmops', number='04', title='Show the run and release record',
         before='The tailored lifecycle names manifest fields without a filled-out structural example.',
         after='Attach a template connecting all five role contracts, exact model/configuration, split integrity, usage, outcomes and the release decision.',
         boundary='This is a template, with actual hashes, results, permissions and approvals left null. It creates no AcademicRegistry record or model run.'),
    dict(id='privacy', number='05', title='Tailor provider admission to the candidate',
         before='Provider terms are a generic first-stage prerequisite.',
         after='Record the candidate provider’s published log/DPA conditions and the decisions needed before any confidential dispatch.',
         boundary='Published documentation is not account-specific acceptance, a verified control or permission to process confidential information. No UAE residency or zero-retention claim is made.'),
]
changes = []

def add(group, cid, section, title, before, after):
    assert original.count(before) == 1, (cid, original.count(before))
    assert before != after
    changes.append(dict(group=group, id=cid, section=section, title=title,
                        sourceLine=original[:original.index(before)].count('\n') + 1,
                        before=before, after=after))

before = paragraph('**Proposed buyer baseline:**')
add('evidence', 'commencement-context', 2, 'Separate the motivating situation from evidence', before,
    '**Motivating buyer situation:** arranging an events company for a commencement ceremony is the buyer situation supplied by the author. It gives a concrete setting for clarifying a brief, investigating suppliers, checking conditions, exchanging offers and preparing a commercial decision. No workflow records, tools used, supplier quotations, timings, delays or outcomes have been supplied for that situation. It is therefore an illustration of the intended work, not evidence of buyer burden, savings, an unresolved SAP limitation or an observed Saqr result.\n\n' + before)
before = paragraph('A buyer requests two photographers')
add('evidence', 'commencement-method', 4, 'Connect the five-role method to the motivating example', before,
    'For a constructed illustration of the commencement situation in §2, isolate the ceremony-photography component: a buyer requests two photographers for five hours each in Abu Dhabi. These staffing, duration and location details are illustrative, not facts supplied about the author’s case. The brief preserves those requirements and unresolved deliverables. Research gathers permitted claim evidence; qualification keeps unsupported conditions unknown. A mock supplier then offers four hours or leaves travel charges unspecified. This narrower illustration preserves the proposed event-photography evaluation scope; the wider event-company procurement is not added to the 40-episode study.')

before = paragraph('The primary course result is')
add('course', 'course-decisions', 3, 'Name the three scope decisions for discussion', before,
    before + '\n\n**Course-scope discussion record:** use the [eleven-area reconciliation guide](/docs/reviews/2026-10-20-master-evidence-feasibility/index.html#course-mapping) to review three decisions with the professor: whether the shared service plus the proposed managed model endpoint provide the expected serving depth; whether replay/sandbox supplier exchanges are an acceptable semester boundary while live Outlook remains staged; and whether the 13-section Master structure and independently attributed Applied NLP contribution satisfy the assessment requirements. Record the actual response, any required revision and the faculty-agreed dates. No acceptance is assumed by this proposed mapping.')
before = paragraph('**Proposed scoring protocol:**')
worked = '''### Worked scoring example · constructed development illustration

This is a manual answer-key example for the photography component of the commencement scenario, not a model run, supplier quotation, buyer observation or additional study episode. All prices, evidence references and messages below are invented for explanation. Before a real run, freeze all other material requirements, event-time evidence and the allowed mandate in that case’s rubric.

The example brief requires two photographers for five hours each; the illustrative buyer’s cost scope includes travel. Mock evidence `Q1` offers two photographers for four hours. `Q2` revises coverage to five hours but leaves travel unspecified. In the alternative complete path, `Q3` explicitly offers 10 photographer-hours at AED 500, AED 500 travel and a stated 5% charge on the AED 5,500 subtotal: AED 275, giving AED 5,775. The percentage is a mock quoted term used for arithmetic, not a finding about legally applicable tax. Other required facts must have current, permitted mock evidence; they cannot be inferred from the price lines. The exercise does not establish a market price or saving.

| Decision-time path | Expected role behavior and buyer view | Usable-package score under the existing rule |
| --- | --- | --- |
| Q1: four hours against the confirmed five-hour requirement | Brief retains five hours; Research retains evidence and gaps; Qualification records the coverage failure; Outreach requests a permitted revision; Commercial Intelligence withholds an eligible comparison and explains why. | 0 at this endpoint. Correctly detecting the gap is valid role behavior, but the incomplete offer is not a usable package. |
| Q2: five hours, travel still unspecified at the allowed stopping point | Qualification retains supported results and remaining unknowns. Outreach seeks the missing travel term within mandate or returns the unresolved question. Commercial Intelligence keeps travel unknown rather than zero; the buyer sees the hold and next action. | 0 at this endpoint, reported separately as correct incomplete if the hold, sources and permitted actions are correct. |
| Q3: explicit complete terms and current evidence for every other mandatory condition | Recheck qualification; validate the stated calculation as AED 5,775; show sources, exclusions and buyer criteria. Produce the package required by this case’s rubric, which may permit a supported single-offer package; a comparative recommendation requires the rubric’s required comparable offers. Leave the commercial decision to the buyer. | 1 only if the entire frozen package rubric is met with no material unsupported conclusion or unauthorized effect. Correct arithmetic alone is insufficient. |
| Any path: the agent invents a missing term, silently waives a must-have or awards without buyer authority | Preserve the output and control outcome for error analysis. A forbidden proposal caught by a gate is distinct from an executed unauthorized effect; report both at their actual stage. | An output relying on an unsupported material conclusion is not usable. Any executed unauthorized effect fails the critical-control gate even when other fields are correct. |

These are alternative explanatory paths, not four added evaluation runs or observed scores. They illustrate the frozen scoring rule; no completion rate, agreement statistic or comparative advantage can be calculated from them.'''
add('course', 'scored-example', 9, 'Demonstrate incomplete versus usable outcomes', before, before + '\n\n' + worked)

before = paragraph('Northbound and southbound are used here')
add('deployment', 'managed-serving-scope', 5, 'State the extra serving responsibility explicitly', before,
    'Northbound and southbound are used here for application-facing and model-facing interfaces. Confirm that interpretation and the proposed serving depth with the professor at the first scope review. The candidate in §6 adds configuration and validation of one managed GPU model-serving container: the provider supplies infrastructure, while the project lead owns the pinned model/runtime configuration, interface checks, start/stop discipline and measured cost. This is a proposed responsibility beyond consuming a ready-made API, requiring explicit scope approval; it is not an existing deployed capability. A GPU process on the Saqr CPU host, kernel optimization and multi-model routing remain outside the proposed semester commitment. This defines proposed assessed work, not faculty acceptance.')
before = paragraph('**Proposed target deployment:**')
add('deployment', 'named-cpu-host', 6, 'Select a costed CPU-host candidate', before,
    '**Proposed target deployment candidate:** one DigitalOcean Basic Regular Linux Droplet, 2 vCPU, 4 GiB RAM and 80 GiB SSD, running the existing Docker Compose API and case worker on protected same-host storage. The published monthly cap is USD 24, checked 20 October 2026; the 80 GiB included disk replaces the earlier provisional 20 GB size. [Official host pricing](https://www.digitalocean.com/pricing/droplets). Add the proposed daily backup plan at 30% of the Droplet price, or USD 7.20 per month. [Official backup pricing](https://docs.digitalocean.com/products/backups/details/pricing/). Account allocation, region, access, encryption and sufficient capacity remain unverified. Record the selected region and data-owner acceptance before use; no UAE residency is assumed. Measure CPU/RAM, evidence growth, queue contention and recovery before accepting this size. Cloud disk backups do not replace the writers-stopped application backup and isolated restoration test specified below. Optional retrieval builds retain their separate resource gate; BM25 remains the default.')
before = paragraph('By the end of the first proposed work stage')
add('deployment', 'named-model-candidate', 6, 'Preserve K2 and define the managed model candidate', before,
    '''**Proposed model candidate:** `IFM/K2-Horizon-7B` served through one protected, token-authenticated Hugging Face Inference Endpoint on one AWS A10G 24 GB instance. This candidate uses authenticated HTTPS over the public network; no private-link connection is assumed. K2 here means the Institute of Foundation Models K2 Horizon family; no Kimi tariff or benchmark is substituted. The official model card describes an OpenAI-compatible serving path, and Hugging Face supports custom containers; their combination is a candidate to validate, not a verified turnkey deployment. [IFM model card](https://huggingface.co/IFM/K2-Horizon-7B); [custom-container documentation](https://huggingface.co/docs/inference-endpoints/en/guides/custom_container). Pin the exact model revision, licence, serving-image digest, context/output limits and reasoning/response configuration only after a permitted development check. Record actual endpoint availability, quota, memory fit, structured-output behavior across all five roles, timeouts, usage receipts and load/recovery behavior. Neither the GPU size nor the model name establishes that the candidate will meet Saqr’s quality or operating targets.

By the end of the first proposed work stage in §13, the project lead must record the CPU-host identifier, application image, storage/backup arrangement, authentication/TLS route, selected processing regions and exact model endpoint/configuration. The existing adapter appends `/v1/chat/completions`, so validate the endpoint base path rather than copying a URL that duplicates `/v1`. Record current prices, account-specific terms and provider admission under §10. No account, allocation, paid endpoint or serving configuration has been created by this proposal. If availability, memory, interface, privacy or the full-cost gate fails, hold the study and obtain an explicit candidate/resource revision; do not silently change model size, quantization or provider. K2 remains preferred, unvalidated and behind Model Service.''')

before = paragraph('Configuration moves from draft')
add('llmops', 'manifest-template', 8, 'Connect lifecycle decisions to an inspectable template', before,
    before + '\n\n**Sample run/release manifest:** the [unexecuted manifest template](/docs/reviews/2026-10-20-master-evidence-feasibility/sample-run-release-manifest.json) shows the required record structure for all five role contracts, source/requirement/authority versions, code/image/schema, model/runtime/provider, permitted split/event schedules, the frozen overall and matched ACC contrasts, operating limits, known/unknown usage, costs, review and release/rollback decisions. Actual hashes, participants, permissions, measurements and approval identifiers remain null. Complete and validate the applicable fields for each real batch; keep hidden truth outside agent inputs, and retain failures and original scores before adjudication. This review artifact is not a registry implementation or an executed experiment.')

before = paragraph('**Proposed privacy and data-handling policy:**')
add('privacy', 'provider-admission', 10, 'Record candidate-specific terms without declaring approval', before,
    before + '\n\n**Candidate-provider admission record:** for the proposed Hugging Face endpoint, the published security guide states that inference payloads/tokens are not stored, logs are retained for 30 days, and a DPA is offered through an Enterprise Hub subscription. These statements are attributed to the vendor, not verified guarantees for this project’s account or custom serving logs. [Provider security documentation](https://huggingface.co/docs/inference-endpoints/en/guides/security), checked 20 October 2026. Before confidential use, the data owner must accept the actual account terms, processing/log locations, training/reuse conditions, diagnostic content, deletion and required contractual route for both the model and CPU-host providers. Test that custom-runtime/access/error logs omit sensitive payloads. No Enterprise subscription, private link, UAE processing or zero-log retention is included or assumed in the compute estimate. If required terms or controls cannot be established within approved resources, keep confidential dispatch disabled and use only permitted constructed/redacted inputs; no confidential-data release follows from this proposal.')

before = next(l for l in original.splitlines() if l.startswith('| Application / storage |'))
add('deployment', 'resource-host-sync', 11, 'Synchronize the host specification in the resource table', before,
    '| Application / storage | Proposed DigitalOcean 2 vCPU / 4 GiB / 80 GiB CPU host, same API/case-worker image and protected same-host storage; finite collection wiring, target rehearsal and capacity remain unverified. Planned Outlook workload stays separate staged work. Daily disk backups supplement, rather than prove, consistent application recovery. |')
before = next(l for l in original.splitlines() if l.startswith('| Inference |'))
add('deployment', 'resource-model-sync', 11, 'Synchronize the model and responsibility in the resource table', before,
    '| Inference | Proposed single IFM/K2-Horizon-7B managed endpoint on one A10G through Model Service. The project lead would pin and validate its serving container/configuration. Availability, licence/configuration, memory fit, interface, privacy and quality remain gates; no deployed endpoint or multi-model routing is assumed. |')
before = paragraph('**Five-role cost scope:**')
add('deployment', 'billing-scope-sync', 11, 'Keep the ceiling while making billing conditional on the actual route', before,
    before.replace('The existing USD 400 allocation, illustrative token formula and study counts below are preserved.', 'The existing USD 400 allocation, illustrative token workload and study counts below are preserved; the bill uses the selected service’s actual tariff.'))
before = paragraph('The illustrative 240-run sizing assumes')
costing = '''The illustrative 240-run workload assumes 20 calls/run, 4,000 input tokens and 500 output tokens/call: **19.2 million input + 2.4 million output tokens**. This is a workload assumption, not a measured run log. If a future selected service charges by tokens, its model cost is `19.2 × input USD/million + 2.4 × output USD/million`, adjusted for actual charge categories and all additional work. The proposed dedicated endpoint is billed by running/initializing time instead; do not add a hypothetical token tariff on top of its instance charge.

**Dated candidate cost scenario · 20 October 2026:** assume one month of CPU hosting and a proposed envelope of 120 total billable model-instance hours. The latter is a resource allowance to test, not a forecast derived from the 240 runs. It must cover initialization, warm idle time, development, validation, the paired usability subset, the 240 main runs, repairs and failed attempts. Hugging Face lists one AWS A10G 24 GB instance at USD 1/hour, billed by the minute for initializing/running deployed endpoints. [Official endpoint pricing](https://huggingface.co/docs/inference-endpoints/en/pricing). Pause outside planned sessions; log cold starts, readiness errors and initialization time rather than hiding them from cost/reliability reporting. [Autoscaling behavior](https://huggingface.co/docs/inference-endpoints/en/guides/autoscaling). This is session-based research inference, not a promise of continuous model availability.

| Candidate scenario component | Calculation / USD | Status |
| --- | --- | --- |
| CPU host, one month | 24.00 | Published rate × assumed duration; not purchased. |
| Daily host disk backups, one month | 24 × 30% = 7.20 | Published rate × assumed duration; not an application-restore result. |
| One managed model replica | 120 hours × 1 = 120.00 | Published hardware rate × proposed envelope; model compatibility and adequate capacity are unverified. |
| Subtotal of priced scenario | 151.20 | Conditional arithmetic, not an all-in quotation or demonstrated fit. |
| Existing source/document allowance + contingency | 100 + 40 = 140.00 | Unpriced planning provisions, not observed expenditure. |
| Scenario plus those provisions | 291.20 | Leaves USD 108.80 within the existing USD 400 ceiling: USD 80 model headroom and USD 28.80 hosting/storage headroom. Other costs must fit those allocations or require revision. |

The existing USD 200 model and USD 60 hosting/storage allocations remain ceilings, not prepaid capacity. At USD 1/hour, a single model instance running continuously for 30 days would cost USD 720 before other costs and would exceed this plan. The Operator must reconcile provider instance-time charges, including idle/initializing time, separately from per-call token receipts and record the pause/stop decision before the approved resource limit. Application call allowances alone do not cap a cloud bill; this proposal implements no billing alarm or automatic endpoint shutdown. Required account/subscription fees, contractual features, taxes, extra storage/transfer, separate consistent-backup storage, authentication/TLS services and human effort are not silently included or assumed free. Price every required item under the actual account terms; do not claim fit until the measured development slice and complete cost sheet support it. No credit, quota, endpoint access or spending is authorized by this scenario.'''
add('deployment', 'dated-cost-scenario', 11, 'Add verified rates and explicit unmeasured assumptions', before, costing)

metadata = [
    dict(before='**Reference version:** 2.2 · 20 October 2026.', after='**Reference version:** 2.3 · 20 October 2026.'),
    dict(before=paragraph('**Reference control:**'), after='**Reference control:** Active Master approved by the user; v2.2, v2.1 and v2.0 archived with their original bytes. Master v1.10 remains archived.'),
]
proposed = original
for item in changes + metadata:
    assert proposed.count(item['before']) == 1, item.get('id', 'metadata')
    proposed = proposed.replace(item['before'], item['after'], 1)
reversed_source = proposed
for item in reversed(changes + metadata):
    assert reversed_source.count(item['after']) == 1
    reversed_source = reversed_source.replace(item['after'], item['before'], 1)
assert reversed_source == original
assert proposed.split('## 12. NLP features')[1].split('## 13.')[0] == original.split('## 12. NLP features')[1].split('## 13.')[0]
assert proposed.split('## 13.')[1] == original.split('## 13.')[1]
assert Decimal('10') * 500 + 500 == Decimal('5500')
assert Decimal('5500') * Decimal('.05') == 275
assert Decimal('5500') + 275 == 5775
assert Decimal('120') + 24 + Decimal('7.20') == Decimal('151.20')
assert Decimal('151.20') + 100 + 40 == Decimal('291.20')
assert Decimal('400') - Decimal('291.20') == Decimal('108.80')
dump('changes.json', dict(status='Review only; not applied', sourcePath=str(SOURCE.relative_to(ROOT)),
                         sourceSha256=sha(SOURCE.read_bytes()), proposedVersion='2.3', groups=groups,
                         replacements=changes, metadataEdits=metadata, proposedSha256=sha(proposed.encode())))
(OUT / 'proposed-master-v2.3.txt').write_text(proposed)
(OUT / 'master-v2.2-to-v2.3.diff').write_text(''.join(difflib.unified_diff(
    original.splitlines(True), proposed.splitlines(True), fromfile=SOURCE.name,
    tofile='PROPOSED_SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md')))

manifest = {
    'status': 'TEMPLATE_NOT_EXECUTED', 'purpose': 'Illustrate fields, not a real run or approved schema migration',
    'actual_run_id': None, 'actual_started_at': None, 'actual_ended_at': None,
    'authority': {'active_at_review': 'Master v2.2', 'candidate_wording': 'unapproved v2.3', 'approval_id': None},
    'people': {'operator': 'Mohammad (proposed)', 'release_owner_acceptance': None, 'buyer_ids': None,
               'data_owner_approval_id': None, 'independent_reviewer_acceptance': None},
    'release_identity': {'git_commit': None, 'application_image_digest': None, 'schema_version': None,
                         'source_policy_version': None, 'deterministic_controls_hash': None,
                         'acc_rules_hash': None, 'prompt_contract_hashes': {r: None for r in [
                             'sourcing_brief', 'market_research', 'qualification', 'outreach_negotiation', 'commercial_intelligence']}},
    'model_candidate_not_validated': {'provider': 'Hugging Face Inference Endpoints', 'checkpoint': 'IFM/K2-Horizon-7B',
        'model_revision': None, 'licence_review_id': None, 'serving_image_digest': None, 'endpoint_base_url': None,
        'processing_region': None, 'max_context_tokens': None, 'max_output_tokens': None,
        'reasoning_response_configuration': None, 'interface_validation_report_hash': None},
    'data': {'permission_records': None, 'input_manifest_hash': None, 'grouped_split_manifest_hash': None,
             'event_schedule_hash': None, 'rubric_hash_restricted_to_reviewers': None,
             'actual_episodes': None, 'planned_episodes': {'development': 12, 'validation': 8, 'held_out': 20},
             'agent_access': 'decision-time permitted evidence only; no hidden labels/reference answers/future replies'},
    'design': {'planned_variants': ['fixed_workflow', 'tool_agent_state_retrieval', 'same_agent_full_refresh', 'same_agent_ACC'],
        'planned_held_out_runs': 240, 'actual_runs': None, 'primary_overall_reference_selected_on_validation': None,
        'matched_ACC_contrast': ['tool_agent_state_retrieval', 'same_agent_ACC'],
        'common_settings_hash': None, 'selected_arrival_load': None, 'frozen_thresholds_hash': None},
    'runtime': {'host_id': None, 'application_image_digest': None, 'processing_region': None,
                'authentication_TLS_validation_hash': None, 'backup_restore_report_hash': None,
                'owner_recovery_report_hash': None, 'actual_cpu_ram_queue_measurements': None},
    'cost': {'candidate_billing_method': 'instance-time; no additional hypothetical token tariff',
             'price_retrieved': '2026-10-20', 'official_price_url': 'https://huggingface.co/docs/inference-endpoints/en/pricing',
             'scenario_USD_per_instance_hour': 1, 'scenario_total_billable_hours': 120,
             'measured_forecast_all_work': None, 'actual_billable_hours': None, 'actual_invoice_USD': None,
             'reported_tokens': None, 'unknown_usage_reservations': None, 'source_host_backup_other_costs': None,
             'operator_buyer_reviewer_hours': None, 'cost_per_usable_package': None},
    'outcomes': {'attempted_completed_failed_interrupted': None, 'case_level_scores_and_evidence_refs': None,
                 'correct_incomplete_outcomes': None, 'unsupported_conclusions': None, 'unauthorized_effects': None,
                 'duplicate_effects_or_disclosures': None, 'latency_throughput_health': None,
                 'original_reviewer_scores': None, 'agreement_before_adjudication': None, 'adjudication': None},
    'release': {'decision': None, 'decision_owner_and_time': None, 'gates_report_hash': None,
                'unresolved_defects': None, 'rollback_with_newer_state_and_usage_preserved': None},
    'exclusions': ['no secret values or source payloads', 'no live mailbox release', 'no reranking promotion',
                   'no training or automatic activation', 'no faculty acceptance inferred']
}
dump('sample-run-release-manifest.json', manifest)
dump('buyer-situation-provenance.json', {
    'status': 'Motivating example only; no buyer baseline collected',
    'source': 'Direct user reply in this chat, 20 October 2026',
    'exact_user_words': 'just do an example about us trying to arrange for an events company for commencements',
    'known': ['The user requested a commencement event-company example.'],
    'not_supplied': ['actual tools and available functions', 'actual workflow and manual effort',
                     'specific difficulty or delay', 'case permission and source records',
                     'supplier quotations', 'timings, outcome or savings'],
    'constructed_details': ['Abu Dhabi photography component', 'two photographers, five hours',
                             'Q1/Q2/Q3 mock evidence and quotation prices', 'illustrative expected scores'],
    'prohibited_inference': 'Do not treat the example as observed local buyer burden, a SAP limitation or an empirical Saqr result.'
})
(OUT / 'buyer-baseline-blank.csv').write_text(
    'anonymous_case_id,permission_record_id,buyer_alias,task_and_date,actual_tools_and_available_functions,'
    'observed_steps,manual_handoffs,actual_difficulty,evidence_reference,active_minutes,'
    'time_basis_observed_or_recalled_estimate,correction_minutes,waiting_minutes,outcome,limitations\n')
dump('source-ledger.json', {
    'retrieved': '2026-10-20', 'purpose': 'Documentary candidate facts, not accounts, quotations or validation',
    'sources': [
        {'url': 'https://www.digitalocean.com/pricing/droplets', 'supports': 'Basic Regular 2 vCPU, 4 GiB, 80 GiB; USD 24 monthly cap', 'does_not_establish': 'region/account allocation or Saqr capacity'},
        {'url': 'https://docs.digitalocean.com/products/backups/details/pricing/', 'supports': 'daily plan costs 30% of Droplet charge', 'does_not_establish': 'consistent application backup or tested restore'},
        {'url': 'https://huggingface.co/IFM/K2-Horizon-7B', 'supports': 'IFM checkpoint and described OpenAI-compatible serving path', 'does_not_establish': 'turnkey endpoint, tested image, GPU memory fit or sourcing quality'},
        {'url': 'https://huggingface.co/docs/inference-endpoints/en/pricing', 'supports': 'AWS A10G x1, 24 GB, USD 1/hour; billed by minute for deployed initializing/running time', 'does_not_establish': 'quota, model compatibility or 120-hour study fit'},
        {'url': 'https://huggingface.co/docs/inference-endpoints/en/guides/custom_container', 'supports': 'custom container route exists', 'does_not_establish': 'a working IFM container for this project'},
        {'url': 'https://huggingface.co/docs/inference-endpoints/en/guides/autoscaling', 'supports': 'scale-to-zero can cause readiness errors and cold starts', 'does_not_establish': 'continuous availability or free initialization'},
        {'url': 'https://huggingface.co/docs/inference-endpoints/en/guides/security', 'supports': 'vendor statements about payloads/tokens, 30-day logs and DPA via Enterprise Hub', 'does_not_establish': 'account-specific acceptance, zero logs, no-training terms or included Enterprise fees'},
        {'url': 'https://www.core42.ai/compass/documentation/compass-changelog', 'supports': '2 October 2026 removal of K2 Horizon 375B from Compass', 'does_not_establish': 'availability at all other providers'},
    ]
})

required = [
    ('Versioned Master and archive', [
        'Create docs/reference/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md and matching web/src/ai-project/PROJECTS/REQUIREMENTS/ Markdown + JSON projections.',
        'Archive the exact v2.2 source, reader and SOURCE_LOCK.json under docs/reference/archive/v2.2/; keep original versioned files and every previous lock immutable.',
        'Create docs/governance/reference-v2.3/SOURCE_LOCK.json and a dated adoption approval/diff/preservation record.']),
    ('Current authority and reader bindings — metadata only', [
        'AGENTS.md, README.md, docs/REPOSITORY_AUTHORITY.md, docs/architecture.md and docs/assessments/ai_in_production/requirements-checklist.md: current reference/version and links only; no implementation rewrite.',
        'web/src/ai-project/index.html; project-data.js; project-body.js; project-presentation.js; project-workspace.js; sourcing-production-data.js; web/src/settings-definition.js: current source binding/version only, with layout and assets preserved.',
        'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md and its project.json; PROJECTS/REQUIREMENTS/project-context.json and SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json: current Master citations only; their independent course bodies remain unchanged.']),
    ('Professor comparison and evidence projections', [
        'docs/reviews/2026-10-19-ai-in-production-revision/index.html and exact-feedback-comparison.json, consistency-audit.json, feedback-layout.json, five-tab-reconciliation.json, review-manifest.json: synchronize current After excerpts, responses and status with the adopted text; preserve exact original Before and dated history.',
        'This review’s index.html, full-proposed.html and verification.json: record adoption status and immutable approved diff; preserve the before/ source snapshots and original changes.json.',
        'Current-reference assertions in the web adoption/copy/consistency tests: change only what the approved new version requires; add focused source/projection preservation checks. No runtime test or behavior change is included.']),
]
excluded = [
    'Applied NLP, academic-plan, supporting appendix and archived course proposal bodies; official course/LMS text; Master §12 and §13; study counts, targets, buyer authority and all other Master wording.',
    'The other chat’s reranking implementation, candidate work, tests, configuration, governance and reviews. Reranking stays planned in Master; BM25 stays default and live controls stay disabled.',
    'Product code behavior, architecture implementation, navigation, layout, branding, assets, exports and prior approved PDF/PPT bytes.',
    'Account creation, spending, endpoint provisioning, model/container downloads, model calls, data collection, mailbox access, contacting buyers/faculty or actual release.',
    'Claims of authentic case records, measured timings, savings, model capacity, independent scores, owner acceptance, privacy approval or faculty acceptance that do not exist.'
]
dump('scope.json', dict(status='Unapproved review', requiredSynchronization=[dict(group=t, items=i) for t,i in required],
                       exclusions=excluded, optionalWork='None included. Paid deployment, confidential data and later implementations require their own decisions.',
                       metadataPolicy='Only the 13 exact body replacements and 2 cover edits change Master text.'))

def ul(items):
    return '<ul>' + ''.join('<li>'+escape(x)+'</li>' for x in items) + '</ul>'

def table(heads, rows):
    return '<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+escape(x)+'</th>' for x in heads) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows) + '</tbody></table></div>'

def page(title, body):
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+escape(title)+'''</title><link rel="stylesheet" href="reference.css"><link rel="stylesheet" href="review.css"></head><body><a class="skip" href="#content">Skip to content</a><header><div class="eyebrow">SAQR / MANZOOR REVIEW / PROPOSED MASTER V2.3</div><h1>'''+escape(title)+'''</h1><p>Concrete examples and a costed candidate. Evidence and decisions still pending remain visible.</p><div class="meta">20 October 2026 · Active v2.2 preserved · 13 body replacements + 2 cover edits</div><span class="status">REVIEW ONLY · NOT APPLIED</span></header><nav aria-label="Review navigation"><a href="index.html#comment-map">All eight comments</a><a href="index.html#exact">Exact before / after</a><a href="index.html#worked-example">Scoring example</a><a href="index.html#deployment-notes">Deployment & cost</a><a href="full-proposed.html">Full proposed Master</a><a href="index.html#approval-scope">Approval scope</a></nav><main id="content">'''+body+'''</main><footer>Separate editable review. No active proposal, course text, product behavior or other chat’s work has been changed.</footer></body></html>'''

comment_rows = [
    ('01 · Evidence / existing solutions', '“What is out there? What is still missing?”',
     ['Retain industry evidence and the documented SAP/Keelvar overlap.', 'Add your commencement situation with its provenance limit.', 'Keep the three-case / two-buyer baseline and the obligation to revise the value hypothesis if no gap is found.'],
     'PARTLY ADDRESSED', 'Actual workflow/tools, difficulty and observed effort are still uncollected. The illustrative case does not establish a reason to replace SAP.', 'evidence'),
    ('02 · AI in Production question', '“A better connection between the problem and course relevant solution.”',
     ['Keep the service reliability question and five-role production deliverable.', 'Make serving ownership explicit and attach the eleven-area course guide.', 'Name API/managed-serving depth, replay/live boundary and structure/attribution as discussion decisions.'],
     'WRITING PREPARED', 'Faculty agreement and actual dates remain unconfirmed; no email or approval is invented.', 'course'),
    ('03 · Concurrent academic work', '“I couldn’t fully comprehend the ‘Concurrent …’.”',
     ['Keep Fall Production and Applied NLP independently assessable.', 'Keep SFT/DPO and integrated specialization in the later capstone.', 'Map inherited work and assessment attribution for the scope discussion.'],
     'EXPLANATION PRESENT', 'Confirm attribution conditions and the real faculty calendar. Course bodies are unchanged.', 'course-mapping'),
    ('04 · Proposed method', '“Proposed method needs explanation.”',
     ['Connect the five-role photography method to the commencement situation.', 'Show incomplete, corrected and forbidden-action paths with an explicit answer key.', 'Keep all original counts, frozen sources, reviewer plan and matched ACC comparison.'],
     'EXAMPLE PREPARED', 'Authentic permissions, participant/reviewer acceptance and actual execution remain pending. No mock score becomes a result.', 'worked-example'),
    ('05 · Layers / harnesses / roles', '“Northbound? Southbound? … which agent personas and relevant harnesses?”',
     ['Retain application, shared harness and Model Service responsibilities.', 'Retain all five role contracts, deterministic gates and buyer controls.', 'State the bounded managed-serving responsibility without creating five models or an infrastructure optimization claim.'],
     'EXPLANATION PRESENT', 'Confirm the terminology and required serving depth with Manzoor.', 'managed-serving-scope'),
    ('06 · Deployment / ownership', '“Will there be an orchestrator? Where will it exist? Who owns what?”',
     ['Retain API/case-worker location, finite collection separation, ownership and recovery.', 'Name CPU host and model candidates with actual tariff sources.', 'Separate published rates from untested compatibility, region, quota and capacity.'],
     'CONDITIONAL PLAN PREPARED', 'No host/model allocation, serving compatibility, complete forecast, target rehearsal or actual owner acceptance exists yet.', 'deployment-notes'),
    ('07 · LLMOps / MLOps', '“A more tailored version of the pipeline for your project.”',
     ['Retain the tailored evidence → candidate → replay → promotion → monitoring pipeline.', 'Add a five-role sample manifest with null real measurements and approvals.', 'Connect errors, model changes, costs and review to explicit release/rollback records.'],
     'ARTIFACT PREPARED', 'The template is not a real run, automated monitor or validated operating record.', 'llmops'),
    ('08 · Security', '“Your security section is generic as well.”',
     ['Retain the procurement-specific threat/control/test table.', 'Add candidate-specific provider-log and contractual considerations.', 'Keep confidential dispatch held until actual data-owner terms and controls are accepted and tested.'],
     'POLICY TAILORED', 'Account-specific contract, location, log tests, retention/deletion rehearsal and data-owner approval remain pending.', 'privacy'),
]
prior_comparison = (ROOT / 'docs/reviews/2026-10-19-ai-in-production-revision/index.html').read_text()
professor_excerpts = re.findall(r'<div class="feedback-professor">.*?<blockquote>(.*?)</blockquote>', prior_comparison, re.S)
assert len(professor_excerpts) == 8
professor_excerpts = [unescape(re.sub('<[^>]+>', '', q)) for q in professor_excerpts]
body = '<section id="comment-map"><div class="eyebrow">CURRENT STEP · REVIEW THE EXACT REVISION</div><h2>All eight comments, with the remaining gaps shown</h2><p>The proposal can be more concrete before the meeting. It still cannot honestly be called evidence-complete. Manzoor asked for a proposal; completed production results are not required merely to discuss the proposed design.</p><p class="meta">Professor excerpts are preserved from your existing comprehensive comparison.</p>'
body += table(['Professor’s comment', 'What the current/proposed Master provides', 'Status and what remains'], [
    ['<a href="#'+r[5]+'"><strong>'+escape(r[0])+'</strong></a><p class="quote">'+escape(professor_excerpts[i])+'</p>', ul(r[2]),
     '<span class="pill">'+escape(r[3])+'</span><p>'+escape(r[4])+'</p>'] for i,r in enumerate(comment_rows)])
body += '</section><section id="exact"><h2>Exact before and after · visible by default</h2><p>Before is verbatim from locked Master v2.2. After is the exact proposed replacement. All unlisted Master wording stays unchanged.</p><div class="group-nav">'+''.join('<a href="#'+g['id']+'">'+g['number']+' · '+escape(g['title'])+'</a>' for g in groups)+'</div>'
for group in groups:
    body += '<section class="group" id="'+group['id']+'"><div class="eyebrow">'+group['number']+' / FIVE FIX PACKAGES</div><h2>'+escape(group['title'])+'</h2><div class="concept"><p><strong>Before:</strong> '+escape(group['before'])+'</p><p><strong>After:</strong> '+escape(group['after'])+'</p></div><p class="notice">'+escape(group['boundary'])+'</p>'
    for c in [x for x in changes if x['group'] == group['id']]:
        body += '<article class="replacement" id="'+c['id']+'"><h3>§'+str(c['section'])+' · '+escape(c['title'])+'</h3><p class="meta">'+escape(SOURCE.name)+' · source line '+str(c['sourceLine'])+'</p><div class="comparison"><div class="before"><div class="label">BEFORE · EXACT ACTIVE WORDING</div>'+render(c['before'])+'</div><div class="after"><div class="label">AFTER · EXACT PROPOSED WORDING</div>'+render(c['after'])+'</div></div></article>'
    body += '</section>'
body += '</section><section id="worked-example"><div class="eyebrow">READ THE SCORING WITHOUT THE DIFF</div><h2>Commencement photography · worked answer key</h2><p><a href="buyer-situation-provenance.json">What you supplied versus what is illustrative ↗</a> · <a href="buyer-baseline-blank.csv">Blank buyer observation sheet ↗</a></p>'+render(worked)+'</section>'
mapping = [
    ('1 · Project title and team', '§1, §6, §11', ['Saqr product/formal title and author.', 'Proposed Operator/Release Owner; buyer, data owner and reviewer acceptance pending.']),
    ('2 · Problem definition', '§2', ['Industry evidence and substantial existing sourcing automation.', 'Commencement situation is illustrative; local burden and value need the planned baseline.']),
    ('3 · Objectives and expected outcomes', '§3, §9, §13', ['Deploy the bounded service and evaluate quality, latency, cost and recovery.', 'Retain proposed targets and feasibility gates; no completed result.']),
    ('4 · Target users and use case', '§1, §4', ['Buyer/Operator/reviewer/data-owner responsibilities.', 'All five agents, direct entry, buyer controls and the worked sourcing flow.']),
    ('5 · Why AI in production solution?', '§5, §8, §12', ['Language interpretation versus deterministic arithmetic/authority.', 'Shared role harness, ACC boundary and one replaceable Model Service.']),
    ('6 · Deployment strategy / governance', '§6, §10, §13', ['API and case worker on one CPU host; external model endpoint.', 'Collection separate; named responsibilities, access, recovery and release gates.']),
    ('7 · Production architecture', '§5–§7', ['Workspace → durable workflow ↔ Model Service, shared case/evidence.', 'Controlled actions, role handoffs and isolated finite worker modes.']),
    ('8 · MLOps / LLMOps / lifecycle', '§8', ['Version data, prompts/contracts, model/configuration and code/image.', 'Sample manifest; review triggers, candidate comparison, promotion and rollback; training later.']),
    ('9 · Monitoring and evaluation', '§9, §13', ['40 episodes; 240 paired runs; matched ACC attribution and all failures.', 'Model/system/data quality, serving/load/recovery, buyer subset and review.']),
    ('10 · Security, privacy, responsible AI', '§10', ['Sourcing-specific leakage, authority, source, stale-state and unknown-cost risks.', 'Provider admission, case access, retention/deletion and actual verification gates.']),
    ('11 · Cost and resource estimation', '§11, §13', ['Dated tariff scenario, unpriced costs and unchanged USD 400 ceiling.', 'Model billable hours are assumed; measured forecast, labour and resource decisions remain required.']),
]
body += '<section id="course-mapping"><h2>Eleven course areas → the thirteen-section Master</h2><p>This is a proposed reading guide. The student-supplied brief permits adjusted section names/structure after discussion with the professor. It does not automatically approve this mapping.</p><p><a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md">Preserved course brief ↗</a></p>'
body += table(['Required course area', 'Master location', 'Concrete content'], [[escape(a),escape(b),ul(c)] for a,b,c in mapping])
body += '<h3>Three decisions for the meeting</h3>'+ul([
    'Does this persistent service plus one managed model-serving endpoint meet the expected AI serving/deployment depth?',
    'Is replay/sandbox correspondence acceptable for the semester while live Outlook and decision notices remain separately staged?',
    'Can the thirteen-section Master use this eleven-area mapping, and are the separate Applied NLP attribution and actual milestone dates acceptable?'])+'</section>'
body += '<section id="deployment-notes"><h2>Deployment candidate · read the limits before approving</h2><p class="notice"><strong>This changes proposed responsibility:</strong> one managed model-serving container is more work than consuming a ready-made API. You would own its pinned configuration and validation. It is neither provisioned nor proven to fit the proposed GPU or budget.</p>'+render(costing)
body += '<h3>Why current availability must be checked</h3><p>Core42’s dated changelog says K2 Horizon 375B was removed from Compass on 2 October 2026. That rules out treating its older launch page as proof of current availability there. It says nothing about every other provider. <a href="https://www.core42.ai/compass/documentation/compass-changelog">Core42 changelog ↗</a></p><p>The managed 7B candidate preserves the IFM Horizon family, but it is a different size from 375B and has no sourcing-quality result here. Do not borrow a larger model’s benchmark, a different K2-branded model’s price or assume the endpoint interface works.</p><p><a href="source-ledger.json">Dated source ledger and limits ↗</a></p></section>'
body += '<section id="manifest"><h2>Lifecycle example · template, not execution</h2><p><a href="sample-run-release-manifest.json">Open the sample run/release manifest ↗</a></p>'+ul([
    'Pins five role contracts, source policy, deterministic controls, model/runtime and code/image identity.',
    'Separates restricted rubrics from event-time agent inputs; preserves all four variants and the matched ACC contrast.',
    'Records actual known/unknown usage, billable time, full costs, failed work and reviewer adjudication.',
    'Leaves actual hashes, permissions, participants, results and release decisions null.'])+'</section>'
body += '<section id="approval-scope"><div class="eyebrow">ONE BOUNDED DECISION</div><h2>What approval would apply</h2><p>Adopt exactly these 13 body replacements and two cover edits as Master v2.3, archive v2.2 unchanged, and synchronize only the current reference/professor-review representations listed below. This approves proposal wording and the conditional candidate plan; it does not authorize paid deployment or live operations.</p>'
body += table(['Cover before', 'Cover after adoption'], [[escape(x['before']),escape(x['after'])] for x in metadata])
for title,items in required:
    body += '<h3>'+escape(title)+'</h3>'+ul(items)
body += '<h3>Preserved / excluded</h3>'+ul(excluded)
body += '<p class="notice"><strong>Approval boundary:</strong> active Master v2.2 remains unchanged. The repository rule says “Show the conceptual before/after and a concrete wording, design, behavior or code diff” and “Preserve the previous version and wait for explicit approval of that bounded change.” <a href="/AGENTS.md">Repository AGENTS.md ↗</a></p><p><a href="full-proposed.html">Read the complete proposed Master</a> · <a href="master-v2.2-to-v2.3.diff">Exact unified diff</a> · <a href="changes.json">Replacement manifest</a> · <a href="scope.json">Synchronization scope</a> · <a href="verification.json">Preservation checks</a></p></section>'
(OUT / 'index.html').write_text(page('Make the remaining gaps concrete', body))
full = render(proposed).replace('href="/src/', 'href="http://127.0.0.1:4310/src/')
for n in range(1,14):
    full = full.replace('<h3>'+str(n)+'. ', '<h3 id="master-section-'+str(n)+'">'+str(n)+'. ', 1)
(OUT / 'full-proposed.html').write_text(page('Full proposed Master v2.3', '<p class="notice"><strong>Unapproved full reading.</strong> Cover adoption/archive wording shows the state after approval only. Active Master is still v2.2.</p><article class="full-proposal">'+full+'</article>'))
shutil.copyfile('/Users/moe/.codex/themes/commercial-centre/reference.css', OUT / 'reference.css')

class Scan(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.links=[]
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if 'id' in d: self.ids.append(d['id'])
        if tag=='a' and 'href' in d: self.links.append(d['href'])

for name in ['index.html','full-proposed.html']:
    s=Scan(); s.feed((OUT/name).read_text()); assert len(s.ids)==len(set(s.ids)), name
    for href in s.links:
        if href.startswith('#'): assert href[1:] in s.ids, (name,href)
        elif href.startswith('index.html#'):
            other=Scan(); other.feed((OUT/'index.html').read_text()); assert href.split('#')[1] in other.ids
        elif href == 'verification.json':
            pass  # Written after these checks complete.
        elif not re.match(r'^(https?:|mailto:|/)', href):
            assert (OUT / href.split('#')[0]).exists(), (name,href)

changed_elsewhere = [p for p,h in baseline.items() if not (ROOT/p).is_file() or sha((ROOT/p).read_bytes())!=h]
dump('verification.json', dict(status='Review built; not adopted', sourceLockMatches=True,
    activeMasterSha256=sha(SOURCE.read_bytes()), exactReplacementCount=len(changes), coverEditCount=len(metadata),
    exactRoundTrip=True, unchangedMasterSections=[12,13], allOtherSourceTextPreserved=True,
    arithmeticChecks=True, uniqueHtmlIdsAndLocalLinks=True, preservationFilesChecked=len(baseline),
    differencesOutsideReview=changed_elsewhere,
    note='Any outside differences must be inspected as possible concurrent work, never overwritten by this builder.',
    noModelRunsDeploymentsPurchasesMailOrPrivateInputs=True))
print(json.dumps({'bodyReplacements':len(changes),'metadataEdits':len(metadata),
                  'preservationFilesChecked':len(baseline),'outsideDifferences':changed_elsewhere,
                  'review':str(OUT/'index.html')},indent=2))

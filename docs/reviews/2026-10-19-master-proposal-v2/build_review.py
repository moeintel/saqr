"""Build a separate, proposed replacement; never mutate active project authority."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import difflib
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PRODUCTION = ROOT / 'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'
MASTER = ROOT / 'docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md'
production = json.loads(PRODUCTION.read_text())
original = MASTER.read_text()
sha = lambda data: hashlib.sha256(data).hexdigest()

def table(head, rows):
    return '<div class="table-wrap"><table><thead><tr>' + ''.join('<th scope="col">'+x+'</th>' for x in head) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows) + '</tbody></table></div>'

def bullets(items):
    return '<ul>'+''.join('<li>'+x+'</li>' for x in items)+'</ul>'

sections = json.loads(json.dumps(production['sections']))

# Product identity replaces the course cover; independent assessment identities stay intact.
sections[0]['title'] = 'Product overview and scope'
sections[0]['html'] = '''<p class="lead">Saqr is a five-agent sourcing service that carries a purchasing need through research, qualification, routine supplier communication and supported commercial comparison under buyer authority.</p>
<p><strong>Product:</strong> Saqr — Autonomous Sourcing Intelligence.<br><strong>Formal research title:</strong> Autonomous Supply Market Research and Commercial Sourcing.<br><strong>Author and proposed project lead:</strong> Mohammad Abu Jafar, CPA, CFE.</p>
<p>The buyer may delegate a sourcing case or enter through any specialist using an existing brief, shortlist, correspondence or offer. The result is an evidence-backed supplier shortlist, usable comparable quotations, calculations with their assumptions, unresolved questions and a request-specific recommendation, or an explained incomplete outcome. Routine supplier exchanges run within a confirmed mandate; the buyer retains requirement changes, exceptions and commercial commitments.</p>
<h3>Product development path</h3>''' + table(['Stage','Product outcome','Evidence needed'],[
 ['Complete sourcing service','Five specialists share one durable case, current evidence, a replaceable Model Service, selective ACC and deterministic business controls.','Evaluate whole-case outcomes, buyer work, recovery, model-facing behavior and full cost.'],
 ['Reusable supplier and pricing knowledge','Retain discoveries, commercial observations, corrections and observed outcomes with provenance, date and access limits.','Test fresh, relevant reuse on later requests; more records alone do not establish better decisions.'],
 ['Later model specialization','Investigate reviewed demonstrations and preference training on one feasible K2 starting checkpoint.','Fresh independent model and integrated-system tests, separate training resources and a release decision. Storing cases never automatically trains the model.']]) + '''
<h3>Initial scope and broader product coverage</h3>
<p>The product serves procurement buyers generally. Its purchasing menu covers End-User IT; Research &amp; Labs; IT Infrastructure &amp; Cloud; Library &amp; Academic Content; Events &amp; Hospitality; Marketing &amp; Media; Travel &amp; Logistics; Furniture &amp; Physical Assets; Recruitment &amp; Development; Legal &amp; Compliance; Consulting Services; Facilities &amp; Maintenance; Health, Safety &amp; Security; and Capital Projects. Category guidance helps ask relevant questions and choose sources; it never changes confirmed requirements or grants access. Combined needs retain one case and explicit conditions for each part.</p>
<p>Marketing &amp; Media remains the selected first implementation category. The first pilot is bounded to one evaluated purchase scope, one jurisdiction, one supported mailbox and one primary document language. This limits validation and integration; it does not position Saqr as a category-only product. The checked-in operating scope remains event photography in Abu Dhabi, while the disabled public-index example covers event photography serving Dubai in English. These configurations are distinct and require an explicit reviewed scope before live use. Menu availability is not validated market coverage.</p>
<p>The initial evaluated endpoint is quotation readiness and a buyer decision package. The designed Outlook communication loop and later buyer-approved award/rejection notices are staged work described in §4 and §13. Autonomous award, contract signing, purchase execution, payment, broad ERP integration and unrestricted negotiation remain outside that endpoint.</p>
<p>The author leads formulation, implementation, domain rubric and evaluation. Additional collaborators, independent procurement review, buyer/data-owner representatives, resources and academic supervision remain to be confirmed. Reused work and AI assistance follow the applicable assessment policy.</p>'''

# Keep the competitor description within what the current first-party page explicitly says.
sections[1]['html']=sections[1]['html'].replace('Keelvar describes request intake, supplier engagement, bid evaluation and award recommendations, with configurable rules and escalation.', 'Keelvar describes intake, supplier selection, event creation, bidding and award, with buyer-defined rules.')

sections[2]['title'] = 'Objectives and research questions'
s = sections[2]['html']
s = s.replace('AI in Production question.', 'Service reliability question.')
s = s.replace('Course evaluation starts with', 'Initial runtime evaluation starts with')
s = s.replace('This course · AI in Production', 'AI in Production · concurrent Fall assessment')
s = s.replace('Parallel course · Applied NLP', 'Applied NLP · concurrent Fall assessment')
s = s.replace('Existing ACC research question · retained unchanged', 'ACC research question')
s = re.sub(r'<details><summary>ACC research question</summary>(.*?)</details>', r'<h3>ACC research question</h3>\1', s, flags=re.S)
s += '''<h3>Later model specialization question</h3><p>Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?</p>
<p>The controller study keeps the model fixed. The later model study keeps the controller, assessment, tools and evidence access fixed. Knowledge accumulation is a separate chronological comparison. These tests answer different questions; service reliability, context intervention and model adaptation must not be credited with one another’s effects.</p>
<p><strong>Working study titles:</strong> Adaptive Executive Control for LLM Agents Under Context Interference; and, for later specialization, Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing. A quotation revision is interference only when it misdirects an action; a sourcing result does not establish effectiveness across all agents.</p>'''
sections[2]['html'] = s

sections[3]['title'] = 'Five agents and buyer control'
s=sections[3]['html']
s=s.replace('beyond the master’s quotation-readiness endpoint', 'beyond the initial evaluated quotation-readiness endpoint')
s=s.replace('The Master’s semester endpoint remains quotation readiness;', 'The initial evaluated endpoint remains quotation readiness;')
old='<p>Separate finite collection accepts a reviewed recipe and limits, obtains leads from trusted hubs and sampled Common Crawl catalogue/archive records, then rechecks admitted current sites. Archive observations remain historical leads. Case research queries the owned index and investigates permitted current evidence. Before readiness or handoff, a fresh call to the same model reviews every final material statement against exact evidence in bounded batches. Changed findings invalidate that review; unsupported or unclear statements block readiness. This checks textual support, not independent supplier truth or qualification.</p>'
new='''<p>Research first confirms the goal and scope, then checks saved case material, the private directory and the permitted public index before planning new discovery. A durable receipt distinguishes results or zero matches from denied, disabled, failed or out-of-scope work. Buyer gaps return for clarification; supplier-only gaps become controlled supplier questions. A public coverage gap may justify a separately reviewed finite collection job; a model cannot authorize that job.</p>
<p>Finite collection accepts a reviewed recipe and limits, obtains leads from trusted hubs and sampled Common Crawl catalogue/archive records, then rechecks admitted current sites. Archive observations remain historical leads. Explicit return to the case re-queries the updated index; job completion alone never establishes readiness, qualification or permission to contact. Before readiness or atomic handoff, a fresh call to the same model reviews every final material statement against exact evidence in bounded batches. Changed findings invalidate that review. This checks textual support, not independent supplier truth.</p>'''
assert old in s
s=s.replace(old,new)
sections[3]['html']=s

sections[4]['title']='System responsibilities and agent harness'
s=sections[4]['html'].replace('Specific course work','Saqr responsibility')
s=s.replace('Their final use in the submission should be checked against the professor’s in-class terminology.', 'The AI in Production submission separately checks these terms against the professor’s in-class usage.')
s=s.replace('one of seven bounded responses', 'one of seven bounded responses: continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop')
s += '<h3>Eight logical responsibilities</h3>' + table(['Responsibility','Owns','Boundary'],[
 ['Product and specialists','Buyer tasks, five role outputs and direct entry.','Roles are not five separate models or servers.'],
 ['Durable workflow','Waiting, handoffs, ownership, budgets, deadlines, action effects and recovery.','Workflow validates execution; a specialist proposal cannot authorize itself.'],
 ['Evidence and state','Source records, current requirements, versions and reusable supplier/pricing knowledge.','Retrieved or stored content is not automatically true or current.'],
 ['AI capabilities','Retrieval, language interpretation, grounded extraction, drafting and proposed actions.','Exact arithmetic and authority stay in deterministic code.'],
 ['Context control','Observable assessment and selective bounded ACC intervention.','ACC is separate from NLP, inference and runtime execution; no hidden reasoning is required.'],
 ['Model Service','One replaceable language-model interface with metadata, reservations and receipts.','K2 is a candidate; validated routing or specialization is not assumed.'],
 ['Business controls','Mandatory gates, contacts, action versions, spending and buyer authority.','No model, retrieval score or ACC response can override them.'],
 ['Operations and later learning','Monitoring, evaluation, controlled release, reviewed datasets and later adaptation.','Training remains separate from completing a case and from the Fall runtime.']])
sections[4]['html']=s

sections[5]['title']='Deployment and operating ownership'
sections[5]['html']=sections[5]['html'].replace('One host and shared application image; separate case and finite collection worker modes.', 'One host and shared application image; separate case, finite collection and optional retrieval-build worker modes.')
sections[5]['html'] += '''<p><strong>Optional retrieval builds:</strong> the existing worker also has a finite <code>retrieval</code> mode for reviewed local encoder caches. It branches before case/model/mailbox construction, creates no recurring work and needs separate deployment rehearsal. BM25 remains the default; this mode does not promote hybrid retrieval or enable live operations. The proposed 4 GB host must also be measured if the optional encoder is included.</p>'''
sections[6]['title']='Architecture and evidence records'
sections[6]['html'] += '''<h3>Current retrieval and reusable knowledge</h3>
<p>The 19 October implementation adds a private internal directory with 157 preparation fields across eight contracts, index-first supplier research and a bounded optional local hybrid experiment. Saved-case context, private directory records and public-index records retain separate access and source authority. Directory history is a starting point; supplier qualification remains unknown until current evidence supports each mandatory condition.</p>
<p>BM25 is the checked-in and runtime default. Optional hybrid uses one reviewed local encoder, separate public/private caches and finite explicit builds; no query or startup downloads, hosted vector service, new discovery provider or reranker is introduced. Real recorded-data retrieval remains BM25 until independent quality/cost/deployment evidence and separate promotion approval. Offline vector-only, matched lexical and hybrid comparisons are diagnostics, not sourcing-quality results.</p>
<p>Current native permissions and scope are resolved before ranking or vector loading and top-k. Missing, stale, partial, corrupt or over-budget optional caches fall back per pool with a visible reason; a permission exception stops work. Source dates and canonical evidence do not change when a cache is built. The optional path keeps 20 candidates per channel, fixed RRF60, eight documents/records per pool, six tool sources, five default model passages and a 25 KiB prompt bound. These are record limits, not distinct-supplier counts. Existing all-condition coverage, supplier questions, freshness and complete final review still govern handoff.</p>
<h3>Records and commercial integrity</h3>''' + table(['Record','Retained content','Rule'],[
 ['Case and requirements','Original request, confirmed must-haves/preferences, quantities/units/tolerances, owner, scope, mandate, versions, status and allowances.','New requirements create a version; preserve original wording and invalidate dependent outputs.'],
 ['Supplier and evidence','Legal/operating identity, aliases and merge history; claim, exact passage/page, source type/permission/version, observation/effective/expiry dates, retrieval/save times and extractor metadata.','Merge only with evidence. Unknown source dates remain unknown. Supplier-stated, independently supported, contradicted, superseded and unresolved are evidence states, separate from model uncertainty.'],
 ['Quotation and price history','Scope/specification, quantity/tier, units/duration, rate, currency/date, validity, incoterm, location, lead time, minimum order, fees, discounts, tax basis, payment conditions and exclusions, with exact original offer.','Missing charge is unknown, not zero. Currency is not inferred from geography. Keep quoted, buyer-accepted and actual paid prices separate; downstream outcomes require an authorized source.'],
 ['Message and action','Supplier thread, original content/attachments, offer revisions, intent, exact recipient, mandate/approval version, content hash, stable action key, attempts and confirmed/unknown delivery.','One workflow owns each thread. Reconcile an uncertain effect before retry; a new plan does not reset budgets.'],
 ['Decision package','Eligibility by mandatory condition, comparable offers, calculation basis, buyer criteria/weights, declared lifecycle scope, recommendation, open costs/questions and source references.','Must-have gates precede preferences. Preserve incomplete outcomes; recommendation is not acceptance or award.']]) + '''
<p>Source authority is claim-specific: a registry supports its registration fact, a certificate its stated scope and a quotation its offered terms. Copied claims are not independent corroboration. Registration, capacity, current availability and suitability are different checks; unavailable registries or credit integrations cannot be claimed as completed due diligence.</p>
<p>Commercial calculation preserves priced package parents and unpriced included children without double-counting, reconciles rate × quantity × duration on the supplier’s actual basis, and exposes exclusions and overlapping charges. Currency conversion retains the original amount and a declared rate/date. Historical benchmarks require comparable scope, quantity, currency, location, date and terms. Lifecycle comparisons include only declared supported cost components; unknown future costs are not invented. No quotation, recommendation or model estimate establishes realized savings, a purchase or delivery performance.</p>
<p>Keep observations, interpretations, reviewer corrections and outcomes distinct. The case holds current decisions; reusable knowledge holds source-linked observations; a separately permitted reviewed dataset holds training examples; a versioned model may learn patterns. Buyer agreement does not establish factual correctness, and historical data reuse is not model training.</p>'''

sections[7]['title']='Lifecycle and later model specialization'
sections[7]['html'] += '''<h3>Conditional capstone adaptation protocol</h3>
<p>Later work starts only after confirming one suitable trainable K2 checkpoint, licence, supported response/tool format, training/serving memory, review capacity and separate resources. K2 remains a replaceable product candidate. A change to the named K2 research question requires a reviewed study revision. Foundation-model pretraining and a learned ACC are outside this comparison.</p>''' + table(['Model arm','Comparison','Control'],[
 ['Prompted K2 base','Strong development-tuned prompting before sourcing adaptation.','Preserve the untouched starting checkpoint.'],
 ['Same base after SFT','Reviewed demonstrations of grounded interpretation and useful permitted actions.','Save one reproducible SFT checkpoint.'],
 ['Same SFT checkpoint plus DPO','Preferred/rejected answers for the same decision-time input.','Keep a frozen SFT reference for the standard DPO setup.'],
 ['Same SFT checkpoint plus further SFT without DPO','Train further on the same preferred answers.','This and the DPO arm branch from the same checkpoint; they are alternatives, not sequential stages.']]) + '''
<p>DPO uses rejected answers and preference relationships as well as preferred answers, so the fourth arm does not isolate the training objective from every information difference. Report data exposure, tuning effort and compute. LoRA is an optional feasibility method requiring a compatible base/configuration and measured memory; it is not a commitment or a new foundation model.</p>
<p>Training records retain decision IDs, current requirements, evidence then available, permissible actions, candidate outputs, supported preferred/rejected or tied judgments, review/adjudication and use permission. Pairs must differ materially in evidence use, condition handling or useful action, not merely fluency or length. Include valid completion and continuation; do not reward endless questions or refusal. Ties/unresolved labels remain outside standard DPO pairs. Authentic, redacted, constructed and model-generated alternatives are identified; models never certify their own labels. Corrections and supplier facts need separate permission before training use.</p>
<p>Bound the learned target to source-linked interpretation and next-action proposals with explicit unknowns and a short auditable reason. Keep ACC policy, assessment settings and assessment model, tools, retrieval settings, evidence access, response format, arithmetic and authority controls fixed. Evaluate before integration and retain rollback through Model Service. Keep the prompted or supervised baseline if adaptation adds no justified benefit; worse or inconclusive results remain valid research outcomes.</p>'''
sections[7]['html'] += '<p class="small">Method references: <a href="https://huggingface.co/docs/trl/en/sft_trainer">SFT documentation</a>, <a href="https://arxiv.org/abs/2305.18290">the original DPO paper</a> and <a href="https://arxiv.org/abs/2106.09685">the original LoRA paper</a>. These establish the methods; the four-arm sourcing comparison and its acceptance choices are this project’s proposed protocol.</p>'

sections[8]['title']='Evaluation and research validity'
s=sections[8]['html'].replace('Master Proposal’s illustrative targets:', 'Initial illustrative targets:')
s += '''<h3>Data access and split integrity</h3>
<p>The 40 episodes provisionally span about 120–200 documents/messages and 20–30 supplier entities; these are acquisition targets, not collected samples or a power calculation. A participating organization, authentic case permission and independent reviewer are not yet confirmed. Keep test labels and future replies hidden. Group related requests, supplier identities where practicable, templates, conversations, revisions, near duplicates and alternate branches into one split. Report remaining overlap and unknowable public-model pretraining exposure. The 40 system-evaluation episodes are not an assumed model-training set.</p>
<p>The author is the proposed domain/rubric lead. A second experienced procurement reviewer should independently assess a predeclared held-out subset, blinded to variant where feasible. Record agreement and evidence-based adjudication, preserve valid alternatives and disclose a single-author review limitation if independent review is unavailable. Category expertise and authoritative sources remain necessary. Buyer preference, source-supported correctness and the author’s judgment are distinct.</p>
<h3>Separate model decisions from whole workflow effects</h3>
<p>Fixed-evidence decision tests give each candidate the same current request, evidence and permitted action choices, score its proposal before ACC intervention and also record the final validated outcome. Whole-workflow tests share starting records, sources, event schedules, communication opportunities and limits; different actions can expose different later evidence, which must be reported. A different Fall API model is a separate practical reference, not evidence for DPO’s causal value.</p>
<p>Model-study primary decision measures are unsupported material conclusions and mandatory-condition errors, with the scoring unit and denominator frozen before final tests. Also assess appropriate, missed and unnecessary clarification/escalation; valid completion, ordinary-case regressions, conditional/revised/conflicting/incomplete terms, buyer effort, latency and full cost. Overlapping case groups are not independent samples. New capstone tests must remain separate from inherited Fall data; a new category transfer test requires authentic data and a separate allowance.</p>
<p>Controller comparisons retain a single-agent reference and common role allocation across the four main variants. Any role-allocation diagnostic, fixed-policy ablation, action-revision diagnostic or training experiment has a separate count and budget. The mechanism comparison holds agent, evidence store, action revision, assessment and execution gates common; stronger fixed intervention/full refresh must receive the same opportunities. Natural failures, constructed interference, missing data and extraction errors are reported separately. All attempts, retries, repairs, assessments, failures and uncertain consumption count.</p>
<h3>Testing reusable knowledge and learned behavior separately</h3>''' + table(['Study','Held fixed','Comparison and claim limit'],[
 ['Knowledge accumulation','Model, ACC and current source channels.','Run requests chronologically using only verified permitted knowledge available before each request versus the starting store. Include acquisition, curation and freshness costs. Later replies/prices cannot leak backward.'],
 ['Learned behavior','One untouched later evaluation set, evidence access and controller.','Train candidates on increasing earlier reviewed experience, recording cutoffs, mix and resources. More examples support improvement only if later-case quality rises without unacceptable regression or cost.'],
 ['Combined growth','Separately declared integrated extension.','Changing memory and training together measures the combination. It cannot attribute gains to either mechanism; it is outside the 240-run controller study.']]) + '''
<p>Open-market recall has no exhaustive truth set. Report qualified yield and coverage against an independently pooled reference, separating collection misses from retrieval misses and unjudged results. Freeze the primary outcome, practical threshold and tolerances before opening held-out tests. The initial 20-case study remains exploratory; zero observed duplicate messages or leaks does not prove universal exactly-once behavior or security.</p>
<p>Optional hybrid retrieval has its own existing development/test protocol: 50 independently judged request families (20 development, 30 held out), two grouped paraphrases each and around 100 labelled suppliers across both pools, with exact excerpts. Compare the stronger matched lexical/equal-window controls; never treat unjudged as irrelevant. Its independent labels, all-in acquisition/encoder costs, quality gates and target deployment remain pending. These counts are separate from the 40 sourcing episodes and do not expand or fit automatically inside the USD 400 controller allocation.</p>'''
sections[8]['html']=s

sections[9]['title']='Security privacy and responsible operation'
sections[10]['title']='Resources and feasibility'
s=sections[10]['html']
s=s.replace('The Master’s 110–155 initial technical hours', 'The inherited 110–155 initial technical hours')
s=s.replace('Preserved from the Master Proposal;', 'Inherited initial-system allocation;')
s=s.replace('The Master’s illustrative 240-run sizing', 'The illustrative 240-run sizing')
s=s.replace('<strong>Semester deliverable:</strong>', '<strong>Initial system deliverable:</strong>')
s += '''<p>Later K2 specialization, independent annotation, training/serving hardware, the separate hybrid relevance study and any live notice extension need their own measured data, labour, compute and release allowances. The 110–155 hours is an inherited initial planning estimate, not remaining work or an estimate for all later stages. No spending, mailbox connection, external acquisition or release is authorized by this proposal.</p>'''
sections[10]['html']=s

# Another active chat is planning this stage, not implementing or promoting it.
sections[6]['html'] += '''<h3>Planned reranking stage</h3>
<p><strong>Current operating boundary:</strong> BM25 stays default. Live operations remain disabled.</p>
<p>The parallel <a href="/docs/reviews/2026-10-19-reranking-plan/index.html">reranking plan</a> proposes an optional local scorer after permitted candidate retrieval and before the eight-record cutoff. It would retain exact lexical and semantic passages, preserve the unchanged off path and shadow output, and recheck current permissions, scope, versions, lease and deadline before scoring or publishing. A rank score would reorder leads; it would not verify a supplier fact, expand coverage or grant contact authority.</p>
<p>As of this draft, the plan is awaiting implementation approval. No active reranker, new default or live release is claimed. The existing Model Service boundary, finite work/usage records, source dates and case authority remain in place. The detailed plan owns its proposed candidate, token, timing and test limits; those values are not measured product guarantees.</p>'''
sections[8]['html'] += '''<h3>Planned reranking comparison</h3>
<p>The parallel plan compares matched lexical retrieval with and without reranking and matched hybrid retrieval with and without reranking, retaining the existing BM25 result as a reference. Candidate sets and exact passage preparation are matched within each pair; the final eight records per pool, six tool sources and five model passages stay common. Freeze the primary contrast on development families before held-out testing. Assess graded supplier ranking, recall/precision, exact evidence retained in actual model context, every fallback/failure, native access, latency, CPU/memory and full cost. Independent labels and target-host measurements are required; scores and synthetic fixtures do not establish final answer quality. A favourable result cannot automatically activate reranking or promote hybrid.</p>'''
sections[10]['html'] += '<p>The planned local reranker also requires separately measured artifact provisioning, CPU/RAM, pair processing, review and evaluation costs. Zero external API charge is not zero operating cost; the inherited USD 400 allocation is not assumed to cover this additional study.</p>'

sections.append({'number':12,'title':'NLP features and independent language study','html':'''<p class="lead">NLP turns varied requests, supplier evidence and commercial language into source-linked information the five roles can use.</p>''' + table(['Product feature','Language task','Evaluation'],[
 ['Brief understanding','Extract requirements, quantities, dates, must-haves/preferences and material unknowns; preserve original wording.','Requirement/condition precision and recall, critical omissions, invented priorities and source grounding.'],
 ['Supplier discovery and evidence matching','Retrieve relevant suppliers/passages and relate supported capabilities to request conditions, under current permissions and scope.','Supplier/document retrieval precision, recall against a judged pool, nDCG and retained supporting passages; separate collection coverage from ranking quality.'],
 ['Qualification support','Interpret what evidence supports, conflicts with or leaves unknown for a particular condition.','Condition accuracy, false verification and unsupported eligibility conclusions against independent labels; deterministic gates still decide pass/fail/unknown.'],
 ['Correspondence and quotation understanding','Interpret replies and attachments, changed terms, units, exceptions, package inclusions and conditions; propose grounded questions or replies.','Field accuracy, material-condition precision/recall, revision tracking and exact source support. Test direct extraction against evidence-constrained structured extraction.'],
 ['Commercial explanation','Build a supported offer structure, map conditions to quantities/rates and explain trade-offs or unresolved costs.','Faithful extraction, unknown preservation and source-supported explanations; arithmetic and award authority are evaluated as deterministic controls.']]) + '''
<p>Applied NLP independently compares lexical with semantic/hybrid retrieval, direct with evidence-constrained extraction, and prompted relation/condition interpretation against independently labelled data. Prompt and record-format design come first. A small supervised classifier or reranker is conditional on suitable labels, resources and measured need; it is not part of the active retrieval build and is not K2 sourcing-model SFT/DPO.</p>
<p>The language study uses permitted fixed documents and replayed messages, a labelling guide, grouped train/development/test partitions, simpler baselines and error analysis. It can succeed without live email or the Production runtime. The Production study can test structured events with a fixed language component independently; real-model measurements are still needed for serving quality, latency and cost. Reuse between concurrent Fall assessments and the later capstone requires attribution and applicable faculty conditions.</p>'''} )

sections.append({'number':13,'title':'Roadmap deliverables and release gates','html':'''<p class="lead">Build the complete service in bounded stages and test each new source of value separately.</p><p>The parallel reranking plan is the next proposed retrieval engineering stage. Its five offline implementation waves and matched evaluation require approval before implementation; they preserve BM25 default and disabled live controls. This is distinct from the later live-communication and model-training stages below.</p>''' + table(['Stage','Deliverable','Exit condition'],[
 ['Initial system and concurrent Fall studies','Five-role buyer workspace, durable sourcing workflow, evidence/commercial controls, NLP corpus/pipeline, controller evaluation and operating evidence.','Permitted cases and review; reproducible results; validated runtime model, full accounting, target deployment/restore and authority checks. The intended Outlook loop is not claimed as implemented.'],
 ['Live communication and pilot','One permitted Microsoft 365 / Outlook mailbox: send, observe replies/attachments, interpret, answer confirmed facts, follow up, negotiate within mandate and expose the live buyer dashboard.','Validate identity/thread binding, event deduplication, outbox reconciliation, interpretation holds, concession limits, pause/stop, monitoring and named operating release. No live activation follows from a document change.'],
 ['Buyer-approved decision notices','Communicate the buyer’s exact approved award/rejection recipients, wording and attachments, retain delivery outcome and close or follow up as permitted.','Separate implementation/release evidence. Revalidate approval and current versions before dispatch; a recommendation never grants award or notice authority.'],
 ['Reusable knowledge evaluation','Dated supplier/pricing records and reviewed experience with permitted retrieval and chronological comparisons.','Demonstrate useful fresh reuse and cost against the starting store; observe downstream facts only through authorized sources.'],
 ['Later individual capstone','Fresh integrated system work, separately reviewed adaptation data, feasible SFT/DPO pipeline, candidate model/adapter and independent system/model evaluation.','Confirm faculty scope/reuse, data/compute/review resources, fresh tests and acceptance. Inherited Fall infrastructure alone is not a new capstone contribution.']]) + '''
<p>Before any live release, name the authorized buyer, Operator, Release Owner, data owner and independent reviewer; validate the allowed purchase/jurisdiction/language and recipients; review source permissions; measure acquisition, model and storage costs; and rehearse deployment, restore, migration, interruption and accounting-preserving rollback. Roles in this plan are responsibilities to confirm, not assigned faculty or organizational approvals.</p>
<p>Handover includes the source and image/version manifest, schema/migrations, configuration without secrets, permission/source review, case/data/split hashes, prompts and model identifiers, evaluation protocols and results with limits, run/usage receipts, operator runbook, backup/restore and rollback proof, and open defects/release gates. Secrets, SQLite databases, mailbox contents and protected runtime data remain outside version control.</p>'''} )

references = production['referencesHtml'].split('<p>Course requirements:')[0] + '''<p>Assessment specifications remain in the separate Applied NLP and AI in Production course submissions. They are not the product’s identity or a replacement for academic approval.</p>
<p><strong>Implementation status sources, 19 October 2026:</strong> <a href="/docs/architecture.md">current architecture</a>; <a href="/docs/reviews/2026-10-19-internal-supplier-directory/index.html">internal directory</a>; <a href="/docs/reviews/2026-10-19-index-first-research-implementation/index.html">index-first research</a>; and <a href="/docs/reviews/2026-10-19-hybrid-search-implementation/index.html">hybrid experiment</a>. These records support local implementation status and its release gates; they do not establish live supplier outcomes or market benefit.</p>'''

# Every changed base section gets a reviewable, exact HTML diff.
diffs=[]
for before,after in zip(production['sections'],sections):
    diff=''.join(difflib.unified_diff((before['title']+'\n'+before['html']).splitlines(True),(after['title']+'\n'+after['html']).splitlines(True),fromfile='Revised Production §'+str(before['number']),tofile='Proposed Master §'+str(after['number'])))
    if diff: diffs.append({'section':after['number'],'title':after['title'],'diff':diff})
for after in sections[len(production['sections']):]:
    diffs.append({'section':after['number'],'title':after['title'],'diff':''.join(difflib.unified_diff([], (after['title']+'\n'+after['html']).splitlines(True),fromfile='No corresponding Production section',tofile='Proposed Master §'+str(after['number'])))})

draft={'title':'Saqr Master Proposal','subtitle':'Autonomous Sourcing Intelligence','formalResearchTitle':'Autonomous Supply Market Research and Commercial Sourcing','version':'2.0 proposed','date':'2026-10-19','status':'Complete replacement draft for review; active v1.10 and all five project tabs remain unchanged.','sections':sections,'referencesHtml':references}
(OUT/'master-proposal.json').write_text(json.dumps(draft,ensure_ascii=False,indent=2)+'\n')
(OUT/'before/master-v1.10.md').write_bytes(MASTER.read_bytes())
(OUT/'before/production-revised.json').write_bytes(PRODUCTION.read_bytes())
(OUT/'production-to-master.diff').write_text('\n'.join(d['diff'] for d in diffs))

# Exact retained protocols are supporting history, with the main proposal carrying current rules.
def excerpt(start,end):
    return original.split('### '+start+'\n',1)[1].split(end,1)[0].strip()

protocols=[
 {'id':'support-evidence','title':'Evidence and commercial records','source':'Master v1.10 §4','text':'### Evidence record\n\n'+excerpt('Evidence record','## 5.')},
 {'id':'support-training','title':'Later adaptation protocol','source':'Master v1.10 §5','text':'### Later post-training model specialization: supervised fine-tuning and DPO\n\n'+excerpt('Later post-training model specialization: supervised fine-tuning and DPO','### Existing work and proposed contributions')},
 {'id':'support-validity','title':'Training data review splits and compounding tests','source':'Master v1.10 §6','text':'### Additional data for model training\n\n'+excerpt('Additional data for model training','### What the pilot must reveal about operating reliability')},
]
# Bound the final excerpt at the next actual heading if an older heading name changes.
assert all(len(p['text'])>500 for p in protocols)
(OUT/'supporting-protocols.json').write_text(json.dumps(protocols,ensure_ascii=False,indent=2)+'\n')

carry=[
 {'area':'Complete product and reusable knowledge','before':'Master §§1–2, 4 and 10','after':'New Master §§1, 7, 9 and 13','kept':['Full purchasing-request-to-decision-package service, direct specialist entry and all five roles.','Supplier/pricing observations, corrections and observed outcomes remain separate from training.','Broader purchasing menu and bounded first implementation remain explicit.','Chronological reuse measures quality, freshness and curation cost.'],'changed':['Course-only framing becomes whole-product scope.','Outlook autonomy and buyer-approved notices have separate staged release gates.'],'support':'Evidence and commercial records'},
 {'area':'NLP features and language evaluation','before':'Master §§5–7','after':'New Master §§5 and 12','kept':['Request, supplier, reply, attachment and commercial-condition understanding across all five roles.','Independent labels, extraction/condition/retrieval measures and simpler baselines.','Lexical versus semantic/hybrid, direct versus grounded extraction and conditional small supervised methods.','Fixed documents and replay keep Applied NLP independent of the runtime.'],'changed':['NLP is presented as product capabilities with a separate assessed study.','A possible course reranker does not imply an active reranker or future K2 training.'],'support':'Original course submission remains unchanged'},
 {'area':'Later K2 model specialization','before':'Master §§1, 5–7','after':'New Master §§3, 8, 9, 11 and 13','kept':['Unchanged K2 research question and conditional trainable checkpoint/resources.','Prompted base, SFT, SFT+DPO and further SFT on preferred answers without DPO.','Both final arms branch from the same SFT checkpoint; report extra DPO information.','ACC, assessment and tools stay fixed; fresh capstone tests and negative results remain valid.'],'changed':['Training is visibly later work with its own resources and release.','No self-training or learned ACC is implied by reusable case data.'],'support':'Later adaptation protocol'},
 {'area':'Evidence and commercial integrity','before':'Master §§3–5 and 8','after':'New Master §§4, 5, 7, 9 and 10','kept':['Versioned cases, requirements, identity, claim evidence, quotations, messages and decision packages.','Claim-specific authority, original dates/unknowns and distinct evidence status versus uncertainty.','Exact quote basis, package inclusions, missing charges, currency, tax, exclusions and lifecycle scope.','Mandatory gates precede preferences; quoted/accepted/paid prices and realized savings stay distinct.'],'changed':['Current directory and index-first research are reflected.','BM25 stays default; local hybrid remains a bounded offline experiment with separate promotion.'],'support':'Evidence and commercial records'},
 {'area':'Research integrity and attribution','before':'Master §§6–7 and 9–11','after':'New Master §§3, 9, 11, 12 and 13','kept':['40 episodes: 12 development, 8 validation, 20 held out; 240 main controller runs.','Grouped split/leakage rules, hidden future evidence, independent review and exploratory conclusions.','Separate fixed-evidence model decisions, whole workflows, chronological knowledge growth and learned behavior.','USD 400 initial planning ceiling; additional experiments/pilot/training require separate resources and attribution.'],'changed':['Course deadlines, biography, long learning map and historical implementation narrative leave the main product story.','Original v1.10 remains preserved in full; current implementation status uses current architecture.'],'support':'Training data review splits and compounding tests'}
]
(OUT/'carry-over.json').write_text(json.dumps(carry,ensure_ascii=False,indent=2)+'\n')

# Capture active source bytes before creating review outputs, including unrelated pending work.
protected_paths=[ROOT/'AGENTS.md',ROOT/'five-agents-concepts.html',ROOT/'docs/architecture.md',MASTER,ROOT/'brand/BRAND_LOCK.json']
protected_paths += list((ROOT/'docs/governance/reference-v1.10').glob('*'))
protected_paths += [p for p in (ROOT/'web/src/ai-project').rglob('*') if p.is_file()]
protected_paths += [p for p in (ROOT/'docs/assessments').rglob('*') if p.is_file()]
protected_paths += [p for p in (ROOT/'docs/reviews/2026-10-19-ai-in-production-revision').rglob('*') if p.is_file()]
protected={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(set(protected_paths)) if p.is_file()}
guard=OUT/'protected-source-hashes.json'
if guard.exists():
    saved=json.loads(guard.read_text())
    assert all(sha((ROOT/p).read_bytes())==h for p,h in saved.items()), 'Protected source changed; reconcile concurrent work before rebuilding.'
else:guard.write_text(json.dumps(protected,indent=2)+'\n')

manifest={'scope':'Separate proposed Master v2 based on revised Production plus five approved carry-over areas. No active authority/tab/source edits.','sources':{str(MASTER.relative_to(ROOT)):sha(MASTER.read_bytes()),str(PRODUCTION.relative_to(ROOT)):sha(PRODUCTION.read_bytes()),'docs/architecture.md':sha((ROOT/'docs/architecture.md').read_bytes())},'requiredOnAdoption':['Adopt one new product master source/version and archive v1.10 as history without deleting its bytes.','Synchronize Master tab/catalogue/bundle, source labels/locks, governance pointers and tests for the new authority.','Reconcile source-reference metadata in Academic plan, Production review and concept; preserve independent course questions, protocols and submissions.','If replacing source metadata in existing course pages, update references and hashes without silently rewriting their assessment content.','Document archival location and verify the active source, review evidence and tab agree.'],'optionalNotAuthorized':['Regenerate PDF/PPT exports only after design approval.','Merge/remove project tabs or rewrite Applied NLP/supporting appendix.','Implement or activate Outlook, live collection/model use, hybrid promotion, training or new architecture.'],'drafts':len(sections),'carryOverAreas':len(carry),'activeAuthorityChanged':False}
manifest['parallelWork']={'threadTitle':'Discuss the five agents','threadId':'01a14dbd-18e5-7421-aaed-0be64dcb8a2d','inspected':'2026-10-19','request':'Plan full reranking implementation; keep BM25 default and live operations disabled.','status':'proposal_only_awaiting_implementation_approval','source':'docs/reviews/2026-10-19-reranking-plan/plan.json','sha256':sha((ROOT/'docs/reviews/2026-10-19-reranking-plan/plan.json').read_bytes()),'newMasterSections':[7,9,11,13]}
manifest['affectedRepresentationsOnAdoption']=[
 {'group':'Authority and preserved history','files':['docs/reference/new versioned Master source','web/src/ai-project/PROJECTS/REQUIREMENTS/new versioned Master copy','docs/governance/new Master source lock and adoption record','AGENTS.md'],'change':'Adopt one authority and retain v1.10 bytes as dated history.'},
 {'group':'Master tab and shared reader','files':['web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json','web/src/ai-project/project-data.js','web/src/ai-project/project-workspace.js','web/src/ai-project/project-presentation.js'],'change':'Render 13 Master sections and current source metadata; preserve existing fixed header, rail/assets and other tab text. Label prior Master PDF/PPT as previous versions; do not regenerate exports.'},
 {'group':'Academic dependency and source labels','files':['web/src/ai-project/project-workspace.js: academicPlan','web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md','web/src/settings-definition.js'],'change':'Preserve the 14 existing academic learning-map rows independently of the old Master block layout; update current-authority labels and links. No rewrite of the academic study contributions.'},
 {'group':'Current cross-references','files':['docs/architecture.md: current-authority pointer only','five-agents-concepts.html: source-reference metadata only','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json: authority metadata/reference only','web/src/ai-project/sourcing-production-data.js: corresponding metadata','docs/assessments/ai_in_production/proposal-draft.md: authority reference only','docs/reviews/2026-10-19-ai-in-production-revision/index.html: current-authority cross-reference only'],'change':'Keep course questions, assessment protocols, exact historical before excerpts and dated methods/build snapshots intact. Historical evidence remains pinned to its original source.'},
 {'group':'Focused integrity checks','files':['web/tests/ai-project-copy.test.js','web/tests/course-tab-revision.test.js','web/tests/project-body-layout.test.js','affected Settings/source-label and navigation integrity guards'],'change':'Verify adopted Master source/hash, all 13 sections, preserved other-tab text and archived exports against a new bounded adoption record. Run required repository checks where applicable.'}
]
manifest['discoveredAdoptionDependency']='Academic plan currently derives 14 learning-map rows from completeProposal.blocks. Replacing those blocks without retaining the rows would break the academic view. Preserve its content in the academic source rather than relying on the new Master layout.'
(OUT/'scope-and-adoption.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

class Node:
    def __init__(self,tag='root',attrs=()): self.tag,self.attrs,self.children=tag,dict(attrs),[]
class Tree(HTMLParser):
    def __init__(self): super().__init__(); self.root=Node(); self.stack=[self.root]
    def handle_starttag(self,t,a):
        n=Node(t,a);self.stack[-1].children.append(n)
        if t not in {'br','hr','col','img','meta','link','input'}:self.stack.append(n)
    def handle_endtag(self,t):
        if self.stack[-1].tag==t:self.stack.pop()
    def handle_data(self,d): self.stack[-1].children.append(d)
def descendants(n,t):
    if isinstance(n,str):return []
    return ([n] if n.tag==t else [])+[x for c in n.children for x in descendants(c,t)]
def md(n):
    if isinstance(n,str):return n
    body=''.join(md(c) for c in n.children)
    if n.tag in {'strong','b'}:return '**'+body+'**'
    if n.tag=='em':return '*'+body+'*'
    if n.tag=='a':return '['+body+']('+n.attrs.get('href','')+')'
    if n.tag=='code':return '`'+body+'`'
    if n.tag=='pre':return '\n\n```\n'+body.replace('`','').strip()+'\n```\n\n'
    if n.tag=='br':return ' · '
    if n.tag=='li':return '\n- '+body.strip()+'\n'
    if n.tag in {'ul','ol'}:return '\n'+body+'\n'
    if n.tag in {'h2','h3','h4'}:return '\n\n'+('#'*int(n.tag[1]))+' '+body.strip()+'\n\n'
    if n.tag=='summary':return '\n\n**'+body.strip()+'**\n\n'
    if n.tag=='table':
        rows=[]
        for row in descendants(n,'tr'):
            cells=[re.sub(r'\s+',' ',md(c)).strip().replace('|','\\|') for c in row.children if isinstance(c,Node) and c.tag in {'th','td'}]
            rows.append('| '+' | '.join(cells)+' |')
        return '\n\n'+rows[0]+'\n| '+' | '.join(['---']*(rows[0].count('|')-1))+' |\n'+'\n'.join(rows[1:])+'\n\n'
    if n.tag in {'p','div','figure','figcaption','details'}:return '\n\n'+body.strip()+'\n\n'
    return body
def to_md(html):
    p=Tree();p.feed(html)
    return re.sub(r'\n{3,}','\n\n',md(p.root)).strip()
markdown='# Saqr Master Proposal\n\n**Autonomous Sourcing Intelligence**\n\nFormal research title: Autonomous Supply Market Research and Commercial Sourcing.\n\nProposed v2.0 · 19 October 2026 · Complete replacement draft for review.\n\n'
for s in sections:markdown+='## '+str(s['number'])+'. '+s['title']+'\n\n'+to_md(s['html'])+'\n\n'
markdown+='## References\n\n'+to_md(references)+'\n'
(OUT/'master-proposal.md').write_text(markdown)
(OUT/'master-v1.10-to-v2.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),markdown.splitlines(True),fromfile='Locked Master v1.10',tofile='Proposed Master v2.0')))

def inline(s):
    s=escape(s)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s
def render_md(text):
    result=[];paragraph=[];rows=[];items=[]
    def flush():
        if paragraph:result.append('<p>'+inline(' '.join(paragraph))+'</p>');paragraph.clear()
        if items:result.append('<ul>'+''.join('<li>'+inline(x)+'</li>' for x in items)+'</ul>');items.clear()
        if rows:
            result.append(table([inline(x) for x in rows[0]],[[inline(x) for x in row] for row in rows[1:]]));rows.clear()
    for line in text.splitlines():
        if line.startswith('|'):
            if not re.match(r'^\|[\s:|\-]+\|$',line):rows.append([x.strip() for x in line.strip('|').split('|')])
        elif line.startswith('#'):
            flush();level=min(len(line)-len(line.lstrip('#')),4);result.append(f'<h{level}>'+inline(line.lstrip('# ').strip())+f'</h{level}>')
        elif re.match(r'^(?:\d+\.|-) ',line):
            if paragraph or rows:flush()
            items.append(re.sub(r'^(?:\d+\.|-) ','',line))
        elif not line.strip():flush()
        else:paragraph.append(line)
    flush();return '\n'.join(result)

nav=''.join(f'<a href="#section-{s["number"]}"><span>{s["number"]:02}</span>{escape(s["title"])}</a>' for s in sections)+'<a href="#references"><span>R</span>References</a>'
article=''.join(f'<section class="chapter" id="section-{s["number"]}" data-section="{s["number"]}"><div class="section-label">MASTER PROPOSAL · {s["number"]:02} / 13</div><h2>{s["number"]}. {escape(s["title"])}</h2>{s["html"]}</section>' for s in sections)+f'<section class="chapter" id="references"><h2>References</h2>{references}</section>'
carryrows=[]
for c in carry:
    destinations=' · '.join(f'<a href="#section-{number}">§{number}</a>' for number in re.findall(r'\d+',c['after']))
    carryrows.append([f'<strong>{escape(c["area"])}</strong><p class="meta">{escape(c["before"])}</p>',bullets(c['kept']),bullets(c['changed']),f'<strong>New Master</strong><p>{destinations}</p><p>{escape(c["support"])}</p>'])
carryhtml=table(['Carry-over area','Preserved in the replacement','What changes','New home'],carryrows)

orig_sections=re.findall(r'^## (.+)$',original,re.M)
homes=['§§1–3, 13','§§1–3, 11','§4','§§4, 7, 9','§§5–8','§§9, 12; supporting protocols','§§3, 8, 12–13; original course submissions','§§6, 8, 10','§§11, 13','§§1, 9, 13','§§2, 12; original course briefs and v1.10 history','§§4, 6–7, 9; current architecture supersedes dated implementation status']
carryhtml+='<h3>Every original top-level section has a disposition</h3>'+table(['Original Master section','Replacement or retained supporting home'],[[escape(a),escape(b)] for a,b in zip(orig_sections,homes)])

diffhtml='<p>These are the exact wording changes from the revised Production base to the proposed Master. The original Master is preserved in full alongside a complete source diff.</p><p class="file-links"><a href="master-v1.10-to-v2.diff">Full old Master → new Master diff</a><a href="before/master-v1.10.md">Original Master v1.10</a><a href="production-to-master.diff">Production → Master diff</a></p>'
for d in diffs:
    diffhtml+=f'<details><summary>§{d["section"]} · {escape(d["title"])}</summary><pre class="diff">{escape(d["diff"])}</pre></details>'
diffhtml+='<h3>New sections added to the Production base</h3><p>§12 carries the NLP features and independent language study. §13 carries the whole-product roadmap, planned reranking, live communication, decision notices and later capstone release gates.</p>'

supporthtml='<p class="notice">Exact retained passages from locked v1.10. The new Master carries their essential commitments; these excerpts preserve the longer protocols and their original wording. Dates and links inside these excerpts belong to the archived source.</p>'
for p in protocols:supporthtml+=f'<section class="chapter" id="{p["id"]}"><div class="section-label">EXACT SUPPORTING EXCERPT · {escape(p["source"])}</div><h2>{escape(p["title"])}</h2>{render_md(p["text"])}</section>'

adoption='<h2>Concrete replacement scope</h2><div class="before-after"><article><div class="section-label">BEFORE</div><h3>Two different purposes overlap</h3><p>Master v1.10 provides whole-product and research depth. The revised AI in Production draft provides clearer positioning, agent controls and operating plans, but remains a course submission.</p></article><article><div class="section-label">AFTER · PROPOSED</div><h3>One whole-product Master</h3><p>Use the revised draft as the base; carry across the five essential areas; keep independent course submissions. Preserve v1.10 as archived history after adoption.</p></article></div>'
adoption+='<h3>Required when adopting the new Master</h3>'+bullets(manifest['requiredOnAdoption'])+'<h3>Separate work excluded from this replacement</h3>'+bullets(manifest['optionalNotAuthorized'])
adoption+='<h3>Affected representations</h3>'+table(['Representation','Files','Bounded synchronization'],[[escape(x['group']),bullets([escape(f) for f in x['files']]),escape(x['change'])] for x in manifest['affectedRepresentationsOnAdoption']])
adoption+='<p class="notice"><strong>Existing dependency to preserve:</strong> '+escape(manifest['discoveredAdoptionDependency'])+'</p>'
adoption+='''<h3>Parallel chat reconciliation</h3><p><strong>Discuss the five agents</strong> is preparing the full reranking implementation plan. The current status is <strong>proposal only, awaiting implementation approval</strong>. Its proposed stage is reflected in §§7, 9, 11 and 13. BM25 stays default; reranking is not implemented; live operations remain disabled. <a href="/docs/reviews/2026-10-19-reranking-plan/index.html">Inspect the parallel plan</a>.</p>
<h3>Preservation and adoption boundary</h3><p>This review creates separate draft files. The active Master, all five AI Project tabs, Applied NLP, supporting appendix, professor-comments page, exports and product runtime remain unchanged. No PDF or PPT has been regenerated.</p><p>The repository requires <q>Show the conceptual before/after and a concrete wording, design, behavior or code diff</q> and <q>Preserve the previous version and wait for explicit approval of that bounded change.</q> The complete wording, carry-over map and exact diffs here make the replacement reviewable before changing active authority.</p><p class="file-links"><a href="scope-and-adoption.json">Scope and synchronization list</a><a href="protected-source-hashes.json">Preserved-source hashes</a><a href="master-proposal.md">Editable Master source</a></p>'''

html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Saqr Master Proposal replacement draft</title><link rel="stylesheet" href="review.css"></head><body>
<header class="page-header"><div class="eyebrow">SAQR / WHOLE PRODUCT / REPLACEMENT DRAFT</div><h1>Saqr Master Proposal</h1><p>Revised Production foundation + the five essential carry-overs</p><div class="header-meta"><span>V2.0 PROPOSED · 19 OCTOBER 2026</span><span>13 SECTIONS · MASTER V1.10 PRESERVED</span></div></header>
<nav class="tabs" aria-label="Review views"><button type="button" role="tab" aria-selected="true" aria-controls="proposal" id="tab-proposal" data-view="proposal">New Master</button><button type="button" role="tab" aria-selected="false" aria-controls="carry" id="tab-carry" data-view="carry">What carries over</button><button type="button" role="tab" aria-selected="false" aria-controls="changes" id="tab-changes" data-view="changes">Exact changes</button><button type="button" role="tab" aria-selected="false" aria-controls="support" id="tab-support" data-view="support">Supporting protocols</button><button type="button" role="tab" aria-selected="false" aria-controls="adoption" id="tab-adoption" data-view="adoption">Adoption scope</button></nav>
<main><div class="status-line"><strong>Complete draft for review</strong><span>Active proposal and project tabs are unchanged.</span><a href="master-proposal.md">Editable source ↗</a></div>
<div role="tabpanel" id="proposal" aria-labelledby="tab-proposal"><div class="reading-layout"><article>'''+article+'''</article><aside class="contents"><div class="eyebrow">EXPLORE THE MASTER</div>'''+nav+'''<div class="aside-note">Current retrieval: BM25.<br>Hybrid: offline experiment.<br>Reranking: planned.<br>Outlook loop: planned.</div></aside></div></div>
<div role="tabpanel" id="carry" aria-labelledby="tab-carry" hidden><h2>Five carry-overs preserved</h2><p>The revised Production draft becomes the foundation. These commitments keep the replacement broad enough to serve as Saqr’s complete Master.</p>'''+carryhtml+'''</div>
<div role="tabpanel" id="changes" aria-labelledby="tab-changes" hidden><h2>Exact wording changes</h2>'''+diffhtml+'''</div>
<div role="tabpanel" id="support" aria-labelledby="tab-support" hidden>'''+supporthtml+'''</div>
<div role="tabpanel" id="adoption" aria-labelledby="tab-adoption" hidden>'''+adoption+'''</div></main><footer>Separate editable review · Commercial Centre theme · No live activation or export regeneration</footer><script src="review.js"></script></body></html>'''
# Both local servers already exist; preserve app links at their actual origin.
html=html.replace('href="/src/ai-project/','href="http://127.0.0.1:4310/src/ai-project/')
html=html.replace('href="../../COURSES/','href="http://127.0.0.1:4310/src/ai-project/COURSES/')
for view in ['proposal','carry','changes','support','adoption']:
    html=html.replace('id="'+view+'"','id="pane-'+view+'"').replace('aria-controls="'+view+'"','aria-controls="pane-'+view+'"')
(OUT/'index.html').write_text(html)
print(json.dumps({'sections':len(sections),'carryOverAreas':len(carry),'protectedFiles':len(protected),'output':str(OUT)},indent=2))

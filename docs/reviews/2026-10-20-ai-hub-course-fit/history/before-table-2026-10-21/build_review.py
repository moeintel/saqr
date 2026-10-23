"""Generate only this separate review; do not modify Saqr or course sources."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib, json, re
from week_recommendations import WEEKS
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name, data):
    (OUT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
lock = read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
source = ROOT/lock['canonicalPath']
assert sha(source) == lock['canonicalSha256']
master = source.read_text()
question = next(p for p in master.split('\n\n') if p.startswith('**AI in Production question:**'))
inventory = read(OUT/'live-source-inventory.json')
old = read(OUT/'history/before-expansion-2026-10-21/review.json')
DOCS = {
    'prefix': ('vLLM · prefix caching', 'https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/'),
    'tuning': ('vLLM · optimization and tuning', 'https://docs.vllm.ai/en/latest/configuration/optimization/'),
    'metrics': ('vLLM · production metrics', 'https://docs.vllm.ai/en/latest/usage/metrics/'),
    'parallel': ('vLLM · parallelism and scaling', 'https://docs.vllm.ai/en/latest/serving/parallelism_scaling/'),
    'dynamo': ('NVIDIA Dynamo · disaggregated serving', 'https://docs.nvidia.com/dynamo/components/router/disaggregated-serving'),
    'dynamo-routing': ('NVIDIA Dynamo · KV-aware routing', 'https://docs.nvidia.com/dynamo/cli/kv-aware-routing/overview'),
    'probes': ('Kubernetes · startup, readiness and liveness', 'https://kubernetes.io/docs/concepts/workloads/pods/probes/'),
    'otel': ('OpenTelemetry · Python instrumentation', 'https://opentelemetry.io/docs/languages/python/instrumentation/'),
    'mlflow': ('MLflow · experiment tracking', 'https://mlflow.org/docs/latest/ml/tracking/'),
    'terraform': ('Terraform · review an execution plan', 'https://developer.hashicorp.com/terraform/cli/commands/plan'),
    'prometheus': ('Prometheus · metrics and alerting', 'https://prometheus.io/docs/introduction/overview/'),
    'grafana': ('Grafana · dashboards', 'https://grafana.com/docs/grafana/latest/visualizations/dashboards/'),
    'course': ('AI Hub · public course overview', 'https://agent-as-a-service-five.vercel.app/ai-in-production-course.html'),
}
for w in WEEKS:
    src = inventory['coverage'][w['week']-1]
    w.update(title=src['title'].split(', ',1)[-1], source=src['url'], coverage=src['status'])
    assert all(k in DOCS for k in w['docs'])
assert [w['week'] for w in WEEKS] == list(range(1,15))

def link(url, text, external=False):
    attrs = ' target="_blank" rel="noopener"' if external else ''
    return '<a href="'+e(url,quote=True)+'"'+attrs+'>'+e(text)+(' ↗' if external else '')+'</a>'
def ul(items):
    return '<ul>'+''.join('<li>'+e(s)+'</li>' for s in items)+'</ul>'
def table(head, rows, cls=''):
    return '<div class="table-wrap"><table class="'+cls+'"><thead><tr>'+''.join('<th scope="col">'+e(h)+'</th>' for h in head)+'</tr></thead><tbody>'+rows+'</tbody></table></div>'
def section(id, body, cls=''):
    return '<section id="'+id+'" class="panel '+cls+'" aria-labelledby="'+id+'-title">'+body+'</section>'
def heading(id, eyebrow, title, intro=''):
    return '<p class="eyebrow">'+e(eyebrow)+'</p><h1 id="'+id+'-title" tabindex="-1">'+e(title)+'</h1>'+('<p class="lead">'+e(intro)+'</p>' if intro else '')
def listbox(title, items, cls=''):
    return '<article class="listbox '+cls+'"><h3>'+e(title)+'</h3>'+ul(items)+'</article>'
def pager(n):
    left=link('#week-'+str(n-1),'← Week '+str(n-1)) if n>1 else link('#verdict','← Overview')
    right=link('#week-'+str(n+1),'Week '+str(n+1)+' →') if n<14 else link('#next','Recommended path →')
    return '<nav class="pager" aria-label="Weekly reading">'+left+'<span class="meta">'+str(n).zfill(2)+' / 14</span>'+right+'</nav>'

summary_rows=''.join('<tr><th scope="row">'+link('#week-'+str(w['week']),str(w['week']).zfill(2)+' · '+w['short'])+'</th><td><span class="tag">'+e(w['verdict'])+'</span></td><td>'+e(w['choice'])+'</td></tr>' for w in WEEKS)
priorities=[
 ('Validate one real model service', 'Confirm the named K2 candidate, container and endpoint combination. Pin versions and prove response contracts, context fit, usage and readiness.'),
 ('Compare the approved context policies', 'Keep the model, tools, evidence and serving settings fixed. Use the existing matched state/retrieval, full-refresh and ACC comparisons; retain the simpler policy if ACC adds no justified value.'),
 ('Measure load and overload honestly', 'Report actual concurrent calls, queue and full response time, correct on-time completions, failures and total cost. Token timing needs real streaming measurements.'),
 ('Exercise recovery and release gates', 'Show timeout, stale-state, process failure and restore behavior on the target arrangement. Keep evidence, supplier action history and all new usage intact.'),
 ('Keep a reproducible evidence package', 'Retain manifests, permitted inputs, labels, raw traces and independent scoring. Use MLflow/telemetry only where they make this evidence easier to inspect.')
]
verdict=heading('verdict','START HERE / RECOMMENDATIONS, NOT AN ADOPTED PLAN','What is worth using in Saqr?','Keep the five-agent product. Make its main model service measurable, and prove which context policy works under load and failure.')
verdict+='<div class="decision"><p class="label">THE STRONGEST COURSE FIT</p><p><strong>Week 8 supplies the clearest experiment.</strong> Weeks 1–3 make it measurable; Weeks 7, 10 and 11 make it operable; Weeks 12–13 support Saqr’s existing agent controls.</p><p>My interpretation of Manzoor’s second comment: name the production engineering decision, show the working service, then supply evidence. A feature list or a list of future metrics cannot do that.</p></div>'
verdict+='<div class="reading-path">'+link('#week-8','Start with Week 8 →')+link('#weeks','Compare all 14 weeks')+link('#tools','Choose techniques')+'</div>'
verdict+='<p class="scope-note"><strong>Scope:</strong> this review expands the online course analysis only. Master v2.5, course text, implementation, deployment settings and the other chat’s reranking work remain unchanged.</p>'
verdict+='<h2>Read one week at a time</h2><p>Each week explains the technique, the best fit for Saqr, what exists, what is missing, what to add or defer, and the evidence that would justify it. Use the left rail or the previous/next links.</p>'
verdict+='<div class="pair">'+listbox('What “use now” means',['A recommendation for the current project stage, subject to the existing bounded approval process.','It does not mean the feature is implemented, the experiment has run or Manzoor has accepted the scope.'])+listbox('What was actually reviewed',['Signed-in lessons 1–13, available lab listings and selected Week 8 experiment slides.','Week 14 is locked. Its page uses only the public final-demo outline.'])+'</div>'
verdict+='<h2>The practical priority</h2><ol class="steps">'+''.join('<li><strong>'+e(a)+'</strong><p>'+e(b)+'</p></li>' for a,b in priorities[:3])+'</ol>'
panels=[section('verdict',verdict)]
weeks=heading('weeks','ALL WEEKS / QUICK DECISIONS','Week-by-week decision table','Open any week for its full explanation, Saqr example and recommended proof.')
weeks+='<p class="small">Verdicts are reviewer recommendations. “Later” means a condition must justify the work; it does not mean the topic is irrelevant to learning or separate course assignments.</p>'+table(['Week','My verdict','Best fit for Saqr'],summary_rows,'summary')
panels.append(section('weeks',weeks))

for w in WEEKS:
    n=w['week']; id='week-'+str(n)
    body=pager(n)+heading(id,'WEEK '+str(n).zfill(2)+' / '+w['layer'],w['title'])
    body+='<p class="takeaway">'+e(w['takeaway'])+'</p><div class="decision"><p class="label">MY RECOMMENDATION · '+e(w['verdict'])+'</p><p>'+e(w['choice'])+'</p></div>'
    body+='<h2>1 · Understand the techniques</h2><p class="small">Teaching concepts are paraphrased. The final column is my judgement for Saqr, not a faculty requirement.</p>'
    rows=''.join('<tr><th scope="row">'+e(a)+'</th><td>'+e(b)+'</td><td>'+e(c)+'</td></tr>' for a,b,c in w['techniques'])
    body+=table(['Technique','In plain language','Best use in Saqr'],rows,'techniques')
    body+='<h2>2 · Check what is already there</h2><div class="pair">'+listbox('Already in code or Master',w['already'],'existing')+listbox('Still missing or unverified',w['missing'],'missing')+'</div>'
    body+='<h2>3 · Decide what is worth doing</h2><div class="decisions">'+listbox('Worth adding / strengthening',w['add'],'use')+listbox('Later, only if justified',w['later'],'later')+listbox('Leave out of this build',w['leave'],'leave')+'</div>'
    body+='<h2>4 · Show it with a sourcing case</h2><div class="example"><p class="label">ILLUSTRATIVE EXAMPLE · NOT BUYER EVIDENCE</p><p>'+e(w['example'])+'</p></div><h3>Evidence to bring to the review</h3>'+ul(w['proof'])
    body+='<div class="lab"><p class="label">LAB / COVERAGE NOTE</p><p>'+e(w['lab'])+'</p></div><p class="small resources">'+link(w['source'],'Live Week '+str(n)+' lesson',True)+' · '+' · '.join(link(DOCS[k][1],DOCS[k][0],True) for k in w['docs'])+'</p>'+pager(n)
    panels.append(section(id,body,'week-panel'))

tool_choices=[
 ('Existing Saqr harness + deterministic controls','Keep / strengthen','It already preserves case state, role boundaries and buyer authority. Measure it before replacing orchestration.','A new framework is justified only by a concrete unsupported need, not the word “agent”.'),
 ('One compatible vLLM server','First engine candidate','It is a strong course-aligned candidate for measuring batching, memory and queue behavior behind the existing client.','The named K2 Horizon / A10G / hosting combination must pass real compatibility, output, usage and cost checks. This is not a model switch.'),
 ('Fixed-model context comparison','Primary experiment','It directly tests Saqr’s current evidence and ACC decisions while exposing quality, latency and full cost.','Use the approved variants and counts. Hold serving and the other chat’s retrieval/reranking configuration fixed for attribution.'),
 ('Bounded admission + explicit queue state','High priority recommendation','It gives the service an honest operating limit and makes buyer waits and overload visible.','A measured limit and expiry/fairness behavior must precede any capacity claim.'),
 ('Prefix cache / chunked prefill','Controlled follow-up','They may reduce repeated prompt work or long-prompt interference on a compatible engine.','Check the pinned engine defaults; compare separately from context policy. Protect private case boundaries and current evidence.'),
 ('OpenTelemetry + engine metrics','Lean observability candidate','Use related spans for workflow, retrieval, model wait, validation and controlled actions; connect model-attempt IDs without copying private payloads.','A minimal trace export comes first. Prometheus/Grafana can support sustained metrics, alerts and dashboards if needed; metrics do not replace durable billing receipts.'),
 ('MLflow / versioned run manifests','Tracking candidate','Keep model, corpus, prompt, schema, controller and serving settings alongside results and raw artifacts.','Manifests remain the minimum; add tracking infrastructure only where it helps inspection or the assessed lab requires it.'),
 ('Terraform + existing container recipe','Cloud candidate','Preview a small approved host/network/storage configuration before applying it.','Choose one IaC tool; Pulumi is an alternative. Keep credentials and private data out of repository artifacts.'),
 ('Dynamo / KV-aware fleet routing / P-D split','Conditional later','Useful when multiple workers, repeated prefixes or measured prefill/decode interference justify a fleet.','First show a bottleneck and include KV transfer, warmup, queueing and idle-capacity costs. A case worker is not an inference fleet.'),
 ('Multi-model routing / Switchyard','Conditional later','Potentially useful if labelled tasks show a real capability/cost split across models.','Validate the gateway’s current support before selection. Score fallbacks and hard cases; the initial design remains one validated model.'),
 ('TP / PP / expert parallelism / MIG / Kubernetes','Learn; add only on a trigger','These address model fit, cluster capacity or shared-hardware operation.','One replica that fits and meets the measured envelope does not need all these platforms. Exclusion needs an explanation, not fabricated benchmarks.'),
 ('Semantic response caching / LoRA / SFT / DPO','Defer / separate study','Specialization and answer reuse need their own labels, resources, quality and freshness evidence.','A similar quotation is not the same current offer. K2 adaptation and learned ACC remain later capstone work; response caching is not KV reuse.')
]
tools=heading('tools','TECHNIQUES / RANKED FOR THIS PROJECT','Which techniques should you choose?','There is no universally best stack. These choices follow Saqr’s present boundaries and the evidence still missing.')
tools+='<p class="notice"><strong>The main decision:</strong> one real endpoint, a fixed-model context experiment, visible queueing, complete accounting and tested recovery. Advanced infrastructure is conditional.</p>'
tools+=table(['Technique / tool','Decision','Why it is useful','Condition / boundary'],''.join('<tr><th scope="row">'+e(a)+'</th><td><span class="tag">'+e(b)+'</span></td><td>'+e(c)+'</td><td>'+e(d)+'</td></tr>' for a,b,c,d in tool_choices),'tools')
tools+='<h2>Three caches that must not be confused</h2>'+table(['Cache','What is reused','Saqr boundary'],''.join('<tr><th scope="row">'+e(a)+'</th><td>'+e(b)+'</td><td>'+e(c)+'</td></tr>' for a,b,c in [
 ('KV / prefix cache','Intermediate attention computation for an identical prompt prefix.','Does not create supplier facts or establish evidence freshness; gains depend on actual prefix reuse.'),
 ('Embedding / retrieval cache','Representations or search component work.','Permission, source revision and current evidence checks still apply. Preserve the other chat’s governance.'),
 ('Semantic answer cache','A previous answer to an input judged similar.','High risk for changing prices, availability, requirements and negotiation mandates; not a default recommendation.')]))
tools+='<p class="small">Technical source checks: '+link(DOCS['prefix'][1],DOCS['prefix'][0],True)+' · '+link(DOCS['tuning'][1],DOCS['tuning'][0],True)+' · '+link(DOCS['dynamo'][1],DOCS['dynamo'][0],True)+' · '+link(DOCS['otel'][1],DOCS['otel'][0],True)+' · '+link(DOCS['mlflow'][1],DOCS['mlflow'][0],True)+' · '+link(DOCS['terraform'][1],DOCS['terraform'][0],True)+'</p>'
panels.append(section('tools',tools))

q=heading('question','MANZOOR COMMENT 02 / DISCUSSION ONLY','Does the question connect to the course?','Yes, in intent. The missing step is to identify the production decision and execute the evidence needed to defend it.')
q+='<div class="pair question-pair"><article class="listbox"><p class="label">CURRENT · EXACT MASTER V2.5 §3</p><p>'+e(question.replace('**',''))+'</p></article><article class="listbox"><p class="label">POSSIBLE SHARPER QUESTION · NOT APPLIED</p><p>'+e(old['discussionDraftQuestion'])+'</p></article></div>'
q+='<h2>What this would actually mean</h2>'+ul(['The product remains the full five-agent sourcing service. Context policy is the primary comparison variable, not a replacement product.','The application harness constructs evidence and controls actions; the serving engine executes the model; the host/platform supplies capacity. Name the layer being changed and keep other layers controlled.','Score usable whole-case packages, mandatory-condition errors and unsupported conclusions. Role-level timings explain causes but do not replace the whole-case outcome.','Preserve the existing forty episodes and 240 main runs, operating allowances and review requirements. Calibration and any additional diagnostics need a declared allowance.'])
q+='<h2>A concrete explanation for your meeting</h2><blockquote>I am building the full sourcing service. For AI in Production, I will test how its context policy affects correct task completion, latency and total cost on one validated model service, including raised load and failures. I will compare the approved baselines and ACC, and keep the simpler approach if ACC does not justify its cost.</blockquote><p class="small">Proposed explanation for discussion, not a new approved commitment or a claim that tests have run.</p>'
q+='<h2>Three points only Manzoor can settle</h2>'+ul(['Is the fixed-model context/harness experiment sufficient depth, or does he expect a separate serving-engine or fleet comparison?','What target deployment, IaC and observability evidence must the semester project demonstrate?','Is permitted replay/sandbox supplier correspondence acceptable for the assessment, with live Outlook integration kept behind its own release gates?'])
q+='<p>'+link('#week-8','Read the Week 8 recommendation →')+'</p>'
panels.append(section('question',q))

build=heading('build','IMPLEMENTATION / INSPECTED SOURCES','What Saqr already has','Implemented foundations, approved intent and completed evidence are different states.')
build+=table(['Area','Observed state','Limit / source'],''.join('<tr><th scope="row">'+e(a)+'</th><td>'+e(b)+'</td><td><p>'+e(d)+'</p>'+link('/'+c,'Inspect source')+'</td></tr>' for a,b,c,d in old['buildEvidence']))
build+='<h2>What these records do not establish</h2>'+ul(['The current API health route reports app/authentication state, not a validated ready main model.','The provider reads complete JSON and records total latency. That is not streamed TTFT or ITL.','The dated 25-case replay used zero runtime model calls. It supports local persistence/fault behavior, not GPU serving performance or buyer savings.','The controller protocol is prepared, not executed. Separate neural retrieval/reranking measurements are not main-model serving results.'])
build+='<p class="notice">The other chat’s work remains separate. Reranking stays planned in Master v2.5. This review does not change its implementation, settings, evaluation or promotion status.</p>'
panels.append(section('build',build))
next_body=heading('next','ONE RECOMMENDED PATH / SUBJECT TO APPROVAL','What I would do next','Five bounded steps. Each produces evidence that the next step depends on.')
next_body+='<ol class="steps">'+''.join('<li><h2>'+e(a)+'</h2><p>'+e(b)+'</p></li>' for a,b in priorities)+'</ol>'
next_body+='<h2>What to learn without adding it to the product</h2><p>Study distributed training, tensor/pipeline/expert parallelism, GPU partitioning, fleet routing and prefill/decode disaggregation through their course labs. You can explain their tradeoffs and justify excluding them from the present Saqr build. Excluding a tool from Saqr does not waive a separate assessed course exercise.</p><p>Before revising scope, use the three faculty questions on the course-question page. This review does not authorize endpoint spend, model calls, infrastructure changes or new live supplier actions.</p>'+link('#question','Review the course question →')
panels.append(section('next',next_body))

glossary=[('Harness','Application code that prepares a model request, checks the response and controls effects.'),('Prefill / decode','Process the input prompt, then generate output tokens.'),('TTFT / ITL','Time to first generated token / gaps between later tokens; first network byte is not necessarily a token.'),('Queue / full task latency','Wait before service / complete elapsed time through validation and the task outcome. Buyer and supplier waiting must be distinguished.'),('p50 / p95','Median wait / a wait exceeded by about 5% of observations; retain sample count and failures.'),('Throughput / goodput','All completions per time / useful completions meeting declared criteria per time. Saqr also needs quality and authority checks.'),('SLI / SLO / SLA','Observed indicator / chosen service target / contractual agreement. Proposed SLOs are not measured results or an SLA.'),('TP / PP / DP / EP','Tensor, pipeline, data and expert parallelism; these split model work, not business personas.'),('IaC / drift','Versioned infrastructure definition / a difference between actual and approved infrastructure.'),('Shadow / canary','A candidate evaluated without controlling real effects / a candidate exposed to a limited share of eligible traffic after gates.')]
g=heading('glossary','PLAIN LANGUAGE / QUICK REFERENCE','Terms without the noise')+table(['Term','Meaning'],''.join('<tr><th scope="row">'+e(a)+'</th><td>'+e(b)+'</td></tr>' for a,b in glossary))
panels.append(section('glossary',g))

s=heading('sources','SOURCE AUTHORITY / SCOPE / LIMITS','What supports this review')
s+=ul(['Course coverage was scanned online on 20 October; this expanded interpretation and technical-doc check is dated 21 October 2026. Signed-in lesson titles control this weekly map; some public overview titles differ.','Lessons 1–13 were scanned, with available lab listings and selected Week 8 experiment slides. This is not a claim that every linked notebook or slide was exhaustively audited. Week 14 remained locked.','Lesson examples, simulations and sample metrics are not Saqr results. The university photographer examples are hypothetical illustrations, not observed buyer evidence.','“Best fit”, inclusion/exclusion decisions and evidence recommendations are reviewer interpretation. The official Fall syllabus, supplied brief and faculty direction control assessment.'])
s+='<h2>Course and active sources</h2><p>'+link(DOCS['course'][1],DOCS['course'][0],True)+' · '+link('/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf','Official Fall syllabus')+' · '+link('/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md','Supplied proposal brief')+' · '+link('/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-vllm-assignment.md','Supplied vLLM assignment')+' · '+link('/'+lock['canonicalPath'],'Master v2.5 source')+'</p>'
s+='<h2>Official technical references</h2><p>Vendor documents support the mechanisms below; they do not establish candidate compatibility or a Saqr result. Pin documentation and software versions when executing an experiment.</p>'
s+=ul([])+''.join('<p>'+link(url,title,True)+'</p>' for key,(title,url) in DOCS.items() if key!='course')
s+='<h2>Preservation and history</h2><p>Only this review folder was edited. Previous review files were preserved before expansion. Active sources were hashed at the start; any observed concurrent changes are reported separately rather than overwritten.</p><p>'+link('history/before-expansion-2026-10-21/index.html','Previous review')+' · '+link('live-source-inventory.json','Live scan inventory')+' · '+link('review.json','Expanded structured recommendations')+' · '+link('verification.json','Preservation checks')+' · '+link('scope.json','Authorized scope')+'</p><p class="hash">Master SHA-256: '+lock['canonicalSha256']+'</p>'
panels.append(section('sources',s))
nav=[('verdict','Start here'),('weeks','All weeks · decision table'),('tools','Technique choices'),('question','Course question'),('build','What already exists'),('next','Recommended path')]
rail='<nav class="rail" aria-label="Review navigation"><p class="eyebrow">READING GUIDE</p>'+''.join(link('#'+a,b) for a,b in nav)+'<p class="eyebrow weeks-label">WEEK BY WEEK</p>'+''.join('<a class="week-link" href="#week-'+str(w['week'])+'"><span class="week-num">'+str(w['week']).zfill(2)+'</span><span>'+e(w['short'])+'</span></a>' for w in WEEKS)+'<div class="rail-end">'+link('#glossary','Plain-language glossary')+link('#sources','Sources / limits')+'</div></nav>'
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · AI in Production · Weekly recommendations</title><link rel="stylesheet" href="review.css"></head><body><a class="skip-link" href="#main">Skip to reading area</a><header><div><p class="eyebrow">SAQR / AI IN PRODUCTION / COURSE REVIEW</p><p class="header-title">What to use. What to prove. What can wait.</p></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only</p></header><div class="layout">'+rail+'<main id="main">'+''.join(panels)+'</main></div><footer>Recommendations only · Master, course text, implementation and other-chat work unchanged.</footer><script src="review.js"></script></body></html>'
(OUT/'index.html').write_text(html)
report=dict(date='2026-10-21',status='Separate reviewer recommendations; not adopted scope or faculty approval',activeMaster=old['activeMaster'],coverage=old['coverage'],sourceInventory='live-source-inventory.json',weeks=WEEKS,currentQuestion=question,discussionDraftQuestion=old['discussionDraftQuestion'],recommendation=old['recommendation'],priorities=priorities,techniqueChoices=tool_choices,buildEvidence=old['buildEvidence'],officialReferences=DOCS,scope='Review folder only; no proposal, course, code, settings, exports, live actions or other-chat changes.')
dump('review.json',report)
dump('scope.json',dict(date='2026-10-21',authorization='User requested full recommendations for each week, the most suitable techniques, worthwhile additions, exclusions and an easier read.',approvedChange='Expand the separate AI Hub course-fit review; preserve the previous review.',requiredSynchronization=['index.html','review.css','review.js','week_recommendations.py','build_review.py','review.json','verification.json'],exclusions=['Master and all proposal wording','Course text and source documents','Application code, dependencies and settings','The other chat’s retrieval/reranking work','Deployment, model calls, notebooks, quizzes, email and paid operations','PDF/PPT exports'],optionalWorkImplemented=[]))
class Check(HTMLParser):
    def __init__(self): super().__init__(); self.ids=[]; self.hrefs=[]
    def handle_starttag(self,t,a):
        d=dict(a)
        if 'id' in d:self.ids.append(d['id'])
        if t=='a':self.hrefs.append(d.get('href',''))
h=Check();h.feed(html)
assert len(h.ids)==len(set(h.ids))
assert all(x[1:] in h.ids for x in h.hrefs if x.startswith('#'))
assert len(re.findall('class="panel week-panel"',html))==14
assert all((ROOT/x[1:]).is_file() for x in h.hrefs if x.startswith('/'))
base=read(OUT/'expansion-baseline.json')['files']
concurrent=[dict(path=p,before=v,observed=sha(ROOT/p) if (ROOT/p).is_file() else None) for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
# These changes are observations, never authority to alter or accept other work.
protected=[lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
protected += [p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
assert all(p in base and sha(ROOT/p)==base[p] for p in protected)
old_manifest=read(OUT/'history/before-expansion-2026-10-21/manifest.json')
assert all(sha(OUT/'history/before-expansion-2026-10-21'/p)==v for p,v in old_manifest.items())
dump('verification.json',dict(date='2026-10-21',status='Separate review generated; active Master/course sources preserved',weeksMapped=14,liveLessonsScanned=13,week14='Locked; public outline only',techniqueRows=sum(len(w['techniques']) for w in WEEKS),uniqueHtmlIds=len(h.ids),internalAnchorsValid=True,localSourceLinksValid=True,masterSha256=sha(source),masterMatchesLock=True,protectedFilesUnchanged=len(protected),baselineFilesChecked=len(base),concurrentExternalObservations=concurrent,filesOutsideReviewWrittenByThisTask=[],previousReviewArchiveVerified=True,productTestsRun=False,modelsDeploymentsQuizzesOrSupplierActionsRun=False,browserVerification='Pending'))
print(json.dumps(dict(weeks=14,techniqueRows=sum(len(w['techniques']) for w in WEEKS),protectedFilesUnchanged=len(protected),concurrentChangesObserved=len(concurrent),masterMatchesLock=True)))

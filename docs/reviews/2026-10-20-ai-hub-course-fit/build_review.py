"""Build the startup decision map without changing Saqr or its proposals."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import hashlib,json,re
from concept_reconciliation import CONCEPTS
from current_build_status import STATUS,SOURCES
from startup_decisions import DECISIONS
from concise_copy import COPY, apply_copy
from table_recommendations import ROWS
from decision_tradeoffs import TRADEOFFS
from concrete_work import PLANS
from recommended_choices import CHOICES, LABELS as CHOICE_LABELS
from plain_decisions import PLAIN, REASONS as PLAIN_REASONS
from product_value import VALUE
from everyday_decisions import EASY
from simple_concepts_build import SIMPLE
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
prior=read(OUT/'history/before-table-2026-10-21/review.json')
course={w['week']:w for w in prior['weeks']};meta={w['week']:w for w in ROWS}
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
previous=OUT/'history/before-concise-copy-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
interaction_previous=OUT/'history/before-decision-controls-2026-10-21'
interaction_manifest=read(interaction_previous/'manifest.json')
assert all(sha(interaction_previous/p)==v for p,v in interaction_manifest.items())
filter_previous=OUT/'history/before-multiselect-filters-2026-10-21'
filter_manifest=read(filter_previous/'manifest.json')
assert all(sha(filter_previous/p)==v for p,v in filter_manifest.items())
persistence_previous=OUT/'history/before-persistent-filters-2026-10-21'
persistence_manifest=read(persistence_previous/'manifest.json')
assert all(sha(persistence_previous/p)==v for p,v in persistence_manifest.items())
tradeoff_previous=OUT/'history/before-decision-tradeoffs-2026-10-21'
tradeoff_manifest=read(tradeoff_previous/'manifest.json')
assert all(sha(tradeoff_previous/p)==v for p,v in tradeoff_manifest.items())
simple_previous=OUT/'history/before-simple-decisions-2026-10-21'
simple_manifest=read(simple_previous/'manifest.json')
assert all(sha(simple_previous/p)==v for p,v in simple_manifest.items())
recommendation_previous=OUT/'history/before-simple-recommendations-2026-10-21'
recommendation_manifest=read(recommendation_previous/'manifest.json')
assert all(sha(recommendation_previous/p)==v for p,v in recommendation_manifest.items())
clear_previous=OUT/'history/before-clear-tradeoffs-2026-10-21'
clear_manifest=read(clear_previous/'manifest.json')
assert all(sha(clear_previous/p)==v for p,v in clear_manifest.items())
cross_previous=OUT/'history/before-cross-column-review-2026-10-21'
cross_manifest=read(cross_previous/'manifest.json')
assert all(sha(cross_previous/p)==v for p,v in cross_manifest.items())
types_previous=OUT/'history/before-decision-work-types-2026-10-22'
types_manifest=read(types_previous/'manifest.json')
assert all(sha(types_previous/p)==v for p,v in types_manifest.items())
concrete_previous=OUT/'history/before-concrete-work-2026-10-22'
concrete_manifest=read(concrete_previous/'manifest.json')
assert all(sha(concrete_previous/p)==v for p,v in concrete_manifest.items())
scan_previous=OUT/'history/before-aligned-scan-2026-10-22'
scan_manifest=read(scan_previous/'manifest.json')
assert all(sha(scan_previous/p)==v for p,v in scan_manifest.items())
choice_previous=OUT/'history/before-recommended-choices-2026-10-22'
choice_manifest=read(choice_previous/'manifest.json')
assert all(sha(choice_previous/p)==v for p,v in choice_manifest.items())
recommendation_filter_previous=OUT/'history/before-recommendation-filter-2026-10-22'
recommendation_filter_manifest=read(recommendation_filter_previous/'manifest.json')
assert all(sha(recommendation_filter_previous/p)==v for p,v in recommendation_filter_manifest.items())
plain_previous=OUT/'history/before-plain-decisions-2026-10-22'
plain_manifest=read(plain_previous/'manifest.json')
assert all(sha(plain_previous/p)==v for p,v in plain_manifest.items())
consistency_previous=OUT/'history/before-plain-consistency-2026-10-22'
consistency_manifest=read(consistency_previous/'manifest.json')
assert all(sha(consistency_previous/p)==v for p,v in consistency_manifest.items())
value_previous=OUT/'history/before-product-value-2026-10-22'
value_manifest=read(value_previous/'manifest.json')
assert all(sha(value_previous/p)==v for p,v in value_manifest.items())
everyday_previous=OUT/'history/before-everyday-decisions-2026-10-22'
everyday_manifest=read(everyday_previous/'manifest.json')
assert all(sha(everyday_previous/p)==v for p,v in everyday_manifest.items())
simple_build_previous=OUT/'history/before-simple-concepts-build-2026-10-22'
simple_build_manifest=read(simple_build_previous/'manifest.json')
assert all(sha(simple_build_previous/p)==v for p,v in simple_build_manifest.items())
meaning_previous=OUT/'history/before-four-column-meaning-audit-2026-10-22'
meaning_manifest=read(meaning_previous/'manifest.json')
assert all(sha(meaning_previous/p)==v for p,v in meaning_manifest.items())
BASE_DECISIONS,BASE_STATUS=DECISIONS,STATUS
DECISIONS,STATUS=apply_copy(DECISIONS,STATUS)
assert set(DECISIONS)==set(STATUS)==set(TRADEOFFS)=={c['id'] for c in CONCEPTS}
assert set(PLANS)==set(DECISIONS)==set(CHOICES)==set(PLAIN) and len(PLANS)==80
assert set(PLAIN_REASONS)<=set(CHOICES)
assert set(VALUE)==set(EASY)==set(SIMPLE)==set(CHOICES) and len(VALUE)==80
assert all(set(v)=={'topic','meaning','has','missing'} and all(v.values()) for v in SIMPLE.values())
assert all(len(' '.join(v.values()).split())<=50 for v in SIMPLE.values())
assert all(set(v)=={'action','help','downside','worth'} and all(v.values()) for v in EASY.values())
assert all(len(' '.join(v.values()).split())<=50 for v in EASY.values())
assert all(set(v)=={'reason','scope','leave_out','value','burden','gate'} and all(v.values()) for v in VALUE.values())
assert all(len(" ".join(v.values()).split())<=75 for v in VALUE.values())
assert all(set(v)=={'explanation','have','need','next','done','gain','cost','worth'} and all(v.values()) for v in PLAIN.values())
assert all(len(v['explanation'].split())<=22 for v in PLAIN.values())
assert all(set(v)=={'choice','label','reason'} and v['label']==CHOICE_LABELS[v['choice']] and 1<=len(v['reason'].split())<=20 for v in CHOICES.values())
assert all(set(v)=={'keep','build','done'} and all(v.values()) for v in PLANS.values())
assert all(set(v)=={'gain','cost','worth'} and all(v.values()) for v in TRADEOFFS.values())
assert all(all(v.get(k) for k in ['fit','use','verdict','action','gain','cost','build_state']) for v in DECISIONS.values())
FIT={'Direct':'Applies directly','Provider':'Through the host','Later':'For later','Foundation':'Learn & apply','Alternative':'Optional alternative','Class':'Class experiment'}
assert all(v['fit'] in FIT for v in DECISIONS.values())
PLAIN_STATES={'Baseline only':'Basic setup only','Built locally':'Works locally','Class test planned':'Class test planned','External model':'Online model','Local recipes only':'Local setup only','Not built':'Not built','Not measured':'Not measured','Not verified':'Not checked','Partial':'Partly built','Single model':'One generation model'}
assert all(v['build_state'] in PLAIN_STATES for v in DECISIONS.values())
DECISION_GROUP={'Add next':'add','Test first':'test','Candidate for class':'test','Class test':'test','Keep & finish':'keep','Keep':'keep','Later':'later','Skip for launch':'skip','Use provider':'provider','Learn only':'learn','Choose one':'decide'}
assert all(v['verdict'] in DECISION_GROUP for v in DECISIONS.values())
RECOMMENDATIONS={
 'Add next':('Use in Saqr','use'),'Keep & finish':('Use in Saqr','use'),
 'Keep':('Use in Saqr','use'),'Use provider':('Use in Saqr','use'),
 'Learn only':('Use in Saqr','use'),
 'Test first':('Test first','test'),'Candidate for class':('Test first','test'),
 'Class test':('Test first','test'),'Choose one':('Test first','test'),
 'Later':('Later','later'),'Skip for launch':('Skip','skip'),
}
# Learning applies through existing models; this does not recommend rebuilding them.
# Pulumi remains a conditional alternative to Terraform, not a second adopted stack.
assert set(RECOMMENDATIONS)==set(DECISION_GROUP)
WORK_TYPES={
 'need':'Saqr needs this',
 'check':'Built—check / finish',
 'class':'Optional class test',
 'defer':'Not needed now',
}
WORK_GROUPS={
 'need':'01.01 01.02 01.03 01.06 02.05 07.03 08.01 08.02 08.04 08.08 08.13 10.01 11.01 12.01 13.01 13.04 13.05 14.01 14.02',
 'check':'01.07 02.07 03.05 04.01 04.06 05.05 06.05 07.01 07.04 08.06 08.07 08.09 09.04 10.02 10.03 10.05 11.03 11.05 12.02 12.03 12.04 13.02 13.03',
 'class':'01.04 01.05 02.01 02.02 02.03 02.04 03.01 03.02 03.03 03.04 03.06 04.02 04.03 04.04 05.01 05.02 05.03 05.04 06.01 06.02 06.03 08.03 08.05 08.12 09.01 09.02 10.04 11.02 11.04',
 'defer':'02.06 04.05 05.06 06.04 07.02 07.05 08.10 08.11 09.03',
}
work_pairs=[(key,kind) for kind,ids in WORK_GROUPS.items() for key in ids.split()]
assert len(work_pairs)==len(dict(work_pairs))==80
WORK_BY_CONCEPT=dict(work_pairs)
assert set(WORK_BY_CONCEPT)==set(DECISIONS)

brief='/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md'
nlp='/web/src/ai-project/PROJECTS/COURSES/APPLIED_NLP.md'
syllabus='/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf'
def link(url,label,external=False):
 return '<a href="'+e(url,quote=True)+'"'+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
def field(name,text,tag='p',cls=''):
 return '<'+tag+' data-field="'+name+'"'+(' class="'+cls+'"' if cls else '')+'>'+e(text)+'</'+tag+'>'
refs={**prior['officialReferences'], 'paged':['vLLM · paged attention memory','https://docs.vllm.ai/en/latest/design/paged_attention/'], 'gpu-sharing':['NVIDIA · time slicing and hardware isolation','https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/gpu-sharing.html'], 'mps':['NVIDIA · Multi-Process Service','https://docs.nvidia.com/deploy/mps/latest/index.html']}
reading={1:['mlflow','prefix'],2:['tuning','prefix','paged'],3:['tuning','prefix','parallel'],4:['dynamo'],5:['parallel'],6:['parallel'],7:['parallel','gpu-sharing','mps'],8:['probes','prefix','tuning'],9:['dynamo'],10:['terraform'],11:['tuning'],12:[],13:[],14:[]}
rows=[];report=[]
for n in range(1,15):
 src=course[n];concepts=[c for c in CONCEPTS if c['week']==n]
 keys=list(dict.fromkeys(k for c in concepts for k in STATUS[c['id']]['sources']))
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(src['short'])+'</strong>'+link(src['source'],'Course lesson',True)
 title+='<details class="row-sources"><summary>Build & reading</summary>'+''.join('<p>'+link('/'+SOURCES[k][0],SOURCES[k][1])+'</p>' for k in keys)
 title+=''.join('<p>'+link(refs[k][1],refs[k][0],True)+'</p>' for k in reading[n])
 title+='<p>'+link('/'+lock['canonicalPath'],'Master '+meta[n]['masterSections'])+'</p><p>'+link('/AGENTS.md','User-confirmed two-GPU class plan')+'</p></details>'
 subrows=[];mapped=[]
 for i,c in enumerate(concepts):
  key=c['id'];v=DECISIONS[key];live=STATUS[key];trade=TRADEOFFS[key];plan=PLANS[key];choice=CHOICES[key];plain={**PLAIN[key], 'reason':PLAIN_REASONS.get(key,choice['reason']), 'state':PLAIN_STATES[v['build_state']]};value=VALUE[key];easy=EASY[key];simple=SIMPLE[key];anchor='concept-'+key.replace('.','-')
  previous_label,previous_category=RECOMMENDATIONS[v['verdict']]
  recommendation_category=WORK_BY_CONCEPT[key];recommendation_label=WORK_TYPES[recommendation_category]
  current='<div class="cell-notes">'+field('build-state',v['build_state'],'strong','cell-lead')
  current+='<p class="cell-purpose">'+field('fit-label',FIT[v['fit']],'span')+' · '+field('product-use',v['use'],'span')+'</p>'
  current+='<p class="cell-section"><strong class="cell-label">Works now</strong>'+field('built',live['now'],'span')+'</p>'
  current+='<p class="cell-section"><strong class="cell-label">Still missing</strong>'+field('gap',live['gap'],'span')+'</p></div>'
  decision='<div class="cell-notes">'+field('recommended-choice',choice['label'],'strong','decision-title')
  decision+=field('recommendation-reason',choice['reason'])+field('verdict',recommendation_label,'p','cell-purpose')
  for label,name in [('Keep','keep'),('Build / change','build'),('Done when','done')]:
   decision+='<p class="cell-section'+(' work-next' if name=='build' else '')+'"><strong class="cell-label">'+label+'</strong>'+field(name,plan[name],'span')+'</p>'
  decision+='</div>'
  tradeoff='<div class="cell-notes">'
  for label,name in [('Gain','gain'),('Cost / effort','cost'),('Worth it when','worth')]:
   tradeoff+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field(name,trade[name],'span')+'</p>'
  tradeoff+='</div>'
  # The fuller technical basis stays synchronized with the plain decision view.
  technical_decision=re.sub(r'<strong data-field="recommended-choice"[^>]*>.*?</strong>','',decision,count=1)
  technical='<details class="work-detail"><summary>More detail</summary><p class="cell-label">Recorded build and limits</p>'+current
  technical+='<p class="cell-label">Full work plan</p>'+technical_decision+'<p class="cell-label">Full tradeoff</p>'+tradeoff+'</details>'
  current='<div class="cell-notes">'
  for label,name in [('Has now','has'),('Not yet','missing')]:
   current+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field('simple-'+name,simple[name],'span')+'</p>'
  current+='</div>'
  decision='<div class="cell-notes">'+field('recommended-choice',choice['label'],'strong','decision-title')+field('easy-action',easy['action'])+technical+'</div>'
  condition_label={'use':'Worth it when','class':'Use in Saqr if','later':'Reconsider when'}[choice['choice']]
  tradeoff='<div class="cell-notes">'
  for label,name in [('Helps with','help'),('The downside','downside'),(condition_label,'worth')]:
   tradeoff+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field('easy-'+name,easy[name],'span')+'</p>'
  tradeoff+='</div>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  concept_cell='<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet">'+field('simple-topic',simple['topic'],'li')+'</ul>'+field('simple-meaning',simple['meaning'],'p','plain-explanation')
  concept_cell+='<details class="work-detail course-wording"><summary>Course name</summary>'+field('course-name',c['title'])+'</details></td>'
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+concept_cell+'<td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'" data-suggested-decision="'+recommendation_category+'" data-previous-recommendation="'+previous_category+'" data-recommended-choice="'+choice['choice']+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td><td class="personal-cell"></td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=recommendation_label,recommendationCategory=recommendation_category,previousRecommendation=previous_label,previousRecommendationCategory=previous_category,originalRecommendation=v['verdict'],action=v['action'],revisitWhen=v['when'],implementationPlan=plan,myRecommendation=choice,plainLanguage=plain,productValue=value,everydayDecision=easy,simpleConcept=simple,decisionConditionLabel=condition_label,expectedBenefit=trade['gain'],costAndRisk=trade['cost'],worthWhen=trade['worth']))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>What should you use to build Saqr?</h1></div><p class="meta">22 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Read one row at a time.</strong> Column 2 explains the idea. Column 3 says what Saqr has. Columns 4 and 5 help you decide what is worth doing.</p><p><strong>The three recommendations:</strong> Use in Saqr = keep or finish this part. Try in class = compare it, then decide. Later = do not build it now. “Not yet” can mean unfinished work or an untested idea; column 4 says whether I would work on it. A class test may find no benefit. Your own choices stay in column 6.</p><p class="build-summary"><strong>Class plan:</strong> You and Manzoor plan to test Saqr on <strong>two GPUs</strong>. Hardware, model and results are not yet settled. Production hosting remains a separate decision.</p><p class="build-summary"><strong>Current position:</strong> Search and report checks work locally. The latest real-model research test is <strong>Blocked</strong>; later fixes have offline checks only. The live five-agent journey and Outlook email remain unfinished. Independent quality and production readiness are unproven.</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''<button id="reset-column-widths" type="button" title="Restore the original column widths" hidden>Reset widths</button></nav>
<div id="decision-toolbar" class="decision-toolbar" hidden><p class="filter-guide"><strong>Filters:</strong> Column 4 filters my recommendations; column 6 filters your decisions. Tick several options to combine them. No selection means All.</p><p id="decision-guide" class="filter-guide"><strong>Your choice:</strong> Use in Saqr = keep or finish it · Try in class = try it, then decide · Later = not now · Skip = leave it out. Existing “Test first” selections stay unchanged until you replace them.</p><output id="decision-summary" role="status" aria-live="polite"></output><p id="decision-storage-note"></p></div>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What does it mean?<br><span>Simple meaning · Course name below</span></th><th scope="col">3 · What Saqr has<br><span>Has now · Not yet</span></th><th scope="col">4 · What I suggest<br><details id="recommendation-filter" class="header-filter" hidden><summary aria-label="Filter recommendations in column 4">All recommendations</summary></details></th><th scope="col">5 · Why / why not?<br><span>Help · Downside · When to use</span></th><th scope="col">6 · My decision<br><details id="personal-filter" class="header-filter" hidden><summary aria-label="Filter my decisions in column 6">All choices</summary></details></th></tr></thead>'''+''.join(rows)+'''</table><p id="decision-empty" class="decision-empty" hidden>No concepts match this decision.<button id="show-all-decisions" type="button">Show all</button></p>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Run the planned two-GPU class test; choose production infrastructure from measured results and customer needs.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. The two-GPU test is confirmed by you; exact hardware, model and comparisons still need agreement with Manzoor. His brief does not mandate every lecture tool. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. All eighty original course names, order and weekly groups are preserved. Each main bullet now has a plain-language label and short explanation. Open Course name beneath it to see the original lecture wording. Has now and Not yet describe the same dated build checkpoint in simpler words; full technical facts remain under More detail. These are explanations of the recorded course concepts, not new lesson requirements. The full Week 14 lesson remains locked; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. Column four now gives the same recommendation followed by one short sentence saying what to do. Column five states Helps with, The downside and a condition: Worth it when for product work, Use in Saqr if for class experiments, or Reconsider when for deferred ideas. A class test can finish with no benefit; its result does not automatically justify a product addition. The earlier product reasons, limits and evidence conditions stay in the structured map and archived page. Value is a hypothesis or necessary protection, not a reported improvement. For deferred concepts, these state what adoption could provide, the burden it would add and what would justify reconsidering. The recommendation explains why the simpler product should remain for now. The fuller build, work plan and tradeoff remain under More detail, synchronized to this review; the previous view is archived. The last line states the buyer, operating or safety evidence needed to justify keeping an addition; class learning and production adoption remain separate. It weighs useful implementation against added work, resources and risk; no effort estimate, financial saving or quality gain is invented. A useful class experiment does not automatically justify production infrastructure. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. GPU rows reflect your planned two-GPU class test. Specific techniques are recommendations to discuss, not a confirmed protocol. Other conditional techniques retain workload/ownership triggers. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and dated trial records. Earlier research reached handover and one real correction passed. The newer saved-only test on 22 October executed screening, hybrid retrieval and local reranking, then blocked on invented finding IDs and a later timeout. Its report remains Blocked/provisional. Subsequent finding-ID, public-safe feedback and correction-packing repairs passed offline checks; they have no successful new end-to-end real-model result. Independent supplier-quality, full-case value and target operating evidence remain missing. The linked verification records distinguish each checkpoint. This review made no model or acquisition call.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['paged'][1],'paged model memory',True)+'; '+link(refs['gpu-sharing'][1],'GPU sharing/isolation',True)+'; '+link(refs['mps'][1],'shared GPU workloads',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>Every column 4 cell retains its recommended choice and states the suggested work in everyday language. Detailed implementation and completion checks remain available below. The full Keep / Build / Done plan remains under More detail; Have in column 3 avoids repeating Keep in the main view. This is reviewer advice, not a saved personal decision or approval. Use in Saqr means retain working parts and finish gaps. The eighteen Try in class concepts share the four comparisons already recommended: baseline/load/cost, batching/memory, prefix caching and feasible two-GPU layout. Later defers implementation, not learning or assigned labs. Work-type notes remain context; the column 4 filter now matches these recommended choices. The expanded detail retains what to Keep, what to Build / change and the proposed Done check. Keep refers to the recorded build checkpoint. Completion checks are proposed evidence, not reported results. A class comparison can finish by finding no benefit or an unsupported configuration. Related concepts share the same benchmark, approval flow or integration; they are not eighty separate systems. Earlier recommendation actions and conditional triggers remain in the structured map. The four work types are unchanged. Saqr needs this covers unfinished product capabilities, operating decisions and measurements. Built—check / finish covers existing local capabilities whose gaps, quality or target behavior need checking; it does not imply every related technique is implemented. Optional class test covers a possible comparison or technique, conditional on hardware, model and host support; the planned two-GPU class work is not optional merely because a particular technique is. Not needed now retains deferred/launch-excluded infrastructure and later capstone work. Learning any course concept remains useful even when its implementation is deferred.</p><p>Column 6 records your planning intent, separately from the recommendation. Use in Saqr includes the concept in the product plan; Try in class proposes an experiment, not production adoption; Later defers it; Skip excludes it. Empty built/deferred rows say Not required and save no choice. Existing Test first and Learn only selections retain their raw values and original wording until you replace them; their personal-filter entries are marked Saved. Other legacy Add/Keep/provider values retain the prior Use in Saqr display and their raw saved intent. Initialization writes nothing. Older decision/filter keys stay read-only; future edits use versioned keys. Your widths and resize behavior are unchanged.</p><p>Column 4 offers exactly three multi-select categories: Use in Saqr, Try in class and Later. They match the reviewer choice at the top of each cell, not its work-type note. Multiple selections combine with OR inside a header; the two headers combine with AND. No selection means All. New filter selections save under version 5 and restore on refresh. Earlier filter versions stay read-only: their recommendation meanings are not reinterpreted, so the new recommendation filter starts at All until you make a selection. A saved personal-decision filter still restores. Personal choices and column widths retain their existing storage and behavior. Show all clears one header, while week links clear both. All preferences stay local to this browser.</p><p>'''+link('four-column-meaning-audit.json','All eighty rows: meaning, current build, advice and tradeoff checked against full detail')+' · '+link('history/before-four-column-meaning-audit-2026-10-22/index.html','Before checking meaning across the four columns')+' · '+link('simple-concepts-build-audit.json','Earlier everyday meanings and build summaries')+' · '+link('history/before-simple-concepts-build-2026-10-22/index.html','Before simplifying columns two and three')+' · '+link('everyday-decisions-audit.json','Earlier shorter decision wording')+' · '+link('history/before-everyday-decisions-2026-10-22/index.html','Before simplifying the wording')+' · '+link('product-value-audit.json','Earlier detailed product-value review')+' · '+link('history/before-product-value-2026-10-22/index.html','Before focusing on product value')+' · '+link('plain-consistency-audit.json','All eighty rows: earlier meaning/build/recommendation consistency check')+' · '+link('history/before-plain-consistency-2026-10-22/index.html','Before this consistency check')+' · '+link('plain-decisions-audit.json','Earlier plain-English explanations and decision summaries')+' · '+link('history/before-plain-decisions-2026-10-22/index.html','Before the plain-English decision view')+' · '+link('recommendation-filter-audit.json','Three recommendation categories, multi-select and saved-setting checks')+' · '+link('history/before-recommendation-filter-2026-10-22/index.html','Before filtering reviewer recommendations')+' · '+link('recommended-choices-audit.json','All eighty recommended choices and reasons; saved-setting preservation')+' · '+link('history/before-recommended-choices-2026-10-22/index.html','Before adding reviewer choices')+' · '+link('aligned-scan-audit.json','All eighty rows: status, work and tradeoff reconciliation')+' · '+link('history/before-aligned-scan-2026-10-22/index.html','Before the reconciliation and clearer cell labels')+' · '+link('concrete-work-audit.json','All eighty concepts: Keep, Build / change and Done checks')+' · '+link('history/before-concrete-work-2026-10-22/index.html','Before concrete work plans')+' · '+link('decision-work-types-audit.json','Separated work types and saved-choice preservation')+' · '+link('history/before-decision-work-types-2026-10-22/index.html','Before separating product work and class tests')+' · '+link('cross-column-audit.json','All eighty concepts: status, recommendation and tradeoff review')+' · '+link('history/before-cross-column-review-2026-10-21/index.html','Before the cross-column review')+' · '+link('clear-tradeoffs-audit.json','Clear tradeoffs: before/after and preserved context')+' · '+link('history/before-clear-tradeoffs-2026-10-21/index.html','Before clearer column-five wording')+' · '+link('simple-recommendations-audit.json','Four recommendation labels and filter compatibility')+' · '+link('history/before-simple-recommendations-2026-10-21/index.html','Before simpler recommendations')+' · '+link('simple-decisions-audit.json','Four decision meanings and saved-choice compatibility')+' · '+link('history/before-simple-decisions-2026-10-21/index.html','Before simpler decisions')+' · '+link('tradeoff-audit.json','Tradeoff wording, context and preservation checks')+' · '+link('history/before-decision-tradeoffs-2026-10-21/index.html','Before clearer tradeoffs')+' · '+link('filter-persistence-audit.json','Saved filter and preference checks')+' · '+link('history/before-persistent-filters-2026-10-21/index.html','Before saving filters')+' · '+link('multiselect-audit.json','Multi-select filter and preservation checks')+' · '+link('history/before-multiselect-filters-2026-10-21/index.html','Before multi-select filters')+' · '+link('decision-controls-audit.json','Decision controls and preservation checks')+' · '+link('history/before-decision-controls-2026-10-21/index.html','Before decision controls')+' · '+link('concise-copy-audit.json','Short-copy comparison and meaning checks')+' · '+link('column-resize-audit.json','Previous five-column resize checks')+' · '+link('cell-presentation-audit.json','Cell layout and wording preservation')+' · '+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-concise-copy-2026-10-21/index.html','Before shortening the cells')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="column-resize.js?v='+sha(OUT/'column-resize.js')[:12]+'" defer></script><script src="decision-controls.js?v='+sha(OUT/'decision-controls.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-22',purpose='Learn course concepts to make startup product/engineering decisions',format='Everyday meanings, Has now/Not yet and product advice reconciled with the full course/build/work/tradeoff wording; original sources preserved',recommendationFilter=dict(categories=['Use in Saqr','Try in class','Later'],membership='myRecommendation.choice',combination='OR within each header; AND between headers',storageKey='saqr.course-fit.filters.v5',oldFilterHandling='Older keys remain read-only; old recommendation categories start at All, personal filter restores'),activeMaster=prior['activeMaster'],classPlan=dict(status='Planned; user confirmed 21 October 2026',participants=['Moe','Professor Manzoor'],gpuCount=2,configuration='Unspecified',results='Not established',techniqueChoices='Candidates, not an agreed protocol',productionHosting='Separate decision',source='AGENTS.md'),weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-22',authorization='Check all eighty rows so columns two, three, four and five agree and simplification loses nothing important; preserve saved choices, filters, widths and Master.',change='Audit every plain row against its original course meaning, build evidence, full work plan and tradeoff. Restore necessary limits, cost/quality checks and buyer communication controls in concise wording. Distinguish class learning from product adoption through short conditional labels.',affected=['index.html','review.json','build_review.py','simple_concepts_build.py','everyday_decisions.py','scope.json','verification.json','four-column-meaning-audit.json','four-column-meaning-baseline.json','preview.png'],preserved=['Eighty original course names/meanings, source links and weekly order','Full build evidence, technical work plans and product-value records','All recommendation values and personal decision/filter/width code','Weekly six-column layout, theme and stylesheet','Master v2.5, course files, product code and other-chat work'],previousView='history/before-four-column-meaning-audit-2026-10-22/index.html',exclusions=['Changing roadmap or recommendation categories','Refreshing trials or promoting current build status','Changing personal choices, filters, widths or controls','Product, Master, course text, architecture or other-chat edits','Live calls, GPU tests, supplier messages or exports']))
class Check(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=[];self.hrefs=[];self.rows=0;self.groups=0;self.mappings=[];self.fields={};self.row=None;self.active=None;self.active_tag=None
 def handle_starttag(self,t,a):
  v=dict(a)
  if 'id' in v:self.ids.append(v['id'])
  if t in ['a','link','script']:self.hrefs.append(v.get('href',v.get('src','')))
  if t=='tr' and 'data-concept' in v:self.rows+=1;self.row=v['data-concept']
  if t=='tbody':self.groups+=1
  if 'data-maps-to' in v:self.mappings.append(v['data-maps-to'])
  if 'data-field' in v:
   assert self.active is None
   self.active=(self.row,v['data-field']);self.active_tag=t
   assert self.active not in self.fields
   self.fields[self.active]=''
 def handle_data(self,data):
  if self.active:self.fields[self.active]+=data
 def handle_endtag(self,t):
  if t==self.active_tag:self.active=None;self.active_tag=None
check=Check();check.feed(html)
assert len(check.ids)==len(set(check.ids)) and check.rows==80 and check.groups==14
assert check.mappings==[c['id'] for c in CONCEPTS for _ in range(3)]
assert all(x[1:] in check.ids for x in check.hrefs if x.startswith('#'))
assert all((ROOT/p).is_file() for p,label in SOURCES.values())
assert html.count('<ul class="concept-bullet">')==80
expected={}
for key,v in DECISIONS.items():
 data={'fit-label':FIT[v['fit']],'product-use':v['use'],'build-state':v['build_state'],'built':STATUS[key]['now'],'gap':STATUS[key]['gap'],'verdict':WORK_TYPES[WORK_BY_CONCEPT[key]],'recommended-choice':CHOICES[key]['label'],'recommendation-reason':CHOICES[key]['reason'],'keep':PLANS[key]['keep'],'build':PLANS[key]['build'],'done':PLANS[key]['done'],'gain':TRADEOFFS[key]['gain'],'cost':TRADEOFFS[key]['cost'],'worth':TRADEOFFS[key]['worth']}
 data.update({'simple-'+name:SIMPLE[key][name] for name in SIMPLE[key]})
 data['course-name']=next(c['title'] for c in CONCEPTS if c['id']==key)
 data.update({'easy-'+name:EASY[key][name] for name in EASY[key]})
 expected.update({(key,k):text for k,text in data.items()})
assert check.fields==expected
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
before_html=(meaning_previous/'index.html').read_text()
before_rows=extract(before_html);new_rows=extract(html)
assert list(before_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
assert html.count('<td class="personal-cell">')==80 and html.count('class="work-detail"')==80
assert html.count('class="work-detail course-wording"')==80
assert html.count('data-recommended-choice=')==80
assert html.count('<col class=')==6 and html.count('class="header-filter"')==2
for attr in ['data-suggested-decision','data-previous-recommendation','data-recommended-choice']:
 assert re.findall(attr+'="([^\"]+)"',before_html)==re.findall(attr+'="([^\"]+)"',html)
assert re.findall(r'rowspan="(\d+)"',before_html)==re.findall(r'rowspan="(\d+)"',html)
for k in new_rows:
 assert cell(before_rows[k],'personal-cell')==cell(new_rows[k],'personal-cell')
 assert re.search(r'<details class="work-detail">.*?</details>',before_rows[k],re.S).group()==re.search(r'<details class="work-detail">.*?</details>',new_rows[k],re.S).group()
frozen=['review.css','column-resize.js','decision-controls.js','decision-controls.test.cjs','recommended_choices.py','concept_reconciliation.py','plain_decisions.py','product_value.py','simple-concepts-build-audit.json','concise_copy.py','current_build_status.py','concrete_work.py','decision_tradeoffs.py']
assert all(sha(OUT/name)==meaning_manifest[name] for name in frozen)
base=read(OUT/'four-column-meaning-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
before_report=read(meaning_previous/'review.json');after_report=read(OUT/'review.json')
before={c['id']:c for w in before_report['weeks'] for c in w['concepts']}
after={c['id']:c for w in after_report['weeks'] for c in w['concepts']}
for key in ['activeMaster','classPlan','learningTracks','scope','recommendationFilter','officialReferences','buildEvidence']:
 assert before_report[key]==after_report[key],key
mutable={'simpleConcept','everydayDecision','decisionConditionLabel'}
assert all({f:v for f,v in before[k].items() if f not in mutable}=={f:v for f,v in value.items() if f not in mutable} for k,value in after.items())
old_copy=Check();old_copy.feed(before_html)
assert len(old_copy.fields)==len(check.fields)==1840 and set(old_copy.fields)==set(check.fields)
changes={}
for (key,name),value in check.fields.items():
 if value!=old_copy.fields[(key,name)]:changes.setdefault(key,[]).append(dict(field=name,before=old_copy.fields[(key,name)],after=value))
assert all(k[1].startswith(('simple-','easy-')) for k in check.fields if check.fields[k]!=old_copy.fields[k])
assert all(check.fields[(c['id'],'course-name')]==c['title'] for c in CONCEPTS)
assert len([k for k in check.fields if k[1].startswith('simple-')])==320
assert len([k for k in check.fields if k[1].startswith('easy-')])==320
choice_counts=Counter(v['choice'] for v in CHOICES.values())
assert choice_counts=={'use':42,'class':18,'later':20}
assert after_report['classPlan']['gpuCount']==2 and after_report['classPlan']['results']=='Not established'
assert all(len(' '.join(v.values()).split())<=50 for v in SIMPLE.values())
assert all(len(' '.join(v.values()).split())<=50 for v in EASY.values())
jargon=['orchestrator','endpoint','inference','telemetry','provenance','throughput','concurrency','allocator','runtime','prefill','decode','harness','intervention','arbitration','benchmark','registry','disaggregation']
assert all(not any(term in text.lower() for term in jargon) for data in [SIMPLE,EASY] for v in data.values() for text in v.values())
assert 'how many requests run together' in EASY['05.06']['action']
assert all('If class tests use separate full AI copies' in EASY[k]['action'] for k in ['04.02','09.02'])
assert 'source data' in SIMPLE['01.07']['meaning'] and 'source data' in EASY['01.07']['action']
assert 'same AI' in SIMPLE['09.02']['meaning'] and 'No Saqr-controlled model copies' in SIMPLE['09.02']['missing']
assert 'no improvement' in EASY['08.08']['worth'] and 'only supported gains' in EASY['13.05']['worth']
assert all(term in EASY['08.09']['action'] for term in ['authorized','outages','restarts','busy periods'])
assert 'stable, low-risk' in EASY['08.06']['action'] and 'earlier work' in SIMPLE['08.06']['meaning']
assert 'capstone' in EASY['08.10']['action'] and 'does not update supplier facts' in EASY['08.10']['downside']
assert 'AI review can still miss errors' in EASY['13.03']['downside']
assert all(term in EASY['13.01']['action'] for term in ['dashboard','negotiation within limits','approved award/rejection'])
assert all(term in EASY['13.01']['worth'] for term in ['buyer-approved','buyer effort','no blind duplicate sends'])
assert 'failed or unproven' in EASY['12.03']['worth'] and 'budgets separate' in EASY['07.03']['worth']
assert all(c['decisionConditionLabel']=={'use':'Worth it when','class':'Use in Saqr if','later':'Reconsider when'}[c['myRecommendation']['choice']] for c in after.values())
# Every row was compared with the full course, build, plan and tradeoff data.
rationales={
 '01.04':'Retain unverified software support and buyer separation before optional input reuse.',
 '01.05':'Retain the overview of copies, split work and model-internal specialists.',
 '01.07':'Repeatable results depend on source data as well as AI, instructions and code.',
 '02.02':'Local search grouping is not proof of grouping inside the main AI.',
 '02.04':'Instruction reuse does not remove long-input memory costs or verify current facts.',
 '02.07':'Explain uncertain as well as confirmed costs.',
 '03.01':'Model differences and free class access must not distort the paid-cost comparison.',
 '03.03':'Shorter waiting must not come at the cost of worse answers or starved long work.',
 '03.04':'A reuse saving must retain buyer boundaries and current correct facts.',
 '04.02':'Worker selection applies only when separate complete AI copies exist.',
 '05.06':'Adaptive batching changes the number of grouped requests, not document/request size.',
 '06.05':'Measure delays now; lighter numerical formats remain conditional on quality and savings.',
 '07.02':'Taking turns on a GPU does not by itself isolate memory.',
 '07.03':'Shared-use validation must cover waiting/refusal and separate buyer budgets.',
 '07.05':'Simple GPU assignment is class work, not a claim of an existing product feature.',
 '08.06':'Guarded evidence reuse already exists; whole-answer reuse is optional and limited to stable low-risk information.',
 '08.08':'A fair cost/quality comparison remains useful if it finds no improvement.',
 '08.09':'The work must still cover outages, restarts and busy periods, not only the latest repair.',
 '08.10':'Training remains later capstone work and cannot refresh supplier facts.',
 '09.01':'Model routing must count extra attempts and preserve acceptable answers and waiting.',
 '09.02':'Choosing between complete copies is distinct from one model split across GPUs.',
 '10.01':'Service targets require tracking misses, not merely making promises.',
 '10.03':'Repeatable setup is needed now; another setup tool remains optional.',
 '12.02':'Concurrent proposals can use different case versions; changed facts must fence stale decisions.',
 '12.03':'Missing mandatory proof cannot become a pass because the price is low.',
 '13.01':'Retain the buyer communication dashboard, controlled negotiation, approved notices, buyer effort and uncertain-send reconciliation.',
 '13.03':'Stored support and AI review do not guarantee factual truth or supplier suitability.',
 '13.05':'Outcome evaluation must report failures and can support no claimed gain.',
 '14.01':'The two-GPU work is planned; detailed experiments and Week 14 expectations remain unconfirmed.',
}
assert set(changes)==set(rationales),(set(changes)-set(rationales),set(rationales)-set(changes))
words=lambda text:len(text.split())
from html import unescape
visible_words=lambda row:len(unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<details\b[^>]*>.*?</details>','',row,flags=re.S))).split())
old_visible={k:sum(visible_words(cell(row,kind)) for kind in ['course-cell','current-cell','recommend-cell','show-cell']) for k,row in before_rows.items()}
new_visible={k:sum(visible_words(cell(row,kind)) for kind in ['course-cell','current-cell','recommend-cell','show-cell']) for k,row in new_rows.items()}
records={k:dict(title=c['title'],reviewed=True,result='Clarified' if k in changes else 'Agrees; no wording change needed',reason=rationales.get(k,'Meaning, recorded capability, suggested action and benefit/cost condition agree with the fuller source.'),checks=['Original course meaning retained','Built behavior separated from missing implementation or proof','Advice matches actual gap or deliberate deferral','Benefit and burden match the suggested work','Class learning distinct from product adoption','Important permissions, buyer authority, costs and quality limits retained'],changedFields=changes.get(k,[]),recommendation=c['myRecommendation'],decisionConditionLabel=c['decisionConditionLabel'],simpleConcept=c['simpleConcept'],everydayDecision=c['everydayDecision'],fullerSourceDataExact=True,technicalDetailExact=True) for k,c in after.items()}
preservation=dict(originalCourseNamesMeaningsOrderAndReferencesExact=True,fullerBuildWorkAndTradeoffDataExact=True,all80FullTechnicalDetailsExact=True,recommendationValuesUnchanged=True,filterDecisionStorageAndResizeCodeByteIdentical=True,weeklyGroupsSixColumnsAndStylesheetByteIdentical=True,masterMatchesLock=True,courseProductAndOtherChatUntouched=True)
dump('four-column-meaning-audit.json',dict(date='2026-10-22',authorization='Check all eighty rows across columns two through five and restore any important meaning lost in simplification.',concepts=80,weeks=14,columns=6,rowsClarified=len(changes),copyFieldsChanged=sum(map(len,changes.values())),records=records,choiceCounts=dict(choice_counts),reading=dict(averageVisibleWordsBefore=round(sum(old_visible.values())/80,1),averageVisibleWordsAfter=round(sum(new_visible.values())/80,1),layout='Unchanged',conditionLabels={'use':'Worth it when','class':'Use in Saqr if','later':'Reconsider when'}),meaningChecks=['All eighty rows manually compared with full course/build/plan/tradeoff records','Corrections restore exact choices and important limitations without adding a new roadmap','Experiments may report no benefit; product adoption still needs evidence','No new build result, production readiness, supplier authority or customer-value gain claimed','Current engineering checks and latest failed real trial remain separate','Other chat implementation is read-only background, not an adopted proposal change'],preservation=preservation,browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-22',weeks=14,concepts=80,columns=6,renderedCopyFields=1840,rowsClarified=len(changes),copyFieldsChanged=sum(map(len,changes.values())),unchangedRenderedFields=1840-sum(map(len,changes.values())),fullerSourceDataPreserved=True,technicalDetailExact=True,choiceCounts=dict(choice_counts),filterDecisionAndResizeCodeUnchanged=True,stylesheetByteIdentical=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))

for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,columns=6,fields=len(expected),rowsClarified=len(changes),copyFieldsChanged=sum(map(len,changes.values())),protectedFilesUnchanged=len(protected),columnResizingPreserved=True,decisionControls=True)))

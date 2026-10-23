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
from course_priorities import GROUPS, NOTES, CURRENT, CURRENT_SOURCE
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
STATUS={k:dict(v) for k,v in STATUS.items()}
SIMPLE={k:dict(v) for k,v in SIMPLE.items()}
SOURCES={**SOURCES, 'completion_22':CURRENT_SOURCE}
for key,(now,gap,has,missing) in CURRENT.items():
 STATUS[key]={**STATUS[key], 'now':now, 'gap':gap, 'sources':list(dict.fromkeys([*STATUS[key]['sources'],'completion_22']))}
 SIMPLE[key]={**SIMPLE[key], 'has':has, 'missing':missing}
assert set(NOTES)=={c['id'] for c in CONCEPTS}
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
  key=c['id'];v=DECISIONS[key];live=STATUS[key];trade=TRADEOFFS[key];plan=PLANS[key];choice=CHOICES[key];plain={**PLAIN[key], 'reason':PLAIN_REASONS.get(key,choice['reason']), 'state':PLAIN_STATES[v['build_state']]};value=VALUE[key];easy=EASY[key];simple=SIMPLE[key];anchor='concept-'+key.replace('.','-');priority=NOTES[key];group=GROUPS[priority['group']]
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
  technical+='<p class="cell-label">Full work plan</p>'+technical_decision+'<p class="cell-label">Full tradeoff</p>'+tradeoff
  technical+='<p class="cell-label">When to keep / reconsider this work</p>'+field('easy-worth',easy['worth'])
  technical+='<p class="cell-label">Related course points · same work package</p><p class="related-points">'+''.join(link('#concept-'+k.replace('.','-'),'W'+k) for k,x in NOTES.items() if x['group']==priority['group'] and k!=key)+'</p></details>'
  current='<div class="cell-notes">'
  for label,name in [('Has now','has'),('Not yet','missing')]:
   current+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field('simple-'+name,simple[name],'span')+'</p>'
  current+='</div>'
  decision='<div class="cell-notes">'+field('recommended-choice',choice['label'],'strong','decision-title')+'<p class="priority-link">'+link('#priority-'+priority['group'],priority['group']+' · '+group['title'])+'</p>'+field('priority-action',priority['action'])+technical+'</div>'
  condition_label={'use':'Worth it when','class':'Use in Saqr if','later':'Reconsider when'}[choice['choice']]
  tradeoff='<div class="cell-notes">'
  for label,name,text in [('Value to Saqr','priority-value',priority['value']),('Cost / complication','easy-downside',easy['downside']),('Leave out for now','priority-leave-out',priority['leaveOut'])]:
   tradeoff+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field(name,text,'span')+'</p>'
  tradeoff+='</div>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  concept_cell='<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><p class="point-reference">'+link('#'+anchor,'W'+str(n).zfill(2)+' · Point '+key.split('.')[1])+'</p><ul class="concept-bullet">'+field('simple-topic',simple['topic'],'li')+'</ul>'+field('simple-meaning',simple['meaning'],'p','plain-explanation')
  concept_cell+='<details class="work-detail course-wording"><summary>Course name</summary>'+field('course-name',c['title'])+'</details></td>'
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+concept_cell+'<td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'" data-suggested-decision="'+recommendation_category+'" data-previous-recommendation="'+previous_category+'" data-recommended-choice="'+choice['choice']+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td><td class="personal-cell"></td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=recommendation_label,recommendationCategory=recommendation_category,previousRecommendation=previous_label,previousRecommendationCategory=previous_category,originalRecommendation=v['verdict'],action=v['action'],revisitWhen=v['when'],implementationPlan=plan,myRecommendation=choice,plainLanguage=plain,productValue=value,everydayDecision=easy,simpleConcept=simple,decisionConditionLabel=condition_label,expectedBenefit=trade['gain'],costAndRisk=trade['cost'],worthWhen=trade['worth'],priorityPlan=priority,pointReference=dict(label='W'+str(n).zfill(2)+' · Point '+key.split('.')[1],anchor=anchor,lesson=src['source'])))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
priority_overview='<details id="priorities" class="priority-overview"><summary>Explain the plan to Manzoor · 5 product priorities / 4 GPU experiments / what waits</summary><p class="small">These are proposed choices for discussion. Start P1 and P2 now, finish P5 using those checks, and complete P3 and P4 before a shared live pilot. Your own decisions remain in column 6.</p>'
for group_id,g in GROUPS.items():
 point_links=' '.join(link('#concept-'+key.replace('.','-'),'W'+key) for key,note in NOTES.items() if note['group']==group_id)
 priority_overview+='<section id="priority-'+group_id+'" class="priority-summary"><h2>'+e(group_id+' · '+g['title'])+' <span>'+e(g['stage'])+'</span></h2><p>'+e(g['action'])+'</p><p><strong>Value:</strong> '+e(g['value'])+'</p><p class="small">'+e(g['limit'])+'</p><p class="related-points">'+point_links+'</p></section>'
priority_overview+='<p class="small">Point IDs refer to this review map, not official slide numbers. Links preserve the current filters; a filtered point stays hidden until you change the filter. Deferred implementation does not remove assigned course exercises.</p></details>'
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>From Manzoor’s course to Saqr</h1></div><p class="meta">22 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Your course → what Saqr has → what I propose → the value and limits.</strong></p><p>Columns 4–5 show the recommended work, why it matters and what to leave out. P1–P5 are shared product priorities; T1–T4 are four linked GPU experiments. <strong>These are proposed additions, not your saved decisions or a revised Master.</strong></p><p class="build-summary"><strong>Build checkpoint · 22 October:</strong> Search, vectors and reranking have run locally. The latest real-model run reviewed all 28 report items, then stopped before correction. The newest repair has offline proof; successful full completion and independent sourcing quality remain unproven. Outlook and the full live five-agent journey are unfinished.</p><p class="build-summary"><strong>Class plan:</strong> You and Manzoor plan to test Saqr on <strong>two GPUs</strong>. Hardware, model and exact comparisons are not yet agreed. Choose production hosting from measured quality, waiting, privacy and full paid cost.</p></div>'''+priority_overview+'''
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''<button id="reset-column-widths" type="button" title="Restore the original column widths" hidden>Reset widths</button></nav>
<div id="decision-toolbar" class="decision-toolbar" hidden><p class="filter-guide"><strong>Filters:</strong> Column 4 filters my recommendations; column 6 filters your decisions. Tick several options to combine them. No selection means All.</p><p id="decision-guide" class="filter-guide"><strong>Your choice:</strong> Use in Saqr = keep or finish it · Try in class = try it, then decide · Later = not now · Skip = leave it out. Existing “Test first” selections stay unchanged until you replace them.</p><output id="decision-summary" role="status" aria-live="polite"></output><p id="decision-storage-note"></p></div>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What does it mean?<br><span>Simple meaning · Course name below</span></th><th scope="col">3 · What Saqr has<br><span>Has now · Not yet</span></th><th scope="col">4 · Proposed use in Saqr<br><details id="recommendation-filter" class="header-filter" hidden><summary aria-label="Filter recommendations in column 4">All recommendations</summary></details></th><th scope="col">5 · Value / limits<br><span>Value · Cost · Leave out</span></th><th scope="col">6 · My decision<br><details id="personal-filter" class="header-filter" hidden><summary aria-label="Filter my decisions in column 6">All choices</summary></details></th></tr></thead>'''+''.join(rows)+'''</table><p id="decision-empty" class="decision-empty" hidden>No concepts match this decision.<button id="show-all-decisions" type="button">Show all</button></p>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Run the planned two-GPU class test; choose production infrastructure from measured results and customer needs.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. The two-GPU test is confirmed by you; exact hardware, model and comparisons still need agreement with Manzoor. His brief does not mandate every lecture tool. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. All eighty original course names, order and weekly groups are preserved. Each main bullet now has a plain-language label and short explanation. Open Course name beneath it to see the original lecture wording. Has now and Not yet describe the same dated build checkpoint in simpler words; full technical facts remain under More detail. These are explanations of the recorded course concepts, not new lesson requirements. The live Hub returned “The site is closed for now” when checked on 22 October; this review therefore uses the preserved signed-in scan. The full Week 14 lesson was unavailable; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. Column four retains the same Use in Saqr / Try in class / Later recommendation, adds its shared priority or experiment, and states the concrete next action. Column five states Value to Saqr, Cost / complication and Leave out for now. Completion and adoption conditions remain under More detail. Every point links to its exact row, weekly lesson and related points in the same work package. A class test can finish with no benefit; its result does not automatically justify a product addition. The earlier product reasons, limits and evidence conditions stay in the structured map and archived page. Value is a hypothesis or necessary protection, not a reported improvement. For deferred concepts, these state what adoption could provide, the burden it would add and what would justify reconsidering. The recommendation explains why the simpler product should remain for now. The fuller build, work plan and tradeoff remain under More detail, synchronized to this review; the previous view is archived. The last line states the buyer, operating or safety evidence needed to justify keeping an addition; class learning and production adoption remain separate. It weighs useful implementation against added work, resources and risk; no effort estimate, financial saving or quality gain is invented. A useful class experiment does not automatically justify production infrastructure. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. GPU rows reflect your planned two-GPU class test. Specific techniques are recommendations to discuss, not a confirmed protocol. Other conditional techniques retain workload/ownership triggers. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and dated trial records. Earlier research reached handover and one real correction passed. Earlier 22 October trials exposed finding-ID, scan and coverage problems. The newer real Saved-only test received nine model responses and settled all 28 material review items (21 supported, seven unclear), then stopped before correction. The latest completion repair has offline proof for correction capacity, uncertainty wording and time/failure settlement; it has no fresh successful real-model completion or independent quality result. The current checkpoint supersedes the earlier failed trials without erasing them. Independent supplier-quality, full-case value and target operating evidence remain missing. The linked verification records distinguish each checkpoint. This review made no model or acquisition call.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['paged'][1],'paged model memory',True)+'; '+link(refs['gpu-sharing'][1],'GPU sharing/isolation',True)+'; '+link(refs['mps'][1],'shared GPU workloads',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>Every column 4 cell retains its recommended choice and states the suggested work in everyday language. Detailed implementation and completion checks remain available below. The full Keep / Build / Done plan remains under More detail; Have in column 3 avoids repeating Keep in the main view. This is reviewer advice, not a saved personal decision or approval. Use in Saqr means retain working parts and finish gaps. The eighteen Try in class concepts share the four comparisons already recommended: baseline/load/cost, batching/memory, prefix caching and feasible two-GPU layout. Later defers implementation, not learning or assigned labs. Work-type notes remain context; the column 4 filter now matches these recommended choices. The expanded detail retains what to Keep, what to Build / change and the proposed Done check. Keep refers to the recorded build checkpoint. Completion checks are proposed evidence, not reported results. A class comparison can finish by finding no benefit or an unsupported configuration. Related concepts share the same benchmark, approval flow or integration; they are not eighty separate systems. Earlier recommendation actions and conditional triggers remain in the structured map. The four work types are unchanged. Saqr needs this covers unfinished product capabilities, operating decisions and measurements. Built—check / finish covers existing local capabilities whose gaps, quality or target behavior need checking; it does not imply every related technique is implemented. Optional class test covers a possible comparison or technique, conditional on hardware, model and host support; the planned two-GPU class work is not optional merely because a particular technique is. Not needed now retains deferred/launch-excluded infrastructure and later capstone work. Learning any course concept remains useful even when its implementation is deferred.</p><p>Column 6 records your planning intent, separately from the recommendation. Use in Saqr includes the concept in the product plan; Try in class proposes an experiment, not production adoption; Later defers it; Skip excludes it. Empty built/deferred rows say Not required and save no choice. Existing Test first and Learn only selections retain their raw values and original wording until you replace them; their personal-filter entries are marked Saved. Other legacy Add/Keep/provider values retain the prior Use in Saqr display and their raw saved intent. Initialization writes nothing. Older decision/filter keys stay read-only; future edits use versioned keys. Your widths and resize behavior are unchanged.</p><p>Column 4 offers exactly three multi-select categories: Use in Saqr, Try in class and Later. They match the reviewer choice at the top of each cell, not its work-type note. Multiple selections combine with OR inside a header; the two headers combine with AND. No selection means All. New filter selections save under version 5 and restore on refresh. Earlier filter versions stay read-only: their recommendation meanings are not reinterpreted, so the new recommendation filter starts at All until you make a selection. A saved personal-decision filter still restores. Personal choices and column widths retain their existing storage and behavior. Show all clears one header, while week links clear both. All preferences stay local to this browser.</p><p>'''+link('priority-audit.json','Current product priorities: all eighty points and preservation checks')+' · '+link('history/before-product-priorities-2026-10-22/index.html','Before the priority update')+' · '+link('four-column-meaning-audit.json','All eighty rows: meaning, current build, advice and tradeoff checked against full detail')+' · '+link('history/before-four-column-meaning-audit-2026-10-22/index.html','Before checking meaning across the four columns')+' · '+link('simple-concepts-build-audit.json','Earlier everyday meanings and build summaries')+' · '+link('history/before-simple-concepts-build-2026-10-22/index.html','Before simplifying columns two and three')+' · '+link('everyday-decisions-audit.json','Earlier shorter decision wording')+' · '+link('history/before-everyday-decisions-2026-10-22/index.html','Before simplifying the wording')+' · '+link('product-value-audit.json','Earlier detailed product-value review')+' · '+link('history/before-product-value-2026-10-22/index.html','Before focusing on product value')+' · '+link('plain-consistency-audit.json','All eighty rows: earlier meaning/build/recommendation consistency check')+' · '+link('history/before-plain-consistency-2026-10-22/index.html','Before this consistency check')+' · '+link('plain-decisions-audit.json','Earlier plain-English explanations and decision summaries')+' · '+link('history/before-plain-decisions-2026-10-22/index.html','Before the plain-English decision view')+' · '+link('recommendation-filter-audit.json','Three recommendation categories, multi-select and saved-setting checks')+' · '+link('history/before-recommendation-filter-2026-10-22/index.html','Before filtering reviewer recommendations')+' · '+link('recommended-choices-audit.json','All eighty recommended choices and reasons; saved-setting preservation')+' · '+link('history/before-recommended-choices-2026-10-22/index.html','Before adding reviewer choices')+' · '+link('aligned-scan-audit.json','All eighty rows: status, work and tradeoff reconciliation')+' · '+link('history/before-aligned-scan-2026-10-22/index.html','Before the reconciliation and clearer cell labels')+' · '+link('concrete-work-audit.json','All eighty concepts: Keep, Build / change and Done checks')+' · '+link('history/before-concrete-work-2026-10-22/index.html','Before concrete work plans')+' · '+link('decision-work-types-audit.json','Separated work types and saved-choice preservation')+' · '+link('history/before-decision-work-types-2026-10-22/index.html','Before separating product work and class tests')+' · '+link('cross-column-audit.json','All eighty concepts: status, recommendation and tradeoff review')+' · '+link('history/before-cross-column-review-2026-10-21/index.html','Before the cross-column review')+' · '+link('clear-tradeoffs-audit.json','Clear tradeoffs: before/after and preserved context')+' · '+link('history/before-clear-tradeoffs-2026-10-21/index.html','Before clearer column-five wording')+' · '+link('simple-recommendations-audit.json','Four recommendation labels and filter compatibility')+' · '+link('history/before-simple-recommendations-2026-10-21/index.html','Before simpler recommendations')+' · '+link('simple-decisions-audit.json','Four decision meanings and saved-choice compatibility')+' · '+link('history/before-simple-decisions-2026-10-21/index.html','Before simpler decisions')+' · '+link('tradeoff-audit.json','Tradeoff wording, context and preservation checks')+' · '+link('history/before-decision-tradeoffs-2026-10-21/index.html','Before clearer tradeoffs')+' · '+link('filter-persistence-audit.json','Saved filter and preference checks')+' · '+link('history/before-persistent-filters-2026-10-21/index.html','Before saving filters')+' · '+link('multiselect-audit.json','Multi-select filter and preservation checks')+' · '+link('history/before-multiselect-filters-2026-10-21/index.html','Before multi-select filters')+' · '+link('decision-controls-audit.json','Decision controls and preservation checks')+' · '+link('history/before-decision-controls-2026-10-21/index.html','Before decision controls')+' · '+link('concise-copy-audit.json','Short-copy comparison and meaning checks')+' · '+link('column-resize-audit.json','Previous five-column resize checks')+' · '+link('cell-presentation-audit.json','Cell layout and wording preservation')+' · '+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-concise-copy-2026-10-21/index.html','Before shortening the cells')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="column-resize.js?v='+sha(OUT/'column-resize.js')[:12]+'" defer></script><script src="decision-controls.js?v='+sha(OUT/'decision-controls.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-22',purpose='Learn course concepts to make startup product/engineering decisions',format='All eighty course points linked to five proposed product priorities, four GPU experiments and deliberate deferrals; current build, expected value and limits remain distinct',priorityGroups=GROUPS,currentCheckpoint=dict(source=CURRENT_SOURCE[0],status='Latest real run stopped before correction; newest repair verified offline only',independentQuality='Not established'),courseAccess='Saved signed-in scan of 20 October; Hub closed when rechecked 22 October',recommendationFilter=dict(categories=['Use in Saqr','Try in class','Later'],membership='myRecommendation.choice',combination='OR within each header; AND between headers',storageKey='saqr.course-fit.filters.v5',oldFilterHandling='Older keys remain read-only; old recommendation categories start at All, personal filter restores'),activeMaster=prior['activeMaster'],classPlan=dict(status='Planned; user confirmed 21 October 2026',participants=['Moe','Professor Manzoor'],gpuCount=2,configuration='Unspecified',results='Not established',techniqueChoices='Candidates, not an agreed protocol',productionHosting='Separate decision',source='AGENTS.md'),weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-22',authorization='Update the course table with the recommended priorities and clear reasons linked to exact weeks and points; show what exists, proposed additions and value, and what waits; preserve choices, filters, widths and Master.',change='Add an eighty-point priority plan, exact point/related-work links and a compact faculty discussion summary. Refresh nine research checkpoint rows against the latest read-only repair evidence.',affected=['index.html','review.json','build_review.py','course_priorities.py','review.css','scope.json','verification.json','priority-audit.json','priority-baseline.json','priority-browser-before.json','priority-browser-after.json','preview.png'],preserved=['Eighty original course names, meanings, simple explanations, order and weekly groups','All recommendation categories and personal decision/filter/width scripts','Six-column table structure and saved widths','Full work plans, original plain advice and tradeoffs in structured data','Master v2.5, course source text, product code and other-chat implementation'],previousView='history/before-product-priorities-2026-10-22/index.html',exclusions=['Applying a product roadmap or Master revision','Changing personal choices, saved filters or column widths','Changing recommendation categories or assigned course requirements','New model calls, crawling, mailbox connections, messages, purchases or exports']))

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
 data.update({'easy-'+name:EASY[key][name] for name in ['downside','worth']})
 data.update({'priority-action':NOTES[key]['action'],'priority-value':NOTES[key]['value'],'priority-leave-out':NOTES[key]['leaveOut']})
 expected.update({(key,k):text for k,text in data.items()})
assert check.fields==expected
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
priority_previous=OUT/'history/before-product-priorities-2026-10-22'
priority_manifest=read(priority_previous/'manifest.json')
assert all(sha(priority_previous/p)==v for p,v in priority_manifest.items())
before_html=(priority_previous/'index.html').read_text()
before_rows=extract(before_html);new_rows=extract(html)
assert list(before_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
assert html.count('<td class="personal-cell">')==80 and html.count('class="work-detail"')==80
assert html.count('class="work-detail course-wording"')==80
assert html.count('data-recommended-choice=')==80
assert html.count('<col class=')==6 and html.count('class="header-filter"')==2
for attr in ['data-suggested-decision','data-previous-recommendation','data-recommended-choice']:
 assert re.findall(attr+'="([^\"]+)"',before_html)==re.findall(attr+'="([^\"]+)"',html)
assert re.findall(r'rowspan="(\d+)"',before_html)==re.findall(r'rowspan="(\d+)"',html)
for key in new_rows:
 assert cell(before_rows[key],'personal-cell')==cell(new_rows[key],'personal-cell')
 original_course=cell(before_rows[key],'course-cell')
 updated_course=re.sub(r'<p class="point-reference">.*?</p>','',cell(new_rows[key],'course-cell'),count=1)
 assert original_course==updated_course,key
frozen=['column-resize.js','decision-controls.js','decision-controls.test.cjs','recommended_choices.py','concept_reconciliation.py','plain_decisions.py','product_value.py','concise_copy.py','current_build_status.py','concrete_work.py','decision_tradeoffs.py','simple_concepts_build.py','everyday_decisions.py']
assert all(sha(OUT/name)==priority_manifest[name] for name in frozen)
base=read(OUT/'priority-baseline.json')['protectedFiles']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p or '/reference/' in p or '/reference-v2.5/' in p or '/REQUIREMENTS/SAQR_MASTER_' in p]
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
before_report=read(priority_previous/'review.json');after_report=read(OUT/'review.json')
before={c['id']:c for w in before_report['weeks'] for c in w['concepts']}
after={c['id']:c for w in after_report['weeks'] for c in w['concepts']}
for key in ['activeMaster','classPlan','learningTracks','scope','recommendationFilter','officialReferences']:
 assert before_report[key]==after_report[key],key
assert all(after_report['buildEvidence'][k]==v for k,v in before_report['buildEvidence'].items())
mutable={'buildStatus','simpleConcept'}
for key,row in before.items():
 assert all(after[key][field]==value for field,value in row.items() if field not in mutable),key
 assert all(after[key]['simpleConcept'][field]==row['simpleConcept'][field] for field in ['topic','meaning'])
 if key not in CURRENT:assert after[key]['buildStatus']==row['buildStatus'] and after[key]['simpleConcept']==row['simpleConcept']
 assert after[key]['priorityPlan']==NOTES[key]
 expected_prefix={'use':'P','class':'T','later':'L'}[row['myRecommendation']['choice']]
 assert NOTES[key]['group'].startswith(expected_prefix),key
assert all(check.fields[(c['id'],'course-name')]==c['title'] for c in CONCEPTS)
choice_counts=Counter(v['choice'] for v in CHOICES.values())
assert choice_counts=={'use':42,'class':18,'later':20}
assert after_report['classPlan']['gpuCount']==2 and after_report['classPlan']['results']=='Not established'
assert set(GROUPS)==set(note['group'] for note in NOTES.values())
assert all(len(' '.join(v.values()).split())<=58 for v in SIMPLE.values())
assert all(len(' '.join(v.values()).split())<=50 for v in EASY.values())
assert all('W'+key in html for key in NOTES)
assert all(('#priority-'+note['group']) in html for note in NOTES.values())
# Preserve essential product/course limits and the approved academic study.
assert all(term in NOTES['13.01']['action'] for term in ['Outlook','negotiation','dashboard'])
assert all(term in NOTES['13.04']['action'] for term in ['pause/takeover','current buyer approval'])
assert 'mandatory condition' in NOTES['12.03']['leaveOut']
assert 'later capstone' in NOTES['08.10']['action']
assert 'paid' in NOTES['11.02']['leaveOut'] or 'class access' in NOTES['11.02']['leaveOut']
assert 'approved comparison' in NOTES['08.08']['action']
assert 'blind' in NOTES['13.04']['leaveOut']
assert 'uncertain' in NOTES['07.04']['action']
assert all('completion_22' in STATUS[key]['sources'] for key in CURRENT)
assert 'offline' in after_report['currentCheckpoint']['status']
records={key:dict(week=int(key.split('.')[0]),point=int(key.split('.')[1]),courseTitle=after[key]['title'],pointAnchor=after[key]['pointReference']['anchor'],lesson=after[key]['pointReference']['lesson'],recommendation=after[key]['myRecommendation'],proposal=NOTES[key],currentBuildRefreshed=key in CURRENT) for key in NOTES}
preservation=dict(originalCourseColumnExactApartFromPointLinks=True,originalFullWorkPlansAndTradeoffsExact=True,recommendationValuesUnchanged=True,decisionFilterAndResizeScriptsByteIdentical=True,sixColumnWeeklyStructureAndRowspansExact=True,masterMatchesLock=True,protectedCourseAndMasterFilesUnchanged=True,previousViewPreserved=True,personalDecisionCellsExact=True)
dump('priority-audit.json',dict(date='2026-10-22',authorization='Apply the recommended course priorities to the table; preserve all personal choices, filters, widths and Master.',weeks=14,concepts=80,productPriorities=5,gpuExperiments=4,deferredGroups=5,groupCounts=dict(Counter(v['group'] for v in NOTES.values())),currentBuildRowsRefreshed=list(CURRENT),currentBuildSource=CURRENT_SOURCE[0],records=records,preservation=preservation,browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-22',weeks=14,concepts=80,columns=6,renderedCopyFields=len(expected),priorityMappedRows=len(NOTES),currentBuildRowsRefreshed=len(CURRENT),choiceCounts=dict(choice_counts),preservation=preservation,protectedSourceFiles=len(base),filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))
for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,columns=6,fields=len(expected),priorities=5,gpuExperiments=4,currentBuildRowsRefreshed=len(CURRENT),protectedSourceFiles=len(base),columnResizingPreserved=True,decisionControlsPreserved=True)))

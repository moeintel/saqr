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
BASE_DECISIONS,BASE_STATUS=DECISIONS,STATUS
DECISIONS,STATUS=apply_copy(DECISIONS,STATUS)
assert set(DECISIONS)==set(STATUS)==set(TRADEOFFS)=={c['id'] for c in CONCEPTS}
assert set(PLANS)==set(DECISIONS) and len(PLANS)==80
assert all(set(v)=={'keep','build','done'} and all(v.values()) for v in PLANS.values())
assert all(set(v)=={'gain','cost','worth'} and all(v.values()) for v in TRADEOFFS.values())
assert all(all(v.get(k) for k in ['fit','use','verdict','action','gain','cost','build_state']) for v in DECISIONS.values())
FIT={'Direct':'Applies directly','Provider':'Through the host','Later':'For later','Foundation':'Learn & apply','Alternative':'Optional alternative','Class':'Class experiment'}
assert all(v['fit'] in FIT for v in DECISIONS.values())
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
refs=prior['officialReferences']
reading={1:['mlflow','prefix'],2:['tuning','prefix'],3:['tuning','prefix','parallel'],4:['dynamo'],5:['parallel'],6:['parallel'],7:['parallel'],8:['probes','prefix','tuning'],9:['dynamo'],10:['terraform'],11:['tuning'],12:[],13:[],14:[]}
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
  key=c['id'];v=DECISIONS[key];live=STATUS[key];trade=TRADEOFFS[key];plan=PLANS[key];anchor='concept-'+key.replace('.','-')
  previous_label,previous_category=RECOMMENDATIONS[v['verdict']]
  recommendation_category=WORK_BY_CONCEPT[key];recommendation_label=WORK_TYPES[recommendation_category]
  current='<div class="cell-notes">'+field('build-state',v['build_state'],'strong','cell-lead')
  current+='<p class="cell-purpose">'+field('fit-label',FIT[v['fit']],'span')+' · '+field('product-use',v['use'],'span')+'</p>'
  current+='<p class="cell-section"><strong class="cell-label">Works now</strong>'+field('built',live['now'],'span')+'</p>'
  current+='<p class="cell-section"><strong class="cell-label">Still missing</strong>'+field('gap',live['gap'],'span')+'</p></div>'
  decision='<div class="cell-notes">'+field('verdict',recommendation_label,'strong','decision-title')
  for label,name in [('Keep','keep'),('Build / change','build'),('Done when','done')]:
   decision+='<p class="cell-section'+(' work-next' if name=='build' else '')+'"><strong class="cell-label">'+label+'</strong>'+field(name,plan[name],'span')+'</p>'
  decision+='</div>'
  tradeoff='<div class="cell-notes">'
  for label,name in [('Gain','gain'),('Cost / effort','cost'),('Worth it when','worth')]:
   tradeoff+='<p class="cell-section"><strong class="cell-label">'+label+'</strong>'+field(name,trade[name],'span')+'</p>'
  tradeoff+='</div>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'" data-suggested-decision="'+recommendation_category+'" data-previous-recommendation="'+previous_category+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td><td class="personal-cell"></td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=recommendation_label,recommendationCategory=recommendation_category,previousRecommendation=previous_label,previousRecommendationCategory=previous_category,originalRecommendation=v['verdict'],action=v['action'],revisitWhen=v['when'],implementationPlan=plan,expectedBenefit=trade['gain'],costAndRisk=trade['cost'],worthWhen=trade['worth']))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>What should you use to build Saqr?</h1></div><p class="meta">22 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>What works → what changes → is it worth it?</strong> Follow one concept across columns 3–5. Each cell uses short labels; the main build step stands out.</p><p><strong>One startup, two learning tracks.</strong> Manzoor’s production concepts guide how Saqr is served, deployed, coordinated, monitored and paid for. Your '''+link(nlp,'Applied NLP plan for Artem')+''' focuses on understanding requirements, retrieving supplier evidence and interpreting quotations. They meet in the same product: useful language capabilities that operate reliably.</p><p><strong>Read across:</strong> column 3 shows Works now / Still missing; column 4 shows Keep / Build / Done; column 5 shows Gain / Cost / Worth it when. Built rows need verification or completion, not a new feature-adoption decision. Deferred tools stay under “Not needed now”. The plans describe work if included, not completed features. Related concepts reuse shared work. Benefits remain unproven unless evidence is stated.</p><p class="build-summary"><strong>Class plan:</strong> You and Manzoor plan to test Saqr on <strong>two GPUs</strong>. Hardware/configuration and results are pending. The two-GPU class work stays planned; the specific techniques below are optional choices within it. Production hosting remains undecided.</p><p class="build-summary"><strong>Current build:</strong> hybrid/TinyBERT, early mandatory screening and full-report review are implemented locally. Recorded research remains Partial; the newest screening/report repairs have offline proof, with no fresh real-model retest. Live supplier email, complete five-agent operation, independent quality benefit and target operations remain unfinished. Master and product are unchanged.</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''<button id="reset-column-widths" type="button" title="Restore the original column widths" hidden>Reset widths</button></nav>
<div id="decision-toolbar" class="decision-toolbar" hidden><p class="filter-guide"><strong>Column 4:</strong> <strong>Saqr needs this</strong> = prioritize missing work · <strong>Built—check / finish</strong> = keep and verify · <strong>Optional class test</strong> = choose a comparison · <strong>Not needed now</strong> = no current work. Filter a type in its header.</p><p id="decision-guide" class="filter-guide"><strong>Your choice:</strong> Use in Saqr = product plan · Try in class = experiment only · Later = defer · Skip = leave out. Built checks and deferred tools need no new choice. Existing “Test first” selections stay unchanged until you replace them.</p><output id="decision-summary" role="status" aria-live="polite"></output><p id="decision-storage-note"></p></div>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · Course concept<br><span>Original weekly bullets</span></th><th scope="col">3 · What works?<br><span>Use · Working · Missing</span></th><th scope="col">4 · Keep / build / done<br><details id="recommendation-filter" class="header-filter" hidden><summary aria-label="Filter work types in column 4">All work types</summary></details></th><th scope="col">5 · Is it worth it?<br><span>Gain · Cost / effort · When</span></th><th scope="col">6 · My decision<br><details id="personal-filter" class="header-filter" hidden><summary aria-label="Filter my decisions in column 6">All choices</summary></details></th></tr></thead>'''+''.join(rows)+'''</table><p id="decision-empty" class="decision-empty" hidden>No concepts match this decision.<button id="show-all-decisions" type="button">Show all</button></p>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Run the planned two-GPU class test; choose production infrastructure from measured results and customer needs.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. The two-GPU test is confirmed by you; exact hardware, model and comparisons still need agreement with Manzoor. His brief does not mandate every lecture tool. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. Column 2 wording, order, bullets and meanings are preserved. The full Week 14 lesson remains locked; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. Column 5 uses three short sections for each concept: Gain, Cost / effort and Worth it when. The last line states the timing, workload or evidence needed to justify adoption; class learning and production adoption remain separate. It weighs useful implementation against added work, resources and risk; no effort estimate, financial saving or quality gain is invented. A useful class experiment does not automatically justify production infrastructure. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. GPU rows reflect your planned two-GPU class test. Specific techniques are recommendations to discuss, not a confirmed protocol. Other conditional techniques retain workload/ownership triggers. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and recorded trials. This pass also checked the completed early-screening and 22 October report-consistency repairs against their implementation records. Newer work supersedes the previous map’s repair checkpoint: one real saved-source K2 correction passed in 23.6 seconds; report coverage, complete question drafts, collection display and evidence/interpretation separation were subsequently repaired offline. The result remains Partial with no complete current handover. Exact evidence does not certify a model interpretation. Earlier public observations and offline audits remain dated evidence, not independent quality results. The current guide links the underlying work. Early mandatory screening and complete-report consistency review are now implemented and verified offline. They retain Unknowns, source permissions and buyer handover gates. Neither the screening audit nor the report-consistency repair made a new external model call or establishes independent sourcing quality. Older results remain dated history; fresh real-model and target operating evidence are still missing.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>Every column 4 cell now names what to Keep, what to Build / change if included, and when the work would be Done. Keep refers to the recorded build checkpoint. Completion checks are proposed evidence, not reported results. A class comparison can finish by finding no benefit or an unsupported configuration. Related concepts share the same benchmark, approval flow or integration; they are not eighty separate systems. Earlier recommendation actions and conditional triggers remain in the structured map. The four work types are unchanged. Saqr needs this covers unfinished product capabilities, operating decisions and measurements. Built—check / finish covers existing local capabilities whose gaps, quality or target behavior need checking; it does not imply every related technique is implemented. Optional class test covers a possible comparison or technique, conditional on hardware, model and host support; the planned two-GPU class work is not optional merely because a particular technique is. Not needed now retains deferred/launch-excluded infrastructure and later capstone work. Learning any course concept remains useful even when its implementation is deferred.</p><p>Column 6 records your planning intent, separately from the recommendation. Use in Saqr includes the concept in the product plan; Try in class proposes an experiment, not production adoption; Later defers it; Skip excludes it. Empty built/deferred rows say Not required and save no choice. Existing Test first and Learn only selections retain their raw values and original wording until you replace them; their personal-filter entries are marked Saved. Other legacy Add/Keep/provider values retain the prior Use in Saqr display and their raw saved intent. Initialization writes nothing. Older decision/filter keys stay read-only; future edits use versioned keys. Your widths and resize behavior are unchanged.</p><p>Header filters still allow multiple selections. New work-type filters match the new groups. A saved old recommendation filter keeps its exact previous row membership, shown under Saved filter, until you clear or replace it; it is never silently broadened into the new groups. Personal filters retain previous Test first/Learn only categories when needed. Both headers combine together; no checked category means all. Show all clears one header, while week links clear both. Filters, decisions and widths stay local to this browser. No product, proposal or runtime setting is changed.</p><p>'''+link('aligned-scan-audit.json','All eighty rows: status, work and tradeoff reconciliation')+' · '+link('history/before-aligned-scan-2026-10-22/index.html','Before the reconciliation and clearer cell labels')+' · '+link('concrete-work-audit.json','All eighty concepts: Keep, Build / change and Done checks')+' · '+link('history/before-concrete-work-2026-10-22/index.html','Before concrete work plans')+' · '+link('decision-work-types-audit.json','Separated work types and saved-choice preservation')+' · '+link('history/before-decision-work-types-2026-10-22/index.html','Before separating product work and class tests')+' · '+link('cross-column-audit.json','All eighty concepts: status, recommendation and tradeoff review')+' · '+link('history/before-cross-column-review-2026-10-21/index.html','Before the cross-column review')+' · '+link('clear-tradeoffs-audit.json','Clear tradeoffs: before/after and preserved context')+' · '+link('history/before-clear-tradeoffs-2026-10-21/index.html','Before clearer column-five wording')+' · '+link('simple-recommendations-audit.json','Four recommendation labels and filter compatibility')+' · '+link('history/before-simple-recommendations-2026-10-21/index.html','Before simpler recommendations')+' · '+link('simple-decisions-audit.json','Four decision meanings and saved-choice compatibility')+' · '+link('history/before-simple-decisions-2026-10-21/index.html','Before simpler decisions')+' · '+link('tradeoff-audit.json','Tradeoff wording, context and preservation checks')+' · '+link('history/before-decision-tradeoffs-2026-10-21/index.html','Before clearer tradeoffs')+' · '+link('filter-persistence-audit.json','Saved filter and preference checks')+' · '+link('history/before-persistent-filters-2026-10-21/index.html','Before saving filters')+' · '+link('multiselect-audit.json','Multi-select filter and preservation checks')+' · '+link('history/before-multiselect-filters-2026-10-21/index.html','Before multi-select filters')+' · '+link('decision-controls-audit.json','Decision controls and preservation checks')+' · '+link('history/before-decision-controls-2026-10-21/index.html','Before decision controls')+' · '+link('concise-copy-audit.json','Short-copy comparison and meaning checks')+' · '+link('column-resize-audit.json','Previous five-column resize checks')+' · '+link('cell-presentation-audit.json','Cell layout and wording preservation')+' · '+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-concise-copy-2026-10-21/index.html','Before shortening the cells')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="column-resize.js?v='+sha(OUT/'column-resize.js')[:12]+'" defer></script><script src="decision-controls.js?v='+sha(OUT/'decision-controls.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-22',purpose='Learn course concepts to make startup product/engineering decisions',format='Reconciled status, conditional work and tradeoffs with clear cell labels; unchanged weekly layout and resizable columns',activeMaster=prior['activeMaster'],classPlan=dict(status='Planned; user confirmed 21 October 2026',participants=['Moe','Professor Manzoor'],gpuCount=2,configuration='Unspecified',results='Not established',techniqueChoices='Candidates, not an agreed protocol',productionHosting='Separate decision',source='AGENTS.md'),weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-22',authorization='Check columns three, four and five together for all eighty concepts; correct disagreement and improve scanning without changing choices, filters, layout or Master.',change='Reconcile existing work, conditional deliverables, completion checks and tradeoffs; acknowledge completed screening/report repairs without claiming a new real-model result. Use short consistent labels and emphasize only the build step inside the same cells.',affected=['index.html','review.json','build_review.py','review.css','concise_copy.py','current_build_status.py','concrete_work.py','decision_tradeoffs.py','scope.json','verification.json','aligned-scan-audit.json','aligned-scan-baseline.json','preview.png'],preserved=['All eighty original course bullets/meanings/order and fourteen weekly groups','Six-column table, row grouping, sticky header, theme, body type size, resize script and saved widths','Unchanged controls/storage code; every raw saved choice and filter membership','Recommendation work groups, original actions/conditions and existing source evidence','Master v2.5, lock/reader, course text, product code and other-chat work','Planned two-GPU class test, conditional techniques, later capstone training and separate production decision'],previousView='history/before-aligned-scan-2026-10-22/index.html',exclusions=['Choosing concepts or experiments for Moe','Implementing any recommendation, changing runtime, architecture or proposal wording','Claiming new trials, independent quality, measured gains, paid costs or target readiness','Adding columns/cards/controls, changing weekly layout, storage, exports or remote data']))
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
 data={'fit-label':FIT[v['fit']],'product-use':v['use'],'build-state':v['build_state'],'built':STATUS[key]['now'],'gap':STATUS[key]['gap'],'verdict':WORK_TYPES[WORK_BY_CONCEPT[key]],'keep':PLANS[key]['keep'],'build':PLANS[key]['build'],'done':PLANS[key]['done'],'gain':TRADEOFFS[key]['gain'],'cost':TRADEOFFS[key]['cost'],'worth':TRADEOFFS[key]['worth']}
 expected.update({(key,k):text for k,text in data.items()})
assert check.fields==expected
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
before_html=(scan_previous/'index.html').read_text()
before_rows=extract(before_html);new_rows=extract(html)
assert list(before_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
assert all(cell(before_rows[k],kind)==cell(new_rows[k],kind) for k in new_rows for kind in ['course-cell','personal-cell'])
assert html.count('<td class="personal-cell">')==80 and html.count('data-suggested-decision=')==80
assert html.count('data-previous-recommendation=')==80
assert html.count('<col class=')==6 and html.count('class="header-filter"')==2
for attr in ['data-suggested-decision','data-previous-recommendation']:
 assert re.findall(attr+'="([^\"]+)"',before_html)==re.findall(attr+'="([^\"]+)"',html)
assert re.findall(r'rowspan="(\d+)"',before_html)==re.findall(r'rowspan="(\d+)"',html)
frozen=['column-resize.js','decision-controls.js','decision-controls.test.cjs','concrete-work-audit.json']
assert all(sha(OUT/name)==scan_manifest[name] for name in frozen)
# Existing stylesheet is an exact prefix. Only cell-level label/emphasis rules follow it.
assert (OUT/'review.css').read_text().startswith((scan_previous/'review.css').read_text())
css_addition=(OUT/'review.css').read_text()[len((scan_previous/'review.css').read_text()):]
assert not re.search(r'(?:[;{]\s*)(?:width|height|position|table-layout)\s*:',css_addition)
assert all(term not in css_addition for term in ['thead','header{','col{'])
base=read(OUT/'aligned-scan-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
before_report=read(scan_previous/'review.json');after_report=read(OUT/'review.json')
before={c['id']:c for w in before_report['weeks'] for c in w['concepts']}
after={c['id']:c for w in after_report['weeks'] for c in w['concepts']}
for key in ['activeMaster','classPlan','officialReferences','learningTracks','scope']:
 assert before_report[key]==after_report[key],key
stable=['id','week','title','meaning','applicability','productUse','buildState','productDecision','recommendationCategory','previousRecommendation','previousRecommendationCategory','originalRecommendation','action','revisitWhen']
assert all(all(before[k][f]==c[f] for f in stable) for k,c in after.items())
old_copy=Check();old_copy.feed(before_html)
assert len(old_copy.fields)==len(check.fields)==960
changed_fields={k:dict(before=old_copy.fields[k],after=value) for k,value in check.fields.items() if value!=old_copy.fields[k]}
work_counts=Counter(WORK_BY_CONCEPT.values())
assert work_counts=={'need':19,'check':23,'class':29,'defer':9}
# Cross-column conditions checked in the complete row-by-row review.
assert 'saved case state already built' in TRADEOFFS['01.01']['cost']
assert 'multiple owned serving pools' in TRADEOFFS['02.06']['worth'].lower()
assert 'parity/bounds checks' in PLANS['03.05']['done']
assert all(s in PLANS['04.03']['build'] for s in ['model fit','transfer support','prompt interference'])
assert 'prompt interference' in TRADEOFFS['04.03']['worth']
assert 'provider-operated generation' in PLANS['05.06']['keep']
assert 'screening' in after['08.07']['buildStatus']['now'] and 'screening' in PLANS['08.07']['keep']
assert 'independent query/condition labels' in PLANS['08.07']['build']
assert 'may' in TRADEOFFS['08.07']['gain'].lower() and 'not yet proven' in TRADEOFFS['08.07']['gain']
assert 'offline checks' in after['08.09']['buildStatus']['now'] and 'No fresh real-model retest' in after['08.09']['buildStatus']['gap']
assert 'no saving' in PLANS['08.12']['done']
assert 'class: compare one example' in TRADEOFFS['10.04']['worth'].lower()
assert 'entire cloud bill' in TRADEOFFS['11.05']['cost']
assert 'routine messages within limits' in PLANS['12.04']['build']
assert 'buyer approval' in PLANS['12.04']['build'] and 'Within-mandate routine messages proceed' in PLANS['12.04']['done']
assert all(s in PLANS['13.01']['build'] for s in ['research→Qualification','Outlook send/monitor/reply','mandate-bound negotiation','buyer-approved award/rejection'])
assert 'implemented complete-report review' in PLANS['13.03']['keep']
assert 'fresh authorized case' in PLANS['13.03']['build'] and 'fresh real-model' in after['13.03']['buildStatus']['gap']
assert 'buyer’s approved decision' in PLANS['13.04']['build']
assert all(PLANS[k]['build'].startswith('No ') for k in WORK_GROUPS['defer'].split())
assert 'No training now' in PLANS['08.10']['build']
assert 'four-variant, 240-run' in PLANS['08.08']['build']
assert after_report['classPlan']['gpuCount']==2 and after_report['classPlan']['results']=='Not established'
assert 'separate replicas fit' in PLANS['04.02']['build']
assert 'selected class design needs cross-worker' in PLANS['04.04']['build']
assert 'model fits each GPU' in PLANS['05.02']['build']
assert 'justified model needing a device split' in PLANS['05.03']['build']
assert 'compatible model, engine and GPU link' in PLANS['06.02']['build']
words=lambda text:len(text.split())
plan_words={k:sum(words(t) for t in value.values()) for k,value in PLANS.items()}
tradeoff_words={k:sum(words(t) for t in value.values()) for k,value in TRADEOFFS.items()}
assert max(plan_words.values())<=60 and max(tradeoff_words.values())<=55
assert all(not re.search(r'\b\d{2}\.\d{2}\b',t) for v in PLANS.values() for t in v.values())
records={}
for k,c in after.items():
 changed={field:dict(before=old_copy.fields[(k,field)],after=check.fields[(k,field)]) for field in ['built','gap','keep','build','done','gain','cost','worth'] if old_copy.fields[(k,field)]!=check.fields[(k,field)]}
 records[k]=dict(title=c['title'],workType=WORK_BY_CONCEPT[k],reviewed=True,result='Aligned after wording/evidence correction' if changed else 'Aligned; substantive copy retained',before=before[k],after=c,changedFields=changed,checks=['Existing components kept; unfinished work remains conditional','Completion check fits the proposed work; improvement is not assumed','Gain and cost refer to that same work; adoption conditions retained','Class technique is separate from production hosting; no new experiment result claimed'])
source_pins={k:dict(path=p,label=label,sha256=sha(ROOT/p)) for k,(p,label) in SOURCES.items()}
new_evidence=dict(screening=read(ROOT/SOURCES['screening'][0]),reportConsistency=read(ROOT/SOURCES['report_consistency'][0]))
assert new_evidence['screening']['status']==new_evidence['reportConsistency']['status']=='complete'
assert new_evidence['reportConsistency']['real_model_retest'].startswith('Not performed')
preservation=dict(originalCourseAndPersonalCellsByteIdentical=True,weeklyGroupsOrderRowspansAndSixColumnsUnchanged=True,workTypesAndFilterMembershipUnchanged=True,priorStylesheetRulesPreserved=True,onlyCellLabelsAndEmphasisAdded=True,bodyTypeScaleUnchanged=True,resizeControlsAndTestsByteIdentical=True,previousViewAndAuditsPreserved=True,masterMatchesLock=True,courseProductAndOtherChatUntouched=True)
dump('aligned-scan-audit.json',dict(date='2026-10-22',authorization='Reconcile all eighty concepts across status, conditional work and tradeoffs, with clearer cell formatting and unchanged preferences/layout/Master.',weeks=14,concepts=80,columns=6,allRowsReviewed=True,records=records,changedRows=sum(bool(r['changedFields']) for r in records.values()),changedSubstantiveFields=sum(len(r['changedFields']) for r in records.values()),globalLabelChanges='Applicability labels shortened consistently; original semantic values remain in structured data.',workTypeCounts=dict(work_counts),newEvidence=new_evidence,sourcePins=source_pins,limits=['No fresh model/GPU/mail/collection run by this review','Latest screening/report repairs have recorded offline proof, not independent sourcing quality','Class work remains planned; techniques and production hosting remain undecided','Locked Master retains its approved wording and planned reranking status'],preservation=preservation,browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-22',weeks=14,concepts=80,columns=6,renderedCopyFields=960,allRowsReviewed=True,allOriginalCourseConceptsPreserved=True,originalRecommendationBasisAndConditionsPreserved=True,workTypeCounts=dict(work_counts),decisionStorageFilterAndResizeCodeUnchanged=True,cellFormattingOnly=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))

for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,columns=6,fields=len(expected),tradeoffAverageWords=round(sum(tradeoff_words.values())/80,1),protectedFilesUnchanged=len(protected),columnResizingPreserved=True,decisionControls=True)))

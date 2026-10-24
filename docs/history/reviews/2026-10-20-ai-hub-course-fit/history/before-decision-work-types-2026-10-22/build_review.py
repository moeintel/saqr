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
BASE_DECISIONS,BASE_STATUS=DECISIONS,STATUS
DECISIONS,STATUS=apply_copy(DECISIONS,STATUS)
assert set(DECISIONS)==set(STATUS)==set(TRADEOFFS)=={c['id'] for c in CONCEPTS}
assert all(set(v)=={'gain','cost','worth'} and all(v.values()) for v in TRADEOFFS.values())
assert all(all(v.get(k) for k in ['fit','use','verdict','action','gain','cost','build_state']) for v in DECISIONS.values())
FIT={'Direct':'Yes · directly','Provider':'Yes · through the host','Later':'Not needed now','Foundation':'Understand; not a feature','Alternative':'Optional alternative','Class':'Yes · class test'}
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
  key=c['id'];v=DECISIONS[key];live=STATUS[key];trade=TRADEOFFS[key];anchor='concept-'+key.replace('.','-')
  recommendation_label,recommendation_category=RECOMMENDATIONS[v['verdict']]
  current='<div class="cell-notes"><div class="cell-intro">'+field('fit-label',FIT[v['fit']],'strong','cell-lead')+field('product-use',v['use'])+'</div>'
  current+='<p><strong>Build:</strong> '+field('build-state',v['build_state'],'span')+' · '+field('built',live['now'],'span')+'</p>'
  current+='<p><strong>Missing:</strong> '+field('gap',live['gap'],'span')+'</p></div>'
  decision='<div class="cell-notes">'+field('verdict',recommendation_label,'strong','decision-title')+field('action',v['action'])
  if v['when']:decision+='<p><strong>'+('Requires:' if v['fit']=='Class' else 'Revisit when:')+'</strong> '+field('when',v['when'],'span')+'</p>'
  decision+='</div>'
  tradeoff='<div class="cell-notes"><p><strong>What you gain:</strong> '+field('gain',trade['gain'],'span')+'</p>'
  tradeoff+='<p><strong>Cost / complexity:</strong> '+field('cost',trade['cost'],'span')+'</p>'
  tradeoff+='<p><strong>Worth it when:</strong> '+field('worth',trade['worth'],'span')+'</p></div>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'" data-suggested-decision="'+recommendation_category+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td><td class="personal-cell"></td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=recommendation_label,recommendationCategory=recommendation_category,originalRecommendation=v['verdict'],action=v['action'],revisitWhen=v['when'],expectedBenefit=trade['gain'],costAndRisk=trade['cost'],worthWhen=trade['worth']))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>What should you use to build Saqr?</h1></div><p class="meta">21 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Start with each course bullet.</strong> Does it apply to Saqr? What is built? Should you use it, test it, defer it or skip it — and what is the tradeoff?</p><p><strong>One startup, two learning tracks.</strong> Manzoor’s production concepts guide how Saqr is served, deployed, coordinated, monitored and paid for. Your '''+link(nlp,'Applied NLP plan for Artem')+''' focuses on understanding requirements, retrieving supplier evidence and interpreting quotations. They meet in the same product: useful language capabilities that operate reliably.</p><p><strong>How to read columns 3–5:</strong> applicability and current state → product decision → expected gain versus cost/risk. “Through the host” means use the concept without building the engine yourself. “Not needed now” includes a reason or revisit trigger. Built locally describes implementation, not proven buyer benefit. Test first can mean evaluating an existing feature before production use; it does not mean rebuilding it. Column 5 shows what you gain, the cost/complexity and the condition that makes it worthwhile. Class learning can be worthwhile without production adoption; benefits are not reported results.</p><p class="build-summary"><strong>Class plan:</strong> You and Manzoor plan to test Saqr on <strong>two GPUs</strong>. Hardware/configuration and results are pending. Specific techniques below are candidates; production hosting remains undecided.</p><p class="build-summary"><strong>Current build:</strong> hybrid vectors/TinyBERT and real IFM calls work locally; bounded evidence correction and newer report repairs exist. Research still produces a Partial package. Live supplier email, complete five-agent operation, independent quality benefit and target operations remain unfinished. Master and product are unchanged.</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''<button id="reset-column-widths" type="button" title="Restore the original column widths" hidden>Reset widths</button></nav>
<div id="decision-toolbar" class="decision-toolbar" hidden><p class="filter-guide"><strong>Column 4 is advice; column 6 is your choice.</strong> Both use the four labels below. Tick multiple categories in either header; combine both filters to compare.</p><p id="decision-guide" class="filter-guide"><strong>Use in Saqr</strong> = keep or adopt the useful part · <strong>Test first</strong> = evaluate before adoption · <strong>Later</strong> = defer this delivery · <strong>Skip</strong> = leave out of the product plan. Use can mean applying knowledge or using a provider; it does not always mean building it yourself.</p><output id="decision-summary" role="status" aria-live="polite"></output><p id="decision-storage-note"></p></div>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · Course concept<br><span>Original weekly bullets</span></th><th scope="col">3 · Applies? Built?<br><span>Product use · State · Gap</span></th><th scope="col">4 · Worth using in Saqr?<br><details id="recommendation-filter" class="header-filter" hidden><summary aria-label="Filter recommendations in column 4">All recommendations</summary></details></th><th scope="col">5 · The tradeoff<br><span>Gain · Cost / complexity · When</span></th><th scope="col">6 · My decision<br><details id="personal-filter" class="header-filter" hidden><summary aria-label="Filter my decisions in column 6">All choices</summary></details></th></tr></thead>'''+''.join(rows)+'''</table><p id="decision-empty" class="decision-empty" hidden>No concepts match this decision.<button id="show-all-decisions" type="button">Show all</button></p>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Run the planned two-GPU class test; choose production infrastructure from measured results and customer needs.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. The two-GPU test is confirmed by you; exact hardware, model and comparisons still need agreement with Manzoor. His brief does not mandate every lecture tool. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. Column 2 wording, order, bullets and meanings are preserved. The full Week 14 lesson remains locked; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. Column 5 uses three short lines for each concept: What you gain, Cost / complexity and Worth it when. The last line states the timing, workload or evidence needed to justify adoption; class learning and production adoption remain separate. It weighs useful implementation against added work, resources and risk; no effort estimate, financial saving or quality gain is invented. A useful class experiment does not automatically justify production infrastructure. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. GPU rows reflect your planned two-GPU class test. Specific techniques are recommendations to discuss, not a confirmed protocol. Other conditional techniques retain workload/ownership triggers. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and recorded trials. Newer work supersedes the previous map’s repair checkpoint: one real saved-source K2 correction passed in 23.6 seconds; report coverage, complete question drafts, collection display and evidence/interpretation separation were subsequently repaired offline. The result remains Partial with no complete current handover. Exact evidence does not certify a model interpretation. Earlier public observations and offline audits remain dated evidence, not independent quality results. The current guide links the underlying work. Concurrent requirement-screening edits were in progress during this check, with no completed validation record available in their review folder; they are not counted as validated features here.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>Column 4 groups the existing advice under four labels: Use in Saqr, Test first, Later and Skip. Actions and conditions distinguish existing controls to keep, unfinished live-product work and conditional class experiments. The cross-column review clarifies their scope without changing the four recommendation categories. Use in Saqr includes keeping working features, applying course knowledge and using provider capabilities. Learning transformer concepts does not mean building a transformer. The Pulumi alternative is grouped under Test first; it still calls for one infrastructure stack. Class candidates remain tests with their hardware/model requirements. Column 6 records your own decision and has a separate header filter. My decision has four choices: Use in Saqr includes the concept in the product plan (keep working capabilities; plan missing work), Test first requests evaluation before adoption, Later defers it from the current delivery, and Skip leaves it out of the product plan. Not decided clears a choice. These record planning intent, not approval to implement or edit the Master. Earlier Add, Keep and Use provider choices display under Use in Saqr while their original stored values are retained. An earlier Learn only choice stays explicitly labelled until replaced; it is not silently turned into Skip. Tick more than one category in a header to combine them, such as Use in Saqr + Test first. The two headers apply together: a row must match both. Show all clears that header; no checked categories means no restriction. Counts show totals across the complete table. Choices and both header filters are remembered in this browser when you refresh or reopen this page. They change this review only. Show all and week links also save the cleared filter selection. The six-column view reuses your previous five-column width proportions while reserving room for the new column; the original saved widths remain preserved.</p><p>'''+link('cross-column-audit.json','All eighty concepts: status, recommendation and tradeoff review')+' · '+link('history/before-cross-column-review-2026-10-21/index.html','Before the cross-column review')+' · '+link('clear-tradeoffs-audit.json','Clear tradeoffs: before/after and preserved context')+' · '+link('history/before-clear-tradeoffs-2026-10-21/index.html','Before clearer column-five wording')+' · '+link('simple-recommendations-audit.json','Four recommendation labels and filter compatibility')+' · '+link('history/before-simple-recommendations-2026-10-21/index.html','Before simpler recommendations')+' · '+link('simple-decisions-audit.json','Four decision meanings and saved-choice compatibility')+' · '+link('history/before-simple-decisions-2026-10-21/index.html','Before simpler decisions')+' · '+link('tradeoff-audit.json','Tradeoff wording, context and preservation checks')+' · '+link('history/before-decision-tradeoffs-2026-10-21/index.html','Before clearer tradeoffs')+' · '+link('filter-persistence-audit.json','Saved filter and preference checks')+' · '+link('history/before-persistent-filters-2026-10-21/index.html','Before saving filters')+' · '+link('multiselect-audit.json','Multi-select filter and preservation checks')+' · '+link('history/before-multiselect-filters-2026-10-21/index.html','Before multi-select filters')+' · '+link('decision-controls-audit.json','Decision controls and preservation checks')+' · '+link('history/before-decision-controls-2026-10-21/index.html','Before decision controls')+' · '+link('concise-copy-audit.json','Short-copy comparison and meaning checks')+' · '+link('column-resize-audit.json','Previous five-column resize checks')+' · '+link('cell-presentation-audit.json','Cell layout and wording preservation')+' · '+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-concise-copy-2026-10-21/index.html','Before shortening the cells')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="column-resize.js?v='+sha(OUT/'column-resize.js')[:12]+'" defer></script><script src="decision-controls.js?v='+sha(OUT/'decision-controls.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',purpose='Learn course concepts to make startup product/engineering decisions',format='Concise columns 3–5; original fourteen-week concept map and resizable columns',activeMaster=prior['activeMaster'],classPlan=dict(status='Planned; user confirmed 21 October 2026',participants=['Moe','Professor Manzoor'],gpuCount=2,configuration='Unspecified',results='Not established',techniqueChoices='Candidates, not an agreed protocol',productionHosting='Separate decision',source='AGENTS.md'),weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-21',authorization='Check columns 3, 4 and 5 together for every concept and reconcile build status, recommendation and tradeoff; preserve layout, saved choices and Master.',change='Clarify ambiguous implementation scope, conditional class experiments, existing-feature evaluation and unfinished live communication. Add direct native-code references for qualification, commercial controls, budgets and the sandbox mailbox. Review all eighty concepts.',affected=['index.html','review.json','concise_copy.py','current_build_status.py','decision_tradeoffs.py','build_review.py','scope.json','verification.json','cross-column-audit.json','cross-column-baseline.json','preview.png'],preserved=['Fourteen weekly groups, eighty original course concepts, order and all column-two text','All four recommendation categories for every row; no personal decisions made','Stylesheet, decision/filter/resize scripts and saved choices, filters and widths','Master v2.5, lock/reader, course text, product/architecture and the other chat’s work','Two-GPU class plan remains planned; techniques conditional and results unestablished'],previousView='history/before-cross-column-review-2026-10-21/index.html',exclusions=['Implementation, runtime activation, new tests of live sourcing or external model calls','Proposal edits, promotion to production or adoption on Moe’s behalf','New empirical quality, cost, buyer-value or deployment claims','Layout, controls or storage-format changes']))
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
 data={'fit-label':FIT[v['fit']],'product-use':v['use'],'build-state':v['build_state'],'built':STATUS[key]['now'],'gap':STATUS[key]['gap'],'verdict':RECOMMENDATIONS[v['verdict']][0],'action':v['action'],'gain':TRADEOFFS[key]['gain'],'cost':TRADEOFFS[key]['cost'],'worth':TRADEOFFS[key]['worth']}
 if v['when']:data['when']=v['when']
 expected.update({(key,k):text for k,text in data.items()})
assert check.fields==expected
assert 'What to show Manzoor' not in html and '<strong>Show now:</strong>' not in html
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
before_rows=extract((cross_previous/'index.html').read_text());new_rows=extract(html)
assert list(before_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
assert all(cell(before_rows[k],kind)==cell(new_rows[k],kind) for k in new_rows for kind in ['course-cell','personal-cell'])
assert html.count('<td class="personal-cell">')==80 and html.count('data-suggested-decision=')==80
assert html.count('<col class=')==6 and html.count('class="header-filter"')==2
for name in ['review.css','column-resize.js','decision-controls.js','decision-controls.test.cjs','simple-decisions-audit.json','simple-recommendations-audit.json','tradeoff-audit.json','clear-tradeoffs-audit.json']:
 assert sha(OUT/name)==cross_manifest[name],name
for name in ['startup_decisions.py','concept_reconciliation.py','live-source-inventory.json','startup-decision-audit.json','cell-presentation-audit.json','concise-copy-audit.json','column-resize-audit.json']:
 assert sha(OUT/name)==interaction_manifest[name],name
assert all((ROOT/p).is_file() for p,label in SOURCES.values())
base=read(OUT/'cross-column-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
before_report=read(cross_previous/'review.json');after_report=read(OUT/'review.json')
before={c['id']:c for w in before_report['weeks'] for c in w['concepts']}
after={c['id']:c for w in after_report['weeks'] for c in w['concepts']}
allowed={'applicability','productUse','buildState','buildStatus','action','expectedBenefit','costAndRisk','worthWhen'}
changes={k:{field:dict(before=before[k][field],after=value) for field,value in c.items() if value!=before[k][field]} for k,c in after.items()}
assert all(set(fields)<=allowed for fields in changes.values())
assert all(before[k]['revisitWhen']==after[k]['revisitWhen'] for k in after)
assert all(before[k][field]==after[k][field] for k in after for field in ['id','week','title','meaning','productDecision','recommendationCategory','originalRecommendation'])
assert all(before_report[k]==after_report[k] for k in before_report if k not in ['weeks','buildEvidence'])
recommendation_counts=Counter(c['productDecision'] for c in after.values())
assert recommendation_counts==Counter(c['productDecision'] for c in before.values())
assert set(recommendation_counts)=={'Use in Saqr','Test first','Later','Skip'}
assert after['01.04']['buildState']=='Not verified'
assert after['09.01']['applicability']=='Alternative' and after['09.01']['productDecision']=='Test first'
assert 'working local' in after['08.07']['action'] and 'production adoption' in after['08.07']['action']
assert 'unproven' in after['08.07']['buildStatus']['gap'] and 'labelled' in after['08.07']['worthWhen']
assert 'CPU/ONNX' in after['03.05']['action'] and 'optional' in after['03.05']['buildStatus']['gap']
assert 'one-model baseline' in after['09.01']['action'] and 'class/offline' in after['09.01']['action']
assert 'local qualification gates' in after['12.03']['buildStatus']['now'].lower()
assert 'commercial scoring' in after['12.03']['buildStatus']['now'] and 'unproven' in after['12.03']['buildStatus']['gap']
assert 'mandate' in after['12.04']['action'] and 'Buyer' in after['12.04']['action']
assert 'live supplier email unavailable' in after['13.01']['buildStatus']['gap']
assert 'Outlook send/monitor/reply' in after['13.01']['action']
assert 'With live integration' in after['13.04']['expectedBenefit']
assert 'unvalidated' in after['13.04']['buildStatus']['gap']
assert 'replays' in after['14.01']['action']
assert after_report['classPlan']['gpuCount']==2 and after_report['classPlan']['results']=='Not established'
assert 'two GPUs as part of the AI in Production class' in (ROOT/'AGENTS.md').read_text()
assert '240-run' in after['08.08']['buildStatus']['gap'] and 'unexecuted' in after['08.08']['buildStatus']['gap']
assert after['08.10']['productDecision']=='Later' and 'capstone' in after['08.10']['worthWhen']
words=lambda text:len(text.split())
tradeoff_words={k:sum(words(t) for t in value.values()) for k,value in TRADEOFFS.items()}
assert max(tradeoff_words.values())<=55
review_notes={
 '01.01':'Resumable case coordination is the product purpose; the current Partial run does not establish full five-agent completion.',
 '01.02':'External generation and local retrieval models are existing implementation; token/context knowledge does not call for a custom transformer.',
 '01.04':'Local vector caches are not LLM KV/prefix caches. Prefix support and benefit remain unverified.',
 '02.05':'Existing application workers are retained. Target ownership/recovery validation is relevant; a GPU fleet is not a prerequisite.',
 '02.07':'Join existing records now; add instrumentation for unanswered questions rather than rebuilding logs.',
 '03.05':'ONNX scorer stays in use; main-LLM compilation remains optional and untested.',
 '03.06':'Two retrieval observations are a baseline, not proof of the complete load matrix or p95/capacity.',
 '04.02':'Replica routing is conditional on separate class replicas; no such GPU configuration is established.',
 '05.02':'Serving replicas are a conditional class test; absent distributed training is not a defect to fix here.',
 '05.03':'Application stages and sourcing roles do not establish neural pipeline parallelism.',
 '06.03':'Apply knowledge of experts now; expert distribution needs an appropriate MoE model/engine, not five business agents.',
 '06.05':'Profiling is useful now; precision changes require preserved condition accuracy and a useful resource/waiting improvement.',
 '07.01':'Existing case leases stay. Buyer-load and engine limits need measurement; an unused cluster scheduler is not missing product work.',
 '07.05':'Skip means skip gang scheduling for launch. Future placement complexity is only a revisit trigger, not permission to add it.',
 '08.07':'Hybrid/TinyBERT already works locally. Test first refers to relevance/economics and production selection, not reimplementation or undoing local activation.',
 '08.09':'Keep traces and repairs; fill known visibility gaps and test failure/burst behavior before shared use.',
 '08.10':'Adapter gains remain hypothetical and later capstone work; no training or fresh-fact benefit is claimed.',
 '09.01':'Applicability is an optional comparison, consistent with Test first. The one-model baseline stays; no routing platform is adopted.',
 '09.02':'Worker routing requires separate replicas; splitting one model over two GPUs provides no replica choice.',
 '09.04':'Reviewed deploy/restore steps and approval are the current recommendation. An infrastructure agent remains optional.',
 '10.03':'Versioned local recipes exist. Use in Saqr applies to reproducible deployment, not mandatory Terraform adoption.',
 '10.04':'Test first means compare one alternative for team/host fit; do not maintain two infrastructure stacks.',
 '11.02':'Class measurements are pending, not available results. Paid costs and demand are still needed for break-even.',
 '11.05':'Existing deterministic caps are retained and extended. A separate LLM cost agent stays deferred.',
 '12.01':'Workflow, Model Service and budget controls exist; teaching personas are responsibilities, not extra sourcing agents.',
 '12.03':'Native qualification and commercial scoring code exist; current complete research review and live offer-to-decision evidence are missing.',
 '12.04':'Mandate/buyer gates exist. Routine live exchanges are unfinished; commercial commitments remain buyer decisions.',
 '13.01':'Keep existing case and quote/qualification tools. Validate the journey and connect Outlook; full live communication is not working yet.',
 '13.03':'Added the current report-repair proof; exact quotations stay separate from unreviewed interpretations and complete review is still required.',
 '13.04':'Spend/mandate and privacy controls exist; live escalation and approved outcome notices remain unvalidated.',
 '14.01':'Planned GPU tests and clearly labelled replayed supplier replies do not establish a live mailbox or completed five-agent pilot.',
}
checks=['Same concept and application/model-serving layer across the row','Build evidence separated from target behavior and unmeasured benefit','Keep existing controls; test benefit without recommending reimplementation','Class experiment conditional on hardware/model support; production adoption separate','Recommendation has matching burden and worthwhile condition','Buyer authority, live-mail limits and missing independent evidence retained']
category_notes={'Use in Saqr':'Keep/apply the existing capability or principle and address the stated gap; expected benefit is not a measured result.','Test first':'Run the bounded/conditional comparison before adoption; current implementation and missing evidence are distinguished.','Later':'No current implementation is requested; the stated workload/model/demand trigger explains when to revisit.','Skip':'Excluded from launch; any later revisit requires the explicit placement need.'}
review_records={k:dict(status='Clarified' if changes[k] else 'Aligned; no wording change',note=review_notes.get(k,category_notes[c['productDecision']]),recommendation=c['productDecision'],buildState=c['buildState'],changes=changes[k]) for k,c in after.items()}
changed=[k for k,v in changes.items() if v]
old_copy=Check();old_copy.feed((cross_previous/'index.html').read_text())
copy_changes=[dict(concept=k[0],field=k[1],before=v,after=check.fields[k]) for k,v in old_copy.fields.items() if v!=check.fields[k]]
assert len(old_copy.fields)==len(check.fields)==818
dump('cross-column-audit.json',dict(date='2026-10-21',authorization='Reconcile columns three, four and five for every concept without changing layout, decisions or Master.',weeks=14,conceptsReviewed=80,reviewCriteria=checks,clarifiedConcepts=changed,unchangedConcepts=80-len(changed),copyFieldsChanged=len(copy_changes),recommendationCategoriesUnchanged=dict(recommendation_counts),records=review_records,copyChanges=copy_changes,sourceReview='Current architecture, deployment boundary, native case/qualification/commercial/mandate/budget/sandbox code, and recorded local research/report audits inspected read-only. No fresh runtime experiment or independent quality evaluation was run.',remainingEvidence=['Independent retrieval/sourcing-quality and buyer-value evaluation','Two-GPU hardware/configuration, experiments and results','Full live mailbox/negotiation and approved final-notice path','Complete current research review/handover, target deployment and full operating costs'],preservation=dict(columnTwoAndPersonalCellsByteIdentical=True,allRecommendationCategoriesUnchanged=True,classPlanUnchanged=True,stylesheetAndControlScriptsByteIdentical=True,masterMatchesLock=True,previousViewPreserved=True),browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-21',weeks=14,concepts=80,columns=6,renderedCopyFields=818,conceptsClarified=len(changed),copyFieldsChanged=len(copy_changes),allConceptsReviewedAcrossColumnsThreeFourFive=True,recommendationCategoriesUnchanged=dict(recommendation_counts),columnTwoAndPersonalCellsByteIdentical=True,stylesheetFilterDecisionAndResizeScriptsUnchanged=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))
for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,columns=6,fields=len(expected),tradeoffAverageWords=round(sum(tradeoff_words.values())/80,1),protectedFilesUnchanged=len(protected),columnResizingPreserved=True,decisionControls=True)))

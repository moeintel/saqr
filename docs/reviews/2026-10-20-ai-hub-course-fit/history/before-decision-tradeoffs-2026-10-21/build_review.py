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
BASE_DECISIONS,BASE_STATUS=DECISIONS,STATUS
DECISIONS,STATUS=apply_copy(DECISIONS,STATUS)
assert set(DECISIONS)==set(STATUS)=={c['id'] for c in CONCEPTS}
assert all(all(v.get(k) for k in ['fit','use','verdict','action','gain','cost','build_state']) for v in DECISIONS.values())
FIT={'Direct':'Yes · directly','Provider':'Yes · through the host','Later':'Not needed now','Foundation':'Understand; not a feature','Alternative':'Optional alternative','Class':'Yes · class test'}
assert all(v['fit'] in FIT for v in DECISIONS.values())
DECISION_GROUP={'Add next':'add','Test first':'test','Candidate for class':'test','Class test':'test','Keep & finish':'keep','Keep':'keep','Later':'later','Skip for launch':'skip','Use provider':'provider','Learn only':'learn','Choose one':'decide'}
assert all(v['verdict'] in DECISION_GROUP for v in DECISIONS.values())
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
  key=c['id'];v=DECISIONS[key];live=STATUS[key];anchor='concept-'+key.replace('.','-')
  current='<div class="cell-notes"><div class="cell-intro">'+field('fit-label',FIT[v['fit']],'strong','cell-lead')+field('product-use',v['use'])+'</div>'
  current+='<p><strong>Build:</strong> '+field('build-state',v['build_state'],'span')+' · '+field('built',live['now'],'span')+'</p>'
  current+='<p><strong>Missing:</strong> '+field('gap',live['gap'],'span')+'</p></div>'
  decision='<div class="cell-notes">'+field('verdict',v['verdict'],'strong','decision-title')+field('action',v['action'])
  if v['when']:decision+='<p><strong>'+('Requires:' if v['fit']=='Class' else 'Revisit when:')+'</strong> '+field('when',v['when'],'span')+'</p>'
  decision+='</div>'
  tradeoff='<div class="cell-notes"><p><strong>Benefit:</strong> '+field('gain',v['gain'],'span')+'</p>'
  tradeoff+='<p><strong>Tradeoff:</strong> '+field('cost',v['cost'],'span')+'</p></div>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'" data-suggested-decision="'+DECISION_GROUP[v['verdict']]+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td><td class="personal-cell"></td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=v['verdict'],action=v['action'],revisitWhen=v['when'],expectedBenefit=v['gain'],costAndRisk=v['cost']))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>What should you use to build Saqr?</h1></div><p class="meta">21 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Start with each course bullet.</strong> Does it apply to Saqr? What is built? Should you keep, add, buy or defer it — and what is the tradeoff?</p><p><strong>One startup, two learning tracks.</strong> Manzoor’s production concepts guide how Saqr is served, deployed, coordinated, monitored and paid for. Your '''+link(nlp,'Applied NLP plan for Artem')+''' focuses on understanding requirements, retrieving supplier evidence and interpreting quotations. They meet in the same product: useful language capabilities that operate reliably.</p><p><strong>How to read columns 3–5:</strong> applicability and current state → product decision → expected gain versus cost/risk. “Through the host” means use the concept without building the engine yourself. “Not needed now” includes a reason or revisit trigger. Built locally does not mean customer-proven. Gains are expected benefits to test, not reported results.</p><p class="build-summary"><strong>Class plan:</strong> You and Manzoor plan to test Saqr on <strong>two GPUs</strong>. Hardware/configuration and results are pending. Specific techniques below are candidates; production hosting remains undecided.</p><p class="build-summary"><strong>Current build:</strong> hybrid vectors/TinyBERT and real IFM calls work locally; bounded evidence correction and newer report repairs exist. Research still produces a Partial package. Live supplier email, complete five-agent operation, independent quality benefit and target operations remain unfinished. Master and product are unchanged.</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''<button id="reset-column-widths" type="button" title="Restore the original column widths" hidden>Reset widths</button></nav>
<div id="decision-toolbar" class="decision-toolbar" hidden><p class="filter-guide">Filter the advice in <strong>column 4</strong>; record and filter your choices in <strong>column 6</strong>. Tick multiple categories in either header; combine both filters to compare.</p><output id="decision-summary" role="status" aria-live="polite"></output><p id="decision-storage-note"></p></div>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · Course concept<br><span>Original weekly bullets</span></th><th scope="col">3 · Applies? Built?<br><span>Product use · State · Gap</span></th><th scope="col">4 · Worth using in Saqr?<br><details id="recommendation-filter" class="header-filter" hidden><summary aria-label="Filter recommendations in column 4">All recommendations</summary></details></th><th scope="col">5 · The tradeoff<br><span>Expected gain · Cost / risk</span></th><th scope="col">6 · My decision<br><details id="personal-filter" class="header-filter" hidden><summary aria-label="Filter my decisions in column 6">All my decisions</summary></details></th></tr></thead>'''+''.join(rows)+'''</table><p id="decision-empty" class="decision-empty" hidden>No concepts match this decision.<button id="show-all-decisions" type="button">Show all</button></p>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Run the planned two-GPU class test; choose production infrastructure from measured results and customer needs.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. The two-GPU test is confirmed by you; exact hardware, model and comparisons still need agreement with Manzoor. His brief does not mandate every lecture tool. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. Column 2 wording, order, bullets and meanings are preserved. The full Week 14 lesson remains locked; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. GPU rows reflect your planned two-GPU class test. Specific techniques are recommendations to discuss, not a confirmed protocol. Other conditional techniques retain workload/ownership triggers. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and recorded trials. Newer work supersedes the previous map’s repair checkpoint: one real saved-source K2 correction passed in 23.6 seconds; report coverage, complete question drafts, collection display and evidence/interpretation separation were subsequently repaired offline. The result remains Partial with no complete current handover. Exact evidence does not certify a model interpretation. Earlier public observations and offline audits remain dated evidence, not independent quality results. The current guide links the underlying work.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>Column 4 contains the unchanged advice and a header filter for its suggested category. Column 6 records your own decision and has a separate header filter. Not selected clears a personal choice. Tick more than one category in a header to combine them, such as Add + Test. The two headers apply together: a row must match both. Show all clears that header; no checked categories means no restriction. Counts show totals across the complete table. Choices and both header filters are remembered in this browser when you refresh or reopen this page. They change this review only. Show all and week links also save the cleared filter selection. The six-column view reuses your previous five-column width proportions while reserving room for the new column; the original saved widths remain preserved.</p><p>'''+link('filter-persistence-audit.json','Saved filter and preference checks')+' · '+link('history/before-persistent-filters-2026-10-21/index.html','Before saving filters')+' · '+link('multiselect-audit.json','Multi-select filter and preservation checks')+' · '+link('history/before-multiselect-filters-2026-10-21/index.html','Before multi-select filters')+' · '+link('decision-controls-audit.json','Decision controls and preservation checks')+' · '+link('history/before-decision-controls-2026-10-21/index.html','Before decision controls')+' · '+link('concise-copy-audit.json','Short-copy comparison and meaning checks')+' · '+link('column-resize-audit.json','Previous five-column resize checks')+' · '+link('cell-presentation-audit.json','Cell layout and wording preservation')+' · '+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-concise-copy-2026-10-21/index.html','Before shortening the cells')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="column-resize.js?v='+sha(OUT/'column-resize.js')[:12]+'" defer></script><script src="decision-controls.js?v='+sha(OUT/'decision-controls.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',purpose='Learn course concepts to make startup product/engineering decisions',format='Concise columns 3–5; original fourteen-week concept map and resizable columns',activeMaster=prior['activeMaster'],classPlan=dict(status='Planned; user confirmed 21 October 2026',participants=['Moe','Professor Manzoor'],gpuCount=2,configuration='Unspecified',results='Not established',techniqueChoices='Candidates, not an agreed protocol',productionHosting='Separate decision',source='AGENTS.md'),weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-21',authorization='Save both header filter selections across refresh/reopen while keeping saved decisions, resizable columns and Master unchanged.',change='Read and save both multi-select sets under the new browser-local saqr.course-fit.filters.v1 key. Restore allowed values on load; persist explicit clears. Preserve the existing decision and width keys and data.',affected=['index.html','decision-controls.js','build_review.py','scope.json','verification.json','decision-controls-audit.json','multiselect-audit.json','filter-persistence-audit.json','filter-persistence-baseline.json','preview.png'],preserved=['All eighty concepts, copy fields, recommendations, tradeoffs and weekly layout','Existing personal decisions and their browser storage key/schema/read/write code','Stylesheet, column-resize JavaScript and both width storage keys/data','Structured review.json, copy sources and previous copy/resize audits','Master, lock, reader, course text, AGENTS.md, product and other-chat work'],previousView='history/before-persistent-filters-2026-10-21/index.html',exclusions=['Changing any saved personal decision or column width','Changing proposal, course text, product behavior or roadmap','Remote storage, new live operations, results, exports or publishing']))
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
 data={'fit-label':FIT[v['fit']],'product-use':v['use'],'build-state':v['build_state'],'built':STATUS[key]['now'],'gap':STATUS[key]['gap'],'verdict':v['verdict'],'action':v['action'],'gain':v['gain'],'cost':v['cost']}
 if v['when']:data['when']=v['when']
 expected.update({(key,k):text for k,text in data.items()})
assert check.fields==expected
assert 'What to show Manzoor' not in html and '<strong>Show now:</strong>' not in html
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
old_rows=extract((previous/'index.html').read_text());new_rows=extract(html)
assert list(old_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
assert all(cell(old_rows[k],'course-cell')==cell(new_rows[k],'course-cell') for k in old_rows)
assert sha(OUT/'cell-presentation-audit.json')==manifest['cell-presentation-audit.json']
assert (OUT/'review.css').read_bytes().startswith((interaction_previous/'review.css').read_bytes())
assert 'saqr.course-fit.column-widths.v1' in (OUT/'column-resize.js').read_text()
assert all(x not in html for x in ['cell-badge','state-badge','tradeoff-symbol','cell-label','cell-section'])
for name in ['startup_decisions.py','current_build_status.py','concept_reconciliation.py','live-source-inventory.json','startup-decision-audit.json']:
 assert sha(OUT/name)==manifest[name],name
assert read(OUT/'review.json')['classPlan']['gpuCount']==2
assert 'Course context confirmed by the user' in (ROOT/'AGENTS.md').read_text()
assert 'two GPUs as part of the AI in Production class' in (ROOT/'AGENTS.md').read_text()
base=read(OUT/'filter-persistence-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
assert sha(OUT/'column-resize-audit.json')==manifest['column-resize-audit.json']
words=lambda text:len(text.split())
def count_words(d,s):
 return sum(sum(words(v[k]) for k in ['use','action','gain','cost','when'])+words(s[i]['now'])+words(s[i]['gap']) for i,v in d.items())
before_words=count_words(BASE_DECISIONS,BASE_STATUS);after_words=count_words(DECISIONS,STATUS)
assert after_words<before_words
assert '240-run' in STATUS['08.08']['gap'] and 'unexecuted' in STATUS['08.08']['gap']
assert DECISIONS['08.10']['verdict']=='Later'
assert 'Partial' in STATUS['08.07']['gap'] and 'unproven' in STATUS['08.07']['gap']
assert 'live supplier email unavailable' in STATUS['13.01']['gap']
assert 'two-GPU' in DECISIONS['01.05']['action'] or 'Manzoor' in DECISIONS['01.05']['action']
assert 'if' in DECISIONS['06.02']['action']
assert 'buyer' in DECISIONS['12.04']['action'] and 'mandate' in DECISIONS['12.04']['action']
assert all(STATUS[k]['sources']==BASE_STATUS[k]['sources'] for k in STATUS)
old=Check();old.feed((interaction_previous/'index.html').read_text())
assert old.fields==check.fields
interaction_rows=extract((interaction_previous/'index.html').read_text())
assert all(cell(interaction_rows[k],kind)==cell(new_rows[k],kind) for k in interaction_rows for kind in ['course-cell','current-cell','show-cell'])
assert sha(OUT/'review.json')==interaction_manifest['review.json']
for name in ['concise_copy.py','concise-copy-audit.json','column-resize-audit.json','startup_decisions.py','current_build_status.py','concept_reconciliation.py','live-source-inventory.json','startup-decision-audit.json','cell-presentation-audit.json']:
 assert sha(OUT/name)==interaction_manifest[name],name
assert html.count('data-suggested-decision=')==80
assert html.count('<td class="personal-cell">')==80
assert html.count('<col class=')==6 and html.count('class="header-filter"')==2
old_filter_code=(filter_previous/'decision-controls.js').read_text()
new_filter_code=(OUT/'decision-controls.js').read_text()
storage_part=lambda text:(text[text.index("  const storageKey ="):text.index("  function showStorageState()")],text[text.index("  function save()") : text.index("  const option =")])
assert storage_part(old_filter_code)==storage_part(new_filter_code)
assert sha(OUT/'column-resize.js')==filter_manifest['column-resize.js']
assert sha(OUT/'column-resize.js')==persistence_manifest['column-resize.js']
assert sha(OUT/'review.css')==persistence_manifest['review.css']
assert sha(OUT/'review.json')==persistence_manifest['review.json']
assert 'saqr.course-fit.filters.v1' in new_filter_code
assert sha(OUT/'review.json')==filter_manifest['review.json']
assert (OUT/'review.css').read_bytes().startswith((filter_previous/'review.css').read_bytes())
filter_old=Check();filter_old.feed((filter_previous/'index.html').read_text())
assert filter_old.fields==check.fields
assert 'saqr.course-fit.decisions.v1' in (OUT/'decision-controls.js').read_text()
assert 'saqr.course-fit.column-widths.v1' not in (OUT/'decision-controls.js').read_text()
dump('decision-controls-audit.json',dict(date='2026-10-21',authorization='User requested saved multi-select filters across refresh and reopening, preserving decisions, widths and Master.',weeks=14,concepts=80,categories=['Add','Test','Keep','Later','Skip','Use provider','Learn only','Undecided'],suggestedCounts=dict(Counter(DECISION_GROUP[v['verdict']] for v in DECISIONS.values())),semantics=dict(default='No personal selection; original exact advice remains visible.',override='Personal choice changes only column six and its filter; Not selected clears it.',storage='Browser-local only, saqr.course-fit.decisions.v1; independent from saved column widths.',filter='Multiple checked categories combine with OR within each header; the two headers combine with AND. An empty selection means All. Counts reflect the whole table; reload restores saved header filters.',weeks='Move existing week heading to first matching subrow and hide empty weeks; week navigation clears the filter.'),renderedCopyFieldsUnchanged=len(expected),columnsTwoThreeFiveUnchanged=True,structuredMapUnchanged=True,columnResizingPreserved=True,originalWidthStoragePreserved=True,sixColumnWidthKey='saqr.course-fit.column-widths.v2',previousViewPreserved=True,masterUnchanged=True,browserCheck='Pending'))
dump('multiselect-audit.json',dict(date='2026-10-21',authorization='Multi-select header filters; preserve saved choices, resizable columns and Master.',before='One category per header.',after='Checkbox menus in headers four and six. Add + Test shows either category; the headers still intersect.',semantics=dict(withinHeader='OR',betweenHeaders='AND',emptySelection='All',reset='Show all in either menu; week links and the empty-result button clear both filters.',persistence='Both filter sets are stored independently in saqr.course-fit.filters.v1 and restored on refresh/reopen. Existing decisions and width preferences are unchanged.'),copyFieldsUnchanged=len(expected),weeks=14,concepts=80,columns=6,resizeScriptUnchanged=True,structuredReviewUnchanged=True,masterMatchesLock=True,browserCheck='Pending'))
dump('filter-persistence-audit.json',dict(date='2026-10-21',authorization='Save header filter selections across refresh/reopen; keep decisions, resizing and Master unchanged.',before='Header multi-selects were reset by page load.',after='Restore both checked sets from a separate local key. User changes and explicit clears save only that key.',storage=dict(key='saqr.course-fit.filters.v1',shape=dict(recommendations='Allowed category array',personal='Allowed category array including unset'),read='Ignore malformed JSON, wrong shapes and unknown values. No stored filter means All.',write='Only checkbox changes, menu Show all, global Show all and week navigation. Initialization does not rewrite any preference.',errors='Continue filtering for the current visit and report unavailable filter storage visibly.'),savedDecisionsReadWriteCodeUnchanged=True,resizeScriptAndStylesheetUnchanged=True,structuredReviewUnchanged=True,copyFieldsUnchanged=len(expected),masterMatchesLock=True,previousViewPreserved=True,browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-21',weekGroups=14,conceptSubrows=80,columns=6,directMappings=240,columnTwoWordingOrderMeaningAndBulletsUnchanged=True,columnTwoBullets=80,allRenderedCopyFieldsUnchanged=len(expected),multiSelectHeaderFilters=True,headerFilterSelectionsPersisted=True,filterStorageKeyIndependent=True,stylesheetUnchanged=True,anySelectedCategoryWithinHeader=True,bothHeadersMustMatch=True,personalChoiceStorageCodeUnchanged=True,resizeScriptUnchanged=True,columnsThreeAndFiveUnchanged=True,originalRecommendationsUnchanged=True,structuredMapUnchanged=True,personalDecisionsDoNotApproveImplementation=True,separateLocalStorageKey=True,columnResizingPreserved=True,originalFiveColumnWidthDataPreserved=True,userResizableColumnWidths=True,existingStylesheetPreservedAsPrefix=True,allSourcesExist=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))
for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,columns=6,fields=len(expected),wordReductionPercent=round((before_words-after_words)/before_words*100,1),protectedFilesUnchanged=len(protected),columnResizingPreserved=True,decisionControls=True)))

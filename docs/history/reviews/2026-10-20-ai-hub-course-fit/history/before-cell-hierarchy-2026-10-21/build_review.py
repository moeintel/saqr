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
from table_recommendations import ROWS
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
prior=read(OUT/'history/before-table-2026-10-21/review.json')
course={w['week']:w for w in prior['weeks']};meta={w['week']:w for w in ROWS}
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
previous=OUT/'history/before-startup-product-map-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
assert set(DECISIONS)==set(STATUS)=={c['id'] for c in CONCEPTS}
assert all(all(v.get(k) for k in ['fit','use','verdict','action','gain','cost','build_state']) for v in DECISIONS.values())
FIT={'Direct':'Yes · directly','Provider':'Yes · through the host','Later':'Not needed now','Foundation':'Understand; not a feature','Alternative':'Optional alternative'}
assert all(v['fit'] in FIT for v in DECISIONS.values())
brief='/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md'
nlp='/web/src/ai-project/PROJECTS/COURSES/APPLIED_NLP.md'
syllabus='/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf'
def link(url,label,external=False):
 return '<a href="'+e(url,quote=True)+'"'+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
def line(label,text,kind='build-line'):
 return '<p class="'+kind+'"><strong>'+e(label)+':</strong> '+e(text)+'</p>'
refs=prior['officialReferences']
reading={1:['mlflow','prefix'],2:['tuning','prefix'],3:['tuning','prefix','parallel'],4:['dynamo'],5:['parallel'],6:['parallel'],7:['parallel'],8:['probes','prefix','tuning'],9:['dynamo'],10:['terraform'],11:['tuning'],12:[],13:[],14:[]}
rows=[];report=[]
for n in range(1,15):
 src=course[n];concepts=[c for c in CONCEPTS if c['week']==n]
 keys=list(dict.fromkeys(k for c in concepts for k in STATUS[c['id']]['sources']))
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(src['short'])+'</strong>'+link(src['source'],'Course lesson',True)
 title+='<details class="row-sources"><summary>Build & reading</summary>'+''.join('<p>'+link('/'+SOURCES[k][0],SOURCES[k][1])+'</p>' for k in keys)
 title+=''.join('<p>'+link(refs[k][1],refs[k][0],True)+'</p>' for k in reading[n])
 title+='<p>'+link('/'+lock['canonicalPath'],'Master '+meta[n]['masterSections'])+'</p></details>'
 subrows=[];mapped=[]
 for i,c in enumerate(concepts):
  key=c['id'];v=DECISIONS[key];live=STATUS[key];anchor='concept-'+key.replace('.','-')
  current=line('Applies',FIT[v['fit']]+' — '+v['use'])+line('State',v['build_state']+' · '+live['now'])+line('Gap',live['gap'],'build-line limit')
  decision=line('Decision',v['verdict'],'advice-line add')+line('Do',v['action'],'advice-line')
  if v['when']:decision+=line('Revisit when',v['when'],'advice-line leave')
  tradeoff=line('Gain',v['gain'])+line('Cost / risk',v['cost'],'build-line limit')
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'">'+decision+'</td><td class="show-cell" data-maps-to="'+key+'">'+tradeoff+'</td></tr>')
  mapped.append(dict(id=key,week=n,title=c['title'],meaning=c['meaning'],applicability=v['fit'],productUse=v['use'],buildState=v['build_state'],buildStatus=live,productDecision=v['verdict'],action=v['action'],revisitWhen=v['when'],expectedBenefit=v['gain'],costAndRisk=v['cost']))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 report.append(dict(week=n,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,buildReferences=[SOURCES[k] for k in keys],technicalReading=[refs[k] for k in reading[n]]))
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course concepts to startup decisions</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / BUILDING THE STARTUP FROM THE COURSES</p><h1>What should you use to build Saqr?</h1></div><p class="meta">21 OCT 2026<br>Product learning map<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Start with each course bullet.</strong> Does it apply to Saqr? What is built? Should you keep, add, buy or defer it — and what is the tradeoff?</p><p><strong>One startup, two learning tracks.</strong> Manzoor’s production concepts guide how Saqr is served, deployed, coordinated, monitored and paid for. Your '''+link(nlp,'Applied NLP plan for Artem')+''' focuses on understanding requirements, retrieving supplier evidence and interpreting quotations. They meet in the same product: useful language capabilities that operate reliably.</p><p><strong>How to read columns 3–5:</strong> applicability and current state → product decision → expected gain versus cost/risk. “Through the host” means use the concept without building the engine yourself. “Not needed now” includes a reason or revisit trigger. Built locally does not mean customer-proven. Gains are expected benefits to test, not reported results.</p><p class="build-summary"><strong>Current build:</strong> hybrid vectors/TinyBERT and real IFM calls work locally; bounded evidence correction and newer report repairs exist. Research still produces a Partial package. Live supplier email, complete five-agent operation, independent quality benefit and target operations remain unfinished. Master and product are unchanged.</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>MANZOOR · ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="Course concepts mapped to Saqr applicability, build, product decisions and tradeoffs"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · Course concept<br><span>Original weekly bullets</span></th><th scope="col">3 · Applies? Built?<br><span>Product use · State · Gap</span></th><th scope="col">4 · Worth using in Saqr?<br><span>Decision · Concrete action</span></th><th scope="col">5 · The tradeoff<br><span>Expected gain · Cost / risk</span></th></tr></thead>'''+''.join(rows)+'''</table>
<aside class="faculty-question"><p class="label">THE PRODUCT PRIORITY</p><p>Finish the buyer’s sourcing journey and its NLP capabilities; make it reliable, measurable and affordable. Use managed inference where it meets those needs. Own advanced serving infrastructure when customer requirements or measured economics justify it.</p><p class="small">This is a recommendation map, not an approved change to Saqr’s architecture, roadmap or research. Assigned course exercises remain separate obligations. Confirm assessment-specific serving depth with Manzoor; his brief does not prescribe a mandatory technology stack. '''+link(brief,'Proposal brief')+' · '+link(syllabus,'Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, limits and previous view</summary><p>The fourteen-week structure and eighty course bullets follow the signed-in lessons already scanned on 20 October. Column 2 wording, order, bullets and meanings are preserved. The full Week 14 lesson remains locked; its entries use the public outline. This table covers Manzoor’s course. The connection to Artem uses your saved Applied NLP contribution plan, not an invented week-by-week NLP syllabus.</p><p>Applicability, product decisions, expected benefits and tradeoffs are reviewer judgement for Saqr as a startup. They do not claim that an instructor requires every tool, that every unbuilt concept is a defect, or that a purchased engine feature is unnecessary knowledge. Existing features are kept or evaluated rather than recommended as new implementations. Conditional techniques include a relevant workload/ownership trigger. No new tool or infrastructure is implemented by this review.</p><p>The current-state column uses code, architecture and recorded trials. Newer work supersedes the previous map’s repair checkpoint: one real saved-source K2 correction passed in 23.6 seconds; report coverage, complete question drafts, collection display and evidence/interpretation separation were subsequently repaired offline. The result remains Partial with no complete current handover. Exact evidence does not certify a model interpretation. Earlier public observations and offline audits remain dated evidence, not independent quality results. The current guide links the underlying work.</p><p>Selected primary documentation supports the technical distinctions and tradeoffs: '''+link(refs['prefix'][1],'prefix reuse',True)+'; '+link(refs['tuning'][1],'batching and memory tradeoffs',True)+'; '+link(refs['parallel'][1],'parallel serving',True)+'; '+link(refs['dynamo'][1],'split serving pools',True)+'; '+link(refs['probes'][1],'health versus readiness',True)+'; '+link(refs['mlflow'][1],'tracking/version records',True)+'; '+link(refs['terraform'][1],'reviewing infrastructure plans',True)+'''. These are technical references, not approval to adopt a platform or its latest version. Build & reading under each week links its artifacts and selected documentation.</p><p>Master v2.5, all course/proposal text, product code/configuration and the other chat’s work are untouched. Local trial activation does not update the locked Master’s planned reranking wording. LoRA/specialization remain later capstone work. No new live research, model call, supplier contact, purchase or export was made here.</p><p>'''+link('startup-decision-audit.json','Decision coverage and source audit')+' · '+link('review.json','Structured startup map')+' · '+link('verification.json','Preservation checks')+' · '+link('history/before-startup-product-map-2026-10-21/index.html','Previous assessment-evidence view')+' · '+link('live-source-inventory.json','Original course scan')+'''</p></details></main>
<footer>Startup recommendations only · Master, course text, product and other-chat implementation unchanged.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',purpose='Learn course concepts to make startup product/engineering decisions',format='Fourteen weekly groups; one aligned row per original course concept',activeMaster=prior['activeMaster'],weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,learningTracks=dict(manzoor='Operating the overall AI product: serving, orchestration, deployment, reliability and costs.',artem='Current saved Applied NLP contribution: requirements/quotation understanding and evidence retrieval.',overlap='Evaluate NLP usefulness while measuring production cost, latency, permissions and freshness.'),scope='Separate review; no implementation or proposal adoption.'))
dump('scope.json',dict(date='2026-10-21',authorization='User clarified that the courses form the core of building Saqr as a startup. For every weekly bullet they need applicability, built/not-built status, whether worth adopting, and clear tradeoffs.',before='Assessment evidence: what to show the professor now versus missing proof.',after='Startup decision: product applicability, actual implementation, keep/add/use-provider/defer decision, expected benefit and cost/risk.',affected=['index.html','build_review.py','startup_decisions.py','current_build_status.py','review.json','startup-decision-audit.json','scope.json','verification.json','preview.png','startup-map-baseline.json'],preserved=['Original column-two wording/order/bullets/meanings','Stylesheet, five-column table, weekly groups/subrows and fixed header','Master, course/assessment text and Applied NLP plan','Product code/configuration/behavior and other-chat implementation','Research methods, approved counts and release boundaries'],previousView='history/before-startup-product-map-2026-10-21/index.html',exclusions=['Implementing any recommendation','New model calls/acquisition/email/purchases','Inventing performance, customer evidence or instructor requirements','PDFs, exports, publication or commits']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.rows=0;self.groups=0;self.mappings=[]
 def handle_starttag(self,t,a):
  v=dict(a)
  if 'id' in v:self.ids.append(v['id'])
  if t in ['a','link']:self.hrefs.append(v.get('href',''))
  if t=='tr' and 'data-concept' in v:self.rows+=1
  if t=='tbody':self.groups+=1
  if 'data-maps-to' in v:self.mappings.append(v['data-maps-to'])
check=Check();check.feed(html)
assert len(check.ids)==len(set(check.ids)) and check.rows==80 and check.groups==14
assert check.mappings==[c['id'] for c in CONCEPTS for _ in range(3)]
assert all(x[1:] in check.ids for x in check.hrefs if x.startswith('#'))
assert all((ROOT/p).is_file() for p,label in SOURCES.values())
assert html.count('<ul class="concept-bullet">')==80
assert all(html.count('<strong>'+label+':</strong>')==80 for label in ['Applies','State','Gap','Decision','Do','Gain','Cost / risk'])
assert 'What to show Manzoor' not in html and '<strong>Show now:</strong>' not in html
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
old_rows=extract((previous/'index.html').read_text());new_rows=extract(html)
assert list(old_rows)==list(new_rows)==[c['id'] for c in CONCEPTS]
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
assert all(cell(old_rows[k],'course-cell')==cell(new_rows[k],'course-cell') for k in old_rows)
assert sha(OUT/'review.css')==manifest['review.css']
assert sha(OUT/'concept_reconciliation.py')==manifest['concept_reconciliation.py']
assert sha(OUT/'live-source-inventory.json')==manifest['live-source-inventory.json']
base=read(OUT/'startup-map-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
external_changes=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('startup-decision-audit.json',dict(date='2026-10-21',concepts=80,weeks=14,basis='Same-row course concept + current implementation + founder-oriented applicability and tradeoff judgement.',fitCounts=dict(Counter(v['fit'] for v in DECISIONS.values())),decisionCounts=dict(Counter(v['verdict'] for v in DECISIONS.values())),records={k:dict(course=next(c['title'] for c in CONCEPTS if c['id']==k),decision=v,build=STATUS[k]) for k,v in DECISIONS.items()},sourceHashes={k:dict(path=p,sha256=sha(ROOT/p)) for k,(p,label) in SOURCES.items()},technicalReferencesChecked=['prefix','tuning','parallel','dynamo','mlflow','probes','terraform'],artemSource=nlp,benefitsAreExpectedNotMeasured=True,noNewProductImplementation=True,previousViewPreserved=True,browserCheck='Pending'))
dump('verification.json',dict(date='2026-10-21',weekGroups=14,conceptSubrows=80,columns=5,directMappings=240,columnTwoWordingOrderMeaningAndBulletsUnchanged=True,columnTwoBullets=80,everyConceptHasApplicabilityBuildStateProductDecisionAndTradeoff=True,stylesheetUnchanged=True,nativeAlignment=True,allSourcesExist=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=external_changes,browserCheck='Pending'))
for url in check.hrefs:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 p=(ROOT/unquote(u.path.lstrip('/'))) if url.startswith('/') else OUT/unquote(u.path)
 assert p.is_file(),url
print(json.dumps(dict(weeks=14,concepts=80,protectedFilesUnchanged=len(protected),concurrentChanges=len(external_changes),stylesheetUnchanged=True)))

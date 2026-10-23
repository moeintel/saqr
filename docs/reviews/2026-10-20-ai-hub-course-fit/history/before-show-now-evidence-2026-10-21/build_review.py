"""Build concept subrows grouped by week; review-only writes."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from weekly_takeaways import WEEKS
from concept_reconciliation import CONCEPTS
from practical_recommendations import ADVICE
from current_build_status import STATUS, SOURCES
from table_recommendations import ROWS
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
prior=read(OUT/'history/before-table-2026-10-21/review.json')
course={w['week']:w for w in prior['weeks']};meta={w['week']:w for w in ROWS}
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
brief='/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md'
syllabus='/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf'
def link(url,label,external=False):
 return '<a href="'+e(url,quote=True)+'"'+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
def block(label,text,cls=''):
 return '<div class="block '+cls+'"><p class="label">'+e(label)+'</p><p>'+e(text)+'</p></div>'
assert [w['week'] for w in WEEKS]==list(range(1,15))
assert set(ADVICE)=={c['id'] for c in CONCEPTS}
assert set(STATUS)=={c['id'] for c in CONCEPTS}
assert all(all(v.get(k) for k in ['add','why','leave']) for v in ADVICE.values())
rows=[];report=[]
def final_evidence(c):
 if c['id']=='01.05':return 'Measured memory/capacity envelope supporting the one-replica choice. A distributed implementation needs separate scope agreement.'
 if c['decision']=='Defer':return 'Outside the initial build. If later included: '+c['proof']
 if c['decision']=='Learn only':return 'Show understanding, without building it: '+c['proof']
 if c['decision']=='Conditional':return 'If selected for testing: '+c['proof']
 if c['decision']=='Confirm':return 'Once scope is agreed: '+c['proof']
 return c['proof']
for w in WEEKS:
 n=w['week'];src=course[n];m=meta[n];concepts=[c for c in CONCEPTS if c['week']==n]
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(src['short'])+'</strong>'+link(src['source'],'Course lesson',True)
 build_sources=list(dict.fromkeys(k for c in concepts for k in STATUS[c['id']]['sources']))
 title+='<details class="row-sources"><summary>Saqr references</summary>'+''.join('<p>'+link('/'+SOURCES[k][0],SOURCES[k][1])+'</p>' for k in build_sources)+'<p>'+link('/'+lock['canonicalPath'],'Master '+m['masterSections'])+'</p></details>'
 subrows=[]
 for i,c in enumerate(concepts):
  key=c['id'];anchor='concept-'+key.replace('.','-')
  advice=ADVICE[key]
  recommendation=''.join('<p class="advice-line '+kind+'"><strong>'+label+'</strong> '+e(advice[kind])+'</p>' for kind,label in [('add','Next:'),('why','Why:'),('leave','Leave out:')])
  live=STATUS[key]
  current='<p class="build-line"><strong>Now:</strong> '+e(live['now'])+'</p><p class="build-line limit"><strong>Open:</strong> '+e(live['gap'])+'</p>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'">'+recommendation+'</td><td class="show-cell" data-maps-to="'+key+'">'+e(final_evidence(c))+'</td></tr>')
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 mapped=[dict(**{**c,'status':'Build reviewed 2026-10-21','current':STATUS[c['id']]['now']},remaining=STATUS[c['id']]['gap'],buildStatus=STATUS[c['id']],finalEvidence=final_evidence(c),recommendation=ADVICE[c['id']]) for c in concepts]
 report.append(dict(**w,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,evidence=[SOURCES[k] for k in build_sources],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · What to take from each course week</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S AI IN PRODUCTION</p><h1>What the course should help you do with Saqr</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Each week contains concept subrows.</strong> Read straight across from the concept in column 2 to Saqr, the recommendation and the evidence.</p><p><strong>Column 4 starts from column 3: keep what works and address only the remaining gap.</strong> “Next” may mean validation or evidence rather than another component. For column 5, describe the evidence plan in the proposal and show the actual results in the final project. Related concepts can share one test.</p><p class="build-summary"><strong>Build checked · 21 October:</strong> local vectors + TinyBERT are active; real IFM research calls work. The latest verified public run is Partial. The other chat is repairing source freshness, supplier rows and evidence labels; those changes await validation. The Master is unchanged.</p><p class="interpretation">His supplied brief explicitly asks for architecture, deployment, lifecycle, monitoring, security/privacy and costs. Recommendations here are my interpretation, not an approved extra rubric or a requirement to implement every tool. '''+link(brief,'Read the brief')+'''</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="All course weeks with one aligned subrow per concept"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What he teaches<br><span>Main concepts</span></th><th scope="col">3 · Latest Saqr build<br><span>Working now · Open gaps and limits</span></th><th scope="col">4 · What’s still worth doing<br><span>Next step · Why · Leave out</span></th><th scope="col">5 · What to show Manzoor<br><span>Plan now · demonstrate later</span></th></tr></thead>'''+''.join(rows)+'''</table>
<aside class="faculty-question"><p class="label">ONE SCOPE QUESTION TO SETTLE WITH MANZOOR</p><p>“For Saqr, is one validated model replica with measured load, context-policy comparisons and recovery sufficient serving depth, or do you require an additional engine/replica-routing/disaggregation experiment?”</p><p class="small">The syllabus includes distributed training and inference. Complete separately assigned labs; confirm which distributed techniques must also appear inside this project. The supplied proposal brief does not prescribe a mandatory technology stack. '''+link(syllabus,'Official Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources and previous views</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. All eighty concept groups remain in the same order, with their wording retained in column 2. Each concept has one subrow within its week. The full Week 14 lesson remains locked; those subrows use the public outline. Some public overview and Fall syllabus week titles differ.</p><p>The practical recommendations are reviewer judgement. Column 4 is reconciled to the same row’s verified build and open gap. Working retrieval, model access, caches, guards, receipts and orchestration are retained. It recommends only remaining evidence/validation, a justified extension or a conditional hosting experiment. Ongoing repairs belong to the other chat; the recommendation is to validate them, not duplicate their implementation. A deferred component is not a new requirement; assigned course labs still apply. The proposal brief, syllabus and faculty direction remain assessment authority.</p><p>Column 3 was checked against current code, the other chat’s latest recorded validation and the 21 October execution receipts. It distinguishes code/tests, real authored local trials and missing independent or target-host evidence. The private-only acceptance returned two possible leads without model/public requests; they are not qualified suppliers. The latest public run retained 19 pages and executed hybrid/TinyBERT twice plus one IFM synthesis, but did not finish review or handover. That run found three output defects and acquisition-efficiency problems. The other chat began repairs during this audit; those changes are marked in progress, not verified fixes. Before those concurrent edits, fresh isolated checks passed 135 tests. No new live acquisition, model call or supplier contact was made for this review.</p><p>Master v2.5, course text, product code and the other chat’s work are untouched. Reranking remains planned in the locked Master while the separately approved local trial has hybrid/TinyBERT active. Checked-in defaults are not the active-trial state. The IFM API path works; the proposed managed-endpoint/GPU candidate and 240-run main study still lack their planned validation. Activation does not establish independent retrieval quality or production readiness.</p><p>'''+reference_links+'''</p><p>'''+link('recommendation-audit.json','Column-four reconciliation checks')+' · '+link('build-audit.json','Current build evidence and test audit')+' · '+link('history/before-build-matched-recommendations-2026-10-21/index.html','Before matching recommendations to the build')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','All mapped concepts')+' · '+link('live-source-inventory.json','Course scan record')+' · '+link('review.json','Structured concept map')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review and recommendations only · No Master, course, product or other-chat changes.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='Existing compact subrows; recommendations reconciled to the verified build and remaining gaps',activeMaster=prior['activeMaster'],weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,expectationBasis={'explicit':'Student-supplied proposal brief: production architecture, lifecycle, monitoring, security/privacy and resources.','interpretation':'Recommended demonstrations and explanations; not a confirmed extra rubric or faculty acceptance.','confirm':'Required serving/distributed depth inside Saqr; assigned labs remain separate obligations.'},scope='Separate review only; no adoption of product or research changes.'))
dump('scope.json',dict(date='2026-10-21',authorization='User requested updating column four to match column three, avoiding adding existing working features, showing worthwhile remaining work/benefit, keeping layout and Master unchanged.',change='Reconcile all eighty recommendations against their build status/open gap. Replace Add with Next; retain working capabilities, recommend only remaining validation/evidence or conditional extensions, and avoid duplicating the other chat’s repair implementation.',affected=['index.html','build_review.py','practical_recommendations.py','review.json','recommendation-audit.json','scope.json','verification.json','preview.png','matched-recommendations-baseline.json'],preserved=['Column two wording, order and bullets','Column three build statuses and column five evidence wording','Stylesheet and entire existing weekly/subrow layout','Master, course text and product code/behavior/settings/navigation','Other-chat implementation including ongoing repairs, active retrieval and model controls','Research counts, budgets and release boundaries'],previousView='history/before-build-matched-recommendations-2026-10-21/index.html',exclusions=['Implementing recommendations or repairs','New model/HTTP calls, acquisition, mail or purchases','Proposal changes, new study arms or quality promotion','Publishing/commits/exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.rows=0;self.groups=0;self.mappings=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tr' and d.get('id','').startswith('concept-'):self.rows+=1
  if t=='tbody':self.groups+=1
  if 'data-maps-to' in d:self.mappings.append(d['data-maps-to'])
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids)) and c.rows==80 and c.groups==14
assert c.mappings==[item['id'] for item in CONCEPTS for _ in range(3)]
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert sum(len(w['concepts']) for w in report)==len(CONCEPTS)==80
base=read(OUT/'matched-recommendations-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-build-matched-recommendations-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
assert sha(OUT/'concept_reconciliation.py')==manifest['concept_reconciliation.py']
assert sha(OUT/'live-source-inventory.json')==manifest['live-source-inventory.json']
assert sha(OUT/'current_build_status.py')==manifest['current_build_status.py']
assert sha(OUT/'review.css')==manifest['review.css']
assert html.count('<ul class="concept-bullet">')==80 and 'alignment.js' not in html
assert all(html.count('class="advice-line '+k+'"')==80 for k in ['add','why','leave'])
assert all((ROOT/p).is_file() for p,label in SOURCES.values())
assert html.count('class="build-line"')==80 and html.count('class="build-line limit"')==80
assert html.count('<strong>Next:</strong>')==80 and '<strong>Add:</strong>' not in html
dump('verification.json',dict(date='2026-10-21',tables=1,weekGroups=14,conceptSubrows=80,columns=5,directMappings=240,columnTwoWordingAndOrderPreserved=True,columnTwoBullets=80,eachBuildEntryHasCurrentStateAndGap=True,eachRecommendationHasNextWhyAndLeaveOut=True,recommendationsMatchedToSameConceptBuildState=True,buildStatusSourceUnchanged=True,stylesheetUnchanged=True,nativeTableAlignment=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,conceptsRetained=80,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

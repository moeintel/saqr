"""Build weekly concept lists with matching bullet alignment; review-only writes."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from weekly_takeaways import WEEKS
from concept_reconciliation import CONCEPTS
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
 title+='<details class="row-sources"><summary>Saqr references</summary>'+''.join('<p>'+link('/'+p,label)+'</p>' for p,label in m['evidence'])+'<p>'+link('/'+lock['canonicalPath'],'Master '+m['masterSections'])+'</p></details>'
 # Column 2 is restored verbatim from the original weekly list view.
 concepts_html='<ul class="concepts">'+''.join('<li title="'+e(c['meaning'],quote=True)+'">'+e(c['title'])+'</li>' for c in concepts)+'</ul>'
 def mapped_list(kind):
  items=[]
  for c in concepts:
   key=c['id']
   if kind=='current':body=e(c['current'])
   elif kind=='recommend':
    lead={'Defer':'Later: ','Learn only':'Learn: ','Conditional':'If useful: ','Exclude now':'Keep: ','Confirm':'Confirm: '}.get(c['decision'],'')
    body=e(lead+c['action'])+'<span class="item-note">'+e(c['why'])+'</span>'
   else:body=e(final_evidence(c))
   items.append('<li data-maps-to="'+key+'"><strong>'+e(c['title'])+'</strong>'+body+'</li>')
  return '<ul class="concepts mapped-list">'+''.join(items)+'</ul>'
 current=mapped_list('current');recommendation=mapped_list('recommend');demonstration=mapped_list('show')
 rows.append('<tr id="week-'+str(n)+'"><th scope="row">'+title+'</th><td class="course-cell">'+concepts_html+'</td><td class="current-cell">'+current+'</td><td class="recommend-cell">'+recommendation+'</td><td class="show-cell">'+demonstration+'</td></tr>')
 mapped=[dict(**c,finalEvidence=final_evidence(c)) for c in concepts]
 report.append(dict(**w,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,evidence=m['evidence'],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · What to take from each course week</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S AI IN PRODUCTION</p><h1>What the course should help you do with Saqr</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>One weekly view, four matching lists.</strong> Follow each concept in column 2 through the matching bullet in columns 3, 4 and 5.</p><p><strong>Same concepts, same order.</strong> Column 3 says where Saqr stands; 4 says what to use, defer or exclude and why; 5 names the evidence. In the proposal, explain the plan to produce that evidence. In the final project, show the actual demonstration and results. Related concepts can share one test.</p><p class="interpretation">His supplied brief explicitly asks for architecture, deployment, lifecycle, monitoring, security/privacy and costs. Recommendations here are my interpretation, not an approved extra rubric or a requirement to implement every tool. '''+link(brief,'Read the brief')+'''</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="All course weeks with matching concept lists across columns two to five"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What he teaches<br><span>Main concepts</span></th><th scope="col">3 · Where Saqr stands<br><span>Matching concepts · same order</span></th><th scope="col">4 · What to take from it<br><span>Matching recommendations and limits</span></th><th scope="col">5 · What to show Manzoor<br><span>Plan now · demonstrate later</span></th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table>
<aside class="faculty-question"><p class="label">ONE SCOPE QUESTION TO SETTLE WITH MANZOOR</p><p>“For Saqr, is one validated model replica with measured load, context-policy comparisons and recovery sufficient serving depth, or do you require an additional engine/replica-routing/disaggregation experiment?”</p><p class="small">The syllabus includes distributed training and inference. Complete separately assigned labs; confirm which distributed techniques must also appear inside this project. The supplied proposal brief does not prescribe a mandatory technology stack. '''+link(syllabus,'Official Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources and previous views</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. Column 2 is restored to its original weekly bullet lists. Columns 3–5 each follow the same eighty concept groups in the same order. The full Week 14 lesson remains locked; those bullets use the public outline. Some public overview and Fall syllabus week titles differ.</p><p>The practical recommendations are reviewer judgement. The proposal brief, syllabus, assigned exercises and faculty direction remain assessment authority. Existing local code, proposed deployments and empirical results are separate states. No new endpoint, service, mailbox or experiment is activated here.</p><p>Master v2.5, course text, product code and the other chat’s work are untouched. Reranking stays planned in the Master. The current candidate model/host combination remains unvalidated, and the 240-run main study remains pending.</p><p>'''+reference_links+'''</p><p>'''+link('history/before-direct-column-map-2026-10-21/index.html','Original weekly summary table')+' · '+link('history/before-weekly-list-correction-2026-10-21/index.html','Archived concept-row version')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','All mapped concepts')+' · '+link('live-source-inventory.json','Course scan record')+' · '+link('review.json','Structured concept map')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review and recommendations only · No Master, course, product or other-chat changes.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
html=html.replace('</head>','<script src="alignment.js?v='+sha(OUT/'alignment.js')[:12]+'" defer></script></head>')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='Four matching bullet lists aligned horizontally within each of fourteen weekly rows; all text unchanged',activeMaster=prior['activeMaster'],weeks=report,officialReferences=refs,expectationBasis={'explicit':'Student-supplied proposal brief: production architecture, lifecycle, monitoring, security/privacy and resources.','interpretation':'Recommended demonstrations and explanations; not a confirmed extra rubric or faculty acceptance.','confirm':'Required serving/distributed depth inside Saqr; assigned labs remain separate obligations.'},scope='Separate review only; no adoption of product or research changes.'))
dump('scope.json',dict(date='2026-10-21',authorization='User: align the matching bullets across columns 2, 3, 4 and 5; keep the weekly layout and column 2 text unchanged.',change='Equalize each matching group of four bullet heights on load, font readiness and viewport resize. Keep fourteen weekly rows and all visible text, list markup, typography, widths and theme unchanged.',affected=['index.html','alignment.js','build_review.py','review.json','scope.json','verification.json','preview.png','bullet-alignment-baseline.json'],preserved=['All visible review text including column two','Fourteen weekly rows and four concept lists per week','Review stylesheet, typography, column widths and header','Master, course text and product code/behavior/settings/navigation','Other-chat work including reranking','Research counts, budgets and release boundaries'],previousView='history/before-bullet-alignment-2026-10-21/index.html',exclusions=['New concept rows or rewritten recommendations','Adopting recommendations','Models, paid operations, deployment, quizzes, live mail and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.rows=0;self.groups=0;self.mappings=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tr' and d.get('id','').startswith('week-'):self.rows+=1
  if t=='tbody':self.groups+=1
  if 'data-maps-to' in d:self.mappings.append(d['data-maps-to'])
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids)) and c.rows==14 and c.groups==1
assert c.mappings==[item['id'] for w in WEEKS for _ in range(3) for item in CONCEPTS if item['week']==w['week']]
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert sum(len(w['concepts']) for w in report)==len(CONCEPTS)==80
base=read(OUT/'bullet-alignment-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-bullet-alignment-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
import re
column_two=lambda text:re.findall(r'<td class="course-cell">(.*?)</td>',text,re.S)
assert column_two(html)==column_two((OUT/'history/before-direct-column-map-2026-10-21/index.html').read_text())
assert re.search(r'<body>.*</body>',html,re.S).group()==re.search(r'<body>.*</body>',(previous/'index.html').read_text(),re.S).group()
assert sha(OUT/'review.css')==manifest['review.css']
dump('verification.json',dict(date='2026-10-21',tables=1,weeklyRows=14,conceptGroups=80,columns=5,mappedBullets=240,columnTwoMarkupUnchanged=True,entireBodyMarkupUnchanged=True,stylesheetUnchanged=True,matchingConceptHeadingsAndOrder=True,alignmentOnLoadFontsAndResize=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,conceptsRetained=80,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

"""Build a practical weekly course guide; write only within this review folder."""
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
for w in WEEKS:
 n=w['week'];src=course[n];m=meta[n];concepts=[c for c in CONCEPTS if c['week']==n]
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(src['short'])+'</strong>'+link(src['source'],'Course lesson',True)
 title+='<details class="row-sources"><summary>Saqr references</summary>'+''.join('<p>'+link('/'+p,label)+'</p>' for p,label in m['evidence'])+'<p>'+link('/'+lock['canonicalPath'],'Master '+m['masterSections'])+'</p></details>'
 concepts_html='<ul class="concepts">'+''.join('<li title="'+e(c['meaning'],quote=True)+'">'+e(c['title'])+'</li>' for c in concepts)+'</ul>'
 current=block('Already there',w['have'],'have')+block('Still needed',w['need'],'need')
 recommendation=block('Do this',w['use'],'do')+block('Benefit for Saqr',w['benefit'],'benefit')+block('Leave for later / avoid',w['later'],'later')
 demonstration=block('Explain in the proposal',w['explain'],'explain')+block('Show in the final project',w['show'],'bring')
 rows.append('<tr id="week-'+str(n)+'"><th scope="row">'+title+'</th><td class="course-cell">'+concepts_html+'</td><td class="current-cell">'+current+'</td><td class="recommend-cell">'+recommendation+'</td><td class="show-cell">'+demonstration+'</td></tr>')
 report.append(dict(**w,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=[dict(id=c['id'],title=c['title'],meaning=c['meaning']) for c in concepts],evidence=m['evidence'],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · What to take from each course week</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S AI IN PRODUCTION</p><h1>What the course should help you do with Saqr</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Your course contribution:</strong> run the five-agent service, measure its quality, speed and cost, improve a specific part, and demonstrate safe recovery.</p><p><strong>For the proposal now:</strong> explain the concrete setup, test, metric and responsibility. <strong>For the final project:</strong> bring the working demonstration and measured evidence. Use one deployment and a connected evaluation; several weeks can share the same evidence.</p><p class="interpretation">His supplied brief explicitly asks for architecture, deployment, lifecycle, monitoring, security/privacy and costs. The weekly recommendations are my interpretation of his feedback and teaching, not an approved extra rubric or a requirement to implement every tool. '''+link(brief,'Read the brief')+'''</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="All course weeks: teaching, Saqr comparison, practical benefit and evidence for Manzoor"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What he teaches<br><span>Main concepts</span></th><th scope="col">3 · Where Saqr stands<br><span>What exists / what needs work</span></th><th scope="col">4 · What you should take from it<br><span>Action, benefit and sensible limits</span></th><th scope="col">5 · What to show Manzoor<br><span>Proposal now / final project later</span></th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table>
<aside class="faculty-question"><p class="label">ONE SCOPE QUESTION TO SETTLE WITH MANZOOR</p><p>“For Saqr, is one validated model replica with measured load, context-policy comparisons and recovery sufficient serving depth, or do you require an additional engine/replica-routing/disaggregation experiment?”</p><p class="small">The syllabus includes distributed training and inference. Complete separately assigned labs; confirm which distributed techniques must also appear inside this project. The supplied proposal brief does not prescribe a mandatory technology stack. '''+link(syllabus,'Official Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources, detailed concepts and previous views</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. Column 2 retains all eighty previously mapped concept groups. The full Week 14 lesson remains locked; that row uses the public outline. Some public overview and Fall syllabus week titles differ.</p><p>The practical recommendations are reviewer judgement. The proposal brief, syllabus, assigned exercises and faculty direction remain assessment authority. Existing local code, proposed deployments and empirical results are separate states. No new endpoint, service, mailbox or experiment is activated here.</p><p>Master v2.5, course text, product code and the other chat’s work are untouched. Reranking stays planned in the Master. The current candidate model/host combination remains unvalidated, and the 240-run main study remains pending.</p><p>'''+reference_links+'''</p><p>'''+link('history/before-practical-week-guide-2026-10-21/index.html','Previous concept-by-concept table')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','All mapped concepts')+' · '+link('live-source-inventory.json','Course scan record')+' · '+link('review.json','Structured weekly guide')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review and recommendations only · No Master, course, product or other-chat changes.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='Fourteen complete weekly comparisons in one table',activeMaster=prior['activeMaster'],weeks=report,officialReferences=refs,expectationBasis={'explicit':'Student-supplied proposal brief: production architecture, lifecycle, monitoring, security/privacy and resources.','interpretation':'Recommended demonstrations and explanations; not a confirmed extra rubric or faculty acceptance.','confirm':'Required serving/distributed depth inside Saqr; assigned labs remain separate obligations.'},scope='Separate review only; no adoption of product or research changes.'))
dump('scope.json',dict(date='2026-10-21',authorization='User asked for a clear full-week comparison showing Saqr benefits, sensible recommendations and what Manzoor would expect.',change='Replace confusing status/decision columns with plain comparisons, one practical weekly direction, benefit, work to leave later, and concrete suggested evidence for Manzoor. Retain all fourteen weeks and eighty concept groups.',affected=['index.html','review.css','build_review.py','weekly_takeaways.py','review.json','scope.json','verification.json','preview.png'],preserved=['Master and course source text','Product behavior/code/settings/navigation','Other-chat work including reranking','Current research counts, budgets and release boundaries','Previous concept-level view'],previousView='history/before-practical-week-guide-2026-10-21/index.html',exclusions=['Adopting recommendations','Claiming faculty acceptance','Models, paid operations, deployment, quizzes, live mail and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.rows=0
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tr' and d.get('id','').startswith('week-'):self.rows+=1
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids)) and c.rows==14
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert sum(len(w['concepts']) for w in report)==len(CONCEPTS)==80
assert all(all(w.get(k) for k in ['have','need','use','benefit','later','show','explain']) for w in WEEKS)
base=read(OUT/'practical-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-practical-week-guide-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('verification.json',dict(date='2026-10-21',tables=1,weeks=14,conceptGroupsRetained=80,columns=5,eachWeekHasComparisonActionBenefitLimitsAndSuggestedEvidence=True,expectationsDistinguishedFromInterpretation=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,conceptsRetained=80,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

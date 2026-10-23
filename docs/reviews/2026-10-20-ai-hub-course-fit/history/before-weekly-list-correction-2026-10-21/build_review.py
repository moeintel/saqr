"""Build a direct concept-to-Saqr map; write only within this review folder."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from weekly_takeaways import WEEKS
from concept_reconciliation import CONCEPTS
from concept_guidance import GUIDANCE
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
assert set(GUIDANCE)=={c['id'] for c in CONCEPTS}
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
 week_rows=[];mapped=[]
 for i,c in enumerate(concepts):
  key=c['id'];g=GUIDANCE[key];anchor='concept-'+key.replace('.','-')
  concept_html='<div class="concept-heading">'+link('#'+anchor,key)+'<strong>'+e(c['title'])+'</strong></div><p class="meaning">'+e(c['meaning'])+'</p>'
  action_label={'Defer':'Later, if needed','Learn only':'Learn the principle','Conditional':'Test if useful','Exclude now':'Keep the current design','Confirm':'Agree the scope first'}.get(c['decision'],'Do this')
  current=block('Saqr now',c['current'],'have')
  recommendation=block(action_label,c['action'],'do')+block('Why it helps',g['benefit'],'benefit')+block('Keep in mind',c['why'],'later')
  demonstration=block('Proposal now',g['proposal'],'explain')+block('Final project later',final_evidence(c),'bring')
  week_cell='<th scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  week_rows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell">'+concept_html+'</td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'">'+recommendation+'</td><td class="show-cell" data-maps-to="'+key+'">'+demonstration+'</td></tr>')
  mapped.append(dict(**c,**g,finalEvidence=final_evidence(c)))
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(week_rows)+'</tbody>')
 report.append(dict(**w,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,evidence=m['evidence'],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · What to take from each course week</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S AI IN PRODUCTION</p><h1>What the course should help you do with Saqr</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Read one row straight across:</strong> course concept → Saqr now → useful action and benefit → what to explain or demonstrate.</p><p><strong>Each item in column 2 has its own matching cells in 3, 4 and 5.</strong> All 14 weeks are here. These are learning points, not 80 separate deliverables: related rows can share the same deployment, test or evidence.</p><p class="interpretation">His supplied brief explicitly asks for architecture, deployment, lifecycle, monitoring, security/privacy and costs. The recommendations are my interpretation, not an approved extra rubric. Column 5 separates a proposal plan from final measured evidence; it does not mean every concept needs its own proposal paragraph. '''+link(brief,'Read the brief')+'''</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="Each course concept mapped directly to Saqr, a recommendation and evidence for Manzoor"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">1 · Week</th><th scope="col">2 · Course concept →<span>One concept per row</span></th><th scope="col">3 · This concept in Saqr →<span>Current foundation or missing evidence</span></th><th scope="col">4 · Use it how? →<span>Specific action, benefit and limit</span></th><th scope="col">5 · Show it how?<span>Proposal now / final project later</span></th></tr></thead>'''+''.join(rows)+'''</table>
<aside class="faculty-question"><p class="label">ONE SCOPE QUESTION TO SETTLE WITH MANZOOR</p><p>“For Saqr, is one validated model replica with measured load, context-policy comparisons and recovery sufficient serving depth, or do you require an additional engine/replica-routing/disaggregation experiment?”</p><p class="small">The syllabus includes distributed training and inference. Complete separately assigned labs; confirm which distributed techniques must also appear inside this project. The supplied proposal brief does not prescribe a mandatory technology stack. '''+link(syllabus,'Official Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources and previous views</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. All eighty previously mapped concept groups remain, each with its own comparison, recommendation and evidence cells. The full Week 14 lesson remains locked; those rows use the public outline. Some public overview and Fall syllabus week titles differ.</p><p>The practical recommendations are reviewer judgement. The proposal brief, syllabus, assigned exercises and faculty direction remain assessment authority. Existing local code, proposed deployments and empirical results are separate states. No new endpoint, service, mailbox or experiment is activated here.</p><p>Master v2.5, course text, product code and the other chat’s work are untouched. Reranking stays planned in the Master. The current candidate model/host combination remains unvalidated, and the 240-run main study remains pending.</p><p>'''+reference_links+'''</p><p>'''+link('history/before-direct-column-map-2026-10-21/index.html','Previous weekly summary table')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','All mapped concepts')+' · '+link('live-source-inventory.json','Course scan record')+' · '+link('review.json','Structured concept map')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review and recommendations only · No Master, course, product or other-chat changes.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='One row per concept: columns 3, 4 and 5 map directly to column 2; fourteen week groups',activeMaster=prior['activeMaster'],weeks=report,officialReferences=refs,expectationBasis={'explicit':'Student-supplied proposal brief: production architecture, lifecycle, monitoring, security/privacy and resources.','interpretation':'Recommended demonstrations and explanations; not a confirmed extra rubric or faculty acceptance.','confirm':'Required serving/distributed depth inside Saqr; assigned labs remain separate obligations.'},scope='Separate review only; no adoption of product or research changes.'))
dump('scope.json',dict(date='2026-10-21',authorization='User: 3 4 5 should be mapped to 2.',change='Give every existing course concept its own horizontal row with a matching Saqr comparison, specific recommendation/benefit/boundary, and proposal/final guidance. Preserve plain language and all fourteen weeks/eighty concept groups.',affected=['index.html','review.css','build_review.py','concept_guidance.py','review.json','scope.json','verification.json','preview.png','direct-map-baseline.json'],preserved=['Master and course source text','Product behavior/code/settings/navigation','Other-chat work including reranking','Current research counts, budgets and release boundaries','Original concept data and weekly takeaways'],previousView='history/before-direct-column-map-2026-10-21/index.html',exclusions=['Adopting recommendations','Claiming faculty acceptance','Models, paid operations, deployment, quizzes, live mail and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.rows=0;self.groups=0;self.mappings=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tr' and d.get('id','').startswith('concept-'):self.rows+=1
  if t=='tbody' and d.get('id','').startswith('week-'):self.groups+=1
  if 'data-maps-to' in d:self.mappings.append(d['data-maps-to'])
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids)) and c.rows==80 and c.groups==14
assert c.mappings==[item['id'] for item in CONCEPTS for _ in range(3)]
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert sum(len(w['concepts']) for w in report)==len(CONCEPTS)==80
assert all(all(g.get(k) for k in ['benefit','proposal']) for g in GUIDANCE.values())
base=read(OUT/'direct-map-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-direct-column-map-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('verification.json',dict(date='2026-10-21',tables=1,weeks=14,conceptRows=80,columns=5,directConceptMappings=240,eachConceptHasComparisonActionBenefitLimitsAndProposalFinalGuidance=True,expectationsDistinguishedFromInterpretation=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,conceptsRetained=80,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

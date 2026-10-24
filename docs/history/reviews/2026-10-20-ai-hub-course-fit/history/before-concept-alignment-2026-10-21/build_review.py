"""Build the connected course reconciliation; write only inside this review folder."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from table_recommendations import ROWS
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
prior=read(OUT/'history/before-table-2026-10-21/review.json')
weeks={w['week']:w for w in prior['weeks']}
assert [r['week'] for r in ROWS]==list(range(1,15))
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
def link(url,label,external=False):
 return '<a href="'+e(url,quote=True)+'"'+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
def ul(items):return '<ul>'+''.join('<li>'+e(x)+'</li>' for x in items)+'</ul>'
def note(label,text,cls=''):
 return '<div class="state '+cls+'"><span class="cell-label">'+e(label)+'</span><p class="state-copy">'+e(text)+'</p></div>'
rows=[];report=[]
for r in ROWS:
 n=r['week'];w=weeks[n]
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(w['short'])+'</strong>'
 if n==8:title+='<span class="priority">CORE CONNECTION</span>'
 title+=link(w['source'],'Course lesson',True)
 title+='<div class="connections"><span class="cell-label">CONNECTS TO</span>'+''.join(link('#week-'+str(k),'W'+str(k).zfill(2)+' · '+meaning) for k,meaning in r['links'])+'</div>'
 mapping='<ul>'+''.join('<li><strong>'+e(term)+'</strong><span> → '+e(meaning)+'</span></li>' for term,meaning in r['bridge'])+'</ul>'
 current=note('DONE · LOCAL CODE / RECORDS',r['built'],'done')+note('PLANNED · MASTER V2.5',r['planned'],'planned')+note('NOT YET EVIDENCED',r['unproven'],'gap')
 current+='<p class="source-links">'+ ' · '.join(link('/'+path,label) for path,label in r['evidence'])+' · '+link('/'+lock['canonicalPath'],'Master '+r['masterSections'])+'</p>'
 include=ul(r['include'])+note('EVIDENCE THAT WOULD CLOSE THE GAP',r['proof'],'proof')
 exclude=note('DEFER · USE WHEN JUSTIFIED',r['defer'],'defer')+note('EXCLUDE FROM THIS BUILD',r['exclude'],'exclude')
 docs=w.get('docs',[])[:2]
 if docs:exclude+='<p class="source-links">'+ ' · '.join(link(prior['officialReferences'][key][1],prior['officialReferences'][key][0],True) for key in docs)+'</p>'
 rows.append('<tr id="week-'+str(n)+'"'+(' class="key-week"' if n==8 else '')+'><th scope="row">'+title+'</th><td class="course-cell">'+mapping+'</td><td class="status-cell">'+current+'</td><td class="include-cell">'+include+'</td><td class="exclude-cell">'+exclude+'</td></tr>')
 report.append(dict(**r,topic=w['short'],lessonTitle=w['title'],source=w['source']))
refs=prior['officialReferences']
references=' · '.join(link(url,title,True) for title,url in refs.values())
chain=' <span aria-hidden="true">→</span> '.join(link('#week-'+str(n),label) for n,label in [(3,'Validate the runtime'),(2,'Measure a baseline'),(8,'Compare context policies'),(10,'Prove recovery'),(14,'Defend the result')])
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course-to-project reconciliation</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / AI IN PRODUCTION / COURSE RECONCILIATION</p><h1>Course → Saqr → gaps → decisions</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="intro"><p><strong>Read across each row:</strong> what the course teaches, where it fits in Saqr, what we did or planned, and what to include, defer or exclude—with reasons and proof.</p><nav class="path" aria-label="Recommended sequence">'''+chain+'''</nav><p class="small"><strong>Done</strong> means observed local code or dated records; <strong>planned</strong> means approved intent; neither establishes a live result. Recommendations below are not applied changes. Major reviewed topics are mapped; Week 14 remains outline-only because it is locked.</p></div>
<table aria-label="Course-to-Saqr reconciliation for all fourteen weeks"><colgroup><col class="topic-col"><col class="tech-col"><col class="current-col"><col class="next-col"><col class="later-col"></colgroup><thead><tr><th scope="col"><span class="column-step" aria-hidden="true">01</span><span>Course week</span></th><th scope="col"><span class="column-step" aria-hidden="true">02</span><span>Course concepts → Saqr</span></th><th scope="col"><span class="column-step" aria-hidden="true">03</span><span>Done / planned / still missing</span></th><th scope="col"><span class="column-step" aria-hidden="true">04</span><span>Include · recommendation + proof</span></th><th scope="col"><span class="column-step" aria-hidden="true">05</span><span>Defer / exclude · why</span></th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table>
<details id="sources"><summary>Scope, sources and previous versions</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Official technical references were checked on 21 October. Some public overview/Fall syllabus week labels differ; the syllabus, supplied brief and faculty directions remain assessment authority. This maps major reviewed topics, not every slide or linked notebook.</p><p>Related course areas run across weeks: retrieval and evidence delivery are mapped in Week 8; scoped tools, untrusted inputs and evidence freshness in Week 13; deployment/recovery in Weeks 8 and 10; full economics in Week 11. Excluding a technology from Saqr does not remove a separately assessed course lab.</p><p>The named model/container/host combination is still conditional. Current code, proposal intentions, replay checks and live main-model results are distinct. No models, tests, quizzes, mail, deployments or paid operations were run for this formatting review. Reranking remains planned in the Master; the other chat’s separate work is not changed or promoted here.</p><p>'''+references+'''</p><p>'''+link('/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf','Official Fall syllabus')+' · '+link('/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md','Supplied proposal brief')+' · '+link('history/before-reconciliation-2026-10-21/index.html','Previous compact table')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('live-source-inventory.json','Course scan coverage')+' · '+link('review.json','Structured reconciliation')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Separate review only · Master, course text, product code and other-chat work were not edited.</footer></body></html>'''
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='Single connected reconciliation table; all fourteen weeks visible',activeMaster=prior['activeMaster'],coverage=prior['coverage'],weeks=report,officialReferences=refs,scope='Map course concepts, local implementation, approved plans, evidence gaps and recommended inclusions/exclusions; no product changes.',previousTable='history/before-reconciliation-2026-10-21/index.html'))
dump('scope.json',dict(date='2026-10-21',authorization='User requested a better visual format for the existing reconciliation.',change='Presentation only: numbered column headers, clearer status blocks, stronger recommendation/evidence grouping, readable spacing and quieter references. All fourteen rows and cross-week links remain visible.',affected=['index.html','review.css','build_review.py','scope.json','verification.json','preview.png'],preservedContent=['All table wording','All weekly recommendations and status meanings','Structured review data','Master and course text','Product code, navigation and settings','Other-chat work including reranking'],previousDesign='history/before-visual-format-2026-10-21/index.html',exclusions=['New recommendations or scope','Model calls, deployment, quizzes, live supplier actions and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.in_tbody=False;self.body_text=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tbody':self.in_tbody=True
 def handle_endtag(self,t):
  if t=='tbody':self.in_tbody=False
 def handle_data(self,data):
  if self.in_tbody:self.body_text.append(data)
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids))
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert html.count('<table ')==1 and html.count('<tr id="week-')==14
base=read(OUT/'visual-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-visual-format-2026-10-21'
manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
old_table=Check();old_table.feed((previous/'index.html').read_text())
normalized=lambda parts:' '.join(' '.join(parts).split())
assert normalized(c.body_text)==normalized(old_table.body_text)
assert sha(OUT/'table_recommendations.py')==sha(previous/'table_recommendations.py')
assert sha(OUT/'review.json')==sha(previous/'review.json')
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('verification.json',dict(date='2026-10-21',format='Visual refinement of the connected reconciliation table',tables=1,weeks=14,columns=5,uniqueIds=True,crossWeekLinksValid=True,localEvidenceLinksValid=True,tableWordingUnchanged=True,recommendationsUnchanged=True,structuredReviewBytesUnchanged=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousDesignPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(tables=1,weeks=14,crossWeekLinks=len([x for x in c.hrefs if x.startswith('#week-')]),protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

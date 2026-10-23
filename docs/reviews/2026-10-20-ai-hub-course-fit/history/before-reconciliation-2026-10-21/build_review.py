"""Build the single-table course review. Writes only inside this review folder."""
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
assert [r[0] for r in ROWS]==list(range(1,15))
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
def link(url,label,external=False):
 return '<a href="'+e(url,quote=True)+'"'+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
def ul(items):return '<ul>'+''.join('<li>'+e(x)+'</li>' for x in items)+'</ul>'
rows=[];report=[]
for n,tech,built,gap,now,later in ROWS:
 w=weeks[n]
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(w['short'])+'</strong>'
 if n==8:title+='<span class="priority">START HERE</span>'
 title+=link(w['source'],'Lesson',True)
 techniques='<ul>'+''.join('<li><strong>'+e(term)+'</strong><span> — '+e(meaning)+'</span></li>' for term,meaning in tech)+'</ul>'
 current='<p><span class="cell-label">BUILT</span>'+e(built)+'</p><p><span class="cell-label gap">MISSING / UNVERIFIED</span>'+e(gap)+'</p>'
 rows.append('<tr id="week-'+str(n)+'"'+(' class="key-week"' if n==8 else '')+'><th scope="row">'+title+'</th><td>'+techniques+'</td><td>'+current+'</td><td>'+ul(now)+'</td><td>'+ul(later)+'</td></tr>')
 report.append(dict(week=n,topic=w['short'],techniques=tech,built=built,missing=gap,recommendation=now,laterOrExclude=later,source=w['source']))
refs=prior['officialReferences']
references=' · '.join(link(url,title,True) for title,url in refs.values())
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · AI in Production · One-table review</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / AI IN PRODUCTION</p><h1>All weeks. One clear table.</h1></div><p class="meta">21 OCT 2026<br>Recommendations only · Master v2.5</p></header>
<main><div class="intro"><p><strong>My recommendation:</strong> validate one model service, compare Saqr’s context policies, then prove quality, load, cost and recovery.</p><p class="small">Built = observed code. Missing = evidence still needed. Recommendations are not implemented changes. Week 14 is locked; its row uses the public outline.</p></div>
<table aria-label="All fourteen weeks: techniques, Saqr status and recommendations"><colgroup><col class="topic-col"><col class="tech-col"><col class="current-col"><col class="next-col"><col class="later-col"></colgroup><thead><tr><th scope="col">Week / topic</th><th scope="col">Techniques, simply</th><th scope="col">Saqr today</th><th scope="col">Worth doing next</th><th scope="col">Later / leave out for now</th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table>
<details id="sources"><summary>Sources and detailed notes</summary><p>Based on the signed-in lesson scan of 20 October and the official technical references checked on 21 October. Recommendations are reviewer interpretation; faculty instructions control assessment. Full notes are retained separately.</p><p>'''+references+'''</p><p>'''+link('history/before-table-2026-10-21/index.html','Previous detailed review')+' · '+link('live-source-inventory.json','Course scan coverage')+' · '+link('review.json','Structured review')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review format only · Master, course text, implementation and other-chat work were not edited.</footer></body></html>'''
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='One table; all fourteen rows visible',activeMaster=prior['activeMaster'],coverage=prior['coverage'],weeks=report,officialReferences=refs,scope='Condensed existing separate review only; no new product scope or results.',previousDetailedReview='history/before-table-2026-10-21/index.html'))
dump('scope.json',dict(date='2026-10-21',authorization='User requested one well-formatted table because the weekly reading pages were too long.',change='Condense existing recommendations into one table with short bullets; preserve prior detailed review.',affected=['index.html','review.css','review.js','build_review.py','table_recommendations.py','review.json','verification.json','preview.png'],exclusions=['Master and course text','Product code, design and navigation','Other-chat work including reranking','Deployment, models, paid operations, supplier actions and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids))
assert all('week-'+str(n) in c.ids for n in range(1,15))
assert html.count('<table ')==1 and html.count('<tr id="week-')==14
base=read(OUT/'table-baseline.json')['files']
protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
manifest=read(OUT/'history/before-table-2026-10-21/manifest.json')
assert all(sha(OUT/'history/before-table-2026-10-21'/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('verification.json',dict(date='2026-10-21',format='Single table',tables=1,weeks=14,columns=5,uniqueIds=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousDetailedReviewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(tables=1,weeks=14,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

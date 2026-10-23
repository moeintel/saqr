"""Generate an aligned concept-by-concept review; no product files are written."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from table_recommendations import ROWS
from concept_reconciliation import CONCEPTS
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
prior=read(OUT/'history/before-table-2026-10-21/review.json')
weeks={w['week']:w for w in prior['weeks']};meta={w['week']:w for w in ROWS}
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
def link(url,label,external=False,cls=''):
 return '<a href="'+e(url,quote=True)+'"'+(' class="'+cls+'"' if cls else '')+(' target="_blank" rel="noopener"' if external else '')+'>'+e(label)+(' ↗' if external else '')+'</a>'
week_bodies=[];report=[]
for n in range(1,15):
 w=weeks[n];m=meta[n];concepts=[c for c in CONCEPTS if c['week']==n];assert concepts
 title='<div class="week-summary"><span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(w['short'])+'</strong>'+link(w['source'],'Course lesson',True)
 title+='<div class="connections"><span class="micro-label">RELATED WEEKS</span>'+''.join(link('#week-'+str(k),'W'+str(k).zfill(2)+' · '+why) for k,why in m['links'])+'</div>'
 title+='<div class="week-sources"><span class="micro-label">SAQR SOURCES</span>'+''.join(link('/'+p,label) for p,label in m['evidence'])+link('/'+lock['canonicalPath'],'Master '+m['masterSections'])+'</div></div>'
 rs=[]
 for i,c in enumerate(concepts):
  ident='concept-'+c['id'].replace('.','-')
  topic='<div class="concept-heading">'+link('#'+ident,c['id'],False,'concept-id')+'<strong>'+e(c['title'])+'</strong></div><p class="meaning">'+e(c['meaning'])+'</p>'
  status_key=('built' if c['status']=='Built locally' else 'partial' if c['status']=='Partial' else 'planned' if c['status'] in ['Planned','Prepared, not executed','Later design','Later / conditional'] else 'neutral' if c['status'] in ['External model','External architecture','Outside initial build','Not applicable yet','Locked / pending'] else 'missing')
  status='<span class="status '+status_key+'">'+e(c['status'])+'</span><p>'+e(c['current'])+'</p>'
  action='<p class="action">'+e(c['action'])+'</p><p class="proof"><span>Proof</span>'+e(c['proof'])+'</p>'
  decision_key=c['decision'].lower().replace(' ','-')
  decision='<span class="decision '+decision_key+'">'+e(c['decision'])+'</span><p>'+e(c['why'])+'</p>'
  cells=('<th scope="rowgroup" rowspan="'+str(len(concepts))+'">'+title+'</th>' if i==0 else '')
  cells+='<td class="course-cell">'+topic+'</td><td class="status-cell">'+status+'</td><td class="include-cell">'+action+'</td><td class="decision-cell">'+decision+'</td>'
  rs.append('<tr id="'+ident+'" data-concept="'+c['id']+'">'+cells+'</tr>')
 week_bodies.append('<tbody id="week-'+str(n)+'">'+''.join(rs)+'</tbody>')
 report.append(dict(week=n,topic=w['short'],lessonTitle=w['title'],source=w['source'],concepts=concepts,evidence=m['evidence'],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Concept-by-concept course reconciliation</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / AI IN PRODUCTION / COURSE RECONCILIATION</p><h1>One concept. One matching row.</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="intro"><p><strong>Read straight across:</strong> the concept in column 2 has its own Saqr status, recommendation, proof and decision on the same line. Select a concept number to highlight that line.</p><nav class="week-jumps" aria-label="Jump to a week"><span>WEEK</span>'''+jumps+'''</nav><p class="small">Built = local code/records, not a live result. Include = recommended current scope; conditional = test the need; defer = later; learn only = course knowledge without adding product code. No recommendation is applied. Week 14 is locked.</p></div>
<table aria-label="Each course concept matched to Saqr status, recommendation and decision"><colgroup><col class="topic-col"><col class="tech-col"><col class="current-col"><col class="next-col"><col class="later-col"></colgroup><thead><tr><th scope="col">Week / sources</th><th scope="col">2 · Main course concepts<br><span>What each one means</span></th><th scope="col">3 · Saqr mapping & status<br><span>Built, planned or missing</span></th><th scope="col">4 · Recommendation<br><span>What to do + proof needed</span></th><th scope="col">5 · Include / defer / exclude<br><span>Decision + reason</span></th></tr></thead>'''+''.join(week_bodies)+'''</table>
<details id="sources"><summary>Coverage, sources and previous versions</summary><p>Column 2 maps the main concepts from the signed-in lesson scan of 20 October, available lab listings and selected Week 8 experiment slides. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. Concepts are grouped where the same mechanism and decision apply; this is not a claim that every linked notebook or slide note was exhaustively reviewed.</p><p>The weekly structure follows the live lessons; some public overview/Fall syllabus labels differ. Faculty directions and the official syllabus control assessment. Excluding a technology from Saqr does not waive a separately assessed course exercise. All choices here are reviewer recommendations, not faculty acceptance.</p><p>The named K2/engine/host combination is unvalidated. Reranking stays planned in the Master; separate offline work by the other chat is not changed or promoted here. Application state is not a KV cache; case workers are not model workers; replay checks are not live inference results.</p><p>'''+reference_links+'''</p><p>'''+link('/web/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf','Official Fall syllabus')+' · '+link('history/before-concept-alignment-2026-10-21/index.html','Previous week-summary table')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','Concept coverage')+' · '+link('live-source-inventory.json','Original course scan')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Separate review only · Master, course text, product code and other-chat work were not edited.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='One aligned row per concept group; all fourteen weeks visible',activeMaster=prior['activeMaster'],weeks=report,officialReferences=refs,scope='Separate recommendation review only; no proposal or implementation changes.'))
dump('concept-coverage.json',dict(date='2026-10-21',courseScan='live-source-inventory.json',courseScanSha256=sha(OUT/'live-source-inventory.json'),basis='Lessons 1–13 scanned; available lab lists; selected Week 8 slides. Week 8 body/deck titles and Week 14 locked link rechecked 21 October.',week14='Locked; public outline only',conceptGroups=len(CONCEPTS),weeks=[dict(week=w['week'],title=w['lessonTitle'],concepts=[dict(id=c['id'],title=c['title']) for c in w['concepts']]) for w in report]))
dump('scope.json',dict(date='2026-10-21',authorization='User requested clearer column-to-column mapping and all main weekly concepts clearly listed in column 2.',change='Replace week-wide aggregated cells with one aligned concept row, explicit status/recommendation/proof/decision, numbered anchors and fourteen visible week groups.',affected=['index.html','review.css','build_review.py','concept_reconciliation.py','review.json','concept-coverage.json','scope.json','verification.json','preview.png','alignment-preview.png'],preserved=['Master and course source text','Product behavior/code/settings/navigation','Other-chat work including reranking','Existing episode counts, limits and planned release boundaries'],previousDesign='history/before-concept-alignment-2026-10-21/index.html',exclusions=['Adopting recommendations','Model calls, paid operations, deployment, quizzes, supplier actions and exports']))
class Check(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.concepts=[];self.tbody_count=0
 def handle_starttag(self,t,a):
  d=dict(a)
  if 'id' in d:self.ids.append(d['id'])
  if t=='a':self.hrefs.append(d.get('href',''))
  if t=='tbody':self.tbody_count+=1
  if 'data-concept' in d:self.concepts.append(d['data-concept'])
c=Check();c.feed(html)
assert len(c.ids)==len(set(c.ids));assert c.tbody_count==14
assert len(c.concepts)==len(CONCEPTS)==len(set(c.concepts))
assert all(x[1:] in c.ids for x in c.hrefs if x.startswith('#'))
assert all((ROOT/x[1:]).is_file() for x in c.hrefs if x.startswith('/'))
assert all(all(g.get(k) for k in ['title','meaning','status','current','action','proof','decision','why']) for g in CONCEPTS)
base=read(OUT/'concept-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-concept-alignment-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
dump('verification.json',dict(date='2026-10-21',tables=1,weeks=14,conceptGroups=len(CONCEPTS),columns=5,eachConceptHasStatusActionProofAndDecision=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousDesignPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,concepts=len(CONCEPTS),protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

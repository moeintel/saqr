"""Build concept subrows grouped by week; review-only writes."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import hashlib,json
from weekly_takeaways import WEEKS
from concept_reconciliation import CONCEPTS
from practical_recommendations import ADVICE
from current_build_status import STATUS, SOURCES
from faculty_evidence import EVIDENCE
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
assert set(EVIDENCE)=={c['id'] for c in CONCEPTS}
assert all(v['show'] and v['missing'] and v['sources'] and all(k in SOURCES for k in v['sources']) for v in EVIDENCE.values())
assert all(all(v.get(k) for k in ['add','why','leave']) for v in ADVICE.values())
rows=[];report=[]
for w in WEEKS:
 n=w['week'];src=course[n];m=meta[n];concepts=[c for c in CONCEPTS if c['week']==n]
 title='<span class="week-number">WEEK '+str(n).zfill(2)+'</span><strong>'+e(src['short'])+'</strong>'+link(src['source'],'Course lesson',True)
 build_sources=list(dict.fromkeys(k for c in concepts for k in STATUS[c['id']]['sources']+EVIDENCE[c['id']]['sources']))
 title+='<details class="row-sources"><summary>Saqr references</summary>'+''.join('<p>'+link('/'+SOURCES[k][0],SOURCES[k][1])+'</p>' for k in build_sources)+'<p>'+link('/'+lock['canonicalPath'],'Master '+m['masterSections'])+'</p></details>'
 subrows=[]
 for i,c in enumerate(concepts):
  key=c['id'];anchor='concept-'+key.replace('.','-')
  advice=ADVICE[key]
  recommendation=''.join('<p class="advice-line '+kind+'"><strong>'+label+'</strong> '+e(advice[kind])+'</p>' for kind,label in [('add','Next:'),('why','Why:'),('leave','Leave out:')])
  live=STATUS[key]
  current='<p class="build-line"><strong>Now:</strong> '+e(live['now'])+'</p><p class="build-line limit"><strong>Open:</strong> '+e(live['gap'])+'</p>'
  proof=EVIDENCE[key]
  show='<p class="build-line"><strong>Show now:</strong> '+e(proof['show'])+'</p><p class="build-line limit"><strong>Still missing:</strong> '+e(proof['missing'])+'</p>'
  week_cell='<th class="week-cell" scope="rowgroup" rowspan="'+str(len(concepts))+'"><div class="week-summary">'+title+'</div></th>' if i==0 else ''
  subrows.append('<tr id="'+anchor+'" data-concept="'+key+'">'+week_cell+'<td class="course-cell" title="'+e(c['meaning'],quote=True)+'"><ul class="concept-bullet"><li>'+e(c['title'])+'</li></ul></td><td class="current-cell" data-maps-to="'+key+'">'+current+'</td><td class="recommend-cell" data-maps-to="'+key+'">'+recommendation+'</td><td class="show-cell" data-maps-to="'+key+'">'+show+'</td></tr>')
 rows.append('<tbody id="week-'+str(n)+'">'+''.join(subrows)+'</tbody>')
 mapped=[dict(**{**c,'status':'Build reviewed 2026-10-21','current':STATUS[c['id']]['now']},remaining=STATUS[c['id']]['gap'],buildStatus=STATUS[c['id']],finalEvidence='Show now: '+EVIDENCE[c['id']]['show']+' Still missing: '+EVIDENCE[c['id']]['missing'],facultyEvidence=EVIDENCE[c['id']],recommendation=ADVICE[c['id']]) for c in concepts]
 report.append(dict(**w,topic=src['short'],lessonTitle=src['title'],source=src['source'],concepts=mapped,evidence=[SOURCES[k] for k in build_sources],masterSections=m['masterSections']))
refs=prior['officialReferences'];reference_links=' · '.join(link(url,title,True) for title,url in refs.values())
jumps=''.join(link('#week-'+str(n),str(n).zfill(2)) for n in range(1,15))
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · What to take from each course week</title><link rel="stylesheet" href="review.css"></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S AI IN PRODUCTION</p><h1>What the course should help you do with Saqr</h1></div><p class="meta">21 OCT 2026<br>Master v2.5 · Review only<br><a href="#course-map">All weeks ↑</a></p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Each week contains concept subrows.</strong> Read straight across from the concept in column 2 to Saqr, the recommendation and the evidence.</p><p><strong>Column 4 starts from column 3: keep what works and address only the remaining gap.</strong> “Next” may mean validation or evidence rather than another component. <strong>Column 5 separates what you can show now from evidence still missing.</strong> “Show now” names existing code, design or recorded results; it does not turn a test into a proven benefit. Conditional techniques are not new requirements. Open each week’s Saqr references for the artifacts. Related concepts can share one test.</p><p class="build-summary"><strong>Build checked · 21 October:</strong> local vectors + TinyBERT are active; real IFM research calls work. The latest verified public run is Partial. The four repairs are now audited offline: valid-page recovery, separate supplier rows, third-party labels and safe acquisition handling. No fresh live run followed; current coverage, qualification and handover remain unproven. The Master is unchanged.</p><p class="interpretation">His supplied brief explicitly asks for architecture, deployment, lifecycle, monitoring, security/privacy and costs. Recommendations here are my interpretation, not an approved extra rubric or a requirement to implement every tool. '''+link(brief,'Read the brief')+'''</p></div>
<nav class="week-jumps" aria-label="Jump to a week"><span>ALL WEEKS</span>'''+jumps+'''</nav>
<table aria-label="All course weeks with one aligned subrow per concept"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">2 · What he teaches<br><span>Main concepts</span></th><th scope="col">3 · Latest Saqr build<br><span>Working now · Open gaps and limits</span></th><th scope="col">4 · What’s still worth doing<br><span>Next step · Why · Leave out</span></th><th scope="col">5 · What to show Manzoor<br><span>Show now · Evidence still missing</span></th></tr></thead>'''+''.join(rows)+'''</table>
<aside class="faculty-question"><p class="label">ONE SCOPE QUESTION TO SETTLE WITH MANZOOR</p><p>“For Saqr, is one validated model replica with measured load, context-policy comparisons and recovery sufficient serving depth, or do you require an additional engine/replica-routing/disaggregation experiment?”</p><p class="small">The syllabus includes distributed training and inference. Complete separately assigned labs; confirm which distributed techniques must also appear inside this project. The supplied proposal brief does not prescribe a mandatory technology stack. '''+link(syllabus,'Official Fall syllabus')+'''</p></aside>
<details id="sources"><summary>Sources and previous views</summary><p>The weekly structure follows the signed-in lessons scanned on 20 October. Week 8 body headings/deck titles and the locked Week 14 link were rechecked on 21 October. All eighty concept groups remain in the same order, with their wording retained in column 2. Each concept has one subrow within its week. The full Week 14 lesson remains locked; those subrows use the public outline. Some public overview and Fall syllabus week titles differ.</p><p>The practical recommendations are reviewer judgement. Column 4 is reconciled to the same row’s verified build and open gap. Working retrieval, model access, caches, guards, receipts and orchestration are retained. It recommends only remaining evidence/validation, a justified extension or a conditional hosting experiment. The other chat’s four repairs are complete and audited offline. Only the eight affected repair-status rows in columns 3 and 4 were synchronized in this update. Fresh live acquisition, current review/handover and independent quality remain separate evidence gaps; do not repeat the completed repairs. A deferred component is not a new requirement; assigned course labs still apply. The proposal brief, syllabus and faculty direction remain assessment authority.</p><p>Column 3 was checked against current code, the other chat’s latest recorded validation and the 21 October execution receipts. It distinguishes code/tests, real authored local trials and missing independent or target-host evidence. The private-only acceptance returned two possible leads without model/public requests; they are not qualified suppliers. The latest public run retained 19 pages and executed hybrid/TinyBERT twice plus one IFM synthesis, but did not finish review or handover. That run found three output defects and acquisition-efficiency problems. The later repair receipt records all four fixes and offline verification: 1,129 backend tests, 586 web tests, syntax/build checks, and a saved-data replay. These are recorded results from the other chat, not tests rerun for this review. Offline replay recovered three valid pages while excluding superseded evidence, and separated four directory leads plus one site lead. These are possible starting rows, not a verified shortlist or proof of improved live yield. No new live acquisition, model call or supplier contact was made for this review.</p><p>Master v2.5, course text, product code and the other chat’s work are untouched. Reranking remains planned in the locked Master while the separately approved local trial has hybrid/TinyBERT active. Checked-in defaults are not the active-trial state. The IFM API path works; the proposed managed-endpoint/GPU candidate and 240-run main study still lack their planned validation. Activation does not establish independent retrieval quality or production readiness.</p><p>'''+reference_links+'''</p><p>'''+link('evidence-audit.json','Show-now / missing evidence audit')+' · '+link('recommendation-audit.json','Column-four reconciliation checks')+' · '+link('build-audit.json','Earlier build audit, before repairs')+' · '+link('history/before-show-now-evidence-2026-10-21/index.html','Before this evidence update')+' · '+link('history/before-table-2026-10-21/index.html','Detailed weekly notes')+' · '+link('concept-coverage.json','All mapped concepts')+' · '+link('live-source-inventory.json','Course scan record')+' · '+link('review.json','Structured concept map')+' · '+link('verification.json','Preservation checks')+'''</p></details></main>
<footer>Review and recommendations only · No Master, course, product or other-chat changes.</footer></body></html>'''
html=html.replace('href="review.css"','href="review.css?v='+sha(OUT/'review.css')[:12]+'"')
(OUT/'index.html').write_text(html)
dump('review.json',dict(date='2026-10-21',format='Existing compact subrows; current build, remaining recommendations and show-now/missing evidence reconciled per concept',activeMaster=prior['activeMaster'],weeks=report,buildEvidence={k:dict(path=p,label=label) for k,(p,label) in SOURCES.items()},officialReferences=refs,expectationBasis={'explicit':'Student-supplied proposal brief: production architecture, lifecycle, monitoring, security/privacy and resources.','interpretation':'Recommended demonstrations and explanations; not a confirmed extra rubric or faculty acceptance.','confirm':'Required serving/distributed depth inside Saqr; assigned labs remain separate obligations.'},scope='Separate review only; no adoption of product or research changes.'))
dump('scope.json',dict(date='2026-10-21',authorization='User requested column five matched to columns three/four, clearly separating what can be shown now from missing evidence, while preserving layout and Master.',change='Replace eighty generic proof entries with specific Show now / Still missing pairs. Synchronize only eight stale repair-status rows in columns three/four and their source/summary labels to the now-completed offline audit.',affected=['index.html','build_review.py','faculty_evidence.py','current_build_status.py','practical_recommendations.py','review.json','evidence-audit.json','recommendation-audit.json','scope.json','verification.json','preview.png','show-now-evidence-baseline.json'],preserved=['Column two wording/order/bullets; fourteen weekly groups and eighty subrows','Stylesheet, column widths, fixed header and native alignment','Other seventy-two column-three/four entries','Master, course text, product code/behavior/settings/navigation','Other-chat implementation, retrieval/model controls and original public-run receipt','Research counts, budgets and release boundaries'],previousView='history/before-show-now-evidence-2026-10-21/index.html',exclusions=['Implementing recommendations or repairs','New tests of product behavior, model/HTTP calls, acquisition, mail or purchases','Proposal changes, new study arms or quality promotion','Publishing/commits/exports']))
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
base=read(OUT/'show-now-evidence-baseline.json')['files'];protected=[p for p in base if '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p]
protected += [lock['canonicalPath'],'docs/governance/reference-v2.5/SOURCE_LOCK.json','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json']
assert all(sha(ROOT/p)==base[p] for p in protected)
previous=OUT/'history/before-show-now-evidence-2026-10-21';manifest=read(previous/'manifest.json')
assert all(sha(previous/p)==v for p,v in manifest.items())
concurrent=[p for p,v in base.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
assert sha(OUT/'concept_reconciliation.py')==manifest['concept_reconciliation.py']
assert sha(OUT/'live-source-inventory.json')==manifest['live-source-inventory.json']
assert sha(OUT/'review.css')==manifest['review.css']
assert html.count('<ul class="concept-bullet">')==80 and 'alignment.js' not in html
assert all(html.count('class="advice-line '+k+'"')==80 for k in ['add','why','leave'])
assert all((ROOT/p).is_file() for p,label in SOURCES.values())
assert html.count('class="build-line"')==160 and html.count('class="build-line limit"')==160
assert html.count('<strong>Next:</strong>')==80 and '<strong>Add:</strong>' not in html
assert html.count('<strong>Show now:</strong>')==80 and html.count('<strong>Still missing:</strong>')==80
import re
extract=lambda text:dict(re.findall(r'<tr id="concept-[^"]+" data-concept="([^"]+)">(.*?)</tr>',text,re.S))
old_rows=extract((previous/'index.html').read_text());new_rows=extract(html)
assert list(old_rows)==list(new_rows)==[x['id'] for x in CONCEPTS]
cell=lambda row,kind:re.search(r'<td class="'+kind+r'"[^>]*>.*?</td>',row,re.S).group()
repair_rows={'04.06','08.06','08.09','10.02','12.02','12.03','13.02','13.03'}
assert all(cell(old_rows[k],'course-cell')==cell(new_rows[k],'course-cell') for k in old_rows)
for kind in ['current-cell','recommend-cell']:
 changed={k for k in old_rows if cell(old_rows[k],kind)!=cell(new_rows[k],kind)}
 assert changed==repair_rows,(kind,changed)
assert all(cell(old_rows[k],'show-cell')!=cell(new_rows[k],'show-cell') for k in old_rows)
repairs=read(ROOT/SOURCES['repairs'][0])
assert repairs['checks']['backend_passed']==1129 and repairs['checks']['web_passed']==586
assert repairs['new_live_collection'] is False and repairs['independent_quality_promotion'] is False
assert repairs['preservation']['new_crawl_requests']==repairs['preservation']['new_external_model_calls']==0
snapshot={k:dict(build=STATUS[k],recommendation=ADVICE[k],evidence=EVIDENCE[k]) for k in EVIDENCE}
dump('evidence-audit.json',dict(date='2026-10-21',authorization='Update column five to match the working build and worthwhile remaining recommendations.',concepts=80,weeks=14,fields=['Show now: existing code/design/recorded receipts','Still missing: exact remaining evidence; conditional experiments labelled'],principles=['A working path is not independent quality or production-readiness proof.','Offline repair verification is present; no post-repair live public run was performed.','No requirement to implement every course technique; unadopted hosting/fleet experiments are conditional.','All eighty evidence pairs map to their own concept, build status and recommendation.','Weekly Saqr references link the artifacts; no private mailbox, database or supplier identities copied.'],recordedRepairEvidence=dict(path=SOURCES['repairs'][0],sha256=sha(ROOT/SOURCES['repairs'][0]),checks=repairs['checks'],preservation=repairs['preservation'],remaining=repairs['remaining']),otherChatObserved=dict(threadId='01a14dbd-18e5-7421-aaed-0be64dcb8a2d',title='Discuss the five agents',state='Completed; four repairs implemented and audited offline.'),repairStatusRowsSynchronized=sorted(repair_rows),records=snapshot,sourceHashes={k:dict(path=p,sha256=sha(ROOT/p)) for k,(p,label) in SOURCES.items()},testProvenance='The other chat recorded 1129 backend and 586 web tests for the repair. This review ran static/HTML preservation and browser checks only; no product tests or live research were rerun.',browserCheck='Pending'))
dump('recommendation-audit.json',dict(date='2026-10-21',authorization='Necessary synchronization while matching column-five evidence to columns three/four.',previousAudit='history/before-show-now-evidence-2026-10-21/recommendation-audit.json',conceptCoverage=80,unchangedRecommendationRows=72,updatedRows=sorted(repair_rows),change='Completed offline repairs are no longer recommended for implementation or initial regression validation. Recommend only fresh current evidence, broader acceptance, outcomes and target/load proof.',otherChatRepairReceipt=SOURCES['repairs'][0],masterUnchanged=True,layoutUnchanged=True,records={k:dict(build=STATUS[k],recommendation=ADVICE[k]) for k in sorted(repair_rows)}))
dump('verification.json',dict(date='2026-10-21',tables=1,weekGroups=14,conceptSubrows=80,columns=5,directMappings=240,columnTwoWordingAndOrderPreserved=True,columnTwoBullets=80,eachBuildEntryHasCurrentStateAndGap=True,eachRecommendationHasNextWhyAndLeaveOut=True,eachEvidenceEntryHasShowNowAndStillMissing=True,evidencePairs=80,evidenceMatchedToSameConceptBuildAndRecommendation=True,repairStatusRowsSynchronized=sorted(repair_rows),otherColumnThreeFourEntriesUnchanged=72,stylesheetUnchanged=True,nativeTableAlignment=True,anchorsValid=True,sourceLinksValid=True,masterMatchesLock=True,protectedSourceFilesUnchanged=len(protected),previousViewPreserved=True,filesOutsideReviewWrittenByThisTask=[],concurrentExternalChangesObserved=concurrent,browserCheck='Pending'))
print(json.dumps(dict(weeks=14,conceptsRetained=80,evidencePairs=80,repairRowsSynchronized=8,protectedFilesUnchanged=len(protected),concurrentChanges=len(concurrent))))

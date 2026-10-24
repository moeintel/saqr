"""Render the separate two-course decision exercise; no product/proposal changes."""
from collections import Counter
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import hashlib
import json
import re
import sys
from topics import TOPICS
from plain_copy import PLAIN, EXISTING, PROPOSED, coverage_for
from row_parts import PARTS, LABELS as ROW_LABELS
from decision_groups import GROUPS

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
ORIGINAL = ROOT / 'docs/reviews/2026-10-22-course-priorities'
sys.path.insert(0, str(ORIGINAL))
from build_audit_copy import EVIDENCE as OLD_EVIDENCE

BASELINE = json.loads((OUT / 'baseline.json').read_text())
NLP = json.loads((OUT / 'nlp-syllabus.json').read_text())
AI = json.loads((ORIGINAL / 'review.json').read_text())
AI_ROWS = {c['id']:c for w in AI['weeks'] for c in w['concepts']}
LATEST_PATH = 'docs/governance/implementation/ifm-local-json-schema-2026-10-22/VERIFICATION.json'
LATEST = json.loads((ROOT / LATEST_PATH).read_text())
assert LATEST['native_e2e_pass'] is False
assert LATEST['current_review_complete'] is False
EVIDENCE = {key:value for key,value in OLD_EVIDENCE.items()}
EVIDENCE.update({
 'latest': {'label':'Current repair and recorded real test · search passed; model draft still failed', 'paths':[LATEST_PATH,'docs/reviews/2026-10-22-ifm-local-json-schema/index.html']},
 'nlp': {'label':'NLP study / fixture boundaries', 'paths':['evaluations/nlp/run.py','evaluations/nlp/README.md','docs/assessments/applied_nlp/data-card-and-annotation.md','docs/assessments/applied_nlp/methods-and-results.md']},
 'diagnostics': {'label':'Other-chat isolated controls · not a full research pass', 'paths':['docs/reviews/2026-10-22-combined-course-plan/other-chat-audit.json']},
 'documents': {'label':'Current document / extraction code', 'paths':['backend/src/saqr/integrations/documents/parser.py','backend/src/saqr/workflows/agent_documents.py','backend/src/saqr/language/extraction/commercial.py','backend/src/saqr/language/extraction/requirements.py']},
 'proposal': {'label':'Locked scope and course requirements', 'paths':[AI['master']['path'],'web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md']},
})
# The older course table remains a historical source; use current evidence here.
for record in EVIDENCE.values():
    record['paths']=[LATEST_PATH if path.endswith('agent-completion-repair-2026-10-22/VERIFICATION.json') else path for path in record['paths']]
EVIDENCE['retrieval']['paths'] += ['backend/src/saqr/storage/vector_index.py','backend/src/saqr/workflows/embedding_build.py','evaluations/research/hybrid_search.py','evaluations/research/reranking.py']
EVIDENCE['model']['paths'] += ['tests/unit/test_ifm_gateway_protocol.py','tests/unit/test_ifm_local_schema.py','tests/integration/test_ifm_local_schema_flow.py']
sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump = lambda name,value:(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
CHOICES = {'use':'Use in Saqr','class':'Try in class','later':'Later'}
RELATIONS = {'shared':'Shared topic','related':'Related scope','nlp':'NLP addition','production':'Production only'}
SHORT = {1:'NLP lifecycle',2:'Text, labels & baselines',3:'Transformers',4:'Language models',5:'Language features',6:'Generation efficiency',7:'Search & RAG',8:'Long context',9:'Quality & robustness',10:'Tools & memory',11:'Applied systems',12:'Data & annotation',13:'Model design & modalities',14:'Demo & evidence'}
rows = []
covered = set()
expected = {}
grouped_records = []
reference_records = []
MODES = {'Check':'Check existing','Class':'Class experiment','Later':'Leave for later','Finish':'Finish existing','Add':'Add missing work','Keep':'Keep as is'}


def link(url,label,external=False):
    extra=' target="_blank" rel="noopener"' if external else ''
    return '<a href="'+escape(url,quote=True)+'"'+extra+'>'+escape(label)+'</a>'


def field(key,value,tag='span',cls=''):
    return '<'+tag+' data-field="'+key+'"'+(' class="'+cls+'"' if cls else '')+'>'+escape(value)+'</'+tag+'>'


def block(label,key,value):
    return '<p class="cell-section"><strong class="cell-label label-'+key+'">'+escape(label)+'</strong> '+field(key,value)+'</p>'


def evidence(codes):
    text='<section class="build-evidence"><h5>Build evidence</h5>'
    for code in dict.fromkeys([*codes, *(['diagnostics'] if any(c in codes for c in ('latest','model','review')) else [])]):
        record=EVIDENCE[code]
        text+='<p>'+escape(record['label'])+': '+' · '.join(link('/'+path,Path(path).name,True) for path in record['paths'])+'</p>'
    return text+'</section>'



def row_percentages(row):
    parts=PARTS[row['id']]
    counts=Counter(part['status'] for part in parts)
    shares={key:counts[key]*25 for key in ROW_LABELS}
    assert len(parts)==4 and sum(shares.values())==100
    if row['choice']=='use':assert not shares['class'] and not shares['later']
    if row['choice']=='class':assert shares['class'] and not shares['add_check'] and not shares['later']
    if row['choice']=='later':assert shares['later']==100
    row['rowCoverage']={'parts':parts,'percentages':shares,'basis':'Four named parts, 25% each; component coverage, not readiness or effort'}
    result='<section class="reference-coverage"><h5>Coverage: '+str(counts['exists'])+'/4 parts · <span data-row-percentage="exists">'+str(shares['exists'])+'% present</span></h5><p class="coverage-explanation">Four listed parts, 25% each. These are component counts, not product completion or readiness.</p>'
    for key in ('add_check','class','later'):
        if shares[key]:result+='<p class="row-percent-rest" data-row-percentage="'+key+'">'+str(shares[key])+'% '+escape(ROW_LABELS[key].lower())+'</p>'
    result+='<ul>'
    for part in parts:
        result+='<li data-part-status="'+part['status']+'"><strong>'+escape(ROW_LABELS[part['status']])+'</strong> · '+escape(part['label'])+'</li>'
    return result+'</ul></section>'



def course_source(row):
    if row['course']=='nlp':
        week=NLP['weeks'][row['week']-1]
        source='<section class="course-source"><h5>Exact syllabus wording and links</h5><p><strong>Applied NLP · Week '+str(row['week'])+'</strong></p><p>'+escape(week['title'])+'</p><p>'+escape(week['lecture'])+'</p><p><strong>Lab</strong> '+escape(week['lab'])+'</p>'
        source+='<p>'+link('/'+NLP['source']+'#page='+str(week['pdfPage']),'Official syllabus · page '+str(week['pdfPage']),True)+'</p>'
        if week.get('assessmentLab'):
            source+='<p><strong>Assessment table · lab specification</strong> '+escape(week['assessmentLab'])+'</p><p>'+link('/'+NLP['source']+'#page='+str(week['assessmentLabPage']),'Assessment table · page '+str(week['assessmentLabPage']),True)+'</p>'
        for ref in row['ai']:
            a=AI_ROWS[ref]
            source+='<p><strong>Manzoor W'+ref+'</strong> '+escape(a['courseName'])+'<br>'+escape(a['courseMeaning'])+'</p>'
        return source+'</section>'
    a=AI_ROWS[row['id']]
    return '<p class="course-links">'+link('/ai-production-course-plan.html#'+a['anchor'],'Original Production course point ↗',True)+'</p>'


def original_record(row):
    cid=row['id'];values=row['fields']
    row['coverage']=coverage_for(row)
    expected.update({(cid,key):value for key,value in values.items()})
    badge=row_percentages(row)
    text='<article class="original-concept" data-concept="'+cid+'" id="'+row['anchor']+'"><div class="original-top"><p class="point-reference">'+link('#'+row['anchor'],cid)+'<span>'+escape(RELATIONS[row['relation']])+'</span></p>'+link('index.html#'+row['anchor'],'Back to table')+'</div>'+badge
    text+=field('course-title',values['course-title'],'h4','original-title')+field('course-meaning',values['course-meaning'],'p','course-meaning')+field('connection',values['connection'],'p','connection')
    text+='<section class="original-wording"><h5>Original build, recommendation and trade-off</h5>'
    for label,key in [('Original recommendation','choice'),('What exists','now'),('Missing or unproven','gap'),('Proposed action','action'),('Completion check','done')]:
        text+=block(label+':',key,values[key])
    text+='<p class="cell-section"><strong class="cell-label">Expected benefit and effort:</strong>'+field('gain',values['gain'])+' '+field('cost',values['cost'])+'</p>'
    text+='<p class="cell-section"><strong class="cell-label">Leave out and why:</strong>'+field('leave',values['leave'])+' '+field('why',values['why'])+'</p>'
    text+='</section><div class="topic-sources">'+course_source(row)+evidence(row['evidence'])+'</div></article>'
    return text


def summary_bullet(key, label, value, cls=''):
    return '<li'+(' class="'+cls+'"' if cls else '')+'><strong>'+escape(label)+'</strong> <span data-summary="'+key+'">'+escape(value)+'</span></li>'


def visible_concept(row):
    parts=PARTS[row['id']]
    present=sum(part['status']=='exists' for part in parts)
    href='concept-reference.html#'+row['anchor']
    text='<li class="course-point" id="'+row['anchor']+'" data-course-point="'+row['id']+'">'
    text+='<a class="point-coverage" href="'+href+'" title="'+escape(row['id']+': '+str(present)+' of 4 named parts present; component coverage, not product readiness.',quote=True)+'"><strong>'+str(present*25)+'%</strong><span>present</span></a>'
    text+='<span class="point-id">'+escape(row['id'])+'</span><a class="point-title" href="'+href+'">'+escape(row['fields']['course-title'])+'</a>'
    text+='<p class="point-meaning">'+escape(row['fields']['course-meaning'])+'</p>'
    if row['course']=='nlp' and row['ai']:
        text+='<p class="point-overlap">Production: '+', '.join(link('/ai-production-course-plan.html#'+AI_ROWS[ref]['anchor'],'W'+ref,True) for ref in row['ai'])+'</p>'
    return text+'</li>'


def render_body(group_id,items):
    item_map={row['id']:row for row in items}
    groups=[g for g in GROUPS if g['members'][0] in item_map]
    assert {cid for g in groups for cid in g['members']}==set(item_map)
    first=items[0]
    week_title=SHORT[first['week']] if first['course']=='nlp' else next(w['title'] for w in AI['weeks'] if w['week']==first['week'])
    course_name='Applied NLP' if first['course']=='nlp' else 'AI in Production'
    rendered=['<tbody id="'+group_id+'" data-week-start="true" data-title="'+escape(week_title,quote=True)+'" data-course="'+first['course']+'">']
    for index,group in enumerate(groups):
        members=[item_map[cid] for cid in group['members']]
        choices={row['choice'] for row in members}
        assert len(choices)==1 and len({(row['course'],row['week']) for row in members})==1
        assert ((group['mode']=='Class')==('class' in choices)) and ((group['mode']=='Later')==('later' in choices))
        grouped_records.append({**group,'course':first['course'],'week':first['week'],'canonicalRecommendation':next(iter(choices))})
        reference_records.extend(original_record(row) for row in members)
        week_cell=''
        if index==0:
            week_cell='<th class="week-cell" rowspan="'+str(len(groups))+'" scope="rowgroup"><div class="week-label"><p class="week-course">'+escape(course_name)+'</p><a class="week-number" href="#'+group_id+'"><span>WEEK</span><strong>'+str(first['week']).zfill(2)+'</strong></a><p class="week-topic">'+escape(week_title)+'</p><p class="week-count"><strong>'+str(len(groups))+'</strong> decisions<br><strong>'+str(len(items))+'</strong> course points</p></div></th>'
        concept='<h3 class="cell-lead" data-summary="title">'+escape(group['title'])+'</h3><ul class="concept-bullets">'+''.join(visible_concept(row) for row in members)+'</ul>'
        now='<ul class="decision-bullets">'+summary_bullet('now','Now:',group['now'])+summary_bullet('gap','Not yet:',group['gap'],'remaining')+'</ul>'
        plan='<strong class="action-tag action-'+group['mode'].lower()+'" data-summary="mode">'+escape(MODES[group['mode']])+'</strong><ul class="decision-bullets">'+summary_bullet('next','Next:',group['next'])+summary_bullet('check','Done when:',group['check'])+'</ul>'
        value='<ul class="decision-bullets">'+summary_bullet('value','Value:',group['value'])+summary_bullet('limit','Trade-off:',group['limit'])+'</ul>'
        rendered.append('<tr class="topic-row decision-row" data-decision-group="'+group['id']+'" data-mode="'+group['mode']+'" id="'+group['id']+'">'+week_cell+'<td class="course-cell">'+concept+'</td><td class="current-cell">'+now+'</td><td class="recommend-cell">'+plan+'</td><td class="value-cell">'+value+'</td></tr>')
    return ''.join(rendered)+'</tbody>'


sections=[]
for week in NLP['weeks']:
    items=[]
    for row in [r for r in TOPICS if r['week']==week['week']]:
        assert set(row['ai']) <= set(AI_ROWS)
        covered.update(row['ai'])
        values={'course-title':row['title'],'course-meaning':row['meaning'],'connection':row['connection'],'now':row['now'],'gap':row['gap'],'choice':CHOICES[row['choice']],'action':row['action'],'done':row['done'],'gain':row['gain'],'cost':row['cost'],'leave':row['leave'],'why':row['why']}
        values.update(PLAIN[row['id']])
        item={**row,'course':'nlp','anchor':'point-'+row['id'].lower().replace('.','-'),'fields':values}
        items.append(item);rows.append(item)
    sections.append(render_body('nlp-week-'+str(week['week']),items))

# Keep every Production point available; matched points link from the NLP rows.
for week in AI['weeks']:
    items=[]
    for row in [c for c in week['concepts'] if c['id'] not in covered]:
        values={'course-title':row['courseName'],'course-meaning':row['courseMeaning'],'connection':'This Production topic has no direct named counterpart in the stored Applied NLP syllabus. It may still matter to the product.','now':row['hasNow'],'gap':row['stillMissing'],'choice':CHOICES[row['recommendation']],'action':row['proposal']['action'],'done':row['completionCheck'],'gain':row['proposal']['value'],'cost':row['cost'],'leave':row['proposal']['leaveOut'],'why':row['proposal']['leaveWhy']}
        values.update(PLAIN[row['id']])
        item={'id':row['id'],'week':week['week'],'anchor':'production-'+row['id'].replace('.','-'),'course':'production','relation':'production','ai':[row['id']],'choice':row['recommendation'],'evidence':row['evidence'],'fields':values}
        items.append(item);rows.append(item)
    if items:
        sections.append(render_body('production-week-'+str(week['week']),items))

coverage=covered|{r['id'] for r in rows if r['course']=='production'}
assert coverage==set(AI_ROWS) and len(coverage)==80
assert len({r['id'] for r in rows})==len(rows)
assert set(PLAIN)==set(PARTS)=={r['id'] for r in rows}
assert (EXISTING | PROPOSED) <= {r['id'] for r in rows if r['choice']=='use'}
assert not EXISTING & PROPOSED
counts=Counter(r['relation'] for r in rows)
template='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Two courses, one product plan</title><link rel="stylesheet" href="review.css?v=CSS"><script src="column-resize.js" defer></script><script src="view.js" defer></script></head><body>
<header><div><p class="eyebrow">SAQR / AI IN PRODUCTION + APPLIED NLP</p><h1>Course concepts → Saqr decisions</h1></div><p class="meta">22 OCTOBER 2026<br>Proposed plan · Master and saved choices unchanged</p></header>
<nav class="reading-nav" aria-label="Jump to a course week">INDEXES</nav>
<main id="course-map">GROUP_INTRO<div class="reading-tools">COVERAGE_SUMMARY<a href="concept-reference.html#reading-notes">Recorded build &amp; reading notes</a><a href="concept-reference.html#sources">Sources &amp; limits</a><button id="reset-column-widths" type="button" title="Reset this exercise’s widths only" hidden>Reset widths</button></div>
<table aria-label="Week, course concept, current Saqr build, next step, and value"><colgroup><col class="week-col"><col class="course-col"><col class="current-col"><col class="recommend-col"><col class="value-col"></colgroup><thead><tr><th scope="col" class="week-header">Week</th><th scope="col" title="Grouped product decisions; every course point is visible and links to its full original record">Course concepts</th><th scope="col" title="Existing components followed by missing work or unproven quality">What exists</th><th scope="col" title="Explicit action: check, finish, add, class experiment or later">What to do</th><th scope="col" title="Expected buyer or operating value and the material limitation">Why it matters</th></tr></thead>SECTIONS</table>
<p class="reference-links"><a href="concept-reference.html">All original course points, coverage and evidence →</a></p></main><footer>Separate proposed exercise · Existing course-plan pages, saved choices, Master and other-chat implementation preserved.</footer></body></html>'''
def week_index(course, label, weeks, note):
    anchors=[]
    for week in weeks:
        group=course+'-week-'+str(week['week'])
        title=SHORT[week['week']] if course=='nlp' else week['title']
        description=label+' · Week '+str(week['week']).zfill(2)+' · '+title
        anchors.append('<a class="week-index-link" href="#'+group+'" title="'+escape(description,quote=True)+'" aria-label="'+escape(description,quote=True)+'">'+str(week['week']).zfill(2)+'</a>')
    return '<div class="index-row"><span class="index-label">'+label+'</span><div class="index-links">'+''.join(anchors)+'</div><span class="index-note">'+note+'</span></div>'
indexes=week_index('nlp','Applied NLP',NLP['weeks'],str(sum(g['course']=='nlp' for g in grouped_records))+' decisions · '+str(sum(r['course']=='nlp' for r in rows))+' concepts')
indexes+=week_index('production','AI in Production',[w for w in AI['weeks'] if any(r['course']=='production' and r['week']==w['week'] for r in rows)],str(sum(g['course']=='production' for g in grouped_records))+' decisions · '+str(sum(r['course']=='production' for r in rows))+' concepts')
coverage_guide='<section id="coverage-summary"><h2>How coverage is counted</h2><p>Each original concept retains <strong>four named parts, worth 25% each</strong>. The percentage in the table links to its four parts below. These are component counts, not feature completion, reliability or buyer benefit. No group percentage or average is calculated.</p><p>“Present” means the named code, document or test record exists; it does not mean the feature passed real-case tests. For Class/Later concepts, the parts describe the proposed experiment or excluded feature. Your saved choices are unchanged.</p></section>'
summary='<a href="concept-reference.html#coverage-summary">What the percentages mean</a>'


intro='<p class="grouping-intro"><strong>'+str(len(grouped_records))+' decisions · '+str(len(rows))+' course concepts retained.</strong> Read across: what exists → what to do → why. Course points and checks are visible; each concept links to its full wording and evidence.</p>'
html=template.replace('GROUP_INTRO',intro).replace('COVERAGE_SUMMARY',summary).replace('INDEXES',indexes).replace('CSS',sha(OUT/'review.css')[:12]).replace('SECTIONS',''.join(sections))
(OUT/'index.html').write_text(html)
reference_html=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Full course concept reference</title><link rel="stylesheet" href="review.css?v='+sha(OUT/'review.css')[:12]+'"></head><body class="reference-page"><header><div><p class="eyebrow">SAQR / COURSE REFERENCE</p><h1>All 98 original course points</h1></div><a href="index.html">Back to the comparison →</a></header><main>'+coverage_guide+'<section id="reading-notes"><h2>Build status and reading notes</h2><div class="orientation"><p class="related-pages"><a href="/ai-production-course-plan.html" target="_blank" rel="noopener">Full Production plan ↗</a> · <a href="/five-agents-concepts.html" target="_blank" rel="noopener">Five agents ↗</a></p><p class="main-point"><strong>Artem: does the language feature work? Manzoor: can the service run it reliably and affordably?</strong></p><p class="build-summary">Read across: what Saqr has, the next action, then its benefit and downside. Keep working parts. Class comparisons do not approve product adoption; deferred work stays outside the initial product. Benefits are expected, not measured results. Your saved decisions stay unchanged. Artem’s topics come from the official 14-week syllabus; full LMS lesson text has not been scanned.</p><p class="course-example"><strong>Example:</strong> search and reranking already run locally. Artem’s comparison checks relevance; Manzoor’s comparison checks waiting, resources and cost.</p><p class="checkpoint"><strong>Recorded build check · 22 October:</strong> the response-format repair and code checks passed. Search refresh, word/meaning search and TinyBERT ran, but the real draft still hit its output limit after 28.988 seconds. No review completed. <a href="/docs/reviews/2026-10-22-ifm-local-json-schema/index.html" target="_blank" rel="noopener">Recorded outcome ↗</a></p></div></section>'+'<section id="sources"><h2>Coverage, source wording and boundaries</h2><p>All fourteen Applied NLP syllabus weeks are represented through 47 review subdivisions. All eighty saved AI in Production points are either linked to a specific NLP row or retained as Production-specific rows. A relationship is our reasoned comparison, not a claim that either professor taught every detail or requires a particular product feature.</p><p>Applied NLP: official MAAI7601 syllabus v1.1, published 17 August 2026. The stored <a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md" target="_blank" rel="noopener">29 September student-supplied LMS notice</a> separately requires a five-section, 1–2-page proposal. The thirteen-section Master is not substituted for that course format. Manzoor’s map uses the saved signed-in 20 October scan; full Week 14 content was locked, so its final-demonstration points are limited to the public outline.</p><p>“Try in class” proposes a bounded learning comparison, not automatic product adoption. You and Manzoor confirmed planned two-GPU class work; hardware, model, engine, layout and exact experiments remain unspecified. Product deferral does not excuse assigned labs. Small task-model lab work is separate from later K2 SFT/DPO specialization and learned ACC.</p><p>Quality, elapsed time, throughput and paid cost remain separate measures. Reuse across assessments needs faculty agreement, attribution, grouped splits and retained held-out boundaries. A common permitted corpus does not merge the approved controller study with the independent NLP study or authorize new runs.</p><p>The current IFM repair waits for a complete reply and checks its required format locally. It passed 1,465 backend and 609 frontend tests, plus frontend syntax/build checks. The approved real saved-source trial still failed at its output limit after 28.988 seconds; no review completed. All three limited search-data refresh jobs completed, and word/meaning search with TinyBERT ran. Successful earlier diagnostic answers were separate tests, not a complete sourcing run. Full research completion and independent quality remain unproven. The 616 private suppliers remain Needs review and all 2,414 directory records are unchanged. <a href="other-chat-audit.json">Recorded tests and limits</a>. This page edit ran no model, collection, mailbox, purchase or training action.</p><p><a href="combined-map.json">Structured map</a> · <a href="nlp-syllabus.json">Extracted syllabus and source hash</a> · <a href="coverage.json">Point-by-point coverage</a> · <a href="verification.json">Verification</a> · <a href="flow-audit.json">98-row wording and meaning check</a></p></section>'+'<section id="original-records"><h2>Original records</h2>'+''.join(reference_records)+'</section></main></body></html>')
(OUT/'concept-reference.html').write_text(reference_html)



class Check(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.rows=[];self.values={};self.row=None;self.field=None;self.tag=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag in ('a','link','script'):self.links.append(a.get('href',a.get('src','')))
        if 'data-concept' in a:self.row=a['data-concept'];self.rows.append(self.row)
        if 'data-field' in a:
            assert self.field is None
            self.field=(self.row,a['data-field']);self.tag=tag;self.values[self.field]=''
    def handle_data(self,text):
        if self.field:self.values[self.field]+=text
    def handle_endtag(self,tag):
        if tag==self.tag:self.field=None;self.tag=None


check=Check();check.feed(html)
reference_check=Check();reference_check.feed(reference_html)
assert '<details' not in html and '<details' not in reference_html
assert html.count('data-course-point=')==98 and html.count('class="week-cell"')==26
assert len(grouped_records)==len(GROUPS)==63
assert len({cid for group in grouped_records for cid in group['members']})==98
dump('decision-groups.json',{'status':'Editorial recommendations, not personal choices or approved proposal changes','groups':grouped_records,'decisionRows':63,'canonicalConcepts':98,'canonicalMap':'combined-map.json','coverageRule':'Original per-concept four-part counts retained in the plain reference page; no group percentage or average','preservation':'Every canonical concept field and source is retained in linked, fully visible original records'})
assert reference_check.values==expected and len(reference_check.rows)==len(rows)
assert len(reference_check.ids)==len(set(reference_check.ids))
assert len(check.ids)==len(set(check.ids))
assert sha(ROOT/BASELINE['master'])==BASELINE['masterSha256']
changed=[p for p,h in BASELINE['protectedFiles'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
frozen=[p for p in BASELINE['protectedFiles'] if '/reference/' in p or '/reference-v2.5/' in p or '/COURSES/' in p or '/REQUIREMENTS/' in p or '/2026-10-22-course-priorities/' in p or '/2026-10-20-ai-hub-course-fit/' in p or p=='ai-production-course-plan.html']
assert all(p not in changed for p in frozen)
assert 'saqr.course-fit.' not in (OUT/'column-resize.js').read_text()
assert 'saqr.course-priorities.' not in (OUT/'column-resize.js').read_text()
coverage={cid:{'course':AI_ROWS[cid]['courseName'],'nlpReferences':[r['id'] for r in TOPICS if cid in r['ai']],'productionRow':'production-'+cid.replace('.','-') if cid not in covered else None} for cid in AI_ROWS}
if '--layout-only' not in sys.argv:dump('coverage.json',{'aiProductionPoints':coverage,'nlpWeeks':{str(w['week']):[r['id'] for r in TOPICS if r['week']==w['week']] for w in NLP['weeks']},'aiPoints':80,'nlpReviewPoints':len(TOPICS),'relationshipCounts':dict(counts)})
source_paths={p for r in EVIDENCE.values() for p in r['paths']}|{NLP['source'],'AGENTS.md','docs/architecture.md','docs/reviews/2026-10-22-course-priorities/review.json'}
assert all((ROOT/p).is_file() for p in source_paths)
if '--editorial-only' in sys.argv:
    previous_map=json.loads((OUT/'combined-map.json').read_text())
    editorial_source_fingerprints=previous_map['sourceFingerprints']
    for old,new in zip(previous_map['rows'],rows):
        assert all(old[key]==new[key] for key in ('id','week','anchor','course','relation','ai','choice','evidence'))
        assert all(old['fields'][key]==new['fields'][key] for key in ('course-title','choice'))
if '--layout-only' not in sys.argv:dump('combined-map.json',{'status':'Separate proposed exercise; no personal decisions or proposal changes applied','sources':{'nlp':NLP,'production':{'path':'docs/reviews/2026-10-22-course-priorities/review.json','sourceScan':'docs/reviews/2026-10-20-ai-hub-course-fit/live-source-inventory.json'},'build':LATEST_PATH},'master':AI['master'],'rows':rows,'editorialNote':'All 98 rows checked against active source and latest completed saved-source test; ongoing diagnostics are not promoted; row percentages count four listed parts, not measured product completion or effort','rowPercentageMethod':{'partsPerRow':4,'weightPercent':25,'labels':ROW_LABELS,'meaning':'Explicit part counts within each row, not overall completion, measured quality or effort'},'sourceFingerprints':editorial_source_fingerprints if '--editorial-only' in sys.argv else {p:sha(ROOT/p) for p in sorted(source_paths)},'pending':['Moe’s adoption decisions','Exact two-GPU class setup','Independent authentic language/retrieval results','Successful current research review','Faculty assessment/reuse agreement']})
if '--layout-only' in sys.argv:
    assert rows == json.loads((OUT/'combined-map.json').read_text())['rows']
dump('verification.json',{'status':'Static checks passed; browser checks pending','nlpWeeks':14,'nlpConcepts':len(TOPICS),'aiProductionPointsCovered':80,'decisionRows':len(grouped_records),'retainedConcepts':len(rows),'renderedFields':len(expected),'relationships':dict(counts),'masterExact':True,'protectedFilesExact':len(BASELINE['protectedFiles'])-len(changed),'concurrentChangesNotWrittenByThisTask':changed,'filesWrittenOutsideNewReview':[],'noRuntimeModelOrCollectionAction':True,'noSavedChoicesChanged':True})
for doc in (check,reference_check):
    for url in doc.links:
        parsed=urlsplit(url)
        if parsed.scheme:continue
        if not parsed.path:
            assert parsed.fragment in doc.ids,url
        else:
            path=ROOT/parsed.path.lstrip('/') if parsed.path.startswith('/') else OUT/parsed.path
            assert path.is_file(),url
            if path.parent==OUT and path.name in ('index.html','concept-reference.html') and parsed.fragment:
                target=check if path.name=='index.html' else reference_check
                assert parsed.fragment in target.ids,url
print(json.dumps({'nlpWeeks':14,'nlpConcepts':len(TOPICS),'aiPoints':80,'decisionRows':len(grouped_records),'concepts':len(rows),'fields':len(expected),'relationships':dict(counts),'protectedChanges':changed}))

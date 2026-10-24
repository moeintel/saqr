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
from build_status_2026_10_23 import ROWS as BUILD_STATUS

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
ORIGINAL = ROOT / 'docs/reviews/2026-10-22-course-priorities'
sys.path.insert(0, str(ORIGINAL))
from build_audit_copy import EVIDENCE as OLD_EVIDENCE

BASELINE = json.loads((OUT / 'baseline.json').read_text())
NLP = json.loads((OUT / 'nlp-syllabus.json').read_text())
AI = json.loads((ORIGINAL / 'review.json').read_text())
AI_ROWS = {c['id']:c for w in AI['weeks'] for c in w['concepts']}
ICONS = json.loads((OUT / 'topic-icons.json').read_text())
APPLICATION_PLAN = json.loads((OUT / 'course-application-copy.json').read_text())
THREE_BAND_PLAN = json.loads((OUT / 'three-band-copy.json').read_text())
DECISION_COPY = json.loads((OUT / 'decision-copy-2026-10-23.json').read_text())
LATEST_PATH = 'docs/governance/implementation/keyed-quote-repair-2026-10-22/VERIFICATION.json'
CONTINUATION_PATH = 'docs/governance/implementation/keyed-quote-repair-2026-10-22/RECOVERY_VERIFICATION_2026-10-23.json'
LATEST = json.loads((ROOT / LATEST_PATH).read_text())
assert LATEST['native_saved_only_functional_pass'] is False
assert LATEST['complete_current_review'] is False
CONTINUATION=json.loads((ROOT/CONTINUATION_PATH).read_text())
assert CONTINUATION['actual_e2e_pass'] is False and not CONTINUATION['review']['complete']
EVIDENCE = {key:value for key,value in OLD_EVIDENCE.items()}
EVIDENCE.update({
 'latest': {'label':'23 October snapshot · draft/recovery passed; complete review failed after timeout', 'paths':[LATEST_PATH,'docs/governance/implementation/keyed-quote-repair-2026-10-22/OBSERVED_FAILURE.json',CONTINUATION_PATH,'docs/reviews/2026-10-22-keyed-quote-repair/index.html','docs/reviews/2026-10-22-combined-course-plan/build-snapshot-2026-10-23.json','AGENTS.md']},
 'nlp': {'label':'NLP study / fixture boundaries', 'paths':['evaluations/nlp/run.py','evaluations/nlp/README.md','docs/assessments/applied_nlp/data-card-and-annotation.md','docs/assessments/applied_nlp/methods-and-results.md']},
 'diagnostics': {'label':'Latest completed other-chat result · not a full research pass', 'paths':['docs/reviews/2026-10-22-combined-course-plan/build-snapshot-2026-10-23.json',CONTINUATION_PATH]},
 'documents': {'label':'Current document / extraction code', 'paths':['backend/src/saqr/integrations/documents/parser.py','backend/src/saqr/workflows/agent_documents.py','backend/src/saqr/language/extraction/commercial.py','backend/src/saqr/language/extraction/requirements.py']},
 'proposal': {'label':'Locked scope and course requirements', 'paths':[AI['master']['path'],'web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md']},
})
# The older course table remains a historical source; use current evidence here.
for record in EVIDENCE.values():
    record['paths']=[LATEST_PATH if path.endswith('agent-completion-repair-2026-10-22/VERIFICATION.json') else path for path in record['paths']]
EVIDENCE['retrieval']['paths'] += ['backend/src/saqr/storage/vector_index.py','backend/src/saqr/workflows/embedding_build.py','evaluations/research/hybrid_search.py','evaluations/research/reranking.py']
EVIDENCE['model']['paths'] += ['tests/unit/test_ifm_gateway_protocol.py','tests/unit/test_ifm_local_schema.py','tests/integration/test_ifm_local_schema_flow.py','tests/integration/test_keyed_quote_candidates.py','tests/integration/test_bounded_review_selection.py']
sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump = lambda name,value:(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
CHOICES = {'use':'Use in Saqr','class':'Try in class','later':'Later'}
RELATIONS = {'shared':'Shared topic','related':'Related scope','nlp':'NLP addition','production':'Production only'}
SHORT = {1:'NLP lifecycle',2:'Text, labels & baselines',3:'Transformers',4:'Language models',5:'Language features',6:'Generation efficiency',7:'Search & RAG',8:'Long context',9:'Quality & robustness',10:'Tools & memory',11:'Applied systems',12:'Data & annotation',13:'Model design & modalities',14:'Demo & evidence'}
rows = []
covered = set()
expected = {}
supporting_notes = []


def link(url,label,external=False):
    extra=' target="_blank" rel="noopener"' if external else ''
    return '<a href="'+escape(url,quote=True)+'"'+extra+'>'+escape(label)+'</a>'


def field(key,value,tag='span',cls=''):
    return '<'+tag+' data-field="'+key+'"'+(' class="'+cls+'"' if cls else '')+'>'+escape(value)+'</'+tag+'>'


SCAN_TERMS = re.compile(r'(?<!\w)(Artem(?:[’\']s)?|Manzoor(?:[’\']s)?|BM25(?: word search)?|word/meaning(?:/combined-search| search)|hybrid search|protected vector data|vector(?:-build checks| search)|meaning-search model|real-model comparison scripts|TinyBERT|ONNX Runtime|Model Service|full-source review|quotation checks|Outlook|CPU/RAM|GPU|K2|SFT/DPO)(?!\w)',re.IGNORECASE)


def scan_text(text):
    result='';start=0
    for match in SCAN_TERMS.finditer(text):
        professor=' professor-artem' if match.group().lower().startswith('artem') else ' professor-manzoor' if match.group().lower().startswith('manzoor') else ''
        result+=escape(text[start:match.start()])+'<strong class="scan-term'+professor+'">'+escape(match.group())+'</strong>'
        start=match.end()
    return result+escape(text[start:])



def point_field(key,value,status=False):
    # Preserve every character; split sentences and semicolon-separated statements.
    prefix=''
    text=value
    if status:
        for label in ('Works locally:', 'Implemented:', 'Class test pending:', 'Deferred:', 'Planned, not complete:'):
            if text.startswith(label):
                prefix='<strong class="status-prefix">'+escape(label)+'</strong>'
                text=text[len(label):]
                leading=re.match(r'\s*',text).group()
                prefix+=escape(leading)
                text=text[len(leading):]
                break
    parts=re.split(r'(?<=[.!?])(\s+)(?=[A-Z])|(?<=;)(\s+)',text)
    # Alternating regex branches can yield None separators; keep the exact spaces.
    parts=[part for part in parts if part is not None]
    items=''
    for i in range(0,len(parts),2):
        items+='<li>'+scan_text(parts[i])+'</li>'
        if i+1<len(parts):items+=escape(parts[i+1])
    return '<div data-field="'+key+'" class="field-outline">'+prefix+'<ul class="sub-bullets">'+items+'</ul></div>'



def course_connection(value):
    # Keep the exact sentence and its source order; never invent a professor's claim.
    names=list(re.finditer(r'\b(?:Artem|Manzoor)(?:[’\']s)?\b',value))
    cuts=[0]
    for previous,current in zip(names,names[1:]):
        if previous.group().lower().startswith(current.group().lower().split('’')[0].split("'")[0]):
            continue
        between=value[previous.end():current.start()]
        separators=list(re.finditer(r'(?<=[.!?;])\s+',between))
        conjunctions=list(re.finditer(r'\s+(?=and\s+)',between))
        if separators:cut=previous.end()+separators[-1].end()
        elif conjunctions:cut=previous.end()+conjunctions[-1].start()
        else:cut=current.start()
        if cut>cuts[-1]:cuts.append(cut)
    cuts.append(len(value))
    items=''
    for start,end in zip(cuts,cuts[1:]):
        text=value[start:end]
        kind=' professor-row-artem' if re.search(r'\bArtem',text) else ' professor-row-manzoor' if re.search(r'\bManzoor',text) else ' shared-course-row'
        items+='<li class="course-point'+kind+'">'+scan_text(text)+'</li>'
    return '<div data-field="connection" class="field-outline"><ul class="course-points">'+items+'</ul></div>'


def point_group(label,key,value):
    return '<section class="cell-section"><strong class="cell-label label-'+key+'">'+escape(label)+'</strong> '+point_field(key,value)+'</section>'


def artwork(row):
    # Every course topic has an explicit semantic mapping, never a keyword fallback.
    name=ICONS['topics'][row['id']]['icon']
    symbol=ICONS['symbols'][name]
    viewport=' '.join(str(n) for n in symbol['viewBox'])
    width,height=ICONS['dimensions']
    return '<svg class="topic-icon concept-art" data-topic-icon="'+name+'" viewBox="'+viewport+'" width="40" height="40" aria-hidden="true" focusable="false"><image href="'+ICONS['atlas']+'" width="'+str(width)+'" height="'+str(height)+'"/></svg>'


def evidence(codes):
    text='<section class="work-detail build-evidence"><h4>Evidence</h4><ul class="source-list">'
    for code in dict.fromkeys([*codes, *(['diagnostics'] if any(c in codes for c in ('latest','model','review')) else [])]):
        record=EVIDENCE[code]
        text+='<li>'+escape(record['label'])+': '+' · '.join(link('/'+path,Path(path).name,True) for path in record['paths'])+'</li>'
    return text+'</ul></section>'



def row_percentages(row):
    parts=PARTS[row['id']]
    counts=Counter(part['status'] for part in parts)
    shares={key:counts[key]*25 for key in ROW_LABELS}
    assert len(parts)==4 and sum(shares.values())==100
    if row['choice']=='use':assert not shares['class'] and not shares['later']
    if row['choice']=='class':assert shares['class'] and not shares['add_check'] and not shares['later']
    if row['choice']=='later':assert shares['later']==100
    row['rowCoverage']={'parts':parts,'percentages':shares,'basis':'Four named parts, 25% each; component coverage, not readiness or effort'}
    badge='<a class="coverage-badge" style="--coverage:'+str(shares['exists'])+'%" href="#coverage-'+row['anchor']+'" aria-label="'+escape(row['id']+': '+str(shares['exists'])+'% present; four-part coverage below.',quote=True)+'" title="Four mapped parts, 25% each; component coverage, not production readiness."><strong data-row-percentage="exists">'+str(shares['exists'])+'%</strong></a>'
    result='<section class="row-coverage row-parts" id="coverage-'+row['anchor']+'"><p class="coverage-explanation">Four listed parts, 25% each. This counts the named parts present, not product completion or readiness.</p>'
    for key in ('add_check','class','later'):
        if shares[key]:result+='<p class="row-percent-rest" data-row-percentage="'+key+'">'+str(shares[key])+'% '+escape(ROW_LABELS[key].lower())+'</p>'
    result+='<ul>'
    for part in parts:
        result+='<li data-part-status="'+part['status']+'"><strong>'+escape(ROW_LABELS[part['status']])+'</strong> · '+escape(part['label'])+'</li>'
    return badge,result+'</ul></section>'



def render_body(group_id,items):
    rendered=[]
    first_row=items[0]
    week_title=SHORT[first_row['week']] if first_row['course']=='nlp' else next(w['title'] for w in AI['weeks'] if w['week']==first_row['week'])
    course_name='Applied NLP' if first_row['course']=='nlp' else 'AI in Production'
    rendered.append('<tbody id="'+group_id+'" data-week-start="true" data-title="'+escape(week_title,quote=True)+'" data-course="'+first_row['course']+'">')
    for index,row in enumerate(items):
        cid=row['id']; values=row['fields']
        # Reframe this review only; retain the exact prior build/evidence wording.
        row['recordedFields']=dict(values)
        application=APPLICATION_PLAN['rows'][cid]
        prefix=values['now'].split(':',1)[0]+': '
        values.update({'now':prefix+application['application'], 'leave':application['excludedConcept'], 'why':application['exclusionReason']})
        values.update(THREE_BAND_PLAN['rows'][cid])
        assert set(DECISION_COPY['rows'][cid]) <= {'gain','cost','leave','why'}
        values.update(DECISION_COPY['rows'][cid])
        row['exclusionType']=application['exclusionType']
        row['coverage']=coverage_for(row)
        expected.update({(cid,key):value for key,value in values.items()})
        # A visible heading alias does not revise recommendation IDs or saved decisions.
        display_choice='My next step' if row['choice']=='use' else CHOICES[row['choice']]
        expected[(cid,'choice')]=display_choice
        meta='<p class="point-reference">'+link('#'+row['anchor'],cid)+'</p>'
        badge,coverage_notes=row_percentages(row)
        courses='<div class="concept-body">'+artwork(row)+'<div class="concept-text"><div class="concept-heading">'+field('course-title',values['course-title'],'h3','cell-lead')+'</div>'
        courses+='<section class="concept-explanation">'+field('course-meaning',values['course-meaning'],'p','course-meaning')+'</section></div></div>'
        focus='<div class="course-focus">'+course_connection(values['connection'])+'</div>'
        source=''
        refs=''
        if row['course']=='nlp':
            refs=''.join(link('/ai-production-course-plan.html#concept-'+ref.replace('.','-'),('W' if index==0 else '')+'.'.join(str(int(n)) for n in ref.split('.')),True).replace('<a ', '<a title="AI in Production · W'+ref+'" aria-label="AI in Production point W'+ref+'" ',1) for index,ref in enumerate(row['ai']))
            if not refs:focus+='<p class="cross-reference">No direct Production counterpart in this map.</p>'
            week=NLP['weeks'][row['week']-1]
            source='<section class="work-detail course-source"><h4>Course wording &amp; links</h4><p><strong>Applied NLP · Week '+str(row['week'])+'</strong></p><p>'+escape(week['title'])+'</p><p>'+escape(week['lecture'])+'</p><p><strong>Lab</strong> '+escape(week['lab'])+'</p>'
            source+='<p>'+link('/'+NLP['source']+'#page='+str(week['pdfPage']),'Official syllabus · page '+str(week['pdfPage']),True)+'</p>'
            if week.get('assessmentLab'):
                source+='<p><strong>Assessment table · lab specification</strong> '+escape(week['assessmentLab'])+'</p><p>'+link('/'+NLP['source']+'#page='+str(week['assessmentLabPage']),'Assessment table · page '+str(week['assessmentLabPage']),True)+'</p>'
            for ref in row['ai']:
                a=AI_ROWS[ref]
                source+='<p><strong>Manzoor W'+ref+'</strong> '+escape(a['courseName'])+'<br>'+escape(a['courseMeaning'])+'</p>'
            source+='</section>'
        else:
            a=AI_ROWS[cid]
            source='<section class="work-detail course-source"><h4>Course link</h4><p>'+link('/ai-production-course-plan.html#'+a['anchor'],'Production source row ↗',True)+'</p></section>'
        source_label='Course wording & links' if row['course']=='nlp' else 'Course link'
        note_id='notes-'+row['anchor']
        evidence_id='evidence-'+row['anchor']
        course_links='<span class="topic-links">'+('<span class="course-point-links">'+refs+'</span>' if refs else '')+link('#'+note_id,'Course').replace('<a ', '<a title="'+escape(source_label,quote=True)+'" ',1)+link('#'+evidence_id,'Evidence')+'</span>'
        ref_count=len(row['ai']) if row['course']=='nlp' else 0
        density=' footer-many-refs' if ref_count>3 else ' footer-multiple-refs' if ref_count>1 else ''
        metadata_footer='<div class="concept-footer'+density+'">'+meta+course_links+badge+'</div>'
        note_context='<p class="topic-note-context"><span class="relation-label">'+escape(RELATIONS[row['relation']])+'</span> · '+str(row['rowCoverage']['percentages']['exists'])+'% applied in Saqr</p>'
        note='<article class="topic-note" id="'+note_id+'" data-note-for="'+cid+'" data-week-group="'+group_id+'"><h3>'+link('#'+row['anchor'],cid+' · '+values['course-title'])+'</h3>'+note_context+'<div class="note-columns">'+coverage_notes+'<div class="topic-sources">'+source+'</div>'+evidence(row['evidence']).replace('<section class=', '<section id="'+evidence_id+'" class=',1)+'</div></article>'
        supporting_notes.append(note)
        current='<div class="cell-notes structured-notes">'+point_field('now',values['now'],status=True)+'</div>'
        pending='<div class="cell-notes structured-notes pending-block">'+point_group('Pending or unproven:','gap',values['gap'])+'</div>'
        plan='<section class="action-group action-'+row['choice']+'">'+field('choice',display_choice,'strong','decision-title choice-'+row['choice'])+'<div class="cell-notes">'+point_field('action',values['action'])+'</div></section>'
        value='<section class="exclusion-body exclusion-'+row['exclusionType']+'"><strong class="omission-heading">Deliberately leave out</strong>'+field('leave',values['leave'],'strong','excluded-concept')+'</section>'
        benefit='<div class="cell-notes tradeoff-notes"><ul class="pros-cons" aria-label="Benefit and cost of the next addition or test"><li><strong class="tradeoff-pro">Benefit of this step</strong> '+field('gain',values['gain'])+'</li><li><strong class="tradeoff-con">Cost / risk</strong> '+field('cost',values['cost'])+'</li></ul></div>'
        reason='<div class="cell-notes"><strong class="band-heading">Why</strong>'+point_field('why',values['why'])+'</div>'
        check_step='<div class="cell-notes plan-completion"><strong class="band-heading">Done when</strong>'+point_field('done',values['done'])+'</div>'
        revisit_label='Keep this limit' if row['exclusionType']=='keep' else 'Adopt only if' if row['exclusionType']=='class' else 'Revisit when'
        revisit='<div class="cell-notes plan-boundary"><strong class="band-heading">'+revisit_label+'</strong>'+point_field('revisit',values['revisit'])+'</div>'
        week_cell=''
        if index==0:
            week_cell='<th class="week-cell" rowspan="'+str(len(items)*2)+'" scope="rowgroup"><div class="week-label"><p class="week-course">'+escape(course_name)+'</p>\n<a href="#'+group_id+'" aria-label="'+escape(course_name+' week '+str(row['week']),quote=True)+'"><span>Week </span><strong>'+str(row['week']).zfill(2)+'</strong></a>\n<p class="week-topic">'+escape(week_title)+'</p>\n<p class="week-count">'+str(len(items))+' topics</p></div></th>'
        decision='<div class="decision-brief"><section class="plan-brief addition-decision">'+plan+benefit+check_step+'</section><section class="omission-decision">'+value+reason+revisit+'</section></div>'
        body='<tr class="topic-row" id="'+row['anchor']+'" data-concept="'+cid+'" data-week-group="'+group_id+'" data-course="'+row['course']+'" data-relation="'+row['relation']+'" data-choice="'+row['choice']+'" data-build-status="'+row['buildStatus']+'">'+week_cell+'<td class="course-cell merged-course-cell" rowspan="2">'+courses+focus+metadata_footer+'</td><td class="current-cell">'+current+'</td><td class="recommend-cell merged-plan-cell unified-plan-cell decision-cell" rowspan="2" colspan="2">'+decision+'</td></tr>'
        footer='<tr class="topic-subrow topic-band-end" data-topic="'+cid+'"><td class="current-cell">'+pending+'</td></tr>'
        rendered.append(body+footer)
    return ''.join(rendered)+'</tbody>'


sections=[]
for week in NLP['weeks']:
    items=[]
    for row in [r for r in TOPICS if r['week']==week['week']]:
        assert set(row['ai']) <= set(AI_ROWS)
        covered.update(row['ai'])
        values={'course-title':row['title'],'course-meaning':row['meaning'],'connection':row['connection'],'now':row['now'],'gap':row['gap'],'choice':CHOICES[row['choice']],'action':row['action'],'done':row['done'],'gain':row['gain'],'cost':row['cost'],'leave':row['leave'],'why':row['why']}
        values.update(PLAIN[row['id']])
        values.update(BUILD_STATUS[row['id']]['fields'])
        item={**row,'course':'nlp','anchor':'point-'+row['id'].lower().replace('.','-'),'fields':values}
        item['buildStatus']=BUILD_STATUS[row['id']]['status']
        if row['id'] in {'N12.02','02.05','04.01','08.04','10.05','11.01','11.03','11.05'}:
            item['evidence']=list(dict.fromkeys([*item['evidence'],'latest']))
        items.append(item);rows.append(item)
    sections.append(render_body('nlp-week-'+str(week['week']),items))

# Keep every Production point available; matched points link from the NLP rows.
for week in AI['weeks']:
    items=[]
    for row in [c for c in week['concepts'] if c['id'] not in covered]:
        values={'course-title':row['courseName'],'course-meaning':row['courseMeaning'],'connection':'This Production topic has no direct named counterpart in the stored Applied NLP syllabus. It may still matter to the product.','now':row['hasNow'],'gap':row['stillMissing'],'choice':CHOICES[row['recommendation']],'action':row['proposal']['action'],'done':row['completionCheck'],'gain':row['proposal']['value'],'cost':row['cost'],'leave':row['proposal']['leaveOut'],'why':row['proposal']['leaveWhy']}
        values.update(PLAIN[row['id']])
        values.update(BUILD_STATUS[row['id']]['fields'])
        item={'id':row['id'],'week':week['week'],'anchor':'production-'+row['id'].replace('.','-'),'course':'production','relation':'production','ai':[row['id']],'choice':row['recommendation'],'evidence':row['evidence'],'fields':values}
        item['buildStatus']=BUILD_STATUS[row['id']]['status']
        if row['id'] in {'N12.02','02.05','04.01','08.04','10.05','11.01','11.03','11.05'}:
            item['evidence']=list(dict.fromkeys([*item['evidence'],'latest']))
        items.append(item);rows.append(item)
    if items:
        sections.append(render_body('production-week-'+str(week['week']),items))

coverage=covered|{r['id'] for r in rows if r['course']=='production'}
assert coverage==set(AI_ROWS) and len(coverage)==80
assert len({r['id'] for r in rows})==len(rows)
assert set(PLAIN)==set(PARTS)==set(BUILD_STATUS)=={r['id'] for r in rows}
assert set(ICONS['topics'])=={r['id'] for r in rows}
assert set(APPLICATION_PLAN['rows'])=={r['id'] for r in rows}
assert set(THREE_BAND_PLAN['rows'])=={r['id'] for r in rows}
assert set(DECISION_COPY['rows'])=={r['id'] for r in rows}
assert (OUT/ICONS['atlas']).is_file()
assert (EXISTING | PROPOSED) <= {r['id'] for r in rows if r['choice']=='use'}
assert not EXISTING & PROPOSED
counts=Counter(r['relation'] for r in rows)
template='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Two courses, one product plan</title><link rel="stylesheet" href="review.css?v=CSS"><script src="column-resize.js?v=RESIZE_JS" defer></script><script src="view.js?v=VIEW_JS" defer></script></head><body>
<header><div><p class="eyebrow">SAQR / AI IN PRODUCTION + APPLIED NLP</p><h1>From the courses to Saqr</h1></div><p class="meta">23 OCTOBER 2026<br>Proposed plan · Master and saved choices unchanged</p></header>
<nav class="reading-nav" aria-label="Jump to a course week">INDEXES</nav>
<main id="course-map">
<table aria-label="Week, course concept, how I apply it in Saqr, and my plan and boundaries"><colgroup><col class="week-col"><col class="course-col"><col class="current-col"><col class="recommend-col"><col class="value-col"></colgroup><thead><tr><th scope="col" class="week-header">Week</th><th scope="col" title="Course concept, plain explanation and links between the courses">Course concept</th><th scope="col" title="My application of the concept, with recorded build status and remaining gaps">How I apply it in Saqr</th><th scope="col" colspan="2" title="My next action, Pros and Cons, what I leave out and why, and the checks for completion or later adoption">Add / test next · leave out &amp; why</th></tr></thead>SECTIONS</table><div class="reading-tools"><a href="#coverage-summary">What the row percentages mean</a><a href="#reading-notes">Build status and reading notes</a><button id="reset-column-widths" type="button" title="Reset this exercise’s widths only" hidden>Reset widths</button></div><div class="reading-guides">COVERAGE_SUMMARY<details class="reading-notes" id="reading-notes"><summary>Build status and reading notes</summary><div class="orientation"><p class="related-pages"><a href="/ai-production-course-plan.html" target="_blank" rel="noopener">Full Production plan ↗</a> · <a href="/five-agents-concepts.html" target="_blank" rel="noopener">Five agents ↗</a></p><p class="main-point"><strong>Artem: does the language feature work? Manzoor: can the service run it reliably and affordably?</strong></p><p class="build-summary">Each topic keeps its course concept and current application beside one plan and boundaries column. The merged column has two compact lanes: the specific next addition or test, its benefit/cost and completion checks; and the named deliberate omission, its reason and adoption or revisit condition. Benefits describe the proposed step, not the whole course concept. Column 2 retains every mapped concept and its source links. Column 3 separates what exists from what remains unbuilt or unproven. Green headings identify local/implemented work; orange headings identify pending or unproven work. No color establishes production readiness. “Core kept” means I am keeping the concept, rather than inventing an exclusion. “Partly used” names the part I do not need now. “Class test only” separates learning from product adoption; “Deferred from Saqr” stays outside the initial product. Build descriptions retain the recorded 23 October snapshot; this wording update is not a new implementation audit. “Works locally” identifies exercised components; “Implemented” does not establish a complete live service. Planned work and benefits remain unproven and do not change saved decisions. Artem’s topics come from the official 14-week syllabus; full LMS lesson text has not been scanned.</p><p class="course-example"><strong>Example:</strong> I already use local hybrid search and TinyBERT. I plan to test relevance and full cost; I am not adding another search platform or ranking stage before that evidence exists.</p><p class="checkpoint"><strong>Recorded build snapshot · 23 October:</strong> local hybrid search and TinyBERT have run. Drafting, quotation checks and accounting recovery passed. Review reached 24 of 33 items; the next model request timed out at 60 seconds. Nine items, both full source scans and any correction/re-review remain unfinished. The report stays Blocked/provisional; independent quality remains unproven. <a href="/docs/reviews/2026-10-22-keyed-quote-repair/index.html#accounting-recovery-result-2026-10-23" target="_blank" rel="noopener">Recorded outcome ↗</a></p></div></details></div>TOPIC_NOTES
<details id="sources"><summary>Coverage, source wording and boundaries</summary><p>All fourteen Applied NLP syllabus weeks are represented through 47 review subdivisions. All eighty saved AI in Production points are either linked to a specific NLP row or retained as Production-specific rows. A relationship is our reasoned comparison, not a claim that either professor taught every detail or requires a particular product feature.</p><p>Applied NLP: official MAAI7601 syllabus v1.1, published 17 August 2026. The stored <a href="/web/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/applied-nlp-project-proposal-lms-2026-09-29.md" target="_blank" rel="noopener">29 September student-supplied LMS notice</a> separately requires a five-section, 1–2-page proposal. The thirteen-section Master is not substituted for that course format. Manzoor’s map uses the saved signed-in 20 October scan; full Week 14 content was locked, so its final-demonstration points are limited to the public outline.</p><p>“Try in class” proposes a bounded learning comparison, not automatic product adoption. You and Manzoor confirmed planned two-GPU class work; hardware, model, engine, layout and exact experiments remain unspecified. Product deferral does not excuse assigned labs. Small task-model lab work is separate from later K2 SFT/DPO specialization and learned ACC.</p><p>Quality, elapsed time, throughput and paid cost remain separate measures. Reuse across assessments needs faculty agreement, attribution, grouped splits and retained held-out boundaries. A common permitted corpus does not merge the approved controller study with the independent NLP study or authorize new runs.</p><p>Previously recorded code checks passed 1,516 backend and 609 frontend tests, plus syntax/build; this table audit ran no product test or model. A newer native draft passed schema/quotation checks in 120.416 seconds and produced two provisional public candidates and three findings. The earlier JSON-rejected review batch passed on an approved continuation. Audited accounting recovery preserved all prior records; the next review request timed out at 60.016 seconds before response headers. Review remains incomplete at 24 of 33 material items, including two unsupported explanations; both full source scans and any correction/re-review remain unfinished. The report is Blocked/provisional. No server-side cause, independent quality or production readiness is established. Hybrid/applied TinyBERT remain on for the local trial; collection is stopped. All 616 private Needs review suppliers and 2,414 imported records remain unchanged. Live Outlook operation and the two-GPU class results are still planned/unvalidated. <a href="build-snapshot-2026-10-23.json">Current recorded tests and limits</a>. This update ran no model, collection, mailbox, purchase or training action.</p><p><a href="combined-map.json">Structured map</a> · <a href="nlp-syllabus.json">Extracted syllabus and source hash</a> · <a href="coverage.json">Point-by-point coverage</a> · <a href="verification.json">Verification</a> · <a href="flow-audit.json">98-row wording and meaning check</a></p></details></main><footer>Separate proposed exercise · Existing course-plan pages, saved choices, Master and other-chat implementation preserved.</footer></body></html>'''
def week_index(course, label, weeks, note):
    anchors=[]
    for week in weeks:
        group=course+'-week-'+str(week['week'])
        title=SHORT[week['week']] if course=='nlp' else week['title']
        description=label+' · Week '+str(week['week']).zfill(2)+' · '+title
        anchors.append('<a class="week-index-link" href="#'+group+'" title="'+escape(description,quote=True)+'" aria-label="'+escape(description,quote=True)+'">'+str(week['week']).zfill(2)+'</a>')
    return '<div class="index-row"><span class="index-label">'+label+'</span><div class="index-links">'+''.join(anchors)+'</div><span class="index-note">'+note+'</span></div>'
indexes=week_index('nlp','Applied NLP',NLP['weeks'],'47 topics · overlaps included')
indexes+=week_index('production','AI in Production',[w for w in AI['weeks'] if any(r['course']=='production' and r['week']==w['week'] for r in rows)],'51 additional topics')
summary='<details id="coverage-summary" class="coverage-summary row-percentage-guide"><summary>What the row percentages mean</summary><p>Each row lists <strong>4 named parts, worth 25% each</strong>. Its percentages show which listed parts are present, need adding/checking, belong to a class test, or are left out. Select a concept’s percentage to see the four parts.</p><p class="coverage-note">“Present” means the named code, document or test record exists; it does not mean the feature passed real-case tests. Counting these four items does not measure how complete, ready or difficult the product is. For Class/Later rows, the parts describe the proposed experiment or excluded feature, not everything Saqr already has. Your saved choices are unchanged.</p></details>'

html=template.replace('COVERAGE_SUMMARY',summary).replace('INDEXES',indexes).replace('CSS',sha(OUT/'review.css')[:12]).replace('VIEW_JS',sha(OUT/'view.js')[:12]).replace('RESIZE_JS',sha(OUT/'column-resize.js')[:12]).replace('SECTIONS',''.join(sections)).replace('TOPIC_NOTES','<section class="all-topic-notes" id="topic-notes"><h2>Course wording &amp; links · Evidence</h2>'+''.join(supporting_notes)+'</section>')
# Supporting text stays in normal document flow; nothing requires expansion.
html=re.sub(r'<details([^>]*)>',r'<section\1>',html).replace('</details>','</section>')
html=re.sub(r'<summary([^>]*)>',r'<h4\1>',html).replace('</summary>','</h4>')
assert '<details' not in html
(OUT/'index.html').write_text(html)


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
assert check.values==expected and len(check.rows)==len(rows)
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
    editorial_source_fingerprints={**previous_map['sourceFingerprints'],'docs/reviews/2026-10-22-combined-course-plan/course-application-copy.json':sha(OUT/'course-application-copy.json'),'docs/reviews/2026-10-22-combined-course-plan/three-band-copy.json':sha(OUT/'three-band-copy.json'),'docs/reviews/2026-10-22-combined-course-plan/decision-copy-2026-10-23.json':sha(OUT/'decision-copy-2026-10-23.json')}
    for old,new in zip(previous_map['rows'],rows):
        assert all(old[key]==new[key] for key in ('id','week','anchor','course','relation','ai','choice','evidence'))
        assert all(old['fields'][key]==new['fields'][key] for key in ('course-title','choice'))
        assert old.get('recordedFields',old['fields'])==new['recordedFields']
if '--layout-only' not in sys.argv:dump('combined-map.json',{'status':'Separate proposed exercise; no personal decisions or proposal changes applied','sources':{'nlp':NLP,'production':{'path':'docs/reviews/2026-10-22-course-priorities/review.json','sourceScan':'docs/reviews/2026-10-20-ai-hub-course-fit/live-source-inventory.json'},'build':LATEST_PATH,'continuation':CONTINUATION_PATH,'snapshot':'docs/reviews/2026-10-22-combined-course-plan/build-snapshot-2026-10-23.json'},'master':AI['master'],'rows':rows,'editorialNote':'98 distinct topics, with the original course scope and current/pending application. One merged decision column pairs the proposed next addition/test and its specific benefit/cost with a named deliberate omission, reason and adoption/revisit condition. The 17 core-kept methods remain retained; their excluded extras or shortcuts are named explicitly. Build status retains the prior recorded 23 October snapshot; this is not a fresh implementation audit. Percentages and personal decisions are unchanged.','rowPercentageMethod':{'partsPerRow':4,'weightPercent':25,'labels':ROW_LABELS,'meaning':'Explicit part counts within each row, not overall completion, measured quality or effort'},'sourceFingerprints':editorial_source_fingerprints if '--editorial-only' in sys.argv else {p:sha(ROOT/p) for p in sorted(source_paths)},'pending':['Moe’s adoption decisions','Exact two-GPU class setup','Independent authentic language/retrieval results','Successful current research review','Faculty assessment/reuse agreement']})
if '--layout-only' in sys.argv:
    assert rows == json.loads((OUT/'combined-map.json').read_text())['rows']
dump('verification.json',{'status':'Static checks passed; browser checks pending','nlpWeeks':14,'nlpConcepts':len(TOPICS),'aiProductionPointsCovered':80,'renderedRows':len(rows),'renderedFields':len(expected),'relationships':dict(counts),'masterExact':True,'protectedFilesExact':len(BASELINE['protectedFiles'])-len(changed),'concurrentChangesNotWrittenByThisTask':changed,'filesWrittenOutsideNewReview':[],'noRuntimeModelOrCollectionAction':True,'noSavedChoicesChanged':True})
for url in check.links:
    parsed=urlsplit(url)
    if parsed.scheme:continue
    if not parsed.path:
        assert parsed.fragment in check.ids,url
    else:
        path=ROOT/parsed.path.lstrip('/') if parsed.path.startswith('/') else OUT/parsed.path
        assert path.is_file(),url
print(json.dumps({'nlpWeeks':14,'nlpConcepts':len(TOPICS),'aiPoints':80,'rows':len(rows),'fields':len(expected),'relationships':dict(counts),'protectedChanges':changed}))

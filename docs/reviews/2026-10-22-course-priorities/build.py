"""Render the separate faculty discussion table in course order.

This changes presentation, never the original map, preferences, product or Master.
"""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import hashlib
import json
from presenter_copy import COPY, COST, GROUP_ACTIONS, adoption
from build_audit_copy import AUDIT, PLAN, LATEST, EVIDENCE
from streamlined_copy import compact, LABELS

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
ORIGINAL = ROOT / 'docs/reviews/2026-10-20-ai-hub-course-fit'
COURSE_URL = '/docs/reviews/2026-10-20-ai-hub-course-fit/index.html'
SOURCE = json.loads((OUT / 'source-map.json').read_text())
BASELINE = json.loads((OUT / 'streamline-baseline.json').read_text())
GROUPS = SOURCE['priorityGroups']
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def link(url, text, external=False):
    attrs = ' target="_blank" rel="noopener"' if external else ''
    return f'<a href="{escape(url, quote=True)}"{attrs}>{escape(text)}</a>'


def field(name, text, tag='span', cls=''):
    attrs = f' class="{cls}"' if cls else ''
    return f'<{tag} data-field="{name}"{attrs}>{escape(text)}</{tag}>'


def block(label, name, text):
    return '<p class="cell-section"><strong class="cell-label">' + escape(label) + '</strong>' + field(name, text) + '</p>'


assert set(COPY) == {c['id'] for week in SOURCE['weeks'] for c in week['concepts']}
assert set(AUDIT) == set(COPY)
assert set(GROUP_ACTIONS) == set(GROUPS)
sections = []
report = []
expected = {}
ordered_ids = []

for week in SOURCE['weeks']:
    number = week['week']
    cells = []
    mapped = []
    for index, concept in enumerate(week['concepts']):
        cid = concept['id']
        ordered_ids.append(cid)
        plain = concept['simpleConcept']
        note = concept['priorityPlan']
        group = GROUPS[note['group']]
        choice = concept['myRecommendation']['choice']
        audited = AUDIT[cid]
        spoken = {**COPY[cid], **audited}
        spoken['plan'] = PLAN.get(cid, spoken['plan'])
        anchor = 'concept-' + cid.replace('.', '-')
        values = {
            'course-title': plain['topic'], 'course-meaning': plain['meaning'],
            'lecture-name': concept['title'], 'lecture-meaning': concept['meaning'],
            'has': spoken['have'], 'missing': spoken['gap'],
            'plan-choice': LABELS[choice], 'plan-package': note['group'] + ' · ' + group['title'],
            'plan-action': spoken['plan'], 'completion': concept['implementationPlan']['done'],
            'adoption': adoption(cid, concept['everydayDecision']['worth']),
            'value': spoken['value'], 'cost': COST.get(cid, concept['everydayDecision']['downside']),
            'leave-out': spoken['leave'],
            'leave-why': audited['why'],
        }
        values = {key:compact(cid, key, value) for key,value in values.items()}
        expected.update({(cid, key): value for key, value in values.items()})
        course = '<p class="point-reference">' + link('#' + anchor, 'W' + cid) + '</p><div class="exact-course"><ul class="concept-bullet">' + field('lecture-name', concept['title'], 'li') + '</ul>'
        course += field('lecture-meaning', concept['meaning'], 'p') + '</div>'
        course += '<details class="work-detail plain-course"><summary>In plain words</summary>' + field('course-title', plain['topic'], 'strong') + field('course-meaning', plain['meaning'], 'p') + '</details>'
        course += '<p class="course-links">' + link(week['source'], 'Lesson ↗', True) + ' · ' + link(COURSE_URL + '#' + anchor, 'Original map ↗', True) + '</p>'
        current = '<div class="cell-notes">' + block('Now', 'has', values['has']) + block('Gap', 'missing', values['missing'])
        current += '<details class="work-detail build-evidence"><summary>Evidence</summary>'
        for code in audited['evidence']:
            record = EVIDENCE[code]
            current += '<p>' + escape(record['label']) + ': ' + ' · '.join(link('/' + path, Path(path).name, True) for path in record['paths']) + '</p>'
        current += '</details></div>'
        planned = '<div class="cell-notes">' + field('plan-choice', LABELS[choice], 'strong', 'decision-title choice-' + choice)
        planned += field('plan-action', values['plan-action'], 'p')
        planned += '<details class="work-detail"><summary>Done when…</summary>' + block('Check', 'completion', values['completion']) + block('Worth keeping if', 'adoption', values['adoption'])
        planned += '<p class="plan-package">' + field('plan-package', note['group'] + ' · ' + group['title']) + '</p></details></div>'
        value = '<div class="cell-notes">' + block('Gain', 'value', values['value']) + block('Cost', 'cost', values['cost']) + '</div>'
        leave = '<div class="cell-notes">' + block('Leave out', 'leave-out', values['leave-out']) + block('Why', 'leave-why', values['leave-why']) + '</div>'
        week_cell = ''
        if index == 0:
            week_cell = '<th class="week-cell" scope="rowgroup" rowspan="' + str(len(week['concepts'])) + '"><div class="week-summary"><span class="week-number">WEEK ' + str(number).zfill(2) + '</span><strong>' + escape(week['topic']) + '</strong>'
            week_cell += link(week['source'], 'Course lesson ↗', True) + '</div></th>'
        cells.append('<tr id="' + anchor + '" data-concept="' + cid + '" data-proposal="' + choice + '">' + week_cell + '<td class="course-cell">' + course + '</td><td class="current-cell">' + current + '</td><td class="recommend-cell">' + planned + '</td><td class="show-cell">' + value + '</td><td class="boundary-cell">' + leave + '</td></tr>')
        mapped.append({'id':cid, 'week':number, 'courseName':concept['title'], 'courseMeaning':concept['meaning'], 'simpleCourse':plain['topic'], 'simpleMeaning':plain['meaning'], 'hasNow':values['has'], 'stillMissing':values['missing'], 'proposal':{**note,'action':values['plan-action'],'value':values['value'],'leaveOut':values['leave-out'],'leaveWhy':values['leave-why']}, 'recommendation':choice, 'completionCheck':values['completion'], 'adoptionCheck':values['adoption'], 'cost':values['cost'], 'lesson':week['source'], 'anchor':anchor, 'evidence':audited['evidence']})
    sections.append('<tbody id="week-' + str(number) + '">' + ''.join(cells) + '</tbody>')
    report.append({'week':number, 'title':week['lessonTitle'], 'source':week['source'], 'concepts':mapped})

jumps = ''.join(link('#week-' + str(week['week']), str(week['week']).zfill(2)) for week in SOURCE['weeks'])
packages = '<details id="work-packages" class="work-packages"><summary>How I have grouped the work</summary>'
for key, group in GROUPS.items():
    packages += '<p id="' + key + '"><strong>' + escape(key + ' · ' + group['title']) + '</strong> — ' + escape(group['stage']) + '<br>' + escape(GROUP_ACTIONS[key]) + '</p>'
packages += '<p class="small">I have grouped related course points into the same work rather than separate systems. Deferring a product feature does not remove an assigned lab.</p></details>'
css_hash = sha(OUT / 'review.css')[:12]
js_hash = sha(OUT / 'column-resize.js')[:12]
html = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Your course → my product plan</title><link rel="stylesheet" href="review.css?v=''' + css_hash + '''"><script src="column-resize.js?v=''' + js_hash + '''" defer></script></head><body>
<header><div><p class="eyebrow">SAQR / DISCUSSION WITH PROFESSOR MANZOOR</p><h1>How I plan to apply your course to Saqr</h1></div><p class="meta">22 OCTOBER 2026<br>Weeks 1–14 · Course order</p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Your course → what Saqr has → my proposed next step → expected value → what I leave out.</strong></p><p class="build-summary">All 80 points in course order. <strong>Use in Saqr</strong> = keep or finish · <strong>Try in class</strong> = compare before adopting · <strong>Later</strong> = defer product work. Benefits are expected; the Master and my saved choices are unchanged.</p><p class="checkpoint"><strong>Recorded test: 12 of 33 review items completed.</strong> Search and TinyBERT are active; the report remains provisional and handover is blocked. <a href="/docs/reviews/2026-10-22-agent-completion-repair/index.html" target="_blank" rel="noopener">Result ↗</a></p></div>
<nav class="week-jumps" aria-label="Jump to a course week"><span>YOUR COURSE · WEEK BY WEEK</span>''' + jumps + link(COURSE_URL + '#course-map', 'Original table ↗', True) + '''<button id="reset-column-widths" type="button" title="Reset widths for this separate table only" hidden>Reset widths</button></nav>
<table aria-label="Manzoor’s course in week order mapped to Saqr current build, proposed additions, value and exclusions"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">1 · Your course<br><span>Exact saved wording · Always visible</span></th><th scope="col">2 · Saqr now<br><span>What exists · What is missing</span></th><th scope="col">3 · My next step<br><span>Proposed plan · After your feedback</span></th><th scope="col">4 · Expected value<br><span>Potential gain · Cost or complexity</span></th><th scope="col">5 · Leave out & why<br><span>What I will not add or buy · Reason</span></th></tr></thead>''' + ''.join(sections) + '</table>' + packages + '''
<details id="sources"><summary>My sources, evidence and limits</summary><p>I used the saved signed-in course scan from 20 October and kept all eighty concepts in their original order. The point IDs identify that map, not official slide numbers. The Hub was closed when rechecked. I could not inspect the full Week 14 lesson, so those demonstration points use the public outline.</p><p>I audited all eighty rows against active code and the newest implementation record. Each current-state cell links its evidence. Absence claims refer to Saqr’s inspected code and deployment files, not the online provider’s private infrastructure. I kept the proposed choices and scope unchanged. “Use in Saqr” means I would retain working parts and close their gaps. “Try in class” means I would compare a technique before adopting it. “Later” means I am not proposing product implementation now. I have not presented existing capabilities as new additions or expected benefits as achieved results. My approved comparison study is unchanged.</p><p>My build includes CPU-local hybrid search, TinyBERT ranking, screening and complete-review code. The other chat’s newest real test produced two public and two private leads, then stopped at an output limit after reviewing 12 of 33 items. Those leads remain provisional; handover is blocked. Engineering checks passed (1,390 backend and 609 frontend tests), but the agent did not pass. An earlier successful handover is historical. Independent sourcing-quality gains, complete current-protocol review and the full live five-agent journey remain unproven. The 616 private suppliers remain Needs review; their 2,414 directory records remain unchanged. ''' + link('/' + LATEST['source'], 'Recorded repair evidence ↗', True) + '''</p><p>You and I plan to test Saqr on two GPUs in class. I still need to agree the hardware, model and exact comparisons with you. That class work will inform my production-hosting decision; it does not commit the startup to operating a GPU fleet. I have kept the product deferrals separate from assigned course exercises.</p><p>I have kept the original table, saved choices, filters, column widths, Master v2.5, course source text and other-chat implementation unchanged. This separate page still uses its own resize settings. This read-only build audit changed only the separate discussion page and its local audit files. It did not run a model, collect sources, connect a mailbox, send messages, make purchases or create a PDF.</p><p>''' + link('review.json', 'My structured course-to-plan map') + ' · ' + link('verification.json', 'Verification') + ' · ' + link('build-audit.json', 'All 80 audit decisions') + ' · ' + link('streamline-audit.json', 'Wording / layout audit') + ' · ' + link('history/before-cell-streamlining-2026-10-22/index.html', 'Before streamlining') + '</p></details></main><footer>My discussion draft · Existing work, planned additions and unproven results kept separate.</footer></body></html>'
(OUT / 'index.html').write_text(html)
dump('review.json', {'date':'2026-10-22', 'purpose':'Moe’s first-person draft explanation of his Saqr plan to Manzoor', 'voice':'Moe’s discussion plan; concise labels carry repeated first-person framing; facts and choices unchanged', 'readingOrder':['Your course','Saqr now','My next step','Expected value','Leave out & why'], 'weeks':report, 'priorityGroups':GROUPS, 'master':SOURCE['activeMaster'], 'currentCheckpoint':LATEST, 'scope':'Separate proposed plan; no personal decisions, product or Master change.', 'buildEvidence':EVIDENCE})

class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.links=[]; self.rows=[]; self.groups=0; self.columns=0; self.field=None; self.tag=None; self.values={}; self.row=None
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag in ['a','link','script']:self.links.append(a.get('href',a.get('src','')))
        if tag=='tbody':self.groups+=1
        if tag=='col':self.columns+=1
        if tag=='tr' and 'data-concept' in a:self.row=a['data-concept'];self.rows.append(self.row)
        if 'data-field' in a:
            assert self.field is None
            self.field=(self.row,a['data-field']);self.tag=tag
            assert self.field not in self.values
            self.values[self.field]=''
    def handle_data(self, data):
        if self.field:self.values[self.field]+=data
    def handle_endtag(self, tag):
        if tag==self.tag:self.field=None;self.tag=None

check=Check();check.feed(html)
assert check.groups==14 and check.columns==6 and len(check.rows)==80
assert check.rows==ordered_ids==sorted(ordered_ids)
assert len(check.ids)==len(set(check.ids)) and check.values==expected
assert all(sha(ORIGINAL/name)==value for name,value in BASELINE['originalTableFiles'].items())
assert all(sha(OUT/name)==value for name,value in BASELINE['frozenSeparateFiles'].items())
assert 'saqr.course-fit.' not in (OUT/'column-resize.js').read_text()
assert 'decision-controls.js' not in html
locked=[p for p in BASELINE['protectedFiles'] if '/reference/' in p or '/reference-v2.5/' in p or '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p or '/REQUIREMENTS/SAQR_MASTER_' in p]
assert all(sha(ROOT/p)==BASELINE['protectedFiles'][p] for p in locked)
changed=[p for p,value in BASELINE['protectedFiles'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=value]
counts=Counter(c['myRecommendation']['choice'] for week in SOURCE['weeks'] for c in week['concepts'])
assert all(row['plan'].startswith(('I plan','I would','If ')) for row in COPY.values())
assert all(row['leave'].startswith(('I am','I will')) for row in COPY.values())
assert all('Manzoor' not in row['plan'] for row in COPY.values())
assert all('you' not in COST.get(c['id'],c['everydayDecision']['downside']).lower() for week in SOURCE['weeks'] for c in week['concepts'])
assert counts=={'use':42,'class':18,'later':20}
previous=json.loads((ROOT/BASELINE['previousView']/'review.json').read_text())
previous_rows={c['id']:c for week in previous['weeks'] for c in week['concepts']}
for week in report:
 for c in week['concepts']:
  old=previous_rows[c['id']]
  for name in ['id','week','courseName','courseMeaning','simpleCourse','simpleMeaning','recommendation','completionCheck','lesson','anchor']:
   assert c[name]==old[name],(c['id'],name)
  assert c['proposal']['group']==old['proposal']['group']
dump('scope.json', {
 'authorization':'Streamline writing and formatting across cells; subsequently keep the approved page in the main repository beside Five Agent Concept.',
 'change':'Short labels, concise framing, selected shorter factual sentences, consistent type/spacing and quieter secondary detail. Exact course wording remains visible. No change to facts, recommendations or scope.',
 'affected':['ai-production-course-plan.html','publish_entry.py','REPOSITORY_ENTRY.md','repository-entry.json','streamlined_copy.py','build.py','review.css','index.html','review.json','scope.json','verification.json','streamline-audit.json','streamline-baseline.json','streamline-browser-before.json','streamline-dom-proof.json','streamline-preferences-check.json','preview.png'],
 'unchanged':['Original table and all 99 files','Saved choices, filters and column widths','Frozen course/source/build-audit copy and resize script','All 80 concepts, evidence references, recommendations, work groups and completion checks','Master, course text, product and other-chat work'],
 'previousView':BASELINE['previousView']+'/index.html'})
comparison_fields=['hasNow','stillMissing','proposal','cost']
audit_rows={c['id']:dict(before={n:previous_rows[c['id']][n] for n in comparison_fields},
 after={n:c[n] for n in comparison_fields},recommendationUnchanged=True,courseTextExact=True,
 currentEvidenceUnchanged=c['evidence']==previous_rows[c['id']]['evidence'])
 for week in report for c in week['concepts']}
for week in report:
 for c in week['concepts']:
  old=previous_rows[c['id']]
  assert c['evidence']==old['evidence'] and c['adoptionCheck']==old['adoptionCheck']
  assert c['proposal']['leaveWhy']==old['proposal']['leaveWhy']
assert LATEST==previous['currentCheckpoint']
dump('streamline-audit.json',dict(date='2026-10-22',rows=audit_rows,
 checkpointUnchanged=True,exactCourseTextUnchanged=True,scopeUnchanged=True,
 expectedBenefitsRemainUnmeasured=True,counts=dict(counts),browserCheck='Pending'))
dump('verification.json', {'weeks':14,'concepts':80,'columns':6,'renderedFields':len(expected),
 'courseOrderExact':True,'exactCourseWordingVisibleByDefault':80,'explicitExclusionReasons':80,
 'allRowsEvidenceMapped':80,'recommendationCounts':dict(counts),
 'sourceCopyAuditAndResizeUnchanged':True,
 'allOriginalTableFilesExact':len(BASELINE['originalTableFiles']),
 'lockedMasterAndCourseFilesExact':len(locked),'concurrentExternalChangesObserved':changed,
 'factsChoicesEvidenceAndCompletionChecksPreserved':True,
 'filesOutsideSeparateReviewWrittenByThisTask':['ai-production-course-plan.html'],'browserCheck':'Pending'})
for url in check.links:
    u=urlsplit(url)
    if u.scheme:continue
    if not u.path:
        assert unquote(u.fragment) in check.ids,url
        continue
    path=ROOT/unquote(u.path.lstrip('/')) if u.path.startswith('/') else OUT/unquote(u.path)
    assert path.is_file(),url
print(json.dumps({'weeks':14,'concepts':80,'columns':6,'fields':len(expected),'courseOrderExact':True,'originalTableUnchanged':True,'MasterUnchanged':True}))

# User-approved repository entry beside the Five Agent Concept; one source.
from publish_entry import publish
publish()

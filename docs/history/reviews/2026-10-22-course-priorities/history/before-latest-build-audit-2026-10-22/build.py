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

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
ORIGINAL = ROOT / 'docs/reviews/2026-10-20-ai-hub-course-fit'
COURSE_URL = '/docs/reviews/2026-10-20-ai-hub-course-fit/index.html'
SOURCE = json.loads((OUT / 'source-map.json').read_text())
BASELINE = json.loads((OUT / 'presenter-baseline.json').read_text())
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


LABELS = {'use': 'My plan · keep / finish', 'class': 'My plan · class test', 'later': 'I am deferring this'}
assert set(COPY) == {c['id'] for week in SOURCE['weeks'] for c in week['concepts']}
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
        spoken = COPY[cid]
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
        }
        expected.update({(cid, key): value for key, value in values.items()})
        course = '<p class="point-reference">' + link('#' + anchor, 'W' + cid) + '</p><ul class="concept-bullet">' + field('course-title', plain['topic'], 'li') + '</ul>'
        course += field('course-meaning', plain['meaning'], 'p', 'plain-explanation')
        course += '<details class="work-detail"><summary>Exact course wording</summary>' + field('lecture-name', concept['title'], 'p') + field('lecture-meaning', concept['meaning'], 'p')
        course += '<p>' + link(week['source'], 'Course lesson ↗', True) + ' · ' + link(COURSE_URL + '#' + anchor, 'Original table ↗', True) + '</p></details>'
        current = '<div class="cell-notes">' + block('What I have', 'has', values['has']) + block('Still to do', 'missing', values['missing']) + '</div>'
        planned = '<div class="cell-notes">' + field('plan-choice', LABELS[choice], 'strong', 'decision-title')
        planned += field('plan-action', values['plan-action'], 'p')
        planned += '<p class="plan-package">' + field('plan-package', note['group'] + ' · ' + group['title']) + '</p>'
        planned += '<details class="work-detail"><summary>How I will judge it</summary>' + block('My completion check', 'completion', values['completion']) + block('My reason to keep / reconsider it', 'adoption', values['adoption']) + '</details></div>'
        value = '<div class="cell-notes">' + block('What I expect to gain', 'value', values['value']) + block('Cost / tradeoff', 'cost', values['cost']) + '</div>'
        leave = '<div class="cell-notes">' + field('leave-out', values['leave-out'], 'p') + '</div>'
        week_cell = ''
        if index == 0:
            week_cell = '<th class="week-cell" scope="rowgroup" rowspan="' + str(len(week['concepts'])) + '"><div class="week-summary"><span class="week-number">WEEK ' + str(number).zfill(2) + '</span><strong>' + escape(week['topic']) + '</strong>'
            week_cell += link(week['source'], 'Course lesson ↗', True) + '</div></th>'
        cells.append('<tr id="' + anchor + '" data-concept="' + cid + '" data-proposal="' + choice + '">' + week_cell + '<td class="course-cell">' + course + '</td><td class="current-cell">' + current + '</td><td class="recommend-cell">' + planned + '</td><td class="show-cell">' + value + '</td><td class="boundary-cell">' + leave + '</td></tr>')
        mapped.append({'id':cid, 'week':number, 'courseName':concept['title'], 'courseMeaning':concept['meaning'], 'simpleCourse':plain['topic'], 'simpleMeaning':plain['meaning'], 'hasNow':values['has'], 'stillMissing':values['missing'], 'proposal':{**note,'action':values['plan-action'],'value':values['value'],'leaveOut':values['leave-out']}, 'recommendation':choice, 'completionCheck':values['completion'], 'adoptionCheck':values['adoption'], 'cost':values['cost'], 'lesson':week['source'], 'anchor':anchor})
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
<main id="course-map"><div class="orientation"><p class="main-point"><strong>I have mapped your course to what I have built, what I plan to add after your feedback, and what I am leaving out for now.</strong></p><p>I have kept each point in course order: <strong>your course → my current build → my next step → expected value → what I am deferring.</strong> I describe existing work separately from work I have not built or tested.</p><p class="build-summary">This is the draft plan I want to discuss with you. The build status is the recorded 22 October checkpoint; the benefits are expected, not measured results. I have not applied this plan to the Master or changed my saved choices.</p></div>
<nav class="week-jumps" aria-label="Jump to a course week"><span>YOUR COURSE · WEEK BY WEEK</span>''' + jumps + link(COURSE_URL + '#course-map', 'Original table ↗', True) + '''<button id="reset-column-widths" type="button" title="Reset widths for this separate table only" hidden>Reset widths</button></nav>
<table aria-label="Manzoor’s course in week order mapped to Saqr current build, proposed additions, value and exclusions"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">1 · Your course<br><span>Exact point · What it means</span></th><th scope="col">2 · What I have now<br><span>Existing work · Not yet finished / proved</span></th><th scope="col">3 · What I plan to include<br><span>Proposed work after your feedback</span></th><th scope="col">4 · Value added<br><span>What I expect to gain · Cost</span></th><th scope="col">5 · What I leave out for now<br><span>Specific exclusions and limits</span></th></tr></thead>''' + ''.join(sections) + '</table>' + packages + '''
<details id="sources"><summary>My sources, evidence and limits</summary><p>I used the saved signed-in course scan from 20 October and kept all eighty concepts in their original order. The point IDs identify that map, not official slide numbers. The Hub was closed when rechecked. I could not inspect the full Week 14 lesson, so those demonstration points use the public outline.</p><p>I have rewritten this discussion plan in my own voice without changing its proposed choices or scope. “My plan · keep / finish” means I would retain working parts and close their gaps. “My plan · class test” means I would compare a technique before adopting it. “I am deferring this” means I am not proposing product implementation now. I have not presented existing capabilities as new additions or expected benefits as achieved results. My approved comparison study is unchanged.</p><p>My recorded build includes local hybrid search, TinyBERT ranking and report checks. The latest recorded real run reviewed all 28 material items (21 supported, seven unclear), then stopped before correction. The subsequent repair has offline proof only. I still need a fresh successful completion, independent sourcing-quality evidence and the full live five-agent journey. ''' + link('/' + SOURCE['currentCheckpoint']['source'], 'Recorded repair evidence ↗', True) + '''</p><p>You and I plan to test Saqr on two GPUs in class. I still need to agree the hardware, model and exact comparisons with you. That class work will inform my production-hosting decision; it does not commit the startup to operating a GPU fleet. I have kept the product deferrals separate from assigned course exercises.</p><p>I have kept the original table, saved choices, filters, column widths, Master v2.5, course source text and other-chat implementation unchanged. This separate page still uses its own resize settings. This wording revision did not run a model, collect sources, connect a mailbox, send messages, make purchases or create a PDF.</p><p>''' + link('review.json', 'My structured course-to-plan map') + ' · ' + link('verification.json', 'Verification') + ' · ' + link('history/before-presenter-voice-2026-10-22/index.html', 'Before this wording revision') + '</p></details></main><footer>My discussion draft · Existing work, planned additions and unproven results kept separate.</footer></body></html>'
(OUT / 'index.html').write_text(html)
dump('review.json', {'date':'2026-10-22', 'purpose':'Moe’s first-person draft explanation of his Saqr plan to Manzoor', 'voice':'First person; wording only, not a change of choices or scope', 'readingOrder':['Your course','What I have now','What I plan to include','Value added','What I leave out for now'], 'weeks':report, 'priorityGroups':GROUPS, 'master':SOURCE['activeMaster'], 'currentCheckpoint':SOURCE['currentCheckpoint'], 'scope':'Separate proposed plan; no personal decisions, product or Master change.'})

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
dump('scope.json', {'authorization':'Rewrite only the separate table as Moe explaining his plan to Manzoor, in simple first-person wording; distinguish built work, planned work and missing proof; preserve original table, saved choices and Master.', 'change':'Rewrite existing build/gap statements, plans, expected values and exclusions in first person. Adjust audience references in tradeoffs, decision rules, work-package summaries and explanatory copy. Keep course wording, order, choices and scope.', 'affected':['presenter_copy.py','build.py','index.html','review.json','scope.json','verification.json','presenter-audit.json','presenter-baseline.json','presenter-dom-proof.json','presenter-preferences-check.json','preview.png'], 'unchanged':['Original course table and all files','Personal choices, filters and both tables’ saved widths','Separate source-map, resize script and stylesheet','All course concepts, priority assignments, recommendation values and completion criteria','Master, course text, product and other-chat implementation'], 'previousView':BASELINE['previousView']+'/index.html', 'exclusions':['New recommendations or scope','New results, evidence or claims of production readiness','Experiments, runtime changes and external communication']})
audit_rows={c['id']:dict(week=c['week'],courseName=c['courseName'],before={name:previous_rows[c['id']][name] for name in ['hasNow','stillMissing','proposal','adoptionCheck','cost']},after={name:c[name] for name in ['hasNow','stillMissing','proposal','adoptionCheck','cost']},recommendationUnchanged=True,priorityUnchanged=True,courseAndCompletionCriteriaExact=True) for week in report for c in week['concepts']}
dump('presenter-audit.json',dict(date='2026-10-22',wordingOnly=True,rows=audit_rows,scopeUnchanged=True,sourceEvidenceNotPromoted=True,expectedBenefitsRemainUnmeasured=True,counts=dict(counts),browserCheck='Pending'))
dump('verification.json', {'weeks':14,'concepts':80,'columns':6,'renderedFields':len(expected),'courseOrderExact':True,'firstPersonPlansAndExclusions':80,'meaningAndScopePreserved':True,'allOriginalTableFilesExact':len(BASELINE['originalTableFiles']),'sourceMapResizeAndStylesheetExact':True,'recommendationCounts':dict(counts),'lockedMasterAndCourseFilesExact':len(locked),'concurrentExternalChangesObserved':changed,'filesOutsideSeparateReviewWrittenByThisTask':[],'browserCheck':'Pending'})
for url in check.links:
    u=urlsplit(url)
    if u.scheme:continue
    if not u.path:
        assert unquote(u.fragment) in check.ids,url
        continue
    path=ROOT/unquote(u.path.lstrip('/')) if u.path.startswith('/') else OUT/unquote(u.path)
    assert path.is_file(),url
print(json.dumps({'weeks':14,'concepts':80,'columns':6,'fields':len(expected),'courseOrderExact':True,'originalTableUnchanged':True,'MasterUnchanged':True}))

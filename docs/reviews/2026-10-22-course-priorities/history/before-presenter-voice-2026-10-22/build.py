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

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
ORIGINAL = ROOT / 'docs/reviews/2026-10-20-ai-hub-course-fit'
COURSE_URL = '/docs/reviews/2026-10-20-ai-hub-course-fit/index.html'
SOURCE = json.loads((OUT / 'source-map.json').read_text())
BASELINE = json.loads((OUT / 'course-order-baseline.json').read_text())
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


LABELS = {'use': 'Include / finish', 'class': 'Test on the two GPUs', 'later': 'Leave for later'}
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
        anchor = 'concept-' + cid.replace('.', '-')
        values = {
            'course-title': plain['topic'], 'course-meaning': plain['meaning'],
            'lecture-name': concept['title'], 'lecture-meaning': concept['meaning'],
            'has': plain['has'], 'missing': plain['missing'],
            'plan-choice': LABELS[choice], 'plan-package': note['group'] + ' · ' + group['title'],
            'plan-action': note['action'], 'completion': concept['implementationPlan']['done'],
            'adoption': concept['everydayDecision']['worth'],
            'value': note['value'], 'cost': concept['everydayDecision']['downside'],
            'leave-out': note['leaveOut'],
        }
        expected.update({(cid, key): value for key, value in values.items()})
        course = '<p class="point-reference">' + link('#' + anchor, 'W' + cid) + '</p><ul class="concept-bullet">' + field('course-title', plain['topic'], 'li') + '</ul>'
        course += field('course-meaning', plain['meaning'], 'p', 'plain-explanation')
        course += '<details class="work-detail"><summary>Exact course wording</summary>' + field('lecture-name', concept['title'], 'p') + field('lecture-meaning', concept['meaning'], 'p')
        course += '<p>' + link(week['source'], 'Course lesson ↗', True) + ' · ' + link(COURSE_URL + '#' + anchor, 'Original table ↗', True) + '</p></details>'
        current = '<div class="cell-notes">' + block('Have now', 'has', plain['has']) + block('Still missing', 'missing', plain['missing']) + '</div>'
        planned = '<div class="cell-notes">' + field('plan-choice', LABELS[choice], 'strong', 'decision-title')
        planned += field('plan-action', note['action'], 'p')
        planned += '<p class="plan-package">' + field('plan-package', note['group'] + ' · ' + group['title']) + '</p>'
        planned += '<details class="work-detail"><summary>Completion / adoption check</summary>' + block('Done when', 'completion', values['completion']) + block('Worth keeping when', 'adoption', values['adoption']) + '</details></div>'
        value = '<div class="cell-notes">' + block('Expected value', 'value', note['value']) + block('Cost / tradeoff', 'cost', values['cost']) + '</div>'
        leave = '<div class="cell-notes">' + field('leave-out', note['leaveOut'], 'p') + '</div>'
        week_cell = ''
        if index == 0:
            week_cell = '<th class="week-cell" scope="rowgroup" rowspan="' + str(len(week['concepts'])) + '"><div class="week-summary"><span class="week-number">WEEK ' + str(number).zfill(2) + '</span><strong>' + escape(week['topic']) + '</strong>'
            week_cell += link(week['source'], 'Course lesson ↗', True) + '</div></th>'
        cells.append('<tr id="' + anchor + '" data-concept="' + cid + '" data-proposal="' + choice + '">' + week_cell + '<td class="course-cell">' + course + '</td><td class="current-cell">' + current + '</td><td class="recommend-cell">' + planned + '</td><td class="show-cell">' + value + '</td><td class="boundary-cell">' + leave + '</td></tr>')
        mapped.append({'id':cid, 'week':number, 'courseName':concept['title'], 'courseMeaning':concept['meaning'], 'simpleCourse':plain['topic'], 'simpleMeaning':plain['meaning'], 'hasNow':plain['has'], 'stillMissing':plain['missing'], 'proposal':note, 'recommendation':choice, 'completionCheck':values['completion'], 'adoptionCheck':values['adoption'], 'cost':values['cost'], 'lesson':week['source'], 'anchor':anchor})
    sections.append('<tbody id="week-' + str(number) + '">' + ''.join(cells) + '</tbody>')
    report.append({'week':number, 'title':week['lessonTitle'], 'source':week['source'], 'concepts':mapped})

jumps = ''.join(link('#week-' + str(week['week']), str(week['week']).zfill(2)) for week in SOURCE['weeks'])
packages = '<details id="work-packages" class="work-packages"><summary>How the course points share five priorities and four GPU experiments</summary>'
for key, group in GROUPS.items():
    packages += '<p id="' + key + '"><strong>' + escape(key + ' · ' + group['title']) + '</strong> — ' + escape(group['stage']) + '<br>' + escape(group['action']) + '</p>'
packages += '<p class="small">Related points use the same work, not separate implementations. Product deferral does not remove assigned labs.</p></details>'
css_hash = sha(OUT / 'review.css')[:12]
js_hash = sha(OUT / 'column-resize.js')[:12]
html = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Your course → my product plan</title><link rel="stylesheet" href="review.css?v=''' + css_hash + '''"><script src="column-resize.js?v=''' + js_hash + '''" defer></script></head><body>
<header><div><p class="eyebrow">SAQR / DISCUSSION WITH PROFESSOR MANZOOR</p><h1>Your course → my plan for Saqr</h1></div><p class="meta">22 OCTOBER 2026<br>Weeks 1–14 · Course order</p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Here is your course. Here is what Saqr has. Here is what I propose to add after your feedback—and why.</strong></p><p>Read each point straight across: <strong>course → current build → proposed inclusion → expected value → what waits.</strong> The separate table follows Weeks 1–14; priorities and GPU experiments appear beside the relevant work.</p><p class="build-summary">This is a proposed plan for discussion, not an approved roadmap or your saved decisions. Build status uses the recorded 22 October checkpoint. The original course table and Master stay unchanged.</p></div>
<nav class="week-jumps" aria-label="Jump to a course week"><span>YOUR COURSE · WEEK BY WEEK</span>''' + jumps + link(COURSE_URL + '#course-map', 'Original table ↗', True) + '''<button id="reset-column-widths" type="button" title="Reset widths for this separate table only" hidden>Reset widths</button></nav>
<table aria-label="Manzoor’s course in week order mapped to Saqr current build, proposed additions, value and exclusions"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Week</th><th scope="col">1 · Your course<br><span>Exact point · What it means</span></th><th scope="col">2 · What I have now<br><span>Working parts · Remaining gap</span></th><th scope="col">3 · What I plan to include<br><span>Proposed work after your feedback</span></th><th scope="col">4 · Value added<br><span>Expected benefit · Cost / tradeoff</span></th><th scope="col">5 · What I leave out for now<br><span>Specific exclusions and limits</span></th></tr></thead>''' + ''.join(sections) + '</table>' + packages + '''
<details id="sources"><summary>Sources, evidence and unchanged items</summary><p>All eighty original course concepts and their order come from the preserved signed-in scan of 20 October. Point IDs refer to that course map, not official slide numbers. The live Hub showed that it was closed when rechecked. The full Week 14 lesson was unavailable; those demonstration points use the public outline.</p><p>The proposed actions, expected value and exclusions are the same recommendations previously mapped to these points. They are now ordered by the course. Include / finish means keep existing work and close its gap; Test on the two GPUs means compare before adopting; Leave for later means no product implementation now. Existing working capabilities are not presented as new additions. Expected value is unmeasured; no result or supplier authority is invented. The approved comparison study remains unchanged.</p><p>The recorded current checkpoint includes local hybrid search, TinyBERT ranking and report-review checks. A real run reviewed all 28 material items (21 supported, seven unclear), then stopped before correction. The subsequent completion repair has offline proof only; a fresh successful completion, independent sourcing quality and the full live five-agent journey remain unproven. ''' + link('/' + SOURCE['currentCheckpoint']['source'], 'Recorded repair evidence ↗', True) + '''</p><p>You and Manzoor plan class work on two GPUs. Hardware, model and exact experiments are not agreed; production hosting is a separate decision. Course-point links to the original table keep its current saved filters.</p><p>The original table, personal decisions, filters and widths; Master v2.5; course source text; product code; and other-chat implementation were not edited. This separate table keeps its own existing resize settings and has no personal-decision or filter script. No model call, crawl, mailbox connection, message, purchase or PDF was made.</p><p>''' + link('review.json', 'Structured course-to-plan map') + ' · ' + link('verification.json', 'Verification') + ' · ' + link('history/before-course-led-order-2026-10-22/index.html', 'Previous priority-led table') + '</p></details></main><footer>Course → what exists → proposed work → value → exclusions · Master and saved choices unchanged.</footer></body></html>'
(OUT / 'index.html').write_text(html)
dump('review.json', {'date':'2026-10-22', 'purpose':'Explain the proposed Saqr plan to Manzoor in his course order', 'readingOrder':['Your course','What I have now','What I plan to include','Value added','What I leave out for now'], 'weeks':report, 'priorityGroups':GROUPS, 'master':SOURCE['activeMaster'], 'currentCheckpoint':SOURCE['currentCheckpoint'], 'scope':'Separate proposed plan; no personal decisions, product or Master change.'})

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
assert all(sha(OUT/name)==value for name,value in BASELINE['separateSourceFiles'].items())
assert 'saqr.course-fit.' not in (OUT/'column-resize.js').read_text()
assert 'decision-controls.js' not in html
locked=[p for p in BASELINE['protectedFiles'] if '/reference/' in p or '/reference-v2.5/' in p or '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p or '/REQUIREMENTS/SAQR_MASTER_' in p]
assert all(sha(ROOT/p)==BASELINE['protectedFiles'][p] for p in locked)
changed=[p for p,value in BASELINE['protectedFiles'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=value]
counts=Counter(c['myRecommendation']['choice'] for week in SOURCE['weeks'] for c in week['concepts'])
dump('scope.json', {'authorization':'Order the separate table so Moe can explain Manzoor’s course, what Saqr has, proposed inclusions after feedback, added value and exclusions.', 'change':'Course-led weeks 1–14 with aligned concept subrows, replacing priority-led group rows. Preserve the recommendations and existing evidence.', 'affected':['build.py','index.html','review.css','review.json','scope.json','verification.json','course-order-baseline.json','preview.png'], 'unchanged':['Original course table and all its files','Personal choices, filters and original widths','Separate table resize script and saved widths','Source-map concepts, advice, evidence and priority assignments','Master, course source text, product and other-chat implementation'], 'previousView':BASELINE['previousView']+'/index.html', 'exclusions':['New recommendations, experiments or results','Changes to research or product scope','External communication or runtime changes']})
dump('verification.json', {'weeks':14,'concepts':80,'columns':6,'renderedFields':len(expected),'courseOrderExact':True,'allExistingAdviceAndValuePreserved':True,'allOriginalTableFilesExact':len(BASELINE['originalTableFiles']),'sourceMapAndResizeScriptExact':True,'recommendationCounts':dict(counts),'lockedMasterAndCourseFilesExact':len(locked),'concurrentExternalChangesObserved':changed,'filesOutsideSeparateReviewWrittenByThisTask':[],'browserCheck':'Pending'})
for url in check.links:
    u=urlsplit(url)
    if u.scheme:continue
    if not u.path:
        assert unquote(u.fragment) in check.ids,url
        continue
    path=ROOT/unquote(u.path.lstrip('/')) if u.path.startswith('/') else OUT/unquote(u.path)
    assert path.is_file(),url
print(json.dumps({'weeks':14,'concepts':80,'columns':6,'fields':len(expected),'courseOrderExact':True,'originalTableUnchanged':True,'MasterUnchanged':True}))

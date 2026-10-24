"""Build a separate faculty discussion table. Never write the original course map."""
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
GROUPS = SOURCE['priorityGroups']
CONCEPTS = {c['id']: c for week in SOURCE['weeks'] for c in week['concepts']}
BASELINE = json.loads((OUT / 'baseline.json').read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def link(url, text, external=False):
    attrs = ' target="_blank" rel="noopener"' if external else ''
    return f'<a href="{escape(url, quote=True)}"{attrs}>{escape(text)}</a>'


def block(label, text):
    return '<p class="cell-section"><strong class="cell-label">' + escape(label) + '</strong><span>' + escape(text) + '</span></p>'


# Fourteen shared work packages: this is the requested short recommendation table.
# Existing implementations, missing proof and proposed new work stay distinct.
ROWS = [
    dict(id='P1', refs='08.07 08.08 13.03 13.05',
         now='Search, vectors, TinyBERT ranking and report checks have run. The latest real test reviewed 28 items, then stopped before correction.',
         missing='A passing run through the newest offline repair, plus independent human judgements of sourcing quality.',
         cost='Human checking and realistic case preparation take time.',
         done='Matched cases show supported answers, mandatory-condition coverage and honest failures. Keep extra complexity only when it earns its cost; no gain is a valid result.'),
    dict(id='P2', refs='01.06 02.07 10.01 11.03 11.05',
         now='Usage Analyst records model attempts, usage, durations and uncertainty. Case spending limits already exist.',
         missing='A complete case view joining buyer effort, waiting reasons, results and realistic paid operating cost.',
         cost='Join existing records; maintain prices and label missing or estimated costs.',
         done='Explain where a case waited, what failed and what a useful outcome cost, including failed attempts. Set internal targets from buyer needs.'),
    dict(id='P3', refs='05.05 07.03 07.04 10.02',
         now='Finite case allowances, budgets, queues, leases and interruption records exist.',
         missing='Buyer/team admission and fairness proved under shared demand; clear running, waiting and uncertain-stop states.',
         cost='Some legitimate work must wait. Remote work may continue after Saqr stops new actions.',
         done='Concurrent buyers retain separate budgets and understandable queues. Stop prevents new dispatch; uncertain work is reconciled before retry.'),
    dict(id='P4', refs='04.06 08.02 08.04 10.05 14.01',
         now='Versioned artifacts, local deployment recipes and local database recovery checks exist.',
         missing='Readiness, safe shutdown, updates and recovery rehearsed on the actual pilot host.',
         cost='Operating ownership, rehearsals and possibly temporary spare capacity.',
         done='Show normal, busy and failed operation. A bad update or restart preserves cases, current permissions and newer usage. Choose one reproducible setup method.'),
    dict(id='P5', refs='01.01 12.02 12.04 13.01 13.04',
         now='One saved case, five specialist roles, qualification/comparison tools, buyer mandates and sandbox correspondence exist.',
         missing='The full live journey: Outlook, reply handling, bounded negotiation and buyer-approved final notices.',
         cost='Substantial email, waiting, interpretation and exception-handling work; a mailbox connection alone is insufficient.',
         done='A permitted case reaches an approved award/rejection message. The buyer can inspect, pause and take over; stale approvals and uncertain sends cannot cause blind repeats.'),
    dict(id='T1', refs='02.01 03.01 03.06 08.03 11.02',
         now='An online model works through Model Service. Evidence search and scoring use local CPU.',
         missing='The class GPU hardware/model choice, measured document limits, concurrent load, startup times and paid cost comparison.',
         cost='Setup, answer scoring and full-cost assumptions; a different class model limits direct hardware comparisons.',
         done='One matched workload records quality, waits, memory, failures and cold/warm cost. Compare with the online baseline; do not treat free class access as a commercial saving.'),
    dict(id='T2', refs='01.04 02.04 03.04',
         now='Versioned evidence caches exist. These are different from reusing the main model’s instruction processing.',
         missing='A measured comparison of built-in prefix reuse off/on for Saqr’s repeated instructions.',
         cost='Extra memory, limited benefit on different inputs and buyer-data isolation checks.',
         done='Adopt only if total case waiting or paid cost improves with correct current facts. This saves input processing; it does not speed all answer generation.'),
    dict(id='T3', refs='02.02 02.03 03.03 05.04',
         now='Local embedding and scoring batches work. Main-model serving settings have not been established by that.',
         missing='A fair engine comparison with quick buyer requests alongside long research and quotation inputs.',
         cost='Helping one request type can delay another; grouping and memory settings need measurement.',
         done='Use supported batching and long-input handling. Keep a setting only if useful completions improve without unacceptable waits, starvation or weaker answers.'),
    dict(id='T4', refs='05.01 05.02 06.02 06.05',
         now='Two-GPU class work is planned. GPU memory, interconnect, model and serving engine are not selected.',
         missing='Evidence for feasible independent copies or a supported model split on those actual devices.',
         cost='Copies need full model memory; splits add communication. Lighter formats can change answer quality.',
         done='Compare one copy versus two if each fits, or a required supported split. Keep the simplest arrangement meeting quality/capacity needs; assume no K2 fit or speed gain.'),
    dict(id='L1', refs='02.06 04.02 04.03 04.04 09.02 09.03',
         now='A shared case coordinator and one replaceable generation-model connection exist.',
         missing='No measured product requirement for a distributed serving fleet or separate prompt/answer pools.',
         cost='More services, transfers, idle resources and recovery responsibilities.',
         done='Reconsider when simpler serving cannot meet a measured model-fit or demand need. Selected fleet labs can still be useful class learning.'),
    dict(id='L2', refs='08.05 08.11 09.01',
         now='One main generation route plus separate evidence-search models. No automatic generation-model selector.',
         missing='A demonstrated task-level advantage after routing mistakes, extra attempts and operating costs.',
         cost='Several model behaviours, wrong choices, loading delays and more evaluation work.',
         done='Reconsider only when the complete routed service beats the single-model baseline on required quality, cost and waiting.'),
    dict(id='L3', refs='05.06 06.04 07.02 07.05',
         now='Application queues and fixed limits exist. They are not GPU-sharing or automatic serving controllers.',
         missing='Competing device workloads or repeated demand problems that defeat simple allocation.',
         cost='Interference, isolation checks, additional scheduling rules and unstable control decisions.',
         done='Use simple supported allocation first. Add special sharing, placement or adaptive control only for a demonstrated need and measured overall benefit.'),
    dict(id='L4', refs='09.04 10.03 10.04 11.05 12.01',
         now='Local deployment recipes, version controls and deterministic spending limits already exist.',
         missing='Target-host operating acceptance. Extra operational agents or a second deployment tool are not prerequisites.',
         cost='More privileged automation, migration and duplicated tool maintenance.',
         done='Keep named people and reviewed scripts. P2/P4 cover required cost/recovery work; add a platform or agent only when it solves a recurring problem better.'),
    dict(id='L5', refs='08.10',
         now='Existing model artifacts; no Saqr fine-tuning or LoRA adaptation.',
         missing='A persistent specific error after simpler fixes, suitable training examples and independent test cases.',
         cost='Data preparation, training, release checks and ongoing adaptation maintenance.',
         done='Revisit in the later capstone only if training beats better evidence, instructions and workflow on unseen examples. Supplier facts still require current sources.'),
]

assert [r['id'] for r in ROWS] == list(GROUPS)
assert all(set(r['refs'].split()) <= set(CONCEPTS) for r in ROWS)

row_html = []
report = []
for row in ROWS:
    key = row['id']
    group = GROUPS[key]
    related = [cid for cid, c in CONCEPTS.items() if c['priorityPlan']['group'] == key]
    all_refs = list(dict.fromkeys([*row['refs'].split(), *related]))
    references = []
    for cid in row['refs'].split():
        concept = CONCEPTS[cid]
        label = f"W{cid} · {concept['simpleConcept']['topic']}"
        references.append('<li>' + link('#point-' + key + '-' + cid.replace('.', '-'), label) + '</li>')
    course = '<ul class="concept-bullet">' + ''.join(references) + '</ul>'
    course += '<details class="work-detail"><summary>Course names & all linked points</summary>'
    for cid in all_refs:
        concept = CONCEPTS[cid]
        course += '<p id="point-' + key + '-' + cid.replace('.', '-') + '" class="course-reference"><strong>W' + cid + '</strong> · ' + escape(concept['title']) + '<br>'
        course += escape(concept['meaning']) + '<br>' + link(concept['pointReference']['lesson'], 'Lesson ↗', True)
        course += ' · ' + link(COURSE_URL + '#' + concept['pointReference']['anchor'], '80-point table ↗', True) + '</p>'
    course += '</details>'
    priority = '<span class="week-number">' + key + '</span><strong>' + escape(group['title']) + '</strong><p class="timing">' + escape(group['stage']) + '</p>'
    current = '<div class="cell-notes">' + block('Has now', row['now']) + block('Still missing', row['missing']) + '</div>'
    action_label = 'Proposed product work' if key.startswith('P') else 'Class experiment' if key.startswith('T') else 'Keep the simpler choice'
    action = '<div class="cell-notes">' + block(action_label, group['action']) + block('Done / worth keeping when', row['done']) + '</div>'
    value = '<div class="cell-notes">' + block('Value to Saqr', group['value']) + block('Cost / complication', row['cost']) + '</div>'
    limits = '<div class="cell-notes">' + block('Leave out / boundary', group['limit']) + '</div>'
    category = 'product' if key.startswith('P') else 'gpu' if key.startswith('T') else 'later'
    row_html.append('<tbody id="' + key + '" data-category="' + category + '"><tr><th class="week-cell" scope="row">' + priority + '</th><td class="course-cell">' + course + '</td><td class="current-cell">' + current + '</td><td class="recommend-cell">' + action + '</td><td class="show-cell">' + value + '</td><td class="boundary-cell">' + limits + '</td></tr></tbody>')
    report.append({**group, **row, 'category': category, 'allCoursePoints': all_refs})

css_hash = sha(OUT / 'review.css')[:12]
js_hash = sha(OUT / 'column-resize.js')[:12]
html = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course priorities · Separate discussion table</title><link rel="stylesheet" href="review.css?v=''' + css_hash + '''"><script src="column-resize.js?v=''' + js_hash + '''" defer></script></head><body>
<header><div><p class="eyebrow">SAQR / MANZOOR’S COURSE / PROPOSED PRODUCT PLAN</p><h1>What I would take from your course</h1></div><p class="meta">22 OCTOBER 2026<br>Separate priorities table</p></header>
<main id="course-map"><div class="orientation"><p class="main-point"><strong>Your course → what Saqr has → what I propose → its value and limits.</strong></p><p>Five product priorities, four experiments on the two class GPUs, and five things to defer. <strong>The original 80-point table and your saved decisions remain separate.</strong> These are recommendations for discussion, not an approved product roadmap.</p><p class="build-summary"><strong>Suggested order:</strong> Start P1 and P2 now. Finish P5 using those checks; complete P3 and P4 before a shared live pilot. The GPU experiments inform hosting rather than committing Saqr to a fleet.</p></div>
<nav class="week-jumps" aria-label="Choose a group"><span>READ BY GROUP</span>''' + link('#P1', 'Product · 5') + link('#T1', 'Two GPUs · 4') + link('#L1', 'Later · 5') + link(COURSE_URL + '#course-map', 'Original 80 points ↗', True) + '''<button id="reset-column-widths" type="button" title="Reset widths for this separate table only" hidden>Reset widths</button></nav>
<table aria-label="Separate course priorities mapped to Saqr build, proposed work, value and exclusions"><colgroup><col class="week-col"><col class="concept-col"><col class="current-col"><col class="recommend-col"><col class="show-col"><col class="personal-col"></colgroup><thead><tr><th scope="col">Priority / timing</th><th scope="col">2 · Course points<br><span>Exact map reference · plain concept</span></th><th scope="col">3 · What Saqr has<br><span>Has now · Still missing</span></th><th scope="col">4 · What I propose<br><span>Concrete work · Completion check</span></th><th scope="col">5 · Value / cost<br><span>Why it matters · Added burden</span></th><th scope="col">6 · Leave out for now<br><span>Boundary · Revisit condition</span></th></tr></thead>''' + ''.join(row_html) + '''</table>
<details id="sources"><summary>Sources, status and what stays unchanged</summary><p>This table summarises the earlier five product priorities, four GPU experiments and deliberate deferrals. It uses the preserved signed-in course scan from 20 October and the 22 October build checkpoint. The live Hub showed that it was closed when rechecked. Point IDs identify the existing course map, not official slide numbers. The detailed Week 14 lesson was unavailable; its demonstration points use the public outline. Links to the original table retain that page’s saved filters, so a point may be hidden until you choose another filter there.</p><p>Local search, vectors and TinyBERT have run. The latest recorded real-model run reviewed all 28 material items (21 supported, seven unclear), then stopped before correction. The newest completion repair has offline engineering proof only. A fresh successful completion, independent sourcing quality and full live five-agent journey remain unproven. ''' + link('/' + SOURCE['currentCheckpoint']['source'], 'Latest repair evidence', True) + '''</p><p>The two-GPU class work is planned; hardware, model, engine and exact comparisons still need agreement with Manzoor. Product deferral does not waive assigned labs. Expected value is a hypothesis or required protection, not a measured saving or result. The existing approved comparison study is unchanged.</p><p>The original table, saved decisions, filters, widths, Master v2.5, course source text and other-chat implementation remain unchanged by this separate plan. This page has independent resize preferences and no personal-decision or filter script. No model call, crawling, mailbox connection, message, purchase or PDF was made.</p><p>''' + link('review.json', 'Structured priorities') + ' · ' + link('verification.json', 'Preservation checks') + '</p></details></main><footer>Discussion recommendations only · Original course table and Master unchanged.</footer></body></html>'
(OUT / 'index.html').write_text(html)
dump('review.json', {'date': '2026-10-22', 'purpose': 'Separate course-to-product priorities table for discussion with Manzoor', 'rows': report, 'master': SOURCE['activeMaster'], 'currentCheckpoint': SOURCE['currentCheckpoint'], 'scope': 'Recommendations only; no personal decisions, roadmap or Master change.'})

class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = []; self.links = []; self.rows = 0; self.columns = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag in ['a', 'link', 'script']: self.links.append(a.get('href', a.get('src', '')))
        if tag == 'tbody': self.rows += 1
        if tag == 'col': self.columns += 1

check = Check(); check.feed(html)
assert check.rows == 14 and check.columns == 6 and len(check.ids) == len(set(check.ids))
assert set(CONCEPTS) == set(cid for row in report for cid in row['allCoursePoints'])
assert all(sha(ORIGINAL / name) == value for name, value in BASELINE['restoredFiles'].items())
assert 'saqr.course-fit.' not in (OUT / 'column-resize.js').read_text()
assert 'decision-controls.js' not in html
changed = [p for p, value in BASELINE['protectedFiles'].items() if not (ROOT / p).is_file() or sha(ROOT / p) != value]
locked = [p for p in BASELINE['protectedFiles'] if '/reference/' in p or '/reference-v2.5/' in p or '/COURSES/' in p or '/REQUIREMENTS/OFFICIAL/' in p or '/REQUIREMENTS/SAQR_MASTER_' in p]
assert all(sha(ROOT / p) == BASELINE['protectedFiles'][p] for p in locked)
dump('scope.json', {'authorization': 'Put the recommended priorities in another table using the same format, instead of changing the original eighty-point course table.', 'restoredOriginalFiles': list(BASELINE['restoredFiles']), 'separateTableRows': 14, 'originalPreferences': 'Not modified; new widths use a separate key', 'exclusions': ['Master and course text', 'Product and other-chat work', 'Saved personal choices, filters and original widths', 'New experiments or supplier communication'], 'priorUpdatePreserved': BASELINE['archivedMisunderstoodUpdate']})
dump('verification.json', {'rows':14, 'columns':6, 'groups':dict(Counter(row['category'] for row in report)), 'all80CoursePointsReferenced':True, 'originalSevenFilesRestoredExactly':True, 'originalPreferenceScriptsUnchanged':True, 'separateWidthStorage':True, 'sourceFilesCompared':len(BASELINE['protectedFiles']), 'lockedMasterAndCourseFilesExact':len(locked), 'concurrentExternalChangesObserved':changed, 'filesOutsideReviewWrittenByThisTask':[], 'MasterUnchanged':True, 'browserCheck':'Pending'})
for url in check.links:
    u = urlsplit(url)
    if u.scheme: continue
    if not u.path:
        assert unquote(u.fragment) in check.ids
        continue
    path = ROOT / unquote(u.path.lstrip('/')) if u.path.startswith('/') else OUT / unquote(u.path)
    assert path.is_file(), url
print(json.dumps({'rows':14, 'columns':6, 'coursePointsReferenced':80, 'originalTableRestored':True, 'MasterUnchanged':True}))

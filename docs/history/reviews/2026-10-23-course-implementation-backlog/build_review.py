"""Render the separate editable backlog review; no product mutations."""
from pathlib import Path
from html import escape as h
import json

D = Path(__file__).resolve().parent
B = json.loads((D / 'backlog.json').read_text())
E = B['evidence']


def li(items):
    return '<ul>' + ''.join('<li>' + h(s) + '</li>' for s in items) + '</ul>'


def source(key):
    e = E[key]
    return (
        '<a class="source" href="/' + h(e['path']) + '"><code>' + h(e['path'])
        + '</code><span>L' + str(e['line']) + ' · ' + e['sha256'][:10]
        + '</span></a><p class="source-note">' + h(e['finding']) + '</p>'
    )


def card(p):
    tag = 'green' if p['id'] == 'V02' else 'amber' if p['id'].startswith(('V', 'G')) else 'navy'
    content = (
        '<article class="package" id="' + p['id'] + '"><header><div><span class="mono">'
        + h(p['id']) + ' · ' + h(p['priority']) + '</span><h3>' + h(p['title'])
        + '</h3></div><span class="tag ' + tag + '">' + h(p['status']) + '</span></header>'
    )
    content += (
        '<div class="package-body"><section><h4 class="green-text">Already exists</h4>'
        + li(p['exists']) + '</section><section><h4 class="amber-text">Remaining gap</h4><p>'
        + h(p['gap']) + '</p></section><section class="change"><h4>Bounded next change</h4>'
        + li(p['proposedChange']) + '</section><section class="done"><h4>Done when</h4>'
        + li(p['doneWhen']) + '</section>'
    )
    if p['decisionNeeded']:
        content += '<p class="decision"><strong>Resolve before code / execution:</strong> ' + h(p['decisionNeeded']) + '</p>'
    content += (
        '<div class="package-bottom"><section><h4>Reuse / inspect</h4><div class="touchpoints">'
        + ''.join('<a href="/' + h(path) + '">' + h(path) + '</a>' for path in p['touchpoints'])
        + '</div></section><section><h4>Keep these boundaries</h4>' + li(p['boundaries'])
        + '</section></div>'
    )
    concepts = ', '.join('<a href="/ai-production-course-plan.html#concept-' + c.replace('.', '-') + '">W' + h(c) + '</a>' for c in p['concepts'])
    depends = ', '.join('<a href="#' + d + '">' + d + '</a>' for d in p['dependsOn']) or 'Independent planning'
    return content + '<footer><span>Course: ' + concepts + '</span><span>Depends on: ' + depends + '</span></footer></div></article>'


out = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Course decisions to implementation backlog</title><link rel="stylesheet" href="review.css"></head><body><header class="masthead"><div><p class="eyebrow">SAQR / APPROVED COURSE DIRECTION → BUILD PLAN</p><h1>What to build next</h1><p class="subtitle">A code-grounded backlog from your saved choices. Reuse what exists, close specific gaps, then collect evidence.</p></div><div class="edition">23 OCTOBER 2026<br>Master v2.6 · separate planning review</div></header><nav aria-label="Backlog sections"><a href="#start">Start here</a><a href="#build">Build order</a><a href="#validation">Validation &amp; class work</a><a href="#mapping">All 24 choices</a><a href="#evidence">Code evidence</a></nav><main>"""
out += """<section id="start" class="start"><div class="recommendation"><p class="eyebrow">FIRST PROPOSED BUILD BATCH · B01</p><h2>Explain case time and full cost</h2><p>The system already records attempts, model duration and usage. Join those records into a clear case-stage view, then add only the missing boundaries. This gives the later workload and release checks a measurable baseline.</p><a class="primary-link" href="#B01">Inspect the bounded batch →</a></div><aside class="scope"><h2>Direction is approved.<br>Code batches are next.</h2><p>Each batch still needs its concrete before/after, affected files and acceptance checks before implementation.</p><p>The Master, accepted 98-topic table, saved choices, percentages and column widths remain unchanged.</p><a href="/docs/reviews/2026-10-23-master-course-adoption/index.html">Approved revision and exact scope ↗</a></aside></section>"""
out += """<section class="counts" aria-label="Decision coverage"><div><strong>24</strong><span>saved choices accounted for</span></div><div><strong>21</strong><span>Use · reuse, complete or validate</span></div><div><strong>2 + 1</strong><span>Later + Test first preserved</span></div><div><strong>56</strong><span>unselected · no new commitment</span></div></section>"""
steps = [('B01', 'Measure time & cost'), ('B02', 'Bound shared work'), ('B03', 'Readiness & safe stop'), ('B04', 'Release & recover'), ('B05', 'Prove useful capacity')]
out += '<ol class="sequence" aria-label="Proposed build sequence">' + ''.join(
    '<li><span>' + str(i + 1).zfill(2) + '</span><a href="#' + pid + '">' + label + '</a><small>' + pid + '</small></li>'
    for i, (pid, label) in enumerate(steps)
) + '</ol>'
status = next(p for p in B['packages'] if p['id'] == 'V01')['exists'][1]
out += '<section class="note"><strong>Fresh implementation evidence:</strong> <span id="live-status">' + h(status) + '</span> <a href="#V01">V01 retains the exact boundary.</a> A Partial result can be correctly reviewed while supplier capability, availability and full sourcing completion remain unresolved.</section>'
out += """<section id="build"><div class="section-heading"><p class="eyebrow">FIVE BOUNDED BATCHES</p><h2>Build order</h2><p>These are proposed implementation slices. Existing code and gaps are distinguished in every card. Numeric targets remain the approved design targets in Master §9.</p></div><div class="packages">"""
for pid in B['order']:
    out += card(next(p for p in B['packages'] if p['id'] == pid))
out += """</div></section><section id="validation"><div class="section-heading"><p class="eyebrow">KEEP EXISTING WORK AND CLASS EXPERIMENTS VISIBLE</p><h2>Validation &amp; class work</h2><p>Consume the other chat’s audit, validate the implemented retrieval stages, and keep the two-GPU exercise on its separately bounded class track.</p></div><div class="packages">"""
for pid in B['parallel']:
    out += card(next(p for p in B['packages'] if p['id'] == pid))
out += """</div></section><section id="mapping"><div class="section-heading"><p class="eyebrow">COMPLETE DECISION COVERAGE</p><h2>Every saved choice has a place</h2><p>21 Use, two Later and one Test first. Saved labels are retained exactly. A Use choice may require evidence or a class comparison before product adoption.</p></div><div class="table-wrap"><table><thead><tr><th>Course concept</th><th>Saved choice</th><th>Backlog / treatment</th><th>Original map</th></tr></thead><tbody>"""
for r in B['mapping']:
    label_class = 'amber' if r['savedValue'] != 'use' else 'green'
    links = ' · '.join('<a class="backlog-link" href="#' + p + '">' + p + '</a>' for p in r['backlog']) or '<span class="mono">DEFERRED</span>'
    related = '<small>Also: ' + ', '.join(h(n) for n in r['nlpReferences']) + '</small>' if r['nlpReferences'] else ''
    out += (
        '<tr data-concept="' + r['id'] + '"><td><code>W' + r['id'] + '</code><strong>' + h(r['concept'])
        + '</strong></td><td><span class="tag ' + label_class + '">' + h(r['savedLabel'])
        + '</span></td><td>' + links + '<p>' + h(r['treatment']) + '</p></td><td><a href="'
        + h(r['source']) + '">Course point ↗</a>' + related + '</td></tr>'
    )
out += '</tbody></table></div><p class="preserve">The 56 unselected concepts remain unselected. The original 98-topic course table is preserved. This backlog does not change its wording, percentages or mappings.</p></section>'
out += '<section id="decisions"><div class="section-heading"><p class="eyebrow">RESOLVE AT THE RELEVANT BATCH</p><h2>Five bounded decisions remain</h2></div>' + li(B['openDecisions']) + '</section>'
out += '<section id="evidence"><div class="section-heading"><p class="eyebrow">INSPECTED CURRENT SOURCES</p><h2>Evidence behind the backlog</h2><p>Paths, line anchors and file hashes tie each finding to this inspection. The current code may advance in the other chat; this review remains a dated planning snapshot.</p></div><div class="evidence-grid">'
for k in E:
    out += '<section class="evidence-item">' + source(k) + '</section>'
out += '</div></section><section class="exclusions"><h2>Scope of this review</h2>' + li(B['exclusions']) + '</section>'
out += '<footer class="page-footer"><a href="backlog.json">Structured backlog</a><a href="SOURCE_SNAPSHOT.json">Source hashes</a><a href="verification.json">Verification</a><span>Editable HTML + JSON · no product changes, model calls or PDF export</span></footer></main></body></html>'
(D / 'index.html').write_text(out)
print('Rendered 8 work packages, 24 decision mappings and ' + str(len(E)) + ' source evidence entries.')

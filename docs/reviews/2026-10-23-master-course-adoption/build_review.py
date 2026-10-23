"""Render the isolated course-adoption review using the existing local renderer."""
from pathlib import Path
from html import escape
import ast
import hashlib
import json
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
if (OUT/'ADOPTION.json').exists():
    raise SystemExit('This approved review is frozen. Use the current adoption record; do not regenerate it.')
changes = json.loads((OUT/'changes.json').read_text())
decisions = json.loads((OUT/'decision-reconciliation.json').read_text())
scope = json.loads((OUT/'scope.json').read_text())
renderer = ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py'
functions = [node for node in ast.parse(renderer.read_text()).body
             if isinstance(node, ast.FunctionDef) and node.name in {'inline','render'}]
env = {'escape':escape, 're':re}
exec(compile(ast.Module(body=functions,type_ignores=[]),str(renderer),'exec'),env)


def render(text):
    return env['render'](text).replace('href="/src/','href="/web/src/')


def e(value):
    return escape(str(value), quote=True)


def shell(title, body):
    css_hash = hashlib.sha256((OUT/'review.css').read_bytes()).hexdigest()[:12]
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><link rel="stylesheet" href="review.css?v={css_hash}"></head>
<body><header><div><p class="eyebrow">SAQR / MASTER REVISION REVIEW</p><h1>{e(title)}</h1></div>
<p class="status">Proposed v2.6 · 23 October 2026<br><strong>Master v2.5 remains active</strong></p></header>
{body}<footer>Separate approval draft · Saved decisions, accepted course table and other-chat implementation preserved.</footer></body></html>'''


summary = [
    ('Test on GPUs first','Preserve the saved Use selections for batching, PagedAttention and serving. Test them on the class setup before product adoption. The Test first overview is proposed as the same bounded exercise.'),
    ('Complete shared-service controls','Specify buyer/team capacity, simple waiting order, dependency readiness and safe shutdown before shared use. These are requirements to finish and test.'),
    ('Measure useful work and full cost','Reuse current records to explain queueing, model time, failures and complete-case cost. Keep unobservable provider phases and missing prices unknown.'),
    ('Record what is built','Describe hybrid and TinyBERT as implemented and locally enabled. Retain failed real tests, the pending repair result and independent quality gates.'),
    ('Keep the existing study','Retain the five roles, buyer authority, research questions, 40 episodes and 240 controller runs. No unselected concept becomes an approved addition or deletion.'),
]
overview = '<ol class="overview">'+''.join('<li><strong>'+e(title)+'</strong><p>'+e(text)+'</p></li>' for title,text in summary)+'</ol>'
groups = list(dict.fromkeys(item['group'] for item in changes['changes']))
group_links = ''.join(f'<a href="#group-{i}">{e(group)}</a>' for i,group in enumerate(groups))
change_html = []
for i,group in enumerate(groups):
    cards = []
    for item in changes['changes']:
        if item['group'] != group:
            continue
        refs = ' · '.join('W'+cid for cid in item['concepts']) or 'Reference metadata'
        cards.append(f'''<article class="change" id="change-{e(item['id'])}" data-change="{e(item['id'])}">
<div class="change-title"><h3>{e(item['title'])}</h3><p>§{e(item['section'])} · {e(refs)}</p></div>
<div class="comparison"><section class="before"><h4>Approved v2.5</h4>{render(item['before'])}</section>
<section class="after"><h4>Proposed wording</h4>{render(item['after'])}</section></div></article>''')
    change_html.append(f'<section class="change-group" id="group-{i}"><h2>{e(group)}</h2>'+''.join(cards)+'</section>')

rows = []
for row in decisions['rows']:
    refs = ', '.join(f'<a href="#change-{e(key)}">{e(key)}</a>' for key in row['changes']) or 'Retain current scope'
    label = row['savedLabel'] if row['selected'] else 'No saved selection'
    rows.append(f'''<tr data-decision="{e(row['id'])}"><th scope="row"><a href="{e(row['source'])}">W{e(row['id'])}</a><span>{e(row['courseConcept'])}</span></th>
<td>{e(label)}</td><td>{e(row['proposedTreatment'])}<small>{refs}</small></td></tr>''')
decision_table = '<div class="table-wrap"><table class="decisions"><thead><tr><th>Course concept</th><th>Your saved choice</th><th>Effect on this draft</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
sync_html = ''.join('<article class="sync-group"><h3>'+e(group['kind'])+'</h3><p>'+e(group['purpose'])+'</p><ul>'+''.join('<li><code>'+e(path)+'</code></li>' for path in group['paths'])+'</ul></article>' for group in scope['requiredSynchronization'])
activation = '<div class="table-wrap"><table><thead><tr><th>Draft cover</th><th>Only after approval</th></tr></thead><tbody>'+''.join('<tr><td>'+render(item['before'])+'</td><td>'+render(item['after'])+'</td></tr>' for item in changes['activationMetadata'])+'</tbody></table></div>'
body = f'''<nav><a href="#decision">Decision</a><a href="#changes">Exact changes</a><a href="#choices">All 80 concepts</a><a href="#sync">Synchronization</a><a href="proposed.html">Full proposed Master →</a></nav>
<main><section class="lead" id="decision"><p class="kicker">APPROVAL PENDING</p><h2>Carry the course choices into the Master</h2>
<p>This review turns the saved course decisions into specific proposal wording. It contains {len(changes['changes'])-3} body replacements or additions and three cover changes. Approved v2.5 is preserved as the source; proposed v2.6 becomes active only after approval.</p>
<div class="counts"><span><strong>21</strong> Use in Saqr</span><span><strong>2</strong> Later</span><span><strong>1</strong> Test first</span><span><strong>56</strong> Unselected</span></div>
{overview}<div class="approval"><strong>Decision to approve</strong><p>Adopt the proposed wording and the required synchronization below, including the bounded interpretation of W01.05 Test first. Preserve v2.5 and activate its successor as v2.6. Runtime implementation, experiments, spending and releases remain separately authorized work.</p></div>
<p class="source-links"><a href="proposed.html">Read the full draft</a> · <a href="proposed-master-v2.6.md">Editable Markdown</a> · <a href="master-v2.5-to-proposed-v2.6.diff">Exact patch</a> · <a href="baseline/master-v2.5.md">Preserved v2.5</a> · <a href="verification.json">Verification</a></p></section>
<section id="changes"><h2>Exact before and after</h2><p>Every other Master passage stays byte-for-byte unchanged. New requirements are proposed work; local implementation is identified separately from measured quality.</p><div class="group-links">{group_links}</div>{''.join(change_html)}</section>
<section id="choices"><h2>All 80 course decisions</h2><p>The original browser selections have been read without editing them. Blank and Not required labels both have an empty saved value; neither means Skip. The confirmed GPU-first answer refines W02.02, W02.03 and W08.01 while retaining their saved Use values.</p>{decision_table}</section>
<section id="sync"><h2>What approval would update</h2><p>Only active proposal representations and their source metadata are synchronized. Dated implementation history, original feedback and course bodies retain their meaning and provenance. Newly discovered changes outside this inventory must be shown before they are applied.</p>{sync_html}<h3>Cover activation after approval</h3>{activation}<p>Preserve previous bytes before writing. Verify the exact approved body patch, active reader, archive chain and saved preferences before reporting adoption.</p></section>
</main>'''
(OUT/'index.html').write_text(shell('Course decisions for the Master',body))
proposed = (OUT/'proposed-master-v2.6.md').read_text()
(OUT/'proposed.html').write_text(shell('Proposed Master v2.6','<nav><a href="index.html">← Back to the decision review</a><a href="proposed-master-v2.6.md">Editable Markdown</a><a href="master-v2.5-to-proposed-v2.6.diff">Exact patch</a></nav><main class="proposal"><p class="draft-banner">Review draft · Awaiting approval · v2.5 remains active</p>'+render(proposed)+'</main>'))
print(json.dumps({'review':str(OUT/'index.html'),'fullDraft':str(OUT/'proposed.html'),'decisions':len(rows)},indent=2))

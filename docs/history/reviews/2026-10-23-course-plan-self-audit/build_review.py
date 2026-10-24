"""Render separate review pages. No active product sources are modified."""
from pathlib import Path
from html import escape as h
import json
import re

D = Path(__file__).resolve().parent
R = D.parents[2]
read = lambda n: json.loads((D/n).read_text())
A, P, T, C, S = [read(n) for n in ["audit.json", "audited-plan.json", "traceability-98.json", "proposal-changes.json", "scope.json"]]
def ul(items):
    return "<ul>" + "".join("<li>"+h(x)+"</li>" for x in items) + "</ul>"
def table(head, rows, cls=""):
    return '<div class="table-wrap"><table class="'+cls+'"><thead><tr>'+''.join('<th>'+h(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def link(path, text=None):
    return '<a href="/'+h(path)+'">'+h(text or path)+'</a>'
def shell(title, body, active):
    nav = [('index.html','Audit'),('plan.html','Concrete plan'),('traceability.html','All 98 rows'),('changes.html','Exact changes'),('proposal.html','Full Production draft')]
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+h(title)+'</title><link rel="stylesheet" href="review.css"></head><body><header class="masthead"><div><p class="eyebrow">SAQR / MASTER v2.6 / BOTH COURSES</p><h1>'+h(title)+'</h1><p class="subtitle">Concrete implementation packages and a matching AI in Production companion. Review only; active sources are preserved.</p></div><p class="edition">23 OCTOBER 2026<br>PREPARED FOR APPROVAL</p></header><nav aria-label="Review pages">'+''.join('<a '+('aria-current="page" ' if p==active else '')+'href="'+p+'">'+t+'</a>' for p,t in nav)+'</nav><main>'+body+'</main><footer class="page-footer"><a href="verification.json">Verification</a><a href="SOURCE_SNAPSHOT.json">Source snapshot</a><a href="scope.json">Exact scope</a><span>No product implementation, model calls, acquisition, submission or exports</span></footer></body></html>').replace('href="/src/ai-project/','href="/web/src/ai-project/')

body = '<section class="opening-grid"><div><p class="eyebrow">AUDIT RESULT</p><h2>The plan needed correction before implementation</h2><p>The prior plan traced 24 older saved Production choices and omitted explicit NLP implementation/data packages. The latest mapping contains <strong>47 NLP + 51 Production rows</strong>. The corrected plan now accounts for every row and keeps later work and class assignments separate.</p><p>Master v2.6 already defines the governing scope and design targets. Its locked source remains unchanged. This review prepares a faithful eleven-section course companion and a concrete implementation plan.</p></div><aside><h3>What is already complete</h3><p>The bounded Saved-only research trial passed <strong>26/26 material support checks</strong>. Its result stayed <strong>Partial</strong>; supplier qualification, independent quality and the full-case outcome remain open.</p>'+link("docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json","Read the actual result →")+'</aside></section>'
body += '<section class="counts" aria-label="Audit coverage">'+''.join('<div><strong>'+n+'</strong><span>'+t+'</span></div>' for n,t in [('98','rows traced'),('10','workstreams'),('30','bounded slices'),('14','exact wording changes')])+'</section>'
body += '<section><p class="eyebrow">ONE ACTIVE PATH</p><h2>Freeze the baseline, then prepare the first evidence contracts</h2><p>Start with F0’s current five-role acceptance inventory. Prepare N02.1’s language labels/contracts and B01.1’s read-only timing/cost report. Use those gaps to propose the smallest code slices; then complete shared controls, draining and a reproducible candidate before frozen evaluation.</p><p>The earlier 11–18-day range covered core Production preparation only. It does not include the now-explicit NLP packages, independent annotation/review, team identity, external hosting, 240 main runs or GPU bring-up. Re-estimate from the baseline instead of promising a calendar.</p><a class="action" href="plan.html">Inspect every deliverable and acceptance gate →</a></section>'
body += '<section><p class="eyebrow">SELF AUDIT</p><h2>Findings and corrections</h2>'
for f in A['findings']:
    body += '<article class="finding"><div><code>'+f['id']+'</code><span class="severity">'+f['severity']+'</span></div><div><h3>'+h(f['finding'])+'</h3><p>'+h(f['evidence'])+'</p><p class="correction"><strong>Correction:</strong> '+h(f['correction'])+'</p></div></article>'
body += '</section><section><p class="eyebrow">PROPOSAL BEFORE AND AFTER</p><h2>Align the companion while retaining the main Master</h2><div class="before-after"><div><h3>Before</h3><p>'+h(S['conceptualBefore'])+'</p></div><div><h3>After</h3><p>'+h(S['conceptualAfter'])+'</p></div></div><p>The same Supporting document slot would show the aligned companion and link to the preserved earlier draft. Main Master navigation and the separate NLP body stay intact.</p><a class="action" href="changes.html">Read the 14 exact wording changes →</a></section>'
body += '<section id="scope"><h2>Bounded synchronization</h2><p>After approval, synchronize these six active representations. Proposed contents are saved under <code>proposed-files/</code> for inspection.</p>'+table(['Representation','Prepared version'],[(link(p) if (R/p).exists() else '<code>'+h(p)+'</code>','<a href="proposed-files/'+p+'">Exact proposed file</a>') for p in S['requiredActiveSync']])+ '<p>Also synchronize the active-source/provenance and historical-successor checks in <code>web/tests/course-tab-revision.test.js</code>, <code>web/tests/project-consolidation.test.js</code>, <code>web/tests/master-v2.6-adoption.test.js</code> and <code>web/tests/helpers/local-login-successor.js</code> only where their pinned representations change; add a focused Production-alignment test and a new approval/successor record. Preserve each original assertion’s historical baseline.</p><p><a href="proposed-sync.diff">Download exact content and renderer diff</a></p><h3>Preserved</h3>'+ul(S['preserved'])+'<h3>Excluded from this update</h3>'+ul(S['optionalExcluded'])+'</section>'
(D/'index.html').write_text(shell('Course plan audit and proposal alignment', body, 'index.html'))

body = '<section><p class="eyebrow">TECHNICAL WORK</p><h2>Ten workstreams with explicit contracts</h2><p>Candidate files identify existing code to reuse; they are not blanket permission to edit every file. Each product slice still receives its exact before/after and verification. Current status is based on the completed 23 October audit; dated failures in the map are not duplicated as repairs.</p></section>'
for p in P['phases']:
    body += '<article class="package" id="'+p['id']+'"><header><code>'+p['id']+'</code><h2>'+h(p['title'])+'</h2></header><p class="result">'+h(p['result'])+'</p><ol class="slices">'
    for sid,title,text in p['slices']:
        body += '<li id="'+sid+'"><code>'+sid+'</code><div><h3>'+h(title)+'</h3><p>'+h(text)+'</p></div></li>'
    body += '</ol><div class="package-grid"><section><h3 class="green">Acceptance</h3>'+ul(p['exitGate'])+'</section><section><h3>Verification</h3>'+ul(p['verification'])+'</section><section><h3>Existing touchpoints</h3><ul>'+''.join('<li>'+link(x)+'</li>' for x in p['candidateFiles'])+'</ul></section><section><h3>Required synchronization</h3>'+ul(p['requiredSynchronization'])+'</section></div><footer><p><strong>Dependencies:</strong> '+h(', '.join(p['hardDependencies']) or 'Independent preparation')+' · <strong>Decisions:</strong> '+h(', '.join(p['decisions']) or 'No new operating decision for inspection')+'</p><p>'+h(p['effort'])+'</p></footer></article>'
body += '<section id="decisions"><h2>Resolve values at the slice that needs them</h2>'+table(['Gate','Concrete input still needed','Holds'],[(h(d['id']),h(d['question']),h(d['blocked'])) for d in P['decisions']])+'</section>'
body += '<section><h2>Exact approved study and targets</h2><p><strong>40 episodes: 12 development / 8 validation / 20 held out. 20 × 4 × 3 = 240 main runs. Second-score 80 existing repeat-one outputs.</strong></p>'+table(['Area','Target','Measurement boundary'],[tuple(h(x) for x in row) for row in P['targets']])+'</section><p><a href="audited-plan.json">Structured audited plan</a> · <a href="traceability.html">Every mapped row →</a></p>'
(D/'plan.html').write_text(shell('Concrete implementation plan for both courses',body,'plan.html'))

names = {
    'current_implementation_or_validation':'Implement or validate within current scope',
    'class_experiment':'Bounded two-GPU class work',
    'assigned_class_only':'Assigned lab only',
    'deferred':'Deferred',
    'later_product_stage':'Later live-communication stage',
    'deferred_extra_experiment':'Extra experiment deferred by Master',
}
body = '<section><h2>Every row has a disposition</h2><p>These are the map’s editorial labels, not 98 new approvals. Older personal selections remain separately preserved. A saved deferral or explicit Master boundary takes precedence over a broad topic label.</p>'+table(['Disposition','Rows'],[(h(names[k]),str(v)) for k,v in A['dispositions'].items()])+'</section>'
for course,label in [('nlp','Applied NLP · 47 rows'),('production','AI in Production · 51 rows')]:
    body += '<section><h2>'+label+'</h2>'+table(['Concept','Mapped intent','Concrete treatment'],[
        ('<code>'+t['id']+'</code><strong>'+h(t['title'])+'</strong>',
         '<span class="muted">'+h(t['mappedChoice'])+'</span><p>'+h(t['mappedAction'] or '')+'</p><p><strong>Leave out:</strong> '+h(t['mappedOmission'] or '')+'</p>',
         '<b>'+h(names[t['treatment']])+'</b><p>'+h(t['reason'])+'</p><p>'+''.join('<a class="tag" href="plan.html#'+x+'">'+x+'</a>' for x in t['workstreams'])+'</p>'+('<p class="status-note">'+h(t['statusCorrection'])+'</p>' if t['statusCorrection'] else ''))
        for t in T if t['course']==course], 'trace')+'</section>'
body += '<p><a href="traceability-98.json">Structured 98-row traceability</a> · '+link('docs/reviews/2026-10-22-combined-course-plan/index.html','Original accepted map')+'</p>'
(D/'traceability.html').write_text(shell('Traceability for all 98 course topics',body,'traceability.html'))

body = '<section><h2>Fourteen bounded wording changes</h2><p>Sections 2, 4, 7 and 10 remain byte-identical in the proposed canonical data. The five-role design, original problem discussion, research questions, study counts and buyer authority are retained. The diff also contains the exact six synchronization files and the Supporting label/date adjustment.</p></section>'
for c in C:
    body += '<article class="change" id="'+c['id']+'"><header><code>'+c['id']+' / §'+str(c['section'])+'</code><h2>'+h(c['title'])+'</h2></header><div class="before-after"><section><h3>Before</h3>'+('<pre>'+h(c['before'])+'</pre>' if c['before'] else '<p class="muted">No corresponding passage.</p>')+'</section><section><h3>Proposed wording</h3><div class="change-copy">'+c['after']+'</div></section></div></article>'
body += '<p><a href="proposed-sync.diff">Exact complete synchronization diff</a> · <a href="proposal.html">Read the complete revised proposal →</a></p>'
(D/'changes.html').write_text(shell('Exact AI in Production proposal changes',body,'changes.html'))

article = (D/'proposal-article.html').read_text()
# Canonical app links stay intact in the proposed source. This standalone preview
# translates /src to its real repository path for the static review server.
article = article.replace('href="/src/ai-project/','href="/web/src/ai-project/')
(D/'proposal.html').write_text(shell('AI in Production course companion for review', '<p class="review-banner">Proposed text only. Master v2.6 and the current application remain unchanged until bounded approval.</p>'+article, 'proposal.html'))
print("Rendered audit, work plan, 98-row traceability, exact wording changes and full proposal.")

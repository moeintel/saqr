"""Render the full editable plan. No product or runtime writes."""
from pathlib import Path
from html import escape as h
import json

D=Path(__file__).resolve().parent
P=json.loads((D/'plan.json').read_text())

def ul(items):
    return '<ul>'+''.join('<li>'+h(x)+'</li>' for x in items)+'</ul>'

def table(head,rows,classes=''):
    return '<div class="table-wrap '+classes+'"><table><thead><tr>'+''.join('<th>'+h(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+h(str(x))+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'

def links(paths):
    return '<div class="touchpoints">'+''.join('<a href="/'+h(p)+'">'+h(p)+'</a>' for p in paths)+'</div>'

out='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Full course-adoption implementation plan</title><link rel="stylesheet" href="review.css"></head><body><header class="masthead"><div><p class="eyebrow">SAQR / COURSE DECISIONS → IMPLEMENTATION → EVIDENCE</p><h1>The full implementation plan</h1><p class="subtitle">Build the selected gaps in small reviewed slices. Reuse the current workflow, preserve its authority and measure the result.</p></div><div class="edition">23 OCTOBER 2026<br>Master v2.6 · planning only</div></header><nav aria-label="Full plan"><a href="#overview">Overview</a><a href="#phases">Every phase</a><a href="#gates">Acceptance gates</a><a href="#decisions">Decisions &amp; resources</a><a href="#first">First slice</a><a href="#mapping">24 choices</a><a href="#sources">Sources</a></nav><main>'''
out+='''<section id="overview" class="start"><div class="recommendation"><p class="eyebrow">ONE ACTIVE PATH</p><h2>Baseline → measure → control → rehearse → evaluate</h2><p>First freeze the working baseline and the remaining five-role checks. Then produce the read-only case timing/cost report. Add missing observations, shared-work limits and safe draining in bounded code slices. Rehearse a pinned deployment before expensive frozen evaluation.</p><a class="primary-link" href="#first">Start with B01.1: a read-only measurement report →</a></div><aside class="scope"><h2>What is already proved</h2><p>The bounded saved-source test passed: <strong>26/26 material statements</strong> received complete/current review. No substantive correction was needed.</p><p>The outcome is <strong>Partial</strong>: two public and two local leads. Suitability, availability, terms, handover and a complete five-role outcome remain unproved.</p><a href="/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json">Current audited result ↗</a></aside></section>'''
out+='''<section class="counts" aria-label="Plan coverage"><div><strong>24</strong><span>saved choices preserved</span></div><div><strong>8</strong><span>workstreams · 24 bounded slices</span></div><div><strong>6</strong><span>explicit resource/design decisions</span></div><div><strong>0</strong><span>product changes applied by this plan</span></div></section>'''
out+='<section class="plan-order" aria-label="Recommended delivery order">'+''.join('<a href="#'+key+'"><code>'+key+'</code><span>'+label+'</span></a>' for key,label in [('F0','Freeze baseline'),('B01','Time & cost'),('B02','Shared limits'),('B03','Ready & drain'),('B04','Release & restore'),('B05','Measured study')])+'</section>'
out+='<section class="planning-estimate"><strong>Planning range:</strong> '+h(P['estimates']['core'])+' <span>'+h(P['estimates']['basis'])+'</span><p>'+h(P['estimates']['excluded'])+'</p></section>'
out+='<section class="section-heading"><p class="eyebrow">START USEFUL PREPARATION EARLY</p><h2>Delivery order and hard gates are different</h2></section>'+table(['When','Useful parallel preparation'],P['parallelPreparation'],'two-columns')
out+='<div class="clarifications">'+ul(P['dependencyClarifications'])+'</div>'
out+='<section id="phases"><div class="section-heading"><p class="eyebrow">EVERY SLICE, TOUCHPOINT AND EXIT</p><h2>Detailed phases</h2><p>The file lists are candidate touchpoints for bounded diffs, not permission to change every file. Existing behavior and the proposed result are kept separate.</p></div>'
for phase in P['phases']:
    out+='<article class="package" id="'+phase['id']+'"><header><div><span class="mono">'+phase['id']+'</span><h3>'+h(phase['title'])+'</h3></div><span class="effort">'+h(phase['effort'])+'</span></header><div class="phase-content"><p class="phase-result"><strong>Result:</strong> '+h(phase['result'])+'</p><ol class="slices">'
    for sid,title,body in phase['slices']:
        out+='<li id="'+sid+'"><code>'+sid+'</code><div><h4>'+h(title)+'</h4><p>'+h(body)+'</p></div></li>'
    out+='</ol><div class="phase-grid"><section><h4 class="green-text">Exit gate</h4>'+ul(phase['exitGate'])+'</section><section><h4>Verification</h4>'+ul(phase['verification'])+'</section><section><h4>Candidate files / reuse</h4>'+links(phase['candidateFiles'])+'</section><section><h4>Required synchronization</h4>'+ul(phase['requiredSynchronization'])+'</section></div>'
    deps=', '.join('<a href="#'+x+'">'+x+'</a>' for x in phase['hardDependencies']) or 'Independent planning'
    decisions=', '.join('<a href="#'+x+'">'+x+'</a>' for x in phase['decisions']) or 'No new resource decision for read-only work'
    out+='<footer><span>Hard start dependency: '+deps+'</span><span>Decisions: '+decisions+'</span></footer></div></article>'
out+='</section><section id="gates"><div class="section-heading"><p class="eyebrow">DO NOT ADVANCE ON LABELS ALONE</p><h2>Acceptance and release gates</h2></div>'+table(['Gate','Evidence needed','If unmet'],P['gates'],'three-columns')+'</section>'
out+='<section id="targets"><div class="section-heading"><p class="eyebrow">EXACT APPROVED DESIGN DIRECTION · NOT MEASURED RESULTS</p><h2>Operating and quality targets</h2><p>These targets come from Master §9. Missing targets hold promotion or require a justified pre-test revision; they are never quietly relaxed after seeing test data.</p></div>'+table(['Area','Approved design target','Measurement / limit'],P['targets'],'three-columns')+'</section>'
out+='<section id="decisions"><div class="section-heading"><p class="eyebrow">RESOLVE AT THE RELEVANT SLICE</p><h2>Six decisions with named responsibility</h2></div><div class="decision-grid">'
for d in P['decisions']:
    out+='<article id="'+d['id']+'"><p class="eyebrow">'+d['id']+' · '+h(d['when'])+'</p><h3>'+h(d['question'])+'</h3><p>'+h(d['recommendation'])+'</p><p class="muted"><strong>Owner:</strong> '+h(d['owner'])+'</p><p class="muted"><strong>Holds:</strong> '+h(d['blocked'])+'</p></article>'
out+='</div><section class="budget"><h3>Resource envelope</h3>'+table(['Existing non-labour allocation','USD ceiling'],[['Model / API','200'],['Source / document access','100'],['Hosting / storage','60'],['Contingency','40'],['Total','400']],'two-columns')+'<p>'+h(P['budget']['authority'])+'</p><p>'+h(P['budget']['modelQuota'])+'</p><p>'+h(P['budget']['labour'])+'</p><p>'+h(P['estimates']['schedule'])+'</p></section></section>'
out+='<section id="integrity"><div class="section-heading"><p class="eyebrow">APPLIES TO EVERY CODE SLICE</p><h2>Data, concurrency and privacy rules</h2></div>'+table(['Rule','Implementation requirement'],P['dataAndConcurrencyRules'],'two-columns')+'</section>'
out+='<section id="risks"><div class="section-heading"><p class="eyebrow">STRESS-TEST THE PLAN</p><h2>Main risks and how the plan handles them</h2></div>'+table(['Risk','Mitigation / hold'],P['risks'],'two-columns')+'</section>'
f=P['firstSlice']
out+='<section id="first"><div class="section-heading"><p class="eyebrow">FIRST CONCRETE SLICE · '+f['id']+'</p><h2>'+h(f['title'])+'</h2><p>'+h(f['why'])+'</p></div><div class="before-after"><section><h4>Before</h4><p>'+h(f['before'])+'</p></section><section><h4>After</h4><p>'+h(f['after'])+'</p></section></div><h3 class="small-heading">Report contract to verify first</h3>'+table(['Field group','Required meaning'],f['proposedFields'],'two-columns')+'<div class="first-grid"><section><h3>Five bounded steps</h3>'+ul(f['steps'])+'</section><section><h3>Acceptance</h3>'+ul(f['acceptance'])+'</section></div><h3 class="small-heading">Affected representations</h3>'+ul(f['affectedRepresentations'])+'<p class="next-gate"><strong>Next gate:</strong> '+h(f['nextGate'])+'</p></section>'
out+='<section id="checks"><div class="section-heading"><p class="eyebrow">VERIFICATION AND HANDOVER</p><h2>Checks and evidence package</h2></div><div class="first-grid"><section><h3>Required checks</h3>'+ul(P['requiredChecks'])+'</section><section><h3>Retained release evidence</h3>'+ul(P['releaseEvidence'])+'</section></div></section>'
out+='<section id="mapping"><div class="section-heading"><p class="eyebrow">ALL SAVED DECISIONS RETAINED</p><h2>Course choices → implementation phases</h2><p>21 Use, two Later and one Test first. The 56 unselected concepts remain unselected. No wording, percentage, width or mapping in the original 98-topic table is changed.</p></div><div class="table-wrap mapping"><table><thead><tr><th>Concept</th><th>Saved choice</th><th>Plan phase</th></tr></thead><tbody>'
for row in P['mapping']:
    phases=row['backlog']
    phase_links=' · '.join('<a href="#'+x+'">'+x+'</a>' for x in phases) or 'Deferred'
    out+='<tr data-concept="'+row['id']+'"><td><code>W'+row['id']+'</code><strong>'+h(row['concept'])+'</strong></td><td>'+h(row['savedLabel'])+'</td><td>'+phase_links+'</td></tr>'
out+='</tbody></table></div></section>'
out+='<section id="sources"><div class="section-heading"><p class="eyebrow">CURRENT CODE AND APPROVED AUTHORITY</p><h2>Source evidence</h2><p>Line anchors and hashes pin the inspected current files. The four-arm runner gap is scoped to the searched current source/evaluation paths; protocol labels are not execution evidence.</p></div><div class="evidence-grid">'
for e in P['evidence'].values():
    out+='<section class="evidence-item"><a class="source" href="/'+h(e['path'])+'"><code>'+h(e['path'])+'</code><span>L'+str(e['line'])+' · '+e['sha256'][:10]+'</span></a><p class="source-note">'+h(e['finding'])+'</p></section>'
out+='</div><p class="authority-links"><a href="/'+P['master']+'">Approved Master v2.6</a> · <a href="/docs/reviews/2026-10-23-course-implementation-backlog/index.html">Original backlog</a> · <a href="/docs/reviews/2026-10-22-combined-course-plan/index.html">Accepted 98-topic table</a></p></section>'
out+='<section class="exclusions"><h2>Scope stays bounded</h2>'+ul(P['exclusions'])+'</section><footer class="page-footer"><a href="plan.json">Structured full plan</a><a href="SOURCE_SNAPSHOT.json">Source snapshot</a><a href="verification.json">Plan verification</a><span>Editable HTML/JSON · no product implementation, model call, spend or export</span></footer></main></body></html>'
(D/'index.html').write_text(out)
print('Rendered complete plan with all phases, slices, gates, decisions and saved choices.')

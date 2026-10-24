"""Verify the audit against current immutable decisions and exact source hashes."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parents[3]; OUT=Path(__file__).resolve().parent
read=lambda p:json.loads((ROOT/p).read_text())
a=read(str(OUT.relative_to(ROOT)/'audit.json')); x=read(str(OUT.relative_to(ROOT)/'execution.json'))
original=read('docs/reviews/2026-10-22-combined-course-plan/combined-map.json')['rows']
trace=read('docs/reviews/2026-10-23-course-plan-self-audit/traceability-98.json')
choices=read('docs/reviews/2026-10-23-master-course-adoption/decision-reconciliation.json')['rows']
prior=read('docs/reviews/2026-10-23-course-plan-execution/execution.json')
assert len(a['rows'])==98 and len({r['id'] for r in a['rows']})==98
assert [r['id'] for r in a['rows']]==[r['id'] for r in original]==[r['id'] for r in trace]
assert Counter(r['course'] for r in a['rows'])=={'nlp':47,'production':51}
assert a['row_counts']==dict(Counter(r['state'] for r in a['rows']))
for r,o,t in zip(a['rows'],original,trace):
 assert r['title']==t['title'] and r['mapped_choice']==t['mappedChoice']==o['fields']['choice']
 assert r['original_percentages_unchanged']==o['rowCoverage']['percentages']
 assert r['mapped_action_unchanged']==t['mappedAction'] and r['deliberate_omission_unchanged']==t['mappedOmission']
 assert r['workstreams']==t['workstreams']
 for p in r['evidence_profiles']:assert p in a['profiles']
seen={c['id']:c['value'] for r in a['rows'] for c in r['personal_choices']}
assert seen=={c['id']:c['savedValue'] for c in choices}
assert Counter(seen.values())=={'use':21,'later':2,'test':1,'':56}
assert len(x['items'])==30 and [s['id'] for s in x['items']]==[s['id'] for s in prior['items']]
assert x['counts']==dict(Counter(s['state'] for s in x['items']))
plan=read('docs/reviews/2026-10-23-course-plan-self-audit/audited-plan.json')
phases={p['id']:p for p in plan['phases']}
assert set(phases)==set(a['profiles']) and len(phases)==10
assert {s[0] for p in phases.values() for s in p['slices']}=={s['id'] for s in x['items']}
visited=set()
def visit(key,stack=()):
 assert key not in stack,('Dependency cycle',stack,key)
 if key in visited:return
 for dependency in phases[key]['hardDependencies']:
  parent=dependency.split('.')[0]
  assert parent in phases,dependency
  visit(parent,stack+(key,))
 for path in phases[key]['candidateFiles']:assert (ROOT/path).is_file(),path
 visited.add(key)
for key in phases:visit(key)
for now,old in zip(x['items'],prior['items']):
 if now['id']!='N02.2':assert now==old
 else:assert now['state']=='partial' and old['state']=='not_implemented'
protected=read(str(OUT.relative_to(ROOT)/'PROTECTED.json'))
for p,h in (a['source_hashes']|protected).items():assert sha256((ROOT/p).read_bytes()).hexdigest()==h,p
assert sha256((ROOT/a['master']['path']).read_bytes()).hexdigest()==a['master']['sha256']
assert not a['all_adopted_work_complete'] and not x['all_course_work_complete']
assert a['live_calls']==x['new_external_runs']==0 and a['private_runtime_data_read'] is False
page=(OUT/'index.html').read_text()
assert page.count('data-row data-state=')==98
assert page.count('<th>N02.2</th>')==1
assert 'comparison_gate_met' not in page
print(json.dumps({'passed':True,'rows':98,'course_counts':dict(Counter(r['course'] for r in a['rows'])),'personal_concepts':len(seen),'saved_choices':24,'slices':30,'dependency_graph_acyclic':True,'candidate_paths_exist':True,'protected_files':len(protected),'source_test_files':len(a['source_hashes']),'original_map_and_decisions_unchanged':True},indent=2))

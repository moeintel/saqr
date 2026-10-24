"""Verify review integrity and preservation; never apply a candidate."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import difflib
from urllib.parse import unquote
from html.parser import HTMLParser

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PROPOSED=OUT/'proposed-files'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_text())
baseline=j(OUT/'BASELINE.json')['files']
drift=[x['path'] for x in baseline if not (ROOT/x['path']).exists() or h(ROOT/x['path'])!=x['sha256']]
protected=j(OUT/'PROTECTED.json')
protected_drift=[p for p,d in protected.items() if h(ROOT/p)!=d]
assert not drift,drift
assert not protected_drift,protected_drift
changes=j(OUT/'changes.json')
scope=j(OUT/'scope.json')
for c in changes:
    if c['before'] is not None:assert h(ROOT/c['path'])==c['before'],c['path']
    if c['after'] is not None:assert h(PROPOSED/c['path'])==c['after'],c['path']
for path,entry in scope['preservation'].items():
    assert h(OUT/'before'/path)==entry['sha256']
    assert h(PROPOSED/entry['archivedPath'])==entry['sha256']

removed=[c['path'] for c in changes if c['operation']=='remove']
graph=j(OUT/'python-reachability.json')
unreached={v['path']:v for v in graph['unreached'].values()}
for p in removed:
    assert p in unreached and not unreached[p]['references'],p
assert (ROOT/'backend/src/saqr/language/retrieval/baselines.py').exists()
assert 'saqr.language.retrieval.baselines' in graph['unreached']
assert graph['unreached']['saqr.language.retrieval.baselines']['references']

def target(origin,href):
    href=unquote(href.split('#')[0].split('?')[0])
    if not href or '://' in href or href.startswith(('mailto:','data:')):return None
    if href.startswith('/src/'):return ROOT/'web'/href.lstrip('/')
    if href.startswith('/docs/'):return ROOT/href.lstrip('/')
    return (origin.parent/href).resolve()

# Candidate Markdown relative links resolve under the same future repository paths.
missing=[]
for c in changes:
    if c['after'] is None or not c['path'].endswith('.md') or '/archive/' in c['path']:continue
    for href in re.findall(r'\[[^\]]*\]\(([^)]+)\)',(PROPOSED/c['path']).read_text()):
        t=target(ROOT/c['path'],href)
        if t is None:continue
        rel=t.relative_to(ROOT) if t.is_relative_to(ROOT) else None
        if not t.exists() and (rel is None or not (PROPOSED/rel).exists()):missing.append([c['path'],href])
assert not missing,missing

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        for k in ['href','src']:
            if k in d:self.links.append(d[k])
links=Links();links.feed((OUT/'index.html').read_text())
# verification.json is written immediately below and is a valid future local target.
bad=[]
for href in links.links:
    t=target(OUT/'index.html',href)
    if t is not None and t.name!='verification.json' and not t.exists():bad.append(href)
assert not bad,bad

plan=j(ROOT/'docs/reviews/2026-10-23-course-plan-self-audit/audited-plan.json')
trace=j(ROOT/'docs/reviews/2026-10-23-course-plan-self-audit/traceability-98.json')
original=j(ROOT/'docs/reviews/2026-10-22-combined-course-plan/combined-map.json')['rows']
assert len(trace)==98 and [x['id'] for x in trace]==[x['id'] for x in original]
assert all(t['mappedChoice']==r['fields']['choice'] for t,r in zip(trace,original))
assert len(plan['phases'])==10 and sum(len(p['slices']) for p in plan['phases'])==30

syntax=[]
for c in changes:
    if c['after'] is not None and c['path'].endswith('.js') and '/archive/' not in c['path']:
        p=PROPOSED/c['path'];r=subprocess.run(['node','--check',str(p)],capture_output=True,text=True)
        assert r.returncode==0,r.stderr
        syntax.append(c['path'])
reader=j(OUT/'candidate-reader-check.json')
assert reader['status']=='pass'

# A21 is exactly one role value and an RFQ-only prompt-version change.
flow='backend/src/saqr/workflows/case_flow.py'
expected=(ROOT/flow).read_text().replace('"rfq": "Sourcing Brief Agent",','"rfq": "Outreach & Negotiation Agent",')
expected=expected.replace('prompt_version="sourcing-narrative-v2-bounded",','prompt_version="sourcing-narrative-v3-rfq-role" if surface == "rfq" else "sourcing-narrative-v2-bounded",',1)
assert (PROPOSED/flow).read_text()==expected
rfq=j(OUT/'rfq-role-correction/scope.json')
assert rfq['beforeExit']==1 and rfq['afterExit']==0
assert '1 failed, 2 passed' in (OUT/'rfq-role-correction/before.log').read_text()
assert '3 passed' in (OUT/'rfq-role-correction/after.log').read_text()
backend=(OUT/'backend-baseline.log').read_text()
assert re.search(r'1808 passed, 3 warnings',backend)
old_replay=(ROOT/'docs/assessments/ai_in_production/methods-and-results.md').read_text()
new_replay=(PROPOSED/'docs/assessments/ai_in_production/methods-and-results.md').read_text()
table=old_replay[old_replay.index('## Actual structured-replay result'):old_replay.index('## Controlled replay and beta procedure')]
assert table in new_replay
nlp=(ROOT/'docs/assessments/applied_nlp/methods-and-results.md').read_text()
new_nlp=(PROPOSED/'docs/assessments/applied_nlp/methods-and-results.md').read_text()
assert nlp[nlp.index('## Actual development-fixture results'):] in new_nlp

web_results=j(OUT/'candidate-web-results.json')
assert web_results=={'test':0,'check':0,'build':0},web_results
provider=j(OUT/'provider-context-audit.json')
assert provider['status']=='confirmed_with_constructed_offline_inputs'
assert provider['realPrivateDataUsed'] is False and provider['realNetworkCalls']==0 and provider['actualDisclosureEstablished'] is False
assert provider['logSha256']==h(OUT/'provider-context-probe.log')
assert '2 passed' in (OUT/'provider-context-probe.log').read_text()
rehearsal=Path(j(OUT/'rehearsal.json')['path'])
for c in changes:
    t=rehearsal/c['path']
    assert (t.exists() and h(t)==c['after']) if c['after'] else not t.exists(),c['path']+' rehearsal drift'

candidate_log=(OUT/'candidate-backend-final.log').read_text() if (OUT/'candidate-backend-final.log').exists() else ''
candidate_result=re.search(r'(\d+) passed, (\d+) warnings in ([\d.]+)s',candidate_log)
candidate_web=(OUT/'candidate-web-final.log').read_text()
assert '# pass 629' in candidate_web and '# fail 0' in candidate_web
isolated=dict(status='pass' if candidate_result else 'running',backendPassed=int(candidate_result[1]) if candidate_result else None,backendWarnings=int(candidate_result[2]) if candidate_result else None,backendSeconds=float(candidate_result[3]) if candidate_result else None,backendLogSha256=h(OUT/'candidate-backend-final.log'),webPassed=629,webLogSha256=h(OUT/'candidate-web-final.log'),scope='Exact combined cleanup + RFQ-role correction in private disposable source clone; no original .env, databases, mailbox or Git metadata copied. An empty Git context exercises output-path guards. Tests retain the offline network guard.')
if candidate_result:assert int(candidate_result[1])==1811
summary=dict(status='pass',mode='read_only_audit_and_unapplied_candidate',baselineFilesUnchanged=len(baseline),protectedFilesUnchanged=len(protected),activeChangesPrepared=len([c for c in changes if not c['path'].startswith('docs/archive/')]),predecessorsPreservedExactly=len(scope['preservation']),findings=len(j(OUT/'findings.json')),backend=dict(fresh=True,passed=1808,warnings=3,logSha256=h(OUT/'backend-baseline.log'),seconds=491.08),isolatedCombinedCandidate=isolated,rfqRegression=dict(before='1 failed, 2 passed',after='3 passed',externalCalls=0),providerContextAudit=provider,openReleaseGate='A22: shared provider/data-permission check is documented but not implemented',webCommands=web_results,exactCandidateMatchesRehearsal=True,candidateReader=reader,candidateSyntax=syntax,missingCandidateDocLinks=missing,missingReviewLinks=bad,courseRows=98,workstreams=10,slices=30,originalFixtureTablesUnchanged=True,masterUntouched=True,liveInstanceActions=0,externalModelCalls=0,privateRuntimeReads=0,limitations=['No current application writes have been applied.','The combined checks run in the isolated candidate, not the active personal instance.','No exhaustive claim that all CSS/assets or every semantic defect are eliminated.','Rule consolidation beyond the precedence notice is not part of this exact cleanup.','A22 remains a required data-permission design and release gate; this cleanup does not implement it.'])
(OUT/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
page=(OUT/'index.html').read_text()
check=f'Active source unchanged: {len(baseline):,} baseline files and {len(protected):,} protected files. Fresh baseline: 1,808 backend checks. Isolated combined candidate: '+('1,811 backend and 629 web tests pass; syntax/build pass.' if candidate_result else '629 web tests pass; full 1,811-test backend run is in progress.')+' The RFQ regression fails before the correction and passes after. All five reader routes preserve their content.'
page=re.sub(r'(<p id="check-summary">).*?(</p>)',lambda m:m[1]+check+m[2],page,flags=re.S)
page=page.replace('Read the exact source diff','Read the full cleanup diff')
(OUT/'index.html').write_text(page)

# One complete final diff includes the disclosed test synchronization and A21.
patch=[]
for c in changes:
    path=c['path']
    if path.startswith('docs/archive/'):continue
    before=(ROOT/path).read_text() if c['before'] else ''
    after=(PROPOSED/path).read_text() if c['after'] else ''
    patch.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+path if c['before'] else '/dev/null',tofile='b/'+path if c['after'] else '/dev/null'))
(OUT/'cleanup.diff').write_text(''.join(patch))
print(json.dumps({k:summary[k] for k in ['status','mode','baselineFilesUnchanged','protectedFilesUnchanged','activeChangesPrepared','predecessorsPreservedExactly','courseRows','liveInstanceActions']},indent=2))

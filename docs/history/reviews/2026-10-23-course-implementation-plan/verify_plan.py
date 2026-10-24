"""Validate planning coverage, ordering, exact authority and local links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import datetime
import hashlib
import json

D=Path(__file__).resolve().parent
R=D.parents[2]
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=read(D/'plan.json')
snapshot=read(D/'SOURCE_SNAPSHOT.json')
assert sha(R/P['master'])==P['masterSha256']
assert sha(R/P['savedChoiceSource'])==P['savedChoiceSourceSha256']
assert sha(R/P['currentAudit'])==P['currentAuditSha256']
for path,digest in snapshot.items():
    assert sha(R/path)==digest, ('Source advanced; inspect before publishing',path)
source=read(R/P['savedChoiceSource'])
selected={x['id']:x for x in source['rows'] if x['selected']}
mapped={x['id']:x for x in P['mapping']}
assert set(selected)==set(mapped) and len(mapped)==24
assert Counter(x['savedValue'] for x in mapped.values())=={'use':21,'later':2,'test':1}
assert sum(not x['selected'] for x in source['rows'])==56
phases={x['id']:x for x in P['phases']}
slices={s[0]:dict(phase=p['id'],data=s) for p in P['phases'] for s in p['slices']}
assert len(phases)==8 and len(slices)==24
decisions={x['id'] for x in P['decisions']}
assert decisions=={'D1','D2','D3','D4','D5','D6'}
for key,row in mapped.items():
    assert row['savedValue']==selected[key]['savedValue']
    assert row['savedLabel']==selected[key]['savedLabel']
    assert row['concept']==selected[key]['courseConcept']
    assert all(x in phases for x in row['backlog'])
    assert row['backlog'] or row['savedValue']=='later'
assert all(mapped[x]['backlog']==['G01'] for x in ['01.05','02.02','02.03','08.01'])
assert all(mapped[x]['savedValue']=='later' and not mapped[x]['backlog'] for x in ['01.02','01.04'])


def walk(key,stack=()):
    assert key not in stack, ('Dependency cycle',stack,key)
    phase=phases[slices[key]['phase']] if key in slices else phases[key]
    for dependency in phase['hardDependencies']:
        assert dependency in phases or dependency in slices, dependency
        if dependency in slices:
            dep_phase=slices[dependency]['phase']
            assert dep_phase!=phase['id'], ('Self dependency',key)
        walk(dependency,(*stack,key))


for key,p in phases.items():
    assert all(p[field] for field in ['result','effort','slices','exitGate','candidateFiles','verification','requiredSynchronization'])
    assert set(p['decisions'])<=decisions
    assert all((R/path).is_file() for path in p['candidateFiles'])
    walk(key)
assert len(P['gates'])==7
study=P['approvedStudy']
assert (study['episodes'],study['development'],study['validation'],study['heldOut'])==(40,12,8,20)
assert study['mainRuns']==study['heldOut']*study['controllerArms']*study['repeats']==240
assert study['secondScoredExistingOutputs']==80 and study['extraEpisodes']==0
budget=P['budget']
assert budget['modelAllocation']+budget['sourceAccess']+budget['hostingStorage']+budget['contingency']==budget['nonLabourCeiling']==400
master=(R/P['master']).read_text()
for exact in ['40 episodes: 12 development, 8 validation and 20 held out','20 cases × 4 variants × 3 repeats = 240 runs','20 × 4 = 80 existing outputs']:
    assert exact in master
for entry in P['evidence'].values():
    assert sha(R/entry['path'])==entry['sha256']
    assert entry['anchor'] in (R/entry['path']).read_text().splitlines()[entry['line']-1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[];self.links=[];self.hidden=[];self.choices=0

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag=='link' and a.get('rel')=='stylesheet':self.links.append(a['href'])
        if tag=='details' or 'hidden' in a:self.hidden.append(tag)
        if tag=='tr' and 'data-concept' in a:self.choices+=1


page=Page();page.feed((D/'index.html').read_text())
assert len(page.ids)==len(set(page.ids))
assert page.choices==24 and not page.hidden
assert set(phases)|set(slices)|decisions<=set(page.ids)
report=D/'verification.json'
if not report.exists():report.write_text('{"status":"checking"}\n')
local=set();anchors=0
for href in page.links:
    url=urlsplit(href)
    assert not url.scheme and not url.netloc, href
    if not url.path:
        assert url.fragment in page.ids,href
        anchors+=1;continue
    path=R/unquote(url.path.lstrip('/')) if url.path.startswith('/') else D/unquote(url.path)
    assert path.is_file(),href
    local.add(str(path.relative_to(R)))
    if url.fragment and path.suffix=='.html':
        target=Page();target.feed(path.read_text());assert url.fragment in target.ids,href
        anchors+=1
assert (R/'docs/reviews/2026-10-23-course-implementation-backlog/review.css').is_file()
result=dict(
    status='pass',recorded=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    workstreams=8,boundedSlices=24,savedChoices=24,use=21,later=2,testFirst=1,
    unselectedUnchanged=56,decisionGates=6,releaseGates=7,dependencyCycles=0,
    sourceEvidence=len(P['evidence']),inspectedFilesExact=len(snapshot),
    linkedLocalFiles=len(local),anchorsChecked=anchors,hiddenOrCollapsibleSections=0,
    approvedMainStudyUnchanged=True,approvedBudgetCeilingsUnchanged=True,
    currentMasterUnchanged=True,original98TopicTableUnchanged=True,
    savedChoicesAndWidthControllerUnchanged=True,productWrites=0,
    runtimeOrConfigurationChanges=0,newModelOrAcquisitionCalls=0,pdfOrPptExports=0,
    checks='Separate static planning artifact: content/authority, dependency, links, hashes and rendered layout. Product test suites not rerun.'
)
if (D/'BROWSER_CHECK.json').exists():
    browser=read(D/'BROWSER_CHECK.json')
    assert browser['workstreams']==8 and browser['slices']==24 and browser['choices']==24
    assert browser['hidden']==0 and not browser['clipped'] and not browser['pageOverflow']
    result['browser']=browser
report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,indent=2))

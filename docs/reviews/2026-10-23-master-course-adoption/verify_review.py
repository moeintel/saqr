"""Verify the unadopted draft and preservation boundary without running Saqr."""
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib
import json
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
load = lambda name: json.loads((OUT/name).read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
changes, scope, decisions = load('changes.json'), load('scope.json'), load('decision-reconciliation.json')
source = (ROOT/changes['sourcePath']).read_text()
candidate = (OUT/'proposed-master-v2.6.md').read_text()
assert sha(ROOT/changes['sourcePath']) == changes['sourceSha256']
assert (OUT/'baseline/master-v2.5.md').read_text() == source
expected = source
for change in changes['changes']:
    assert expected.count(change['before']) == 1, change['id']
    expected = expected.replace(change['before'], change['after'], 1)
assert expected == candidate
assert sha(OUT/'proposed-master-v2.6.md') == changes['proposedSha256']
assert len(changes['changes']) == 19

# All headings, research questions, unchanged sections and core study numbers survive.
headings = lambda text: re.findall(r'^## (.+)$', text, re.M)
notes = lambda text: re.findall(r'^### ([A-F]\. .+)$', text, re.M)
assert headings(source) == headings(candidate)
assert len([h for h in headings(candidate) if re.match(r'\d+\.',h)]) == 13
assert notes(source) == notes(candidate) and len(notes(candidate)) == 6
questions = re.findall(r'^\*\*(?:AI in Production question|ACC question|Later specialization question):\*\*.*$', source,re.M)
assert len(questions) == 3 and all(question in candidate for question in questions)
for first,last in [('1.','2.'),('2.','3.'),('4.','5.'),('8.','9.'),('10.','11.'),('12.','13.')]:
    chunk=source[source.index('## '+first):source.index('## '+last)]
    assert chunk in candidate, first
for retained in ['**40 episodes: 12 development, 8 validation and 20 held out**',
                 '**20 cases × 4 variants × 3 repeats = 240 runs**',
                 '**repeat 1 for every case/variant: 20 × 4 = 80 existing outputs**']:
    assert retained in source and retained in candidate
assert all(sha(ROOT/name) == digest for name,digest in scope['protectedHashes'].items()), 'Protected representation changed'
assert all(sha(ROOT/name) == digest for name,digest in scope['evidenceHashes'].items()), 'Recorded evidence changed; re-review required'

assert len(decisions['rows']) == len({row['id'] for row in decisions['rows']}) == 80
assert Counter(row['savedValue'] for row in decisions['rows']) == {'use':21,'later':2,'test':1,'':56}
live = load('live-saved-decisions.json')
assert {row['id']:row['value'] for row in live['choices']} == {row['id']:row['savedValue'] for row in decisions['rows']}
assert decisions['clarification']['concepts'] == ['02.02','02.03','08.01']
assert all(not row['changes'] for row in decisions['rows'] if not row['selected'])
for cid in ['01.02','01.04']:
    assert next(row for row in decisions['rows'] if row['id']==cid)['savedValue']=='later'
result=json.loads((ROOT/'docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json').read_text())
assert result['test_result']=='failed' and result['saved_source_e2e_pass'] is False
assert result['review']['settled_items']==0 and result['review']['material_items']==4
assert result['handover_available'] is False

browser=load('browser-review.json')
full=load('browser-full-draft.json')
assert len(browser['changes'])==19 and len(browser['decisions'])==80
assert all(row['visible'] and not row['clipped'] for row in browser['changes'])
assert all(row['visible'] for row in browser['decisions'])
assert not browser['horizontalOverflow'] and not full['horizontalOverflow']
assert full['hiddenBlocks']==0 and len(full['notes'])==6
assert len([heading for heading in full['headings'] if re.match(r'\d+\.',heading)])==13

class Links(HTMLParser):
    def __init__(self,path):
        super().__init__(); self.ids=set(); self.links=[];self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.add(attrs['id'])
        if tag=='a' and 'href' in attrs:self.links.append(attrs['href'])

local=external=anchors=0
for filename in ['index.html','proposed.html']:
    page=OUT/filename
    for href in Links(page).links:
        url=urlsplit(href)
        if url.scheme or url.netloc:
            external+=1;continue
        target=ROOT/url.path.lstrip('/') if url.path.startswith('/') else OUT/url.path if url.path else page
        # This report is published only after the remaining checks pass.
        if target != OUT/'verification.json':
            assert target.is_file(), (filename,href)
        local+=1
        if url.fragment and target.suffix=='.html' and '=' not in url.fragment:
            assert unquote(url.fragment) in Links(target).ids, (filename,href)
            anchors+=1

report=dict(status='Passed',adopted=False,activeMasterVersion='2.5',proposedVersion='2.6',
    exactChanges=19,bodyChanges=16,coverChanges=3,savedChoicesVerifiedAgainstCurrentBrowser=24,
    unselectedConceptsRemainUnselected=56,courseConceptsAccountedFor=80,
    thirteenSectionsAndSixNotesPreserved=True,researchQuestionsUnchanged=True,
    mainStudyCountsUnchanged=True,protectedRepresentationsExact=len(scope['protectedHashes']),
    currentMasterAndAcceptedCourseTableUntouched=True,localLinksChecked=local,htmlAnchorsChecked=anchors,
    externalLinksRetainedWithoutRevalidatingDatedPublicClaims=external,
    realTestFailurePreserved=True,independentQualityOrProductionClaim=False,
    sourceSha256=changes['sourceSha256'],proposedSha256=changes['proposedSha256'],
    browserVisibilityAndLayout='Passed at 1397px desktop viewport',
    approvalStillRequired=True)
(OUT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))

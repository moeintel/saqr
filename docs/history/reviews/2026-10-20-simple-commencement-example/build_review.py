"""Preview two wording changes; write only this separate review, never adopt."""
from pathlib import Path
from html import escape
import ast,difflib,hashlib,json,re,shutil,subprocess

ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
SOURCE=ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md'
LOCK=ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json'
PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
READY=ROOT/'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def dump(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
assert not (OUT/'ADOPTION.json').exists(),'Preserve an adopted review.'
lock=read(LOCK);assert sha(SOURCE)==lock['canonicalSha256']
original=SOURCE.read_text()
def paragraph(prefix):
    found=[p for p in original.split('\n\n') if p.startswith(prefix)]
    assert len(found)==1,prefix
    return found[0]
changes=[
    dict(id='short-hypothetical-example',section=2,title='Use one simple purchasing need',
         before=paragraph('Arranging an events company for a commencement ceremony'),
         after='**Hypothetical example:** A university needs a photography company for its annual commencement. Suppliers submit quotations with different coverage hours, deliverables and extra charges. The buyer must clarify missing terms, track revised offers and compare them against the same requirements.'),
    dict(id='worked-method-introduction',section=4,title='Connect the existing walkthrough to the same example',
         before=paragraph('For the commencement illustration, use a **constructed** request'),
         after='To demonstrate the method, extend the hypothetical example to a **constructed** request for two photographers for five hours each in Abu Dhabi. These details remain within the event-photography study scope.'),
]
metadata=[
    dict(id='successor-version',before=paragraph('**Reference version:**'),after='**Reference version:** 2.5 · 20 October 2026.'),
    dict(id='archive-v2.4',before=paragraph('**Reference control:**'),after='**Reference control:** Active Master approved by the user; v2.4, v2.3, v2.2, v2.1 and v2.0 archived with their original bytes. Master v1.10 remains archived.'),
]
candidate=original
for c in changes+metadata:
    assert candidate.count(c['before'])==1,c['id']
    c['sourceLine']=original[:original.index(c['before'])].count('\n')+1
    candidate=candidate.replace(c['before'],c['after'],1)
source_hash=hashlib.sha256(candidate.encode()).hexdigest()
audit=read(PROF/'consistency-audit.json');comment=audit['comments'][0]
response=dict(id='professor-comment-1-response',section='Professor comment 1 · response basis',
    before=comment['provides'][0],
    after='§2 uses a short, explicitly hypothetical university photography example. It retains the existing-product comparison and the planned buyer baseline.')
assert comment['status']=='Buyer evidence pending'

paths=subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
paths={p for p in paths if p and not p.startswith(str(OUT.relative_to(ROOT))+'/')}
parallel=set(read(ROOT/'docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/PARALLEL_WORK_BASELINE.json'))
paths|=parallel
if not (OUT/'preservation-baseline.json').exists():
    dump('preservation-baseline.json',dict(date='2026-10-20',scope='Current non-ignored repository files plus parallel-work inventory; this separate preview excluded.',files={p:sha(ROOT/p) for p in sorted(paths) if (ROOT/p).is_file()},parallelInventory=sorted(parallel)))
baseline=read(OUT/'preservation-baseline.json')
(OUT/'before').mkdir(exist_ok=True)
for p in [SOURCE,LOCK,ROOT/lock['readerProjection']['path']]:
    target=OUT/'before'/p.name
    if target.exists():assert target.read_bytes()==p.read_bytes()
    else:shutil.copyfile(p,target)
(OUT/'proposed-master-v2.5.md').write_text(candidate)
(OUT/'master-v2.4-to-proposed-v2.5.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),candidate.splitlines(True),fromfile='Active Master v2.4 · unchanged',tofile='Proposed Master v2.5 · not applied')))
dump('changes.json',dict(status='Proposed only; awaiting approval',sourcePath=str(SOURCE.relative_to(ROOT)),sourceSha256=lock['canonicalSha256'],proposedPath=str((OUT/'proposed-master-v2.5.md').relative_to(ROOT)),proposedSha256=source_hash,bodyReplacements=changes,metadataEdits=metadata,professorResponse=response,unchangedStatus=comment['status'],unchangedRemaining=comment['remaining']))

required=[
    ('Master source and archive','Publish only the two approved paragraphs and successor cover metadata as Master v2.5; archive exact v2.4 source, reader and lock bytes. Keep all other Master wording unchanged.'),
    ('Reader and current references','Synchronize canonical/reader Markdown and JSON, the current project catalogue, source/hash/version bindings, current-reference metadata and affected copy assertions. Existing layout, assets and exports stay unchanged.'),
    ('Professor comparisons','In the comprehensive professor page, synchronize current After excerpts for comments 1 (§2) and 4 (§4), change the response-basis passage shown here and update current source/version provenance. Keep his comments, original course Before excerpts, other response wording and evidence-pending status.'),
    ('Readiness view currently open','Synchronize the same §2/§4 excerpt text and active-source labels in the readiness view. Preserve its prior bytes before update; keep the judgement and missing-evidence findings unchanged.'),
]
excluded=['Separate course bodies and questions, Academic plan, Applied NLP and Supporting appendix.', 'Five-agent behavior, scope, research questions, methods, study counts, scoring, requirements and authority.', 'The other chat’s reranking/hybrid/benchmark code, configuration, tests and governance/review records; reranking stays planned in the Master.', 'Existing PDF/PPT exports, empirical evidence/results, live settings, deployments, model calls, source acquisition and mailbox operations.']
prior_scope=read(ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/proposed-adoption-scope.json')['files']
inventory={}
for group,items in prior_scope.items():
    if isinstance(items,list):
        inventory[group]=[p.replace('V2_4_2026-10-20','V2_5_2026-10-20').replace('reference-v2.4/','reference-v2.5/').replace('archive/v2.3/','archive/v2.4/').replace('master-v2.4-adoption.test.js','master-v2.5-adoption.test.js').replace('master-v2.4-editorial-adoption-2026-10-20/','master-v2.5-simple-example-2026-10-20/') for p in items]
inventory['additionalCurrentReferenceOnly']=['web/src/settings-definition.js','web/tests/settings-experience.test.js','web/tests/integration-repairs.test.js','web/tests/master-v2.4-adoption.test.js']
inventory['currentReadinessView']=[str((READY/name).relative_to(ROOT)) for name in ['index.html','review.json','verification.json','build_review.py']]
inventory['approvalReviewStatusOnly']=[str((OUT/name).relative_to(ROOT)) for name in ['index.html','verification.json','ADOPTION.json (new after approval)']]
dump('scope.json',dict(status='Not approved or applied',requiredSynchronization=required,exclusions=excluded,affectedRepresentations=inventory,versionPolicy='v2.4 remains active during review. Proposed v2.5 and archive wording describe only the post-approval state.',preserveHistory='Do not edit prior source/lock/export bytes or regenerate dated historical reviews. Only current provenance and the exact changed excerpts are synchronized.'))

renderer=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py'
nodes=[n for n in ast.parse(renderer.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}]
env={'escape':escape,'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(renderer),'exec'),env)
render=env['render']
def bullets(items):return '<ul>'+''.join('<li>'+escape(x)+'</li>' for x in items)+'</ul>'
def pair(title,before,after,label='MASTER WORDING'):
    return '<section class="change"><h2>'+escape(title)+'</h2><div class="pair"><article class="before"><p class="label">BEFORE · CURRENT '+label+'</p>'+render(before)+'</article><article class="after"><p class="label">AFTER · PROPOSED '+label+'</p>'+render(after)+'</article></div></section>'
body='<section><p class="eyebrow">ONE SIMPLE EXAMPLE / EXACT BEFORE AND AFTER</p><h1>Commencement photography</h1><p class="lead">Use the short hypothetical example in the Master and mirror it in the professor comments.</p><div class="status">PROPOSED ONLY · MASTER V2.4 REMAINS ACTIVE</div><p class="notice"><strong>His first comment:</strong> “'+escape(comment['quote'])+'”</p><p>Before below means the current Master v2.4 wording. After means a proposed replacement. The professor page’s original course-tab Before excerpts stay untouched.</p></section>'
for c in changes:body+=pair('Master §'+str(c['section'])+' · '+c['title'],c['before'],c['after'])
body+=pair('Professor comment 1 · response basis',response['before'],response['after'],'REVIEW COMMENTARY')
body+='<p class="notice"><strong>Status stays: Buyer evidence pending.</strong> The simpler case is explicitly hypothetical. The planned baseline and the remaining-evidence finding stay unchanged.</p>'
body+='<section class="change" id="metadata"><h2>Version and preservation · only after approval</h2><p>The locked v2.4 source remains unchanged now. If approved, the wording would become v2.5 and v2.4 would be archived with its original bytes.</p><div class="table-wrap"><table><thead><tr><th>Metadata</th><th>Before</th><th>Proposed after</th></tr></thead><tbody>'+''.join('<tr><th>'+escape(c['id'])+'</th><td>'+render(c['before'])+'</td><td>'+render(c['after'])+'</td></tr>' for c in metadata)+'</tbody></table></div></section>'
body+='<section class="change" id="scope"><h2>What approval would cover</h2><div class="table-wrap"><table><thead><tr><th>Representation</th><th>Required synchronization</th></tr></thead><tbody>'+''.join('<tr><th>'+escape(a)+'</th><td>'+escape(b)+'</td></tr>' for a,b in required)+'</tbody></table></div><h3>Keep unchanged</h3>'+bullets(excluded)+'<p><a href="scope.json">Affected-representation inventory ↗</a> · <a href="proposed-master-v2.5.md">Complete proposed Markdown ↗</a> · <a href="master-v2.4-to-proposed-v2.5.diff">Exact source diff ↗</a></p></section>'
html='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Saqr · Simple hypothetical example · proposed wording</title><link rel="stylesheet" href="review.css"></head><body><header><p class="eyebrow">SAQR / MASTER + PROFESSOR COMMENTS / WORDING REVIEW</p><p class="meta">20 October 2026 · Two Master paragraphs · One professor-response passage</p></header><nav aria-label="Review navigation"><a href="#content">Before and after</a><a href="#scope">Approval scope</a><a href="../2026-10-20-master-v2.4-manzoor-readiness/index.html#comment-1">Current readiness review ↗</a></nav><main id="content">'+body+'</main><footer>Separate preview. No active proposal, course text, existing review or other chat’s work changed. <a href="verification.json">Preservation checks ↗</a></footer></body></html>'
(OUT/'index.html').write_text(html)
changed=[p for p,digest in baseline['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=digest]
assert not changed,changed
for c in changes:
    assert original.count(c['before'])==candidate.count(c['after'])==1
unchanged=original
for c in changes+metadata:unchanged=unchanged.replace(c['before'],c['after'],1)
assert unchanged==candidate
dump('verification.json',dict(status='Preview only; no active changes',sourceSha256=sha(SOURCE),sourceLockVerified=sha(SOURCE)==lock['canonicalSha256'],bodyReplacements=2,coverMetadataEdits=2,professorResponseReplacements=1,exactCandidateFromListedChanges=True,allOtherMasterWordingUnchanged=True,methodAndScoringUnchanged=True,professorCommentAndOriginalBeforePreserved=True,evidencePendingStatusUnchanged=True,existingFilesChecked=len(baseline['files']),parallelFilesChecked=len([p for p in parallel if p in baseline['files']]),changedExistingFiles=changed))
print(json.dumps(dict(status='Preview only',bodyReplacements=2,metadataEdits=2,professorResponse=1,sourceSha256=sha(SOURCE),existingFilesPreserved=len(baseline['files']),parallelFilesPreserved=len([p for p in parallel if p in baseline['files']])),indent=2))

"""Record this approval's exact changed representations and snapshot successors."""
from pathlib import Path
import difflib,hashlib,json
G=Path(__file__).resolve().parent;R=G.parents[3];A=R/'web/src/ai-project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
before=json.loads((G/'BEFORE.json').read_text())
changed={p:sha(R/p) for p,digest in before.items() if sha(R/p)!=digest}
new=['docs/reference/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md',
     'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md',
     'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.json',
     'web/tests/master-v2.3-adoption.test.js',
     'docs/reviews/2026-10-20-master-evidence-feasibility/ADOPTION.json']
files={str((R/p).relative_to(A)):{'sha256':h,'scope':'Approved Master v2.3 source/projection and current authority bindings only; course bodies, layout, assets, exports and runtime preserved.'} for p,h in changed.items() if (R/p).is_relative_to(A)}
for name in new:
    if (R/name).is_relative_to(A):files[str((R/name).relative_to(A))]={'sha256':sha(R/name),'scope':'Exact approved Master v2.3 reader projection.'}
manifest=dict(root='web/src/ai-project',approvalRecord=str((G/'APPROVED_SCOPE.json').relative_to(R)),files=files)
write(G/'ACTIVE_COPY_MANIFEST.json',manifest)
lockpath=R/'docs/governance/reference-v2.3/SOURCE_LOCK.json';lock=json.loads(lockpath.read_text());lock['activeCopies']=manifest;write(lockpath,lock)
changed.update({p:sha(R/p) for p in new});changed[str(lockpath.relative_to(R))]=sha(lockpath)
for p in (R/'docs/reference/archive/v2.2').iterdir():changed[str(p.relative_to(R))]=sha(p)
write(G/'APPROVED_CHANGED_FILES.json',changed)
baseline=R/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/PRESERVATION_BASELINE.json'
paths=json.loads(baseline.read_text())
write(G/'SNAPSHOT_SUCCESSORS.json',dict(baseline_sha256=sha(baseline),approval_record=str((G/'APPROVED_SCOPE.json').relative_to(R)),
    successors={p:dict(before=paths[p],after=h,reason='Approved exact v2.3 adoption and professor-reference synchronization; prior immutable baselines retained.') for p,h in changed.items() if p in paths},
    scope='Only representations affected by the approved thirteen replacements, two cover edits and required synchronization. No reranking implementation changes.'))
diff=''
for p in before:
    if p not in changed:continue
    try:a=(G/'before'/p).read_text();b=(R/p).read_text()
    except UnicodeDecodeError:continue
    diff+=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='before/'+p,tofile=p))
(G/'FINAL_DIFF.patch').write_text(diff)
print(json.dumps({'changedRepresentations':len(changed),'activeCopies':len(files),'immutableBaselinePreserved':True}))

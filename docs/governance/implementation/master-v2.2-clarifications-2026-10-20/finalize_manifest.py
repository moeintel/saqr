"""Record exact successors for this adoption without changing previous baselines."""
from pathlib import Path
import difflib,hashlib,json
G=Path(__file__).resolve().parent;R=G.parents[3];A=R/'web/src/ai-project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
before=json.loads((G/'BEFORE.json').read_text())
changed={p:sha(R/p) for p,digest in before.items() if sha(R/p)!=digest}
new=['docs/reference/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md',
     'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md',
     'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.json',
     'web/tests/master-v2.2-adoption.test.js']
files={str((R/p).relative_to(A)):{'sha256':digest,'scope':'Approved Master v2.2 four-clarification adoption and current reference binding only; course bodies, layout, assets, exports and runtime preserved.'} for p,digest in changed.items() if (R/p).is_relative_to(A)}
for name in new:
    if (R/name).is_relative_to(A):files[str((R/name).relative_to(A))]={'sha256':sha(R/name),'scope':'Approved exact Master v2.2 canonical reader projection.'}
manifest=dict(root='web/src/ai-project',approvalRecord=str((G/'APPROVED_SCOPE.json').relative_to(R)),files=files)
write(G/'ACTIVE_COPY_MANIFEST.json',manifest)
lockpath=R/'docs/governance/reference-v2.2/SOURCE_LOCK.json';lock=json.loads(lockpath.read_text());lock['activeCopies']=manifest;write(lockpath,lock)
changed.update({p:sha(R/p) for p in new})
changed[str(lockpath.relative_to(R))]=sha(lockpath)
for p in (R/'docs/reference/archive/v2.1').iterdir():changed[str(p.relative_to(R))]=sha(p)
write(G/'APPROVED_CHANGED_FILES.json',changed)
baseline=R/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/PRESERVATION_BASELINE.json'
paths=json.loads(baseline.read_text())
write(G/'SNAPSHOT_SUCCESSORS.json',dict(baseline_sha256=sha(baseline),approval_record=str((G/'APPROVED_SCOPE.json').relative_to(R)),
    successors={p:dict(before=paths[p],after=digest,reason='Approved Master v2.2 adoption and current professor-comparison synchronization; original baseline retained.') for p,digest in changed.items() if p in paths},
    scope='Only exact changed representations authorized by the v2.2 adoption. Original historical baselines and other chat records preserved.'))
diff=''
for p in before:
    if p not in changed:continue
    try:old=(G/'before'/p).read_text();current=(R/p).read_text()
    except UnicodeDecodeError:continue
    diff+=''.join(difflib.unified_diff(old.splitlines(True),current.splitlines(True),fromfile='before/'+p,tofile=p))
(G/'FINAL_DIFF.patch').write_text(diff)
print(json.dumps({'exactChangedRepresentations':len(changed),'activeCopies':len(files),'historicalBaselineUnchanged':True}))

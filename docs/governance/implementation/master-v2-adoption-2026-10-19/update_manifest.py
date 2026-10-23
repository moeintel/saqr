"""Record this adoption's exact controlled changes without rewriting older locks."""
from pathlib import Path
import hashlib,json,difflib
G=Path(__file__).resolve().parent
R=G.parents[3]
A=R/'web/src/ai-project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((G/'BEFORE.json').read_text())
changed={p:sha(R/p) for p,h in before.items() if sha(R/p)!=h}
files={str((R/p).relative_to(A)):{'sha256':h,'scope':'Approved Master v2 adoption; course body, header/rail assets, exports and parallel runtime work preserved.'} for p,h in changed.items() if (R/p).is_relative_to(A)}
for name in ['SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.json']:
    p=A/'PROJECTS/REQUIREMENTS'/name;files[str(p.relative_to(A))]={'sha256':sha(p),'scope':'Approved Master v2 source/reader projection.'}
manifest={'root':'web/src/ai-project','approvalRecord':str((G/'APPROVED_SCOPE.json').relative_to(R)),'files':files}
(G/'ACTIVE_COPY_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
(G/'APPROVED_CHANGED_FILES.json').write_text(json.dumps(changed,indent=2)+'\n')
lockpath=R/'docs/governance/reference-v2.0/SOURCE_LOCK.json'
lock=json.loads(lockpath.read_text());lock['activeCopies']=manifest;lockpath.write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
diff=''
for p in changed:
    try:
        old=(G/'before'/p).read_text();new=(R/p).read_text()
    except UnicodeDecodeError:continue
    diff+=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='before/'+p,tofile=p))
(G/'FINAL_DIFF.patch').write_text(diff)
print(json.dumps({'controlledChanges':len(changed),'activeProjectResources':len(files)},indent=2))

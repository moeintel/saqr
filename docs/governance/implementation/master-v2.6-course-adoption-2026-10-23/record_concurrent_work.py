"""Record the other active chat's exact documented successors without editing them."""
from pathlib import Path
import hashlib,json,shutil,difflib
G=Path(__file__).resolve().parent;R=G.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
external=R/'docs/governance/implementation/draft-records-2026-10-23';manifest=json.loads((external/'APPROVED_SUCCESSORS.json').read_text());assert manifest['approval_sha256']==sha(external/'APPROVAL.json')
write(G/'CONCURRENT_SUCCESSORS_SNAPSHOT.json',manifest)
baseline=json.loads((G/'PARALLEL_WORK_BASELINE.json').read_text());drift={}
for p,h in baseline.items():
 current=sha(R/p)
 if current==h:continue
 named=manifest['successors'].get(p,{}).get('after') or manifest.get('new_files',{}).get(p)
 assert named==current,(p,'No matching other-chat successor')
 drift[p]=dict(before=h,after=current,authority=str((external/'APPROVED_SUCCESSORS.json').relative_to(R)))
# These copies capture our completed adoption immediately before the other chat's addendum.
previous=json.loads((G/'APPROVED_CHANGED_FILES.json').read_text());shared={};external_diff=''
for p in ['AGENTS.md','README.md','docs/architecture.md','docs/REPOSITORY_AUTHORITY.md']:
 q=Path('/Users/moe/.codex/private/saqr-draft-records-2026-10-23/native-completeness-addendum/before')/p
 target=G/'adopted-before-concurrent'/p
 if target.exists():assert sha(target)==shared.get(p,{}).get('adoptedSha256',sha(q))
 else:
  assert sha(q)==previous[p],p
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,target)
 assert sha(R/p)==manifest['successors'][p]['after']
 shared[p]=dict(originalBefore=sha(G/'before'/p),adoptedSha256=sha(target),currentSha256=sha(R/p),currentAuthority=str((external/'APPROVED_SUCCESSORS.json').relative_to(R)),adoptedCopy=str(target.relative_to(R)))
 external_diff+=''.join(difflib.unified_diff(target.read_text().splitlines(True),(R/p).read_text().splitlines(True),fromfile='adopted/'+p,tofile='concurrent/'+p))
(G/'CONCURRENT_SHARED_DIFF.patch').write_text(external_diff)
write(G/'CONCURRENT_WORK.json',dict(status='Other active chat edits preserved and distinguished from Master adoption',threadId='01a14dbd-18e5-7421-aaed-0be64dcb8a2d',threadTitle='Discuss the five agents',observed='2026-10-23',sourceApproval=str((external/'APPROVAL.json').relative_to(R)),approvalSha256=manifest['approval_sha256'],sourceAddendum=str((external/'NATIVE_COMPLETENESS_ADDENDUM.json').relative_to(R)),sourceAddendumSha256=sha(external/'NATIVE_COMPLETENESS_ADDENDUM.json'),snapshotSha256=sha(G/'CONCURRENT_SUCCESSORS_SNAPSHOT.json'),parallelSuccessors=drift,sharedDocuments=shared,unchangedParallelFiles=len(baseline)-len(drift),masterAdoptionRuntimeWrites=0,note='The 327-file baseline remains immutable. Eight concurrent successors match their separate exact manifest. Four shared reference files retain the completed Master adoption and the other chat addendum; adopted copies and a separate diff preserve attribution. No runtime result is inferred.'))
print(json.dumps(dict(parallelUnchanged=len(baseline)-len(drift),parallelConcurrent=len(drift),sharedDocuments=len(shared))))

"""Record only the approved proposal adoption and its required synchronized copies."""
from pathlib import Path
import difflib,hashlib,json
G=Path(__file__).resolve().parent;R=G.parents[3];A=R/'web/src/ai-project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
before=json.loads((G/'BEFORE.json').read_text())
concurrent=json.loads((G/'CONCURRENT_WORK.json').read_text());shared=concurrent['sharedDocuments']
changed={p:sha(R/p) for p,h in before.items() if sha(R/p)!=h}
new=['docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.json','web/tests/master-v2.6-adoption.test.js','docs/reviews/2026-10-23-master-course-adoption/ADOPTION.json']
files={str((R/p).relative_to(A)):{'sha256':h,'scope':'Approved Master v2.6 course adoption and required current reference synchronization. Separate course bodies, layout, saved choices and runtime unchanged.'} for p,h in changed.items() if (R/p).is_relative_to(A)}
for p in new:
 if (R/p).is_relative_to(A):files[str((R/p).relative_to(A))]={'sha256':sha(R/p),'scope':'Exact approved Master v2.6 reader projection.'}
manifest=dict(root='web/src/ai-project',approvalRecord=str((G/'APPROVED_SCOPE.json').relative_to(R)),files=files);write(G/'ACTIVE_COPY_MANIFEST.json',manifest)
lockpath=R/'docs/governance/reference-v2.6/SOURCE_LOCK.json';lock=json.loads(lockpath.read_text());lock['activeCopies']=manifest;write(lockpath,lock)
changed.update({p:sha(R/p) for p in new});changed[str(lockpath.relative_to(R))]=sha(lockpath)
for p in (R/'docs/reference/archive/v2.5').iterdir():changed[str(p.relative_to(R))]=sha(p)
write(G/'APPROVED_CHANGED_FILES.json',changed)
write(G/'APPROVED_SUCCESSORS.json',dict(approval_sha256=sha(G/'APPROVED_SCOPE.json'),successors={p:dict(before=shared[p]['currentSha256'] if p in shared else before[p],original_before=before[p],after=h,reason='Master v2.6 authority preserved in the separately documented concurrent shared-file successor.' if p in shared else 'Approved Master v2.6 adoption and necessary active-reference synchronization; previous proposal and runtime history preserved.') for p,h in changed.items() if p in before}))
baseline=R/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/PRESERVATION_BASELINE.json';old=json.loads(baseline.read_text())
write(G/'SNAPSHOT_SUCCESSORS.json',dict(baseline_sha256=sha(baseline),approval_record=str((G/'APPROVED_SCOPE.json').relative_to(R)),successors={p:dict(before=old[p],after=h,reason='Approved Master v2.6 adoption and current-reference synchronization; original baseline retained.') for p,h in changed.items() if p in old},scope='Exact approved course-adoption patch and required projections. Saved choices, accepted table, previous versions, runtime and parallel work unchanged.'))
diff=''
for p in before:
 if p in changed:
  try:a=(G/'before'/p).read_text();b=(R/shared[p]['adoptedCopy']).read_text() if p in shared else (R/p).read_text()
  except UnicodeDecodeError:continue
  diff+=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='before/'+p,tofile=p))
(G/'FINAL_DIFF.patch').write_text(diff)
parallel=json.loads((G/'PARALLEL_WORK_BASELINE.json').read_text());drift=[p for p,h in parallel.items() if not (R/p).is_file() or sha(R/p)!=(concurrent['parallelSuccessors'].get(p,{}).get('after') or h)]
assert not drift,drift
print(json.dumps(dict(changedRepresentations=len(changed),activeCopies=len(files),parallelFilesUnchanged=concurrent['unchangedParallelFiles'],separatelyAuthorizedConcurrentFiles=len(concurrent['parallelSuccessors']))))

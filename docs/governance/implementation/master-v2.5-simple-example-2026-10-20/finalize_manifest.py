"""Record exact approved current copies and preserve historical snapshot chains."""
from pathlib import Path
import difflib,hashlib,json
G=Path(__file__).resolve().parent;R=G.parents[3];A=R/'web/src/ai-project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
before=json.loads((G/'BEFORE.json').read_text());changed={p:sha(R/p) for p,h in before.items() if sha(R/p)!=h}
new=['docs/reference/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md','web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.json','web/tests/master-v2.5-adoption.test.js','docs/reviews/2026-10-20-simple-commencement-example/ADOPTION.json']
files={str((R/p).relative_to(A)):{'sha256':h,'scope':'Approved two-paragraph simple-example change and necessary current source/version synchronization only; course bodies, assets, layout, exports and runtime unchanged.'} for p,h in changed.items() if (R/p).is_relative_to(A)}
for p in new:
 if (R/p).is_relative_to(A):files[str((R/p).relative_to(A))]={'sha256':sha(R/p),'scope':'Exact approved Master v2.5 reader projection.'}
manifest=dict(root='web/src/ai-project',approvalRecord=str((G/'APPROVED_SCOPE.json').relative_to(R)),files=files);write(G/'ACTIVE_COPY_MANIFEST.json',manifest)
lockpath=R/'docs/governance/reference-v2.5/SOURCE_LOCK.json';lock=json.loads(lockpath.read_text());lock['activeCopies']=manifest;write(lockpath,lock)
changed.update({p:sha(R/p) for p in new});changed[str(lockpath.relative_to(R))]=sha(lockpath)
for p in (R/'docs/reference/archive/v2.4').iterdir():changed[str(p.relative_to(R))]=sha(p)
write(G/'APPROVED_CHANGED_FILES.json',changed)
baseline=R/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/PRESERVATION_BASELINE.json';old=json.loads(baseline.read_text())
write(G/'SNAPSHOT_SUCCESSORS.json',dict(baseline_sha256=sha(baseline),approval_record=str((G/'APPROVED_SCOPE.json').relative_to(R)),successors={p:dict(before=old[p],after=h,reason='Approved Master v2.5 simple hypothetical example and necessary current-reference synchronization; original baseline retained.') for p,h in changed.items() if p in old},scope='Two Master paragraphs, cover/version metadata and one professor-response passage. Course bodies, runtime and parallel reranking unchanged.'))
diff=''
for p in before:
 if p in changed:
  try:a=(G/'before'/p).read_text();b=(R/p).read_text()
  except UnicodeDecodeError:continue
  diff+=''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='before/'+p,tofile=p))
(G/'FINAL_DIFF.patch').write_text(diff)
base=json.loads((G/'REPOSITORY_BASELINE.json').read_text());unscoped=[p for p,h in base.items() if not (R/p).is_file() or (sha(R/p)!=h and p not in changed)]
assert not unscoped,unscoped
print(json.dumps(dict(changedRepresentations=len(changed),activeCopies=len(files),unscopedExistingChanges=unscoped)))

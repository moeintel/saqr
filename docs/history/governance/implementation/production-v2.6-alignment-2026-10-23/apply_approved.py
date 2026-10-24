"""Apply the six exact reviewed content files once, after the user's Ok."""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
import subprocess

G=Path(__file__).resolve().parent
R=G.parents[3]
D=R/"docs/reviews/2026-10-23-course-plan-self-audit"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
put=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
scope=json.loads((D/"scope.json").read_text())
targets=scope["requiredActiveSync"]
assert not (G/"APPLIED.json").exists(),"Already applied; do not replay"
for path,digest in json.loads((D/"SOURCE_SNAPSHOT.json").read_text()).items():
    assert sha(R/path)==digest,("Source advanced; inspect first",path)
protected=json.loads((D/"protected-hashes.json").read_text())
for path,digest in protected.items():assert sha(R/path)==digest,path
testfiles=[
    "web/tests/course-tab-revision.test.js",
    "web/tests/project-consolidation.test.js",
    "web/tests/master-v2.6-adoption.test.js",
    "web/tests/helpers/local-login-successor.js",
    "web/tests/project-body-layout.test.js",
    "web/tests/ai-project-copy.test.js",
    "web/tests/command-refinement.test.js",
]
before={}
for path in targets+testfiles:
    p=R/path
    if p.exists():
        before[path]=sha(p)
        q=G/"before"/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
put(G/"BEFORE.json",before)
# Pin all existing repository source/configuration content without runtime data.
paths=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard"],cwd=R,text=True).splitlines()
protected_inventory={}
for path in paths:
    p=R/path
    if not p.is_file():continue
    if path.startswith(("backend/src/","backend/migrations/","config/","web/src/")) or path in ["AGENTS.md","five-agents-concepts.html"]:
        protected_inventory[path]=sha(p)
for folder in ["docs/exports","web/src/ai-project/proposal-pdfs"]:
    for p in (R/folder).rglob("*"):
        if p.is_file():protected_inventory[str(p.relative_to(R))]=sha(p)
put(G/"PROTECTED_INVENTORY.json",protected_inventory)
approval={
    "recorded":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "userAnswer":"Ok",
    "inResponseTo":"Approve the exact proposal changes and required synchronization?",
    "scope":scope,
    "review":{p:sha(D/p) for p in ["scope.json","proposal-changes.json","proposed-sync.diff","proposed-production.json","audited-plan.json","traceability-98.json","proposal.html"]},
    "approvedContent":{p:sha(D/"proposed-files"/p) for p in targets},
    "interpretation":"Approve the prepared six-file Production companion alignment, the audited separate plan and required provenance/test synchronization. No Master or runtime implementation change.",
}
put(G/"APPROVAL.json",approval)
for path in targets:
    p=R/path;q=D/"proposed-files"/path
    assert p.exists() or path.endswith("SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json"),path
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(q.read_bytes())
changed={p:sha(R/p) for p in targets}
put(G/"APPROVED_CHANGED_FILES.json",changed)
put(G/"APPROVED_SUCCESSORS.json",{
    "approval_sha256":sha(G/"APPROVAL.json"),
    "successors":{p:{"before":before[p],"after":changed[p],"reason":"User-approved exact v2.6-aligned Production companion and required synchronization; earlier versions preserved."} for p in targets if p in before},
    "new_files":{p:changed[p] for p in targets if p not in before},
})
put(G/"ACTIVE_COPY_MANIFEST.json",{
    "root":"web/src/ai-project","approvalRecord":str((G/"APPROVAL.json").relative_to(R)),
    "files":{p.removeprefix("web/src/ai-project/"):{"sha256":changed[p],"scope":"Approved Production companion aligned to unchanged Master v2.6."} for p in targets if p.startswith("web/src/ai-project/")},
})
put(G/"APPLIED.json",{"status":"content_applied_verification_pending","at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"contentFiles":targets,"masterUnchanged":True,"runtimeImplementationChanges":0})
print(json.dumps({"status":"applied","exactReviewedContentFiles":len(targets),"preservedSourceInventory":len(protected_inventory)}))

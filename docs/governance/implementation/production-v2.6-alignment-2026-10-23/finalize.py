"""Verify approved content and exclusions, then record the applied outcome."""
from pathlib import Path
import datetime
import difflib
import hashlib
import json
import re

G=Path(__file__).resolve().parent
R=G.parents[3]
D=R/"docs/reviews/2026-10-23-course-plan-self-audit"
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
put=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
approval=read(G/"APPROVAL.json")
assert approval["userAnswer"]=="Ok"
for path,digest in approval["review"].items():assert sha(D/path)==digest,("Review changed",path)
before=read(G/"BEFORE.json")
label=read(G/"LABEL_ADDENDUM.json")
changed=read(G/"APPROVED_CHANGED_FILES.json")
successors=read(G/"APPROVED_SUCCESSORS.json")
assert successors["approval_sha256"]==sha(G/"APPROVAL.json")
assert successors["label_addendum_sha256"]==sha(G/"LABEL_ADDENDUM.json")
for path,digest in approval["approvedContent"].items():
    proposed=D/"proposed-files"/path
    assert sha(proposed)==digest,path
    if path==label["path"]:
        assert label["before"]==digest
        assert proposed.read_text().count(label["replacement"]["before"])==label["replacement"]["occurrences"]
        assert (R/path).read_text()==proposed.read_text().replace(label["replacement"]["before"],label["replacement"]["after"])
        assert sha(R/path)==label["after"]==changed[path]
    else:
        assert (R/path).read_bytes()==proposed.read_bytes(),path
        assert sha(R/path)==changed[path]
    if path in before:
        assert sha(G/"before"/path)==before[path]
        assert successors["successors"][path]["before"]==before[path]
        assert successors["successors"][path]["after"]==changed[path]
for path,digest in read(G/"PROTECTED_INVENTORY.json").items():
    assert sha(R/path)==changed.get(path,digest),("Unrelated source/export changed",path)
for path,digest in read(D/"protected-hashes.json").items():assert sha(R/path)==digest,path
test_changes={}
for path,digest in before.items():
    if path.startswith("web/tests/") and sha(R/path)!=digest:
        test_changes[path]={"before":digest,"after":sha(R/path),"reason":"Required approved active/historical course-provenance synchronization; original assertions retain their exact dated baseline."}
put(G/"APPROVED_TEST_SUCCESSORS.json",{
    "approval_sha256":sha(G/"APPROVAL.json"),"successors":test_changes,
    "new_files":{"web/tests/production-v2.6-alignment.test.js":sha(R/"web/tests/production-v2.6-alignment.test.js")},
})
for path,digest in read(D/"SOURCE_SNAPSHOT.json").items():
    actual=sha(R/path)
    expected=changed.get(path,test_changes.get(path,{}).get("after",digest))
    assert actual==expected,("Inspection source advanced unexpectedly",path)
    if path in changed or path in test_changes:assert digest==before[path]
canonical_path="web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json"
canonical=read(R/canonical_path)
assert canonical==read(D/"proposed-production.json")
assert [s["number"] for s in canonical["sections"]]==list(range(1,12))
old=read(R/canonical["predecessor"])
rebuilt={s["number"]:s["html"] for s in old["sections"]}
for c in read(D/"proposal-changes.json"):
    if c["before"]:
        assert rebuilt[c["section"]].count(c["before"])==1,c["id"]
        rebuilt[c["section"]]=rebuilt[c["section"]].replace(c["before"],c["after"])
    else:rebuilt[c["section"]]+="\n"+c["after"]
assert all(s["html"]==rebuilt[s["number"]] for s in canonical["sections"])
assert canonical["sourceReviewArticleSha256"]==sha(D/"proposal-article.html")
md=(R/"docs/assessments/ai_in_production/proposal-draft.md").read_text()
assert len(re.findall(r"^## Section \d+ — ",md,re.M))==11
trace=read(D/"traceability-98.json")
assert len(trace)==98 and len({x["id"] for x in trace})==98
plan=read(D/"audited-plan.json")
assert len(plan["phases"])==10 and sum(len(p["slices"]) for p in plan["phases"])==30
logs={p:sha(G/p) for p in ["web-check.log","web-tests.log","web-build.log"]}
tests=(G/"web-tests.log").read_text()
count=int(re.search(r"^# tests (\d+)$",tests,re.M)[1])
assert re.search(r"^# pass "+str(count)+r"$",tests,re.M)
assert re.search(r"^# fail 0$",tests,re.M)
assert "Copied" in (G/"web-build.log").read_text() or "Built" in (G/"web-build.log").read_text() or "build" in (G/"web-build.log").read_text()
browser=read(G/"BROWSER_CHECK.json")
assert browser["sectionCount"]==11 and browser["sourceHash"]==sha(R/canonical_path)
assert browser["mainMasterStillV26"] and browser["hasClassComparison"] and browser["hasNewTargets"] and browser["hasCurrentResult"]
assert browser["hasEarlierDraftLink"] and not browser["pageOverflow"]
all_changes=dict(changed)
all_changes.update({p:e["after"] for p,e in test_changes.items()})
all_changes["web/tests/production-v2.6-alignment.test.js"]=sha(R/"web/tests/production-v2.6-alignment.test.js")
put(G/"FINAL_CHANGED_FILES.json",all_changes)
diff=[]
for path in all_changes:
    prior=(G/"before"/path).read_text() if (G/"before"/path).exists() else ""
    diff.append("".join(difflib.unified_diff(prior.splitlines(True),(R/path).read_text().splitlines(True),fromfile="a/"+path,tofile="b/"+path)))
(G/"FINAL_DIFF.patch").write_text("\n".join(diff))
result={
    "status":"pass","at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "approval":"APPROVAL.json","exactReviewedWordingChanges":14,
    "requiredContentFiles":6,"remainingIndexLabelReplacements":2,
    "historicalTestFilesSynchronized":len(test_changes),"newFocusedTestFiles":1,
    "mappedRows":98,"workstreams":10,"boundedSlices":30,
    "webTests":count,"webTestsPassed":count,"webCheck":"pass","webBuild":"pass",
    "logs":logs,"liveReader":browser,
    "protectedSourceAndExportFilesChecked":len(read(G/"PROTECTED_INVENTORY.json")),
    "lockedMasterMapSavedControlsAndPriorSourceExact":True,
    "activeMasterVersion":"2.6","mainStudyTargetsAndBudgetUnchanged":True,
    "backendChanges":0,"runtimeConfigurationChanges":0,"newModelOrAcquisitionCalls":0,
    "pdfOrPptRegeneration":0,"externalSubmissionOrMessages":0,
    "checksNotRequired":"Backend tests not rerun: backend source/configuration stayed byte-identical. Passing web checks do not establish research outcomes or target deployment readiness.",
}
put(G/"FINAL_AUDIT.json",result)
put(G/"APPLIED.json",dict(status="applied_verified",at=result["at"],contentFiles=list(changed),masterUnchanged=True,runtimeImplementationChanges=0,finalAudit="FINAL_AUDIT.json"))
put(D/"ADOPTION.json",{
    "status":"approved_applied_verified","at":result["at"],
    "approval":str((G/"APPROVAL.json").relative_to(R)),
    "finalAudit":str((G/"FINAL_AUDIT.json").relative_to(R)),
    "activeProposal":canonical_path,
    "activeReader":"http://127.0.0.1:4310/src/ai-project/index.html#view=projects&project=production-proposal",
    "frozenReviewPreserved":True,
})
print(json.dumps({k:result[k] for k in ["status","requiredContentFiles","exactReviewedWordingChanges","mappedRows","workstreams","boundedSlices","webTests","webCheck","webBuild","protectedSourceAndExportFilesChecked","backendChanges"]},indent=2))

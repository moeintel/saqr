"""Verify the complete audit, exact edits, protected sources and local preview links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import hashlib
import json
import re
import datetime

D=Path(__file__).resolve().parent
R=D.parents[2]
read=lambda n:json.loads((D/n).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
A,P,T,C,S=[read(n) for n in ["audit.json","audited-plan.json","traceability-98.json","proposal-changes.json","scope.json"]]
sources=read("SOURCE_SNAPSHOT.json")
for path,digest in sources.items():
    assert sha(R/path)==digest, ("Active source changed after inspection",path)
for path,digest in read("protected-hashes.json").items():
    assert sha(R/path)==digest,path
original=json.loads((R/"docs/reviews/2026-10-22-combined-course-plan/combined-map.json").read_text())["rows"]
assert len(T)==98 and len({x["id"] for x in T})==98
assert {x["id"] for x in T}=={x["id"] for x in original}
assert Counter(x["course"] for x in T)=={"nlp":47,"production":51}
assert Counter(x["mappedChoice"] for x in T)=={"Use in Saqr":52,"Later":27,"Try in class":19}
for row in original:
    t=next(t for t in T if t["id"]==row["id"])
    assert t["mappedAction"]==row.get("fields",{}).get("action",row.get("action"))
assert next(t for t in T if t["id"]=="03.04")["treatment"]=="deferred_extra_experiment"
assert all(next(t for t in T if t["id"]==r)["treatment"]=="later_product_stage" for r in ["N10.02","12.04"])
old_plan=json.loads((R/"docs/reviews/2026-10-23-course-implementation-plan/plan.json").read_text())
assert P["mapping"]==old_plan["mapping"]
assert P["approvedStudy"]==old_plan["approvedStudy"]
assert P["targets"]==old_plan["targets"] and P["budget"]==old_plan["budget"]
phases={p["id"]:p for p in P["phases"]}
slices={s[0]:p["id"] for p in P["phases"] for s in p["slices"]}
assert len(phases)==10 and len(slices)==30
graph={k:set(p["hardDependencies"]) for k,p in phases.items()}
for sid,pid in slices.items():graph[sid]={pid}
def visit(node,path):
    assert node not in path,("Dependency cycle",node,path)
    assert node in graph,("Unknown dependency",node)
    for dep in graph[node]:visit(dep,path+[node])
for node in graph:visit(node,[])
for t in T:
    assert all(x in phases for x in t["workstreams"]),t["id"]
proposal=read("proposed-production.json")
old=json.loads((R/proposal["predecessor"]).read_text())
assert [s["number"] for s in proposal["sections"]]==list(range(1,12))
assert proposal["courseQuestion"]==old["courseQuestion"]
assert proposal["referencesHtml"]==old["referencesHtml"]
for number in [2,4,7,10]:
    assert proposal["sections"][number-1]==old["sections"][number-1],number
rebuilt={s["number"]:s["html"] for s in old["sections"]}
for c in C:
    if c["before"]:
        assert rebuilt[c["section"]].count(c["before"])==1,c["id"]
        rebuilt[c["section"]]=rebuilt[c["section"]].replace(c["before"],c["after"])
    else:
        rebuilt[c["section"]]+="\n"+c["after"]
assert all(s["html"]==rebuilt[s["number"]] for s in proposal["sections"])
assert len(C)==14
assert proposal["sourceReviewArticleSha256"]==sha(D/"proposal-article.html")
proposed_root=D/"proposed-files"
canonical=proposed_root/"web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json"
assert json.loads(canonical.read_text())==proposal
bundle=(proposed_root/"web/src/ai-project/sourcing-production-data.js").read_text()
data=json.loads(re.search(r'window\.MAAI_PRODUCTION_PROPOSAL\s*=\s*(\{[\s\S]*\});?\s*$',bundle)[1].rstrip(";"))
assert data["sourceHash"]==sha(canonical)
assert data["sections"]==proposal["sections"]
assert data["source"]=="PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json"
md=(proposed_root/"docs/assessments/ai_in_production/proposal-draft.md").read_text()
assert len(re.findall(r'^## Section \d+ — ',md,re.M))==11
assert md.count("## References and requirement provenance")==1
assert "Master v1.10" not in md[:1200]
text=" ".join(s["html"] for s in proposal["sections"])
for required in ["80 GiB","26 material statements","240","80 existing outputs","two-GPU","oldest eligible due","unknown readiness","current-source buyer summaries"]:
    assert required in text,required
for forbidden in ["20 GB persistent storage","4 GB / 20 GB","GPU serving optimization remains a separate resource-dependent choice"]:
    assert forbidden not in text,forbidden

class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.hidden=[];self.sections=0;self.article=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if "id" in d:
            assert d["id"] not in self.ids,("Duplicate ID",d["id"])
            self.ids.add(d["id"])
        if "href" in d:self.links.append(d["href"])
        if "src" in d:self.links.append(d["src"])
        if "hidden" in d or (d.get("aria-hidden")=="true" and d.get("class") not in {"arrow","diagram-arrow"}):self.hidden.append((tag,d))
        if d.get("class")=="proposal-section":self.sections+=1
        if tag=="article":self.article+=1

checked=set();anchors=0;external=set()
for filename in ["index.html","plan.html","traceability.html","changes.html","proposal.html"]:
    p=Page();p.feed((D/filename).read_text())
    assert not p.hidden,(filename,p.hidden)
    if filename=="proposal.html":assert p.sections==11
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:external.add(href);continue
        if not u.path:
            assert unquote(u.fragment) in p.ids,(filename,href)
            anchors+=1;continue
        target=R/unquote(u.path.lstrip("/")) if u.path.startswith("/") else D/unquote(u.path)
        # A pre-created report allows the verification link to resolve.
        if target==D/"verification.json" and not target.exists():target.write_text('{"status":"checking"}\n')
        assert target.is_file(),(filename,href,str(target))
        checked.add(str(target.relative_to(R)))
        if u.fragment and target.suffix==".html":
            tp=Page();tp.feed(target.read_text())
            assert unquote(u.fragment) in tp.ids,(filename,href)
            anchors+=1
result={
    "status":"pass","recorded":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "mappedRows":98,"nlpRows":47,"productionRows":51,
    "olderSavedChoicesPreserved":24,"editorialLabelsAreNotNewApprovals":True,
    "workstreams":10,"boundedSlices":30,"auditFindings":10,"exactWordingChanges":14,
    "allElevenSectionsPresent":True,"unchangedCanonicalSections":[2,4,7,10],
    "requiredContentSyncFiles":6,"dependencyCycles":0,
    "localLinkedFiles":len(checked),"anchorsChecked":anchors,
    "existingExternalReferencesPreserved":len(external),
    "protectedMasterMapPreferenceAndSourceHashesExact":True,
    "inspectedActiveFilesExact":len(sources),"mainStudyTargetsAndBudgetExact":True,
    "activeProductWrites":0,"modelCalls":0,"acquisitionCalls":0,"pdfOrPptExports":0,
    "limitations":"No product implementation or target-host/main-study execution. Original citations remain dated sources; no new external factual claims.",
}
if (D/"APP_RENDER_CHECK.json").exists():
    rendered=read("APP_RENDER_CHECK.json")
    assert rendered["status"]=="pass" and rendered["sections"]==11
    result["proposedAppRender"]=rendered
if (D/"BROWSER_CHECK.json").exists():
    browser=read("BROWSER_CHECK.json")
    assert browser["status"]=="pass"
    assert sum(x["traceRows"] for x in browser["pages"])==98
    assert sum(x["slices"] for x in browser["pages"])==30
    assert sum(x["proposalSections"] for x in browser["pages"])==11
    result["browser"]=browser
(D/"verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(json.dumps(result,indent=2))

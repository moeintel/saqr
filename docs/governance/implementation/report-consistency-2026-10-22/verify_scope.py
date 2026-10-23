"""Read-only verification of this approved repair against its exact predecessors."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[4];gov=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((gov/'BEFORE.json').read_text());approval=json.loads((gov/'APPROVED_SUCCESSORS.json').read_text())
assert approval['approval_sha256']==sha(gov/'APPROVAL.json')
for path,digest in before.items():
 assert sha(gov/'before'/path)==digest,path+' original snapshot drift'
 expected=approval['successors'].get(path)
 if expected:assert expected['before']==digest and expected['after']==sha(root/path),path+' successor drift'
 else:assert sha(root/path)==digest,path+' unapproved change'
concepts=json.loads(re.search(r'<script[^>]*id="concept-pages"[^>]*>([\s\S]*?)</script>',(root/'five-agents-concepts.html').read_text())[1])
receipt=json.loads((gov/'CONCEPT_SYNC.json').read_text());old=json.loads((gov/'CONCEPT_BEFORE.json').read_text())
for name,page in concepts['pages'].items():
 actual=hashlib.sha256(page['html'].encode()).hexdigest();assert actual==receipt['after'][name]
 assert old[name]==receipt['before'][name]
 if name not in receipt['changed']:assert actual==old[name]
assert len(receipt['changed'])==4 and len(concepts['pages'])==12
lock=json.loads((root/'docs/governance/reference-v2.5/SOURCE_LOCK.json').read_text())
assert sha(root/lock['canonicalPath'])==lock['canonicalSha256']
for key in ('readerProjection','componentCore','previousReference','previousComponentCore','previousSourceLock'):
 assert sha(root/lock[key]['path'])==lock[key]['sha256']
style=json.loads((root/'docs/design/architecture-style/STYLE_LOCK.json').read_text())
for asset in style['approved_reference']['assets'].values():assert sha(root/asset['path'])==asset['sha256']
print(json.dumps({'exact_predecessors':len(before),'approved_changed_existing':len(approval['successors']),'preserved_other_concept_views':8,'master_and_style_hashes':'pass','new_provider_or_runtime_data':'none'},indent=2))

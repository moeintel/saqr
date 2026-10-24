"""Verify only the approved delta; no runtime writes or model/network work."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[4];G=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((G/'BEFORE.json').read_text());m=json.loads((G/'APPROVED_SUCCESSORS.json').read_text());assert sha(G/'APPROVAL.json')==m['approval_sha256']
for name,digest in before.items():
 assert sha(G/'before'/name)==digest,name+' predecessor changed'
 assert sha(ROOT/name)==m['successors'].get(name,{'after':digest})['after'],name+' unreviewed drift'
for name,digest in json.loads((G/'NEW_FILES.json').read_text()).items():assert sha(ROOT/name)==digest,name+' new-file drift'
s=(ROOT/'five-agents-concepts.html').read_text();d=json.loads(re.search(r'<script type="application/json" id="concept-pages">([\s\S]*?)</script>',s)[1]);sync=json.loads((G/'CONCEPT_SYNC.json').read_text());assert sorted(sync['changed'])==['research/explanation','research/map','team/explanation','team/map']
for name,page in d['pages'].items():
 assert hashlib.sha256(page['html'].encode()).hexdigest()==sync['after'][name]
 if name not in sync['changed']:assert sync['before'][name]==sync['after'][name]
class StaticHTML(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.refs=[];self.active=[]
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  if attrs.get('id'):assert attrs['id'] not in self.ids;self.ids.add(attrs['id'])
  for key in ('href','src'):
   if key in attrs:self.refs.append(attrs[key])
  if tag in {'iframe','script'}:self.active.append(tag)
p=ROOT/'docs/reviews/2026-10-22-research-completion-repair/index.html';parser=StaticHTML();parser.feed(p.read_text());assert not parser.active
for ref in parser.refs:
 u=urlparse(ref);assert not u.scheme,'Unexpected external resource'
 if u.path:assert (p.parent/unquote(u.path)).exists(),ref
 elif u.fragment:assert u.fragment in parser.ids,ref
assert len(d['pages'])==12
print(json.dumps({'status':'pass','preserved_predecessors':len(before),'exact_existing_successors':len(m['successors']),'other_eight_concepts_exact':True,'guide_local_links_valid':len(parser.refs),'guide_remote_resources':0,'rendered_browser_preview':'blocked by local-file URL policy; no workaround attempted','scope_excludes_live_activity':True}))

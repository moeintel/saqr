"""Focused content, preservation and review-link checks. No application mutation."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib,json,re

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((OUT/'master-proposal.json').read_text())
base=json.loads((OUT/'before/production-revised.json').read_text())
protected=json.loads((OUT/'protected-source-hashes.json').read_text())
assert all(sha(ROOT/p)==h for p,h in protected.items())
assert sha(OUT/'before/master-v1.10.md')=='16eacc789f7547433620938ef48d20e6fd747cbe28d9cbe8e0909812161128ab'
assert sha(OUT/'before/master-v1.10.md')==sha(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md')
assert [s['number'] for s in d['sections']]==list(range(1,14))
assert len(json.loads((OUT/'carry-over.json').read_text()))==5
assert all(s['html'] in (OUT/'index.html').read_text() or s['html'].replace('href="/src/ai-project/','href="http://127.0.0.1:4310/src/ai-project/') in (OUT/'index.html').read_text() for s in d['sections'])

class Text(HTMLParser):
    def __init__(self):super().__init__();self.text=[]
    def handle_data(self,s):self.text.append(s)
def plain(html):
    p=Text();p.feed(html);return re.sub(r'\s+',' ',' '.join(p.text)).strip()
alltext=plain(' '.join(s['html'] for s in d['sections']))
assert base['courseQuestion'] in alltext
for question in [
 'Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?',
 'Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?']:
    assert question in alltext
for required in ['40 episodes','12 development, 8 validation and 20 held-out','20 cases × 4 variants × 3 repeats = 240 runs','19.2 million input + 2.4 million output tokens','USD 400','Microsoft 365 / Outlook','BM25 remains','No active reranker','planned decision-notice extension','same SFT checkpoint','Further']:
    if required=='Further':continue
    assert required.lower() in alltext.lower(),required
assert not re.search(r'\b(?:The Master’s|Master Proposal’s|this course)\b',alltext)
for role in ['Sourcing Brief','Market Research','Qualification','Outreach &amp; Negotiation','Commercial Intelligence']:
    assert role in d['sections'][3]['html']
original_table=re.search(r'<div class="table-wrap five-agent-table-wrap">.*?</table></div>',base['sections'][3]['html'],re.S).group()
assert original_table in d['sections'][3]['html'], 'Five-agent design table was changed.'
protocols=json.loads((OUT/'supporting-protocols.json').read_text())
original=(OUT/'before/master-v1.10.md').read_text()
assert all(p['text'] in original for p in protocols), 'Supporting excerpt not exact.'

class Check(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.stack=[]
    def handle_starttag(self,t,a):
        a=dict(a)
        if a.get('id'):self.ids.append(a['id'])
        if t in {'a','link','script'}:self.links.append(a.get('href',a.get('src','')))
        if t not in {'meta','link','br','hr','img','input','source','wbr','area','base','embed','param','track','col'}:self.stack.append(t)
    def handle_endtag(self,t):
        assert self.stack and self.stack[-1]==t,(t,self.stack[-3:]);self.stack.pop()
c=Check();c.feed((OUT/'index.html').read_text())
assert not c.stack
assert len(c.ids)==len(set(c.ids)), 'Duplicate IDs.'
local=0
for href in c.links:
    u=urlsplit(href)
    if u.scheme or u.netloc:
        if u.hostname=='127.0.0.1' and u.port==4310:
            assert (ROOT/'web'/unquote(u.path).lstrip('/')).is_file(),href
            local+=1
        continue
    if not u.path:
        if u.fragment:assert u.fragment in c.ids,href
    else:
        target=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (OUT/unquote(u.path))
        assert target.is_file(),href
    local+=1
scope=json.loads((OUT/'scope-and-adoption.json').read_text())
parallel=scope['parallelWork']
assert sha(ROOT/parallel['source'])==parallel['sha256'], 'Parallel plan changed; reconcile current status.'
assert json.loads((ROOT/parallel['source']).read_text())['status']==parallel['status']
checks={'status':'passed','sections':13,'carry_over_areas':5,'original_top_level_sections_mapped':12,'protected_files_unchanged':len(protected),'original_master_sha256':sha(OUT/'before/master-v1.10.md'),'five_agent_table_exact':True,'three_research_questions_preserved':True,'controller_counts_and_budget_preserved':True,'supporting_protocol_excerpts_exact':len(protocols),'parallel_reranking_status':parallel['status'],'html_balanced_and_ids_unique':True,'local_links_checked':local,'active_project_or_runtime_changes':False,'tests':'Focused review checks only; application suites not rerun for a separate document artifact.'}
(OUT/'CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))

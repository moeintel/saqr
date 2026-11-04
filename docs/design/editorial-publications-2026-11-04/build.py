"""Isolated editorial projections. Preserve every block’s lineage and record proposed copy edits."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import hashlib,json,re
from lxml import html
from copy_edits import apply
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
SOURCE=ROOT/'web/src/ai-project/assets/publication-v3.1-r2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def part(section,indices=None,style=''):
    return {'section':section,'blocks':indices,'class':style}
def grid(*columns,style=''):
    return {'columns':list(columns),'class':style}
def page(title,*parts,style=''):
    return {'title':title,'parts':list(parts),'class':style}
plans={
'proposal':[
 page('The original Saqr cover',part('proposal-cover'),style='cover'),
 page('The proposal in one reading',part('p01'),part('p02',[9]),part('p03',[0,1,2,3,4]),style='opening'),
 page('The problem and the evidence',part('p02',list(range(9))),part('p11',[6,7]),style='evidence'),
 page('One case. Four roles.',part('p04'),style='journey plate'),
 page('ACC must earn its place',part('p05',[0,1,2,3,4,5,6,8,9]),style='controller'),
 page('Preserve the meaning of the evidence',part('p06'),style='evidence-method'),
 page('The shared execution method',part('p07',[3,4,5,6]),style='architecture plate'),
 page('Production focus, scope and ownership',part('p07',[0,1,2]),grid([part('p03',[5,6,7,8]),part('p08',[5])],[part('p09',[3,4,5,6]),part('p08',[4])]),part('p14',[0,1,2,3]),style='scope-notes'),
 page('Deploy and maintain one service',grid([part('p08',[0,1,2,3],style='ledger stack')],[part('p09',[0,1,2],style='ledger lifecycle')]),style='paired'),
 page('A study that can reject the claim',part('p10'),part('p05',[7]),part('p11',[4,5]),style='study-page'),
 page('Measure outcomes; gate the work',part('p11',[0,1,2,3]),part('p13',[5,6],style='delivery'),style='acceptance-page'),
 page('Supplier content and buyer authority',part('p12'),style='security'),
 page('The cost, commitment and references',part('p13',[0,1,2,3,4]),part('p14',[4,5,6,7,8]),style='closing')],
'assignment':[
 page('The matching Saqr cover',part('assignment-cover'),style='cover'),
 page('The architecture brief',part('a01'),style='opening architecture-brief'),
 page('Context, containers and placement',part('a02'),style='plate topology'),
 page('Components and resource boundaries',part('a03'),part('a13',[2]),style='components-page'),
 page('The model and its actual contract',part('a06'),part('a17',[3,4,5,6,7]),style='model-page'),
 page('Interfaces and failure contracts',part('a04'),style='interfaces'),
 page('A request, from admission to outcome',part('a05'),style='plate sequence'),
 page('Independent entry and finite delegation',part('a07'),style='plate workflow'),
 page('Durable state and recovery',part('a08'),part('a18',[3,4],style='release-gates'),style='plate states'),
 page('Parallelism and serving decisions',grid([part('a09',style='ledger parallelism')],[part('a10',[0,1,2,3,4,5],style='ledger serving')]),style='paired'),
 page('Data flow and lineage',part('a11'),style='plate lineage'),
 page('Persistence and response contracts',part('a12'),part('a13',[7]),style='records-page'),
 page('Deployment and full-cost limits',part('a13',[0,1]),grid([part('a13',[3,6],style='ledger configuration')],[part('a13',[4,5]),part('a10',[6,7],style='ledger pricing')]),style='deployment-page'),
 page('From sourcing error to release',part('a14',[0,1,2,3]),style='plate release'),
 page('Supplier-facing security and observability',part('a15'),style='security'),
 page('Two bounded software experiments',part('a16'),style='experiments'),
 page('Technical annex and source crosswalk',grid([part('a17',[0,1,2,8],style='ledger annex'),part('a14',[4])],[part('a18',[0,1,2,5,6],style='ledger crosswalk'),part('a14',[5])]),style='paired annex-page')]
}

def build():
 manifest={'base_main':'628d3025e163617a76f20157b3de6b36596ca2fe','status':'editable design proposal; no export or active app changes','wording':'Every source block represented once. Proposed concise wording is shown in WORDING_DIFF.json; approved full source and all core/protocol files remain exact.','papers':{}}
 changes=[]
 for name,plan in plans.items():
  tree=html.parse(str(SOURCE/f'{name}.html'));source=tree.xpath('//template')[0]
  before_words=len(re.findall(r'\S+',source.text_content()));changes.extend({'paper':name,**c} for c in apply(source))
  expected=[];edit=0
  for section in source.xpath('./section'):
   for i,node in enumerate(section):
    bid=f'{section.get("id")}:{i}';node.set('data-source-block',bid);expected.append(bid)
   for node in section.xpath('.//p|.//h1|.//h2|.//h3|.//li|.//td|.//th|.//figcaption'):
    if node.xpath('ancestor::li') and node.tag!='li':continue
    if node.get('class')=='cover-rule':continue
    node.set('data-edit-id',str(edit));edit+=1
   for image in section.xpath('.//img'):
    path=(SOURCE/image.get('src')).resolve();image.set('src','/src/ai-project/assets/publication-v3.1-r2/'+image.get('src'))
    # Browser knows the exact intrinsic ratio before layout, even on first navigation.
    svg=html.parse(str(path)).getroot();match=re.search(r'viewBox=["\']([^"\']+)',path.read_text())
    if match:
     box=[float(x) for x in re.split(r'[,\s]+',match[1].strip())];image.set('width',str(box[2]));image.set('height',str(box[3]))
  sections={s.get('id'):s for s in source.xpath('./section')};used=[]
  def collect(item):
   if 'columns' in item:
    for col in item['columns']:
     for x in col:collect(x)
   else:
    sid=item['section'];indices=item['blocks'] if item['blocks'] is not None else range(len(sections[sid]))
    used.extend(f'{sid}:{i}' for i in indices)
  for p in plan:
   for item in p['parts']:collect(item)
  assert Counter(used)==Counter(expected),(name,Counter(expected)-Counter(used),Counter(used)-Counter(expected))
  title='Project proposal' if name=='proposal' else 'AIP Assignment #2'
  templates=html.tostring(source,encoding='unicode')
  text=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · {title} · Editorial preview</title><link rel="icon" href="data:,"><link rel="stylesheet" href="editorial.css"></head><body data-document="{name}">
<header class="workbench"><a class="desk" href="index.html">SAQR / EDITORIAL DESK</a><span>{title}</span><span id="page-count" role="status">Preparing pages…</span><nav aria-label="Preview controls"><button data-edit aria-expanded="false">Edit copy</button><button data-save>Save draft</button><button data-download>Download edits</button><button data-reset>Reset draft</button><a href="http://127.0.0.1:4363/src/ai-project/index.html#view=projects&amp;project={'implementation' if name=='proposal' else 'assignment-2'}" target="_blank" rel="noopener">Published edition ↗</a></nav></header>
<section class="editor" hidden aria-label="Edit this preview"><label>Text block <select data-blocks></select></label><label>Preview wording <textarea data-text rows="5"></textarea></label><button data-apply>Update preview</button><p data-edit-status role="status">Edits stay in this preview; original source and app remain unchanged.</p></section>
<aside class="reader-index"><p class="rail-label">IN THIS EDITION</p><nav data-page-index aria-label="Page navigation"></nav><p class="rail-note">Same core. Sharper reading order.<br>Proposed copy changes are tracked. Original artwork and diagrams preserved.</p><p data-layout-status role="status"></p><a href="{'assignment' if name=='proposal' else 'proposal'}.html">Read the {'Assignment' if name=='proposal' else 'proposal'} →</a></aside>
<main class="sheets" aria-label="{title} editable editorial preview"></main>
{templates}<script type="application/json" id="page-plan">{json.dumps(plan,ensure_ascii=False)}</script><script type="module" src="editor.js"></script></body></html>'''
  (HERE/f'{name}.html').write_text(text)
  manifest['papers'][name]={'source':str((SOURCE/f'{name}.html').relative_to(ROOT)),'source_sha256':sha(SOURCE/f'{name}.html'),'original_words':before_words,'words':len(re.findall(r'\S+',source.text_content())),'source_blocks':len(expected),'editable_blocks':edit,'designed_pages':len(plan),'all_blocks_used_once':True}
 (HERE/'WORDING_DIFF.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False)+'\n')
 (HERE/'SOURCE.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (HERE/'PLAN.json').write_text(json.dumps({'steps':[{'step':1,'task':'Audit current paper density, rubrics and core','status':'complete'},{'step':2,'task':'Build matching editable editorial designs','status':'in_progress'},{'step':3,'task':'Verify every block, all pages, diagrams and preview controls','status':'pending'},{'step':4,'task':'Present concrete layouts for design approval before exports','status':'pending'}],'affected_representations':{'current_task':'Isolated HTML/CSS/JS review and source-custody evidence only.','after_approval':'Successor publication HTML/PDF/ZIP, native loaders/download links, publication lock, status/guide synchronization and controlled private app upgrade.','unchanged':'Master v3.1, core, study protocols, prior publications, original SVG artwork and all six diagram sources, private case and permissions.'}},indent=2)+'\n')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':build()

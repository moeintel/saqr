"""Prepare the approved papers for the existing native reader and PDF pagination.

Only presentation projections are written. Canonical/protocol bytes are inputs.
"""
from pathlib import Path
from lxml import html,etree
import hashlib,json,shutil

ROOT=Path(__file__).resolve().parent.parents[2]
PREVIEW=ROOT/'docs/design/manzoor-feedback-2026-11-03'
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare():
 ASSETS.mkdir(parents=True,exist_ok=True)
 record={'edition':'3.1','approval':'docs/governance/reference-v3.1/APPROVAL.json','papers':{}}
 for name,title in [('proposal','Saqr · Project proposal'),('assignment','Saqr · Assignment #2')]:
  source=PREVIEW/f'{name}-content.html'
  approved=html.fromstring((PREVIEW/f'{name}.html').read_text())
  dom=etree.Element('main')
  for paper in approved.xpath('//main//article'):
   article=etree.SubElement(dom,'section',{'id':paper.get('id'),'data-title':paper.get('data-title')})
   for node in paper.xpath('./div[@class="page-body"]/*'):article.append(node)
  for article in dom:
   if name=='proposal' and article.get('id')=='p01':article.set('data-cover','true')
  for element in dom.xpath('.//*[@data-editable]'):element.attrib.pop('data-editable')
  assert not '{{' in html.tostring(dom,encoding='unicode'),'Unresolved publication fields'
  for image in dom.xpath('.//img[@src]'):
   old=(source.parent/image.get('src')).resolve()
   if name=='assignment':
    dest=ASSETS/'diagrams'/old.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(old,dest);image.set('src','diagrams/'+old.name)
   else:
    dest=ASSETS/'figures'/old.name;dest.parent.mkdir(exist_ok=True);shutil.copy2(old,dest);image.set('src','figures/'+old.name)
  for link in dom.xpath('.//a[@href]'):
   href=link.get('href')
   if not href.startswith(('https:','http:','#')):
    path=(source.parent/href).resolve()
    if path.is_relative_to(ROOT/'web'):link.set('href','/'+path.relative_to(ROOT/'web').as_posix())
    elif path.is_relative_to(ROOT):link.set('href','/api/documentation/'+path.relative_to(ROOT).as_posix())
  for table in dom.xpath('.//table'):
   parent=table.getparent();wrap=etree.Element('div',{'class':'table-wrap'});parent.replace(table,wrap);wrap.append(table)
  sections=''.join(html.tostring(e,encoding='unicode') for e in dom)
  body=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="data:,"><link rel="stylesheet" href="publication.css"></head><body data-document="{name}"><header class="toolbar"><strong>{title}</strong><a href="{name}.pdf" download>Download PDF</a><a href="/docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md">Master v3.1 source</a><span id="page-count" role="status">Preparing pages…</span></header><template id="document-source">{sections}</template><main class="sheets" aria-label="{title}"></main><script type="module" src="paginate.js"></script></body></html>'''
  (ASSETS/f'{name}.html').write_text(body)
  record['papers'][name]={'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'html_sha256':sha(ASSETS/f'{name}.html'),'sections':len(dom),'figures':len(dom.xpath('.//figure'))}
 (ASSETS/'SOURCE.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps(record['papers'],indent=2))

if __name__=='__main__':prepare()

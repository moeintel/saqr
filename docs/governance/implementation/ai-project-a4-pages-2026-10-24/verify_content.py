from pathlib import Path
from lxml import html
import json,re,hashlib
root=Path(__file__).resolve().parent
sources=json.loads((root/'source-render.json').read_text())
selectors={'implementation':'data-complete-proposal','academic':'data-academic-document','production-proposal':'data-production-proposal-document','nlp-proposal':'data-nlp-proposal-document','appendix':'data-appendix-document'}
def content(markup,attribute):
 tree=html.fromstring(markup)
 doc=tree if attribute in tree.attrib else tree.xpath('//*[@'+attribute+']')[0]
 for el in doc.xpath('.//*[@data-a4-repeated] | .//*[contains(concat(" ",normalize-space(@class)," ")," project-a4-sheet-folio ")] | .//*[contains(concat(" ",normalize-space(@class)," ")," appendix-running-head ")] | .//*[contains(concat(" ",normalize-space(@class)," ")," appendix-folio ")] | .//*[contains(concat(" ",normalize-space(@class)," ")," nlp-proposal-folio ")] | .//*[contains(concat(" ",normalize-space(@class)," ")," proposal-back-top ")]'):
  if el.getparent() is not None:el.drop_tree()
 text=re.sub(r'\s+','',''.join(doc.itertext()))
 links=[(re.sub(r'\s+','',''.join(a.itertext())),a.get('href')) for a in doc.xpath('.//a[@href]')]
 return text,links
checks={}
for panel,attribute in selectors.items():
 actual=json.loads((root/('browser-'+panel+'.json')).read_text())
 before,old_links=content(sources[panel],attribute)
 after,new_links=content(actual['html'],attribute)
 stats=actual['stats']
 checks[panel]={'pages':stats['pages'],'text_exact':before==after,'source_links_retained':old_links==new_links,'source_characters':len(before),'rendered_characters':len(after),'no_overflow':all(p['scroll']<=p['client']+1 for p in stats['sheets']),'A4_ratio':all(abs(p['height']/p['width']-297/210)<.002 for p in stats['sheets']),'no_oversize':stats['oversize']==0,'all_images_loaded':all(p['complete'] and p['width']>0 for p in stats['images'])}
 if before!=after:
  i=next((i for i,(a,b) in enumerate(zip(before,after)) if a!=b),min(len(before),len(after)))
  checks[panel]['first_text_difference']={'at':i,'source':before[max(0,i-80):i+200],'rendered':after[max(0,i-80):i+200]}
 if old_links!=new_links:checks[panel]['link_counts']={'source':len(old_links),'rendered':len(new_links)}
(root/'CONTENT_CHECK.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks,indent=2))
assert all(all(v for k,v in row.items() if k not in ['pages','source_characters','rendered_characters']) for row in checks.values()),'A4 content/layout check failed'

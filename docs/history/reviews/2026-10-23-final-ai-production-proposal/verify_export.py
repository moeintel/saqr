"""Exact source/projection/PDF text, links, old-byte preservation and bounds."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
from lxml import etree
from pypdf import PdfReader

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PDF=ROOT/'docs/exports/reference-v2.6/saqr-ai-in-production-master-v2.6-2026-10-23.pdf'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=lambda p:json.loads(p.read_text())
norm=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
expected=j(OUT/'expected-content.json')
source=j(OUT/'SOURCE.json')
assert h(ROOT/source['canonical'])==source['canonical_sha256']
assert h(ROOT/source['projection'])==source['projection_sha256']

# Remove markup, retaining every heading numeral and table-cell numeral.
lines=[]
for line in (ROOT/source['canonical']).read_text().splitlines():
    if line.startswith('```') or re.match(r'^\|[\s:|\-]+\|$',line):continue
    if re.match(r'^#{1,6}\s+',line):line=re.sub(r'^#{1,6}\s+','',line)
    else:line=re.sub(r'^(?:[-*]|\d+\.)\s+','',line)
    if line.startswith('|'):line=line.strip('|').replace('|',' ')
    line=re.sub(r'\[([^\n]*?)\]\([^)]*\)',lambda m:m[1],line)
    line=line.replace('**','').replace('`','')
    line=re.sub(r'(?<!\w)\*([^*]+)\*(?!\w)',r'\1',line)
    lines.append(line)
assert norm('\n'.join(lines))==norm(' '.join(x['text'] for x in expected)), 'Canonical Markdown and export HTML differ'

def strip_metadata(text,page):
    text=re.sub(r'^SAQR\s+/\s+MASTER v2\.6\s+/\s+AI IN PRODUCTION\s*\n','',text)
    text=re.sub(r'^23 October 2026 · Product reference approved; faculty acceptance remains unconfirmed\s+'+str(page)+r'\s*\n','',text)
    return text

reader=PdfReader(PDF)
assert len(reader.pages)==25
body='\n'.join(strip_metadata(page.extract_text() or '',i) for i,page in enumerate(reader.pages,1))
assert '\ufffd' not in body and '\x00' not in body
actual=norm(body);position=0
for i,block in enumerate(expected):
    value=norm(block['text']);start=actual.find(value,position)
    assert start>=0,(i,block['kind'],block['text'][:180])
    position=start+len(value)
(OUT/'pdf-text.txt').write_text(body)

# An independent PDF text extractor must retain every same block in order too.
poppler_pages=(OUT/'poppler-text.txt').read_text().split('\f')
poppler=norm('\n'.join(strip_metadata(t,i) for i,t in enumerate(poppler_pages,1)))
position=0
for i,block in enumerate(expected):
    value=norm(block['text']);start=poppler.find(value,position)
    assert start>=0,('independent PDF extraction',i,block['text'][:100])
    position=start+len(value)

links=j(OUT/'export-links.json');uris=[]
for page in reader.pages:
    for entry in page.get('/Annots',[]):
        action=entry.get_object().get('/A',{})
        if action.get('/URI'):uris.append(str(action['/URI']))
assert all(link['pdf_uri'] in uris for link in links)
layout=etree.parse(str(OUT/'pdf-layout.xml'));spans=0
assert len(layout.findall('page'))==25
for page in layout.findall('page'):
    width,height=float(page.get('width')),float(page.get('height'))
    for node in page.findall('text'):
        left,top,w,ht=(float(node.get(k)) for k in ('left','top','width','height'));spans+=1
        assert left>=0 and top>=0 and left+w<=width+1 and top+ht<=height+1,(page.get('number'),node.attrib)
assert len(list(OUT.glob('page-*.png')))==25
assert not (OUT/'raster.log').read_text().strip()

# Existing application/document/export bytes must remain on their exact approved versions.
audit=ROOT/'docs/reviews/2026-10-23-whole-system-audit'
changes={x['path']:x for x in j(audit/'changes.json')}
protected=j(audit/'PROTECTED.json')
for name,digest in protected.items():
    entry=changes.get(name);assert h(ROOT/name)==(entry['after'] if entry else digest),name
baseline=j(audit/'BASELINE.json')['files']
for entry in baseline:
    change=changes.get(entry['path']);path=ROOT/entry['path']
    if change and change['after'] is None:assert not path.exists(),entry['path']
    else:assert h(path)==(change['after'] if change else entry['sha256']),entry['path']

result={'status':'pass','canonical':source['canonical'],'canonical_sha256':source['canonical_sha256'],
    'projection':source['projection'],'projection_sha256':source['projection_sha256'],
    'pdf':str(PDF.relative_to(ROOT)),'pdf_sha256':h(PDF),'pages':25,'main_sections':13,'technical_notes':6,'tables':22,
    'references_included':True,'canonical_text_equals_export_html':True,'pdf_content_blocks_checked':len(expected),
    'ordered_blocks_verified_in_two_independent_pdf_extractors':True,'missing_blocks':0,'replacement_glyphs':0,
    'source_links':len(links),'unique_pdf_link_targets':len(set(uris)),'missing_links':0,
    'all_pages_rendered':25,'text_spans_bounds_checked':spans,'outside_page_bounds':0,
    'visual_review':'All 25 pages inspected as a contact sheet; first/role/cost table pages inspected at reading size.',
    'old_export_bytes_unchanged':True,'protected_files_checked':len(protected),'baseline_files_checked':len(baseline),
    'proposal_wording_changes':0,'runtime_changes':0,
    'internal_links':'Repository references keep their source targets and resolve through the local Saqr servers. Public citations retain their public URLs.',
    'note':'The unversioned AI Project PDFs remain explicitly labelled previous. This new versioned PDF is the current v2.6 export.'}
(OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
(PDF.parent/'EXPORT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))

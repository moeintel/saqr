"""Render the settled page allocation with bounds checks and embedded evidence."""
from pathlib import Path
import hashlib,json
from weasyprint import HTML,Attachment

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r2'
record={}
for name,expected in [('proposal',17),('assignment',20)]:
    pages=(HERE/f'{name}-pages.html').read_text()
    assert pages.count('class="sheet')==expected
    # PDF engines do not reproduce the cover's embedded fonts/alpha-mask identically.
    # Overlay its high-resolution, exact browser-rendered artwork; retain the source SVG text layer.
    pages=pages.replace('</section>',f'<img class="cover-render" src="cover-{name}.png" alt="Exact approved Saqr illustrated cover"></section>',1)
    text=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Saqr {name}</title><link rel="stylesheet" href="publication.css"><body data-document="{name}"><main class="sheets">{pages}</main></body></html>'
    (ASSETS/f'{name}-print.html').write_text(text)
    document=HTML(string=text,base_url=str(ASSETS)+'/').render()
    assert len(document.pages)==expected,(name,len(document.pages),expected)
    errors=[]
    def inspect(box,bounds=None):
        if box.element is not None and 'page-content' in box.element.get('class','').split():bounds=(box.position_x,box.position_y,box.width,box.height)
        if bounds and (getattr(box,'text','') or box.element_tag=='img'):
            x,y,w,h=bounds
            if box.position_x<x-.75 or box.position_y<y-.75 or box.position_x+box.width>x+w+.75 or box.position_y+box.height>y+h+.75:errors.append(getattr(box,'text',box.element_tag)[:80])
        for child in box.children if hasattr(box,'children') else []:inspect(child,bounds)
    for page in document.pages:inspect(page._page_box)
    assert not errors,(name,errors)
    document.write_pdf(ASSETS/f'{name}.pdf',pdf_tags=True,attachments=[Attachment(filename=str(ASSETS/'saqr-source-evidence-v3.1-r2.zip'),name='saqr-source-evidence-v3.1-r2.zip',description='Exact source and retained evidence; extract the full submission package for linked PDF evidence')])
    record[name]={'pages':expected,'bounds':'all text and image boxes inside page body','tagged':True,'engine':'WeasyPrint 66.0'}
(HERE/'RENDER.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))

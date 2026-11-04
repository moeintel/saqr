"""Render the settled page allocation with bounds checks and embedded evidence."""
from pathlib import Path
import hashlib,json,re
from weasyprint import CSS
from lxml import html
from weasyprint import HTML,Attachment

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r3'
record={}
for name,expected in [('proposal',13),('assignment',17)]:
    pages=(HERE/f'{name}-pages.html').read_text()
    assert pages.count('class="sheet')==expected
    # PDF engines do not reproduce the cover's embedded fonts/alpha-mask identically.
    # Overlay its high-resolution, exact browser-rendered artwork; retain the source SVG text layer.
    pages=pages.replace('</section>',f'<img class="cover-render" src="cover-{name}.png" alt="Exact approved Saqr illustrated cover"></section>',1)
    # WeasyPrint 66 cannot tag HTML table elements laid out as editorial block
    # ledgers/grids. Preserve their cells/roles as block elements for export;
    # retain the semantic HTML tables in both screen readers and source bundles.
    tree=html.fromstring('<main>'+pages+'</main>')
    for table in tree.xpath('.//table[ancestor::*[contains(concat(" ",normalize-space(@class)," ")," ledger ") or contains(concat(" ",normalize-space(@class)," ")," market-comparison ")]]'):
        for node in [table,*table.iterdescendants()]:
            if node.tag not in {'table','thead','tbody','tr','td','th'}:continue
            tag=node.tag;node.tag='saqr-'+tag;node.set('data-source-tag',tag)
            node.set('role',{'table':'table','thead':'rowgroup','tbody':'rowgroup','tr':'row','td':'cell','th':'columnheader'}[tag])
    pages=''.join(html.tostring(node,encoding='unicode') for node in tree)
    css=(ASSETS/'publication.css').read_text()
    css=re.sub(r'(?<![\w-])(table|thead|tbody|tr|td|th)(?![\w-])',lambda m:':is('+m[0]+',saqr-'+m[0]+')',css)
    # Resolve logical spacing explicitly and give grid columns their assigned
    # width: the PDF engine otherwise subtracts the right-column inset twice.
    for logical,first,second in [('padding-block','padding-top','padding-bottom'),('margin-block','margin-top','margin-bottom'),('padding-inline','padding-left','padding-right')]:
        css=re.sub(logical+r':([^;}]+)',lambda m:first+':'+m[1]+';'+second+':'+m[1],css)
    css+='\n.dual>.column{width:100%;box-sizing:border-box}.parallelism .table-wrap{margin-top:9px;margin-bottom:10px}.parallelism :is(tbody,saqr-tbody) :is(tr,saqr-tr){padding-top:4px;padding-bottom:4px}\n'
    text=f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{css}</style><title>Saqr {name}</title><body data-document="{name}"><main class="sheets">{pages}</main></body></html>'
    (ASSETS/f'{name}-print.html').write_text(text)
    document=HTML(string=text,base_url=str(ASSETS)+'/').render()
    assert len(document.pages)==expected,(name,len(document.pages),expected)
    errors=[]
    def inspect(box,bounds=None):
        if box.element is not None and 'page-body' in box.element.get('class','').split():bounds=(box.position_x,box.position_y,box.width,box.height)
        if bounds and (getattr(box,'text','') or box.element_tag=='img'):
            x,y,w,h=bounds
            if box.position_x<x-.75 or box.position_y<y-.75 or box.position_x+box.width>x+w+.75 or box.position_y+box.height>y+h+.75:errors.append({'text':getattr(box,'text',box.element_tag)[:80],'bottom_over_px':round(box.position_y+box.height-y-h,2),'source':box.element.get('data-source-block') if box.element is not None else None})
        for child in box.children if hasattr(box,'children') else []:inspect(child,bounds)
    for page_index,page in enumerate(document.pages,1):
        before=len(errors);inspect(page._page_box)
        for error in errors[before:]:error['page']=page_index
    assert not errors,(name,errors)
    document.write_pdf(ASSETS/f'{name}.pdf',pdf_tags=True,attachments=[Attachment(filename=str(ASSETS/'saqr-source-evidence-v3.1-r3.zip'),name='saqr-source-evidence-v3.1-r3.zip',description='Exact source and retained evidence; extract the full submission package for linked PDF evidence')])
    record[name]={'pages':expected,'bounds':'all text and image boxes inside page body','tagged':True,'engine':'WeasyPrint 66.0'}
(HERE/'RENDER.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))

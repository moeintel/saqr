"""Export the approved v2.6 source without revising any proposal or old PDF.

--html creates the editable preview first. --pdf uses that same semantic HTML.
No network resource is fetched and no running application is changed.
"""
from __future__ import annotations

import argparse
import hashlib
import html as escape_html
import json
import re
from pathlib import Path
from urllib.parse import urljoin

from lxml import html

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SOURCE = ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md'
PROJECTION = ROOT/'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.json'
EXPORT = ROOT/'docs/exports/reference-v2.6/saqr-ai-in-production-master-v2.6-2026-10-23.pdf'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
e = lambda value: escape_html.escape(str(value), quote=True)


def fragments():
    data = json.loads(PROJECTION.read_text())
    lock = json.loads((ROOT/'docs/governance/reference-v2.6/SOURCE_LOCK.json').read_text())
    assert digest(SOURCE) == data['sourceHash'] == lock['canonicalSha256']
    assert digest(PROJECTION) == lock['readerProjection']['sha256']
    assert len(data['sections']) == 13 and len(data['technicalNotes']) == 6
    cover = []
    for block in SOURCE.read_text().split('## 1. Product overview and scope')[0].strip().split('\n\n'):
        if block.startswith('# '):
            cover.append('<h1>'+e(block[2:])+'</h1>')
        else:
            text = re.sub(r'\*\*(.*?)\*\*', lambda m:'<strong>'+e(m[1])+'</strong>', block)
            # The cover has no source markup apart from bold emphasis.
            cover.append('<p>'+text+'</p>')
    parts = ['<header class="cover">'+''.join(cover)+'</header>']
    for section in data['sections']:
        parts.append(f'<section id="section-{section["number"]}"><h2>{section["number"]}. {e(section["title"])}</h2>{section["html"]}</section>')
    parts.append('<section id="technical-notes"><h2>Technical notes</h2>'+data['technicalNotesHtml']+'</section>')
    parts.append('<section id="references"><h2>References</h2>'+data['referencesHtml']+'</section>')
    return data, ''.join(parts)


CSS = '''
:root{--cream:#f3f0e8;--ivory:#fbf9f4;--navy:#173b57;--burgundy:#742d3e;--ink:#2b2d2f;--muted:#6d6b67;--rule:#d6d8d5}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font:14px/1.52 Arial,Helvetica,sans-serif}
.export-bar{padding:14px 24px;border-bottom:1px solid var(--rule);background:var(--ivory);color:var(--muted);display:flex;gap:22px;align-items:center;flex-wrap:wrap}
.export-bar strong{color:var(--navy)}a{color:var(--burgundy);text-decoration:underline;text-underline-offset:2px}
article{max-width:794px;padding:56px 54px;margin:24px auto 50px;background:var(--ivory);border:1px solid var(--rule)}
.cover{padding:0 0 18px;margin:0 0 28px;border-bottom:2px solid var(--burgundy)}h1{font-size:34px;line-height:1.12;letter-spacing:-1px;margin:0 0 20px;color:var(--navy)}
h2{font-size:22px;line-height:1.22;margin:30px 0 14px;padding-top:16px;border-top:1px solid var(--rule);color:var(--navy);break-after:avoid}
h3{font-size:16px;line-height:1.3;margin:22px 0 10px;color:var(--navy);break-after:avoid}p{margin:0 0 11px;orphans:3;widows:3}
ul,ol{padding-left:20px;margin:8px 0 14px}li{margin:0 0 7px}table{width:100%;border-collapse:collapse;margin:14px 0 20px;font-size:12px;line-height:1.45;table-layout:fixed}
th,td{vertical-align:top;text-align:left;padding:8px 7px;border-bottom:1px solid var(--rule);overflow-wrap:anywhere}th{color:var(--navy);background:var(--cream)}
pre{font:11px/1.6 Menlo,Consolas,monospace;padding:14px;background:var(--cream);white-space:pre-wrap}code{font:0.88em Menlo,Consolas,monospace}thead{display:table-header-group}tr{break-inside:avoid}
@page{size:A4;margin:18mm 15mm 16mm} @media print{.export-bar{display:none}body{background:var(--ivory)}article{width:auto;margin:0;padding:0;border:0}h2{break-after:avoid}}
'''


def preview():
    data, body = fragments()
    link = ('<a href="../../exports/reference-v2.6/'+EXPORT.name+'">Open matching PDF</a>'
            if EXPORT.exists() else '<span>PDF synchronization in progress</span>')
    page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · AI in Production · Master v2.6</title><style>{CSS}</style><body><nav class="export-bar"><strong>AI in Production · intended main submission</strong>{link}<a href="http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation">Current AI Project reader</a><a href="verification.json">Source/PDF verification</a></nav><article data-source-sha256="{data['sourceHash']}">{body}</article></body></html>'''
    (OUT/'index.html').write_text(page)
    (OUT/'proposal-content.html').write_text(body)
    (OUT/'SOURCE.json').write_text(json.dumps({'canonical':str(SOURCE.relative_to(ROOT)),
        'canonical_sha256':digest(SOURCE),'projection':str(PROJECTION.relative_to(ROOT)),
        'projection_sha256':digest(PROJECTION),'sections':13,'technical_notes':6,
        'references':True,'wording_changes':0,'previous_exports_replaced':False},indent=2)+'\n')


def export_pdf():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, LongTable, TableStyle, XPreformatted

    data, body = fragments()
    assert (OUT/'proposal-content.html').read_text() == body, 'Inspect the current editable preview before exporting.'
    EXPORT.parent.mkdir(parents=True,exist_ok=True)
    assert not EXPORT.exists(), 'Never overwrite a prior PDF. Inspect or create an explicitly versioned successor.'
    fontdir=Path('/System/Library/Fonts/Supplemental')
    for name, filename in [('Saqr','Arial.ttf'),('SaqrBold','Arial Bold.ttf'),('SaqrItalic','Arial Italic.ttf'),('SaqrBoldItalic','Arial Bold Italic.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(fontdir/filename)))
    pdfmetrics.registerFontFamily('Saqr',normal='Saqr',bold='SaqrBold',italic='SaqrItalic',boldItalic='SaqrBoldItalic')
    pdfmetrics.registerFont(TTFont('SaqrMono','/System/Library/Fonts/Menlo.ttc',subfontIndex=0))
    navy=colors.HexColor('#173b57'); ink=colors.HexColor('#2b2d2f'); rule=colors.HexColor('#d6d8d5')
    burgundy=colors.HexColor('#742d3e'); cream=colors.HexColor('#f3f0e8'); ivory=colors.HexColor('#fbf9f4')
    base=ParagraphStyle('Body',fontName='Saqr',fontSize=10.2,leading=14.6,textColor=ink,alignment=TA_LEFT,spaceAfter=8.2,allowWidows=0,allowOrphans=0)
    styles={
        'p':base,
        'h1':ParagraphStyle('Title',parent=base,fontName='SaqrBold',fontSize=27,leading=32,textColor=navy,spaceAfter=18,keepWithNext=True),
        'h2':ParagraphStyle('Heading2',parent=base,fontName='SaqrBold',fontSize=16.2,leading=20.3,textColor=navy,spaceBefore=17,spaceAfter=10,keepWithNext=True),
        'h3':ParagraphStyle('Heading3',parent=base,fontName='SaqrBold',fontSize=12,leading=16,textColor=navy,spaceBefore=12,spaceAfter=7,keepWithNext=True),
        'cell':ParagraphStyle('Cell',parent=base,fontSize=8.7,leading=12,spaceAfter=0,splitLongWords=True),
        'th':ParagraphStyle('TableHead',parent=base,fontName='SaqrBold',fontSize=8.7,leading=12,textColor=navy,spaceAfter=0),
        'li':ParagraphStyle('List',parent=base,leftIndent=11,firstLineIndent=0,bulletIndent=0,spaceAfter=5.2),
        'pre':ParagraphStyle('Code',parent=base,fontName='SaqrMono',fontSize=7.5,leading=12,backColor=cream,borderPadding=10,spaceBefore=6,spaceAfter=12),
    }
    expected=[]; all_links=[]; heading_counter=0
    def text(node):return re.sub(r'\s+',' ',node.text_content()).strip()
    def inline(node):
        value=e(node.text or '')
        for child in node:
            tag=child.tag.lower()
            content=inline(child)
            if tag in {'strong','b'}:value+='<b>'+content+'</b>'
            elif tag in {'em','i'}:value+='<i>'+content+'</i>'
            elif tag=='code':value+='<font name="SaqrMono">'+content+'</font>'
            elif tag=='br':value+='<br/>'
            elif tag=='a':
                original=child.get('href',''); href=urljoin('http://127.0.0.1:4310/' if original.startswith('/src/') else data['referenceBaseURL'],original)
                all_links.append({'original':original,'pdf_uri':href})
                value+='<a href="'+e(href)+'" color="#742d3e">'+content+'</a>'
            else:value+=content
            value+=e(child.tail or '')
        return value
    class MarkedParagraph(Paragraph):
        def __init__(self,*args,outline=None,**kwargs):self.outline=outline;super().__init__(*args,**kwargs)
    class Document(BaseDocTemplate):
        def afterFlowable(self,flowable):
            if getattr(flowable,'outline',None):
                key,title,level=flowable.outline
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(title,key,level=level,closed=False)
    width,height=A4; margin=15*mm; content_width=width-2*margin
    def paint(canvas,doc):
        canvas.saveState();canvas.setFillColor(ivory);canvas.rect(0,0,width,height,fill=1,stroke=0)
        canvas.setFont('Saqr',7.3);canvas.setFillColor(navy)
        canvas.drawString(margin,height-11*mm,'SAQR  /  MASTER v2.6  /  AI IN PRODUCTION')
        canvas.setStrokeColor(rule);canvas.setLineWidth(.45);canvas.line(margin,height-13.5*mm,width-margin,height-13.5*mm)
        canvas.setFillColor(colors.HexColor('#6d6b67'));canvas.setFont('Saqr',7)
        canvas.drawString(margin,9.2*mm,'23 October 2026 · Product reference approved; faculty acceptance remains unconfirmed')
        canvas.drawRightString(width-margin,9.2*mm,str(doc.page));canvas.restoreState()
    doc=Document(str(EXPORT),pagesize=A4,title='Saqr · AI in Production · Master Proposal v2.6',
        author='Mohammad Abu Jafar, CPA, CFE',subject='Exact approved Master v2.6; thirteen sections, six technical notes and references',
        leftMargin=margin,rightMargin=margin,topMargin=18*mm,bottomMargin=16*mm)
    frame=Frame(margin,16*mm,content_width,height-34*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0,id='body')
    doc.addPageTemplates(PageTemplate(id='A4',frames=[frame],onPage=paint))
    def convert(node, in_table=False):
        nonlocal heading_counter
        tag=node.tag.lower()
        if tag in {'p','h1','h2','h3','h4'}:
            content=text(node)
            if content:expected.append({'kind':tag,'text':content})
            style=styles['cell'] if in_table else styles.get(tag,styles['h3'])
            outline=None
            if tag in {'h2','h3'} and not in_table:
                heading_counter+=1
                # Only technical notes become children; other subheads are top-level
                # to keep every PDF outline transition valid and inspectable.
                outline=(f'heading-{heading_counter}',content,0)
            return [MarkedParagraph(inline(node),style,outline=outline)]
        if tag in {'ul','ol'}:
            result=[]
            for index,li in enumerate(node.findall('li'),1):
                content=text(li);expected.append({'kind':'li','text':content})
                result.append(Paragraph(inline(li),styles['cell'] if in_table else styles['li'],bulletText=str(index)+'.' if tag=='ol' else '•'))
            return result+[Spacer(1,4)]
        if tag=='pre':
            expected.append({'kind':'pre','text':text(node)})
            return [XPreformatted(e(node.text_content()),styles['pre'])]
        if tag=='table':
            rows=[];headers=0
            for tr in node.xpath('./thead/tr|./tbody/tr|./tr'):
                cells=[]
                for cell in tr:
                    content=text(cell);expected.append({'kind':'table-cell','text':content})
                    cells.append(Paragraph(inline(cell),styles['th'] if cell.tag=='th' else styles['cell']))
                rows.append(cells)
                if tr.getparent().tag=='thead':headers+=1
            n=len(rows[0]);assert all(len(row)==n for row in rows)
            ratios=([.23,.77] if n==2 else [.20,.43,.37] if n==3 else [.17,.28,.275,.275] if n==4 else [1/n]*n)
            table=LongTable(rows,colWidths=[content_width*x for x in ratios],repeatRows=headers,splitByRow=1,splitInRow=0,hAlign='LEFT')
            commands=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.4,rule)]
            if headers:commands.append(('BACKGROUND',(0,0),(-1,headers-1),cream))
            table.setStyle(TableStyle(commands))
            return [Spacer(1,5),table,Spacer(1,11)]
        result=[]
        for child in node:result+=convert(child,in_table=in_table)
        return result
    tree=html.fragment_fromstring(body,create_parent='article')
    story=convert(tree)
    doc.build(story)
    (OUT/'expected-content.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2)+'\n')
    (OUT/'export-links.json').write_text(json.dumps(all_links,ensure_ascii=False,indent=2)+'\n')
    preview()
    print(json.dumps({'pdf':str(EXPORT.relative_to(ROOT)),'blocks':len(expected),'links':len(all_links),'source_sha256':digest(SOURCE)},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--html',action='store_true');parser.add_argument('--pdf',action='store_true');args=parser.parse_args()
    if args.html:preview()
    if args.pdf:export_pdf()

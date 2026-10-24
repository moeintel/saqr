"""Synchronize only the approved NLP preview/PDF; never exports Master/Production."""
from pathlib import Path
import argparse
import hashlib
import html
import json
import re
import shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GOV=ROOT/'docs/governance/implementation/applied-nlp-feedback-adoption-2026-10-24'
EXPORTS=['docs/exports/autonomous_sourcing_applied_nlp_proposal_mohammad_abujafar.pdf','web/src/ai-project/proposal-pdfs/harness-executive-control-nlp.pdf']
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
e=lambda x:html.escape(str(x),quote=True)


def source():
    d=json.loads((HERE/'proposal-draft.json').read_text())
    current=json.loads((ROOT/'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json').read_text())['proposal']['editorial']['nlpSubmission']
    assert d['sections']==current['sections']
    assert len(d['sections'])==5 and sum(len(s['paragraphs']) for s in d['sections'])==12
    return d


def papers(d):
    out=[]
    for page,sections in enumerate([d['sections'][:3],d['sections'][3:]],1):
        title='<header class="paper-title"><h1>'+e(d['title'])+'</h1><p>'+e(d['author'])+'</p><p>Professor: '+e(d['professor'])+'</p><p>Applied Natural Language Processing | Course Project Proposal</p></header>' if page==1 else ''
        body=''.join('<section><h2>'+str(i+1)+'. '+e(s['heading'])+'</h2>'+''.join('<p>'+e(p)+'</p>' for p in s['paragraphs'])+'</section>' for i,s in enumerate(sections,0 if page==1 else 3))
        out.append('<article class="paper" id="proposal'+('' if page==1 else '-2')+'"><div class="paper-content">'+title+body+'</div><span class="number">'+str(page)+'</span></article>')
    return ''.join(out)


def preview():
    d=source();old=(GOV/'before/docs/reviews/2026-10-24-applied-nlp-feedback/index.html').read_text()
    css=old.split('<style>',1)[1].split('</style>',1)[0]
    protocol=json.loads((ROOT/'evaluations/nlp/protocol.json').read_text())
    rows=''.join('<tr><td>'+e(x['question'])+'</td><td>'+e(x['metric'])+'</td><td>'+e(x['gate'])+'</td></tr>' for x in protocol['questions'])
    findings=json.loads((HERE/'audit.json').read_text())['findings']
    audit=''.join('<li><strong>'+e(x['id']+' · '+x['issue'])+'</strong> — '+e(x['finding'])+'</li>' for x in findings)
    words=sum(len(p.split()) for s in d['sections'] for p in s['paragraphs'])
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Adopted Applied NLP revision</title><style>{css}</style><div class="shell"><header class="masthead"><div><div class="meta">SAQR · APPLIED NLP · 24 OCTOBER 2026</div><h1>Applied NLP feedback revision</h1></div><div class="meta">14.40 / 15 · 96.00%<br>Working revision adopted</div></header>
<section class="summary"><h2>Adopted wording and offline study tools</h2><p>The proposal now names the configured <strong>IFM/K2-Horizon-375B-A23B</strong>, retains the existing four-way retrieval comparison and defines three task measures. TinyBERT is already the local reranker. The exact served K2 revision remains unverified.</p><p>Historical files and an independent reviewer were deferred by Moe. Engineering checks use synthetic inputs; there is no independent quality result, new inference or runtime activation.</p><div class="audit-meta"><a href="#proposal">Two-page proposal</a><a href="#protocol">Study protocol</a><a href="#audit">Original audit</a><a href="../../../docs/exports/autonomous_sourcing_applied_nlp_proposal_mohammad_abujafar.pdf">Matching PDF</a></div><p class="check">{words} body words · 12 paragraphs · five required headings · Master, Production and saved course choices preserved</p></section>
{papers(d)}
<section class="summary" id="protocol"><h2>Frozen comparisons and acceptance gates</h2><table><thead><tr><th>Question</th><th>Measure</th><th>Gate</th></tr></thead><tbody>{rows}</tbody></table><p>The offline condition adapter uses identical documents/schema/budgets and anonymous independent one-to-one matches. Missing direct-arm citations do not reduce semantic F1. Empty-gold assertions, failures and unsupported grounded citations block acceptance. Native product checks remain intact.</p><p><a href="study-protocol-draft.json">Complete adopted protocol</a> · <a href="../../../evaluations/nlp/README.md">Executable tool guide</a> · <a href="../../../docs/assessments/applied_nlp/data-card-and-annotation.md">Data and annotation guide</a></p></section>
<section class="summary" id="audit"><h2>Original audit · historical findings</h2><p>The findings below describe the pre-adoption review. The software gap is addressed by the offline tools; actual data, independent review and served revision remain pending.</p><ol>{audit}</ol></section>
<section class="summary" id="sync"><h2>Approved synchronization</h2><p>Moe’s “fix all” instruction covers the NLP reader/catalogue text, assessment guides, protocol, offline evaluator, tests and two NLP PDFs. Exact predecessors remain in the adoption governance folder. This does not identify the exact graded submission, establish faculty acceptance, promote retrieval or authorize real model calls.</p></section><footer>Editable source · approved two-page A4 design · current verification in adoption governance · no live inference or private data</footer></div></html>'''
    (HERE/'index.html').write_text(page)
    (HERE/'proposal-content.html').write_text(papers(d))


def pdf():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER,TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate,Paragraph,PageBreak
    from pypdf import PdfReader
    import pypdfium2
    d=source();assert (HERE/'proposal-content.html').read_text()==papers(d),'Inspect current editable preview first'
    scope=json.loads((GOV/'SCOPE.json').read_text())
    for path in EXPORTS:
        old=GOV/'before'/path
        assert hashfile(old)==scope['files'][path]['before'],'Preserve exact previous PDF'
    fonts=Path('/System/Library/Fonts/Supplemental')
    for name,filename in [('NLP','Times New Roman.ttf'),('NLPBold','Times New Roman Bold.ttf'),('NLPItalic','Times New Roman Italic.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(fonts/filename)))
    navy=colors.HexColor('#173b57');ink=colors.HexColor('#2b2d2f')
    body=ParagraphStyle('Body',fontName='NLP',fontSize=11,leading=13.2,textColor=ink,alignment=TA_JUSTIFY,spaceAfter=7,allowWidows=0,allowOrphans=0)
    h=ParagraphStyle('Heading',parent=body,fontName='NLPBold',fontSize=12,leading=14.4,textColor=navy,alignment=0,spaceBefore=12,spaceAfter=6,keepWithNext=True)
    title=ParagraphStyle('Title',parent=body,fontName='NLPBold',fontSize=17,leading=19.04,alignment=TA_CENTER,textColor=navy,spaceAfter=8)
    meta=ParagraphStyle('Meta',parent=body,fontSize=10,leading=12,alignment=TA_CENTER,spaceAfter=5)
    story=[Paragraph(e(d['title']),title),Paragraph(e(d['author']),meta),Paragraph('Professor: '+e(d['professor']),meta),Paragraph('Applied Natural Language Processing | Course Project Proposal',meta)]
    for i,section in enumerate(d['sections'],1):
        if i==4:story.append(PageBreak())
        story.append(Paragraph(str(i)+'. '+e(section['heading']),h))
        story.extend(Paragraph(e(p),body) for p in section['paragraphs'])
    out=GOV/'nlp-current.pdf'
    positions=[]
    class Recorded(Paragraph):pass
    def page(canvas,doc):
        canvas.saveState();canvas.setFillColor(colors.HexColor('#fbf9f4'));canvas.rect(0,0,*A4,fill=1,stroke=0)
        canvas.setFillColor(colors.HexColor('#6d6b67'));canvas.setFont('NLP',8);canvas.drawCentredString(A4[0]/2,6*mm,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=16*mm,bottomMargin=14*mm,title=d['title']+' · Applied NLP',author=d['author'])
    doc.build(story,onFirstPage=page,onLaterPages=page)
    reader=PdfReader(out);assert len(reader.pages)==2
    normalize=lambda text:re.sub(r'\s+',' ',text).strip()
    text=normalize(' '.join(p.extract_text() for p in reader.pages))
    assert all(normalize(p) in text for s in d['sections'] for p in s['paragraphs'])
    assert all(normalize(str(i)+'. '+s['heading']) in text for i,s in enumerate(d['sections'],1))
    assert all(abs(float(p.mediabox.width)-A4[0])<.01 and abs(float(p.mediabox.height)-A4[1])<.01 for p in reader.pages)
    assert '4. Evaluation' in reader.pages[1].extract_text() and '4. Evaluation' not in reader.pages[0].extract_text()
    font_names=set();embedded=True
    for p in reader.pages:
        for value in p['/Resources']['/Font'].values():
            font=value.get_object();font_names.add(str(font.get('/BaseFont')))
            if '/FontDescriptor' in font:
                desc=font['/FontDescriptor'];embedded &= any(k in desc for k in ['/FontFile','/FontFile2','/FontFile3'])
    assert embedded
    for path in EXPORTS:shutil.copyfile(out,ROOT/path)
    pdfdoc=pypdfium2.PdfDocument(out)
    for i,p in enumerate(pdfdoc):p.render(scale=1.4).to_pil().save(HERE/f'pdf-current-page-{i+1}.png')
    check={'pages':2,'a4':True,'body_paragraphs_verified':12,'headings_verified':5,'section_4_starts_page_2':True,'fonts':sorted(font_names),'embedded_font_descriptors':embedded,'matching_copies':True,'sha256':hashfile(out),'source_sha256':hashfile(HERE/'proposal-draft.json'),'model_calls':0,'master_production_exports_regenerated':False}
    (GOV/'PDF_VERIFICATION.json').write_text(json.dumps(check,indent=2)+'\n')
    out.unlink()
    print(json.dumps(check))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['preview','pdf']);a=p.parse_args();preview() if a.action=='preview' else pdf()

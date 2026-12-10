"""Dry layout by default. Export only after approval of exact report/design hashes."""
from pathlib import Path
from html import escape
from io import BytesIO
import argparse, hashlib, json, math, re, unicodedata, xml.etree.ElementTree as ET
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle, Preformatted, Flowable

HERE=Path(__file__).resolve().parent
W,H=A4
MARGIN=18*72/25.4
WIDTH=W-2*MARGIN
TOP=H-17*72/25.4-25
BOTTOM=54
NAVY=HexColor('#173b57');BURGUNDY=HexColor('#742d3e')
CREAM=HexColor('#f3f0e8');IVORY=HexColor('#fbf9f4')
TEXT=HexColor('#2b2d2f');MUTED=HexColor('#6d6b67');RULE=HexColor('#d6d8d5')
fonts=HERE/'fonts'
pdfmetrics.registerFont(TTFont('Inter',str(fonts/'Inter-Regular.ttf')))
pdfmetrics.registerFont(TTFont('InterBold',str(fonts/'Inter-SemiBold.ttf')))
pdfmetrics.registerFontFamily('Inter',normal='Inter',bold='InterBold',italic='Inter',boldItalic='InterBold')
styles={
    'p':ParagraphStyle('body',fontName='Inter',fontSize=10.6,leading=15.158,textColor=TEXT),
    'h2':ParagraphStyle('section',fontName='InterBold',fontSize=17,leading=20.4,textColor=NAVY),
    'h3':ParagraphStyle('subsection',fontName='InterBold',fontSize=11,leading=13.2,textColor=NAVY),
    'title':ParagraphStyle('title',fontName='InterBold',fontSize=40,leading=48,textColor=NAVY),
    'subtitle':ParagraphStyle('subtitle',fontName='InterBold',fontSize=19,leading=22.8,textColor=NAVY),
    'identity':ParagraphStyle('identity',fontName='Inter',fontSize=10,leading=16,textColor=MUTED),
    'cell':ParagraphStyle('cell',fontName='Inter',fontSize=9.4,leading=12.69,textColor=TEXT),
    'th':ParagraphStyle('th',fontName='InterBold',fontSize=9.4,leading=12.69,textColor=NAVY),
    'stage':ParagraphStyle('stage',fontName='InterBold',fontSize=11,leading=13.2,textColor=NAVY),
    'code':ParagraphStyle('code',fontName='Courier',fontSize=8.4,leading=12.6,textColor=TEXT),
}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def plain(text):return escape(text).replace('\n','<br/>')
class Identity(Flowable):
    def __init__(self,text):
        Flowable.__init__(self);self.para=Paragraph(plain(text),styles['identity'])
    def wrap(self,width,height):
        self.width=width;_,self.body_height=self.para.wrap(width,height);self.height=self.body_height+18.5
        return self.width,self.height
    def draw(self):
        self.para.drawOn(self.canv,0,18.5);self.canv.setStrokeColor(BURGUNDY);self.canv.setLineWidth(1.5);self.canv.line(0,0,self.width,0)
class Stages(Flowable):
    def __init__(self,rows):
        Flowable.__init__(self);self.items=[];self.width=WIDTH
        stage_width=WIDTH-18*72/25.4
        for number,title,body in rows:
            head=Paragraph('<font color="#742d3e">'+number+'</font>  '+plain(title),styles['stage'])
            para=Paragraph(plain(body),styles['cell'])
            _,a=head.wrap(stage_width-18,1000);_,b=para.wrap(stage_width-18,1000)
            self.items.append((head,para,a,b,a+b+14))
        self.stage_width=stage_width;self.height=sum(row[4] for row in self.items)+11.25*(len(rows)-1)
    def wrap(self,*args):return self.width,self.height
    def draw(self):
        c=self.canv;y=self.height;x=(WIDTH-self.stage_width)/2
        for i,(head,body,a,b,height) in enumerate(self.items):
            y-=height;c.setFillColor(CREAM);c.setStrokeColor(RULE);c.setLineWidth(.6);c.rect(x,y,self.stage_width,height,fill=1,stroke=1)
            head.drawOn(c,x+9,y+height-7-a);body.drawOn(c,x+9,y+7)
            if i<len(self.items)-1:
                c.setStrokeColor(BURGUNDY);c.setLineWidth(.7);mid=WIDTH/2;c.line(mid,y-1,mid,y-9);c.line(mid,y-9,mid-2,y-6);c.line(mid,y-9,mid+2,y-6);y-=11.25
def layout(data):
    plans=[]
    for page in data['pages']:
        flow=[];previous=0
        for kind,body in page['blocks']:
            before={'title':14.17,'h3':11.34,'table':8.5,'flow':11.34,'code':8.5}.get(kind,0)
            gap=max(previous,before)
            if gap:flow.append((None,gap))
            if kind=='table':
                cells=[[Paragraph(plain(x),styles['th']) for x in body['head']]]+[[Paragraph(plain(x),styles['cell']) for x in row] for row in body['rows']]
                obj=Table(cells,colWidths=[WIDTH*.31,WIDTH*.69],hAlign='LEFT')
                obj.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5.25),('BOTTOMPADDING',(0,0),(-1,-1),5.25),('BACKGROUND',(0,0),(-1,0),CREAM),('LINEABOVE',(0,0),(-1,0),.6,RULE),('LINEBELOW',(0,0),(-1,-1),.5,RULE)]))
                previous=11.34
            elif kind=='flow':obj=Stages(body);previous=11.34
            elif kind=='identity':obj=Identity(body);previous=17.01
            elif kind=='code':obj=Preformatted(body,styles['code']);previous=8.25
            else:
                obj=Paragraph(plain(body),styles[kind]);previous={'title':5.67,'subtitle':17.01,'identity':25,'h2':14.17,'h3':5.67}.get(kind,8.25)
            _,height=obj.wrap(WIDTH,TOP-BOTTOM);flow.append((obj,height))
        used=sum(height for _,height in flow)
        assert used<=TOP-BOTTOM,(page['number'],used,TOP-BOTTOM)
        plans.append((page,flow,used))
    assert len(plans)==8
    return plans
def normal(text):return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',text)).strip()
def expected_text(block):
    kind,body=block
    if kind=='table':return [' '.join(body['head'])]+[' '.join(row) for row in body['rows']]
    if kind=='flow':return [' '.join(row) for row in body]
    return [body]
def architecture_drawing():
    from svglib.svglib import svg2rlg
    original=(HERE/'architecture.svg').read_text()
    svg=re.sub(r'font-family:system-ui[^}]*?(?=})','font-family:Inter',original)
    svg=re.sub(r'font-family:ui-monospace[^;}]*','font-family:Courier',svg)
    # svglib omits SVG marker-end heads. Expand this figure's original marker
    # into equivalent vector paths before conversion, preserving source bytes.
    tree=ET.fromstring(original);ns={'s':'http://www.w3.org/2000/svg'}
    marker=tree.find('s:defs/s:marker',ns);assert marker is not None
    arrow=marker.find('s:path',ns);assert arrow is not None
    def points(d):
        # The preserved figure uses only absolute straight M/L/H/V segments.
        assert re.fullmatch(r'[MLHV0-9.,\s-]+',d),('Unsupported marker/line geometry',d)
        result=[]
        for command,values in re.findall(r'([MLHV])([^MLHV]+)',d):
            values=[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',values)]
            if command in ('M','L'):
                assert len(values)==2;point=tuple(values)
            else:
                assert result and len(values)==1
                point=(values[0],result[-1][1]) if command=='H' else (result[-1][0],values[0])
            result.append(point)
        assert len(result)>=2
        return result
    stroke=float(re.search(r'\.line\{[^}]*stroke-width:([\d.]+)',original)[1])
    view=[float(x) for x in marker.get('viewBox').split()]
    units=stroke if marker.get('markerUnits','strokeWidth')=='strokeWidth' else 1
    scale=min(float(marker.get('markerWidth'))/view[2],float(marker.get('markerHeight'))/view[3])*units
    reference=(float(marker.get('refX')),float(marker.get('refY')));heads=[]
    for path in tree.findall('s:path',ns):
        if path.get('class')!='line':continue
        line=points(path.get('d'));a,b=line[-2:];length=math.hypot(b[0]-a[0],b[1]-a[1]);assert length>0
        ux,uy=(b[0]-a[0])/length,(b[1]-a[1])/length
        mapped=[]
        for x,y in points(arrow.get('d')):
            dx,dy=(x-reference[0])*scale,(y-reference[1])*scale
            mapped.append((b[0]+dx*ux-dy*uy,b[1]+dx*uy+dy*ux))
        d=' '.join(('M' if i==0 else 'L')+f'{x:g} {y:g}' for i,(x,y) in enumerate(mapped))
        heads.append(f'<path d="{d}" fill="none" stroke="{arrow.get("stroke")}" stroke-width="{float(arrow.get("stroke-width"))*scale:g}"/>')
    assert heads
    svg=svg.replace('marker-end:url(#arrow)','').replace('</svg>',''.join(heads)+'</svg>')
    drawing=svg2rlg(BytesIO(svg.encode()));assert drawing is not None
    expected=[''.join(node.itertext()).strip() for node in ET.fromstring(original).iter() if node.tag.rsplit('}',1)[-1]=='text']
    strings=[];text_shapes=[]
    def visit(node):
        if hasattr(node,'text'):strings.append(str(node.text));text_shapes.append(node)
        for child in getattr(node,'contents',[]):visit(child)
    visit(drawing);actual=normal(' '.join(strings))
    source_text=[node for node in ET.fromstring(original).iter() if node.tag.rsplit('}',1)[-1]=='text']
    assert len(source_text)==len(text_shapes)
    for source,shape in zip(source_text,text_shapes,strict=True):
        assert normal(''.join(source.itertext()))==normal(shape.text)
        shape.fontName='Courier' if source.get('class')=='meta' else ('InterBold' if int(source.get('font-weight','400'))>=600 else 'Inter')
    for text in expected:
        if text:assert normal(text) in actual,('SVG text omitted by renderer',text)
    x0,y0,x1,y1=drawing.getBounds();assert x0>=-.5 and y0>=-.5 and x1<=drawing.width+.5 and y1<=drawing.height+.5,('Drawing outside authored bounds',(x0,y0,x1,y1))
    return drawing,[text for text in expected if text],len(heads)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--approval',type=Path);ap.add_argument('--output',type=Path,default=HERE/'exports');args=ap.parse_args()
    data=json.loads((HERE/'report.json').read_text());plans=layout(data);drawing,figure_text,arrowheads=architecture_drawing()
    identity={'report_json_sha256':sha(HERE/'report.json'),'report_css_sha256':sha(HERE/'report.css'),'architecture_svg_sha256':sha(HERE/'architecture.svg')}
    dry={'state':'Dry layout passed; no PDF generated','identity':identity,'paper':'A4','main_pages':8,'as_built_source_text_blocks_checked':len(figure_text),'as_built_arrowheads_preserved':arrowheads,'pages':[{'number':page['number'],'used_height_pt':round(used,2),'available_height_pt':round(TOP-BOTTOM,2),'free_height_pt':round(TOP-BOTTOM-used,2)} for page,_,used in plans]}
    if not args.approval:print(json.dumps(dry,indent=2));return
    approval=json.loads(args.approval.read_text());assert approval['design_approved'] and approval['pdf_export_authorized'];assert all(approval[k]==v for k,v in identity.items()),'Approved design identity changed'
    ci=json.loads((HERE/'hosted-ci.json').read_text())
    assert ci['complete_success'] and ci['latest_pass']['source_commit']==data['source_commit'],'Final PDFs require the successful assessed hosted run'
    args.output.mkdir(parents=True,exist_ok=True)
    report=args.output/'Saqr_AI_In_Production_Final_Report_Mohammad_Abu_Jafar.pdf'
    figure=args.output/'Saqr_As_Built_Architecture.pdf'
    assert not report.exists() and not figure.exists(),'Preserve an already exported edition'
    from reportlab.pdfgen.canvas import Canvas
    c=Canvas(str(report),pagesize=A4,pageCompression=1);c.setTitle(data['title']);c.setAuthor(data['student']);c.setSubject('AI in Production final implementation; eight main A4 pages')
    for page,flow,used in plans:
        c.setFillColor(IVORY);c.rect(0,0,W,H,fill=1,stroke=0);c.setFillColor(MUTED);c.setFont('Inter',6.75)
        yhead=H-17*72/25.4;c.drawString(MARGIN,yhead,'SAQR · AI IN PRODUCTION');c.drawRightString(W-MARGIN,yhead,'FINAL IMPLEMENTATION · 10 DEC 2026');c.setStrokeColor(RULE);c.setLineWidth(.5);c.line(MARGIN,yhead-7,W-MARGIN,yhead-7)
        y=TOP
        for obj,height in flow:
            y-=height
            if obj is not None:obj.drawOn(c,MARGIN,y)
        c.setStrokeColor(RULE);c.line(MARGIN,35,W-MARGIN,35);c.setFillColor(MUTED);c.setFont('Inter',6);c.drawString(MARGIN,25,'Mohammad Abu Jafar · Prof. Manzoor Ahmed Khan');c.drawRightString(W-MARGIN,25,f"{page['number']} / 8");c.showPage()
    c.save()
    from reportlab.graphics import renderPDF
    c=Canvas(str(figure),pagesize=A4,pageCompression=1);c.setTitle('Saqr — As-built local deployment');c.setAuthor(data['student']);scale=min((W-48)/drawing.width,(H-48)/drawing.height);c.saveState();c.translate((W-drawing.width*scale)/2,(H-drawing.height*scale)/2);c.scale(scale,scale);renderPDF.draw(drawing,c,0,0);c.restoreState();c.save()
    from pypdf import PdfReader
    reader=PdfReader(report);assert len(reader.pages)==8
    for source,pdfpage in zip(data['pages'],reader.pages,strict=True):
        extracted=normal(pdfpage.extract_text())
        for block in source['blocks']:
            for expected in expected_text(block):assert normal(expected) in extracted,('Text omitted or reordered',source['number'],expected[:80])
        assert abs(float(pdfpage.mediabox.width)-W)<.01 and abs(float(pdfpage.mediabox.height)-H)<.01
    figure_reader=PdfReader(figure);assert len(figure_reader.pages)==1
    extracted_figure=normal(figure_reader.pages[0].extract_text())
    for text in figure_text:assert normal(text) in extracted_figure,('Figure PDF text omitted',text)
    receipt={'state':'Approved PDF export verified','source_commit':data['source_commit'],'approval_sha256':sha(args.approval),'identity':identity,'report':{'filename':report.name,'sha256':sha(report),'bytes':report.stat().st_size,'pages':8,'all_source_text_verified':True},'architecture':{'filename':figure.name,'sha256':sha(figure),'bytes':figure.stat().st_size,'pages':1,'all_source_text_verified':True},'paper':'A4','fonts':'Embedded existing licensed Inter; OFL preserved with editable sources','no_live_case_changes':True}
    (args.output/'PDF_EXPORT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()

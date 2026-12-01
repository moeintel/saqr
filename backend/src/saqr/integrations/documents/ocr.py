"""Finite local English OCR for image-only PDF pages. Never downloads or calls AI."""
import csv
import hashlib
import io
import math
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

MAX_OCR_PAGES=20
MAX_PAGE_PIXELS=12_000_000
MAX_DOCUMENT_PIXELS=80_000_000
OCR_SECONDS=60
DPI=250


def _hash(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        while block:=stream.read(1024*1024):digest.update(block)
    return digest.hexdigest()


def engine_identity(*,deadline=None):
    from .parser import UnsupportedDocument
    command=shutil.which('tesseract')
    if not command:raise UnsupportedDocument('Image-only PDF needs local Tesseract with English data; no OCR was attempted')
    def timeout():
        remaining=5 if deadline is None else min(5,deadline-monotonic())
        if remaining<=0:raise UnsupportedDocument('The local OCR deadline ended before installation verification')
        return remaining
    try:
        version=subprocess.run([command,'--version'],capture_output=True,timeout=timeout(),check=True).stdout.decode('utf-8').splitlines()[0]
        result=subprocess.run([command,'--list-langs'],capture_output=True,timeout=timeout(),check=True)
    except (subprocess.SubprocessError,IndexError,UnicodeError) as exc:
        raise UnsupportedDocument('The local OCR installation could not be verified') from exc
    listing=(result.stdout+result.stderr).decode('utf-8')
    match=re.search(r'List of available languages in "([^"]+)"',listing)
    if not match or 'eng' not in listing.splitlines():raise UnsupportedDocument('Local English OCR data is unavailable; no download was attempted')
    data=Path(match[1])/'eng.traineddata'
    if not data.is_file():raise UnsupportedDocument('Local English OCR data cannot be verified')
    return command,{'engine':version,'engine_sha256':_hash(Path(command).resolve()),'language':'eng','data_sha256':_hash(data)}


def image_resource(page):
    """Look for retained image resources without decompressing image bytes."""
    pending=[page.get('/Resources',{})];seen=set()
    while pending:
        resources=pending.pop()
        resources=resources.get_object() if hasattr(resources,'get_object') else resources
        objects=resources.get('/XObject',{})
        objects=objects.get_object() if hasattr(objects,'get_object') else objects
        for ref in objects.values():
            obj=ref.get_object()
            if id(obj) in seen:continue
            seen.add(id(obj))
            if len(seen)>256:
                from .parser import UnsupportedDocument
                raise UnsupportedDocument('PDF image-resource inspection exceeds its finite bound')
            if obj.get('/Subtype')=='/Image':return True
            if obj.get('/Subtype')=='/Form':pending.append(obj.get('/Resources',{}))
    return False


def read_page(path,index,budget):
    from .parser import UnsupportedDocument
    try:import pypdfium2 as pdfium
    except ImportError as exc:raise UnsupportedDocument('Install the document-ocr extra for local scanned-PDF reading') from exc
    if budget['pages']>=MAX_OCR_PAGES:raise UnsupportedDocument('PDF exceeds the twenty-page OCR bound; split it into complete reviewed documents')
    remaining=budget['deadline']-monotonic()
    if remaining<=0:raise UnsupportedDocument('The local OCR time limit ended; no partial extraction was accepted')
    if 'engine' not in budget:budget['command'],budget['engine']=engine_identity(deadline=budget['deadline'])
    with pdfium.PdfDocument(str(path)) as document:
        page=document[index];width,height=page.get_size();scale=DPI/72
        pixels=math.ceil(width*scale)*math.ceil(height*scale)
        if not math.isfinite(pixels) or pixels>MAX_PAGE_PIXELS or budget['pixels']+pixels>MAX_DOCUMENT_PIXELS:
            raise UnsupportedDocument('PDF exceeds the local OCR image budget; no page was silently skipped')
        bitmap=page.render(scale=scale)
        try:image=bitmap.to_pil().copy()
        finally:bitmap.close();page.close()
    budget['pages']+=1;budget['pixels']+=pixels
    if monotonic()>budget['deadline']:
        image.close()
        raise UnsupportedDocument('Local OCR rendering exceeded the original deadline; output was withheld')
    with TemporaryDirectory(prefix='saqr-local-ocr-') as folder:
        image_path=Path(folder)/'page.png';image.save(image_path);image.close()
        try:
            result=subprocess.run([budget['command'],str(image_path),'stdout','-l','eng','--psm','3','tsv'],
                stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=max(.1,budget['deadline']-monotonic()),check=True)
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as exc:
            raise UnsupportedDocument('Local OCR failed or timed out; no partial extraction was accepted') from exc
    if monotonic()>budget['deadline']:raise UnsupportedDocument('Local OCR output arrived after its deadline; output was withheld')
    if len(result.stdout)>2_000_000:raise UnsupportedDocument('OCR output exceeds its complete-page bound')
    parsed=list(csv.DictReader(io.StringIO(result.stdout.decode('utf-8')),delimiter='\t'))
    required={'level','block_num','par_num','line_num','left','top','width','height','conf','text'}
    if not parsed or not required<=parsed[0].keys():raise UnsupportedDocument('OCR returned an invalid complete-page record')
    groups={};image_width=image_height=None
    for item in parsed:
        if item['level']=='1':image_width=float(item['width']);image_height=float(item['height'])
        if item['level']!='5' or not item['text'].strip():continue
        x,y,w,h,confidence=(float(item[k]) for k in ['left','top','width','height','conf'])
        if not all(math.isfinite(v) for v in [x,y,w,h,confidence]) or min(x,y,w,h)<0:
            raise UnsupportedDocument('OCR returned invalid word positions')
        key=tuple(item[k] for k in ['block_num','par_num','line_num'])
        groups.setdefault(key,[]).append((x,y,w,h,item['text'],confidence))
    if not image_width or not image_height:raise UnsupportedDocument('OCR returned no page dimensions')
    rows=[]
    for words in groups.values():
        cells=[{'x':round(x*width/image_width,2),'y':round(height-y*height/image_height,2),'text':text,
                'confidence':confidence if confidence>=0 else None}
               for x,y,w,h,text,confidence in words]
        if any(x+w>image_width or y+h>image_height for x,y,w,h,_,_ in words):raise UnsupportedDocument('OCR word extends outside the original page')
        rows.append({'y':cells[0]['y'],'cells':cells,'text':' '.join(c['text'] for c in cells)})
    return {'page':index+1,'label':f'Page {index+1} · OCR draft','text':'\n'.join(r['text'] for r in rows),'rows':rows,
        'reading':{'method':'local_ocr','version':1,'render_dpi':DPI,
                   'renderer_version':__import__('importlib.metadata',fromlist=['version']).version('pypdfium2'),**budget['engine'],
                   'original_review_required':True,'empty_page':not bool(rows)}}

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
OCR_MODES=(3,6)
MAX_ALTERNATE_READINGS=1000
MAX_NORMALIZED_REGIONS=16
LARGE_WORD_PIXELS=120
NORMALIZED_REGION_HEIGHT=60
MAX_IMAGE_OBJECTS=256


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


def _image_geometry(page,width,height,raw,deadline):
    """Retain native rectangles, never infer product or clause ownership."""
    from .parser import UnsupportedDocument
    result={'advisory_only':True,'coordinates':'pdf_page_points',
            'product_ownership':'unverified','status':'ambiguous','reasons':[],
            'image_objects':[],'regions':[]}
    def check_time():
        if monotonic()>deadline:
            raise UnsupportedDocument('Local OCR geometry exceeded the original deadline; output was withheld')
    check_time()
    try:
        count=raw.FPDFPage_CountObjects(page)
        result['page_object_count']=count if type(count)is int and count>=0 else None
        if type(count)is not int or count<0:raise ValueError('Invalid object count')
        check_time()
        if count>MAX_IMAGE_OBJECTS:
            result['reasons'].append('object_bound');return result
        rotation=page.get_rotation();box=list(page.get_bbox())
        result.update(page_rotation=rotation if type(rotation)is int else None,
                      page_bounds=[v if math.isfinite(v) else None for v in box])
        if type(rotation)is not int or rotation not in {0,90,180,270}:
            result['reasons'].append('invalid_page_rotation')
        elif rotation!=0:result['reasons'].append('rotated_page')
        if (len(box)!=4 or not all(math.isfinite(v) for v in box)
                or any(abs(a-b)>.001 for a,b in zip(box,[0,0,width,height]))):
            result['reasons'].append('unsupported_page_bounds')
        objects=iter(page.get_objects(max_depth=1))
        for index in range(count):
            check_time();obj=next(objects)
            if obj.type==raw.FPDF_PAGEOBJ_FORM:
                result['reasons'].append('form_geometry_unresolved')
            if obj.type!=raw.FPDF_PAGEOBJ_IMAGE:continue
            bounds=list(obj.get_bounds());matrix=list(obj.get_matrix().get())
            image={'id':f'image_{index}','bounds':[v if math.isfinite(v) else None for v in bounds],
                   'matrix':[v if math.isfinite(v) else None for v in matrix]}
            result['image_objects'].append(image)
            if (len(bounds)!=4 or len(matrix)!=6 or not all(math.isfinite(v) for v in bounds+matrix)
                    or bounds[0]>=bounds[2] or bounds[1]>=bounds[3]):
                result['reasons'].append('invalid_image_geometry');continue
            if matrix[1]!=0 or matrix[2]!=0 or matrix[0]<=0 or matrix[3]<=0:
                result['reasons'].append('rotated_skewed_or_reflected_image')
            visible=[max(0,bounds[0]),max(0,bounds[1]),min(width,bounds[2]),min(height,bounds[3])]
            if visible[0]>=visible[2] or visible[1]>=visible[3]:
                result['reasons'].append('image_outside_page');continue
            image['visible_bounds']=visible
    except UnsupportedDocument:raise
    except Exception:
        result['reasons'].append('native_geometry_unavailable')
    check_time()
    def contains(a,b):
        return a[0]<=b[0] and a[1]<=b[1] and a[2]>=b[2] and a[3]>=b[3]
    images=[image for image in result['image_objects'] if 'visible_bounds'in image]
    leaves=[a for a in images if not any(a is not b and a['visible_bounds']!=b['visible_bounds']
            and contains(a['visible_bounds'],b['visible_bounds']) for b in images)]
    if len(leaves)<2:result['reasons'].append('fewer_than_two_separate_images')
    for index,a in enumerate(leaves):
        check_time()
        for b in leaves[index+1:]:
            x,y,z,t=a['visible_bounds'];u,v,w,q=b['visible_bounds']
            if min(z,w)>max(x,u) and min(t,q)>max(y,v):
                result['reasons'].append('overlapping_image_regions')
    result['reasons']=list(dict.fromkeys(result['reasons']))
    if not result['reasons']:
        result['status']='separate_image_regions'
        result['regions']=[{'image_id':image['id'],'bounds':image['visible_bounds'],'cell_refs':[]} for image in leaves]
    return result


def _geometry_cells(geometry,rows,deadline):
    """References mean physical containment only; every original cell remains."""
    from .parser import UnsupportedDocument
    unassigned=[]
    for row_index,row in enumerate(rows):
        for cell_index,cell in enumerate(row['cells']):
            if monotonic()>deadline:
                raise UnsupportedDocument('Local OCR geometry exceeded the original deadline; output was withheld')
            # Existing positions and retained extents use .01-point rounding.
            # Keep boundary words unassigned rather than overclaim containment.
            x,y=cell['x'],cell['y'];right=x+cell['width'];bottom=y-cell['height']
            regions=[region for region in geometry['regions'] if
                     x>region['bounds'][0]+.01 and bottom>region['bounds'][1]+.01
                     and right<region['bounds'][2]-.01 and y<region['bounds'][3]-.01]
            ref=[row_index,cell_index]
            if len(regions)==1:regions[0]['cell_refs'].append(ref)
            else:unassigned.append(ref)
    geometry['unassigned_cells']=unassigned
    return geometry


def _read_words(raw):
    """Validate every word before using either finite segmentation result."""
    from .parser import UnsupportedDocument
    if len(raw)>2_000_000:raise UnsupportedDocument('OCR output exceeds its complete-page bound')
    try:
        parsed=list(csv.DictReader(io.StringIO(raw.decode('utf-8')),delimiter='\t',quoting=csv.QUOTE_NONE))
        required={'level','block_num','par_num','line_num','left','top','width','height','conf','text'}
        if not parsed or not required<=parsed[0].keys():raise ValueError('Missing complete-page fields')
        if any(None in item or any(item.get(key) is None for key in required) or item['level'] not in {'1','2','3','4','5'} for item in parsed):raise ValueError('Incomplete or extra TSV fields')
        dimensions=[(float(x['width']),float(x['height'])) for x in parsed if x['level']=='1']
        if len(dimensions)!=1:raise ValueError('Missing or repeated page dimensions')
        width,height=dimensions[0]
        if not all(math.isfinite(v) and v>0 for v in (width,height)):raise ValueError('Invalid page dimensions')
        words=[]
        for item in parsed:
            if item['level']!='5' or not item['text'].strip():continue
            x,y,w,h,confidence=(float(item[k]) for k in ['left','top','width','height','conf'])
            if (not all(math.isfinite(v) for v in [x,y,w,h,confidence])
                    or min(x,y)<0 or min(w,h)<=0 or x+w>width or y+h>height or not -1<=confidence<=100):
                raise ValueError('Invalid original-page word positions')
            words.append({'x':x,'y':y,'w':w,'h':h,'text':item['text'],'confidence':confidence,
                'line':tuple(item[k] for k in ['block_num','par_num','line_num'])})
        return (width,height),words
    except (ValueError,KeyError,TypeError,UnicodeError,csv.Error) as exc:
        raise UnsupportedDocument('OCR returned an invalid complete-page record') from exc


def _same_region(a,b):
    area=max(0,min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x']))*max(0,min(a['y']+a['h'],b['y']+b['h'])-max(a['y'],b['y']))
    return area>=.5*min(a['w']*a['h'],b['w']*b['h'])


def _supplement(primary,secondary,*,deadline=None):
    """Keep the layout reading. Recover uncovered or smaller merged glyphs only.

    A large word box can include a separate, smaller qualifier that its decoded
    text missed. An alternate price at the same scale never replaces or adds to
    the original price. Disagreements remain explicit, not silently repaired.
    """
    from .parser import UnsupportedDocument
    from babel.numbers import list_currencies
    currency_codes=list_currencies()
    groups={}
    for word in primary:groups.setdefault(('layout',*word['line']),[]).append(word)
    alternatives=[];added=0
    for word in secondary:
        if deadline is not None and monotonic()>deadline:
            raise UnsupportedDocument('Local OCR coverage exceeded the original deadline; output was withheld')
        overlaps=[]
        for old in primary:
            if _same_region(word,old):overlaps.append(old)
        def same_text(old):
            a,b=word['text'].casefold(),old['text'].casefold()
            return bool(a==b or re.search(r'(?<![\w.,])'+re.escape(a)+r'(?![\w.,])',b))
        from unicodedata import category
        punctuation_mask=bool(overlaps) and all(not any(c.isalnum() or category(c)=='Sc' for c in old['text']) for old in overlaps)
        has_currency=any(token.upper() in currency_codes for token in re.findall(r'(?<![A-Za-z])[A-Za-z]{3}(?![A-Za-z])',word['text']))
        qualifier=bool(word['text'].strip()) and not has_currency and not any(c.isdigit() or category(c)=='Sc' for c in word['text'])
        masked_qualifier=punctuation_mask and qualifier
        covered=bool(overlaps) and (not qualifier or (not masked_qualifier and any(same_text(old) or old['h']<=2*word['h'] for old in overlaps)))
        if masked_qualifier:
            alternatives.append({'primary_text':[old['text'] for old in overlaps],
                'alternate_text':word['text'],'x':word['x'],'y':word['y'],'width':word['w'],'height':word['h'],
                'confidence':word['confidence'],'reason':'punctuation-mask coverage'})
            if len(alternatives)>MAX_ALTERNATE_READINGS:raise UnsupportedDocument('OCR disagreements exceed the complete-page bound')
        if covered:
            if not any(same_text(old) for old in overlaps):
                alternatives.append({'primary_text':[old['text'] for old in overlaps],
                    'alternate_text':word['text'],'x':word['x'],'y':word['y'],
                    'width':word['w'],'height':word['h'],'confidence':word['confidence']})
                if len(alternatives)>MAX_ALTERNATE_READINGS:
                    raise UnsupportedDocument('OCR disagreements exceed the complete-page bound; a readable successor source is required')
            continue
        # A smaller qualifier inside a merged word belongs to that exact visual
        # frame; otherwise keep its original secondary line separately.
        parent=min(overlaps,key=lambda old:old['w']*old['h']) if overlaps else None
        key=('layout',*parent['line']) if parent else ('coverage',*word['line'])
        groups.setdefault(key,[]).append({**word,'coverage':True});added+=1
    return list(groups.values()),alternatives,added


def _recognize(path,mode,budget):
    from .parser import UnsupportedDocument
    remaining=budget['deadline']-monotonic()
    if remaining<=0:raise UnsupportedDocument('The local OCR deadline ended before complete coverage reading')
    try:
        result=subprocess.run([budget['command'],str(path),'stdout','-l','eng','--psm',str(mode),'tsv'],
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=remaining,check=True)
    except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as exc:
        raise UnsupportedDocument('Local OCR failed or timed out; no partial extraction was accepted') from exc
    if monotonic()>budget['deadline']:raise UnsupportedDocument('Local OCR output arrived after its deadline; output was withheld')
    return _read_words(result.stdout)


def _recover_large_words(words,image_path,budget):
    """One declared normalized read for oversized zero-confidence text regions.

    Selection uses geometry/confidence, never desired supplier text or numbers.
    Initial readings remain explicit alternatives. All results are OCR drafts,
    requiring original review; this never edits a saved financial record.
    """
    from PIL import Image
    from .parser import UnsupportedDocument
    selected=[i for i,w in enumerate(words) if w['h']>LARGE_WORD_PIXELS and w['confidence']<=0
              and sum(c.isalnum() for c in w['text'])>=3]
    if len(selected)>MAX_NORMALIZED_REGIONS:
        raise UnsupportedDocument('Too many unreadable oversized text regions; no partial page was accepted')
    recovered=list(words);alternatives=[]
    with Image.open(image_path) as image:
        for i in selected:
            old=words[i];padding=max(2,round(old['h']*.04))
            left=max(0,math.floor(old['x'])-padding);top=max(0,math.floor(old['y'])-padding)
            right=min(image.width,math.ceil(old['x']+old['w'])+padding);bottom=min(image.height,math.ceil(old['y']+old['h'])+padding)
            crop=image.crop((left,top,right,bottom))
            target_height=NORMALIZED_REGION_HEIGHT
            target_width=max(1,round(crop.width*target_height/crop.height))
            small=crop.resize((target_width,target_height),Image.Resampling.LANCZOS);crop.close()
            path=image_path.parent/('region-'+str(i)+'.png');small.save(path);small.close()
            dimensions,reading=_recognize(path,7,budget)
            if dimensions!=(target_width,target_height):raise UnsupportedDocument('OCR region dimensions do not match the original image crop')
            if not reading or not any(word['confidence']>0 for word in reading):
                raise UnsupportedDocument('An oversized text region remains unreadable; a readable successor source is required')
            mapped=[{**word,'x':left+word['x']*(right-left)/dimensions[0],
                     'y':top+word['y']*(bottom-top)/dimensions[1],
                     'w':word['w']*(right-left)/dimensions[0],
                     'h':word['h']*(bottom-top)/dimensions[1],'line':old['line']} for word in reading]
            # Padded crops can reread a neighbour. Only the same literal token
            # at the same original image region is one occurrence.
            mapped=[word for word in mapped if not any(j not in selected and word['text']==other['text'] and _same_region(word,other) for j,other in enumerate(words))]
            if not mapped:raise UnsupportedDocument('An oversized text region has no distinct reading; a readable successor source is required')
            recovered[i]=mapped
            if ' '.join(word['text'] for word in mapped)!=old['text']:
                alternatives.append({'primary_text':[word['text'] for word in mapped],
                    'alternate_text':old['text'],'x':old['x'],'y':old['y'],'width':old['w'],'height':old['h'],
                    'confidence':old['confidence'],'reason':'initial oversized zero-confidence reading'})
    return [word for item in recovered for word in (item if isinstance(item,list) else [item])],alternatives,len(selected)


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
        geometry=_image_geometry(page,width,height,pdfium.raw,budget['deadline'])
        bitmap=page.render(scale=scale)
        try:image=bitmap.to_pil().copy()
        finally:bitmap.close();page.close()
    budget['pages']+=1;budget['pixels']+=pixels
    if monotonic()>budget['deadline']:
        image.close()
        raise UnsupportedDocument('Local OCR rendering exceeded the original deadline; output was withheld')
    with TemporaryDirectory(prefix='saqr-local-ocr-') as folder:
        image_size=image.size
        image_path=Path(folder)/'page.png'
        try:image.save(image_path)
        finally:image.close()
        (image_width,image_height),initial=_recognize(image_path,3,budget)
        if (image_width,image_height)!=image_size:raise UnsupportedDocument('OCR dimensions do not match the rendered original page')
        primary,normalized_alternatives,regions=_recover_large_words(initial,image_path,budget)
        coverage_path=image_path;coverage_size=image_size;coverage_scale=1
        if regions:
            # A second layout at a smaller scale avoids the oversized glyphs
            # suppressing nearby qualifiers. The full-resolution text remains.
            from PIL import Image
            coverage_scale=.5
            with Image.open(image_path) as source:
                coverage_size=(max(1,source.width//2),max(1,source.height//2))
                coverage=source.resize(coverage_size,Image.Resampling.LANCZOS)
                coverage_path=Path(folder)/'coverage.png';coverage.save(coverage_path);coverage.close()
        dimensions,secondary=_recognize(coverage_path,6,budget)
        if dimensions!=coverage_size:raise UnsupportedDocument('OCR coverage dimensions do not match the original image')
        secondary=[{**word,'x':word['x']*image_width/dimensions[0],
                    'y':word['y']*image_height/dimensions[1],
                    'w':word['w']*image_width/dimensions[0],
                    'h':word['h']*image_height/dimensions[1]} for word in secondary]
    groups,alternatives,added=_supplement(primary,secondary,deadline=budget['deadline'])
    alternatives=normalized_alternatives+alternatives
    if len(alternatives)>MAX_ALTERNATE_READINGS:raise UnsupportedDocument('OCR disagreements exceed the complete-page bound')
    rows=[]
    for words in groups:
        cells=[{'x':round(word['x']*width/image_width,2),'y':round(height-word['y']*height/image_height,2),
                'width':round(word['w']*width/image_width,2),'height':round(word['h']*height/image_height,2),
                'text':word['text'],'confidence':word['confidence'] if word['confidence']>=0 else None,
                **({'coverage_reading':True} if word.get('coverage') else {})}
               for word in sorted(words,key=lambda word:word['x'])]
        rows.append({'y':cells[0]['y'],'cells':cells,'text':' '.join(c['text'] for c in cells)})
    rows.sort(key=lambda row:(-row['y'],row['cells'][0]['x']))
    geometry=_geometry_cells(geometry,rows,budget['deadline'])
    if monotonic()>budget['deadline']:raise UnsupportedDocument('Local OCR assembly exceeded the original deadline; output was withheld')
    return {'page':index+1,'label':f'Page {index+1} · OCR draft','text':'\n'.join(r['text'] for r in rows),'rows':rows,
        'reading':{'method':'local_ocr','version':3,'render_dpi':DPI,'segmentation_modes':list(OCR_MODES),
                   'layout_geometry':geometry,
                   'coverage_scale':coverage_scale,'normalized_regions':regions,'normalized_region_height':NORMALIZED_REGION_HEIGHT,'normalized_region_mode':7,
                   'coverage_words_added':added,'alternate_readings':alternatives,'alternate_reading_coordinates':'rendered_pixels',
                   'renderer_version':__import__('importlib.metadata',fromlist=['version']).version('pypdfium2'),**budget['engine'],
                   'original_review_required':True,'empty_page':not bool(rows)}}

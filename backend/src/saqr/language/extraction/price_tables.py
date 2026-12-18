"""Copy explicit price columns by their printed header and cell position.

This is a conventional reader, not semantic offer interpretation. Wrapped names,
package scope and an unstated price basis remain unresolved for buyer review.
"""
import re
from unicodedata import category

QTY = re.compile(r'^(?:qty\.?|quantity)$', re.I)
RATE = re.compile(r'^(?:unit\s*(?:price|rate)|price\s*each|rate)$', re.I)
TOTAL = re.compile(r'^(?:extended\s*price|line\s*total|total\s*(?:price|amount)|amount|extension)$', re.I)
PRICE = re.compile(r'^(?:price|cost)$', re.I)
IDENTIFIER = re.compile(r'^(?:part\s*(?:#|no\.?|number)?|sku|item(?:\s*(?:#|no\.?|number|code))?|ref(?:erence)?|clin|no\.?|#)$', re.I)
STOP = re.compile(r'\b(?:sub\s*total|grand\s*total|prompt\s*payment|discount|tax|vat)\b', re.I)


def _adjacent(upper, lower):
    y, other = upper.get('y'), lower.get('y')
    return (isinstance(y, (int, float)) and isinstance(other, (int, float))
            and 0 < abs(y - other) <= 16)


def _split_columns(rows, index):
    """A centred two-row header, keeping each column's original x position."""
    if not index or not _adjacent(rows[index-1], rows[index]):
        return None
    current = rows[index]['cells']
    if (any(QTY.fullmatch(c['text'].strip()) for c in current)
            and any(RATE.fullmatch(c['text'].strip()) or TOTAL.fullmatch(c['text'].strip()) for c in current)):
        return None
    cells = rows[index-1].get('cells', []) + current
    if (len(rows[index-1]['text']) + len(rows[index]['text']) >= 200
            or any(not isinstance(c.get('x'), (int, float)) or re.search(r'\d', c['text']) for c in cells)):
        return None
    anchors = []
    for pattern in (QTY, RATE, TOTAL):
        matches = [c['x'] for c in cells if pattern.fullmatch(c['text'].strip())]
        if len(matches) != 1:
            return None
        anchors.append(matches[0])
    if (not anchors[0] < anchors[1] < anchors[2]
            or not any(c['text'].strip().lower() == 'description' for c in cells)
            or len(set(c['x'] for c in cells)) != len(cells)
            or any(PRICE.fullmatch(c['text'].strip()) for c in cells)):
        return None
    return cells


def _wrapped_prices(rows, index):
    """Recognise Unit / Total over two Price (currency) columns and Qty Unit."""
    if index < 2:
        return None
    top, middle, bottom = rows[index-2:index+1]
    if not (_adjacent(top, middle) and _adjacent(middle, bottom)
            and (top['y'] - middle['y']) * (middle['y'] - bottom['y']) > 0):
        return None
    if (not re.search(r'\bdescription\b.*\b(?:qty\.?|quantity)\s+(?:\|\s*)?unit\s*$', middle['text'], re.I)
            or len(re.findall(r'\b(?:qty|quantity)\b', middle['text'], re.I)) != 1):
        return None
    upper, lower = top.get('cells', [])[-2:], bottom['cells'][-2:]
    if len(upper) != 2 or len(lower) != 2:
        return None
    if any(not isinstance(c.get('x'), (int, float)) for c in upper + lower):
        return None
    if (upper[0]['x'] >= upper[1]['x'] or lower[0]['x'] >= lower[1]['x']
            or any(abs(a['x'] - b['x']) > 12 for a, b in zip(upper, lower))
            or not re.search(r'\bunit\s*$', upper[0]['text'], re.I)
            or not re.search(r'\btotal\s*$', upper[1]['text'], re.I)):
        return None
    prices = [re.fullmatch(r'price\s*\(([A-Z]{3})\)', c['text'].strip(), re.I) for c in lower]
    if not all(prices) or prices[0][1].upper() != prices[1][1].upper():
        return None
    from .commercial import currency_codes
    code = prices[0][1].upper()
    if code not in currency_codes():
        return None
    # A unit rate may be bare only under matching currency headers and
    # alongside an explicitly denominated total. Keep the printed sub-item ID.
    sep = r'\s+(?:\|\s+)?'
    number = r'(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)'
    return re.compile(r'^\d+(?:\.\d+)*\s+.+?' + sep + r'(\d+(?:\.\d+)?)' + sep + r'([a-z]{1,12})'
                      + sep + rf'(?:{code}\s+)?' + number + sep + code + r'\s+' + number + r'\s*$', re.I)


def _framed_lines(page, entries):
    """Keep exact positioned description frames; ambiguous layouts stay literal."""
    rows=page.get('rows',[]);positions={};cursor=0
    for index,row in enumerate(rows):
        start=page['text'].find(row['text'],cursor)
        if start<0:return [entry['line'] for entry in entries]
        cursor=start+len(row['text']);positions[index]=(start,cursor)
    reserved=set();packages={}
    def description(row,header):
        band=header['description']
        return [cell for cell in row['cells'] if band and band[0]<=float(cell['x'])<band[1]]
    def plain(index,header):
        cells=rows[index]['cells']
        return bool(cells) and len(description(rows[index],header))==len(cells)
    def span(first,last):
        return page['text'][positions[first][0]:positions[last][1]]
    def caption_frame(entry,peers):
        index,header=entry['index'],entry['header']
        bounds=header.get('caption')
        if not bounds:return None
        def content(i):
            if not header['start']<i<header['end'] or i in reserved:return None
            row=rows[i];y=row.get('y')
            if (not isinstance(y,(int,float)) or not row['cells']
                    or any(category(ch)=='Sc' for ch in row['text'])):return None
            distance=abs(y-rows[index]['y'])
            if not all(isinstance(rows[p['index']].get('y'),(int,float))
                       and distance<abs(y-rows[p['index']]['y']) for p in peers):return None
            captions=[];identifiers=[]
            for cell in row['cells']:
                x=cell.get('x');text=cell['text'].strip()
                if (not isinstance(x,(int,float)) or QTY.fullmatch(text) or RATE.fullmatch(text)
                        or TOTAL.fullmatch(text) or PRICE.fullmatch(text)
                        or IDENTIFIER.fullmatch(text) or text.casefold()=='description'):return None
                if any(a<=x<b for a,b in header['identifiers']):identifiers.append(cell)
                elif bounds[0]<x<bounds[1] and any(ch.isalpha() for ch in text):captions.append(cell)
                else:return None
            return (captions,identifiers) if len(captions)<=1 else None
        first=last=index
        while content(first-1) is not None:first-=1
        while content(last+1) is not None:last+=1
        # Identifier-only rows are context, never a second quantity or price.
        before=[i for i in range(first,index) if content(i)[0]]
        if (len(before)!=1 or not any(content(i)[1] for i in range(first,last+1) if i!=index)
                or len(span(first,last))>1000):return None
        return span(first,last)
    for entry in entries:
        index,header=entry['index'],entry['header']
        if not header['description']:continue
        headings=[i for i in range(header['start']+1,index) if plain(i,header)
                  and rows[i]['text'].rstrip().endswith(':')]
        if not headings:continue
        first=headings[-1];last=header['end']-1
        for other in entries:
            if other['header'] is header and other['index']>first:
                cells=description(rows[other['index']],header)
                if other['index']>index and not any(re.match(r'^[0-9]+\s*x\s+',c['text'],re.I) for c in cells):
                    last=other['index']-1;break
        next_heading=next((i for i in range(first+1,last+1) if plain(i,header)
                           and rows[i]['text'].rstrip().endswith(':')),None)
        if next_heading is not None:last=next_heading-1
        priced=[other for other in entries if other['header'] is header and first<other['index']<=last]
        components=[]
        for i in range(first+1,last+1):
            cells=description(rows[i],header)
            if len(cells)==1 and re.match(r'^[0-9]+\s*x\s+',cells[0]['text'],re.I):
                components.append((i,cells[0]['text']))
        if (len(priced)!=1 or priced[0] is not entry or len(components)<2
                or any(i!=index and not plain(i,header) for i in range(first,last+1))
                or any(len(text)>1000 for _,text in components) or len(span(first,last))>15000):
            continue
        parent={**entry['line'],'description':rows[first]['text'],
                'source':{'page':page['page'],'excerpt':span(first,last)},
                'allowance':bool(re.search(r'\b(?:optional|allowance)\b',span(first,last),re.I))}
        children=[{'id':parent['id']+'_component_'+str(i),'parent_id':parent['id'],
                   'category':parent['category'],'description':text,'rate_basis':'component',
                   'source':{'page':page['page'],'excerpt':text}} for i,text in components]
        packages[index]=[parent,*children];reserved.update(range(first,last+1))
    result=[]
    for entry in entries:
        index,header=entry['index'],entry['header'];line=entry['line']
        if index in packages:
            result.extend(packages[index]);continue
        if not header['description'] or not isinstance(rows[index].get('y'),(int,float)):
            result.append(line);continue
        peers=[other for other in entries if other['header'] is header and other is not entry]
        # A centred single price can sit in the middle of a multi-line
        # configuration. Keep one price and the complete contiguous source.
        start, stop = header['start']+1, header['end']
        if not peers and start < index < stop-1 and header['rate'] and header['total']:
            codes = re.findall(r'\(([A-Z]{3})\)', rows[start]['text'])
            if len(codes)==2 and codes[0]==codes[1]:
                start += 1
            block = rows[start:stop]
            if (start < index and len(block) >= 3 and len(span(start,stop-1))<=15000
                    and all(i==index or (r['cells'] and _adjacent(rows[i-1],r)
                        and all(isinstance(c.get('x'), (int,float)) and c['x'] < header['qty'][0]
                                for c in r['cells'])
                        and not STOP.search(r['text'])) for i,r in enumerate(block,start))
                    and any(ch.isalpha() for ch in rows[start]['text'])
                    and len(rows[start]['text'])<=1000):
                result.append({**line,'description':rows[start]['text'],
                    'source':{'page':page['page'],'excerpt':span(start,stop-1)}})
                continue
        framed=caption_frame(entry,peers)
        if framed is not None:
            result.append({**line,'description':framed,'source':{'page':page['page'],'excerpt':framed}})
            continue
        def adjacent(i):
            if not header['start']<i<header['end'] or i in reserved or not plain(i,header):return False
            row=rows[i]
            if not isinstance(row.get('y'),(int,float)) or any(category(ch)=='Sc' for ch in row['text']):return False
            distance=abs(row['y']-rows[index]['y'])
            return all(isinstance(rows[p['index']].get('y'),(int,float))
                       and distance<abs(row['y']-rows[p['index']]['y']) for p in peers)
        first=last=index;cells=description(rows[index],header)
        # A centred price may have no description on its horizontal row, or
        # only a lower-case continuation of the preceding wrapped line.
        if not cells or cells[0]['text'][:1].islower():
            while adjacent(first-1):first-=1
        while adjacent(last+1):last+=1
        text=span(first,last)
        if (first!=last and len(text)<=1000):
            line={**line,'description':text,'source':{'page':page['page'],'excerpt':text},
                  'allowance':bool(re.search(r'\b(?:optional|allowance)\b',text,re.I))}
        result.append(line)
    return result


def explicit_price_rows(pages):
    from .commercial import NUMBER_PATTERN, currency_pattern
    amount = re.compile(r'^(?:(?P<code>'+currency_pattern()+r')\s*|(?P<symbol>[^\w\d\s])\s*)?(?P<amount>'+NUMBER_PATTERN+r')$', re.I)
    lines=[]
    for page in pages:
        header=None;entries=[];wrapped=None
        rows=page.get('rows', [])
        for index,row in enumerate(rows):
            cells=row.get('cells', [])
            if not cells or any(not isinstance(c.get('x'),(int,float)) for c in cells):
                continue
            if re.search(r'\bprice\s*\(', row['text'], re.I):
                wrapped = _wrapped_prices(rows, index)
                if wrapped:
                    if header is not None:header['end']=index-2
                    header=None
                    continue
            if any(QTY.fullmatch(c['text'].strip()) or RATE.fullmatch(c['text'].strip()) for c in cells):
                wrapped=None
                cells=_split_columns(rows,index) or cells
            if wrapped:
                if STOP.search(cells[0]['text']) or re.match(r'^\s*(?:total|terms|notes|signature)\b',row['text'],re.I):
                    wrapped=None
                else:
                    match=wrapped.fullmatch(row['text'].strip()) if len(row['text'])<=1000 else None
                    if match:
                        quantity,unit,rate,total=match.groups()
                        lines.append({'id':f'wrapped_{page["page"]}_{index}',
                            'category':'Quantity × unit price','description':row['text'],
                            'quantity':quantity,'unit':unit,'unit_rate':rate.replace(',',''),
                            'quoted_total':total.replace(',',''),'rate_basis':'quantity',
                            'allowance':bool(re.search(r'\b(?:optional|allowance)\b',row['text'],re.I)),
                            'source':{'page':page['page'],'excerpt':row['text']}})
                continue
            qty=[c for c in cells if QTY.fullmatch(c['text'].strip())]
            rates=[c for c in cells if RATE.fullmatch(c['text'].strip())]
            totals=[c for c in cells if TOTAL.fullmatch(c['text'].strip()) or
                    (rates or any(PRICE.fullmatch(k['text'].strip()) for k in cells)) and c['text'].strip().lower()=='total']
            prices=[c for c in cells if PRICE.fullmatch(c['text'].strip())]
            if len(qty)==1 and (rates or totals or prices):
                if header is not None:header['end']=index
                # A plain Price column is a rate only beside an explicitly named
                # extended-price column. A lone Price is copied as an unknown basis.
                rate=rates[0] if len(rates)==1 else prices[0] if len(prices)==1 and len(totals)==1 else None
                total=totals[0] if len(totals)==1 else prices[0] if len(prices)==1 and not rates else None
                if rate is None and total is None:
                    header=None;continue
                anchors=sorted({float(c['x']) for c in cells})
                def band(c):
                    if c is None:return None
                    x=float(c['x']);n=anchors.index(x)
                    return ((anchors[n-1]+x)/2 if n else x-30,
                            (x+anchors[n+1])/2 if n+1<len(anchors) else float('inf'))
                financial=[c for c in (rate,total) if c is not None]
                units=[c for c in cells if re.fullmatch(r'unit|uom|unit of measure',c['text'].strip(),re.I)]
                labels=[c for c in cells if float(c['x'])<min(float(p['x']) for p in financial)
                        and c is not qty[0] and c not in units and not re.fullmatch(r'(?:ref(?:erence)?|item|no\.?|#)',c['text'].strip(),re.I)]
                label=max(labels,key=lambda c:float(c['x'])) if labels else None
                captions=[c for c in cells if c['text'].strip().casefold()=='description']
                identifiers=[band(c) for c in cells if IDENTIFIER.fullmatch(c['text'].strip())
                             and float(c['x'])<min(float(p['x']) for p in financial)]
                caption=((float(qty[0]['x']),min(band(captions[0])[1],*(band(c)[0] for c in financial)))
                         if len(captions)==1 and identifiers
                         and float(qty[0]['x'])<float(captions[0]['x'])<min(float(c['x']) for c in financial)
                         else None)
                label_text = row['text'] if cells is row['cells'] else rows[index-1]['text']+' '+row['text']
                header={'qty':band(qty[0]),'rate':band(rate),'total':band(total),'label':label_text,
                        'unit':band(units[0]) if len(units)==1 else None,
                        'description':band(label),'caption':caption,'identifiers':identifiers,
                        'start':index,'end':len(page.get('rows',[]))}
                continue
            if header is None:continue
            if STOP.search(cells[0]['text']) or re.match(r'^\s*(?:total|terms|notes|signature)\b',cells[0]['text'],re.I):
                header['end']=index
                header=None;continue
            def value(key):
                bounds=header[key]
                if bounds is None:return None
                candidates=[c for c in cells if bounds[0]<=float(c['x'])<bounds[1]]
                if key=='qty':
                    candidates=[c for c in candidates if re.fullmatch(NUMBER_PATTERN,c['text'].strip())]
                if len(candidates)!=1:return None
                text=candidates[0]['text'].strip();match=amount.fullmatch(text)
                if key=='unit':
                    return text if re.fullmatch(r'[a-zA-Z]{1,20}', text) else None
                if not match or match['symbol'] and category(match['symbol'])!='Sc':return None
                if key=='qty' and (match['symbol'] or match['code']):return None
                return match['amount'].replace(',','')
            quantity,rate,total=value('qty'),value('rate'),value('total')
            if quantity is None or rate is None and total is None:continue
            # A row ordinal in the leftmost Item column never substitutes for Qty.
            line={'id':f'columns_{page["page"]}_{index}',
                'category':header['label'],'description':row['text'],
                'quantity':quantity,'unit':value('unit'),'unit_rate':rate,'quoted_total':total,
                'rate_basis':'quantity' if rate is not None else 'unknown',
                'source':{'page':page['page'],'excerpt':row['text']}}
            entries.append({'index':index,'header':header,'line':line})
        lines.extend(_framed_lines(page,entries))
    return lines

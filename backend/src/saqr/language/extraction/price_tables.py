"""Copy explicit price columns by their printed header and cell position.

This is a conventional reader, not semantic offer interpretation. Wrapped names,
package scope and an unstated price basis remain unresolved for buyer review.
"""
import re
from unicodedata import category

QTY = re.compile(r'^(?:qty\.?|quantity)$', re.I)
RATE = re.compile(r'^(?:unit\s*(?:price|rate)|price\s*each|rate)$', re.I)
TOTAL = re.compile(r'^(?:extended\s*price|line\s*total|total\s*price|amount|extension)$', re.I)
PRICE = re.compile(r'^(?:price|cost)$', re.I)
STOP = re.compile(r'\b(?:sub\s*total|grand\s*total|prompt\s*payment|discount|tax|vat)\b', re.I)


def explicit_price_rows(pages):
    from .commercial import NUMBER_PATTERN, currency_pattern
    amount = re.compile(r'^(?:(?P<code>'+currency_pattern()+r')\s*|(?P<symbol>[^\w\d\s])\s*)?(?P<amount>'+NUMBER_PATTERN+r')$', re.I)
    lines=[]
    for page in pages:
        header=None
        for index,row in enumerate(page.get('rows', [])):
            cells=row.get('cells', [])
            if not cells or any(not isinstance(c.get('x'),(int,float)) for c in cells):
                continue
            qty=[c for c in cells if QTY.fullmatch(c['text'].strip())]
            rates=[c for c in cells if RATE.fullmatch(c['text'].strip())]
            totals=[c for c in cells if TOTAL.fullmatch(c['text'].strip())]
            prices=[c for c in cells if PRICE.fullmatch(c['text'].strip())]
            if len(qty)==1 and (rates or totals or prices):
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
                header={'qty':band(qty[0]),'rate':band(rate),'total':band(total),'label':row['text']}
                continue
            if header is None:continue
            if STOP.search(cells[0]['text']) or re.match(r'^\s*(?:total|terms|notes|signature)\b',cells[0]['text'],re.I):
                header=None;continue
            def value(key):
                bounds=header[key]
                if bounds is None:return None
                candidates=[c for c in cells if bounds[0]<=float(c['x'])<bounds[1]]
                if key=='qty':
                    candidates=[c for c in candidates if re.fullmatch(NUMBER_PATTERN,c['text'].strip())]
                if len(candidates)!=1:return None
                text=candidates[0]['text'].strip();match=amount.fullmatch(text)
                if not match or match['symbol'] and category(match['symbol'])!='Sc':return None
                if key=='qty' and (match['symbol'] or match['code']):return None
                return match['amount'].replace(',','')
            quantity,rate,total=value('qty'),value('rate'),value('total')
            if quantity is None or rate is None and total is None:continue
            # A row ordinal in the leftmost Item column never substitutes for Qty.
            lines.append({'id':f'columns_{page["page"]}_{index}',
                'category':header['label'],'description':row['text'],
                'quantity':quantity,'unit_rate':rate,'quoted_total':total,
                'rate_basis':'quantity' if rate is not None else 'unknown',
                'source':{'page':page['page'],'excerpt':row['text']}})
    return lines

"""Extract display-only supplier statements and product image references."""
import base64
from decimal import Decimal
from io import BytesIO
import json
import re
from urllib.parse import parse_qsl, quote, urljoin, urlsplit, urlunsplit

from lxml import html
from PIL import Image

from saqr.integrations.search.public_web import public_url

# Bound the image before decoding and retain only a small raster thumbnail.
MAX_IMAGE_BYTES = 512_000
CASE_IMAGE_BYTES = 2 * 1024 * 1024
IMAGE_TYPES = {'image/jpeg': 'JPEG', 'image/png': 'PNG', 'image/webp': 'WEBP', 'image/avif': 'AVIF'}
_QUANTITY = r'(\d[\d,]*)\s*(?:pieces?|pcs\.?|units?|items?)\b'
_MINIMUM = re.compile(
    rf'\b(?:minimum(?: order(?: quantity)?)?|MOQ)(?: for [^:?!,.]{{2,45}}?)?'
    rf'\s*(?:(?:of|starts? at|is|from)\s+(?:just\s+)?|[:–·-]\s*)?{_QUANTITY}'
    rf'|\border(?:s)? from {_QUANTITY}', re.I,
)
_DELIVERY = re.compile(r'\b(?:deliver(?:s|ed|y|ies)?|ships?|shipping|courier)\b', re.I)
_AREA = re.compile(r'\b(?:showroom|studio|office|factory|warehouse|shop|store|located|based)\b', re.I)
_PLACE = re.compile(
    r'\b(?:Dubai|Abu Dhabi|Al Ain|Sharjah|Ajman|Fujairah|Ras Al Khaimah|Umm Al Quwain|'
    r'United Arab Emirates|UAE)\b', re.I,
)
_BRANDING = re.compile(r'\b(?:logo printing|screen print(?:ing)?|embroidery|sublimation|laser engraving|'
                       r'transfer printing|digital print(?:ing)?|UV print(?:ing)?)\b', re.I)

_AMOUNT = r'(?:\d{1,3}(?:,\d{3})+|\d{1,8})(?:\.\d{1,2})?'
_UNIT_PRICE = re.compile(
    rf'(?:\b(?:typical )?(?:budget|price) per (?:piece|unit):\s*)?'
    rf'(?:(from|starting at|under)\s+)?(AED|USD|EUR|GBP)\s*({_AMOUNT})'
    rf'(?:\s*(?:[–—-]|to)\s*(?:(AED|USD|EUR|GBP)\s*)?({_AMOUNT}))?'
    r'\s*(?:(?:per\s+|/\s*)(?:piece|pc|unit)|each)\.?', re.I
)


def _clean(value):
    return ' '.join(value.split())


def _json_ld_nodes(page):
    for script in page.xpath('//script[@type="application/ld+json"]/text()')[:16]:
        try:
            pending = [json.loads(script)]
        except (ValueError, RecursionError):
            continue
        while pending:
            value = pending.pop()
            if isinstance(value, list):
                pending.extend(value)
            elif isinstance(value, dict):
                yield value
                pending.extend(value.values())


def _declared_product_images(page):
    for node in _json_ld_nodes(page):
        kind = node.get('@type')
        if kind != 'Product' and not (isinstance(kind, list) and 'Product' in kind):
            continue
        images = node.get('image')
        for image in (images if isinstance(images, list) else [images])[:3]:
            if isinstance(image, dict):
                image = image.get('contentUrl') or image.get('url')
            if isinstance(image, str):
                yield image


def _image_query_allowed(query):
    """Only public cache/rendition parameters; never credentials, redirects or arbitrary values."""
    if not query:
        return True
    if len(query) > 240:
        return False
    try:
        pairs = parse_qsl(query, strict_parsing=True, max_num_fields=6)
    except ValueError:
        return False
    return bool(pairs) and all(
        not re.search(r'token|auth|secret|signature|credential|session|password|access|key', key)
        and re.fullmatch(r'(?:v|ver|version|unique|w|h|width|height|q|quality|fit|format|fm|auto|'
                     r'[a-z][a-z0-9_]{0,24}_(?:media|cache|version))', key)
        and re.fullmatch(r'[A-Za-z0-9._,-]{1,96}', value) for key, value in pairs)


def product_images(original, page_url, *, terms=()):
    """At most two distinct page images, under the same first-party admission."""
    if not original:
        return []
    page = html.fromstring(original)
    product = page.xpath('//meta[@itemprop="image"]/@content | //img[@itemprop="image"]/@src')
    shared = page.xpath('//meta[@property="og:image"]/@content | '
                        '//meta[@name="twitter:image"]/@content')
    details, topic = [], set()
    if terms:
        topic = {word.removesuffix('s') for word in re.findall(r'[^\W_]+', ' '.join(terms).casefold())
                 if len(word) >= 4 and word not in {'custom','branded','printed','promotional','personalized','personalised'}}
        for image in page.xpath('//img[@src or @data-src or @data-lazy-src]')[:100]:
            url = image.get('data-src') or image.get('data-lazy-src') or image.get('src')
            if not url:
                continue
            width=image.get('width',''); height=image.get('height','')
            if width.isdecimal() and height.isdecimal() and int(height)>0 and (
                min(int(width),int(height))<48 or int(width)/int(height)>2.5
            ):
                continue
            label = (image.get('alt', '') + ' ' + urlsplit(url).path).casefold().replace('%20', ' ')
            words = {word.removesuffix('s') for word in re.findall(r'[^\W_]+', label)}
            if words & topic:
                variants=[]
                for part in (image.get('data-lazy-srcset') or image.get('srcset') or '').split(',')[:12]:
                    match=re.fullmatch(r'\s*(\S+)\s+(\d+)w\s*',part)
                    if match and 160<=int(match[2])<=640:
                        variants.append((abs(int(match[2])-320),match[1]))
                details.extend((len(words & topic),variant) for _,variant in sorted(variants))
                details.append((len(words & topic), url))
    details.sort(key=lambda item: -item[0])
    images, names = [], set()
    for candidate in [*product[:3], *list(_declared_product_images(page))[:6],
                      *(url for _, url in details), *shared[:3]]:
        try:
            url = public_url(urljoin(page_url, candidate))
        except ValueError:
            continue
        parts = urlsplit(url)
        product_words = {word.removesuffix('s') for word in re.findall(r'[^\W_]+', parts.path.casefold())}
        unrelated = re.search(r'(?:^|[/_-])(?:logo|favicon|sprite|icon|placeholder)[./_-]', parts.path, re.I)
        if (parts.scheme == 'https' and parts.netloc == urlsplit(page_url).netloc
                and _image_query_allowed(parts.query) and len(url) <= 1000 and not parts.path.lower().endswith('.svg')
                and (not unrelated or topic & product_words)):
            clean = urlunsplit(parts._replace(path=quote(parts.path, safe='/%:@!$&\'()*+,;=-._~')))
            name = parts.path.rsplit('/', 1)[-1].casefold()
            if clean not in images and name not in names:
                images.append(clean)
                names.add(name)
                if len(images) == 2:
                    break
    return images


def product_image(original, page_url, *, terms=()):
    return next(iter(product_images(original, page_url, terms=terms)), None)


def photo_thumbnail(raw, content_type, *, max_bytes=MAX_IMAGE_BYTES):
    expected = IMAGE_TYPES.get(content_type)
    if not expected or max_bytes not in (MAX_IMAGE_BYTES,CASE_IMAGE_BYTES) or len(raw) > max_bytes:
        raise ValueError('Image is outside the permitted raster types or byte limit')
    # The declared media type must be a supported raster. Some sites serve
    # another supported encoding at the same URL.
    with Image.open(BytesIO(raw), formats=list(IMAGE_TYPES.values())) as image:
        original_size = image.size
        if (max_bytes == CASE_IMAGE_BYTES and image.format == 'JPEG'
                and 12_000_000 < image.width * image.height <= 64_000_000):
            # JPEG can downsample during decoding, without allocating its full
            # poster-sized raster. Other encodings keep the original pixel cap.
            image.draft('RGB', (240, 320))
        if image.width * image.height > 12_000_000 or min(image.size) < 48 or getattr(image, 'is_animated', False):
            raise ValueError(f'Image is outside the permitted thumbnail dimensions ({original_size[0]}×{original_size[1]})')
        image.thumbnail((240, 320))
        out = BytesIO()
        image.convert('RGBA' if 'A' in image.mode else 'RGB').save(out, format='WEBP', quality=78)
    return base64.b64encode(out.getvalue()).decode('ascii')


def _sentences(text):
    for line in (piece for piece in text.splitlines() if piece.strip()):
        clean = _clean(line).strip(' #*`-')
        if re.match(r'^(?:related|similar|you may also like|you might also like|you may like)\b', clean, re.I):
            break
        yield from re.split(r'(?<=[.!?])\s+', clean)


def _postal_address(page):
    addresses = []
    for node in _json_ld_nodes(page):
        if node.get('@type') == 'PostalAddress':
            parts = [node.get('streetAddress'), node.get('addressLocality')]
            parts = [_clean(part) for part in parts if isinstance(part, str) and _clean(part)]
            if parts:
                addresses.append(', '.join(dict.fromkeys(parts)))
    addresses = list(dict.fromkeys(addresses))
    return addresses[0] if len(addresses) == 1 and len(addresses[0]) <= 130 else None

def _unit_price(sentences):
    prices = set()
    for sentence in sentences:
        match = _UNIT_PRICE.fullmatch(sentence.partition('~~')[0].strip())
        if not match:
            continue
        qualifier, currency, lower, upper_currency, upper = match.groups()
        currency = currency.upper()
        if upper and (qualifier or (upper_currency and upper_currency.upper() != currency)
                      or Decimal(upper.replace(',', '')) < Decimal(lower.replace(',', ''))):
            continue
        prefix = {'from': 'From ', 'starting at': 'From ', 'under': 'Under '}.get((qualifier or '').lower(), '')
        amount = f'{lower}–{upper}' if upper else lower
        prices.add(f'{prefix}{currency} {amount} / piece')
    return next(iter(prices)) if len(prices) == 1 else None


_STARTING_RATE = re.compile(
    rf'\b(?:from|starts? at|starting at|as low as)\s+(?:AED|USD|EUR|GBP|SAR|QAR|INR|CAD|AUD)\s*{_AMOUNT}(?![\d.,]\d)', re.I)
_RATE_BASIS = re.compile(r'\b(?:per|each|hour[s]?|day[s]?|week[s]?|month[s]?|session[s]?|person|night[s]?|unit[s]?)\b', re.I)


def published_rate_note(text, terms):
    """Quote one applicable sentence intact. Never turn a starting rate into a unit price."""
    topic = {word.casefold().removesuffix('s') for word in terms if len(word) >= 3}
    topic -= {'the', 'with', 'and', 'for', 'from', 'service', 'product'}
    candidates = []
    for sentence in _sentences(text):
        if not 12 <= len(sentence) <= 300 or sentence not in text or not _STARTING_RATE.search(sentence):
            continue
        if ('~~' in sentence or sentence.endswith('?') or re.search(
                r"\b(?:not|never|was|formerly|expired|excludes?|save|discount|shipping fee|delivery fee|deposit)\b", sentence, re.I)):
            continue
        words = {word.removesuffix('s') for word in re.findall(r'[^\W_]+', sentence.casefold())}
        overlap = topic & words
        if overlap:
            candidates.append(((len(overlap), bool(_RATE_BASIS.search(sentence))), sentence))
    return max(candidates, key=lambda pair: pair[0])[1] if candidates else None


def _structured_price(page, title):
    prices = set()
    for product in _json_ld_nodes(page):
        if (product.get('@type') != 'Product' or not isinstance(product.get('name'), str)
                or _clean(product['name']).casefold() != title.casefold()):
            continue
        offers = product.get('offers', [])
        for offer in offers if isinstance(offers, list) else [offers]:
            if not isinstance(offer, dict) or offer.get('@type') != 'Offer':
                continue
            currency, price = offer.get('priceCurrency'), str(offer.get('price'))
            if (isinstance(currency, str) and currency in {'AED', 'USD', 'EUR', 'GBP'}
                    and re.fullmatch(_AMOUNT, price)):
                # A Product Offer may price a pack or selected variant. Its
                # numeric price alone does not establish a per-piece basis.
                prices.add(f'{currency} {price} (listed offer)')
    return next(iter(prices)) if len(prices) == 1 else None


def _published_contacts(page):
    channels = {
        'email': ('mailto:', r'[A-Za-z0-9.!_+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}'),
        'phone': ('tel:', r'\+?[0-9][0-9 ().-]{5,22}[0-9]'),
    }
    contacts = {}
    tagged = page.xpath('//a[@href]/@href')[:2000]
    for channel, (prefix, pattern) in channels.items():
        values = {}
        for link in tagged:
            if link.casefold().startswith(prefix):
                value = link[len(prefix):].partition('?')[0].strip()
                if len(value) <= 120 and re.fullmatch(pattern, value):
                    key = re.sub(r'\D', '', value) if channel == 'phone' else value.casefold()
                    values.setdefault(key, value)
        if len(values) == 1:
            contacts[channel] = next(iter(values.values()))
    return contacts


def _delivery_coverage(statement):
    if statement.rstrip().endswith('?'):
        return False
    place = '(?:' + _PLACE.pattern + r'|\b(?:worldwide|nationwide)\b)'
    for match in _DELIVERY.finditer(statement):
        tail = statement[match.end():match.end()+120]
        if re.search(r'^.{0,50}?\b(?:to|in|across|throughout|within|anywhere in)\b.{0,50}?'
                     + place, tail, re.I) or re.search(r'^.{0,40}?\b(?:worldwide|nationwide)\b', tail, re.I):
            return True
        if re.search(place + r'(?:[-\s]+(?:wide|next.day|same.day|express))?[-\s]*$',
                     statement[:match.start()], re.I):
            return True
    return False


def supplier_facts(original, text):
    """Use statements from one fetched page, leaving unstated or mixed values open."""
    sentences = list(_sentences(text))
    statements = [s for s in sentences if 8 <= len(s) <= 210 and '©' not in s]
    facts = {}
    if price := _unit_price(sentences):
        facts['price'] = price
    labeled_minimum = re.search(r'^[- ]*minimum order(?: quantity)?[ \t]*\n[- \t]*' + _QUANTITY,
                                text, re.I | re.M)
    if labeled_minimum:
        facts['minimum'] = f'Minimum order: {labeled_minimum[1]} pieces'
    else:
        quantities = {next(group for group in match.groups() if group).replace(',', '')
                      for sentence in sentences for match in _MINIMUM.finditer(sentence)}
        no_minimum = any(re.search(r'\bno minimum(?: order)?\b', sentence, re.I) for sentence in sentences)
        if no_minimum and quantities <= {'1'}:
            facts['minimum'] = 'No minimum order'
        elif len(quantities) == 1 and not no_minimum:
            facts['minimum'] = f'Minimum order: {next(iter(quantities))} pieces'
    for statement in statements:
        if 'delivery' not in facts and not statement.endswith('?') and _delivery_coverage(statement):
            facts['delivery'] = statement
        # The supplier's address is distinct from advertised delivery coverage.
        if ('area' not in facts and not statement.endswith('?') and _AREA.search(statement)
                and _PLACE.search(statement) and not _DELIVERY.search(statement)):
            facts['area'] = statement
    methods = list(dict.fromkeys(m.group().lower() for m in _BRANDING.finditer(text)))
    if methods:
        facts['branding'] = ', '.join(methods[:4])
    if original:
        page = html.fromstring(original)
        headings = page.xpath('//h1[1]')
        if headings:
            title = _clean(headings[0].text_content())
            if 5 <= len(title) <= 110:
                facts['offering'] = title
                if 'price' not in facts and (price := _structured_price(page, title)):
                    facts['price'] = price
        nodes = page.xpath(
            '//address | //footer//li | //footer//p | //details/p | '
            '//p[starts-with(normalize-space(.), "Address")] | '
            '//li[starts-with(normalize-space(.), "P.O.Box")]'
        )
        for node in nodes[:160]:
            statement = _clean(node.text_content())
            if re.fullmatch(r'(?:we )?deliver(?:y)? (?:in|to|across)', statement, re.I):
                sibling = node.getnext()
                if sibling is not None and sibling.tag == 'p':
                    fragments = [sibling.text or '']
                    for child in sibling:
                        if child.tag == 'br':
                            break
                        fragments.extend([child.text_content(), child.tail or ''])
                    statement = _clean(statement + ' ' + ''.join(fragments))
            if not 8 <= len(statement) <= 210 or not _PLACE.search(statement) or '©' in statement:
                continue
            if _delivery_coverage(statement):
                facts.setdefault('delivery', statement)
            elif (node.tag == 'address' or re.match(r'(?:address\s*:|p\.?\s*o\.?\s*box\b)', statement, re.I)
                  or (_AREA.search(statement) and not _DELIVERY.search(statement))):
                facts.setdefault('area', statement)
        if contacts := _published_contacts(page):
            facts['contact'] = contacts
        postal = _postal_address(page)
        if postal:
            facts['area'] = postal
    return facts

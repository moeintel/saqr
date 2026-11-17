"""Extract display-only supplier statements and product image references."""
import base64
from decimal import Decimal
from io import BytesIO
import json
import re
from urllib.parse import urljoin, urlsplit

from lxml import html
from PIL import Image

from saqr.integrations.search.public_web import public_url

# Bound the image before decoding and retain only a small raster thumbnail.
MAX_IMAGE_BYTES = 512_000
IMAGE_TYPES = {'image/jpeg': 'JPEG', 'image/png': 'PNG', 'image/webp': 'WEBP', 'image/avif': 'AVIF'}
_QUANTITY = r'(\d[\d,]*)\s*(?:pieces?|pcs\.?|units?|items?)\b'
_MINIMUM = re.compile(
    rf'\b(?:minimum(?: order(?: quantity)?)?|MOQ)(?: for [^:?!,.]{{2,45}}?)?'
    rf'\s*(?:(?:of|starts? at|is|from)\s+(?:just\s+)?|[:–·-]\s*)?{_QUANTITY}'
    rf'|\border(?:s)? from {_QUANTITY}', re.I,
)
_DELIVERY = re.compile(r'\b(?:deliver(?:s|ed|y|ies)?|ships?|shipping|courier)\b', re.I)
_COVERAGE = re.compile(r'\b(?:to|across|throughout|within|anywhere in|available in)\b|\b(?:worldwide|nationwide)\b', re.I)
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


def product_image(original, page_url, *, terms=()):
    """Use the page's declared image. Cross-origin assets need their own admission."""
    if not original:
        return None
    page = html.fromstring(original)
    product = page.xpath('//meta[@itemprop="image"]/@content | //img[@itemprop="image"]/@src')
    shared = page.xpath('//meta[@property="og:image"]/@content')
    details = []
    if terms:
        topic = {word.removesuffix('s') for word in terms if len(word) >= 4 and word != 'custom'}
        for image in page.xpath('//img[@alt]')[:100]:
            label = {word.removesuffix('s') for word in re.findall(r'[^\W_]+', image.get('alt').casefold())}
            if label & topic:
                url = image.get('data-src') or image.get('src')
                if url and re.search(r'\.(?:avif|jpe?g|png|webp)$', url, re.I):
                    details.append(url)
    for candidate in [*product[:3], *shared[:2], *details]:
        try:
            url = public_url(urljoin(page_url, candidate))
        except ValueError:
            continue
        parts = urlsplit(url)
        if (parts.scheme == 'https' and parts.netloc == urlsplit(page_url).netloc
                and not parts.query and len(url) <= 1000 and not parts.path.lower().endswith('.svg')
                and not re.search(r'(?:^|[/_-])(?:logo|favicon|sprite|icon|placeholder)[./_-]', parts.path, re.I)):
            return url
    return None


def photo_thumbnail(raw, content_type):
    expected = IMAGE_TYPES.get(content_type)
    if not expected or len(raw) > MAX_IMAGE_BYTES:
        raise ValueError('Image is outside the permitted raster types or byte limit')
    with Image.open(BytesIO(raw), formats=[expected]) as image:
        if image.width * image.height > 12_000_000 or min(image.size) < 48 or getattr(image, 'is_animated', False):
            raise ValueError('Image is outside the permitted thumbnail dimensions')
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
    for script in page.xpath('//script[@type="application/ld+json"]/text()')[:16]:
        try:
            pending = [json.loads(script)]
        except (ValueError, RecursionError):
            continue
        while pending:
            value = pending.pop()
            if isinstance(value, list):
                pending.extend(value)
            if not isinstance(value, dict):
                continue
            if value.get('@type') == 'PostalAddress':
                parts = [value.get('streetAddress'), value.get('addressLocality')]
                parts = [_clean(part) for part in parts if isinstance(part, str) and _clean(part)]
                if parts:
                    addresses.append(', '.join(dict.fromkeys(parts)))
            pending.extend(value.values())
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


def supplier_facts(original, text):
    """Use statements from one fetched page, leaving unstated or mixed values open."""
    sentences = list(_sentences(text))
    statements = [s for s in sentences if 8 <= len(s) <= 210]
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
        if ('delivery' not in facts and not statement.endswith('?') and _DELIVERY.search(statement)
                and _COVERAGE.search(statement) and (_PLACE.search(statement)
                    or re.search(r'\b(?:worldwide|nationwide)\b', statement, re.I))):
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
        postal = _postal_address(page)
        if postal:
            facts['area'] = postal
    return facts

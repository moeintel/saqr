"""Read the sector tables in EIAC quality-management certificates."""

from datetime import datetime
from io import BytesIO
import re
from urllib.parse import parse_qs, urlsplit

from pypdf import PdfReader


CERTIFICATE_EXTRACTOR = 'eiac-qms-certificate-v1'
MAX_CERTIFICATE_BYTES = 1048576
REFERENCE = r'CB-QMS-[0-9]+'
STANDARD = r'Quality\s+Management\s+Systems\s+ISO\s+9001\s*:\s*(20[0-9]{2})'
TABLE = re.compile(r'IAF Code\s+NACE Code\s+Description\s+Full/Limited\s+Extent of Scope', re.I)
ROW = re.compile(r'^\s*(?P<code>[1-9][0-9]?)\s{2,}(?P<nace>.+?)\s{2,}(?P<label>.+?)'
                 r'\s{2,}(?P<coverage>Full|Limited)\s{2,}.+?\s*$')


def certificate_url_allowed(url):
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc, parts.path) != (
        'https', 'accreditation.eiac.gov.ae', '/api/return_pdf_file',
    ):
        return False
    query = parse_qs(parts.query)
    return (set(query) == {'file_name'} and len(query['file_name']) == 1
            and bool(re.fullmatch(r'[A-Za-z0-9]{1,150}\.pdf', query['file_name'][0])))


def certificate_profile(profile):
    return (profile.kind == 'trusted_hub' and profile.family == 'issuer'
            and len(profile.seed_urls) == 1 and certificate_url_allowed(profile.seed_urls[0])
            and profile.terms == ['Quality Management Systems']
            and sum(bool(re.fullmatch(REFERENCE, marker)) for marker in profile.required_markers) == 1)


def _day(value):
    return datetime.strptime(value.replace('-', '/'), '%d/%m/%Y').date()


def _sector_rows(page, offset, number):
    lines = page.splitlines(keepends=True)
    header = next((i for i, line in enumerate(lines) if TABLE.search(line)), None)
    if header is None:
        return []
    footer = next((i for i, line in enumerate(lines[header + 1:], header + 1)
                   if line.strip().startswith('info@eiac.gov.ae')), None)
    if footer is None:
        raise ValueError('EIAC sector table has no end marker')
    table = lines[header + 1:footer]
    first = next((i for i, line in enumerate(table) if ROW.fullmatch(line)), None)
    if first is None or any(line.strip() and not line.lstrip().startswith('(Rev.') for line in table[:first]):
        raise ValueError('EIAC sector table has no readable row layout')
    indices = [(i, ROW.fullmatch(line)) for i, line in enumerate(table[first:], first)]
    starts = [(i, match) for i, match in indices if match]
    table_offset = offset + sum(map(len, lines[:header + 1]))
    result = []
    for row, (i, match) in enumerate(starts):
        end = starts[row + 1][0] if row + 1 < len(starts) else len(table)
        extra = table[i + 1:end]
        # An unexpected complete row must not become part of a preceding sector.
        if any(re.match(r'^\s*[1-9][0-9]?\s{2,}[0-9]', line) for line in extra):
            raise ValueError('Unrecognized EIAC sector row')
        left, right = match.start('label'), match.start('coverage')
        label = ' '.join(' '.join([match['label'], *(line[left:right] for line in extra)]).split())
        start_offset = table_offset + sum(map(len, table[:i]))
        end_offset = table_offset + sum(map(len, table[:end]))
        if len(label) > 240 or end_offset - start_offset > 1600:
            raise ValueError('EIAC sector row exceeds its evidence allowance')
        result.append({'code': match['code'], 'label': label, 'coverage': match['coverage'].lower(),
                       'page': number, 'start': start_offset, 'end': end_offset})
    return result


def extract_certificate(raw, *, url, name, reference):
    if not certificate_url_allowed(url) or not re.fullmatch(REFERENCE, reference):
        raise ValueError('Certificate source does not match the reviewed issuer')
    if len(raw) > MAX_CERTIFICATE_BYTES or not raw.startswith(b'%PDF-'):
        raise ValueError('Certificate is outside the PDF read allowance')
    reader = PdfReader(BytesIO(raw))
    if reader.is_encrypted or not 2 <= len(reader.pages) <= 12:
        raise ValueError('Certificate attachments are unavailable or exceed the page allowance')
    pages = [page.extract_text(extraction_mode='layout').strip('\n') for page in reader.pages]
    if sum(map(len, pages)) > 100000:
        raise ValueError('Certificate extraction exceeds its text allowance')
    cover = ' '.join(pages[0].split())
    if ('emirates international accreditation centre' not in cover.casefold()
            or name.casefold() not in cover.casefold()
            or re.findall(REFERENCE, cover) != [reference]):
        raise ValueError('Certificate identity does not match the register')
    standard = re.search(STANDARD, cover, re.I)
    dates = re.search(r'Validity:\s*(\d{2}/\d{2}/\d{4})\s+to\s+(\d{2}/\d{2}/\d{4})', cover)
    if not standard or not dates:
        raise ValueError('Certificate standard or validity is unreadable')
    start, end = map(_day, dates.groups())
    if start > end:
        raise ValueError('Certificate validity dates are reversed')

    rows, offset = [], len(pages[0]) + 2
    for number, page in enumerate(pages[1:], 2):
        heading = ' '.join(page.split())
        edition = re.search(STANDARD, heading, re.I)
        expiry = re.search(r'Valid to:\s*(\d{2}-\d{2}-\d{4})', heading)
        footer = re.search(r'Page\s+(\d+)\s+of\s+(\d+)\s*$', heading)
        if (not edition or edition[1] != standard[1] or not expiry or _day(expiry[1]) != end
                or not footer or tuple(map(int, footer.groups())) != (number - 1, len(pages) - 1)
                or re.findall(REFERENCE, heading) != [reference]):
            raise ValueError('Certificate attachment belongs to a different record or is incomplete')
        rows.extend(_sector_rows(page, offset, number))
        offset += len(page) + 2
    if not rows or len(rows) > 60 or len({row['code'] for row in rows}) != len(rows):
        raise ValueError('Certificate has no unambiguous sector inventory')
    original = '\n\n'.join(pages)
    return {'title': name + ' · ' + reference, 'text': ' '.join(original.split()),
            'original_text': original, 'discovery': {'certificate': {
                'name': name, 'reference': reference, 'edition': standard[1],
                'valid_from': start.isoformat(), 'valid_until': end.isoformat(), 'rows': rows,
            }}}

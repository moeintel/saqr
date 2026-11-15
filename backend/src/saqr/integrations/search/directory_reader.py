"""Read supported public directory layouts without assigning supplier authority."""

import re
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

from lxml import html

from saqr.integrations.search.public_web import public_url


MAX_DIRECTORY_BYTES = 2 * 1024 * 1024
DIRECTORY_EXTRACTOR = 'eiac-directory-v1'
DETAIL_EXTRACTOR = 'eiac-detail-v1'
DIRECTORY_URL = 'https://eiac.gov.ae/directory/'
REGISTER_SCHEMES = {'Quality Management Systems': 'CB-QMS-'}
CONTACT_FIELDS = {'Address': 'address', 'Email': 'email', 'Website': 'website', 'Phone No.': 'phone'}


def directory_profile(profile):
    return (profile.kind == 'trusted_hub' and profile.family == 'register'
            and profile.seed_urls == [DIRECTORY_URL]
            and bool(profile.terms) and all(term in REGISTER_SCHEMES for term in profile.terms))


def is_detail_url(url):
    parts = urlsplit(url)
    if ((parts.scheme, parts.netloc) != ('https', 'eiac.gov.ae')
            or parts.path not in {'/directory-details/', '/en/directory-details/'}):
        return False
    query = parse_qs(parts.query)
    return (set(query) == {'ID', 'tc'} and len(query['ID']) == len(query['tc']) == 1
            and bool(re.fullmatch(r'[0-9]{1,12}', query['ID'][0]))
            and bool(re.fullmatch(r'[A-Za-z0-9]{1,150}', query['tc'][0])))


def canonical_detail_url(url):
    if not is_detail_url(url):
        return None
    query = parse_qs(urlsplit(url).query)
    parameters = [('tc', query['tc'][0]), ('ID', query['ID'][0])]
    return 'https://eiac.gov.ae/directory-details/?' + urlencode(parameters)


def directory_detail_profile(profile):
    return (profile.kind == 'trusted_hub' and profile.family == 'register'
            and len(profile.seed_urls) == 1 and profile.seed_urls[0] == canonical_detail_url(profile.seed_urls[0])
            and profile.terms == ['Quality Management Systems'])


def _text(node):
    return ' '.join(' '.join(node.itertext()).split())


def _location(value):
    return ''.join(character for character in value.casefold() if character.isalnum())


def _fields(row, section, element):
    return row.xpath(f'.//*[contains(concat(" ", normalize-space(@class), " "), " {section} ")]//{element}')


def extract_directory(original, *, url, area, terms, markers):
    """Keep matching rows and their source links, including the original row markup."""
    if url != DIRECTORY_URL:
        raise ValueError('No reviewed directory reader for this source')
    root = html.fromstring(original)
    root_text = _text(root)
    if not markers or any(marker.casefold() not in root_text.casefold() for marker in markers):
        raise ValueError('Reviewed directory markers changed')
    rows = root.xpath('//table[@id="myTable"]/tbody/tr')
    if not rows:
        raise ValueError('The reviewed directory layout has no readable entries')
    entries, fragments, seen = [], [], set()
    if not terms or any(term not in REGISTER_SCHEMES for term in terms):
        raise ValueError('Unreviewed accreditation scheme for this directory')
    for row in rows:
        names = _fields(row, 'info', 'a')
        scopes = _fields(row, 'info', 'p')
        locations = _fields(row, 'location', 'p')
        states = _fields(row, 'status', 'span')
        if not all(len(field) == 1 for field in (names, scopes, locations, states)):
            raise ValueError('The reviewed directory row layout changed')
        scope, location, status = map(_text, (scopes[0], locations[0], states[0]))
        # Prefer exact location tokens, including the directory's AbuDhabi spelling.
        location_parts = (part for line in locations[0].itertext() for part in line.split('|'))
        if _location(area) not in {_location(part) for part in location_parts}:
            continue
        if scope not in terms or status.casefold() != 'active':
            continue
        numbers = [_text(node) for node in _fields(row, 'creation', 'p')]
        accreditation = [value for value in numbers if value.startswith('Accreditation No. ')]
        if len(accreditation) != 1:
            raise ValueError('A matching registry entry has no unique accreditation reference')
        # The public service heading is shared by multiple schemes. The official
        # registration number distinguishes the specific scheme on each row.
        if not accreditation[0].removeprefix('Accreditation No. ').startswith(REGISTER_SCHEMES[scope]):
            continue
        name = _text(names[0])
        target = public_url(urljoin(url, names[0].get('href') or ''))
        parts = urlsplit(target)
        if (parts.scheme, parts.netloc, parts.path) != ('https', 'eiac.gov.ae', '/en/directory-details/'):
            raise ValueError('A matching registry entry has no reviewed detail link')
        if not name or target in seen:
            raise ValueError('Matching registry entries have missing names or duplicate detail links')
        seen.add(target)
        entries.append({'name': name, 'url': target, 'scope': scope, 'location': location,
                        'status': status, 'reference': accreditation[0]})
        fragments.append(html.tostring(row, encoding='unicode', with_tail=False))
    # Reject an oversized selection in full. A silently truncated directory can
    # hide relevant providers and misstate how many records were checked.
    if len(entries) > 30 or len(''.join(fragments)) > 350000:
        raise ValueError('Directory selection exceeds its retention allowance')
    evidence = ['\n'.join(entry[key] for key in ('name', 'scope', 'location', 'status', 'reference')) for entry in entries]
    heading = next((_text(node) for node in root.xpath('//h1') if _text(node)), 'Accredited organizations directory')
    return {'title': heading[:240], 'text': '\n\n'.join([heading, *markers, *evidence]),
            'original_text': '\n'.join(fragments),
            'discovery': {'entries': entries, 'visible_rows': len(rows)}}


def extract_detail(original, *, url, area, terms, markers, name):
    """Keep official contact values and the exact linked certificate reference."""
    if not is_detail_url(url) or terms != ['Quality Management Systems']:
        raise ValueError('No reviewed detail reader for this source')
    root = html.fromstring(original)
    sections = root.xpath('//section[contains(concat(" ", normalize-space(@class), " "), " directory-details ")]')
    if len(sections) != 1:
        raise ValueError('Reviewed directory detail layout changed')
    section = sections[0]
    text = _text(section)
    if not markers or any(marker.casefold() not in text.casefold() for marker in markers):
        raise ValueError('Reviewed directory detail markers changed')
    names = _fields(section, 'main-info', 'h2')
    scopes = _fields(section, 'card-header', 'h2')
    if len(names) != 1 or _text(names[0]).casefold() != name.casefold():
        raise ValueError('Directory detail organization mismatch')
    if len(scopes) != 1 or _text(scopes[0]) not in terms:
        raise ValueError('Directory detail scope mismatch')
    contacts = {}
    for node in _fields(section, 'infos', 'h3'):
        key = CONTACT_FIELDS.get(_text(node))
        values = node.xpath('./following-sibling::p[1]')
        if key and values:
            value = _text(values[0])
            if key in contacts or len(value) > 500:
                raise ValueError('Directory contact field is ambiguous')
            if value:
                contacts[key] = value
    if not contacts.get('address') or _location(area) not in _location(contacts['address']):
        raise ValueError('Directory detail does not contain the reviewed area')
    certificates = section.xpath('.//a[starts-with(@data-name, "CB-QMS-")]')
    if len(certificates) != 1:
        raise ValueError('Directory detail lacks a unique certificate reference')
    reference = certificates[0].get('data-name')
    file_id = certificates[0].get('data-file') or ''
    if (not re.fullmatch(r'CB-QMS-[0-9]+\.pdf', reference or '')
            or not re.fullmatch(r'[A-Za-z0-9]{1,150}\.pdf', file_id)):
        raise ValueError('Unexpected directory certificate reference')
    certificate_url = 'https://accreditation.eiac.gov.ae/api/return_pdf_file?' + urlencode({'file_name': file_id})
    return {
        'title': name, 'text': text, 'original_text': original,
        'discovery': {'detail': {'name': name, 'contacts': contacts, 'reference': reference.removesuffix('.pdf'),
                                 'certificate_url': certificate_url}},
    }

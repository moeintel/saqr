"""Complete bounded feed parsing; never calls a model or opens a buyer case."""
import csv
import io
import json

from saqr.contracts.market_feed import FeedFormat, MarketRecord

MAX_FEED_BYTES = 350000
MAX_FEED_RECORDS = 1000
JSON_MEDIA = 'application/vnd.saqr.market-feed+json'
CSV_MEDIA = 'text/vnd.saqr.market-feed+csv'
EXTRACTOR = 'market-feed-records-v1'


class NumberToken(str):
    """The exact source number token, never a binary float."""


def distinct_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON feed field: '+key)
        result[key] = value
    return result


def _decoder():
    def reject_constant(value):
        raise ValueError('Non-finite feed number: '+value)
    return json.JSONDecoder(object_pairs_hook=distinct_object, parse_float=NumberToken,
                            parse_int=NumberToken, parse_constant=reject_constant)


def _rows(raw, format):
    if not isinstance(raw, str) or not 1 <= len(raw.encode('utf-8')) <= MAX_FEED_BYTES:
        raise ValueError('Feed exceeds the complete 350,000-byte source bound')
    if format == 'json':
        decoder = _decoder()
        data = decoder.decode(raw.removeprefix('\ufeff'))
        if not isinstance(data, list) or not 1 <= len(data) <= MAX_FEED_RECORDS:
            raise ValueError('Use a complete JSON array of 1–1,000 self-contained price records')
        offset = raw.index('[')+1
        result = []
        for value in data:
            while offset < len(raw) and raw[offset] in ' \t\r\n,':
                offset += 1
            _, end = decoder.raw_decode(raw, offset)
            if not isinstance(value, dict):
                raise ValueError('Every feed item must be an object')
            result.append((value, '['+raw[offset:end]+']'))
            offset = end
        return result
    content = raw.removeprefix('\ufeff')
    lines = content.splitlines(keepends=True)
    reader = csv.reader(io.StringIO(content, newline=''), strict=True)
    try:
        headers = next(reader)
    except StopIteration:
        raise ValueError('A CSV feed needs a header and records') from None
    if not headers or len(headers) != len(set(headers)) or any(not key for key in headers):
        raise ValueError('CSV feed headers must be nonempty and unique')
    header = ''.join(lines[:reader.line_num]); result = []
    while True:
        first = reader.line_num
        try:
            values = next(reader)
        except StopIteration:
            break
        if len(values) != len(headers):
            raise ValueError('Every CSV feed row must have exactly the declared columns')
        result.append((dict(zip(headers, values)), header+''.join(lines[first:reader.line_num])))
        if len(result) > MAX_FEED_RECORDS:
            raise ValueError('Feed exceeds the 1,000-record inspection bound')
    if not result:
        raise ValueError('The CSV feed contains no records')
    return result


def source_text(raw, format):
    """Deterministic complete readable projection of the retained source bytes.

    Field values remain literal. Generated record/pointer labels grant no source
    authority. Both this representation and the original are retained and checked.
    """
    blocks = []
    def leaves(value, path):
        if isinstance(value, dict):
            return [line for key, item in value.items() for line in leaves(item, path+'/'+key)]
        if isinstance(value, list):
            raise ValueError('Nested record arrays are outside the reviewed flat feed contract')
        if value is None:
            return [path+': null']
        if not isinstance(value, str):
            raise ValueError('Use explicit feed strings/numbers; booleans are not price facts')
        if any(ord(char) < 32 and char not in '\t\r\n' for char in value):
            raise ValueError('Feed text contains an unsupported control character')
        return [path+': '+value]
    for index, (row, _) in enumerate(_rows(raw, format), 1):
        blocks.append('Record '+str(index)+'\n'+'\n'.join(leaves(row, '')))
    text = '\n\n'.join(blocks)
    if len(text.encode()) > MAX_FEED_BYTES:
        raise ValueError('The complete readable feed exceeds its source bound')
    return text


def parse_feed(raw, specification):
    spec = FeedFormat.model_validate(specification)
    records, seen = [], set()
    for original, selected_raw in _rows(raw, spec.format):
        mapping = {spec.fields.get(key, key):key for key in MarketRecord.model_fields}
        extra_columns = {*spec.specification_fields.values(), *spec.condition_fields.values()}
        unknown = set(original) - mapping.keys() - extra_columns
        if unknown:
            raise ValueError('Unreviewed feed fields: '+', '.join(sorted(unknown)))
        values = {mapping[key]:value for key, value in original.items() if key in mapping}
        if spec.format == 'csv':
            values = {key: value if value != '' else None for key, value in values.items()}
            for key in ('specifications','additional_terms'):
                if values.get(key) is not None:
                    values[key] = _decoder().decode(values[key])
        for field, columns in [('specifications', spec.specification_fields), ('additional_terms', spec.condition_fields)]:
            if columns:
                if field in values:
                    raise ValueError('Choose an explicit aggregate or individual feed columns, not both')
                if set(columns.values()) - original.keys():
                    raise ValueError('A reviewed feed column is missing')
                values[field] = {key: (None if spec.format=='csv' and original[column]=='' else
                    str(original[column]) if isinstance(original[column],NumberToken) else original[column]) for key,column in columns.items()}
        for key in ('quantity', 'unit_price', 'record_id'):
            if isinstance(values.get(key), NumberToken):
                values[key] = str(values[key])
        if isinstance(values.get('specifications'), dict):
            values['specifications'] = {key: str(value) if isinstance(value, NumberToken) else value
                                        for key, value in values['specifications'].items()}
        record = MarketRecord.model_validate(values)
        if record.record_id in seen:
            raise ValueError('Duplicate source record ID: '+record.record_id)
        seen.add(record.record_id)
        records.append({'record':record.model_dump(mode='json'), 'raw':selected_raw,
                        'text':source_text(selected_raw, spec.format)})
    return {'records':records, 'text':source_text(raw, spec.format), 'format':spec.format}

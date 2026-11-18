import httpx
import pytest

from saqr.contracts.supplier_index import LARGE_SUPPLIER_PAGE_BYTES
from saqr.integrations.search.reader import ControlledPageReader


def public(*args, **kwargs):
    return [(2, 1, 6, "", ("93.184.216.34", 443))]


def test_admitted_supplier_page_can_use_its_larger_response_limit():
    description = 'We supply custom printed mugs for offices, schools and events across the UAE.'
    body = f'<html><body><!--{"x" * 600_000}--><article><p>{description}</p></article></body></html>'
    reader = ControlledPageReader(resolver=public, transport=httpx.MockTransport(
        lambda _: httpx.Response(200, headers={'content-type': 'text/html'}, text=body)))
    url = 'https://supplier.example.com/mugs'
    with pytest.raises(ValueError, match='bounded reading size'):
        reader.execute('direct_supplier_page', url=url)

    result = reader.execute('direct_supplier_page', url=url, max_bytes=LARGE_SUPPLIER_PAGE_BYTES)
    assert result['response_bytes'] == len(body.encode())
    assert description in result['sources'][0]['text']
    assert result['sources'][0]['original_text'] == body
    with pytest.raises(ValueError, match='applies only to an admitted supplier page'):
        reader.execute('read', url=url, max_bytes=LARGE_SUPPLIER_PAGE_BYTES)

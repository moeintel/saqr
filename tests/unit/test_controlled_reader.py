import httpx
import pytest
from saqr.contracts.supplier_index import LARGE_SUPPLIER_PAGE_BYTES
from saqr.integrations.search.reader import ControlledPageReader


def public(*a, **k): return [(2,1,6,'',('93.184.216.34',443))]


def test_private_dns_is_rejected_before_connection():
    reader=ControlledPageReader(resolver=lambda *a,**k:[(2,1,6,'',('127.0.0.1',443))],transport=httpx.MockTransport(lambda r:pytest.fail('Must not connect')))
    with pytest.raises(ValueError,match='public addresses'): reader.execute('read',url='https://supplier.example.com')


def test_redirect_observed_without_following_and_private_literal_rejected():
    calls=[]
    def respond(request): calls.append(request);return httpx.Response(302,headers={'location':'https://other.example.com/services'})
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(respond))
    result=reader.execute('read',url='https://supplier.example.com')
    assert len(calls)==1 and result['sources']==[] and result['links']==['https://other.example.com/services']
    assert calls[0].extensions['sni_hostname']=='supplier.example.com'
    reader.transport=httpx.MockTransport(lambda r:httpx.Response(302,headers={'location':'http://127.0.0.1/'}))
    with pytest.raises(ValueError): reader.execute('read',url='https://supplier.example.com')


def test_reader_preserves_negation_conditions_and_original_hash():
    text='We do not provide drone photography. Evening work requires written permission. Usage rights exclude resale.'
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(lambda r:httpx.Response(200,headers={'content-type':'text/html'},text=f'<html><body><main><h1>Conditions</h1><p>{text}</p></main></body></html>')))
    source=reader.execute('read',url='https://supplier.example.com')['sources'][0]
    assert text in source['text'] and text in source['original_text']
    assert len(source['original_hash'])==64


def test_reader_bounds_response_and_does_not_bypass_access_denial():
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(lambda r:httpx.Response(200,headers={'content-type':'text/plain'},content=b'x'*350001)))
    with pytest.raises(ValueError,match='size'):reader.execute('read',url='https://supplier.example.com')
    reader.transport=httpx.MockTransport(lambda r:httpx.Response(403))
    with pytest.raises(httpx.HTTPStatusError):reader.execute('read',url='https://supplier.example.com')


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


def test_trickled_source_cannot_extend_the_total_reading_time(monkeypatch):
    import saqr.integrations.search.reader as module
    ticks=iter([0,1,21])
    monkeypatch.setattr(module,'monotonic',lambda:next(ticks))
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(lambda r:httpx.Response(200,headers={'content-type':'text/plain'},text='Example supplier conditions remain unknown.')))
    with pytest.raises(ValueError,match='total reading time'):
        reader.execute('read',url='https://supplier.example.com')

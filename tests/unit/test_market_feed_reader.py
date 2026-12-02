import httpx
import pytest
from saqr.integrations.search.reader import ControlledPageReader

def public(*args, **kwargs):
    return [(2,1,6,"",("93.184.216.34",443))]


def test_price_feed_transport_keeps_exact_utf8_numbers_and_does_not_parse_html():
    raw='[{"unit_price":0.10000000000000001,"name":"Café"}]'.encode()
    calls=[]
    def respond(request):
        calls.append(request)
        return httpx.Response(200,headers={'content-type':'application/json'},content=raw)
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(respond))
    result=reader.execute('market_feed',url='https://supplier.example.com/prices')
    source,=result['sources']
    assert source['original_text'].encode()==raw and source['text']==source['original_text']
    assert result['response_bytes']==len(raw) and not result['links']
    assert calls[0].headers['accept']=='application/json,text/csv,text/plain'
    reader.transport=httpx.MockTransport(lambda r:httpx.Response(200,headers={'content-type':'text/html'},text='<html>login required</html>'))
    with pytest.raises(ValueError,match='different type'):reader.execute('market_feed',url='https://supplier.example.com/prices')


def test_price_feed_publisher_restriction_or_private_address_has_no_fallback():
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(lambda r:httpx.Response(200,
        headers={'content-type':'text/csv','x-robots-tag':'noai'},text='id,price\nitem,100\n')))
    with pytest.raises(ValueError,match='restricts'):reader.execute('market_feed',url='https://supplier.example.com/prices')
    reader.resolver=lambda *a,**k:[(2,1,6,'',('127.0.0.1',443))]
    reader.transport=httpx.MockTransport(lambda r:pytest.fail('Private endpoint must not be contacted'))
    with pytest.raises(ValueError,match='public addresses'):reader.execute('market_feed',url='https://supplier.example.com/prices')

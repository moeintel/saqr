import httpx
import pytest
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


def test_brave_candidate_returns_discovery_only_without_generated_answers():
    from saqr.integrations.search.brave import BraveSearchAdapter
    calls=[]
    def respond(request):
        calls.append(request)
        return httpx.Response(200,json={'web':{'results':[{'url':'https://supplier.example.com/services','title':'Studio','description':'Event photography'},{'url':'http://127.0.0.1','title':'Private','description':'Reject'}]}})
    adapter=BraveSearchAdapter('hypothetical-token',transport=httpx.MockTransport(respond))
    result=adapter.execute('search',query='event photography Abu Dhabi')
    assert len(result['sources'])==1 and result['sources'][0]['type']=='search_excerpt'
    assert len(calls)==1 and calls[0].url.params['count']=='6'
    with pytest.raises(ValueError,match='discovery only'):adapter.execute('read',url='https://supplier.example.com')


def test_trickled_source_cannot_extend_the_total_reading_time(monkeypatch):
    import saqr.integrations.search.reader as module
    ticks=iter([0,1,21])
    monkeypatch.setattr(module,'monotonic',lambda:next(ticks))
    reader=ControlledPageReader(resolver=public,transport=httpx.MockTransport(lambda r:httpx.Response(200,headers={'content-type':'text/plain'},text='Example supplier conditions remain unknown.')))
    with pytest.raises(ValueError,match='total reading time'):
        reader.execute('read',url='https://supplier.example.com')


def test_both_discovery_candidates_use_the_same_controlled_reader(repository):
    from saqr.workflows.market_research import ResearchFlow
    from saqr.integrations.search.brave import BraveSearchAdapter
    from saqr.integrations.search.tavily import TavilySearchAdapter
    for adapter in (BraveSearchAdapter('fixture'),TavilySearchAdapter('fixture')):
        assert isinstance(ResearchFlow(repository,None,adapter).reader,ControlledPageReader)

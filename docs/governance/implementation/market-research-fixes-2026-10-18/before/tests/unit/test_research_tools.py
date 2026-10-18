import httpx
import pytest
from saqr.integrations.search.tavily import TavilySearchAdapter, SearchUnavailable, public_url


@pytest.mark.parametrize('url', ['http://localhost/a', 'http://127.0.0.1', 'http://10.1.1.1', 'file:///secret', 'https://u:p@example.com', 'https://example.com:8080'])
def test_research_refuses_private_or_credentialed_urls(url):
    with pytest.raises(ValueError): public_url(url)


def test_search_disables_answer_and_automatic_expansion():
    calls = []
    def respond(request):
        import json
        calls.append(json.loads(request.content))
        return httpx.Response(200, json={'results':[{'url':'https://example.com/services','title':'Example','content':'Supplier services excerpt'}], 'usage':{'credits':1}})
    tool = TavilySearchAdapter('never-print-this', transport=httpx.MockTransport(respond))
    result = tool.execute('search', query='photography Abu Dhabi')
    assert calls[0]['include_answer'] is False
    assert calls[0]['auto_parameters'] is False
    assert result['credits'] == 1
    assert result['sources'][0]['type'] == 'search_excerpt'


def test_provider_failure_never_exposes_credentials_or_response_body():
    tool = TavilySearchAdapter('secret', transport=httpx.MockTransport(lambda request: httpx.Response(401, text='secret')))
    with pytest.raises(SearchUnavailable) as error: tool.execute('search', query='supplier')
    assert 'secret' not in str(error.value)


def test_extract_marks_real_page_and_bounds_material():
    tool = TavilySearchAdapter('secret', transport=httpx.MockTransport(lambda request: httpx.Response(200, json={'results':[{'url':'https://example.com','raw_content':'x'*15000}]})))
    result = tool.execute('read', url='https://example.com')
    assert result['sources'][0]['type'] == 'page'
    assert len(result['sources'][0]['text']) == 12000
    assert result['credits'] is None


def test_credentials_alone_do_not_release_search(monkeypatch):
    from saqr.integrations.search.tavily import configured_search, TavilySearchAdapter
    from saqr.integrations.search.replay import DisabledSearchAdapter
    monkeypatch.setenv('SAQR_SEARCH_PROVIDER','tavily')
    monkeypatch.setenv('SAQR_SEARCH_API_KEY','test-only-key')
    monkeypatch.delenv('SAQR_SEARCH_PILOT_APPROVED',raising=False)
    assert isinstance(configured_search(),DisabledSearchAdapter)
    monkeypatch.setenv('SAQR_SEARCH_PILOT_APPROVED','true')
    assert isinstance(configured_search(),TavilySearchAdapter)

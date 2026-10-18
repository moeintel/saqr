import httpx
import pytest
from saqr.integrations.search.public_web import public_url


@pytest.mark.parametrize('url', ['http://localhost/a', 'http://127.0.0.1', 'http://10.1.1.1', 'file:///secret', 'https://u:p@example.com', 'https://example.com:8080'])
def test_research_refuses_private_or_credentialed_urls(url):
    with pytest.raises(ValueError): public_url(url)

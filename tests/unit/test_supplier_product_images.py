import pytest

from saqr.integrations.search.supplier_preview import product_image


def test_product_image_supports_first_party_rendition_endpoints_and_cache_keys():
    page='<img alt="Metal Pen White" src="/web/image/product.template/12/image_512/Metal-Pen?unique=abc123">'
    assert product_image(page,'https://supplier.example/pens',terms=['pens']) == (
        'https://supplier.example/web/image/product.template/12/image_512/Metal-Pen?unique=abc123')
    page='<img alt="Metal Pens" src="/uploads/pens.webp?publisher_media=2026-01">'
    assert product_image(page,'https://supplier.example/pens',terms=['pens']).endswith('?publisher_media=2026-01')


@pytest.mark.parametrize('query',['access_token=abc','token=abc','auth_media=abc','token_cache=abc',
                                  'redirect=https://private.example/image',
                                  'url=private','unknown=abc','unique=','unique='+('a'*97)])
def test_product_image_rejects_auth_redirect_and_unknown_query_parameters(query):
    page=f'<img alt="Metal Pens" src="/uploads/pens.webp?{query}">'
    assert product_image(page,'https://supplier.example/pens',terms=['pens']) is None


def test_company_logo_and_cross_origin_photos_stay_excluded_but_logo_products_are_valid():
    page='<img alt="Supplier logo" src="/company-logo.webp"><img alt="Logo cupcakes" src="/logo-cupcakes.jpg">'
    assert product_image(page,'https://supplier.example/cupcakes',terms=['cupcakes']) == 'https://supplier.example/logo-cupcakes.jpg'
    assert product_image('<img alt="Pens" src="https://other.example/pens.jpg">',
                         'https://supplier.example/pens',terms=['pens']) is None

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


@pytest.mark.parametrize('statement',[
    'We deliver everywhere within UAE.', 'Delivery across Dubai and Abu Dhabi.',
    'Dubai delivery is available.', 'We offer shipping worldwide.',
])
def test_delivery_coverage_requires_a_place_related_to_shipping(statement):
    from saqr.integrations.search.supplier_preview import supplier_facts
    assert supplier_facts('',statement)['delivery']==statement


def test_general_production_marketing_is_not_delivery_coverage():
    from saqr.integrations.search.supplier_preview import supplier_facts
    text=('With 15+ years supplying corporate gifts in the UAE, we work from your artwork file through '
          'to a digital mockup, colour matching, production and delivery — one supplier, one quote, '
          'one point of contact.')
    assert 'delivery' not in supplier_facts('',text)
    assert 'delivery' not in supplier_facts('<footer><p>Do you deliver across UAE?</p></footer>','')


def test_image_alternative_is_distinct_bounded_and_still_first_party():
    from saqr.integrations.search.supplier_preview import product_images
    page = ('<img alt="Branded mugs" src="/uploads/mugs.jpg">'
            '<img alt="Branded mugs" src="/storage/mugs.jpg">'
            '<img alt="Ceramic mugs" src="https://cdn.example/mugs.webp">'
            '<img alt="Ceramic mugs" src="/ceramic-mugs.webp">'
            '<img alt="Coffee mugs" src="/coffee-mugs.webp">')
    assert product_images(page,'https://supplier.example/mugs',terms=['mugs']) == [
        'https://supplier.example/uploads/mugs.jpg','https://supplier.example/ceramic-mugs.webp']


def test_large_original_jpeg_downsamples_before_decoding_and_keeps_its_background():
    import base64
    from io import BytesIO
    from PIL import Image
    from saqr.integrations.search.supplier_preview import CASE_IMAGE_BYTES, photo_thumbnail
    raw=BytesIO();Image.new('RGB',(4000,4000),(242,236,224)).save(raw,format='JPEG')
    assert len(raw.getvalue())<CASE_IMAGE_BYTES
    with pytest.raises(ValueError,match='dimensions'):
        photo_thumbnail(raw.getvalue(),'image/jpeg')
    encoded=photo_thumbnail(raw.getvalue(),'image/jpeg',max_bytes=CASE_IMAGE_BYTES)
    with Image.open(BytesIO(base64.b64decode(encoded))) as photo:
        assert photo.size==(240,240)
        assert all(abs(a-b)<=4 for a,b in zip(photo.getpixel((0,0)),(242,236,224)))
    oversized=bytearray(raw.getvalue());frame=oversized.index(b'\xff\xc0')
    oversized[frame+5:frame+9]=(8000).to_bytes(2,'big')+(8001).to_bytes(2,'big')
    with pytest.raises(ValueError,match='dimensions'):
        photo_thumbnail(bytes(oversized),'image/jpeg',max_bytes=CASE_IMAGE_BYTES)
    png=BytesIO();Image.new('RGB',(4000,4000)).save(png,format='PNG')
    with pytest.raises(ValueError,match='dimensions'):
        photo_thumbnail(png.getvalue(),'image/png',max_bytes=CASE_IMAGE_BYTES)

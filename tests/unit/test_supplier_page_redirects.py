from types import SimpleNamespace

import httpx
import pytest

from saqr.integrations.search.reader import ControlledPageReader
from saqr.workflows.case_web_sources import supplier_page_url


def test_reader_reports_one_redirect_without_following_it():
    calls=[]
    def response(request):
        calls.append(request)
        return httpx.Response(301,headers={'location':'/mugs/'})
    reader=ControlledPageReader(transport=httpx.MockTransport(response),resolver=lambda *a,**k:
        [(2,1,6,'',('93.184.216.34',443))])
    result=reader.execute('direct_supplier_page',url='https://supplier.example.com/mugs')
    assert result['redirect_url']=='https://supplier.example.com/mugs/'
    assert result['response_bytes']==0 and result['sources']==[] and len(calls)==1


def test_tavily_excludes_known_public_domains_in_the_same_single_request():
    import json
    from saqr.integrations.search import tavily
    calls=[]
    def respond(request):
        calls.append(request)
        payload=json.loads(request.content)
        assert payload['exclude_domains']==['known.example.com']
        assert payload['search_depth']=='basic' and payload['max_results']==6
        return httpx.Response(200,json={'results':[{'url':'https://new.example.com/mugs','title':'New mugs'}]})
    assert tavily.search('branded mugs UAE suppliers',key='tvly-offline-test',seconds=2,
        exclude_domains=['known.example.com'],transport=httpx.MockTransport(respond))==[
            {'url':'https://new.example.com/mugs','title':'New mugs'}]
    assert len(calls)==1


def test_product_preview_prefers_declared_thumbnail_over_wide_banner():
    from saqr.integrations.search.supplier_preview import product_image
    page='''<img src="/branded-mugs-banner.png" alt="Branded mugs" width="2880" height="720">
        <img src="/ceramic-mug.png" alt="Ceramic mugs" width="400" height="400"
             srcset="/ceramic-mug-small.png 100w, /ceramic-mug-preview.png 300w, /ceramic-mug.png 1000w">'''
    assert product_image(page,'https://supplier.example.com/mugs',terms=['branded mugs'])==(
        'https://supplier.example.com/ceramic-mug-preview.png')


def test_new_case_image_bound_reads_a_large_photo_without_widening_other_reads():
    from io import BytesIO
    from random import Random
    from PIL import Image
    from saqr.integrations.search.supplier_preview import CASE_IMAGE_BYTES,MAX_IMAGE_BYTES
    output=BytesIO();Image.frombytes('RGB',(512,512),Random(0).randbytes(512*512*3)).save(output,format='PNG')
    raw=output.getvalue();assert MAX_IMAGE_BYTES<len(raw)<CASE_IMAGE_BYTES
    reader=ControlledPageReader(transport=httpx.MockTransport(lambda _:httpx.Response(
        200,headers={'content-type':'image/png'},content=raw)),resolver=lambda *a,**k:
            [(2,1,6,'',('93.184.216.34',443))])
    with pytest.raises(ValueError,match='bounded reading size'):
        reader.execute('supplier_image',url='https://supplier.example.com/mugs.png')
    result=reader.execute('supplier_image',url='https://supplier.example.com/mugs.png',max_bytes=CASE_IMAGE_BYTES)
    assert result['photo'] and result['response_bytes']==len(raw)
    with pytest.raises(ValueError,match='applies only'):
        reader.execute('read',url='https://supplier.example.com/mugs.png',max_bytes=CASE_IMAGE_BYTES)


@pytest.mark.parametrize('chain,expected',[
    (['https://supplier.example.com/mugs','https://supplier.example.com/mugs/'],True),
    (['https://supplier.example.com/mugs','https://supplier.example.com/mugs/','https://supplier.example.com/shop/mugs'],True),
    (['https://supplier.example.com/mugs']*2,False),
    (['https://supplier.example.com/mugs','https://other.example.com/mugs'],False),
    (['https://supplier.example.com/mugs','http://supplier.example.com/mugs/'],False),
    (['https://supplier.example.com/mugs','https://supplier.example.com/one','https://supplier.example.com/two','https://supplier.example.com/three'],False),
    (['https://supplier.example.com/mugs',{}],False),
])
def test_canonical_supplier_chain_keeps_the_original_origin_and_two_hop_bound(chain,expected):
    profile=SimpleNamespace(seed_urls=['https://supplier.example.com/mugs'])
    assert supplier_page_url(profile,chain[-1],chain) is expected

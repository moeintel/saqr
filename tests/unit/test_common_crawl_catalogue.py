import pytest
from saqr.integrations.search import common_crawl_catalogue as c
from saqr.integrations.search.common_crawl import records
from saqr.contracts.supplier_index import AutomaticDiscovery


def test_sorted_range_seek_handles_window_and_predecessor_boundaries():
    lines=[f'{suffix},brand-{i:06d})/ 20250101000000\tcdx-00000.gz\t{i*100}\t100\t{i}\n'.encode() for suffix in ('aa','ae','com','net') for i in range(1800)]
    data=b''.join(lines)
    for target in ('ae,','ae-','com,','com-','zz,'):
        expected=0
        for line in lines:
            if line.split(b' ',1)[0].decode()>=target:break
            expected+=len(line)
        seek={'target':target,'low':0,'high':len(data)}
        for _ in range(80):
            start,length=c.seek_request(seek,len(data));result=c.seek_result(seek,data[start:start+length],start,len(data))
            if 'position' in result:break
            seek=result
        else:pytest.fail('Seek did not converge')
        assert result['position']==expected


@pytest.mark.parametrize('url,kind',[
 ('https://evil.example.com/collinfo.json','releases'),
 ('https://data.commoncrawl.org/cc-index/collections/CC-MAIN-2025-01/indexes/../../evil.gz','cdx'),
 ('https://data.commoncrawl.org/crawl-data/CC-MAIN-2025-01/segments/a/warc/b.warc.gz?x=1','archive'),
 ('http://data.commoncrawl.org/cc-index/collections/CC-MAIN-2025-01/indexes/cluster.idx','summary')])
def test_catalogue_transport_rejects_untrusted_metadata_paths(url,kind):
    with pytest.raises(ValueError):c.collection_url(url,kind)


def test_sampling_is_stable_and_includes_keyword_free_companies():
    recipe=AutomaticDiscovery(companies=5)
    rows=[{'company':f'company-{i}.com','hinted':i<5,'score':10 if i<5 else 0,'captured_at':'2025-01-01','target':f'https://company-{i}.com/'} for i in range(8)]
    selected=c.select_candidates(rows,recipe,'frozen')
    assert selected==c.select_candidates(list(reversed(rows)),recipe,'frozen')
    assert len(selected)==5 and any(not r['hinted'] for r in selected)
    assert c.sample_points(100,100000,8,'frozen')==c.sample_points(100,100000,8,'frozen')


def test_archive_record_cap_counts_nonmatching_records():
    from test_supplier_index import warc
    with pytest.raises(ValueError,match='record allowance'):list(records(warc('Irrelevant public text has enough characters.')*3,terms=['photography'],max_records=2))


def test_summary_rejects_huge_lines_and_invalid_block_ranges():
    with pytest.raises(ValueError):c.summary_lines(b'a'*20000+b'\n')
    with pytest.raises(ValueError):c.summary_lines(b'ae,a)/ 20250101000000\tcdx-00000.gz\t0\t9223372036854775808\t1\n')
    rows=c.summary_lines(b'ae,a)/ 20250101000000\tcdx-00000.gz\t0\t9999999\t1\n')
    assert rows[0]['length']==9999999
    with pytest.raises(ValueError,match='Compressed catalogue block'):c.captures(b'x'*(c.BLOCK_LIMIT+1),'CC-MAIN-2025-01',AutomaticDiscovery())


def test_robots_capture_is_counted_and_not_admitted_as_supplier_archive():
    import gzip,json
    row={'url':'https://studio.ae/robots.txt','status':'200','mime':'text/plain',
         'filename':'crawl-data/CC-MAIN-2025-01/segments/fixture/robotstxt/robots.warc.gz','offset':'0','length':'100'}
    raw=gzip.compress(('ae,studio)/robots.txt 20250101000000 '+json.dumps(row)+'\n').encode())
    candidates,count=c.captures(raw,'CC-MAIN-2025-01',AutomaticDiscovery())
    assert candidates==[] and count==1


def test_idn_normalization_and_company_caps_use_offline_suffix_data():
    assert c.collection_url('https://bücher.com/path?item=1#part','page')=='https://xn--bcher-kva.com/path?item=1'
    assert c.company_key('https://a.studio.co.uk/')=='studio.co.uk'
    assert c.company_key('https://b.studio.co.uk/')=='studio.co.uk'


def test_archive_selection_checks_target_date_and_payload_digest():
    from test_automatic_supplier_discovery import warc_response,STAMP
    raw=warc_response('https://acme.com/',b'<main><p>Acme offers event photography serving Dubai for corporate conferences and celebrations.</p></main>')
    expected={'target':'https://other.com/','captured_at':STAMP}
    with pytest.raises(ValueError,match='target or capture date'):list(records(raw,terms=['photography'],expected=expected))
    expected['target']='https://acme.com/';expected['payload_sha1_base32']='A'*32
    with pytest.raises(ValueError,match='digest'):list(records(raw,terms=['photography'],expected=expected))


def test_compressed_archived_http_content_is_decoded_with_original_date():
    from test_automatic_supplier_discovery import warc_response,STAMP,page
    raw=warc_response('https://acme.com/',page('Acme'),encoding='gzip')
    rows=list(records(raw,terms=['photography'],expected={'target':'https://acme.com/','captured_at':STAMP}))
    assert 'photography' in rows[0]['text'] and rows[0]['captured_at']==STAMP
    assert 'checked_at' not in rows[0]


def test_archive_rejects_truncated_body_before_decoding():
    from test_supplier_index import warc
    raw=warc('Example photography source with useful wording.')[:-15]
    with pytest.raises(ValueError,match='Truncated'):list(records(raw,terms=['photography']))


def test_collection_range_transport_rejects_ignored_range_without_reading_body(monkeypatch):
    import socket,httpx
    from saqr.integrations.search.reader import _collection_request
    original=httpx.Client;read=[]
    class Body(httpx.SyncByteStream):
        def __iter__(self):read.append(True);yield b'x'*10000
    transport=httpx.MockTransport(lambda req:httpx.Response(200,stream=Body(),request=req))
    monkeypatch.setattr(httpx,'Client',lambda **kwargs:original(transport=transport,**kwargs))
    monkeypatch.setattr(socket,'getaddrinfo',lambda *a,**k:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))])
    with pytest.raises(ValueError,match='range response'):
        _collection_request({'kind':'summary','url':c.catalogue_url('CC-MAIN-2025-01'),'offset':0,'length':1,'max_bytes':1})
    assert not read


def test_collection_process_is_killed_when_memory_cutoff_is_observed(monkeypatch):
    import subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123
        killed=False
        def communicate(self,*args,**kwargs):
            if self.killed:return (b'',b'')
            raise subprocess.TimeoutExpired('fixture',.25)
        def kill(self):self.killed=True
    process=Process()
    monkeypatch.setattr(reader.sys,'platform','darwin')
    monkeypatch.setattr(reader.subprocess,'run',lambda *a,**k:type('Result',(),{'stdout':'600000'})())
    with pytest.raises(ValueError,match='512 MiB'):reader._communicate_collection(process,b'{}')
    assert process.killed


def test_chunked_http_payload_and_actual_digest_verification():
    from io import BytesIO
    from warcio.warcwriter import WARCWriter
    from warcio.statusandheaders import StatusAndHeaders
    from test_automatic_supplier_discovery import STAMP,page
    body=page('Acme');chunked=f'{len(body):X}\r\n'.encode()+body+b'\r\n0\r\n\r\n'
    output=BytesIO();writer=WARCWriter(output,gzip=False)
    record=writer.create_warc_record('https://acme.com/','response',payload=BytesIO(chunked),http_headers=StatusAndHeaders('200 OK',[('Content-Type','text/html'),('Transfer-Encoding','chunked')],protocol='HTTP/1.1'),warc_headers_dict={'WARC-Date':STAMP})
    writer.write_record(record);raw=output.getvalue();digest=record.rec_headers.get_header('WARC-Payload-Digest').split(':',1)[1]
    expected={'target':'https://acme.com/','captured_at':STAMP,'payload_sha1_base32':digest}
    assert 'event photography' in list(records(raw,terms=['photography'],expected=expected))[0]['text']
    with pytest.raises(Exception,match='digest'):
        list(records(raw.replace(b'event photography',b'event photographx'),terms=['photography'],expected=expected))


def test_revisit_capture_is_rejected_and_expansion_is_bounded():
    from test_supplier_index import warc
    from test_automatic_supplier_discovery import STAMP
    raw=warc('A long public photography statement serving Dubai.').replace(b'WARC-Type: conversion',b'WARC-Type: revisit')
    with pytest.raises(ValueError,match='unsupported record type'):
        list(records(raw,terms=['photography'],expected={'target':'https://unknown.example.com/services','captured_at':STAMP}))
    import gzip
    with pytest.raises(ValueError,match='Expanded catalogue block'):
        c.captures(gzip.compress(b'x'*9000000),'CC-MAIN-2025-01',AutomaticDiscovery())


def test_failed_memory_measurement_kills_collection_child(monkeypatch):
    import subprocess
    import saqr.integrations.search.reader as reader
    class Process:
        pid=123;killed=False
        def communicate(self,*args,**kwargs):
            if self.killed:return b'',b''
            raise subprocess.TimeoutExpired('fixture',.25)
        def kill(self):self.killed=True
        def poll(self):return None
    process=Process();monkeypatch.setattr(reader.sys,'platform','darwin')
    monkeypatch.setattr(reader.subprocess,'run',lambda *a,**k:type('Result',(),{'stdout':'invalid measurement'})())
    with pytest.raises(ValueError,match='child stopped'):reader._communicate_collection(process,b'{}')
    assert process.killed


@pytest.mark.parametrize('status',[429,503,404])
def test_range_error_preserves_status_headers_without_consuming_body(monkeypatch,status):
    import socket,httpx
    from saqr.integrations.search.reader import _collection_request
    original=httpx.Client;read=[]
    class Body(httpx.SyncByteStream):
        def __iter__(self):read.append(True);yield b'x'*10000
    transport=httpx.MockTransport(lambda req:httpx.Response(status,headers={'retry-after':'7'},stream=Body(),request=req))
    monkeypatch.setattr(httpx,'Client',lambda **kwargs:original(transport=transport,**kwargs))
    monkeypatch.setattr(socket,'getaddrinfo',lambda *a,**k:[(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))])
    result=_collection_request({'kind':'summary','url':c.catalogue_url('CC-MAIN-2025-01'),'offset':0,'length':1,'max_bytes':1})
    assert result['status']==status and result['headers']['retry-after']=='7' and result['body']==''
    assert not read

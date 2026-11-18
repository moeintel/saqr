"""Canonical supplier URLs remain separate, accounted reads under one case grant."""
from datetime import UTC, datetime, timedelta

import pytest

from saqr.storage.database import json_text, read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows import supplier_collection
from test_research_chat import prepare_case


def run_redirect_case(client, monkeypatch, tmp_path, *, cap=10, target='canonical', empty=False):
    _, actor = prepare_case(client, monkeypatch)
    database = client.app.state.database
    row = database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(row['config_json'])
    config['integrations']['supplier_index']['case_online_sources']=config['integrations']['supplier_index']['sources']
    config['integrations']['supplier_index'].update(
        collection=True, live_approved=True, case_online_collection=True, case_web_pages=True,
        budget_window='offline-redirects',permission_basis='Synthetic finite collection permission',
        maintenance_budget_aed='0.03',
        case_zero_cost_pages=True, request_cost_aed='0.01', mib_cost_aed='0.01',
        automatic_discovery={'public_site_rule':'public_sites_with_exceptions',
                             'public_site_basis':'Synthetic public supplier policy'},
    )
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config),row['id']))
    key=tmp_path/'tavily-key'; key.write_text('tvly-offline-redirect-test'); key.chmod(0o600)
    monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE',str(key))
    # Only host-spacing waits are shortened for the injected offline reader.
    monkeypatch.setattr(supplier_collection,'later',lambda seconds:
        (datetime.now(UTC)+timedelta(seconds=seconds if seconds>2 else -1)).isoformat())
    from saqr.workflows.research_web_search import tavily
    page='https://mugs.example.net/mugs'; canonical=page+'/'; photo='https://mugs.example.net/mugs.webp'
    calls=[]
    def search(*args,**kwargs):
        assert not calls
        state=database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case_id,))
        assert set(read_json(state['state_json'])['report_retrieval']['pools'])=={'saved_case','internal_directory','public_index'}
        return [{'url':page,'title':'Custom mugs'}]
    monkeypatch.setattr(tavily,'search',search)
    class Reader:
        def execute(self,kind,*,url,**kwargs):
            calls.append((kind,url))
            if kind=='robots': return {'sources':[{'text':'User-agent: *\nAllow: /'}],'response_bytes':22}
            if kind=='supplier_image':
                assert url==photo
                return {'photo':'offline-photo=','response_bytes':8}
            if empty:return {'sources':[],'links':[],'response_bytes':0}
            if url==page:
                destination={'canonical':canonical,'cross_origin':'https://other.example.net/mugs',
                             'restricted':'https://mugs.example.net/login'}[target]
                return {'sources':[],'links':[destination],'redirect_url':destination,'response_bytes':0}
            assert url==canonical
            markup=('<h1>Custom branded mugs</h1><img src="/mugs.webp" alt="Custom branded mugs">'
                    '<p>Address: Al Quoz, Dubai</p>'
                    '<script type="application/ld+json">{"@type":"Product","name":"Custom branded mugs",'
                    '"offers":{"@type":"Offer","priceCurrency":"AED","price":"12.50"}}</script>'
                    '<!--'+'x'*600_000+'-->')
            return {'sources':[{'url':url,'title':'Mug Studio','supplier_name':'Mug Studio',
                    'supplier_website':'https://mugs.example.net/',
                    'text':'Mug Studio supplies custom branded mugs.\nAddress: Al Quoz, Dubai.\nDelivery across the UAE.',
                    'original_text':markup}],'response_bytes':len(markup.encode())}
    client.app.state.online_collection_reader=Reader()
    case_id=client.post('/api/sourcing-tasks',json={'goal':'I need branded mugs','request_key':'redirect-case',
        'entry_intent':'specialist_task','entry_capability':'research'}).raise_for_status().json()['id']
    base='/api/cases/'+case_id
    current=client.get(base).raise_for_status().json()
    client.put(base+'/authority',json={'expected_version':current['active_authority_version'],
        'reason':'Check public supplier pages within one finite zero-cost grant',
        'mandate':{**current['mandate'],'public_research':{'discover_web':True,'max_requests':cap,'minutes':2,'max_cost_aed':'0'}},
        'completion':current['completion']}).raise_for_status()
    setup=client.post(base+'/agents/research/chat/reply',json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
    client.post(base+'/agents/research/chat/start',json={'expected_basis':setup['basis'],
        'terms_confirmed':False,'saved_records_only':True}).raise_for_status()
    current=client.get(base).raise_for_status().json()
    job=database.fetch_one("SELECT * FROM index_jobs WHERE source_id LIKE 'case-web-%'")
    assert not current['messages'] and not database.fetch_one('SELECT 1 FROM outbox')
    assert current['mandate']['public_research']['max_cost_aed']=='0'
    return current,dict(job),calls,page,canonical,photo


def test_canonical_supplier_page_is_indexed_with_its_photo_and_reused(client,monkeypatch,tmp_path):
    current,job,calls,page,canonical,photo=run_redirect_case(client,monkeypatch,tmp_path)
    assert job['status']=='completed',job['reason']
    usage=read_json(job['usage_json'])
    assert usage['requests']==4 and usage['published']==1
    assert usage['cost_aed']==usage['reserved_cost_aed']=='0'
    lead,=current['research_online']['sources']
    assert lead['url']==canonical
    assert lead['comparison']['photo']=={'url':photo,'webp':'offline-photo='}
    assert lead['comparison']['price']=='AED 12.50 (listed offer)'
    assert 'Dubai' in lead['comparison']['area']
    assert 'UAE' in lead['comparison']['delivery']
    database=client.app.state.database
    document=database.fetch_one('SELECT document_json FROM index_documents WHERE id=?',(lead['document_id'],))
    assert read_json(document['document_json'])['discovery']['page_redirect_chain']==[page,canonical]
    from saqr.workflows.research_online import _saved_documents
    index=SupplierIndex(database);profile=index.profile(job['source_id'])
    assert _saved_documents(database,[profile],require_comparison_photo=True)=={profile.id:lead['document_id']}
    assert [hit['url'] for hit in index.search('mugs',category='Public supplier discovery',area='UAE')]==[canonical]
    assert len(calls)==4 and current['research_web_search']['requests']==1


@pytest.mark.parametrize('target',['cross_origin','restricted'])
def test_supplier_redirect_cannot_expand_the_origin_or_read_private_paths(client,monkeypatch,tmp_path,target):
    current,job,calls,*_=run_redirect_case(client,monkeypatch,tmp_path,target=target)
    assert job['status']=='partial' and 'redirect' in job['reason']
    assert len(calls)==2 and read_json(job['usage_json'])['published']==0
    assert current['research_online']['sources']==[]
    assert 'Redirect' in current['research_online']['run_history'][0]['reason']


def test_redirect_and_photo_share_the_original_case_request_cap(client,monkeypatch,tmp_path):
    current,job,calls,*_=run_redirect_case(client,monkeypatch,tmp_path,cap=4)
    assert job['status']=='partial'
    assert len(calls)==3 and current['research_web_search']['requests']==1
    assert all(kind!='supplier_image' for kind,_ in calls)
    assert current['research_online']['sources'][0]['comparison'].get('photo') is None
    assert read_json(job['usage_json'])['cost_aed']=='0'


def test_empty_supplier_read_is_not_reported_as_completed(client,monkeypatch,tmp_path):
    current,job,calls,*_=run_redirect_case(client,monkeypatch,tmp_path,empty=True)
    assert job['status']=='partial' and 'no readable evidence' in job['reason']
    assert len(calls)==2 and current['research_online']['sources']==[]


def test_new_search_excludes_only_checked_public_suppliers_after_saved_matches(client,monkeypatch,tmp_path):
    run_redirect_case(client,monkeypatch,tmp_path)
    from saqr.workflows.research_web_search import tavily
    calls=[]
    def discover(query,**kwargs):
        saved=client.app.state.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case_id,))
        assert read_json(saved['state_json'])['report_retrieval']['pools']['public_index']['status']=='results'
        calls.append(kwargs['exclude_domains'])
        return []
    monkeypatch.setattr(tavily,'search',discover)
    case_id=client.post('/api/sourcing-tasks',json={'goal':'I need branded mugs','request_key':'saved-then-new-domains',
        'entry_intent':'specialist_task','entry_capability':'research'}).raise_for_status().json()['id']
    base='/api/cases/'+case_id
    setup=client.post(base+'/agents/research/chat/reply',json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
    client.post(base+'/agents/research/chat/start',json={'expected_basis':setup['basis'],
        'terms_confirmed':False,'saved_records_only':True}).raise_for_status()
    current=client.get(base).raise_for_status().json()
    assert current['research']['report']['suppliers'][0]['name']=='Mug Studio'
    client.put(base+'/authority',json={'expected_version':current['active_authority_version'],
        'reason':'Find additional public suppliers after the saved checkpoint',
        'mandate':{**current['mandate'],'public_research':{'discover_web':True,'max_requests':10,'minutes':2,'max_cost_aed':'0'}},
        'completion':current['completion']}).raise_for_status()
    assert calls==[['mugs.example.net']]
    assert not client.app.state.database.fetch_one('SELECT 1 FROM outbox')

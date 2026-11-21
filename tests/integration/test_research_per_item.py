"""One native case, one saved checkpoint, item-specific public pages and one shared allowance."""
from uuid import uuid4

import pytest

from saqr.storage.database import json_text, read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.research_web_search import tavily
from test_research_chat import prepare_case
from test_specialist_continuity import chat, offline_model

WORDING = 'I have upcoming events and we need urgent branded cupcakes, pens, and shirts.'
ITEMS = ['branded cupcakes', 'pens', 'shirts']


def buying_case(client, monkeypatch):
    offline_model(client, monkeypatch, intent='sourcing',
                  search_subject='branded cupcakes pens and shirts', search_items=ITEMS)
    thread = chat(client, 'hey').raise_for_status().json()['conversation']['id']
    reply = chat(client, WORDING, thread, terms_confirmed=True, use_model=True).raise_for_status().json()
    assert reply['search_items'] == ITEMS
    case = client.post('/api/sourcing-tasks', json={'goal': WORDING, 'request_key': str(uuid4()),
        'entry_intent': 'specialist_task', 'entry_capability': 'research',
        'retain_conversation': True, 'conversation_id': thread}).raise_for_status().json()
    assert case['description'] == WORDING
    assert case['specialist_chats']['research']['id'] == thread
    return case


@pytest.mark.parametrize('requests', [2, 20])
def test_per_item_saved_first_search_collection_photos_and_shared_cap(client, monkeypatch, tmp_path, requests):
    prepare_case(client, monkeypatch)
    database = client.app.state.database
    active = database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    config['integrations']['supplier_index'].update(
        collection=True, live_approved=True, case_online_collection=True, case_web_pages=True,
        budget_window='offline-per-item', maintenance_budget_aed='0.03',
        case_zero_cost_pages=True, request_cost_aed='0.001', mib_cost_aed='0.01',
        permission_basis='Offline per-item supplier-page test',
        case_online_sources=config['integrations']['supplier_index']['sources'],
        automatic_discovery={'public_site_rule':'public_sites_with_exceptions',
                             'public_site_basis':'Offline reviewed public page rule'})
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), active['id']))
    key = tmp_path/'key';key.write_text('tvly-offline-per-item');key.chmod(0o600)
    monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE', str(key))
    searched, reads = [], []
    current_id = None
    expected_saved = 'zero'

    def search(query, **_):
        state = read_json(database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',
                                            (current_id,))['state_json'])
        pools = state['report_retrieval']['pools']
        assert all(pools[pool]['status'] in {'zero','results'} for pool in ('saved_case','internal_directory','public_index'))
        assert pools['public_index']['status'] == expected_saved
        searched.append(query)
        item = next(word for word in ('cupcakes','pens','shirts') if word in query)
        version = 0 if item == 'pens' else len(searched)//4
        return [{'title': 'Synthetic '+item, 'url': f'https://{item}{version}.example.net/{item}'}]

    class Reader:
        def execute(self, kind, *, url, **_):
            reads.append((kind,url))
            if kind == 'robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}],'response_bytes':22}
            if kind == 'supplier_image':
                return {'photo':'YWJjZA==','response_bytes':8}
            item = url.rsplit('/',1)[-1]
            text=f'Our company offers branded {item} for teams and business events.\nOur office is based in Dubai.\nWe deliver across the UAE.\nFrom AED 12 per piece.'
            markup=f'<h1>Branded {item}</h1><img src="/{item}.webp" alt="Branded {item}"><address>Dubai, UAE</address>'
            return {'sources':[{'url':url,'title':f'Branded {item}','text':text,'original_text':markup}],
                    'response_bytes':len(markup.encode())}

    monkeypatch.setattr(tavily,'search',search)
    client.app.state.online_collection_reader=Reader()
    case=buying_case(client,monkeypatch);current_id=case['id'];base='/api/cases/'+current_id
    if requests==2:
        client.put(base+'/authority',json={'expected_version':case['active_authority_version'],
            'reason':'Deliberately restrict the shared cap below the item count',
            'mandate':{**case['mandate'],'public_research':{'discover_web':True,'max_requests':2,
                        'minutes':5,'max_cost_aed':'0'}},'completion':case['completion']}).raise_for_status()
    else:
        assert case['mandate']['public_research']=={'discover_web':True,'max_requests':20,'minutes':30,'max_cost_aed':'0'}
    setup=client.post(base+'/agents/research/chat/reply',json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
    client.post(base+'/agents/research/chat/start',json={'expected_basis':setup['basis'],
                'terms_confirmed':False,'saved_records_only':True}).raise_for_status()
    result=client.get(base).raise_for_status().json()
    if requests==2:
        assert result['research_web_search']['status']=='insufficient_requests'
        assert not searched and not reads
        return
    assert searched==['branded cupcakes UAE custom logo suppliers','branded pens UAE custom logo suppliers',
                      'branded shirts UAE custom logo suppliers']
    assert result['research_web_search']['requests']==3
    assert result['research_online']['status']=='completed',result['research_online']
    sources=result['research_online']['sources']
    assert {source['item'] for source in sources}=={'branded cupcakes','branded pens','branded shirts'}
    for source in sources:
        assert source['comparison']['photo']['webp']=='YWJjZA=='
        assert source['comparison']['area']=='Our office is based in Dubai.'
        assert source['comparison']['delivery']=='We deliver across the UAE.'
        assert source['comparison']['price']=='From AED 12 / piece'
    assert len(reads)+len(searched)==12 <= requests
    assert not database.fetch_all('SELECT * FROM outbox')
    assert len(result['specialist_chats'])==1
    # The normal follow-up reads these exact current pages, even with a zero paid-AI
    # budget. It neither reruns acquisition nor treats public leads as qualified.
    old_reads, old_searches = list(reads), list(searched)
    thread = result['specialist_chats']['research']['id']
    answer = chat(client, 'which supplier is best for each item?', thread, case_id=current_id).raise_for_status().json()
    assert answer['provider'] == 'local' and answer['shareable'] is False
    assert answer['conversation']['id'] == thread
    for item in ('branded cupcakes', 'branded pens', 'branded shirts'):
        assert f'**{item}**' in answer['reply']
    assert answer['reply'].count('From AED 12 / piece') == 3
    assert 'not a proven best supplier' in answer['reply']
    assert reads == old_reads and searched == old_searches
    assert not database.fetch_all('SELECT * FROM outbox')
    # A later case must find each item in the saved index before any new online call.
    # Simulate a retained page whose original image result is unavailable.
    database.execute("UPDATE index_urls SET result_json=json_remove(result_json,'$.photo_webp') WHERE url=?",
                     ('https://pens0.example.net/pens.webp',))
    expected_saved='results'
    later=buying_case(client,monkeypatch);current_id=later['id'];base='/api/cases/'+current_id
    setup=client.post(base+'/agents/research/chat/reply',json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
    client.post(base+'/agents/research/chat/start',json={'expected_basis':setup['basis'],
                'terms_confirmed':False,'saved_records_only':True}).raise_for_status()
    receipt=client.get(base).json()['research']['state']['report_retrieval']
    assert receipt['pools']['public_index']['status']=='results'
    assert len(receipt['context_selection'])==3
    assert len(searched)==6
    assert reads.count(('direct_supplier_page','https://pens0.example.net/pens')) == 2
    later=client.get(base).raise_for_status().json()
    assert all(source['comparison'].get('photo') for source in later['research_online']['sources'])
    assert not database.fetch_all('SELECT * FROM outbox')

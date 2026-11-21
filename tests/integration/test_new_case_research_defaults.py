"""New buyer cases share finite Research defaults, never supplier-send authority."""
from uuid import uuid4

import pytest

from saqr.contracts.goal_first import RESEARCH_DEFAULTS_VERSION, default_public_research
from saqr.storage.database import json_text, read_json
from saqr.workflows.research_web_search import tavily
from test_goal_first_intake import enable
from test_research_chat import prepare_case
from test_specialist_continuity import chat


def create(client, capability='research', goal='i need a rtx gpu'):
    thread = chat(client, 'hey', capability=capability).raise_for_status().json()['conversation']['id']
    payload = {'goal':goal, 'request_key':str(uuid4()), 'entry_intent':'specialist_task',
               'entry_capability':capability, 'retain_conversation':True, 'conversation_id':thread}
    result = client.post('/api/sourcing-tasks', json=payload).raise_for_status().json()
    return result, payload


@pytest.mark.parametrize('capability', ['brief','research','qualification','comparison','outreach'])
def test_all_native_new_case_entries_persist_the_same_defaults_atomically(client, capability):
    enable(client)
    view, payload = create(client, capability)
    db = client.app.state.database
    expected = {'discover_web':True,'max_requests':20,'minutes':30,'max_cost_aed':'0'}
    assert view['mandate']['public_research'] == expected == default_public_research()
    assert view['mandate']['operating_budget'] == '0'
    assert view['mandate']['allowed_actions'] == view['mandate']['allowed_recipients'] == []
    assert view['mandate']['purchase_authority'] is False
    assert view['goal_first']['authority_state'] == 'research_only'
    authority = db.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(view['id'],))
    assert len(authority) == 1 and authority[0]['version'] == 1
    assert read_json(authority[0]['mandate_json']) == view['mandate']
    receipt = db.fetch_one("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='sourcing_goal_saved'",(view['id'],))
    assert read_json(receipt['detail_json'])['research_defaults'] == {'version':RESEARCH_DEFAULTS_VERSION,'limits':expected}
    assert client.post('/api/sourcing-tasks',json=payload).json()['id'] == view['id']
    assert db.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(view['id'],)) == authority
    for table in ('model_calls','index_jobs','provider_data_approvals','outbox'):
        assert not db.fetch_all('SELECT * FROM '+table)


def test_reopening_or_replaying_creation_preserves_an_explicit_research_opt_out(client):
    enable(client)
    view, payload = create(client)
    base = '/api/cases/'+view['id']
    response = client.put(base+'/authority',json={'expected_version':1,'reason':'Buyer disabled online research',
        'mandate':{**view['mandate'],'public_research':None},'completion':view['completion']}).raise_for_status().json()
    before = client.app.state.database.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(view['id'],))
    reopened = client.post('/api/sourcing-tasks',json=payload).raise_for_status().json()
    assert not reopened['mandate'].get('public_research')
    assert reopened['active_authority_version'] == response['authority_version']
    assert client.app.state.database.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(view['id'],)) == before


def configure_pages(client, monkeypatch, tmp_path):
    prepare_case(client, monkeypatch)
    db = client.app.state.database
    active = db.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    config['integrations']['supplier_index'].update(collection=True,live_approved=True,
        case_online_collection=True,case_web_pages=True,case_zero_cost_pages=True,
        budget_window='offline-new-defaults',maintenance_budget_aed='0.03',
        request_cost_aed='0.001',mib_cost_aed='0.01',permission_basis='Synthetic offline page permission',
        case_online_sources=config['integrations']['supplier_index']['sources'],
        automatic_discovery={'public_site_rule':'public_sites_with_exceptions','public_site_basis':'Synthetic offline page rule'})
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),active['id']))
    key = tmp_path/'search-key'; key.write_text('tvly-offline-new-defaults'); key.chmod(0o600)
    monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE',str(key))
    return db


def start_saved(client, case_id):
    route = '/api/cases/'+case_id+'/agents/research/chat'
    setup = client.post(route+'/reply',json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
    client.post(route+'/start',json={'expected_basis':setup['basis'], 'terms_confirmed':False,
                                   'saved_records_only':True}).raise_for_status()
    return client.get('/api/cases/'+case_id).raise_for_status().json()


def test_fresh_rtx_cases_check_saved_first_then_new_pages_at_zero_without_a_limit_save(client, monkeypatch, tmp_path):
    db = configure_pages(client, monkeypatch, tmp_path)
    searches, reads = [], []
    current_id, expected_saved = None, 'zero'

    def search(query, **kwargs):
        state = read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(current_id,))['state_json'])
        pools = state['report_retrieval']['pools']
        assert pools['public_index']['status'] == expected_saved
        assert all(pools[key]['status'] in {'zero','results'} for key in ('saved_case','internal_directory'))
        searches.append((query,kwargs.get('exclude_domains')))
        return [{'title':'Example RTX GPU supplier','url':f'https://gpu{len(searches)}.example.net/rtx-gpu'}]

    class Reader:
        def execute(self, kind, *, url, **_):
            reads.append((kind,url))
            if kind == 'robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}],'response_bytes':22}
            if kind == 'supplier_image':
                return {'photo':'YWJjZA==','response_bytes':8}
            text = 'Example Hardware supplies RTX GPU graphics cards for workstations.\nOur office is based in Dubai.\nWe deliver across the UAE.\nFrom AED 1200 per piece.'
            markup = '<h1>RTX GPU graphics cards</h1><img itemprop="image" src="/rtx.webp" alt="RTX GPU product"><address>Dubai, UAE</address>'
            return {'sources':[{'url':url,'title':'RTX GPU graphics cards','text':text,'original_text':markup}],
                    'response_bytes':len(markup.encode())}

    monkeypatch.setattr(tavily,'search',search)
    client.app.state.online_collection_reader = Reader()
    for expected_saved in ('zero','results'):
        view, payload = create(client); current_id = view['id']
        assert view['mandate']['public_research'] == default_public_research()
        assert view['research'] is None
        before = len(searches)
        result = start_saved(client,current_id)
        assert len(searches) == before+1
        assert result['research_web_search']['status'] == 'completed',result['research_web_search']
        assert result['research_online']['status'] == 'completed',result['research_online']
        source = next(source for source in result['research_online']['sources'] if source['url'].startswith(f'https://gpu{len(searches)}.'))
        assert source['comparison']['photo']['webp'] == 'YWJjZA=='
        assert source['comparison']['area'] == 'Our office is based in Dubai.'
        assert source['comparison']['delivery'] == 'We deliver across the UAE.'
        assert source['comparison']['price'] == 'From AED 1200 / piece'
        assert result['operating_budget']['limit_aed'] == '0'
        assert result['active_authority_version'] == 1
        assert result['specialist_chats']['research']['id'] == view['specialist_chats']['research']['id']
        assert result['mandate']['public_research'] == view['mandate']['public_research']
        receipt = db.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(current_id,))
        assert len(receipt) == 1
        client.post('/api/sourcing-tasks',json=payload).raise_for_status()
        assert len(searches) == before+1
        assert db.fetch_all('SELECT * FROM authority_versions WHERE case_id=?',(current_id,)) == receipt
    assert all('rtx gpu' in query.casefold() for query,_ in searches)
    assert len(searches)+len(reads) <= 20
    for table in ('model_calls','provider_data_approvals','outbox'):
        assert not db.fetch_all('SELECT * FROM '+table)


def test_default_permission_does_not_override_a_saved_only_source_instruction(client, monkeypatch, tmp_path):
    db = configure_pages(client,monkeypatch,tmp_path)
    def forbidden(*_,**__):
        pytest.fail('A saved-only request must not search the web')
    monkeypatch.setattr(tavily,'search',forbidden)
    view,_ = create(client,goal='Find RTX GPU suppliers using only our saved records')
    result = start_saved(client,view['id'])
    assert result['research']['state']['report_retrieval']['pools']['public_index']['status'] == 'zero'
    assert not db.fetch_all('SELECT * FROM index_jobs')
    assert not db.fetch_all('SELECT * FROM outbox')


def test_creation_replay_cannot_renew_the_original_default_public_window(client, monkeypatch, tmp_path):
    db = configure_pages(client,monkeypatch,tmp_path)
    view,payload = create(client)
    old = '2026-01-01T00:00:00+00:00'
    db.execute('UPDATE authority_versions SET created_at=? WHERE case_id=?',(old,view['id']))
    def forbidden(*_,**__):
        pytest.fail('Creation replay must not renew an expired public allowance')
    monkeypatch.setattr(tavily,'search',forbidden)
    client.post('/api/sourcing-tasks',json=payload).raise_for_status()
    result = start_saved(client,view['id'])
    assert result['research_web_search']['status'] == 'expired'
    assert db.fetch_one('SELECT created_at FROM authority_versions WHERE case_id=?',(view['id'],))['created_at'] == old
    assert not db.fetch_all('SELECT * FROM index_jobs')

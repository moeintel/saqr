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


def setup_discovery(client, monkeypatch, tmp_path):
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
    return database


@pytest.mark.parametrize('requests', [2, 20])
def test_per_item_saved_first_search_collection_photos_and_shared_cap(client, monkeypatch, tmp_path, requests):
    database = setup_discovery(client, monkeypatch, tmp_path)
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
    # Only documents that are absent from the fresh projection can appear again.
    from saqr.workflows import research_online
    repo = client.app.state.repository
    actor = later['research']['state']['directory_actor_id']
    current = later['research_online']['sources']
    cached = later['research_saved_pages']
    # The same pen URL was rechecked for a missing photo. Only its fresh copy belongs here.
    assert {page['item'] for page in cached} == {'branded cupcakes','branded shirts'}
    assert sum(s['item']=='branded pens' for s in current)==1
    assert {s['url'] for s in cached}.isdisjoint(s['url'] for s in current)
    assert not research_online.saved_pages(repo, repo.get_case_view(current_id), actor,
                                            {'sources': current + cached})
    for page in cached:
        assert page['url'].endswith('/'+page['item'].split()[-1])
        assert 'photo' not in page['comparison'] and not page['may_review']
    thread = later['specialist_chats']['research']['id']
    reply = chat(client, 'Compare these suppliers', thread, case_id=current_id).raise_for_status().json()
    assert [g['item'] for g in reply['content']['groups']] == ['branded cupcakes','branded pens','branded shirts']
    for group in reply['content']['groups']:
        assert group['sources'] and all(s['item']==group['item'] for s in group['sources'])
        assert len({s['url'] for s in group['sources']}) == len(group['sources'])


def request_case(client, monkeypatch, goal, items, kinds, spelling=None):
    sent = offline_model(client, monkeypatch, intent='sourcing', search_subject=' and '.join(items),
                         search_items=items, item_kinds=kinds, spelling=spelling or [])
    thread = chat(client, 'hi').raise_for_status().json()['conversation']['id']
    result = chat(client, goal, thread, terms_confirmed=True, use_model=True).raise_for_status().json()
    assert result['conversation']['id'] == thread
    case = client.post('/api/sourcing-tasks', json={'goal':goal, 'request_key':str(uuid4()),
        'entry_intent':'specialist_task', 'entry_capability':'research',
        'retain_conversation':True, 'conversation_id':thread}).raise_for_status().json()
    return client.get('/api/cases/' + case['id']).raise_for_status().json(), thread, sent


def test_booking_question_correction_and_service_search_in_one_thread(client, monkeypatch, tmp_path):
    from saqr.workflows.research_subject import case_items
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    database = setup_discovery(client, monkeypatch, tmp_path)
    queries = []

    def search(query, **_):
        assert database.fetch_one("SELECT status FROM research_actions WHERE case_id=? AND kind='search'", (case['id'],))['status']=='completed'
        queries.append(query)
        return [{'title':'Camera equipment', 'url':'https://gear.example.org/products'},
                {'title':'Event photographers', 'url':'https://studio.example.org/team'}]

    class Reader:
        def execute(self, kind, *, url, **_):
            if kind == 'robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}], 'response_bytes':22}
            description = ('We sell professional cameras and equipment for photographers.' if 'gear.' in url else
                           'Our event photographer offers full-day coverage at your venue.\nPhotographer packages start from AED 800 for two hours.')
            return {'sources':[{'url':url, 'title':'Synthetic example', 'text':description,
                                'original_text':'<p>'+description+'</p>'}], 'response_bytes':180}

    monkeypatch.setattr(tavily, 'search', search)
    client.app.state.online_collection_reader=Reader()
    goal='I have an upcoming event tomorrow and need 2 photograpers'
    case, thread, sent = request_case(client, monkeypatch, goal, ['photograpers'], ['booking'], ['photographers'])
    base = '/api/cases/' + case['id']
    setup = case['research_chat']
    assert setup['area']=='' and not setup['can_check_saved']
    assert setup['pending_details']=={'area':True, 'hours':True, 'spelling':['photographers']}
    stamp = case['specialist_chats']['research']['turns'][1]['created_at']
    day = datetime.fromisoformat(stamp).astimezone(ZoneInfo('Asia/Dubai')).date() + timedelta(days=1)
    assert f'{day.day} {day:%B %Y}' in setup['conversation'][-1]['text']
    assert setup['event']['date_passage']=='tomorrow'
    original = {'expected_basis':setup['basis'], 'terms_confirmed':False, 'saved_records_only':True}
    assert client.post(base+'/agents/research/chat/start', json=original).status_code==409
    assert not queries and not database.fetch_all("SELECT * FROM market_research WHERE case_id=?", (case['id'],))
    with database.read_snapshot() as con:
        assert case_items(con,case['id'],goal)==['photograpers']
    first=chat(client,'Dubai from 4 to 8 pm',thread).raise_for_status().json()['research_setup']
    assert first['area']=='Dubai' and first['pending_details']=={'spelling':['photographers']}
    final=chat(client,'Use photographers',thread).raise_for_status().json()['research_setup']
    assert final['can_check_saved'] and not final['pending_details']
    assert client.get(base).json()['research_chat']['conversation']==final['conversation']
    with database.read_snapshot() as con:
        assert case_items(con,case['id'],goal)==['photographers']
    assert client.post(base+'/agents/research/chat/start',json=original).status_code==409
    client.post(base+'/agents/research/chat/start',json={**original,'expected_basis':final['basis']}).raise_for_status()
    result=client.get(base).raise_for_status().json()
    assert result['description']==goal
    assert queries==['event photographers Dubai']
    assert result['research_web_search']['service_items']==['photographers']
    assert result['research']['state']['confirmed_request_facts'][0]['passage']=='tomorrow'
    assert [s['url'] for s in result['research_online']['sources']]==['https://studio.example.org/team']
    assert result['research_online']['sources'][0]['service']
    for question in ('Which of these can provide two photographers tomorrow from 4 to 8 pm, and how much would it cost?',
                     'Which supplier is best for my event based on the pages you checked?'):
        reply = chat(client,question,thread,case_id=case['id'],terms_confirmed=True,use_model=True).raise_for_status().json()
        assert reply['provider']=='local' and 'Availability: Unconfirmed' in reply['reply']
        assert 'Delivery:' not in reply['reply'] and 'AED 800 for two hours' in reply['reply']
        assert reply['content']['groups'][0]['sources'][0]['facts']['service'] is True
    assert len(queries)==1
    assert len(sent)==1 and not database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('wording,items,kinds,pending',[
    ('We need on-site interpreters', ['interpreters'], ['onsite'], {'area':True}),
    ('We need accountants for remote support', ['accountants'], ['service'], {}),
    ('We need desks and installers', ['desks','installers'], ['product','onsite'], {'area':True}),
    ('I need monitors in Dubai', ['monitors'], ['product'], {}),
    ('I need badges for an event tomorrow', ['badges'], ['product'], {'area':True}),
    ('I need 2-3 interpreters tomorrow in Dubai', ['interpreters'], ['booking'], {'hours':True}),
    ('I need tutors tomorrow in Sharjah from 4 to 6 pm', ['tutors'], ['booking'], {}),
    ('I need interpreters in Dubai', ['interpreters'], ['booking'], {'hours':True,'date':True}),
])
def test_material_details_are_request_specific(client,monkeypatch,wording,items,kinds,pending):
    prepare_case(client,monkeypatch)
    case, thread, sent = request_case(client,monkeypatch,wording,items,kinds)
    assert case['research_chat']['pending_details']==pending
    if items == ['badges']:
        assert not case['research_chat']['can_check_saved'] and case['research_chat']['event']['date_passage']=='tomorrow'
    if kinds == ['service']:
        assert case['research_chat']['can_check_saved'] and case['research_chat']['area']=='UAE'
    assert case['research'] is None and len(sent)==1
    if pending:
        assert not case['research_chat']['can_check_saved']
        assert 'research_setup' not in chat(client,'Are you in Dubai?',thread).json()
        if pending.get('area'):
            reply=chat(client,'Sharjah',thread).raise_for_status().json()
            assert reply['research_setup']['can_check_saved']
        elif pending=={'hours':True}:
            reply=chat(client,'4–8',thread).raise_for_status().json()
            assert reply['research_setup']['can_check_saved']
        else:
            reply=chat(client,'15 December 2026',thread).raise_for_status().json()
            assert reply['research_setup']['pending_details']=={'hours':True}
            reply=chat(client,'Timing is flexible',thread).raise_for_status().json()
            assert reply['research_setup']['can_check_saved']
    assert len(sent)==1


@pytest.mark.parametrize('decision,term', [('Keep my spelling','hsirts'), ('yes','shirts')])
def test_product_spelling_choice_is_buyer_owned_and_survives_reopen(client,monkeypatch,decision,term):
    from saqr.workflows.research_subject import case_items
    prepare_case(client,monkeypatch)
    goal = 'We need branded hsirts in Dubai'
    case, thread, sent = request_case(client,monkeypatch,goal,['branded hsirts'],['product'],['branded shirts'])
    assert case['research_chat']['pending_details']=={'spelling':['branded shirts']}
    assert not case['research_chat']['can_check_saved']
    db=client.app.state.database
    assert 'research_setup' not in chat(client,'Yes or no?',thread).json()
    answer=chat(client,decision,thread).raise_for_status().json()['research_setup']
    assert answer['can_check_saved'] and not answer['pending_details']
    saved=client.get('/api/cases/'+case['id']).raise_for_status().json()
    assert saved['description']==goal and answer['conversation']==saved['research_chat']['conversation']
    with db.read_snapshot() as con:
        assert case_items(con,case['id'],goal)==['branded '+term]
        assert case_items(con,case['id'],'Another request')==['Another request']
    assert len(sent)==1 and saved['research'] is None


def test_partial_pages_survive_clarification_without_becoming_shortlist_entries(client,monkeypatch,tmp_path):
    database = setup_discovery(client,monkeypatch,tmp_path)
    searched=[]
    def search(query,**_):
        searched.append(query)
        return [{'url':'https://catalogue.example.org/chairs','title':'Ergonomic office chairs'}]
    class Reader:
        def execute(self,kind,*,url,**_):
            if kind=='robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}],'response_bytes':22}
            text='Our catalogue includes ergonomic office chairs with lumbar support.\nAdjustable armrests for selected models only.'
            return {'sources':[{'title':'Seating','url':url,'text':text,'original_text':'<p>'+text+'</p>'}],'response_bytes':180}
    monkeypatch.setattr(tavily,'search',search)
    client.app.state.online_collection_reader=Reader()
    item='ergonomic office chairs with adjustable armrests'
    goal='We need 12 '+item+' in Abu Dhabi next week'
    case,thread,sent=request_case(client,monkeypatch,goal,[item],['product'])
    base='/api/cases/'+case['id']
    client.post(base+'/agents/research/chat/start',json={'expected_basis':case['research_chat']['basis'],
        'terms_confirmed':False,'saved_records_only':True}).raise_for_status()
    online=client.get(base).raise_for_status().json()['research_online']
    assert not online['sources'] and len(online['partial_sources'])==1
    assert not online['partial_sources'][0]['may_review']
    for message in ('Which of these suppliers can deliver all 12 chairs to Abu Dhabi next week? Do they actually have adjustable armrests?',
                    'Adjustable armrests are optional. If I can wait two weeks instead, do we have suitable options?'):
        result=chat(client,message,thread,case_id=case['id'],terms_confirmed=True,use_model=True).raise_for_status().json()
        assert 'Partial match only' in result['reply'] and 'selected models only' in result['reply']
        assert result['provider']=='local' and not result['shareable']
    assert len(sent)==len(searched)==1 and not database.fetch_all('SELECT * FROM outbox')
    assert client.get(base).json()['active_requirement_version']==case['active_requirement_version']


@pytest.mark.parametrize('item,kind,text,expected', [
    ('interpreters', 'service', 'Our interpreters work across the UAE. Interpreters start at AED 220 per hour.', 'AED 220'),
    ('insulated steel water bottles', 'product', 'Insulated water bottles for events\nStainless steel bottles in different sizes', 'Partial match only'),
])
@pytest.mark.parametrize('initial_area', ['Dubai', 'UAE'])
def test_repeat_case_rechecks_only_selected_public_pages_without_new_search_on_followup(
        client, monkeypatch, tmp_path, item, kind, text, expected, initial_area):
    from copy import deepcopy
    from saqr.workflows import research_online
    database = setup_discovery(client, monkeypatch, tmp_path)
    searches = []
    def search(query, **_):
        searches.append(query)
        return [{'url':'https://supply.example.org/services', 'title':item}] if len(searches)==1 else []
    class Reader:
        def execute(self, kind, *, url, **_):
            if kind == 'robots':
                return {'sources':[{'text':'User-agent: *\nAllow: /'}], 'response_bytes':22}
            return {'sources':[{'title':item, 'url':url, 'text':text, 'original_text':'<p>'+text+'</p>'}],
                    'response_bytes':180}

    monkeypatch.setattr(tavily, 'search', search)
    client.app.state.online_collection_reader = Reader()
    for attempt in (1, 2):
        location = initial_area if attempt == 1 else 'Dubai'
        view, thread, sent = request_case(client, monkeypatch, 'I need '+item+' in '+location, [item], [kind])
        base='/api/cases/'+view['id']
        client.post(base+'/agents/research/chat/start', json={'expected_basis':view['research_chat']['basis'],
                    'terms_confirmed':False, 'saved_records_only':True}).raise_for_status()
        result = client.get(base).raise_for_status().json()
        if attempt==1:
            assert not result['research_saved_pages']
    assert len(result['research_saved_pages']) == 1
    page = result['research_saved_pages'][0]
    assert page['saved_page'] and not page['may_review'] and page['item']==item
    assert page['service'] == (kind=='service')
    assert bool(page.get('broader_area')) == (initial_area == 'UAE')
    before = list(searches)
    answer = chat(client, 'Which of these can supply us next week and how much would it cost?', thread,
                  case_id=view['id'], terms_confirmed=True, use_model=True).raise_for_status().json()
    assert expected in answer['reply'] and answer['provider']=='local'
    if initial_area == 'UAE':
        assert 'Local service and delivery are unconfirmed' in answer['reply']
        assert 'delivery' not in answer['content']['groups'][0]['sources'][0]['facts']
    assert answer['content']['groups'][0]['sources'][0]['facts']['saved_page']
    assert len(sent)==1 and searches==before and not database.fetch_all('SELECT * FROM outbox')
    repo = client.app.state.repository
    case = repo.get_case_view(view['id'])
    actor = case['research']['state']['directory_actor_id']
    assert not research_online.saved_pages(repo, case, actor, {'sources':[page]})
    for key, value in [('index_content_hash','other'), ('source_profile_version',99), ('expired',True),
                       ('fixture',True), ('retrieval_action_id','other'), ('checked_at','other')]:
        changed = deepcopy(case)
        changed['research']['state']['sources'][0][key]=value
        assert not research_online.saved_pages(repo, changed, actor, None), key
    changed=deepcopy(case)
    changed['research']['state']['report_retrieval']['context_selection']=[]
    assert not research_online.saved_pages(repo,changed,actor,None)
    from saqr.controls.access import AccessService
    permit = AccessService.permits
    for revoked in ('case:control','research:read','index:read'):
        with monkeypatch.context() as patch:
            def check(self, principal, permission, *args, **kwargs):
                return (False, 'denied') if permission==revoked else permit(self, principal, permission, *args, **kwargs)
            patch.setattr(AccessService, 'permits', check)
            assert not research_online.saved_pages(repo, case, actor, None), revoked
    database.execute('UPDATE index_documents SET current=0 WHERE id=?', (page['id'],))
    assert not client.get(base).raise_for_status().json()['research_saved_pages']
    later=chat(client, 'What are their prices?', thread, case_id=view['id']).raise_for_status().json()
    assert later['content']['support_changed'] and expected not in later['reply']


@pytest.mark.parametrize('goal,item,change,question,expected,old', [
    ('I need 80 printed badges delivered to Ajman by 9 February 2027.', 'printed badges',
     'Actually, we now need 130 instead. We can wait an extra week. Can they still do it?',
     'Before I ask for a quote, can you remind me how many we settled on, where they’re going and the new deadline?',
     ['130 printed badges', 'Ajman', '16 February 2027'], ['80 printed','9 February']),
    ('We need 6 cartons of juice in Dubai. We want 8 bottles per carton, 250 ml each.', 'juice',
     'Actually we only need 5 cartons now. Keep the pack size the same. Can they supply that?',
     'Can you work out how many bottles that is now and the total volume in litres?',
     ['5 × 8', '40 bottles', '10 litres'], ['6 cartons']),
    ('I need a new tablet with at least 256 GB of storage and local support in Dubai.', 'tablet',
     'What if I can accept 128 GB instead, but still need the other conditions? Would that work?',
     'Quick recap. What is my minimum storage and what else do I require?',
     ['256 GB', 'new tablet', 'local support', '128 GB'], []),
    ('We need 4 interpreters in Sharjah by 2027-03-22.', 'interpreters',
     'Change the quantity to 7 and move it to Dubai instead.',
     'What is my revised quantity and location?', ['7 interpreters', 'Dubai'], ['4 interpreters', 'Sharjah']),
])
def test_private_request_recap_after_intervening_turns_at_zero_allowance(
        client, monkeypatch, tmp_path, goal, item, change, question, expected, old):
    db = setup_discovery(client, monkeypatch, tmp_path)
    view, thread, sent = request_case(client, monkeypatch, goal, [item], ['product'])
    case_id = view['id']
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key,'1')
    before = db.fetch_all('SELECT * FROM model_calls')
    def ask(text):
        return chat(client, text, thread, case_id=case_id, terms_confirmed=True, use_model=True).raise_for_status().json()
    ask(change)
    for _ in range(3):
        ask('What are their prices?')
    restored = client.get('/api/cases/'+case_id).raise_for_status().json()
    assert restored['specialist_chats']['research']['id'] == thread
    result = ask(question)
    assert result['provider'] == 'local' and result['content']['purpose'] == 'request'
    assert all(term in result['reply'] for term in expected), result['reply']
    assert all(term not in result['reply'] for term in old), result['reply']
    if item == 'tablet':
        current, pending = result['reply'].split('Please clarify')
        assert '256 GB' in current and '128 GB' not in current and '128 GB' in pending
    assert ask('Give me some general sourcing advice')['content']['purpose'] == 'allowance'
    assert view['description'] == restored['description'] and view['mandate'] == restored['mandate']
    assert len(sent) == 1 and before == db.fetch_all('SELECT * FROM model_calls')
    assert not db.fetch_all('SELECT * FROM outbox') and not db.fetch_all('SELECT * FROM budget_reservations')


@pytest.mark.parametrize('goal,item,ask,omit',[
    ('suupliers who cell branded cupcake', 'branded cupcake', ['quantity','date'], []),
    ('We need 180 recycled notebooks', 'recycled notebooks', ['date'], ['quantity']),
    ('We need floor tiles by 23 February 2027', 'floor tiles', ['quantity'], ['date']),
    ('I need 15 crates by 21 March 2027', 'crates', [], ['quantity','date']),
])
def test_goods_ask_one_delivery_question_and_retain_the_answer(client,monkeypatch,goal,item,ask,omit):
    from saqr.workflows.research_memory import details
    prepare_case(client,monkeypatch)
    case,thread,sent=request_case(client,monkeypatch,goal,[item],['product'])
    setup=case['research_chat']
    assert not setup['can_check_saved'] and not setup['area'] and not case['research']
    question=setup['conversation'][-1]
    assert question['role']=='saqr' and 'deliver' in question['text'].lower()
    assert all(term in question['text'] for term in ask)
    assert not any(term in question['text'] for term in omit)
    cid=case['id']
    answer='Dubai, 120 units by 15 March 2027.' if len(ask)==2 else 'Sharjah'
    reply=chat(client,answer,thread,case_id=cid,terms_confirmed=True,use_model=True).raise_for_status().json()
    setup=reply['research_setup']
    assert setup['can_check_saved'] and setup['area']==('Dubai' if len(ask)==2 else 'Sharjah')
    assert reply['provider']=='local' and len(sent)==1
    reopened=client.get('/api/cases/'+cid).raise_for_status().json()
    assert reopened['research_chat']['conversation']==setup['conversation']
    assert reopened['description']==goal and reopened['research'] is None
    current,notes=details(client.app.state.database,dict(id=thread,case_id=cid))
    assert not notes and goal in current and answer in current
    assert len(sent)==1 and not client.app.state.database.fetch_all('SELECT * FROM outbox')


def test_broad_area_is_buyer_selected_and_not_an_automatic_turn(client,monkeypatch):
    prepare_case(client,monkeypatch)
    case,thread,sent=request_case(client,monkeypatch,'We need safety signs',['safety signs'],['product'])
    cid=case['id']
    for msg in ('Could they deliver to Dubai?', 'Dubai or Sharjah', 'Not Dubai', 'not sure yet'):
        reply=chat(client,msg,thread,case_id=cid).raise_for_status().json()
        assert 'research_setup' not in reply
        if msg=='not sure yet':
            assert 'Search UAE-wide' in reply['reply'] and reply['provider']=='local'
        assert not client.get('/api/cases/'+cid).json()['research_chat']['area']
    msg='Search across the UAE'
    setup=chat(client,msg,thread,case_id=cid).raise_for_status().json()['research_setup']
    assert setup['area']=='UAE' and setup['can_check_saved'] and setup['conversation'][-1]['text']==msg
    assert len(sent)==1 and 'Saqr discovery scope' not in setup['goal']

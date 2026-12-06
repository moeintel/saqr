from decimal import Decimal
"""Buyer-owned conversational research approval, tested without network access."""
from time import monotonic, sleep

import pytest

from saqr.contracts.supplier_index import IndexControl

from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows.supplier_collection import SupplierCollection

from test_goal_first_intake import enable

ORIGINAL = 'suupliers who cell branded cupcake'


def without_default_research(client, case_id):
    """Explicit buyer opt-out for scenarios testing a later manual grant."""
    base = '/api/cases/' + case_id
    current = client.get(base).raise_for_status().json()
    client.put(base+'/authority',json={'expected_version':current['active_authority_version'],
        'reason':'Offline scenario starts with public Research disabled',
        'mandate':{**current['mandate'],'public_research':None},
        'completion':current['completion']}).raise_for_status()
    return client.get(base).raise_for_status().json()


def prepare_case(client, monkeypatch):
    actor = enable(client)
    database = client.app.state.database
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '.50')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '1.85')
    flow = client.app.state.flow
    flow.model = OpenAIProvider(base_url='https://api.openai.com', api_key='offline-fixture')
    flow.search = SupplierIndexAdapter(database)
    client.app.state.local_research_available = lambda _: True
    active = database.fetch_one("SELECT id, config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    profile = dict(id='bakery-test', label='Bakery fixture test', kind='supplier_site', family='supplier',
                   permission='permitted', permission_basis='Synthetic offline test source',
                   category='Events & Hospitality', purchase='Branded cupcakes', area='Abu Dhabi',
                   seed_urls=['https://bakery.example.org/cupcakes'])
    config['integrations']['supplier_index'] = dict(enabled=True, category=profile['category'],
                                                    purchase=profile['purchase'], area=profile['area'], sources=[profile])
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), active['id']))
    index = SupplierIndex(database)
    index.save_profile(profile, actor=actor)
    index.publish(profile['id'], dict(url=profile['seed_urls'][0], title='Example Bakery',
                 text='Example Bakery offers branded cupcakes for delivery to Abu Dhabi.',
                 supplier_name='Example Bakery', supplier_website='https://bakery.example.org/',
                 captured_at=utc_now(), checked_at=utc_now()))
    row = client.post('/api/sourcing-tasks', json={'goal': ORIGINAL, 'request_key':'enable-chat-case',
                      'entry_intent':'specialist_task','entry_capability':'research'}).json()
    return f'/api/cases/{row["id"]}', actor


def test_chat_approval_binds_reply_spend_and_run_atomically(client, monkeypatch):
    base, actor = prepare_case(client, monkeypatch)
    route = base+'/agents/research/chat'
    database = client.app.state.database
    checkpoints = []
    monkeypatch.setattr(ResearchFlow, 'drive', lambda flow, case: checkpoints.append(case))
    original = client.get(base).json()
    assert original['research_chat']['area'] == ''
    assert original['research'] is None
    assert client.post(route+'/reply', json={'message':'Dubai or Abu Dhabi'}).status_code == 409
    reply = client.post(route+'/reply', json={'message':'Deliver in Abu Dhabi.'})
    assert reply.status_code == 200, reply.text
    saved = client.get(base).json()
    chat = saved['research_chat']
    assert chat['reply'] == 'Deliver in Abu Dhabi.' and chat['source_mode'] == 'public'
    assert chat['blockers'] == [] and chat['original'] == ORIGINAL
    assert saved['operating_budget']['limit_aed'] == '0'
    assert saved['research'] is None
    assert client.post(route+'/start',json={'expected_basis':chat['basis'],'terms_confirmed':False}).status_code==409
    assert client.post(route+'/start',json={'expected_basis':'a'*64,'terms_confirmed':True}).status_code==409
    assert not database.fetch_all('SELECT id FROM provider_data_approvals')
    request = {'expected_basis':chat['basis'], 'terms_confirmed': True}
    response = client.post(route+'/start',json=request)
    assert response.status_code == 200, response.text
    assert response.json()['status'] == 'queued'
    repeated = client.post(route+'/start',json=request)
    assert repeated.json()['idempotent'] is True and len(checkpoints) == 1
    current = client.get(base).json()
    assert current['research_chat'] is None and current['description'] == ORIGINAL
    assert current['research']['state']['goal'].endswith('Deliver in Abu Dhabi.')
    limits = current['research']['state']['limits']
    assert limits['max_cost_aed'] == '2.00' and limits['max_requests'] == 20
    assert current['operating_budget']['limit_aed'] == '2.00'
    assert current['mandate']['allowed_actions'] == current['mandate']['allowed_recipients'] == []
    assert database.fetch_all('SELECT tasks_json FROM provider_data_approvals') == [
        {'tasks_json':'["research_plan","research_review"]'}]
    assert not database.fetch_all('SELECT id FROM model_calls')
    assert not database.fetch_all('SELECT id FROM outbox')


def test_reviewed_shortlist_for_another_purchase_uses_its_exact_passage(client, monkeypatch):
    _, actor = prepare_case(client, monkeypatch)
    database = client.app.state.database
    active = database.fetch_one("SELECT id, config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    index_config = config['integrations']['supplier_index']
    area, purchase = 'Abu Dhabi', 'desk lamps'
    profiles = [
        dict(id=f'desk-lamps-{suffix}', label=name, kind='supplier_site', family='supplier',
             permission='permitted', permission_basis='Synthetic example for an offline test',
             category='Facilities', purchase=purchase, area=area, required_markers=[purchase],
             seed_urls=[f'https://{suffix}.example.org/lamps'])
        for suffix, name in [('clamp', 'Example Clamp Supplier'), ('standing', 'Example Standing Supplier')]
    ]
    refinement = {
        'question': 'How should the lamp mount?',
        'options': [
            {'key':'clamp-mount', 'label':'Clamp mount', 'phrases':['with an adjustable clamp']},
            {'key':'free-standing', 'label':'Free standing', 'phrases':['with a stable weighted base']},
        ],
    }
    index_config.update(collection=True, live_approved=True, budget_window='desk-lamp-window',
                        permission_basis='Reviewed test source scope', maintenance_budget_aed='0.03',
                        request_cost_aed='0.001', mib_cost_aed='0.01', case_online_sources=profiles)
    with pytest.raises(ValueError, match='existing reviewed case scope'):
        IndexControl.model_validate({**index_config,'case_purchase_refinements':{'chairs':refinement}})
    index_config['case_purchase_refinements'] = {purchase:refinement}
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
                     (json_text(config), active['id']))
    passages = [
        'Example Clamp Supplier offers desk lamps with an adjustable clamp for shared workstations.',
        'Example Standing Supplier offers desk lamps with a stable weighted base for workstations.',
    ]
    now = utc_now()
    index = SupplierIndex(database)
    for profile, passage in zip(profiles, passages, strict=True):
        index.save_profile(profile, actor=actor)
        url, = profile['seed_urls']
        document = index.publish(profile['id'], {
            'url':url, 'title':profile['label'], 'text':passage, 'captured_at':now, 'checked_at':now,
        })
        job_id = profile['id']+'-completed'
        database.execute('''INSERT INTO index_jobs
            (id,request_key,source_id,source_version,config_id,budget_window,actor,status,input_json,usage_json,
             deadline,reason,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (job_id,'explore-online-'+job_id,profile['id'],1,active['id'],'desk-lamp-window',actor,
             'completed','{}','{}',now,'',now,now))
        with database.transaction() as connection:
            SupplierCollection._enqueue(connection, job_id, url, '', 0)
            connection.execute("UPDATE index_urls SET status='inspected', result_json=? WHERE job_id=?",
                               (json_text({'published_ids':[document]}),job_id))
    created = client.post('/api/sourcing-tasks', json={
        'goal':'Find suppliers for desk lamps in Abu Dhabi.','request_key':'lamp-research-chat',
        'entry_intent':'specialist_task','entry_capability':'research',
    }).raise_for_status().json()
    base = '/api/cases/'+created['id']
    route = base+'/agents/research/chat'
    chat = client.get(base).raise_for_status().json()['research_chat']
    assert chat['index_only'] and chat['provider'] is None
    client.post(route+'/start',json={'expected_basis':chat['basis'],'terms_confirmed':False}).raise_for_status()
    deadline = monotonic()+4
    while monotonic() < deadline:
        current = client.get(base).raise_for_status().json()['research_online']
        if current and current['status']=='completed':
            break
        sleep(.02)
    else:
        pytest.fail('Reviewed lamp shortlist did not complete')
    assert current['refinement']['question'] == refinement['question']
    assert {option['value']:option['count'] for option in current['refinement']['options']} == {
        'all':2, 'clamp-mount':1, 'free-standing':1,
    }
    key = current['basis']
    rejected = client.post(route+'/refine',json={'expected_basis':key,'choice':'unsupported'})
    assert rejected.status_code == 409 and 'Choose an option shown for this shortlist' in rejected.text
    client.post(route+'/refine',json={'expected_basis':key,'choice':'clamp-mount'}).raise_for_status()
    changed = client.get(base).raise_for_status().json()
    assert changed['id'] == created['id']
    lead, = changed['research_online']['sources']
    assert lead['name'] == profiles[0]['label'] and lead['passage'] == passages[0]
    saved = client.post(route+'/lead',json={'expected_basis':key,'lead_id':lead['id']}).raise_for_status().json()
    final = client.get(base).raise_for_status().json()
    assert final['agent_entries']['qualification']['first']['reference'] == saved['id']
    proof, = final['evidence']
    assert proof['passage'] == passages[0] and proof['source_uri'] == profiles[0]['seed_urls'][0]
    assert proof['scope']=='candidate_only' and proof['evidence_status']=='unresolved'
    assert len(database.fetch_all('SELECT id FROM index_jobs'))==len(profiles)
    assert not database.fetch_all('SELECT id FROM model_calls')
    assert not database.fetch_all('SELECT id FROM outbox')


def test_reviewed_purchase_aliases_start_local_and_mixed_requests_stay_unstarted(client, monkeypatch):
    _, actor = prepare_case(client, monkeypatch)
    db = client.app.state.database
    active = db.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    index_config = config['integrations']['supplier_index']
    aliases = {'ISO 9001': ['ISO9001'], 'branded shirts': ['shirts with our company logo'],
               'cupcakes': ['cupcake']}
    profiles = []
    for ident, purchase in enumerate(aliases, 1):
        profiles.append(dict(id=f'alias-supplier-{ident}', label=f'Reviewed supplier {ident}', kind='supplier_site',
            family='supplier', permission='permitted', permission_basis='Checked test scope', category='Test services',
            purchase=purchase, area='Abu Dhabi', seed_urls=[f'https://supplier-{ident}.example.com/'],
            required_markers=[purchase]))
    index_config.update(collection=True, live_approved=True, budget_window='alias-window',
                        permission_basis='Reviewed test source scope', maintenance_budget_aed='0.03',
                        request_cost_aed='0.001', mib_cost_aed='0.01', case_online_sources=profiles,
                        case_purchase_aliases=aliases)
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), active['id']))
    for profile in profiles:
        SupplierIndex(db).save_profile(profile, actor=actor)
    monkeypatch.setattr(ResearchFlow, 'drive', lambda *_: None)

    cases = [
        ('Find ISO9001 certification auditors in Abu Dhabi', True),
        ('Find shirts with our company logo in Abu Dhabi', True),
        ('Find ISO9001 auditors and branded shirts in Abu Dhabi', False),
        ('Find someone who sells cupcake in Abu Dhabi', True),
        ('Find branded cupcakes and branded shirts in Abu Dhabi', False),
    ]
    for number, (goal, usable) in enumerate(cases):
        created = client.post('/api/sourcing-tasks', json={'goal':goal,'request_key':f'alias-search-{number}',
            'entry_intent':'specialist_task','entry_capability':'research'}).raise_for_status().json()
        base = f'/api/cases/{created["id"]}'
        chat = client.get(base).raise_for_status().json()['research_chat']
        assert chat['index_only'] is usable and chat['provider'] is None
        start = client.post(base+'/agents/research/chat/start',
                            json={'expected_basis':chat['basis'],'terms_confirmed':False})
        if usable:
            assert chat['blockers'] == [] and start.status_code == 200
            assert client.get(base).json()['research']['state']['index_only'] is True
        else:
            assert len(chat['blockers']) == 1 and 'more than one reviewed purchase' in chat['blockers'][0]
            assert start.status_code == 409 and client.get(base).json()['research'] is None
    branded = client.post('/api/sourcing-tasks', json={'goal':'Find branded cupcakes in Abu Dhabi',
        'request_key':'alias-branded-cupcakes','entry_intent':'specialist_task',
        'entry_capability':'research'}).raise_for_status().json()
    chat = client.get('/api/cases/' + branded['id']).raise_for_status().json()['research_chat']
    assert chat['can_check_saved'] and chat['source_mode'] == 'public'
    assert not db.fetch_all('SELECT id FROM index_jobs')
    assert not db.fetch_all('SELECT id FROM model_calls')


def test_failed_queue_rolls_back_permission_and_allowance(client, monkeypatch):
    base, _ = prepare_case(client, monkeypatch)
    route = base+'/agents/research/chat'
    chat = client.post(route+'/reply',json={'message':'Abu Dhabi'}).json()

    def fail(*args, **kwargs):
        raise ValueError('Queue is unavailable')

    monkeypatch.setattr(ResearchFlow,'start',fail)
    r = client.post(route+'/start',json={'expected_basis':chat['basis'],'terms_confirmed':True})
    assert r.status_code == 409 and r.json()['detail'] == 'Queue is unavailable'
    view = client.get(base).json()
    assert view['active_authority_version'] == 1
    assert view['operating_budget']['limit_aed'] == '0'
    assert view['research'] is None
    assert not client.app.state.database.fetch_all('SELECT id FROM provider_data_approvals')


def test_chat_uses_native_index_and_reaches_accounted_model_offline(client, monkeypatch):
    from saqr.model_service.service import ModelUnavailable
    base, _ = prepare_case(client, monkeypatch)
    flow = client.app.state.flow
    model_attempts = []

    def offline_provider(request, *, capture_usage, attempt_id=None):
        model_attempts.append(request)
        raise ModelUnavailable('Offline test reached the provider boundary', attribution={'not_sent': True})

    monkeypatch.setattr(flow.model._provider, '_complete', offline_provider)
    chat = client.post(base+'/agents/research/chat/reply',json={'message':'Abu Dhabi, please.'}).json()
    response = client.post(base+'/agents/research/chat/start',
                           json={'expected_basis':chat['basis'],'terms_confirmed':True})
    assert response.status_code == 200, response.text
    research = client.get(base).json()['research']
    assert research['state']['conversation'][0]['text'] == ORIGINAL
    assert research['state']['conversation'][2]['text'] == 'Abu Dhabi, please.'
    assert any(source['supplier_name']=='Example Bakery' for source in research['state']['sources'])
    assert len(model_attempts)==1 and model_attempts[0].task=='research_plan', (research['status'], research['reason'], [(a['kind'], a.get('result',{}).get('error')) for a in research['actions']])
    assert 'Example Bakery' in model_attempts[0].prompt
    assert all(a['charged_aed']=='0' for a in client.get(base).json()['operating_budget']['reservations'])


def test_bakery_source_review_finishes_with_renewed_approval_offline(client, monkeypatch):
    import json
    from io import BytesIO
    from saqr.controls.provider_data import ProviderDataPermissions
    from saqr.model_service.providers import openai_compatible as wire

    base, actor = prepare_case(client, monkeypatch)
    flow = client.app.state.flow
    sent = []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'offline-bakery-run'}

    def transport(request, *, timeout):
        message = json.loads(request.data)
        ctx = json.loads(message['messages'][1]['content'].split('\n', 1)[1])
        schema = message['response_format']['json_schema']['schema']
        if schema['required'] == ['items']:
            if 'research_review' not in sent:
                ProviderDataPermissions(flow.repository).approve(
                    case_id=base.rsplit('/', 1)[1], provider_binding=flow.model.binding_id,
                    tasks=['research_plan','research_review'], approved_by=actor, terms_confirmed=True,
                    reason='Explicit second approval for the same constructed case, added during this offline test.')
            sent.append('research_review')
            result = {'items': {key:{'text_support':'supported','reason':'The authored source and buyer facts support this limited statement.'}
                               for key in schema['properties']['items']['required']}}
        else:
            sent.append('research_plan')
            source = next(row for row in ctx['sources'] if row.get('quote_refs'))
            first = source['quote_refs'][0]['ref']
            defaults = dict(coverage=[], coverage_updates=[], removals=[], findings=[], open_points=[],
                            focus_area=ctx['plan'][0], focus_question='', revision_reason='', gaps=[], open_point_updates=[])
            result = {**defaults,'action':{'kind':'finish'},'plan':ctx['plan'],
                'rationale':'A public supplier page supports a provisional bakery lead. Order details remain unknown.',
                'candidates':[{'candidate_ref':'','quote_ref':first,'name':'Example Bakery','website':'',
                               'summary':'Example Bakery offers branded cupcakes for delivery to Abu Dhabi.',
                               'claims':[],'questions':[],'fit':'potential'}],
                'finding_updates':[],
                'retrieval_assessment':{'retrieval_action_id':ctx['retrieval_receipt']['action_id'],
                    'conditions':[{'request_key':r['key'],'area':ctx['plan'][0],'status':'missing','source_refs':[],
                        'gap_owner':'public_source','reason':'The constructed offline report keeps this condition unresolved.'}
                        for r in ctx['research_conditions']],
                    'next_step':'partial','reason':'Limited authored source evidence.'}}
            result = {k: result[k] for k in schema['required']}
        return Response(json.dumps({'id':'authored-response-'+str(len(sent)), 'model':flow.model.model_id,
            'choices':[{'finish_reason':'stop','message':{'content':json.dumps(result)}}],
            'usage':{'prompt_tokens':100,'completion_tokens':50,'total_tokens':150}}).encode())

    monkeypatch.setattr(wire, 'urlopen', transport)
    chat = client.post(base+'/agents/research/chat/reply', json={'message':'Abu Dhabi'}).json()
    start = client.post(base+'/agents/research/chat/start',json={'expected_basis':chat['basis'],'terms_confirmed':True})
    assert start.status_code == 200, start.text
    saved = client.get(base).json()
    current = saved['research']
    assert current['status']=='diminishing_returns', (sent,current['status'],current['reason'],current['actions'][-1].get('result'))
    assert current['report']['review']['status']=='reviewed'
    assert current['report']['review']['completed_items']==current['report']['review']['total_items']>0
    assert [s['name'] for s in current['report']['suppliers']] == ['Example Bakery']
    assert sent.count('research_plan')==1 and sent.count('research_review')>=1
    assert all(a['status']=='settled' for a in saved['operating_budget']['reservations'])
    assert current['state']['limits']['max_requests']==20 and not saved['messages']


@pytest.mark.parametrize('directory,automatic', [(False, False), (True, False), (True, True)])
def test_catalogue_search_discovers_only_in_scope_pages_after_saved_check(client, monkeypatch, directory, automatic):
    _, actor = prepare_case(client, monkeypatch)
    database = client.app.state.database
    active = database.fetch_one("SELECT id,config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    host = 'https://rental.example.org'
    seed = host + '/equipment'
    product = host + '/products/power-generators'
    passage = 'Example Rentals supplies diesel power generators for hire in Abu Dhabi.'
    profile = dict(id='rental-catalogue-test', label='Example Rentals', kind='supplier_site', family='supplier',
                   permission='permitted', permission_basis='Synthetic source for offline testing',
                   category='Equipment', purchase='Equipment rental', area='Abu Dhabi', terms=['generator'],
                   seed_urls=[seed], catalogue_paths=['/products/'], required_markers=['Example Rentals'])
    area, term, goal = 'Abu Dhabi', 'generator', 'Find suppliers who rent power generators in Abu Dhabi.'
    if directory:
        area, term, goal = 'Dubai', 'watches', 'I want branded watches in Dubai'
        seed = host + '/stores/watches'
        product = host + '/watch-stores/Example%20Watches'
        passage = 'Example Watches sells brand-name watches at its mall store in Dubai.'
        profile.update(kind='trusted_hub', family='directory', label='Example Mall', purchase='branded watches',
                       area=area, terms=[term], seed_urls=[seed], catalogue_paths=['/watch-stores/'],
                       catalogue_link_alias='/legacy/watch-stores/', required_markers=['Example Mall'])
    config['integrations']['supplier_index'].update(
        collection=True, live_approved=True, budget_window='catalogue-test-window',
        permission_basis='Synthetic test source', case_online_sources=[profile],
        window_requests=7 if directory else 5, window_bytes=2097152,
        maintenance_budget_aed='0.027' if directory else '0.025',
        request_cost_aed='0.001', mib_cost_aed='0.01',
    )
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
                     (json_text(config), active['id']))
    SupplierIndex(database).save_profile(profile, actor=actor)
    calls = []

    class Reader:
        def execute(self, kind, *, url):
            calls.append((kind, url))
            pages = {
                host + '/robots.txt': 'User-agent: *\nAllow: /\n',
                seed: 'Example Rentals operates a hire fleet in Abu Dhabi.',
                product: f"| {passage} " + "Extra product specifications. " * 25 + "|",
            }
            if directory and url == seed:
                return {
                    'sources': [{'text': 'Example Mall lists watches stores here.', 'title': 'Example Mall', 'url': seed}],
                    'response_bytes': 300,
                    'links': ['https://other.example.org/legacy/watch-stores/Other Watches',
                              host + '/legacy/watch-stores/../Bad Watches',
                              host + '/legacy/watch-stores/Example Watches'],
                }
            if directory and url == product:
                return {
                    'sources': [{'text': passage, 'url': url, 'title': 'Example Mall listing',
                                 'original_text': '<meta property="og:title" content="Example Watches">'
                                                  f'<meta property="og:description" content="{passage}">'}],
                    'response_bytes': 300,
                }
            return {
                'sources': [{'text': pages[url], 'url': url, 'title': 'Example Rentals'}],
                'response_bytes': len(pages[url]),
                'links': [host + '/booking/generators', host + '/products/scissor-lifts',
                          'https://other.example.org/products/generators', product] if url == seed else [],
            }

    client.app.state.online_collection_reader = Reader()
    created = client.post('/api/sourcing-tasks', json={
        'goal': goal,
        'request_key': 'catalogue-research-chat',
        'entry_intent': 'specialist_task', 'entry_capability': 'research',
    }).raise_for_status().json()
    if automatic:
        config['integrations']['supplier_index'].update(
            window_source_ids=[profile['id']],
            approved_case_crawl={'case_id': created['id'], 'actor_id': actor, 'source_id': profile['id'],
                                 'source_version': 1, 'budget_window': 'catalogue-test-window',
                                 'max_cost_aed': '0.027'},
        )
        database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
                         (json_text(config), active['id']))
    created = without_default_research(client,created['id'])
    base = '/api/cases/' + created['id']
    route = base + '/agents/research/chat'
    assert client.get(base).raise_for_status().json().get('research_online') is None
    chat = client.get(base).raise_for_status().json()['research_chat']
    assert not calls and chat['index_only'] and chat['provider'] is None
    client.post(route + '/start', json={
        'expected_basis': chat['basis'], 'terms_confirmed': False,
    }).raise_for_status()
    cutoff = monotonic() + 5
    while monotonic() < cutoff:
        case = client.get(base).raise_for_status().json()
        offer = case.get('research_online')
        if offer and offer['status'] == 'available':
            break
        sleep(.03)
    else:
        pytest.fail(f"No offer after saved lookup: {case.get('research', {}).get('status')}")
    pools = case['research']['state']['report_retrieval']['pools']
    assert pools['saved_case']['status'] == pools['internal_directory']['status'] == 'zero'
    assert not calls
    assert client.post(route + '/online', json={'expected_basis': offer['basis'], 'expected_offer': 'f'*64}).status_code == 409
    assert not calls
    assert offer['catalogue'] is True and offer['scope'] == ('branded watches' if directory else term)
    assert bool(offer.get('directory_catalogue')) is directory
    assert offer['area'] == area
    assert [source['url'] for source in offer['offer_sources']] == [seed]
    action = {'expected_basis': offer['basis'], 'expected_offer': offer['offer_basis']}
    assert bool(offer.get('automatic')) is automatic
    if not automatic:
        assert client.post(route + '/online', json={**action, 'automatic': True}).status_code == 403
        assert not calls
    client.post(route + '/online', json={**action, 'automatic': automatic}).raise_for_status()
    outcome = client.get(base).raise_for_status().json()['research_online']
    assert outcome['status'] == 'completed'
    assert bool(outcome.get('automatic')) is automatic
    lead, = outcome['sources']
    assert lead['url'] == product and lead['passage'] == passage
    assert lead['kind'] == ('directory' if directory else 'supplier')
    if directory:
        assert lead['name'] == 'Example Watches' and lead['source_name'] == 'Example Mall'
        assert database.fetch_one('SELECT supplier_id FROM index_documents WHERE id=?', (lead['document_id'],)) == {'supplier_id': None}
        assert 'review_basis' not in outcome
    assert calls == [('robots', host + '/robots.txt'), ('catalogue', seed), ('read', product)]
    client.post(route + '/online', json={**action, 'automatic': automatic}).raise_for_status()
    assert calls == [('robots', host + '/robots.txt'), ('catalogue', seed), ('read', product)]
    _, check = SupplierIndex(database).configuration()
    from saqr.workflows.research_online import _saved_documents
    assert _saved_documents(database, check.case_online_sources, catalogue_term=term) == {
        profile['id']: [lead['document_id']] if directory else lead['document_id'],
    }
    assert not database.fetch_all('SELECT id FROM model_calls')
    assert not database.fetch_all('SELECT id FROM outbox')


@pytest.mark.parametrize(('location_in_request', 'answer', 'date'), [
    (True, 'December 10, 2026', 'December 10, 2026'),
    (False, 'December 10, 2026', 'December 10, 2026'),
    (True, 'The event date isn’t set yet', None),
])
def test_buyer_event_date_is_collected_before_saved_search(client, monkeypatch, location_in_request, answer, date):
    prepare_case(client, monkeypatch)
    monkeypatch.setattr(ResearchFlow, 'drive', lambda *_: None)
    goal = 'Find an ice cream truck for a student event on campus'
    if location_in_request:
        goal += ' in Abu Dhabi'
    row = client.post('/api/sourcing-tasks', json={
        'goal':goal, 'request_key':'event-date-chat',
        'entry_intent':'specialist_task','entry_capability':'research',
    }).raise_for_status().json()
    base = f'/api/cases/{row["id"]}'
    route = base+'/agents/research/chat'
    setup = client.get(base).raise_for_status().json()['research_chat']
    if not location_in_request:
        setup = client.post(route+'/reply', json={'message':'Abu Dhabi'}).raise_for_status().json()
    assert setup['awaiting_event_date'] and not setup['can_check_saved']
    assert 'What date is the event?' in setup['conversation'][-1]['text']
    request = {'expected_basis':setup['basis'], 'terms_confirmed':False, 'saved_records_only':True}
    assert client.post(route+'/start', json=request).status_code == 409
    ambiguous = client.post(route+'/reply', json={'message':'December 10 or 12'}).raise_for_status().json()
    assert ambiguous['awaiting_event_date'] and ambiguous['area'] == 'Abu Dhabi'
    for rejected in ('Not December 10, 2026', 'December 10, 2026 will not work'):
        setup = client.post(route+'/reply', json={'message':rejected}).raise_for_status().json()
        assert setup['awaiting_event_date'] and not setup['can_check_saved']
        assert setup['event'] == {'date':None, 'deferred':False}
    setup = client.post(route+'/reply', json={'message':answer}).raise_for_status().json()
    assert setup['area'] == 'Abu Dhabi' and not setup['awaiting_event_date'] and setup['can_check_saved']
    assert setup['event'] == {'date':date,'deferred':date is None}
    assert {'role':'buyer','text':answer} in setup['conversation']
    assert client.post(route+'/start', json=request).status_code == 409
    client.post(route+'/start', json={**request, 'expected_basis':setup['basis']}).raise_for_status()
    state = client.get(base).raise_for_status().json()['research']['state']
    assert state['goal'].startswith(goal) and state['event'] == setup['event']
    if date:
        fact, = state['confirmed_request_facts']
        assert fact['label'] == 'Event date' and fact['value'] == fact['passage'] == date
    else:
        assert not state['confirmed_request_facts']
    assert not client.app.state.database.fetch_all('SELECT id FROM outbox')


@pytest.mark.parametrize('grant_first', [True, False])
def test_tavily_uses_case_limits_after_saved_check_without_delivery_city(client, monkeypatch, tmp_path, grant_first):
    from saqr.workflows import research_web_search as discovery

    _, actor = prepare_case(client, monkeypatch)
    db = client.app.state.database
    active = db.fetch_one("SELECT id, config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(active['config_json'])
    index = config['integrations']['supplier_index']
    profile = {**index['sources'][0], 'id': 'reviewed-case-bakery'}
    index.update(collection=True, live_approved=True, budget_window='offline-research',
                 permission_basis='Synthetic offline test', maintenance_budget_aed='0.03',
                 request_cost_aed='0.001', mib_cost_aed='0.01', case_online_sources=[profile],
                 case_online_collection=True)
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
               (json_text(config), active['id']))
    SupplierIndex(db).save_profile(profile, actor=actor)
    key_file = tmp_path / 'search-key'
    key_file.write_text('tvly-offline-test')
    key_file.chmod(0o600)
    monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE', str(key_file))

    created = client.post('/api/sourcing-tasks', json={
        'goal': 'i need branded t shirts', 'request_key': 'tavily-shirt-case',
        'entry_intent': 'specialist_task', 'entry_capability': 'research',
    }).raise_for_status().json()
    created = without_default_research(client,created['id'])
    case_id = created['id']
    base = '/api/cases/' + case_id
    route = base + '/agents/research/chat'
    calls = []

    def fake_search(query, *, key, seconds):
        research = read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',
                                         (case_id,))['state_json'])
        assert {'saved_case', 'internal_directory', 'public_index'} <= set(research['report_retrieval']['pools'])
        assert db.fetch_one('SELECT 1 FROM audit_log WHERE event_type=?', (discovery.EVENT,))
        assert key == 'tvly-offline-test' and 0 < seconds <= 12
        calls.append(query)
        return [{'title': 'Test printer', 'url': 'https://printer.example.org/shirts'}]

    monkeypatch.setattr(discovery.tavily, 'search', fake_search)
    def grant():
        client.put(base+'/authority', json={
            'expected_version': created['active_authority_version'], 'reason': 'Permit one public search',
            'mandate': {**created['mandate'], 'public_research': {
                'discover_web': True, 'max_requests': 1, 'minutes': 1, 'max_cost_aed': '0',
            }},
            'completion': created['completion'],
        }).raise_for_status()

    if grant_first:
        grant()
    assert calls == []
    chat = client.post(route+'/reply', json={'message': 'Check suppliers across the UAE'}).raise_for_status().json()
    payload = {'expected_basis': chat['basis'], 'terms_confirmed': False, 'saved_records_only': True}
    client.post(route+'/start', json=payload).raise_for_status()
    if not grant_first:
        assert calls == []
        grant()
    client.post(route+'/start', json=payload).raise_for_status()
    case = client.get(base).raise_for_status().json()
    assert case['research_web_search']['status'] == 'completed', case.get('research_web_search')
    assert case['research_web_search']['links'] == [{'title': 'Test printer', 'url': 'https://printer.example.org/shirts'}]
    assert calls == ['branded t shirts UAE suppliers']
    assert not case['evidence'] and not case['suppliers'] and not case['messages']
    assert case['research_web_search']['requests'] == 1
    assert not db.fetch_all('SELECT id FROM outbox')


def test_tavily_transport_only_returns_public_links():
    import httpx
    from saqr.integrations.search import tavily

    def respond(request):
        assert request.url == 'https://api.tavily.com/search'
        assert request.headers['authorization'] == 'Bearer tvly-fixture-key'
        assert read_json(request.content)['search_depth'] == 'basic'
        assert read_json(request.content)['auto_parameters'] is False
        return httpx.Response(200, json={'results': [
            {'url': 'https://printer.example.org/shirts', 'title': 'Test printer', 'content': 'Discard search snippet'},
            {'url': 'https://printer.example.org/shirts#details', 'title': 'Duplicate'},
            {'url': 'http://127.0.0.1/private', 'title': 'Local URL'},
        ]})

    assert tavily.search('branded shirts UAE suppliers', key='tvly-fixture-key', seconds=2,
                         transport=httpx.MockTransport(respond)) == [
        {'title': 'Test printer', 'url': 'https://printer.example.org/shirts'},
    ]


@pytest.mark.parametrize('message', [
    'i need branded t shirts for my client',
    'i need R6 Scholar under AED 160000',
    'call name@example.org for branded shirts',
    'branded t shirts\nConfidential case detail',
])
def test_tavily_declines_requests_with_private_case_details(message):
    from saqr.workflows.research_web_search import public_query

    assert public_query(message, 'UAE') is None


@pytest.mark.parametrize('message', ['how r u', 'how are you doing', 'Find suppliers for how r u'])
def test_small_talk_has_no_public_or_saved_product_query(message):
    from saqr.workflows.case_web_sources import saved_product_terms
    from saqr.workflows.research_web_search import public_query

    assert public_query(message, 'UAE') is None
    assert saved_product_terms(message) == ()


@pytest.mark.parametrize('mode', ['reviewed', 'discovery', 'direct', 'zero_cost_discovery', 'zero_cost_links_only', 'zero_cost_reviewed', 'zero_cost_expansion'])
def test_reviewed_comparison_photo_uses_one_budgeted_checkpoint(client, monkeypatch, tmp_path, mode):
    from_discovery = mode in {'discovery', 'zero_cost_discovery', 'zero_cost_links_only'}
    zero_cost = mode in {'zero_cost_discovery', 'zero_cost_links_only', 'zero_cost_reviewed', 'zero_cost_expansion'}
    large_page = zero_cost or mode == 'direct'
    _, actor = prepare_case(client, monkeypatch)
    database = client.app.state.database
    row = database.fetch_one("SELECT id, config_json FROM operating_config_versions WHERE status='active'")
    config = read_json(row['config_json'])
    index = config['integrations']['supplier_index']
    page = 'https://mugs.example.net/mugs'
    photo = ('https://mugs.example.net/Branded%20Mugs.webp' if large_page
             else 'https://mugs.example.net/ceramic.webp')
    profile = dict(id='reviewed-mug-photo-test', label='Mug Studio', kind='supplier_site', family='supplier',
                   permission='permitted', permission_basis='Offline covered source', category='Gifts',
                   purchase='branded mugs', area='UAE', seed_urls=[page], terms=['branded mugs'],
                   comparison_image=True)
    index.update(collection=True, live_approved=True, budget_window='offline-comparison',
                 permission_basis='Offline reviewed source', maintenance_budget_aed='0.03',
                 request_cost_aed='0', mib_cost_aed='0', case_online_sources=[profile], case_online_collection=True)
    if from_discovery:
        from saqr.workflows.research_web_search import tavily
        key = tmp_path/'key'
        key.write_text('tvly-synthetic-test')
        key.chmod(0o600)
        monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE', str(key))
        def search(*args, **kwargs):
            record = database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (created['id'],))
            pools = read_json(record['state_json'])['report_retrieval']['pools']
            assert {'saved_case', 'internal_directory', 'public_index'} <= pools.keys()
            assert not calls
            return [{'url': 'https://youtube.com/watch', 'title': 'Listing'},
                    {'url': page, 'title': 'Custom mugs'}]

        monkeypatch.setattr(tavily, 'search', search)
        profile['purchase'] = 'another reviewed topic'
        index['case_web_pages'] = True
        index['automatic_discovery'] = {
            'public_site_rule':'public_sites_with_exceptions',
            'public_site_basis':'Reviewed public supplier page rule for collection test',
        }
    if zero_cost and not from_discovery:
        index.update(case_web_pages=True, automatic_discovery={
            'public_site_rule': 'public_sites_with_exceptions',
            'public_site_basis': 'Reviewed public supplier page rule for collection test',
        })
    if zero_cost:
        index.update(case_zero_cost_pages=True, request_cost_aed='0.001', mib_cost_aed='0.01')
    database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), row['id']))
    SupplierIndex(database).save_profile(profile, actor=actor)

    calls = []
    class Reader:
        def execute(self, kind, *, url, **kwargs):
            calls.append((kind, url))
            if kind == 'robots':
                return {'sources': [{'text': 'User-agent: *\nAllow: /'}], 'response_bytes': 22}
            if kind == 'supplier_image':
                assert url == photo
                return {'photo': 'example=', 'response_bytes': 8}
            assert kind == ('direct_supplier_page' if large_page else 'read') and url == page
            markup = '<h1>Custom ceramic mugs</h1>'
            if large_page:
                markup += (
                    '<img src="/Branded Mugs.webp" alt="Branded mugs">'
                    '<script type="application/ld+json">{"@type":"Product","name":"Custom ceramic mugs",'
                    '"offers":{"@type":"Offer","priceCurrency":"AED","price":"45.00"}}</script>'
                    + '<!--' + 'x' * 600_000 + '-->'
                )
            else:
                markup += '<meta property="og:image" content="/ceramic.webp">'
            return {'sources': [{'url': url, 'title': 'Custom ceramic mugs',
                     'text': 'See how we print branded mugs for teams and businesses.\nMinimum order starts at 12 pieces.\nWe deliver across the UAE.',
                     'original_text': markup}],
                    'response_bytes': len(markup.encode())}

    client.app.state.online_collection_reader = Reader()
    created = client.post('/api/sourcing-tasks', json={
        'goal': 'i need branded mugs', 'request_key': 'reviewed-photo-case',
        'entry_intent': 'specialist_task', 'entry_capability': 'research',
    }).raise_for_status().json()
    created = without_default_research(client,created['id'])
    base = '/api/cases/' + created['id']
    current = client.get(base).raise_for_status().json()
    if mode == 'direct':
        index.update(case_web_pages=True, request_cost_aed='0.001', mib_cost_aed='0.01',
                     direct_case_pages={'case_id': created['id'], 'actor_id': actor, 'source_ids': [profile['id']]})
        index['automatic_discovery'] = {
            'public_site_rule': 'public_sites_with_exceptions',
            'public_site_basis': 'Reviewed scope for direct supplier pages',
        }
        database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
                         (json_text(config), row['id']))
    max_requests = 4 if from_discovery and mode != 'zero_cost_links_only' else 3
    client.put(base+'/authority', json={
        'expected_version': current['active_authority_version'], 'reason': 'Permit one reviewed product check',
        'mandate': {**current['mandate'], 'public_research': {'max_requests': max_requests, 'minutes': 2, 'max_cost_aed': '0',
                          'discover_web': from_discovery}},
        'completion': current['completion'],
    }).raise_for_status()
    route = base+'/agents/research/chat'
    chat = client.post(route+'/reply', json={'message': 'Check suppliers across the UAE'}).raise_for_status().json()
    assert not calls
    client.post(route+'/start', json={'expected_basis': chat['basis'], 'terms_confirmed': False,
                                    'saved_records_only': True}).raise_for_status()

    current = client.get(base).raise_for_status().json()
    online = current['research_online']
    if mode == 'zero_cost_links_only':
        assert online is None
        assert not calls and not database.fetch_one('SELECT 1 FROM index_jobs')
        assert current['research_web_search']['requests'] == 1
        assert not database.fetch_one('SELECT 1 FROM outbox')
        return
    assert online['status'] == 'completed', online
    lead, = online['sources']
    expected = {'minimum': 'Minimum order: 12 pieces', 'delivery': 'We deliver across the UAE.',
                'offering': 'Custom ceramic mugs', 'photo': {'url': photo, 'webp': 'example='}}
    if large_page:
        expected['price'] = 'AED 45.00 (listed offer)'
    assert lead['comparison'] == expected
    kind = 'direct_supplier_page' if large_page else 'read'
    assert calls == [('robots', 'https://mugs.example.net/robots.txt'), (kind, page), ('supplier_image', photo)]
    if from_discovery:
        assert current['research_web_search']['requests'] == 1
        hits = SupplierIndex(database).search('mugs', category='Public supplier discovery', area='UAE')
        assert [hit['url'] for hit in hits] == [page]
        job = database.fetch_one("SELECT usage_json FROM index_jobs WHERE source_id LIKE 'case-web-%'")
    else:
        job = database.fetch_one("SELECT usage_json FROM index_jobs WHERE source_id=?", (profile['id'],))
    usage = read_json(job['usage_json'])
    assert usage['requests'] == 3
    assert usage['published'] == 1
    if large_page:
        assert Decimal(usage['cost_aed']) == Decimal(usage['reserved_cost_aed']) == 0
        assert current['mandate']['public_research']['max_cost_aed'] == '0'
        assert (current['research_web_search'] is None) == (not from_discovery)
    assert not current['messages'] and not current['evidence']
    assert not database.fetch_one('SELECT 1 FROM outbox')

    if mode in {'zero_cost_reviewed', 'zero_cost_expansion'}:
        fresh_id = client.post('/api/sourcing-tasks', json={
            'goal': 'I need branded mugs', 'request_key': 'second-reviewed-mugs-case',
            'entry_intent': 'specialist_task', 'entry_capability': 'research',
        }).raise_for_status().json()['id']
        without_default_research(client,fresh_id)
        fresh_base = '/api/cases/' + fresh_id
        fresh_chat = fresh_base + '/agents/research/chat'
        setup = client.post(fresh_chat+'/reply', json={'message': 'Check suppliers across the UAE'}).raise_for_status().json()
        client.post(fresh_chat+'/start', json={'expected_basis': setup['basis'], 'terms_confirmed': False,
                                             'saved_records_only': True}).raise_for_status()
        fresh = client.get(fresh_base).raise_for_status().json()
        research = database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (fresh_id,))
        receipt = read_json(research['state_json'])['report_retrieval']
        assert receipt['pools']['public_index']['status'] == 'results'
        assert receipt['context_selection'] == [lead['document_id']]
        assert len(calls) == 3
        limits = {'max_requests': 3, 'minutes': 2, 'max_cost_aed': '0'}
        if mode == 'zero_cost_expansion':
            from saqr.workflows.research_web_search import tavily

            new_host = 'https://new-mugs.example.net'
            new_page = new_host + '/mugs'
            new_photo = new_host + '/Branded%20Mugs.webp'

            def discover(*args, **kwargs):
                assert len(calls) == 3
                return [{'url': page, 'title': 'Known supplier'},
                        {'url': 'https://www.mugs.example.net/other', 'title': 'Same supplier'},
                        {'url': new_page, 'title': 'New supplier'}]

            def read_new(kind, *, url, **kwargs):
                calls.append((kind, url))
                if kind == 'robots':
                    return {'sources': [{'text': 'User-agent: *\nAllow: /'}], 'response_bytes': 22}
                if kind == 'supplier_image':
                    assert url == new_photo
                    return {'photo': 'example=', 'response_bytes': 8}
                assert kind == 'direct_supplier_page' and url == new_page
                return {'sources': [{'url': url, 'title': 'Another ceramic mug supplier',
                                     'text': 'Delivery is available for teams across the UAE.',
                                     'original_text': (
                                         '<meta name="description" content="Shop our custom printed mugs and tumblers.">'
                                         '<img src="/Branded Mugs.webp" alt="Branded mugs">'
                                     )}],
                        'response_bytes': 120}

            key = tmp_path/'expansion-key'
            key.write_text('tvly-synthetic-test')
            key.chmod(0o600)
            monkeypatch.setenv('SAQR_TAVILY_API_KEY_FILE', str(key))
            monkeypatch.setattr(tavily, 'search', discover)
            monkeypatch.setattr(client.app.state.online_collection_reader, 'execute', read_new)
            limits.update(max_requests=4, discover_web=True)
        client.put(fresh_base+'/authority', json={
            'expected_version': fresh['active_authority_version'], 'reason': 'Check suppliers at AED 0',
            'mandate': {**fresh['mandate'], 'public_research': limits},
            'completion': fresh['completion'],
        }).raise_for_status()
        fresh = client.get(fresh_base).raise_for_status().json()
        assert fresh['research_online']['status'] == 'completed'
        if mode == 'zero_cost_expansion':
            assert fresh['research_web_search']['requests'] == 1
            assert calls[3:] == [('robots', new_host + '/robots.txt'), ('direct_supplier_page', new_page),
                                 ('supplier_image', new_photo)]
            hits = SupplierIndex(database).search('mugs', category='Public supplier discovery', area='UAE')
            assert [hit['url'] for hit in hits] == [new_page]
        else:
            assert calls.count(('direct_supplier_page', page)) == 2
        assert fresh['operating_budget']['committed_aed'] == '0'
        assert not database.fetch_one('SELECT 1 FROM outbox')

    if from_discovery:
        for goal, expected in [('i need branded mugs', 'results'), ('i need branded lanyards', 'zero'),
                               ('Find suppliers for how r u', 'zero')]:
            later_case = client.post('/api/sourcing-tasks', json={
                'goal': goal, 'request_key': f'reuse-discovered-page-{goal}',
                'entry_intent': 'specialist_task', 'entry_capability': 'research',
            }).raise_for_status().json()
            later_case = without_default_research(client,later_case['id'])
            later_route = '/api/cases/' + later_case['id']
            later_chat = later_route + '/agents/research/chat'
            setup = client.post(later_chat+'/reply', json={'message':'Check suppliers across the UAE'}).raise_for_status().json()
            client.post(later_chat+'/start', json={'expected_basis':setup['basis'], 'terms_confirmed':False,
                                                 'saved_records_only':True}).raise_for_status()
            later = client.get(later_route).raise_for_status().json()
            pools = later['research']['state']['report_retrieval']['pools']
            assert pools['public_index']['status'] == expected, pools['public_index']
        assert len(calls) == 3
        index['case_web_pages'] = False
        index['case_zero_cost_pages'] = False
        database.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',
                         (json_text(config), row['id']))
        assert not SupplierIndex(database).search('mugs', category='Public supplier discovery', area='UAE')


def test_discovered_page_requires_product_and_customization_evidence():
    from saqr.workflows.case_web_sources import discovery_source_text

    terms = ('branded', 'mugs')
    assert discovery_source_text({'text': 'Custom printed mug catalogue.'}, terms)
    assert discovery_source_text({'text': 'Custom branding for bottles.'}, terms) is None
    assert discovery_source_text({'text': 'Plain mugs in three colours.'}, terms) is None
    body = 'Ready stock and delivery across the UAE.'
    description = 'Shop our custom printed mugs and tumblers.'
    page = f'<meta name="description" content="{description}">'
    assert discovery_source_text({'text': body, 'original_text': page}, terms) == description + '\n' + body


def test_comparison_minimum_belongs_to_current_product():
    from saqr.integrations.search.supplier_preview import product_image, supplier_facts

    text = ('A matte ceramic mug for printed gifts.\n- Minimum order\n- 50 pieces\n'
            'Delivered across the UAE.\n## Related items\nMinimum order starts at 12 pieces.')
    page = ('<h1>Matte ceramic mug</h1><meta property="og:image" content="https://tracking.example.net/mug.webp">')
    assert supplier_facts(page, text)['minimum'] == 'Minimum order: 50 pieces'
    assert 'area' not in supplier_facts(page, text)
    assert product_image(page, 'https://mugs.example.net/mugs') is None
    assert 'minimum' not in supplier_facts('', 'Minimum order 12 pieces.\nMinimum order 40 pieces.')



def test_supplier_comparison_reads_labeled_public_address_and_delivery():
    from saqr.integrations.search.supplier_preview import supplier_facts

    page = """<h1>Wire Shelving</h1>
        <footer><p>We Deliver in</p><p><b>UAE:</b> Abu Dhabi, Dubai<br>Oman</p>
        <p>© Supplier Factory UAE</p></footer>
        <p>Address: Ajman Industrial Area 2</p>"""
    facts = supplier_facts(page, '© Supplier Factory UAE')
    assert facts['area'] == 'Address: Ajman Industrial Area 2'
    assert facts['delivery'] == 'We Deliver in UAE: Abu Dhabi, Dubai'


def test_product_photo_falls_back_to_the_same_origin_gallery():
    from saqr.integrations.search.supplier_preview import product_image

    page = ('<meta property="og:image" content="/img/logo.svg">'
            '<img alt="Enamel pins" src="https://cdn.example.org/other.webp">'
            '<img alt="Gallery example of a pin" data-src="/images/custom-pin.avif">')
    assert product_image(page, 'https://pins.example.net/', terms=['enamel','pins']) == (
        'https://pins.example.net/images/custom-pin.avif')


def test_supplier_preview_only_shows_unambiguous_unit_prices():
    from saqr.integrations.search.supplier_preview import supplier_facts

    assert supplier_facts('', 'From AED 7 per piece~~ AED 15~~')['price'] == 'From AED 7 / piece'
    assert supplier_facts('', 'Typical budget per piece\nUnder AED 25 / piece')['price'] == 'Under AED 25 / piece'
    assert supplier_facts('', 'AED 12.50 to 18 / unit\n## You may also like\nAED 3 per piece')['price'] == 'AED 12.50–18 / piece'
    assert 'price' not in supplier_facts('', 'Delivery AED 25\nAED 12 per piece\nAED 15 per piece')
    assert 'price' not in supplier_facts('', 'AED 40 to USD 50 / piece')
    assert 'price' not in supplier_facts('', 'AED 20 to 10 per piece')
    assert 'price' not in supplier_facts('', 'AED 70 per order')


def test_product_json_ld_precedes_share_image_and_remains_same_origin():
    from saqr.integrations.search.supplier_preview import product_image

    page = """<head><meta property="og:image" content="/share.png">
    <script type="application/ld+json">
    {"@graph":[{"@type":"Product","image":["https://elsewhere.example/one.png",
        {"@type":"ImageObject","contentUrl":"/product.jpg"}]}]}
    </script></head>"""
    assert product_image(page, 'https://mugs.example.net/mugs') == 'https://mugs.example.net/product.jpg'


def test_checked_supplier_page_only_projects_unambiguous_contact_links():
    from saqr.integrations.search.supplier_preview import supplier_facts

    page = """<a href="mailto:sales@example.net?subject=Mugs">Email</a>
    <a href="tel:+971 50 123 4567">Call</a><a href="tel:+971501234567">Phone</a>"""
    assert supplier_facts(page, '')['contact'] == {
        'email': 'sales@example.net', 'phone': '+971 50 123 4567',
    }
    other = '<a href="mailto:billing@example.net">Billing</a>'
    assert supplier_facts(page + other, '')['contact'] == {'phone': '+971 50 123 4567'}

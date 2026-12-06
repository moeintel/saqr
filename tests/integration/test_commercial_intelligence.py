"""Synthetic offers: never copy private supplier data into fixtures."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from threading import Event
import pytest
from fastapi.testclient import TestClient
from saqr.api.app import create_app
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.language.extraction.commercial import validate_sources
from saqr.model_service.service import ReplayModelService
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.storage.database import json_text

TEXT = 'AED\nLunch 170 people 2 days 180 each 61200 total\nManager 1 person 2 months 25000 rate 50000 total\nPackage 1000 includes lighting and audio\nManagement fee 11220\nSubtotal 112200 Grand total 123420\nVAT 5% added to final price\nMinimum 50% upfront\nVenue hire excluded\nCancellation costs incurred and committed third party costs apply'
S = lambda excerpt: {'page': 1, 'excerpt': excerpt}

def offer():
    return {
        'supplier_name': 'Synthetic supplier', 'currency': 'AED', 'currency_source': S('AED'),
        'quoted_subtotal': '112200', 'quoted_grand_total': '123420', 'total_source': S('Subtotal 112200 Grand total 123420'),
        'lines': [
            {'id':'lunch','category':'Hospitality','description':'Lunch','quantity':'170','duration':'2','unit':'Day','rate_basis':'quantity_duration','unit_rate':'180','quoted_total':'61200','source':S('Lunch 170 people 2 days 180 each 61200 total')},
            {'id':'manager','category':'Operations','description':'Manager','quantity':'1','duration':'2','unit':'Month','rate_basis':'quantity_duration','unit_rate':'25000','quoted_total':'50000','source':S('Manager 1 person 2 months 25000 rate 50000 total')},
            {'id':'package','category':'Production','description':'Package','rate_basis':'fixed','unit_rate':'1000','quoted_total':'1000','source':S('Package 1000 includes lighting and audio')},
            {'id':'lighting','parent_id':'package','category':'Production','description':'Lighting','rate_basis':'component','source':S('lighting')},
        ],
        'charges': [
            {'description':'Management fee','kind':'fee','amount':'11220','source':S('Management fee 11220')},
            {'description':'VAT','kind':'tax','percent':'5','base':'subtotal_plus_fees','base_status':'assumed','source':S('VAT 5% added to final price')},
        ],
        'conditions': [
            {'kind':'advance','text':'Minimum 50% upfront','percent':'50','source':S('Minimum 50% upfront')},
            {'kind':'exclusion','text':'Venue hire excluded','source':S('Venue hire excluded')},
            {'kind':'cancellation','text':'Cancellation costs incurred and committed third party costs apply','source':S('Cancellation costs incurred and committed third party costs apply')},
        ],
    }

def make_client(tmp_path, result=None, search=None):
    app = create_app(database_path=tmp_path/'db.sqlite',document_path=tmp_path/'docs',mailbox_path=tmp_path/'mail',web_path=tmp_path/'web',model_service=ReplayModelService({'commercial_extraction': result or offer()}),search_adapter=search)
    return TestClient(app, headers={"X-Saqr-Money-Contract":"decimal-v1"})

def prepare(client):
    case = client.post('/api/demo').json()
    base = f"/api/cases/{case['id']}"
    supplier = case['suppliers'][0]['id']
    doc = client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},files={'file':('synthetic.txt',TEXT.encode(),'text/plain')})
    assert doc.status_code == 201, doc.text
    payload = {'document_id':doc.json()['id'],'supplier_id':supplier,'request_key':'synthetic-analysis'}
    return base, payload

def test_service_arithmetic_groups_fees_tax_and_questions():
    data = CommercialOffer.model_validate(offer())
    validate_sources(data,[{'page':1,'text':TEXT}])
    assessment = analyse_offer(data)
    assert assessment['known_subtotal'] == '112200.00'
    assert assessment['before_tax'] == '123420.00'
    assert assessment['conditional_total'] == '129591.00'
    assert assessment['lines'][0]['formula'] == '170 × 2 × 180'
    assert assessment['lines'][3]['calculated_total'] is None
    assert assessment['commercial_action'] == 'HOLD'
    assert any(f['code'] == 'potential_management_overlap' for f in assessment['flags'])
    assert assessment['benchmark_status'] == 'No verified comparable benchmark available'

def test_missing_currency_and_arithmetic_mismatch_remain_unknown():
    raw = offer(); raw['currency'] = None; raw['currency_source'] = None
    raw['lines'][0]['duration'] = '1'
    assessment = analyse_offer(CommercialOffer.model_validate(raw))
    assert assessment['currency'] is None
    assert 'Currency is not explicitly stated' in assessment['unknowns']
    assert any(f['code'] == 'arithmetic_mismatch' for f in assessment['flags'])
    assert assessment['commercial_action'] == 'HOLD'

@pytest.mark.parametrize('mutation', ['invented_number','invented_excerpt','component_price','nan','duplicate_id'])
def test_invalid_or_unsupported_facts_are_rejected(mutation):
    raw = offer()
    if mutation == 'invented_number': raw['lines'][0]['unit_rate'] = '999'
    if mutation == 'invented_excerpt': raw['lines'][0]['source'] = S('Invented commitment')
    if mutation == 'component_price': raw['lines'][3]['unit_rate'] = '100'
    if mutation == 'nan': raw['lines'][0]['unit_rate'] = 'NaN'
    if mutation == 'duplicate_id': raw['lines'][1]['id'] = 'lunch'
    with pytest.raises(ValueError): validate_sources(CommercialOffer.model_validate(raw),[{'page':1,'text':TEXT}])

def test_benchmark_requires_equivalent_supported_current_evidence(client):
    # Positive fixture is now a complete permitted native quotation, not an
    # unsupported purchase label and a free-standing rate dictionary.
    repo=client.app.state.repository
    cid=repo.create_case(title='Fictional lunch benchmark',description='Lunch for 170 people over two days.',category='Hospitality',jurisdiction='UAE',language='en',mandate={'allowed_actions':['compare_offers'],'purchase_authority':False},completion={'minimum_comparable_quotes':1,'minimum_qualified_suppliers':1},requirements=[{'key':'available','label':'Available','value':True,'mandatory':True,'operator':'true'}],unresolved=[],data_label='development_fixture')
    base='/api/cases/'+cid;sid=client.post(base+'/suppliers',json={'name':'Fictional lunch supplier'}).json()['id']
    observed='Observed at: 2026-01-01T00:00:00+00:00'
    expiry='Valid until 2099-12-31T00:00:00+00:00.'
    clause='Lunch: 170 people 2 days 160 rate 54400 total'
    text='\n'.join(('AED',clause,'Tax AED 0.','Grand total AED 54400 including tax.',expiry,observed))
    native=dict(currency='AED',currency_source=S('AED'),quoted_grand_total='54400',quoted_total_basis='including_tax',
        total_source=S('Grand total AED 54400 including tax.'),
        lines=[dict(id='lunch',category='Hospitality',description='Lunch',quantity='170',duration='2',unit='Day',rate_basis='quantity_duration',unit_rate='160',quoted_total='54400',source=S(clause))],
        charges=[dict(kind='tax',description='Tax',amount='0',source=S('Tax AED 0.'))],
        conditions=[dict(kind='validity',text=expiry,source=S(expiry)),dict(kind='other',text=observed,source=S(observed))])
    upload=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},files={'file':('complete-benchmark.txt',text.encode(),'text/plain')})
    assert upload.status_code==201,upload.text
    doc=upload.json()['id']
    evidence=client.post(base+'/evidence',json=dict(supplier_id=sid,document_id=doc,claim_key='quotation',claim_type='commercial_terms',value={},evidence_status='supported',source_label='Native quotation',passage=text))
    quote=client.post(base+'/quotations',json=dict(supplier_id=sid,commercial=native,source_evidence_id=evidence.json()['id']))
    assert quote.status_code==201,quote.text
    recorded=client.post(base+'/evidence',json=dict(supplier_id=sid,document_id=doc,claim_key='benchmark',claim_type='commercial_benchmark',evidence_status='supported',source_label='Native benchmark',passage=clause,valid_until='2099-12-31T00:00:00+00:00',value={'line_id':'lunch','unit':'Day','quantity':'170','duration':'2','currency':'AED','unit_rate':'160','equivalent_scope_confirmed':True,'observed_at':'2026-01-01T00:00:00+00:00','observation_type':'quotation','comparison_basis':'same native service, basis and quantities'}))
    assert recorded.status_code==201,recorded.text
    benchmark=recorded.json();contexts=client.app.state.repository.financial_source_contexts(cid)
    target=deepcopy(native);target['lines'][0].update(unit_rate='180',quoted_total='61200',source=S('Lunch: 170 people 2 days 180 rate 61200 total'))
    target.update(quoted_grand_total='61200',total_source=S('Grand total AED 61200 including tax.'))
    target_text=text.replace(clause,target['lines'][0]['source']['excerpt']).replace('54400','61200')
    target_upload=client.post(base+'/documents',params={'agent':'comparison','supplier_id':sid},files={'file':('complete-target.txt',target_text.encode(),'text/plain')})
    assert target_upload.status_code==201,target_upload.text
    contexts=repo.financial_source_contexts(cid)
    target_source=contexts[target_upload.json()['id']]
    data=CommercialOffer.model_validate(target)
    result = analyse_offer(data,[benchmark],financial_source_contexts=contexts,source_context=target_source)['benchmarks'][0]
    assert result['conditional_opportunity'] == '6800.00'
    assert 'not a supplier commitment or realized saving' in result['outcome']
    for key,value in [('currency','USD'),('equivalent_scope_confirmed',False),('equivalent_scope_confirmed','false'),('equivalent_scope_confirmed','unconfirmed'),('duration','1'),('observed_at','2999-01-01T00:00:00+00:00')]:
        invalid=deepcopy(benchmark); invalid['value'][key]=value
        assert analyse_offer(data,[invalid],financial_source_contexts=contexts,source_context=target_source)['benchmarks'] == []

def test_upload_analyse_review_record_is_versioned_and_idempotent(tmp_path):
    client = make_client(tmp_path)
    base,payload=prepare(client)
    first=client.post(base+'/agents/comparison/analyses',json=payload)
    assert first.status_code == 201,first.text
    analysis=first.json()
    calls = client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v4-verified-questions'", (base.split('/')[-1],))
    assert len(calls) == 1 and calls[0]['status'] == 'succeeded'
    assert client.post(base+'/agents/comparison/analyses',json=payload).json()['id'] == analysis['id']
    assert len(client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v4-verified-questions'", (base.split('/')[-1],))) == 1
    record={'offer':analysis['body']['offer'],'review_note':'Reviewed quantities and unresolved conditions'}
    response=client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record)
    assert response.status_code == 201,response.text
    assert response.json()['revision'] == 3
    assert next(q for q in response.json()['case']['quotations'] if q['id'] == response.json()['id'])['commercial']['lines'][0]['duration'] == '2'
    repeated=client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record)
    assert repeated.json()['id'] == response.json()['id']
    record['offer']['lines'][0]['duration']='1'
    assert client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record).status_code == 409

def test_concurrent_analysis_requests_across_app_instances_call_model_once(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    second = make_client(tmp_path)

    class BlockingReplay(ReplayModelService):
        def __init__(self):
            super().__init__({'commercial_extraction': offer()})
            self.started = Event()
            self.release = Event()
            self.calls = 0

        def complete(self, request):
            self.calls += 1
            self.started.set()
            if not self.release.wait(timeout=5):
                raise ValueError('Test response was not released')
            return super().complete(request)

    model = BlockingReplay()
    client.app.state.flow.model = second.app.state.flow.model = model
    endpoint = base + '/agents/comparison/analyses'
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = pool.submit(client.post, endpoint, json=payload)
        try:
            assert model.started.wait(timeout=5)
            # A slow model request must not hold the database write lock.
            assert second.post('/api/demo').status_code == 201
            changed = second.post(endpoint, json={**payload, 'instruction': 'Different review focus'})
            assert changed.status_code == 409 and 'different agent inputs' in changed.text
            duplicate = second.post(endpoint, json=payload)
            assert duplicate.status_code == 409, duplicate.text
            assert 'already running' in duplicate.json()['detail']
            assert model.calls == 1
        finally:
            model.release.set()
        first = pending.result(timeout=5)
    assert first.status_code == 201, first.text
    repeated = second.post(endpoint, json=payload)
    assert repeated.status_code == 201
    assert repeated.json()['id'] == first.json()['id']
    assert model.calls == 1
    case_id = base.split('/')[-1]
    database = client.app.state.database
    assert len(database.fetch_all('SELECT id FROM agent_analyses WHERE case_id=?', (case_id,))) == 1
    assert len(database.fetch_all('SELECT id FROM model_calls WHERE case_id=?', (case_id,))) == 1
    assert database.fetch_one('SELECT status FROM agent_analysis_requests WHERE case_id=? AND request_key=?', (case_id, payload['request_key']))['status'] == 'completed'


def test_completed_request_key_cannot_silently_reuse_different_instructions(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    endpoint = base + '/agents/comparison/analyses'
    first = client.post(endpoint, json=payload)
    assert first.status_code == 201
    changed = client.post(endpoint, json={**payload, 'instruction': 'Different review focus'})
    assert changed.status_code == 409 and 'different agent inputs' in changed.text
    assert client.post(endpoint, json=payload).json()['id'] == first.json()['id']
    assert len(client.app.state.database.fetch_all('SELECT * FROM model_calls')) == 1


def test_failed_analysis_request_is_not_repeated_after_restart(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)

    class FailedReplay(ReplayModelService):
        def __init__(self):
            super().__init__({})
            self.calls = 0

        def complete(self, request):
            self.calls += 1
            raise ValueError('Simulated failed response after the provider call')

    model = FailedReplay()
    client.app.state.flow.model = model
    endpoint = base + '/agents/comparison/analyses'
    first = client.post(endpoint, json=payload)
    assert first.status_code == 409
    assert model.calls == 1
    reopened = make_client(tmp_path)
    reopened.app.state.flow.model = model
    repeated = reopened.post(endpoint, json=payload)
    assert repeated.status_code == 409
    assert 'request failed' in repeated.json()['detail']
    assert model.calls == 1
    assert len(reopened.app.state.database.fetch_all('SELECT id FROM model_calls')) == 1
    # A new request key is an explicit fresh attempt, never an automatic replay.
    reopened.app.state.flow.model = ReplayModelService({'commercial_extraction': offer()})
    explicit = reopened.post(endpoint, json={**payload, 'request_key': 'explicit-new-analysis'})
    assert explicit.status_code == 201, explicit.text


def test_interrupted_analysis_reservation_survives_restart_without_model_call(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    case_id = base.split('/')[-1]
    input_fingerprint = sha256(json_text({'agent':'comparison', 'supplier_id':payload['supplier_id'],
        'document_id':payload['document_id'], 'instruction':''}).encode()).hexdigest()
    client.app.state.database.execute(
        "INSERT INTO agent_analysis_requests(case_id,request_key,input_fingerprint,status,created_at,updated_at) VALUES (?,?,?,'pending',?,?)",
        (case_id, payload['request_key'], input_fingerprint, '2026-01-01T00:00:00+00:00', '2026-01-01T00:00:00+00:00'),
    )
    reopened = make_client(tmp_path)

    class NoModelCall(ReplayModelService):
        def complete(self, request):
            pytest.fail('An interrupted request must not repeat model work')

    reopened.app.state.flow.model = NoModelCall({})
    response = reopened.post(base + '/agents/comparison/analyses', json=payload)
    assert response.status_code == 409
    assert 'was interrupted' in response.json()['detail']
    assert reopened.app.state.database.fetch_all('SELECT id FROM model_calls') == []
    assert reopened.app.state.database.fetch_all('SELECT id FROM agent_analyses') == []


def test_completed_analysis_from_before_request_reservations_is_reused(tmp_path):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    endpoint = base + '/agents/comparison/analyses'
    first = client.post(endpoint, json=payload)
    assert first.status_code == 201
    client.app.state.database.execute('DELETE FROM agent_analysis_requests')
    reopened = make_client(tmp_path)
    repeated = reopened.post(endpoint, json=payload)
    assert repeated.status_code == 201
    assert repeated.json()['id'] == first.json()['id']
    assert len(reopened.app.state.database.fetch_all('SELECT id FROM model_calls')) == 1


def test_wrong_supplier_stale_inputs_and_wrong_role_cannot_record(tmp_path):
    client=make_client(tmp_path);base,payload=prepare(client)
    case=client.get(base).json()
    wrong={**payload,'supplier_id':case['suppliers'][1]['id']}
    assert client.post(base+'/agents/comparison/analyses',json=wrong).status_code == 403
    assert client.post(base+'/agents/brief/analyses',json=payload).status_code == 409
    analysis=client.post(base+'/agents/comparison/analyses',json=payload).json()
    client.post(base+'/suppliers',json={'name':'Additional supplier'})
    response=client.post(base+f"/agent-analyses/{analysis['id']}/record",json={'offer':analysis['body']['offer'],'review_note':'Reviewed offer'})
    assert response.status_code == 409
    assert 'changed' in response.text
    assert len(client.get(base).json()['quotations']) == 5

def test_reviewed_interpretation_updates_saved_assessment_and_keeps_original(tmp_path):
    client = make_client(tmp_path); base, payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses', json=payload).json()
    reviewed = deepcopy(analysis['body']['offer'])
    # Both numbers occur in the source; the buyer changes the charging interpretation.
    reviewed['lines'][0]['rate_basis'] = 'quantity'
    reviewed['lines'][0]['unit'] = 'person'  # The source explicitly says "170 people".
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json={
        'offer': reviewed, 'review_note': 'One charge per person; duration does not multiply this line',
    })
    assert response.status_code == 201, response.text
    saved = client.get(base+f"/agent-analyses/{analysis['id']}").json()
    assert saved['body']['original_offer'] == analysis['body']['offer']
    assert saved['body']['offer']['lines'][0]['rate_basis'] == 'quantity'
    assert saved['body']['assessment']['known_subtotal'] == '81600.00'
    assert any(f['code'] == 'arithmetic_mismatch' for f in saved['body']['assessment']['flags'])
    assert saved['body']['assessment']['commercial_action'] == 'HOLD'

def test_recording_offer_without_confirmed_requirements_succeeds(tmp_path):
    client = make_client(tmp_path); base, payload = prepare(client)
    revision = client.put(base+'/requirements', json={
        'requirements': [], 'correction_note': 'Clear the brief before reviewing a supplier offer',
    })
    assert revision.status_code == 200, revision.text
    analysis = client.post(base+'/agents/comparison/analyses', json=payload).json()
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json={
        'offer': analysis['body']['offer'], 'review_note': 'Record source; requirements still need buyer confirmation',
    })
    assert response.status_code == 201, response.text
    assert client.get(base+f"/agent-analyses/{analysis['id']}").json()['status'] == 'recorded'

def test_unsupported_model_source_is_not_saved(tmp_path):
    raw=offer();raw['lines'][0]['source']=S('Invented statement')
    client=make_client(tmp_path,raw);base,payload=prepare(client)
    assert client.post(base+'/agents/comparison/analyses',json=payload).status_code == 409
    assert client.get(base).json()['agent_analyses'] == []
    calls = client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v4-verified-questions'", (base.split('/')[-1],))
    assert len(calls) == 1 and calls[0]['status'] == 'failed'

def test_research_records_exact_search_and_preserves_discovery_boundary(tmp_path):
    replay=ReplaySearchAdapter([{'name':'Synthetic candidate','website':'https://example.test','passage':'Supplier offers photography','source_label':'Synthetic directory'}])
    client=make_client(tmp_path,search=replay);base,_=prepare(client)
    response=client.post(base+'/agents/research/search',json={'query':'photography suppliers Abu Dhabi'})
    assert response.status_code == 200
    assert response.json()['query'] == 'photography suppliers Abu Dhabi'
    assert response.json()['candidates'][0]['data_label'] == 'development_fixture'
    case=client.get(base).json()
    assert len(case['suppliers']) == 3
    assert any(item['event_type']=='market_search_completed' for item in case['activity'])
    client.post(base+'/stop',json={'reason':'Buyer stopped sourcing'})
    assert client.post(base+'/agents/research/search',json={'query':'another search'}).status_code == 409

def test_unconfigured_research_does_not_pretend_to_search_the_web(tmp_path):
    client=make_client(tmp_path);base,_=prepare(client)
    result=client.post(base+'/agents/research/search',json={'query':'photography suppliers'}).json()
    assert result['provider'] == 'internal_directory'  # Permitted local lookup, with no public search connection.
    assert result['candidates'] == []
    assert result['complete'] is False


@pytest.mark.parametrize('mutation', ['swapped_fields','reversed_exclusion','missing_conditions'])
def test_record_rejects_wrong_source_meaning_without_persisting_quote(tmp_path, mutation):
    client = make_client(tmp_path)
    base, payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses',json=payload).json()
    raw = deepcopy(analysis['body']['offer'])
    if mutation == 'swapped_fields':
        raw['lines'][0]['quantity'], raw['lines'][0]['unit_rate'] = '180','170'
    elif mutation == 'reversed_exclusion':
        raw['conditions'][1]['text'] = 'Venue hire included'
    else:
        raw['conditions'] = []
    before = client.get(base).json()['quotations']
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record",json={'offer':raw,'review_note':'Reject changed supplier facts'})
    assert response.status_code == 409, response.text
    assert client.get(base).json()['quotations'] == before


def table_pages():
    rows = [['1','Hospitality'],['Lunch','170','2','Day','180','61200'],['Subtotal','61200'],['Management fee','6120'],['Grand total','67320']]
    records = [{'text':' | '.join(row), 'cells':[{'text':cell} for cell in row]} for row in rows]
    return [{'page':1, 'rows':records, 'text':'\n'.join(row['text'] for row in records)+'\n- VAT 5% added to final price\n- Venue hire not included\n- Minimum 50% upfront\nSupplier | Client\nName:\nStamp/Signature'}]


@pytest.mark.parametrize('mutation', ['swapped_fields','missing_line','missing_fee','missing_totals','reversed_exclusion','missing_conditions'])
def test_explicit_table_facts_and_complete_conditions_are_required(mutation):
    from saqr.language.extraction.commercial import extract_table_offer
    pages = table_pages()
    raw = extract_table_offer(pages).model_dump()
    validate_sources(CommercialOffer.model_validate(raw), pages)
    if mutation == 'swapped_fields': raw['lines'][0]['quantity'],raw['lines'][0]['unit_rate'] = '180','170'
    elif mutation == 'missing_line': raw['lines'] = []
    elif mutation == 'missing_fee': raw['charges'] = [c for c in raw['charges'] if c['kind'] != 'fee']
    elif mutation == 'missing_totals': raw['quoted_subtotal'] = raw['quoted_grand_total'] = None
    elif mutation == 'reversed_exclusion': raw['conditions'][0]['text'] = '- Venue hire included'
    else: raw['conditions'] = []
    with pytest.raises(ValueError): validate_sources(CommercialOffer.model_validate(raw), pages)


def test_table_review_bounds_model_work_and_keeps_facts_in_code(repository):
    from saqr.language.extraction.commercial import extract_offer
    from saqr.model_service.service import ModelResponse
    class ReviewModel(ReplayModelService):
        def complete(self, request):
            assert request.task == 'commercial_review'
            from saqr.language.extraction.commercial import QUESTION_REVIEW_VERSION
            assert request.max_output_tokens == (1024 if request.prompt_version==QUESTION_REVIEW_VERSION else 4096) and request.reasoning_effort == 'low'
            assert 'lines' not in request.response_schema['properties']
            import json
            inputs = json.loads(request.prompt.split('\n',1)[1])
            if request.prompt_version==QUESTION_REVIEW_VERSION:
                return ModelResponse({'items':{key:dict(text_support='supported',materiality='material',source_association='supported')
                    for key in inputs['questions']}},'development_replay','fixture','1',1)
            assert inputs['source_pages'] == table_pages()
            assert inputs['open_buyer_questions'] == ['Confirm the required buyer scope']
            source = next(item for item in inputs['source_passages'] if 'Minimum 50%' in item['excerpt'])
            return ModelResponse({'observations':[{'dimension':'terms','question':'Confirm the advance payment base?',
                'source_ids':[source['source_id']]}]}, 'development_replay','fixture','1',1)
    from conftest import create_case
    case=create_case(repository)
    offer_data, attribution = extract_offer(ReviewModel({}), table_pages(), case, repository=repository, operation_key='table-review', buyer_questions=['Confirm the required buyer scope'])
    assert len(offer_data.lines) == 1 and offer_data.lines[0].quantity == '170'
    assert len(offer_data.conditions) == 2 and all('Signature' not in c.text for c in offer_data.conditions)
    assert offer_data.observations[0].dimension == 'terms'
    assert attribution['fact_method'] == 'explicit_table' and attribution['prompt_version'] == 'commercial-review-v11-verified-question-batches'


def test_model_failure_and_table_fallback_have_separate_ledger_records(tmp_path):
    from saqr.model_service.service import ModelUnavailable
    class FailingModel(ReplayModelService):
        model_id = 'configured-model'
        def complete(self, request):
            raise ModelUnavailable('Configured model test failure', attribution={'provider':'openai_compatible',
                'model_id':self.model_id,'model_version':'resolved-model','latency_ms':57,'input_units':20,'output_units':3})
    client = make_client(tmp_path)
    client.app.state.flow.model = FailingModel({})
    base, payload = prepare(client)
    response = client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code == 201, response.text
    assert response.json()['body']['offer']['lines'] == []
    assert response.json()['body']['offer']['unresolved']
    assert response.json()['body']['assessment']['commercial_action'] == 'HOLD'
    calls = client.app.state.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? ORDER BY rowid',(base.split('/')[-1],))
    assert [(c['status'],c['model_id']) for c in calls] == [('failed','configured-model'),('fallback','not_configured')]
    assert (calls[0]['model_version'],calls[0]['latency_ms'],calls[0]['input_units'],calls[0]['output_units']) == ('resolved-model',57,20,3)
    assert calls[0]['error'] == 'model_request_failed'


def test_rebuilding_comparison_holds_previously_saved_wrong_source_facts(tmp_path):
    from saqr.storage.database import json_text
    client = make_client(tmp_path)
    base, payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses',json=payload).json()
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record",json={
        'offer':analysis['body']['offer'],'review_note':'Record unchanged source facts'})
    assert response.status_code == 201, response.text
    raw = deepcopy(analysis['body']['offer'])
    raw['lines'][0]['quantity'],raw['lines'][0]['unit_rate'] = '180','170'
    client.app.state.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?', (json_text(raw), response.json()['id']))
    rebuilt = client.post(base+'/compare')
    assert rebuilt.status_code == 200, rebuilt.text
    row = next(row for row in rebuilt.json()['comparison'] if row['supplier_id'] == payload['supplier_id'])
    assert row['commercial_action'] == 'HOLD' and not row['eligible']
    assert any('retained source fields or clauses' in text for text in row['unknowns'])
    assert rebuilt.json()['recommendation']['supplier_id'] != payload['supplier_id']


def test_components_cannot_move_between_separately_priced_groups():
    from saqr.language.extraction.commercial import extract_table_offer
    rows=[]
    for number,name in [(1,'Scenery'),(2,'Sound')]:
        rows += [[str(number),name], [f'{name} bundle','1','1','Package','200','200'],
                 [f'{name} component A','1','1','Day'],[f'{name} component B','2','1','Day'],[f'{name} component C','3','1','Day']]
    records=[{'text':' | '.join(row),'cells':[{'text':text} for text in row]} for row in rows]
    pages=[{'page':1,'rows':records,'text':'\n'.join(row['text'] for row in records)}]
    raw=extract_table_offer(pages).model_dump()
    validate_sources(CommercialOffer.model_validate(raw),pages)
    child=next(row for row in raw['lines'] if row['parent_id']=='section_1')
    child['parent_id']='section_2'
    with pytest.raises(ValueError,match='attached to their quoted group'):
        validate_sources(CommercialOffer.model_validate(raw),pages)


def test_assumed_tax_base_cannot_become_supplier_stated_without_source():
    from saqr.language.extraction.commercial import extract_table_offer
    pages=table_pages();raw=extract_table_offer(pages).model_dump()
    tax=next(charge for charge in raw['charges'] if charge['kind']=='tax')
    tax['base_status']='stated'
    with pytest.raises(ValueError): validate_sources(CommercialOffer.model_validate(raw),pages)


def test_review_cannot_select_a_missing_source_id(repository):
    from saqr.language.extraction.commercial import extract_offer
    model=ReplayModelService({'commercial_review':{'observations':[
        {'dimension':'terms','question':'Confirm the fee scope?','source_ids':['invented_source']}]}})
    from saqr.language.extraction.commercial import CommercialQuestionsWithheld
    with pytest.raises(CommercialQuestionsWithheld) as withheld:
        from conftest import create_case
        extract_offer(model,table_pages(),create_case(repository),repository=repository,operation_key='source-review')
    assert withheld.value.reason=='verification_invalid'


def test_buyer_currency_date_survive_reopen_without_upgrading_supplier_evidence(tmp_path):
    raw = offer(); raw['currency'] = None; raw['currency_source'] = None
    client = make_client(tmp_path, raw); base, payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses', json=payload).json()
    reviewed = deepcopy(analysis['body']['offer'])
    reviewed['buyer_assumptions'] = {'currency':'aed','delivery_date':'2027-05-14','note':'Buyer planning assumptions; ask supplier to confirm.'}
    request = {'offer':reviewed,'review_note':'Buyer planning assumptions; ask supplier to confirm.'}
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json=request)
    assert response.status_code == 201, response.text
    reopened = make_client(tmp_path).get(base).json()
    quote = next(q for q in reopened['quotations'] if q['id'] == response.json()['id'])
    assert quote['currency'] == 'AED'
    assert quote['commercial']['currency'] is None
    assert quote['commercial']['currency_source'] is None
    assert quote['commercial']['buyer_assumptions']['delivery_date'] == '2027-05-14'
    evidence = next(e for e in reopened['evidence'] if e['id'] == quote['source_evidence_id'])
    assert 'buyer_assumptions' not in evidence['value']
    assert evidence['value']['currency'] is None
    saved = make_client(tmp_path).get(base+f"/agent-analyses/{analysis['id']}").json()
    assert saved['body']['original_offer']['buyer_assumptions'] is None
    assessment = saved['body']['assessment']
    assert assessment['currency'] == 'AED' and assessment['supplier_currency'] is None
    assert assessment['commercial_action'] == 'HOLD'
    assert any('supplier confirmation' in q and '2027-05-14' in q for q in assessment['questions'])
    assert not reopened['latest_decision_package']['comparison'][0]['eligible']
    repeat = client.post(base+f"/agent-analyses/{analysis['id']}/record", json=request)
    assert repeat.json()['id'] == response.json()['id']
    request['offer']['buyer_assumptions']['delivery_date'] = '2027-05-15'
    assert client.post(base+f"/agent-analyses/{analysis['id']}/record", json=request).status_code == 409


@pytest.mark.parametrize('assumptions', [
    {'currency':'USD','note':'Cannot override supplier currency'},
    {'delivery_date':'2027-02-30','note':'Reject an impossible date'},
    {'delivery_date':'20270514','note':'Require ISO calendar date'},
])
def test_invalid_buyer_assumptions_are_rejected_without_saving(tmp_path, assumptions):
    client = make_client(tmp_path); base, payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses', json=payload).json()
    raw = analysis['body']['offer']; raw['buyer_assumptions'] = assumptions
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json={'offer':raw,'review_note':'Buyer review'})
    assert response.status_code == 422
    assert len(client.get(base).json()['quotations']) == 5


def test_model_cannot_invent_buyer_assumptions_even_with_buyer_instruction(tmp_path):
    raw = offer();raw['buyer_assumptions'] = {'currency':'AED','delivery_date':'2027-05-14','note':'Invented by model'}
    client = make_client(tmp_path, raw);base,payload = prepare(client)
    payload['instruction'] = 'Assume delivery 14 May 2027'
    response = client.post(base+'/agents/comparison/analyses', json=payload)
    assert response.status_code == 409
    assert 'cannot create buyer assumptions' in response.text
    assert not client.get(base).json()['agent_analyses']


def test_existing_recorded_quotation_retry_accepts_new_optional_field(tmp_path):
    client = make_client(tmp_path); base,payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses', json=payload).json()
    request = {'offer':analysis['body']['offer'],'review_note':'Reviewed source'}
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json=request)
    assert response.status_code == 201
    import json
    legacy = deepcopy(analysis['body']['offer']); legacy.pop('buyer_assumptions')
    client.app.state.database.execute('UPDATE quotations SET commercial_json=? WHERE id=?',(json.dumps(legacy),response.json()['id']))
    repeat = client.post(base+f"/agent-analyses/{analysis['id']}/record", json=request)
    assert repeat.status_code == 201 and repeat.json()['id'] == response.json()['id']


def test_existing_007_database_can_save_the_review_after_upgrade(tmp_path):
    client = make_client(tmp_path);base,payload = prepare(client)
    analysis = client.post(base+'/agents/comparison/analyses',json=payload).json()
    # Reproduce the schema already installed before quotation_id joined 007.
    database = client.app.state.database
    database.execute('ALTER TABLE agent_analyses DROP COLUMN quotation_id')
    database.execute("DELETE FROM schema_migrations WHERE version='008_analysis_quotation_link'")
    before = database.fetch_all('SELECT * FROM agent_analyses')
    reopened = make_client(tmp_path)
    assert reopened.app.state.database.fetch_all('SELECT id,status,body_json FROM agent_analyses') == [{k:row[k] for k in ['id','status','body_json']} for row in before]
    response = reopened.post(base+f"/agent-analyses/{analysis['id']}/record",json={'offer':analysis['body']['offer'],'review_note':'Review existing retained source after schema upgrade'})
    assert response.status_code == 201, response.text
    assert reopened.get(base+f"/agent-analyses/{analysis['id']}").json()['quotation_id'] == response.json()['id']
    assert reopened.app.state.database.fetch_all('PRAGMA foreign_key_check') == []


def test_portfolio_retains_service_offer_and_buyer_context(tmp_path):
    client=make_client(tmp_path);base,payload=prepare(client)
    analysis=client.post(base+'/agents/comparison/analyses',json=payload).json()
    raw=analysis['body']['offer'];raw['buyer_assumptions']={'delivery_date':'2027-05-14','note':'Buyer plans this date; supplier confirmation needed'}
    saved=client.post(base+f"/agent-analyses/{analysis['id']}/record",json={'offer':raw,'review_note':'Buyer review'}).json()
    quotes=client.get('/api/portfolio/quotations',params={'data_class':'fixture','case_id':base.split('/')[-1]}).json()['items']
    quote=next(q for q in quotes if q['id']==saved['id'])
    assert quote['commercial']['quoted_grand_total']=='123420'
    assert quote['commercial']['buyer_assumptions']['delivery_date']=='2027-05-14'
    assert 'commercial_json' not in quote
    suppliers=client.get('/api/portfolio/suppliers',params={'data_class':'fixture','case_id':base.split('/')[-1]}).json()['items']
    supplier=next(s for s in suppliers if s['id']==payload['supplier_id'])
    assert supplier['latest_quotation']['commercial']==quote['commercial']


def test_model_number_schema_keeps_units_separate_and_runtime_validation_strict():
    schema=CommercialOffer.model_json_schema()
    numeric=schema['$defs']['OfferLine']['properties']['quantity']['anyOf'][0]
    assert numeric['pattern']==r'^\d+(?:\.\d+)?$'
    assert 'No units' in numeric['description']
    raw=offer();raw['lines'][0]['quantity']='170 people'
    with pytest.raises(ValueError,match='decimal amount'):
        CommercialOffer.model_validate(raw)


def test_sentence_final_prices_match_sources_without_accepting_decimal_fragments():
    from saqr.language.extraction.commercial import numbers
    assert numbers('Total 1,000. Fee 50.25. Tax 5%.') == {Decimal('1000'),Decimal('50.25'),Decimal('5')}
    assert numbers('Version v2; identifier X50; decimal 50.25.') == {Decimal('50.25')}
    raw=offer();raw['lines'][2]['source']=S('Package fixed amount 1000 includes lighting and audio.')
    pages=[{'page':1,'text':TEXT.replace('Package 1000 includes lighting and audio','Package fixed amount 1000 includes lighting and audio.')}]
    validate_sources(CommercialOffer.model_validate(raw),pages)
    raw['lines'][2]['quantity']='1'
    with pytest.raises(ValueError,match='not present'):
        validate_sources(CommercialOffer.model_validate(raw),pages)


def test_model_bullet_formatting_is_copied_from_its_verified_source(tmp_path):
    raw=offer()
    for condition in raw['conditions']:
        condition['source']['excerpt']='- '+condition['text']
    client=make_client(tmp_path,raw)
    case=client.post('/api/demo').json();base=f"/api/cases/{case['id']}";supplier=case['suppliers'][0]['id']
    # Only the supplier terms are bulleted; preceding totals stay separate.
    text=TEXT.split('\nMinimum 50%')[0]+'\n'+'\n'.join(c['source']['excerpt'] for c in raw['conditions'])
    doc=client.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},files={'file':('bullets.txt',text.encode(),'text/plain')}).json()
    response=client.post(base+'/agents/comparison/analyses',json={'document_id':doc['id'],'supplier_id':supplier,'request_key':'bullet-canonicalization'})
    assert response.status_code==201,response.text
    assert all(c['text']==c['source']['excerpt'] for c in response.json()['body']['offer']['conditions'])


def test_price_preamble_is_not_a_supplier_condition_and_wrapped_terms_stay_whole():
    from saqr.language.extraction.commercial import source_terms
    pages=[{'page':1,'text':'Subtotal 1000\nGrand total before tax 1100.\n- VAT 5% added to final price.\n- Minimum 50% upfront,\n  before work commences.\n- Venue hire is not included.\n- Advance based on subtotal.'}]
    clauses=list(source_terms(pages))
    assert [c['excerpt'] for c in clauses]==['- VAT 5% added to final price.','- Minimum 50% upfront,\n  before work commences.','- Venue hire is not included.','- Advance based on subtotal.']


def test_model_duplicate_tax_condition_does_not_create_a_second_obligation(tmp_path):
    raw=offer()
    raw['conditions'].append({'kind':'other','text':'VAT 5% added to final price','source':S('VAT 5% added to final price')})
    client=make_client(tmp_path,raw);base,payload=prepare(client)
    response=client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code==201,response.text
    saved=response.json()['body']['offer']
    assert len(saved['conditions'])==3
    assert sum(c['kind']=='tax' for c in saved['charges'])==1
    assert response.json()['body']['assessment']['conditional_total']=='129591.00'


@pytest.mark.parametrize('text,kind,amount', [
    ('Tax Rate: (0.000000) $0.00', 'tax', '0.00'),
    ('VAT £12.50', 'tax', '12.50'),
    ('Fee €25.00', 'fee', '25.00'),
])
def test_symbol_charge_amounts_are_retained_without_inferring_currency(text, kind, amount):
    from saqr.language.extraction.commercial import extract_table_offer
    pages = [{'page': 1, 'text': text, 'rows': []}]
    raw = {'charges': [{'description': kind, 'kind': kind, 'amount': amount,
                       'percent': None, 'source': S(text)}]}
    result = CommercialOffer.model_validate(raw)
    validate_sources(result, pages)
    fallback = extract_table_offer(pages)
    validate_sources(fallback, pages)
    assert result.currency is None and fallback.currency is None
    assert fallback.charges[0].amount == amount
    assert fallback.charges[0].percent is None
    assert fallback.charges[0].source.excerpt == text


@pytest.mark.parametrize('text,amount,percent', [
    ('Tax Rate: (0.000000) $0.00', '0', '0'),
    ('Tax 5% plus $5.00', None, '5'),
    ('Tax $5.00 plus fee $2.00', '5.00', None),
    ('Tax 5% on subtotal $100.00 plus fee $2.00', None, '5'),
    ('Tax 5% on subtotal $100.00 or subtotal $200.00', None, '5'),
    ('Tax 5% on subtotal $5.00 plus tax $5.00', None, '5'),
    ('Tax 5% on subtotal $100.00', '100.00', None),
])
def test_symbol_support_keeps_conflicting_charge_bases_rejected(text, amount, percent):
    raw = {'charges': [{'description': 'Tax', 'kind': 'tax', 'amount': amount,
                       'percent': percent, 'source': S(text)}]}
    with pytest.raises(ValueError):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': text}])


@pytest.mark.parametrize('clause,base', [
    ('Tax 5% on subtotal $100.00', 'subtotal'),
    ('VAT 5% on subtotal £100.00', 'subtotal'),
    ('Tax 5% on subtotal EUR 100.00', 'subtotal'),
    ('Tax 5% on subtotal AED 100.00', 'subtotal'),
    ('Tax 5% on subtotal plus fees $100.00', 'subtotal_plus_fees'),
    ('Tax 5% on final price $100.00', 'subtotal_plus_fees'),
    ('Tax 5% on total before tax $100.00', 'subtotal_plus_fees'),
    ('Tax 5% on subtotal $0.00', 'subtotal'),
    ('Tax 5% on subtotal $9007199254740993.01', 'subtotal'),
    ('Tax 5% on subtotal $0.00000000000000000001', 'subtotal'),
])
def test_explicit_percentage_base_is_not_a_fixed_charge(clause, base):
    from saqr.language.extraction.commercial import extract_table_offer
    pages = [{'page': 1, 'text': clause, 'rows': []}]
    raw = {'charges': [{'description': 'Tax', 'kind': 'tax', 'amount': None,
                       'percent': '5', 'base': base, 'base_status': 'stated',
                       'source': S(clause)}]}
    result = CommercialOffer.model_validate(raw)
    validate_sources(result, pages)
    assert result.charges[0].amount is None
    assert result.charges[0].percent == '5'
    assert result.charges[0].base == base
    assert result.currency is None
    fallback = extract_table_offer(pages)
    validate_sources(fallback, pages)
    assert fallback.charges[0].amount is None
    assert fallback.charges[0].percent == '5'
    assert fallback.charges[0].base_status == 'assumed'
    assert fallback.charges[0].source.excerpt == clause


def test_percentage_tax_base_survives_native_analysis_without_becoming_a_charge(tmp_path):
    text = 'Currency USD\nItem USD 100.00\nTax 5% on subtotal $100.00'
    raw = {'currency': 'USD', 'currency_source': S('Currency USD'),
           'lines': [{'id': 'item', 'category': 'Goods', 'description': 'Item',
                      'rate_basis': 'fixed', 'unit_rate': '100.00', 'quoted_total': '100.00',
                      'source': S('Item USD 100.00')}],
           'charges': [{'description': 'Tax', 'kind': 'tax', 'amount': None, 'percent': '5',
                        'base': 'subtotal', 'base_status': 'stated',
                        'source': S('Tax 5% on subtotal $100.00')}]}
    client = make_client(tmp_path, raw)
    case = client.post('/api/demo').json()
    base = f"/api/cases/{case['id']}"
    supplier_id = case['suppliers'][0]['id']
    document = client.post(base + '/documents', params={'agent': 'comparison', 'supplier_id': supplier_id},
        files={'file': ('percentage-tax.txt', text.encode(), 'text/plain')})
    assert document.status_code == 201, document.text
    response = client.post(base + '/agents/commercial_intelligence/analyses',
        json={'document_id': document.json()['id'], 'supplier_id': supplier_id,
              'request_key': 'percentage-tax-base'})
    assert response.status_code == 201, response.text
    body = response.json()['body']
    assert body['offer']['currency'] == 'USD'
    assert body['offer']['charges'][0]['percent'] == '5'
    assert body['offer']['charges'][0]['amount'] is None
    assert body['offer']['charges'][0]['source'] == S('Tax 5% on subtotal $100.00')
    assert body['assessment']['known_subtotal'] == '100.00'
    assert body['assessment']['conditional_total'] == '105.00'
    assert body['assessment']['commercial_action'] == 'HOLD'


@pytest.mark.parametrize('citation', ['scope', 'price', 'joined'])
def test_plain_price_requires_its_complete_price_row(citation):
    price = 'Surfacing with installation AED 720.00'
    scope = 'Approximately 40 square feet.'
    text = price + '\n' + scope
    raw = {'lines': [{'id': 'surface', 'category': 'Site', 'description': 'Surfacing',
                     'rate_basis': 'fixed', 'unit_rate': '720.00', 'quoted_total': '720.00',
                     'source': S({'scope': scope, 'price': price, 'joined': text}[citation])}]}
    data = CommercialOffer.model_validate(raw)
    if citation == 'price':
        validate_sources(data, [{'page': 1, 'text': text}])
    else:
        with pytest.raises(ValueError):
            validate_sources(data, [{'page': 1, 'text': text}])


@pytest.mark.parametrize('mutation', ['none', 'missing_parent', 'zero_rate', 'zero_total'])
def test_included_components_have_a_parent_and_null_prices(mutation):
    text = 'Package AED 900.00 includes a slide.'
    child = {'id': 'slide', 'category': 'Play', 'description': 'Slide',
             'rate_basis': 'component', 'parent_id': 'package',
             'unit_rate': None, 'quoted_total': None, 'source': S('slide')}
    if mutation == 'missing_parent': child['parent_id'] = None
    if mutation == 'zero_rate': child['unit_rate'] = '0'
    if mutation == 'zero_total': child['quoted_total'] = '0'
    raw = {'lines': [{'id': 'package', 'category': 'Play', 'description': 'Package',
                     'rate_basis': 'fixed', 'unit_rate': '900.00', 'quoted_total': '900.00',
                     'source': S(text)}, child]}
    if mutation == 'none':
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': text}])
    else:
        with pytest.raises(ValueError): CommercialOffer.model_validate(raw)

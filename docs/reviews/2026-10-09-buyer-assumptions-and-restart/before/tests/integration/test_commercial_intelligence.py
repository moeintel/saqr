"""Synthetic offers: never copy private supplier data into fixtures."""
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from saqr.api.app import create_app
from saqr.contracts.commercial import CommercialOffer
from saqr.agents.commercial_analysis import analyse_offer
from saqr.language.extraction.commercial import validate_sources
from saqr.model_service.service import ReplayModelService
from saqr.integrations.search.replay import ReplaySearchAdapter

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
    return TestClient(app)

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

def test_benchmark_requires_equivalent_supported_current_evidence():
    data = CommercialOffer.model_validate(offer())
    benchmark = {'id':'benchmark','claim_type':'commercial_benchmark','evidence_status':'supported','value':{'line_id':'lunch','unit':'Day','quantity':'170','duration':'2','currency':'AED','unit_rate':'160','equivalent_scope_confirmed':True,'observed_at':'2026-01-01T00:00:00+00:00','observation_type':'purchase','comparison_basis':'same service and quantities'}}
    result = analyse_offer(data,[benchmark])['benchmarks'][0]
    assert result['conditional_opportunity'] == '6800.00'
    assert 'not a supplier commitment or realized saving' in result['outcome']
    for key,value in [('currency','USD'),('equivalent_scope_confirmed',False),('equivalent_scope_confirmed','false'),('equivalent_scope_confirmed','unconfirmed'),('duration','1'),('observed_at','2999-01-01T00:00:00+00:00')]:
        invalid=deepcopy(benchmark); invalid['value'][key]=value
        assert analyse_offer(data,[invalid])['benchmarks'] == []

def test_upload_analyse_review_record_is_versioned_and_idempotent(tmp_path):
    client = make_client(tmp_path)
    base,payload=prepare(client)
    first=client.post(base+'/agents/comparison/analyses',json=payload)
    assert first.status_code == 201,first.text
    analysis=first.json()
    calls = client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v1'", (base.split('/')[-1],))
    assert len(calls) == 1 and calls[0]['status'] == 'succeeded'
    assert client.post(base+'/agents/comparison/analyses',json=payload).json()['id'] == analysis['id']
    assert len(client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v1'", (base.split('/')[-1],))) == 1
    record={'offer':analysis['body']['offer'],'review_note':'Reviewed quantities and unresolved conditions'}
    response=client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record)
    assert response.status_code == 201,response.text
    assert response.json()['revision'] == 3
    assert next(q for q in response.json()['case']['quotations'] if q['id'] == response.json()['id'])['commercial']['lines'][0]['duration'] == '2'
    repeated=client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record)
    assert repeated.json()['id'] == response.json()['id']
    record['offer']['lines'][0]['duration']='1'
    assert client.post(base+f"/agent-analyses/{analysis['id']}/record",json=record).status_code == 409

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
    response = client.post(base+f"/agent-analyses/{analysis['id']}/record", json={
        'offer': reviewed, 'review_note': 'One charge per person; duration does not multiply this line',
    })
    assert response.status_code == 201, response.text
    saved = client.get(base+f"/agent-analyses/{analysis['id']}").json()
    assert saved['body']['original_offer'] == analysis['body']['offer']
    assert saved['body']['offer']['lines'][0]['rate_basis'] == 'quantity'
    assert saved['body']['assessment']['known_subtotal'] == '81600.00'
    assert any(f['code'] == 'arithmetic_mismatch' for f in saved['body']['assessment']['flags'])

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
    calls = client.app.state.repository.database.fetch_all("SELECT * FROM model_calls WHERE case_id=? AND prompt_version='commercial-extraction-v1'", (base.split('/')[-1],))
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
    assert result['provider'] == 'unconfigured'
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


def test_table_review_bounds_model_work_and_keeps_facts_in_code():
    from saqr.language.extraction.commercial import extract_offer
    from saqr.model_service.service import ModelResponse
    class ReviewModel:
        def complete(self, request):
            assert request.task == 'commercial_review'
            assert request.max_output_tokens == 4096 and request.reasoning_effort == 'low'
            assert 'lines' not in request.response_schema['properties']
            import json
            inputs = json.loads(request.prompt.split('\n',1)[1])
            assert inputs['open_buyer_questions'] == ['Confirm the required buyer scope']
            source = next(item for item in inputs['source_passages'] if 'Minimum 50%' in item['excerpt'])
            return ModelResponse({'observations':[{'dimension':'terms','question':'Confirm the advance payment base?',
                'source_id':source['source_id']}]}, 'development_replay','fixture','1',1)
    offer_data, attribution = extract_offer(ReviewModel(), table_pages(), 'test-case', buyer_questions=['Confirm the required buyer scope'])
    assert len(offer_data.lines) == 1 and offer_data.lines[0].quantity == '170'
    assert len(offer_data.conditions) == 2 and all('Signature' not in c.text for c in offer_data.conditions)
    assert offer_data.observations[0].dimension == 'terms'
    assert attribution['fact_method'] == 'explicit_table' and attribution['prompt_version'] == 'commercial-review-v2'


def test_model_failure_and_table_fallback_have_separate_ledger_records(tmp_path):
    from saqr.model_service.service import ModelUnavailable
    class FailingModel:
        model_id = 'configured-model'
        def complete(self, request):
            raise ModelUnavailable('Configured model test failure', attribution={'provider':'openai_compatible',
                'model_id':self.model_id,'model_version':'resolved-model','latency_ms':57,'input_units':20,'output_units':3})
    client = make_client(tmp_path)
    client.app.state.flow.model = FailingModel()
    base, payload = prepare(client)
    response = client.post(base+'/agents/comparison/analyses',json=payload)
    assert response.status_code == 201, response.text
    calls = client.app.state.database.fetch_all('SELECT * FROM model_calls WHERE case_id=? ORDER BY rowid',(base.split('/')[-1],))
    assert [(c['status'],c['model_id']) for c in calls] == [('failed','configured-model'),('fallback','not_configured')]
    assert (calls[0]['model_version'],calls[0]['latency_ms'],calls[0]['input_units'],calls[0]['output_units']) == ('resolved-model',57,20,3)
    assert calls[0]['error'] == 'Configured model test failure'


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


def test_review_cannot_select_a_missing_source_id():
    from saqr.language.extraction.commercial import extract_offer
    model=ReplayModelService({'commercial_review':{'observations':[
        {'dimension':'terms','question':'Confirm the fee scope?','source_id':'invented_source'}]}})
    with pytest.raises(ValueError,match='unknown source passage'):
        extract_offer(model,table_pages(),'test-case')

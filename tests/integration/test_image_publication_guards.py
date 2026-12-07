"""Native image races with accounted offline transport, never real inference."""
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import json

import pytest

from saqr.controls.operations import acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.providers import openai_compatible as wire_module
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import request_cost, request_input_bound
from saqr.workflows import agent_documents
from test_commercial_image_inputs import prepare, PASS, ImageReplay
from test_shared_budget import mandate


def paid_source(tmp_path, monkeypatch, *, recorded=False):
    for key in ['SAQR_MODEL_INPUT_AED_PER_MILLION','SAQR_MODEL_OUTPUT_AED_PER_MILLION']:
        monkeypatch.setenv(key, '1')
    provider = OpenAIProvider(base_url='https://api.openai.com', api_key='offline-authored-key')
    client, provider, base, payload = prepare(tmp_path, provider)
    repo = client.app.state.repository; case = base.rsplit('/', 1)[1]
    mandate(repo, case, '1')
    actor = client.app.state.access.ensure_development_principal().id
    permit = None
    if recorded:
        repo.database.execute("UPDATE cases SET data_label='recorded_case' WHERE id=?", (case,))
        with acting_as(actor):
            permit = ProviderDataPermissions(repo).approve(case_id=case,
                provider_binding=client.app.state.flow.model.binding_id, tasks=['commercial_extraction'],
                approved_by=actor, terms_confirmed=True, hours=1,
                reason='Authored offline image permission fixture; no real source or provider call.')
    doc = repo.database.fetch_one('SELECT * FROM documents WHERE id=?', (payload['document_id'],))
    return client, provider, repo, case, base, payload, Path(doc['storage_path']), permit


def offline_transport(monkeypatch, provider, *, during_read=None, during_send=None):
    observed = {'requests': [], 'sends': []}
    builder = provider.request_body
    def capture_request(request):
        observed['requests'].append(request)
        return builder(request)
    monkeypatch.setattr(provider, 'request_body', capture_request)

    class Reply:
        status = 200
        headers = {'x-request-id': 'authored-image-provider-id'}
        def __init__(self, body): self.body = body
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size=-1):
            if during_read: during_read(observed)
            return self.body

    def send(wire, **options):
        observed['sends'].append(wire)
        if during_send: during_send(observed)
        # The generation packet uses hosted strict schema; the existing
        # verifier may use JSON-object output with complete local validation.
        schema = json.loads(wire.data)['response_format'].get('json_schema', {}).get(
            'schema', observed['requests'][-1].response_schema)
        if 'visual_findings' in schema['properties']:
            content = {'lines': [], 'conditions': [], 'subtotal_source': None, 'total_source': None,
                'observations': [], 'visual_findings': [{'image': 0, 'readability': 'partial',
                    'observations': [{'kind': 'drawing', 'observation': 'Authored unresolved drawing reading.',
                                      'visible_text': None}]}]}
        else:
            keys = schema['properties']['items']['properties']
            content = {'items': {key: ({'text_support':'supported','materiality':'material','image_match':'same_image','coverage':'complete','missing_details':[]} if key.startswith('image') else dict(PASS)) for key in keys}}
        observed.setdefault('contents', []).append(content)
        return Reply(json.dumps({'id': 'authored-image-response', 'model': 'offline-revision',
            'usage': {'prompt_tokens': 13, 'completion_tokens': 7, 'total_tokens': 20},
            'choices': [{'index': 0, 'finish_reason': 'stop',
                         'message': {'content': json.dumps(content)}}]}).encode())
    monkeypatch.setattr(wire_module, 'urlopen', send)
    return observed


def receipts(repo):
    return {p.name: p.read_bytes() for p in (repo.database.path.parent/'model-usage-receipts').glob('model_*.json')}


def assert_known_charge_and_closed_capacity(repo, count):
    calls = repo.database.fetch_all('SELECT * FROM model_calls')
    reserves = repo.database.fetch_all('SELECT * FROM budget_reservations')
    operations = repo.database.fetch_all("SELECT * FROM runtime_operations WHERE kind='model'")
    assert len(calls) == len(reserves) == len(operations) == count
    assert all(row['usage_state'] == 'reported' and row['input_units'] == 13 and row['output_units'] == 7
               and row['finish_reason'] == 'stop' and row['usage_receipt_sha256'] for row in calls)
    assert all(row['status'] == 'settled' and Decimal(row['charged_aed']) == Decimal('0.00002') for row in reserves)
    assert all(row['state'] in {'failed', 'completed'} and row['actual_units'] == '20' for row in operations)
    assert len(receipts(repo)) == count


def test_received_terminal_usage_survives_late_image_change_without_uncertain_capacity(tmp_path, monkeypatch):
    client, provider, repo, case, base, payload, path, _ = paid_source(tmp_path, monkeypatch)
    observed = offline_transport(monkeypatch, provider,
        during_read=lambda _: path.write_bytes(path.read_bytes()+b'late original change'))
    import saqr.model_service.service as service
    check = service.require_current_images; settled = {}
    def capture_settled(*args):
        call = repo.database.fetch_one('SELECT * FROM model_calls')
        if call and call['usage_state'] == 'reported':
            settled['receipt_bytes'] = receipts(repo)
        return check(*args)
    monkeypatch.setattr(service, 'require_current_images', capture_settled)
    response = client.post(base+'/agents/comparison/analyses', json=payload)
    assert response.status_code == 409, response.text
    assert len(observed['sends']) == 1 and settled['receipt_bytes'] == receipts(repo)
    assert_known_charge_and_closed_capacity(repo, 1)
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')
    assert client.post(base+'/agents/comparison/analyses', json=payload).status_code == 409
    assert len(observed['sends']) == 1


def test_late_source_change_during_raw_serialization_retains_only_hash_and_known_usage(tmp_path, monkeypatch):
    client, provider, repo, case, base, payload, path, _ = paid_source(tmp_path, monkeypatch)
    observed = offline_transport(monkeypatch, provider)
    serializer = agent_documents.json_text; changed = []
    def serialize(value):
        raw = serializer(value)
        if (not changed and isinstance(value, dict) and value.get('stages')
                and any('content' in stage for stage in value['stages'])):
            changed.append(True); path.write_bytes(path.read_bytes()+b'changed during diagnostic serialization')
        return raw
    monkeypatch.setattr(agent_documents, 'json_text', serialize)
    response = client.post(base+'/agents/comparison/analyses', json={**payload, 'retain_diagnostics': True})
    assert response.status_code == 409, response.text
    assert changed and len(observed['sends']) == 1
    record = repo.database.fetch_one('SELECT diagnostic_json FROM agent_analysis_requests')
    diagnostic = json.loads(record['diagnostic_json'])
    assert 'content' not in diagnostic and diagnostic['stages']
    assert all('content' not in stage and stage['content_sha256'] for stage in diagnostic['stages'])
    assert all(stage['raw_retention'] == 'withheld' for stage in diagnostic['stages'])
    assert 'Authored unresolved drawing reading.' not in record['diagnostic_json']
    assert_known_charge_and_closed_capacity(repo, 1)
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')


@pytest.mark.parametrize('change', ['original_bytes', 'original_permission_expiry'])
def test_last_guard_after_provider_body_serialization_prevents_actual_transport(tmp_path, monkeypatch, change):
    client, provider, repo, case, base, payload, path, permit = paid_source(tmp_path, monkeypatch, recorded=True)
    observed = offline_transport(monkeypatch, provider)
    builder = provider.request_body; builds = []
    def serialize(request):
        body = builder(request); builds.append(request)
        if len(builds) == 2:
            if change == 'original_bytes': path.write_bytes(path.read_bytes()+b'changed after HTTP body construction')
            else: repo.database.execute("UPDATE provider_data_approvals SET expires_at='2000-01-01T00:00:00+00:00' WHERE id=?", (permit['id'],))
        return body
    monkeypatch.setattr(provider, 'request_body', serialize)
    response = client.post(base+'/agents/comparison/analyses', json=payload)
    assert response.status_code == 409, response.text
    assert len(builds) == 2 and observed['sends'] == []
    call = repo.database.fetch_one('SELECT * FROM model_calls')
    assert call['dispatch_state'] == 'not_sent' and call['input_units'] == call['output_units'] == 0
    reserve = repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert reserve['status'] == 'settled' and Decimal(reserve['charged_aed']) == 0
    operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert operation['state'] == 'failed' and operation['actual_units'] == '0'
    assert not repo.database.fetch_all('SELECT * FROM agent_analyses')


def test_native_money_and_runtime_reservations_include_every_image_before_send(tmp_path, monkeypatch):
    client, provider, repo, case, base, payload, _, _ = paid_source(tmp_path, monkeypatch)
    snapshots = []
    def inspect(observed):
        request = observed['requests'][-1]
        operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model' AND state='running'")
        reserve = repo.database.fetch_one("SELECT * FROM budget_reservations WHERE status='reserved'")
        text = replace(request, images=())
        snapshots.append({'operation':deepcopy(operation), 'reserve':deepcopy(reserve),
            'expected_units':request_input_bound(request)+request.max_output_tokens,
            'text_units':request_input_bound(text)+request.max_output_tokens,
            'image_units':sum(image.input_units_bound for image in request.images),
            'expected_money':request_cost(request, (Decimal('1'),Decimal('1'))),
            'text_money':request_cost(text, (Decimal('1'),Decimal('1')))})
    observed = offline_transport(monkeypatch, provider, during_send=inspect)
    response = client.post(base+'/agents/comparison/analyses', json=payload)
    assert response.status_code == 201, response.text
    assert len(snapshots) == len(observed['sends']) == 2
    for snapshot in snapshots:
        assert snapshot['operation']['reserved_units'] == snapshot['expected_units']
        assert snapshot['operation']['reserved_units']-snapshot['text_units'] == snapshot['image_units']
        assert Decimal(snapshot['reserve']['reserved_aed']) == snapshot['expected_money']
        assert Decimal(snapshot['reserve']['reserved_aed']) > snapshot['text_money']
    assert_known_charge_and_closed_capacity(repo, 2)
    assert response.json()['body']['assessment']['commercial_action'] == 'HOLD'


@pytest.fixture
def priced_image_review(tmp_path, monkeypatch):
    from saqr.integrations.documents import ocr
    from saqr.language.extraction.commercial_images import IMAGE_HOLD, IMAGE_VERSION
    from test_native_image_sources import missing_ocr
    from test_offer_publication_permissions import table_pdf
    monkeypatch.setattr(ocr, 'read_page', missing_ocr)
    def priced_selection(request, result):
        if request.prompt_version != IMAGE_VERSION: return result
        packet = json.loads(request.prompt.rsplit('\n', 1)[1])
        if packet.get('native_financial_facts') == 'preserved':
            allowed = request.response_schema['properties']
            result = {key:value for key,value in result.items() if key in allowed}
            for key in ['lines','conditions']:
                if key in allowed: result[key] = []
            for key in ['subtotal_source','total_source']:
                if key in allowed: result[key] = None
            return result
        pages = {page['page']: page['text'] for page in packet['source_pages']}
        source = next(ref for ref in packet['source_refs']
                      if 'Goods' in pages[ref['page']][ref['start']:ref['end']])
        assert source['numbers'] == ['1', '100']
        result['lines'] = [{'source':source['id'], 'description_source':None,
            'description_cell':None, 'parent_source':None, 'quantity':0, 'duration':None,
            'rate':None, 'total':1}]
        result['total_source'] = next(ref['id'] for ref in packet['source_refs']
            if 'Grand total' in pages[ref['page']][ref['start']:ref['end']])
        return result
    client, provider, base, payload = prepare(tmp_path, ImageReplay(priced_selection))
    upload = client.post(base+'/documents', params={'supplier_id':payload['supplier_id'], 'image_pages':'1'},
        files={'file':('priced-selected.pdf',table_pdf(),'application/pdf')})
    assert upload.status_code == 201, upload.text
    review = client.post(base+'/agents/comparison/analyses',
        json={**payload, 'document_id':upload.json()['id'], 'request_key':'priced-image-hold'})
    assert review.status_code == 201, review.text
    analysis = review.json(); original = analysis['body']['offer']
    assert original['lines'] and IMAGE_HOLD in original['unresolved']
    assert analysis['body']['assessment']['commercial_action'] == 'HOLD'
    from saqr.language.extraction.commercial import extract_table_offer
    native_pages = client.get(base+'/documents/'+upload.json()['id']).json()['pages']
    canonical = extract_table_offer(native_pages).model_dump()
    without_image_hold = deepcopy(original)
    without_image_hold['unresolved'] = [text for text in original['unresolved'] if text != IMAGE_HOLD]
    assert without_image_hold == canonical
    return client, provider, base, payload, analysis


def test_priced_selected_pdf_cannot_remove_native_image_hold_on_record_or_recorded_replay(priced_image_review):
    from saqr.language.extraction.commercial_images import IMAGE_HOLD
    client, provider, base, payload, analysis = priced_image_review
    original = analysis['body']['offer']
    repo = client.app.state.repository; before = repo.database.fetch_all('SELECT * FROM quotations')
    endpoint = base+'/agent-analyses/'+analysis['id']+'/record'
    changed = {**original, 'unresolved':[]}
    denied = client.post(endpoint, json={'offer':changed, 'review_note':'Cannot erase native image uncertainty.'})
    assert denied.status_code == 409 and 'original-image review warning' in denied.text
    assert repo.database.fetch_all('SELECT * FROM quotations') == before
    accepted = client.post(endpoint, json={'offer':original, 'review_note':'Retain every source warning and HOLD.'})
    assert accepted.status_code == 201, accepted.text
    saved = repo.database.fetch_all('SELECT * FROM quotations')
    assert len(saved) == len(before)+1
    new_quotes = [row for row in saved if row['id'] not in {old['id'] for old in before}]
    assert len(new_quotes) == 1 and IMAGE_HOLD in json.loads(new_quotes[0]['commercial_json'])['unresolved']
    denied_replay = client.post(endpoint, json={'offer':changed, 'review_note':'Still cannot erase this warning.'})
    assert denied_replay.status_code == 409 and 'original-image review warning' in denied_replay.text
    assert repo.database.fetch_all('SELECT * FROM quotations') == saved
    assert len(provider.requests) == 2 and not repo.database.fetch_all('SELECT * FROM outbox')


def saved_state(repo):
    return {table:repo.database.fetch_all('SELECT * FROM '+table) for table in
            ['quotations','evidence','agent_analyses','cases','suppliers','model_calls',
             'budget_reservations','runtime_operations']}


def test_internal_recording_cannot_strip_the_native_image_hold(priced_image_review):
    client, provider, base, payload, analysis = priced_image_review
    repo = client.app.state.repository; case = base.rsplit('/',1)[1]
    before = saved_state(repo); old_receipts = receipts(repo)
    changed = {**analysis['body']['offer'], 'unresolved':[]}
    with pytest.raises(ValueError, match='original-image review warning'):
        repo.add_quotation(case, {'supplier_id':payload['supplier_id'], 'commercial':changed},
            analysis_id=analysis['id'], review_note='Direct internal call cannot erase source uncertainty.')
    assert saved_state(repo) == before and receipts(repo) == old_receipts


@pytest.mark.parametrize('phase', ['quotation', 'analysis_body'])
@pytest.mark.parametrize('denial', ['bytes', 'rights'])
def test_internal_recording_rechecks_after_every_final_body_serialization(priced_image_review, monkeypatch, phase, denial):
    import saqr.storage.repository as repository_module
    client, provider, base, payload, analysis = priced_image_review
    repo = client.app.state.repository; case = base.rsplit('/',1)[1]
    row = repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?', (analysis['document_id'],))
    path = Path(row['storage_path']); before = saved_state(repo); old_receipts = receipts(repo)
    original_json = repository_module.json_text; publication = repo.require_result_publication; changed = []
    def serialize(value):
        raw = original_json(value)
        selected = (isinstance(value,dict) and
            ('visual_review' in value and 'assessment' in value if phase == 'analysis_body'
             else 'lines' in value and 'buyer_assumptions' in value))
        if selected and not changed:
            changed.append(True)
            if denial == 'bytes': path.write_bytes(path.read_bytes()+b'late original change during recording')
        return raw
    def require_publication(*args, **kwargs):
        if denial == 'rights' and changed:
            raise PermissionError('Authored time-only destination-access expiry during recording serialization')
        return publication(*args, **kwargs)
    monkeypatch.setattr(repository_module, 'json_text', serialize)
    monkeypatch.setattr(repo, 'require_result_publication', require_publication)
    with pytest.raises((ValueError, PermissionError)):
        repo.add_quotation(case, {'supplier_id':payload['supplier_id'], 'commercial':analysis['body']['offer']},
            analysis_id=analysis['id'], review_note='Exact image source must remain current at final write.')
    assert changed and saved_state(repo) == before and receipts(repo) == old_receipts
    assert len(provider.requests) == 2


def test_internal_recording_refuses_visual_only_analysis_without_financial_lines(tmp_path):
    client, provider, base, payload = prepare(tmp_path)
    result = client.post(base+'/agents/comparison/analyses', json=payload)
    assert result.status_code == 201, result.text
    analysis = result.json(); repo = client.app.state.repository
    before = saved_state(repo)
    with pytest.raises(ValueError, match='no source-linked financial lines'):
        repo.add_quotation(base.rsplit('/',1)[1], {'supplier_id':payload['supplier_id'],
            'commercial':analysis['body']['offer']}, analysis_id=analysis['id'],
            review_note='No prices can be recorded from visual-only interpretation.')
    assert saved_state(repo) == before and len(provider.requests) == 2

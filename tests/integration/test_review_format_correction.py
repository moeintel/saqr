"""One received review-format regeneration; no JSON repair or uncertain replay."""
from copy import deepcopy
from datetime import datetime, UTC, timedelta
import json

import pytest

from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider, _local_response_schema
from saqr.model_service.service import ModelResponse, ModelUnavailable
from saqr.storage.database import read_json, json_text
from saqr.workflows.market_research import research_view
from saqr.workflows.research_privacy import public_state
from saqr.workflows.unified_research import advance
from saqr.workflows import research_correction as correction
from test_evidence_correction import setup_flow
from test_hybrid_retrieval import hybrid, OWNER


def review_flow(hybrid, repository, monkeypatch, *, failure='json', repeated=False):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION','0');monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION','0')
    case, flow, _ = setup_flow(hybrid, repository, max_requests=30)
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B')
    flow.model = provider
    state = read_json(flow.database.fetch_one('select state_json from market_research where case_id=?', (case,))['state_json'])
    state['limits']['max_model_units'] = 30*48000
    state['remaining_seconds'] = 3600
    state['deadline'] = (datetime.now(UTC)+timedelta(seconds=3600)).isoformat()
    state['price_rates'] = ['0', '0', '0']
    flow.database.execute('update market_research set state_json=? where case_id=?', (json_text(state), case))
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '0')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '0')
    calls = []

    def complete(request, **_kwargs):
        context = json.loads(request.prompt.rsplit('\n', 1)[1])
        calls.append((request, context))
        if request.task == 'research_plan':
            area = context['plan'][0]
            body = {'action': {'kind': 'finish'}, 'rationale': 'Keep the evidenced supplier gaps visible.',
                    'plan': context['plan'], 'finding_updates': [], 'candidates': [],
                    'retrieval_assessment': {'retrieval_action_id': context['retrieval_receipt']['action_id'],
                        'conditions': [{'request_key': x['key'], 'area': area, 'status': 'missing', 'source_refs': [],
                                       'reason': 'Current supplier facts remain unconfirmed.', 'gap_owner': 'public_source'}
                                      for x in context['research_conditions']],
                        'next_step': 'partial', 'reason': 'No claim of full market coverage.'}}
        else:
            n = sum(q.task == 'research_review' for q, _ in calls)
            if n == 1 or repeated:
                attribution = {'provider': 'openai_compatible', 'model_id': provider.model_id, 'model_version': 'fixture',
                               'provider_outcome': 'response', 'http_status': 200, 'finish_reason': 'stop',
                               'input_units': 100, 'output_units': 50,
                               'response_json_failed' if failure == 'json' else 'response_schema_failed': True}
                if failure == 'usage_missing':
                    attribution.update(input_units=None,output_units=None)
                if failure == 'timeout':
                    attribution = {'provider_outcome': 'timeout_waiting_tokens', 'http_status': 200}
                raise ModelUnavailable('PRIVATE_REASONING_SENTINEL must not enter correction', attribution=attribution)
            body = {'items': {i['item_id']: {'text_support': 'supported', 'reason': 'Authored engineering-only judgment.'}
                              for i in context['items']}}
        _local_response_schema(request.response_schema).validate(body)
        return ModelResponse(body, 'openai_compatible', provider.model_id, 'fixture', 1, 100, 50)

    monkeypatch.setattr(provider, '_complete', complete)
    return case, flow, calls


def pending(flow, case):
    for _ in range(30):
        advance(flow, case)
        view = research_view(flow.repository, case)
        record = view['state'].get('draft_format_correction') or {}
        if record.get('task') == 'research_review' and record['status'] == 'pending':
            return view
        assert view['status'] in {'running', 'queued'}, view['reason']
    pytest.fail('No pending review-format correction')


@pytest.mark.parametrize('failure', ['json', 'schema'])
def test_exact_review_regeneration_is_counted_and_every_item_still_completes(hybrid, repository, monkeypatch, failure):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch, failure=failure)
    before = research_view(repository, case)
    view = flow.drive(case)
    assert view['status'] == 'diminishing_returns', view['reason']
    assert view['state']['review']['complete'] and view['state']['review_current']
    assert view['state']['deadline'] == before['state']['deadline']
    record = view['state']['draft_format_correction']
    assert record['version'] == correction.REVIEW_FORMAT_POLICY and record['status'] == 'validated'
    reviews = [(q, c) for q, c in calls if q.task == 'research_review']
    assert len(reviews) == len(view['state']['review']['plan']['steps'])+1
    first, replacement = reviews[:2]
    assert first[0].response_schema == replacement[0].response_schema
    old, new = deepcopy(first[1]), deepcopy(replacement[1])
    packet = new.pop('public_review_format_feedback')
    assert new == old and packet == {'version': correction.REVIEW_FORMAT_POLICY,
        'code': 'invalid_json' if failure == 'json' else 'response_schema', 'instruction': correction.REVIEW_FORMAT_INSTRUCTION}
    assert 'PRIVATE_REASONING_SENTINEL' not in replacement[0].prompt
    assert replacement[0].retry_of == next(a['result']['model']['attempt_id'] for a in view['actions']
                                          if a['id'] == record['rejected_action_id'])
    assert sum('draft_format_correction_of' in a['input'] for a in view['actions']) == 1
    assert not view['report']['recommendation']['handover_available']
    assert 'draft_format_correction' not in public_state(view['state'])
    assert not flow.database.fetch_all('select * from outbox')
    assert not flow.database.fetch_all('select * from index_jobs')


def test_uncertain_review_is_not_automatic_format_correction(hybrid, repository, monkeypatch):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch, failure='timeout')
    view = flow.drive(case)
    assert view['status'] == 'failed' and not view['state'].get('draft_format_correction')
    assert len([q for q, _ in calls if q.task == 'research_review']) == 1


def test_second_format_failure_stops_and_explicit_resume_cannot_replay(hybrid, repository, monkeypatch):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch, repeated=True)
    view = flow.drive(case)
    assert view['status'] == 'failed' and view['state']['draft_format_correction']['status'] == 'blocked'
    used = len(calls)
    flow.control(case, {'action': 'resume'})
    flow.drive(case)
    assert len(calls) == used


@pytest.mark.parametrize('change', ['batch', 'plan', 'fingerprint', 'deadline', 'quote', 'access', 'brief', 'receipt'])
def test_pending_review_format_binding_is_rechecked_before_dispatch(hybrid, repository, monkeypatch, change):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch)
    view = pending(flow, case)
    state, db = view['state'], flow.database
    if change == 'access':
        db.execute('delete from case_access where case_id=? and principal_id=?', (case, OWNER))
    elif change == 'brief':
        db.execute('update cases set active_requirement_version=2 where id=?', (case,))
    elif change == 'receipt':
        db.execute("update model_calls set usage_state='estimated' where id=?", (state['draft_format_correction']['attempt_id'],))
    else:
        if change == 'batch': state['pending']['batch'] += 1
        elif change == 'plan': state['review']['plan']['steps'][0]['item_ids'] = []
        elif change == 'fingerprint': state['review']['fingerprint'] = 'changed'
        elif change == 'deadline': state['deadline'] = (datetime.now(UTC)-timedelta(seconds=1)).isoformat()
        else: state['evidence_refs'] = {}
        db.execute('update market_research set state_json=? where case_id=?', (json_text(state), case))
    used = len(calls)
    flow.drive(case)
    assert len(calls) == used


def test_insufficient_remaining_review_capacity_never_dispatches_replacement(hybrid, repository, monkeypatch):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch)
    view = pending(flow, case)
    state = view['state']
    state['limits']['max_requests'] = view['usage']['requests']
    flow.database.execute('update market_research set state_json=? where case_id=?', (json_text(state), case))
    used = len(calls)
    assert flow.drive(case)['status'] == 'limit'
    assert len(calls) == used


def test_explicit_resume_admits_exact_preexisting_received_failure_without_new_start(hybrid, repository, monkeypatch):
    case, flow, calls = review_flow(hybrid, repository, monkeypatch)
    queue = correction.queue_format
    monkeypatch.setattr(correction, 'queue_format', lambda *args, **kwargs: False)
    stopped = flow.drive(case)
    assert stopped['status'] == 'failed' and not stopped['state'].get('draft_format_correction')
    old = deepcopy(stopped['actions'])
    monkeypatch.setattr(correction, 'queue_format', queue)
    resumed = flow.control(case, {'action': 'resume'})
    assert resumed['state']['draft_format_correction']['task'] == 'research_review'
    assert resumed['state']['deadline'] == stopped['state']['deadline']
    assert resumed['state']['limits'] == stopped['state']['limits']
    assert resumed['request_key'] == stopped['request_key']
    final = flow.drive(case)
    assert final['status'] == 'diminishing_returns' and final['state']['review_current']
    assert final['state']['review']['complete']
    assert final['actions'][:len(old)] == old
    assert len([q for q, _ in calls if q.task == 'research_plan']) == 1


def test_actual_received_missing_root_brace_stays_rejected(monkeypatch):
    from pathlib import Path
    from io import BytesIO
    from saqr.model_service.service import ModelRequest
    from saqr.model_service.providers import openai_compatible as module
    text = (Path(__file__).parents[2]/'docs/governance/implementation/ifm-stream-delivery-2026-10-23/fixtures/malformed-review.txt').read_text()
    with pytest.raises(json.JSONDecodeError):
        json.loads(text)
    usage = []
    class Reply(BytesIO):
        status = 200
        headers = {}
    monkeypatch.setattr(module, 'urlopen', lambda *args, **kwargs: Reply(json.dumps({
        'choices': [{'message': {'content': text}, 'finish_reason': 'stop'}],
        'usage': {'prompt_tokens': 10, 'completion_tokens': 20}}).encode()))
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B')
    with pytest.raises(ModelUnavailable) as caught:
        provider._complete(ModelRequest('research_review', 'Public regression fixture', {'type': 'object'}),
                           capture_usage=lambda data, **kwargs: usage.append(data))
    assert caught.value.attribution['response_json_failed'] and len(usage) == 1
    assert usage[0]['input_units'] == 10 and usage[0]['output_units'] == 20


def test_known_complete_review_with_missing_usage_keeps_full_reservation(hybrid,repository,monkeypatch):
    case,flow,calls=review_flow(hybrid,repository,monkeypatch,failure='usage_missing')
    view=flow.drive(case)
    assert view['status']=='diminishing_returns' and view['state']['review_current']
    record=view['state']['draft_format_correction']
    parent=flow.database.fetch_one('select * from research_actions where id=?',(record['rejected_action_id'],))
    call=flow.database.fetch_one('select * from model_calls where id=?',(record['attempt_id'],))
    assert parent['usage_state']=='estimated' and call['usage_state']=='unknown'
    assert parent['charged_units']==parent['reserved_units']>0
    assert call['provider_outcome']=='response' and call['finish_reason']=='stop'
    assert call['input_units'] is None and call['output_units'] is None
    assert record['status']=='validated'

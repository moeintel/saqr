"""Offline native saved-reply controls with authored, complete source selections."""
from copy import deepcopy
import json

import pytest

from saqr.language.extraction.reply import VERSION
from saqr.model_service.service import AccountedModelService, ReplayModelService
from saqr.storage.database import json_text, read_json
from test_reply_offer_review import setup


TEXT = ('Please confirm the finish; an access survey is needed before scheduling.\n'
        'No samples are required unless the specification changes.\n'
        'Our engineer will obtain the permit.\n'
        'A start date has not been agreed.')
PACKET = dict(kind='clarification', basis=dict(first=0, last=3), changed_terms=[],
    buyer_requests=[dict(first=0, last=0)], prerequisites=[dict(first=0, last=2)], questions=[], offer=None)


def ready(tmp_path, packet=None):
    client, base, _, message, url = setup(tmp_path); repo = client.app.state.repository
    repo.database.execute('UPDATE messages SET body=? WHERE id=?', (TEXT, message['id']))
    class PrerequisiteReplay(ReplayModelService):
        reply_source_selection = True
        def __init__(self):
            super().__init__({'clarification': deepcopy(packet if packet is not None else PACKET)}); self.calls = []
        def complete(self, request):
            self.calls.append(request)
            assert request.prompt_version == VERSION == 'reply-understanding-v4-prerequisites'
            assert 'prerequisites' in request.response_schema['required']
            assert 'do not infer who must satisfy it' in request.prompt
            assert 'negation' in request.prompt and 'explicit request addressed to the buyer' in request.prompt
            assert json.loads(request.prompt.split('\n', 1)[1])['source_pages'] == [dict(page=1, text=TEXT, rows=[])]
            return super().complete(request)
    model = PrerequisiteReplay(); client.app.state.flow.model = AccountedModelService(repo, model)
    return client, message, url, repo, model


def facts(repo):
    return {table: deepcopy(repo.database.fetch_all('SELECT * FROM ' + table)) for table in
        ['quotations', 'evidence', 'outbox', 'requirement_versions', 'unresolved_questions']}


def test_native_prerequisite_draft_preserves_full_context_no_fact_promotion_and_no_retry(tmp_path):
    client, message, url, repo, model = ready(tmp_path); before = facts(repo)
    payload = dict(request_key='neutral-prerequisite-v4', method='ai')
    response = client.post(url, json=payload); assert response.status_code == 201, response.text
    result = response.json(); body = result['body']['interpretation']
    assert result['current'] and result['body']['offer'] is None
    assert body['prerequisites'][0]['text'] == '\n'.join(TEXT.splitlines()[:3])
    assert body['buyer_requests'][0]['text'] == TEXT.splitlines()[0]
    assert body['uncategorized'][0]['text'] == TEXT.splitlines()[3]
    assert body['questions'] == [] and body['status'] == 'buyer_review_required'
    assert client.post(url, json=payload).json()['id'] == result['id'] and len(model.calls) == 1
    assert facts(repo) == before
    assert repo.database.fetch_one('SELECT status FROM messages WHERE id=?', (message['id'],))['status'] == 'needs_review'


@pytest.mark.parametrize('mutation', ['missing', 'duplicate', 'unknown', 'reversed'])
def test_invalid_prerequisites_are_accounted_once_without_saved_draft_or_case_changes(tmp_path, mutation):
    packet = deepcopy(PACKET)
    if mutation == 'missing': packet.pop('prerequisites')
    elif mutation == 'duplicate': packet['prerequisites'] *= 2
    elif mutation == 'unknown': packet['prerequisites'] = [dict(first=999, last=999)]
    else: packet['prerequisites'] = [dict(first=2, last=0)]
    client, _, url, repo, model = ready(tmp_path, packet); before = facts(repo)
    payload = dict(request_key='invalid-' + mutation, method='ai')
    response = client.post(url, json=payload); assert response.status_code == 409, response.text
    row = repo.database.fetch_one('SELECT status,body_json FROM reply_offer_reviews')
    assert row['status'] == 'failed' and row['body_json'] is None
    assert repo.database.fetch_one('SELECT status FROM model_calls')['status'] == 'failed'
    assert client.post(url, json=payload).status_code == 409 and len(model.calls) == 1
    assert facts(repo) == before


def test_v3_history_and_usage_stay_exact_and_old_key_does_not_silently_run_v4(tmp_path):
    client, _, url, repo, model = ready(tmp_path)
    response = client.post(url, json=dict(request_key='old-v3', method='ai')); assert response.status_code == 201, response.text
    row = repo.database.fetch_one('SELECT * FROM reply_offer_reviews'); body = read_json(row['body_json'])
    body['interpretation'].pop('prerequisites'); body['interpretation'].pop('uncategorized')
    attribution = read_json(row['model_json']); attribution['prompt_version'] = 'reply-understanding-v3-buyer-requests'
    repo.database.execute('UPDATE reply_offer_reviews SET body_json=?,model_json=? WHERE id=?',
        (json_text(body), json_text(attribution), row['id']))
    preserved = repo.database.fetch_one('SELECT * FROM reply_offer_reviews'); calls = repo.database.fetch_all('SELECT * FROM model_calls')
    old = client.get(url + '/old-v3').json()
    assert old['current'] is False and old['body'] is None and 'older review version' in old['notice']
    repeated = client.post(url, json=dict(request_key='old-v3', method='ai')).json()
    assert repeated['id'] == row['id'] and repeated['body'] is None and len(model.calls) == 1
    assert repo.database.fetch_one('SELECT * FROM reply_offer_reviews') == preserved
    assert repo.database.fetch_all('SELECT * FROM model_calls') == calls
    fresh = client.post(url, json=dict(request_key='fresh-v4', method='ai'))
    assert fresh.status_code == 201 and fresh.json()['current'] and len(model.calls) == 2
    assert fresh.json()['body']['interpretation']['prerequisites']
    assert repo.database.fetch_one('SELECT * FROM reply_offer_reviews WHERE id=?', (row['id'],)) == preserved

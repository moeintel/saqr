from copy import deepcopy

from test_pricing_history import seed, save, TEXT
from test_commercial_source_journeys import retained_document


def add_price(client, repo, case, base, price, *, date, amount, key):
    body = deepcopy(price)
    text = TEXT.replace('2026-11-01', date).replace('0.10000000000000001', amount)
    document = retained_document(client, base, body['supplier_id'], text)
    eid = repo.add_evidence(case, dict(supplier_id=body['supplier_id'], document_id=document,
        claim_key='history-'+key, claim_type='commercial_terms', value={}, evidence_status='supported',
        source_label='Fictional history '+key, passage=text, confidentiality='reusable',
        valid_until='2099-12-31T23:59:59+00:00'))
    reviewed = client.get(base+'/pricing/sources/'+eid)
    assert reviewed.status_code == 200, reviewed.text
    body.update(request_key=key, source_date=date, unit_price=amount,
        price_excerpt=f'Price AED {amount} per units.',
        source={**body['source'],'evidence_id':eid,'source_digest':reviewed.json()['source_digest'],'excerpt':text})
    return save(client, base, body)


def test_native_analysis_uses_current_complete_sources_and_has_no_financial_action(client):
    repo, cid, base, product, price, query, _ = seed(client)
    first = save(client, base, price)
    second = add_price(client, repo, cid, base, price, date='2026-11-20', amount='0.20000000000000002', key='later')
    before = {t:repo.database.fetch_one(f'SELECT count(*) AS n FROM {t}')['n'] for t in ['outbox','quotations','model_calls']}
    response = client.post(base+'/pricing/analysis', json={**query,'limit':1})
    assert response.status_code == 200, response.text
    result = response.json()
    assert result['eligible_records'] == 2 and result['distinct_native_observations'] == 2
    trend, = result['trends']
    assert trend['unit_price_change'] == '0.10000000000000001'
    assert {p['observation_id'] for p in result['observations']} == {first['id'], second['id']}
    assert result['financial_use_authorized'] is False
    assert before == {t:repo.database.fetch_one(f'SELECT count(*) AS n FROM {t}')['n'] for t in before}
    for changed in [{'quantity':'11'}, {'stage':'paid'}, {'currency':'USD'}]:
        result = client.post(base+'/pricing/analysis', json={**query,**changed})
        assert result.status_code == 200 and result.json()['eligible_records'] == 0


def test_analysis_withholds_output_after_late_source_access_revocation(client, monkeypatch):
    from saqr.agents import pricing_intelligence
    repo, cid, base, product, price, query, _ = seed(client)
    save(client, base, price)
    original = pricing_intelligence.analyse_history
    actor = client.app.state.access.ensure_development_principal().id
    def revoked(*args):
        result = original(*args)
        client.app.state.access.revoke_case(actor, cid)
        return result
    monkeypatch.setattr(pricing_intelligence, 'analyse_history', revoked)
    response = client.post(base+'/pricing/analysis', json=query)
    assert response.status_code == 403
    assert 'observations' not in response.json()

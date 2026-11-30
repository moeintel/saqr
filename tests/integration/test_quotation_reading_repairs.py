"""Offline native journeys for source-reading repair and preserved authority."""
import pytest

from test_commercial_source_journeys import analyse, open_offer, financial_pair


@pytest.mark.parametrize('metadata', ['Elevated Activities Total: 15',
    'Inspection count total: 8', '5.9 All leaflets and specifications are approximate.'])
def test_nonfinancial_source_text_is_readable_without_becoming_financial_authority(client, metadata):
    raw,text=open_offer()
    repo,cid,base,response=analyse(client,raw,text+'\n'+metadata)
    assert response.status_code==201,response.text
    # Fixing a false lexical rejection does not declare arbitrary prose eligible.
    assert response.json()['body']['assessment']['commercial_action']=='HOLD'
    saved=client.post(base+'/agent-analyses/'+response.json()['id']+'/record',
        json={'offer':raw,'review_note':'Fictional source, all original metadata retained'})
    assert saved.status_code==201,saved.text
    compared=client.post(base+'/compare')
    assert compared.status_code==200,compared.text
    assert compared.json()['status']=='incomplete'
    assert not compared.json()['comparison'][0]['eligible']
    assert not repo.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('currency', ['ALL', 'EUR'])
def test_real_currency_conflict_still_blocks_native_analysis(client, currency):
    raw,text=open_offer()
    repo,cid,base,response=analyse(client,raw,text+'\nCurrency: '+currency)
    assert response.status_code==409,response.text
    assert 'currencies conflict' in response.json()['detail']
    assert not repo.quotations(cid)
    assert not repo.database.fetch_all('SELECT * FROM outbox')


def test_previous_reading_revision_is_stale_without_rewriting_saved_history(client, monkeypatch):
    from saqr.storage import repository as storage
    repo,cid,base,_=financial_pair(client)
    original=storage.json_digest
    def predecessor(value):
        if isinstance(value,dict) and 'commercial_controls_revision' in value:
            value={**value,'commercial_controls_revision':'2026-11-25-ordinary-quotation-applicability-r16'}
        return original(value)
    with monkeypatch.context() as changed:
        changed.setattr(storage,'json_digest',predecessor)
        before=client.post(base+'/compare')
        assert before.status_code==200,before.text
        assert before.json()['status']=='decision_ready'
    packages=repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))
    quotes=repo.quotations(cid)
    calls=repo.database.fetch_all('SELECT * FROM model_calls')
    view=client.get(base).json()
    assert view['latest_decision_package']['is_stale']
    assert all(s['qualification_is_stale'] for s in view['suppliers'])
    assert repo.database.fetch_all('SELECT * FROM decision_packages WHERE case_id=?',(cid,))==packages
    assert repo.quotations(cid)==quotes
    assert client.post(base+'/compare').json()['status']=='decision_ready'
    assert repo.database.fetch_all('SELECT * FROM model_calls')==calls
    assert not repo.database.fetch_all('SELECT * FROM outbox')

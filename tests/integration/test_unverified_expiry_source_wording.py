"""An unsupported expiry is not proof that the supplier stated no expiry."""
from datetime import UTC, datetime

from integration import test_research_quotation_currentness as native
from saqr.workflows.research_policy import source_check


def test_flat_predecessor_keeps_unparsed_original_expiry_unverified_without_absence_claim(client, monkeypatch):
    original = native.original
    expiry = 'Expires | 12/31/2099'

    def source_with_unparsed_field(date, until):
        offer, text = original(date, until)
        clause = next(c for c in offer['conditions'] if c['kind'] == 'validity')
        previous = clause['text']
        clause.update(kind='other', text=expiry, source={'page': 1, 'excerpt': expiry})
        return offer, text.replace(previous, expiry)

    monkeypatch.setattr(native, 'original', source_with_unparsed_field)
    case, quote, evidence = native.recorded(client, date=datetime.now(UTC).date().isoformat())
    repo = client.app.state.repository
    # Reproduce a readable flat predecessor. Its future recorded field does
    # not establish that the unsupported field in the original is understood.
    repo.database.execute('UPDATE quotations SET commercial_json=NULL,valid_until=? WHERE id=?',
                          ('2099-12-31T00:00:00+00:00', quote['id']))
    source = repo.database.fetch_one('SELECT extracted_text FROM documents WHERE id=?',
                                     (evidence['document_id'],))
    assert expiry in source['extracted_text']
    before = repo.quotations(case['id'])
    result = native.saved(repo, case['id'], evidence['id'])
    assert result['quotation_origin']['status'] == 'unspecified'
    reason = result['quotation_origin']['reason'].lower()
    assert 'no quotation validity term is stated' not in reason
    assert 'supported' in reason and 'review' in reason
    assert source_check(result)['status'] == 'lead_only'
    assert repo.quotations(case['id']) == before
    assert not repo.database.fetch_all('SELECT * FROM outbox')
